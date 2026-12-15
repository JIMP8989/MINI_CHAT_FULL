//! State machine for the pinned llama.cpp OpenAI chat stream.
//! Transport framing remains eventsource-stream; acceptance is independent of IPC.
use serde_json::Value;

type R<T> = Result<T, String>;
const MAX_TEXT: usize = 1024 * 1024;
const MAX_EVENTS: usize = 16384;

#[derive(Debug, PartialEq)]
pub enum Part {
    Content(String),
    Reasoning(String),
}
#[derive(Debug)]
pub struct Terminal {
    pub finish_reason: String,
    pub completion_tokens: u64,
    pub decode_tokens_per_second: Option<f64>,
}
pub struct Completion {
    prompt: usize,
    limit: u32,
    id: Option<String>,
    finish: Option<String>,
    usage: Option<u64>,
    rate: Option<f64>,
    visible: bool,
    bytes: usize,
    events: usize,
}
impl Completion {
    pub fn new(prompt: usize, limit: u32) -> Self {
        Self { prompt, limit, id: None, finish: None, usage: None, rate: None,
            visible: false, bytes: 0, events: 0 }
    }
    /// A valid chunk has one choice (index 0) until finish, then one usage-only
    /// chunk. The pinned server attaches optional timings to either kind.
    /// Nothing is forwarded from an invalid chunk.
    pub fn accept(&mut self, event: &Value) -> R<Vec<Part>> {
        self.events += 1;
        if self.events > MAX_EVENTS { return Err("Demasiados eventos SSE".into()); }
        let obj = event.as_object().ok_or("Evento SSE no es objeto")?;
        if obj.contains_key("error") { return Err("Error de inferencia".into()); }
        if obj.get("object").and_then(Value::as_str) != Some("chat.completion.chunk") {
            return Err("Tipo de evento SSE inválido".into());
        }
        let id = obj.get("id").and_then(Value::as_str)
            .filter(|s| !s.is_empty() && s.len() <= 256).ok_or("Identidad SSE inválida")?;
        if self.id.as_deref().is_some_and(|prior| prior != id) {
            return Err("Identidad SSE cambió durante inferencia".into());
        }
        if self.usage.is_some() { return Err("Evento posterior al uso final".into()); }
        let choices = obj.get("choices").and_then(Value::as_array).ok_or("Choices SSE inválido")?;
        let reported = obj.get("usage").filter(|v| !v.is_null());
        let mut parts = Vec::new();
        if choices.is_empty() {
            if self.finish.is_none() { return Err("Uso SSE antes del terminal".into()); }
            let usage = reported.and_then(Value::as_object).ok_or("Uso SSE ausente")?;
            let prompt = usage.get("prompt_tokens").and_then(Value::as_u64).ok_or("Uso de entrada inválido")?;
            let completion = usage.get("completion_tokens").and_then(Value::as_u64).ok_or("Uso de salida inválido")?;
            if prompt != self.prompt as u64 || completion == 0 || completion > u64::from(self.limit) {
                return Err("Uso del motor no coincide con presupuesto contextual".into());
            }
            if let Some(total) = usage.get("total_tokens") {
                if total.as_u64() != prompt.checked_add(completion) { return Err("Uso total inconsistente".into()); }
            }
            if let Some(details) = usage.get("prompt_tokens_details").filter(|v| !v.is_null()) {
                let details = details.as_object().ok_or("Detalle de uso inválido")?;
                if let Some(cached) = details.get("cached_tokens") {
                    if cached.as_u64().is_none_or(|x| x > prompt) { return Err("Tokens en caché inválidos".into()); }
                }
            }
            self.usage = Some(completion);
        } else {
            if choices.len() != 1 || self.finish.is_some() || reported.is_some() {
                return Err("Orden o cardinalidad SSE inválidos".into());
            }
            let choice = choices[0].as_object().ok_or("Choice SSE inválido")?;
            if choice.get("index").and_then(Value::as_u64) != Some(0) {
                return Err("Índice SSE inválido".into());
            }
            let delta = choice.get("delta").and_then(Value::as_object).ok_or("Delta SSE inválido")?;
            if let Some(role) = delta.get("role") {
                if role.as_str() != Some("assistant") { return Err("Rol SSE inválido".into()); }
            }
            if ["tool_calls", "function_call"].iter().any(|k| delta.get(*k).is_some_and(|v| !v.is_null())) {
                return Err("Herramientas no admitidas en chat local".into());
            }
            let finish = match choice.get("finish_reason") {
                Some(Value::Null) => None,
                Some(Value::String(s)) if matches!(s.as_str(), "stop" | "length") => Some(s.clone()),
                _ => return Err("Motivo de finalización SSE inválido".into()),
            };
            // The pinned implementation emits reasoning and content as separate
            // deltas; support either or both, in reasoning-before-content order.
            for (field, reasoning) in [("reasoning_content", true), ("content", false)] {
                let text = match delta.get(field) {
                    None | Some(Value::Null) => continue,
                    Some(Value::String(s)) => s,
                    _ => return Err("Contenido SSE inválido".into()),
                };
                if text.is_empty() { continue; }
                self.bytes = self.bytes.checked_add(text.len()).ok_or("Overflow SSE")?;
                if self.bytes > MAX_TEXT { return Err("Salida excede límite".into()); }
                if !reasoning && !text.trim().is_empty() { self.visible = true; }
                parts.push(if reasoning { Part::Reasoning(text.clone()) } else { Part::Content(text.clone()) });
            }
            if finish.is_some() && !parts.is_empty() {
                return Err("Contenido en el terminal SSE".into());
            }
            self.finish = finish;
        }
        if self.id.is_none() { self.id = Some(id.to_owned()); }
        if let Some(rate) = decode_rate(event, self.limit) { self.rate = Some(rate); }
        Ok(parts)
    }
    pub fn terminal(self) -> R<Terminal> {
        let finish_reason = self.finish.ok_or("Flujo sin motivo de finalización")?;
        let completion_tokens = self.usage.ok_or("Flujo sin uso de tokens confirmado")?;
        if !self.visible { return Err("Flujo sin respuesta textual visible".into()); }
        Ok(Terminal { finish_reason, completion_tokens, decode_tokens_per_second: self.rate })
    }
}

/// Optional telemetry is observed, never inferred from SSE chunks.
pub fn decode_rate(event:&Value,max:u32)->Option<f64>{
    let timing=event.get("timings")?;
    let n=timing["predicted_n"].as_u64()?;
    let ms=timing["predicted_ms"].as_f64()?;
    let rate=timing["predicted_per_second"].as_f64()?;
    if n==0||n>u64::from(max)+1||!ms.is_finite()||ms<=0.0||!rate.is_finite()||rate<=0.0{return None}
    let calculated=n as f64*1000.0/ms;
    if !calculated.is_finite() || (rate-calculated).abs()>calculated*0.05+0.01{return None}
    Some(rate)
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;
    // Shared corpus also drives the Python LAB parser; it is synthetic, not inference.
    #[test]
    fn shared_contract_vectors() {
        let cases: Value = serde_json::from_str(include_str!("../../tests/fixtures/stream_contract.json")).unwrap();
        for case in cases.as_array().unwrap() {
            let mut state = Completion::new(8144, 16);
            let name = case["name"].as_str().unwrap();
            let result = (|| -> R<Terminal> {
                for event in case["events"].as_array().unwrap() { state.accept(event)?; }
                state.terminal()
            })();
            assert_eq!(result.is_ok(), case["valid"].as_bool().unwrap(), "{name}: {result:?}");
        }
    }
    #[test]
    fn fragment_output_and_confirmed_usage() {
        let mut s=Completion::new(8144,16);
        let chunk=json!({"id":"a","object":"chat.completion.chunk","choices":[{"index":0,"delta":{"reasoning_content":"razón","content":"sí"},"finish_reason":null}]});
        assert_eq!(s.accept(&chunk).unwrap(),vec![Part::Reasoning("razón".into()),Part::Content("sí".into())]);
        s.accept(&json!({"id":"a","object":"chat.completion.chunk","choices":[{"index":0,"delta":{},"finish_reason":"stop"}]})).unwrap();
        s.accept(&json!({"id":"a","object":"chat.completion.chunk","choices":[],"usage":{"prompt_tokens":8144,"completion_tokens":2,"total_tokens":8146},"timings":{"predicted_n":2,"predicted_ms":100.0,"predicted_per_second":20.0}})).unwrap();
        let t=s.terminal().unwrap();
        assert_eq!(t.finish_reason,"stop");assert_eq!(t.completion_tokens,2);assert_eq!(t.decode_tokens_per_second,Some(20.0));
    }
    #[tokio::test(flavor = "current_thread")]
    async fn wire_bytes_preserve_unicode_and_crlf() {
        use eventsource_stream::Eventsource;
        use futures_util::StreamExt;
        let cases:Value=serde_json::from_str(include_str!("../../tests/fixtures/stream_contract.json")).unwrap();
        let case=cases.as_array().unwrap().iter().find(|c|c["valid"].as_bool()==Some(true)).unwrap();
        let mut wire=String::from(":synthetic fixture\r\n\r\n");
        for value in case["events"].as_array().unwrap(){
            wire.push_str(&format!("data: {}\r\n\r\n",serde_json::to_string(value).unwrap()));
        }
        wire.push_str("data: [DONE]\r\n\r\n");
        let chunks=futures_util::stream::iter(wire.into_bytes().into_iter().map(|b|Ok::<Vec<u8>,String>(vec![b])));
        let stream=chunks.eventsource();
        tokio::pin!(stream);
        let mut state=Completion::new(8144,16);
        let mut confirmed=false;
        while let Some(event)=stream.next().await {
            let event=event.unwrap();
            if event.data=="[DONE]"{assert!(state.terminal().is_ok());confirmed=true;break}
            state.accept(&serde_json::from_str(&event.data).unwrap()).unwrap();
        }
        assert!(confirmed);
    }
    #[test]
    fn malicious_content_is_bounded() {
        let mut s=Completion::new(8144,16);
        assert!(s.accept(&json!({"id":"a","object":"chat.completion.chunk","choices":[{"index":0,"delta":{"content":"x".repeat(MAX_TEXT+1)},"finish_reason":null}]})).is_err());
    }
    #[test]
    fn decode_speed_is_server_reported_not_chunk_count(){
        let event=json!({"timings":{"predicted_n":4,"predicted_ms":200.0,"predicted_per_second":20.0}});
        assert_eq!(decode_rate(&event,16),Some(20.0));assert_eq!(decode_rate(&event,2),None);
        assert_eq!(decode_rate(&json!({"timings":{"predicted_n":4,"predicted_ms":200.0,"predicted_per_second":1000.0}}),16),None);
        assert_eq!(decode_rate(&json!({}),16),None);
    }
}
