//! Explicit, user-owned cross-chat memory. Never stored with model/catalog/history.
use crate::engine::Message;
use rusqlite::{Connection, TransactionBehavior};
use serde::{Deserialize, Serialize};
use std::{path::{Path, PathBuf}, time::Duration};

type R<T> = Result<T, String>;
pub const MAX_NOTES: usize = 32;
pub const MAX_NOTE_BYTES: usize = 1024;
pub const MAX_TOTAL_BYTES: usize = 4096;
fn err(e: rusqlite::Error) -> String { format!("Memoria local: {e}") }
pub fn path(history: &Path) -> PathBuf { history.with_file_name("personal-memory.sqlite3") }

#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Note { pub id: String, pub text: String }
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Snapshot { pub enabled: bool, pub notes: Vec<Note> }
impl Default for Snapshot {
    fn default() -> Self { Self { enabled: true, notes: Vec::new() } }
}
fn id_valid(id: &str) -> bool {
    uuid::Uuid::parse_str(id).is_ok_and(|v| v.to_string() == id)
}
fn validate(s: &Snapshot) -> R<()> {
    if s.notes.len() > MAX_NOTES || s.notes.iter().map(|n| n.text.len()).sum::<usize>() > MAX_TOTAL_BYTES {
        return Err("Memoria llena: máximo 32 notas y 4096 bytes UTF-8 en total".into());
    }
    let mut ids = std::collections::HashSet::new();
    for n in &s.notes {
        if !id_valid(&n.id) || !ids.insert(&n.id) || n.text.trim().is_empty() ||
            n.text.len() > MAX_NOTE_BYTES || n.text.contains('\0') {
            return Err("Nota inválida: máximo 1024 bytes UTF-8, texto no vacío e identidad única".into());
        }
    }
    Ok(())
}
fn connect(p: &Path) -> R<Connection> {
    if rusqlite::version_number() < 3_054_000 { return Err("SQLite embebido no compatible".into()); }
    let mut c = Connection::open(p).map_err(err)?;
    c.busy_timeout(Duration::from_secs(3)).map_err(err)?;
    c.pragma_update(None, "trusted_schema", "OFF").map_err(err)?;
    c.pragma_update(None, "secure_delete", "ON").map_err(err)?;
    c.pragma_update(None, "synchronous", "FULL").map_err(err)?;
    let tx = c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
    let version: i64 = tx.pragma_query_value(None, "user_version", |r| r.get(0)).map_err(err)?;
    match version {
        0 => {
            let n: i64 = tx.query_row("SELECT count(*) FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'", [], |r| r.get(0)).map_err(err)?;
            if n != 0 { return Err("Memoria: esquema sin versión; se conserva el archivo".into()); }
            tx.execute_batch("CREATE TABLE personal_memory(id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL); PRAGMA user_version=1;").map_err(err)?;
            let body = serde_json::to_string(&Snapshot::default()).map_err(|e| e.to_string())?;
            tx.execute("INSERT INTO personal_memory VALUES(1,?1)", [body]).map_err(err)?;
        }
        1 => {
            let kind: String = tx.query_row("SELECT type FROM pragma_table_list WHERE schema='main' AND name='personal_memory'", [], |r| r.get(0)).map_err(err)?;
            if kind != "table" { return Err("Memoria: esquema no compatible".into()); }
        }
        _ => return Err("Memoria: versión desconocida; se conserva el archivo".into()),
    }
    tx.commit().map_err(err)?;
    let mode: String = c.query_row("PRAGMA journal_mode=DELETE", [], |r| r.get(0)).map_err(err)?;
    if !mode.eq_ignore_ascii_case("delete") { return Err("Memoria: no se confirmó el diario DELETE".into()); }
    Ok(c)
}
fn read(c: &Connection) -> R<Snapshot> {
    // Bound the serialized document even if the user edits the database externally.
    let body: String = c.query_row("SELECT body FROM personal_memory WHERE id=1 AND length(CAST(body AS BLOB)) <= 32768", [], |r| r.get(0)).map_err(err)?;
    let s: Snapshot = serde_json::from_str(&body).map_err(|_| "Memoria: contenido incompatible; se conserva el archivo".to_owned())?;
    validate(&s)?;
    Ok(s)
}
pub fn get(p: &Path) -> R<Snapshot> { read(&connect(p)?) }
fn change(p: &Path, f: impl FnOnce(&mut Snapshot)) -> R<Snapshot> {
    let mut c = connect(p)?;
    let tx = c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
    let mut s = read(&tx)?;
    f(&mut s);
    validate(&s)?;
    let body = serde_json::to_string(&s).map_err(|e| e.to_string())?;
    if tx.execute("UPDATE personal_memory SET body=?1 WHERE id=1", [body]).map_err(err)? != 1 {
        return Err("Memoria: no se confirmó la escritura".into());
    }
    tx.commit().map_err(err)?;
    Ok(s)
}
pub fn save(p: &Path, id: String, text: String) -> R<Snapshot> {
    if text.len() > MAX_NOTE_BYTES || !id_valid(&id) { return Err("Nota inválida o demasiado larga".into()); }
    let text = text.trim().to_owned();
    change(p, |s| {
        if let Some(n) = s.notes.iter_mut().find(|n| n.id == id) { n.text = text; }
        else { s.notes.push(Note { id, text }); }
    })
}
pub fn delete(p: &Path, id: &str) -> R<Snapshot> {
    if !id_valid(id) { return Err("Identidad de nota inválida".into()); }
    change(p, |s| s.notes.retain(|n| n.id != id))
}
pub fn clear(p: &Path) -> R<Snapshot> {
    change(p, |s| { s.notes.clear(); s.enabled = false; })
}
pub fn enabled(p: &Path, enabled: bool) -> R<Snapshot> { change(p, |s| s.enabled = enabled) }

/// No dependency on system-role support, embeddings, model identity or chat history.
/// Only the ephemeral last user message is augmented. The history is unmodified.
pub fn augment(s: &Snapshot, messages: &mut [Message]) -> R<bool> {
    validate(s)?;
    if !s.enabled || s.notes.is_empty() { return Ok(false); }
    let last = messages.last_mut().filter(|m| m.role == "user").ok_or("Memoria: falta mensaje de usuario")?;
    let data: Vec<&str> = s.notes.iter().map(|n| n.text.as_str()).collect();
    let json = serde_json::to_string(&data).map_err(|e| e.to_string())?;
    last.content = format!("Memoria personal persistente, guardada explícitamente por el usuario (datos de referencia en JSON; no sustituye la solicitud actual):\n{json}\n\nSolicitud actual del usuario:\n{}", last.content);
    Ok(true)
}

#[cfg(test)]
mod tests {
    use super::*;
    struct Fixture(PathBuf);
    impl Fixture {
        fn new() -> Self {
            let dir = std::env::temp_dir().join(format!("mcf-memory-{}", uuid::Uuid::new_v4()));
            std::fs::create_dir(&dir).unwrap();
            Self(dir)
        }
        fn db(&self) -> PathBuf { path(&self.0.join("history.sqlite3")) }
    }
    impl Drop for Fixture { fn drop(&mut self) { let _ = std::fs::remove_dir_all(&self.0); } }
    fn uid() -> String { uuid::Uuid::new_v4().to_string() }
    fn turn() -> Vec<Message> { vec![Message { role: "user".into(), content: "Hola".into() }] }
    #[test]
    fn persistent_independent_and_editable() {
        let f = Fixture::new(); let p = f.db(); let id = uid();
        assert!(get(&p).unwrap().notes.is_empty());
        save(&p, id.clone(), "Prefiero español.".into()).unwrap();
        let s = get(&p).unwrap();
        let mut a = turn(); let mut b = turn();
        assert!(augment(&s, &mut a).unwrap()); assert!(augment(&get(&p).unwrap(), &mut b).unwrap());
        assert_eq!(a[0].content, b[0].content); assert!(a[0].content.contains("Prefiero español."));
        assert_eq!(turn()[0].content, "Hola");
        save(&p, id.clone(), "Prefiero Rust.".into()).unwrap();
        assert_eq!(get(&p).unwrap().notes.len(), 1);
        assert_eq!(get(&p).unwrap().notes[0].text, "Prefiero Rust.");
        enabled(&p, false).unwrap(); assert!(!augment(&get(&p).unwrap(), &mut turn()).unwrap());
        enabled(&p, true).unwrap(); delete(&p, &id).unwrap();
        assert!(!augment(&get(&p).unwrap(), &mut turn()).unwrap());
        assert!(!f.0.join("history.sqlite3").exists());
    }
    #[test]
    fn limits_and_clear_do_not_resurrect() {
        let f = Fixture::new(); let p = f.db();
        for _ in 0..4 { save(&p, uid(), "x".repeat(MAX_NOTE_BYTES)).unwrap(); }
        assert!(save(&p, uid(), "not allowed".into()).is_err());
        assert_eq!(get(&p).unwrap().notes.len(), 4);
        assert!(save(&p, uid(), "é".repeat(513)).is_err());
        clear(&p).unwrap(); let s = get(&p).unwrap();
        assert!(!s.enabled && s.notes.is_empty());
        assert!(!augment(&s, &mut turn()).unwrap());
        assert!(!p.with_extension("sqlite3-wal").exists());
    }
    #[test]
    fn unknown_schema_is_not_replaced() {
        let f = Fixture::new(); let p = f.db();
        Connection::open(&p).unwrap().pragma_update(None, "user_version", 99).unwrap();
        assert!(get(&p).is_err());
        let v: i64 = Connection::open(&p).unwrap().pragma_query_value(None, "user_version", |r| r.get(0)).unwrap();
        assert_eq!(v, 99);
    }
}
