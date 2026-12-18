//! Explicit, transient ordering of local excerpts. No SQLite or prompt writes.
//! Both models are checked against reviewed hashes before launch. Only the
//! original excerpt positions are returned, never model-generated content.
use super::{bounded, cancellation, err, Embedder, Mode, R};
use crate::memory_hybrid::{rrf, RankChannel};
use serde_json::{json, Value};
use std::{
    collections::BTreeSet,
    path::Path,
    sync::atomic::{AtomicBool, Ordering},
    time::Duration,
};

const EMBED: &str = "Qwen3-Embedding-0.6B-Q8_0.gguf";
const RANK: &str = "qwen3-reranker-0.6b-q8_0.gguf";

pub(super) fn identity(mode: Mode) -> R<(u64, &'static str)> {
    match mode {
        Mode::Passage => Ok((
            639150592,
            "06507c7b42688469c4e7298b0a1e16deff06caf291cf0a5b278c308249c3e439",
        )),
        Mode::Rank => Ok((
            639153184,
            "22c9979ce4fbcdc5acdc310c6641c32797eff1aa980b8f7a2db8a8ea23429a48",
        )),
        Mode::E5 => Err("Perfil de memoria incompatible".into()),
    }
}

fn validate(query: &str, docs: &[String]) -> R<()> {
    if !(2..=4).contains(&docs.len())
        || query.trim().is_empty()
        || query.len() > 256
        || query.contains('\0')
        || docs
            .iter()
            .any(|s| s.trim().is_empty() || s.len() > 2048 || s.contains('\0'))
    {
        return Err(
            "Se requieren 2 a 4 extractos de hasta 2048 bytes y una consulta de hasta 256 bytes"
                .into(),
        );
    }
    Ok(())
}

fn indexed<'a>(v: &'a Value, key: &str, n: usize) -> R<Vec<&'a Value>> {
    let rows = v[key]
        .as_array()
        .filter(|a| a.len() == n)
        .ok_or("Cantidad de resultados inválida")?;
    let mut sorted = vec![None; n];
    for row in rows {
        let i = row["index"]
            .as_u64()
            .filter(|i| *i < n as u64)
            .ok_or("Índice fuera de rango")? as usize;
        if sorted[i].replace(row).is_some() {
            return Err("Índice duplicado".into());
        }
    }
    sorted
        .into_iter()
        .map(|r| r.ok_or_else(|| "Respuesta incompleta".into()))
        .collect()
}

fn scores(mode: Mode, v: &Value, n: usize) -> R<Vec<f64>> {
    if v["model"].as_str() != Some(identity(mode)?.1) {
        return Err("Identidad de respuesta incorrecta".into());
    }
    if mode == Mode::Rank {
        return indexed(v, "results", n)?
            .iter()
            .map(|row| {
                row["relevance_score"]
                    .as_f64()
                    .filter(|x| (0.0..=1.0).contains(x))
                    .ok_or_else(|| "Relevancia inválida".into())
            })
            .collect();
    }
    let mut vectors = Vec::new();
    for row in indexed(v, "data", n + 1)? {
        let data = row["embedding"]
            .as_array()
            .filter(|a| a.len() == 1024)
            .ok_or("Dimensión Qwen3 inválida")?;
        let vector = data
            .iter()
            .map(|x| x.as_f64().ok_or("Vector inválido"))
            .collect::<Result<Vec<_>, _>>()?;
        let norm = vector.iter().map(|x| x * x).sum::<f64>().sqrt();
        if !(0.999..=1.001).contains(&norm) {
            return Err("Vector sin normalización L2".into());
        }
        vectors.push(vector.into_iter().map(|x| x / norm).collect::<Vec<_>>());
    }
    Ok(vectors[1..]
        .iter()
        .map(|v| v.iter().zip(&vectors[0]).map(|(a, b)| a * b).sum())
        .collect())
}

async fn infer(
    model: &Embedder,
    mode: Mode,
    query: &str,
    docs: &[String],
    flag: &AtomicBool,
) -> R<Vec<f64>> {
    if !model.live() {
        return Err("No se confirmó el proceso local".into());
    }
    let (endpoint, body) = if mode == Mode::Passage {
        let mut input=vec![format!("Instruct: Given a query, retrieve relevant passages that answer the query\nQuery:{query}")];
        input.extend_from_slice(docs);
        (
            "embeddings",
            json!({"model":model.sha,"input":input,"encoding_format":"float"}),
        )
    } else {
        (
            "rerank",
            json!({"model":model.sha,"query":query,"documents":docs,"top_n":docs.len()}),
        )
    };
    let request = model
        .http
        .post(format!("{}/v1/{endpoint}", model.base))
        .bearer_auth(&model.key)
        .timeout(Duration::from_secs(120))
        .json(&body);
    tokio::select! {
        _=cancellation(flag)=>Err("Ordenación cancelada".into()),
        result=async {
            let response=request.send().await.map_err(err)?.error_for_status().map_err(err)?;
            scores(mode,&bounded(response).await?,docs.len())
        }=>result
    }
}

fn order(scores: &[f64]) -> Vec<String> {
    let mut ids: Vec<_> = (0..scores.len()).collect();
    ids.sort_by(|&a, &b| scores[b].total_cmp(&scores[a]));
    ids.iter().map(usize::to_string).collect()
}

pub async fn rank(folder: &str, query: &str, docs: &[String], flag: &AtomicBool) -> R<Vec<usize>> {
    validate(query, docs)?;
    let root = Path::new(folder);
    #[cfg(windows)]
    {
        use std::path::{Component, Prefix};
        if !matches!(root.components().next(), Some(Component::Prefix(p)) if matches!(p.kind(), Prefix::Disk(_) | Prefix::VerbatimDisk(_)))
        {
            return Err("Selecciona una carpeta local de modelos".into());
        }
    }
    if !root.is_absolute() || !root.join(EMBED).is_file() || !root.join(RANK).is_file() {
        return Err("Busca la carpeta que contiene los dos GGUF Qwen3 de fuentes".into());
    }
    let lexical: Vec<_> = (0..docs.len()).map(|i| i.to_string()).collect();
    let ids: BTreeSet<_> = lexical.iter().cloned().collect();
    let mut lists = vec![lexical];
    for (mode, name) in [(Mode::Passage, EMBED), (Mode::Rank, RANK)] {
        if flag.load(Ordering::SeqCst) {
            return Err("Ordenación cancelada".into());
        }
        let path = root
            .join(name)
            .to_str()
            .ok_or("Ruta de fuentes inválida")?
            .to_owned();
        let model = Embedder::start_mode(path, flag, mode).await?;
        let result = infer(&model, mode, query, docs, flag).await;
        model.stop().await?;
        lists.push(order(&result?));
    }
    if flag.load(Ordering::SeqCst) {
        return Err("Ordenación cancelada".into());
    }
    let channels: Vec<_> = ["lexical", "passage", "rank"]
        .into_iter()
        .zip(&lists)
        .map(|(name, ids)| RankChannel {
            name,
            weight: 1.,
            ids,
        })
        .collect();
    rrf(&channels, &ids, 60., docs.len())?
        .into_iter()
        .map(|(id, _)| id.parse().map_err(err))
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn rejects_untrusted_or_incomplete_rankings() {
        let mut response = json!({"model":identity(Mode::Rank).unwrap().1,"results":[
            {"index":1,"relevance_score":0.9},{"index":0,"relevance_score":0.3}]});
        assert_eq!(scores(Mode::Rank, &response, 2).unwrap(), vec![0.3, 0.9]);
        assert!(scores(Mode::Rank, &response, 3).is_err());
        assert!(scores(Mode::Passage, &response, 1).is_err());
        response["results"][0]["relevance_score"] = json!(2);
        assert!(scores(Mode::Rank, &response, 2).is_err());
        response["results"][0] = response["results"][1].clone();
        assert!(scores(Mode::Rank, &response, 2).is_err());
        assert!(validate("a", &["a".into()]).is_err());
        assert!(validate("a", &["a".into(), "🦊".repeat(513)]).is_err());
    }
    #[test]
    fn embedding_identity_shape_and_norm() {
        let mut unit = vec![0.; 1024];
        unit[0] = 1.;
        let mut response = json!({"model":identity(Mode::Passage).unwrap().1,
            "data":[{"index":0,"embedding":unit},{"index":1,"embedding":unit}]});
        assert_eq!(scores(Mode::Passage, &response, 1).unwrap(), vec![1.]);
        response["data"][1]["embedding"][0] = json!(0.);
        assert!(scores(Mode::Passage, &response, 1).is_err());
        response["data"][1]["embedding"] = json!([1.]);
        assert!(scores(Mode::Passage, &response, 1).is_err());
    }
    #[tokio::test]
    #[ignore = "Requires reviewed CPU runtime and both local GGUF files"]
    async fn real_sequential_sources() {
        let folder = std::env::var("MCF_TEST_SOURCE_MODELS").unwrap();
        let docs = vec![
            "Ayer compré dos kilogramos de manzanas.".into(),
            "Mi laptop tiene dieciséis gigabytes de memoria RAM.".into(),
            "La memoria de la tarjeta gráfica es de 4 GB de VRAM.".into(),
        ];
        let ranking = rank(
            &folder,
            "¿Cuánta memoria RAM tiene mi portátil?",
            &docs,
            &AtomicBool::new(false),
        )
        .await
        .unwrap();
        assert_eq!(ranking[0], 1);
        assert_eq!(
            ranking.into_iter().collect::<BTreeSet<_>>(),
            BTreeSet::from([0, 1, 2])
        );
    }
}
