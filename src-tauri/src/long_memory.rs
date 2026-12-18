//! User-approved cross-chat memory. SQLite FTS5, no external service or embedding model.
use crate::engine::Message;
use rusqlite::{params, Connection, OptionalExtension, TransactionBehavior};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::{collections::HashSet, path::{Path, PathBuf}, time::{Duration,SystemTime,UNIX_EPOCH}};

type R<T> = Result<T, String>;
#[path="memory_backup.rs"]
mod backup;
pub use backup::{create_backup,list_backups,preview_backup,restore_backup,BackupEntry,BackupPreview};
pub const MAX_NOTES: usize = 2000;
pub const MAX_NOTE_BYTES: usize = 1024;
pub const MAX_TOTAL_BYTES: usize = 512*1024;
pub const TOKEN_BUDGET: usize = 600;
pub const MAX_HITS: usize = 32;
const SCHEMA: &str = include_str!("memory_v2.sql");
const REVISION_SCHEMA: &str = include_str!("memory_v3.sql");
const CANDIDATE_SCHEMA: &str = include_str!("memory_v4.sql");
const TOMBSTONE_SCHEMA:&str=include_str!("memory_v5.sql");
const FORMAL_SCHEMA:&str=include_str!("memory_v6.sql");
const MAX_CANDIDATES:usize=30;
const CANDIDATE_TTL:i64=7*86400;
fn err(e: rusqlite::Error) -> String { format!("Memoria local: {e}") }
fn now() -> i64 { SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default().as_secs() as i64 }
pub fn path(history: &Path) -> PathBuf { history.with_file_name("personal-memory.sqlite3") }
fn default_category() -> String { "general".into() }
fn default_importance() -> u8 { 3 }
fn default_source() -> String { "user".into() }
fn is_false(v: &bool) -> bool { !*v }
fn is_general(v: &String) -> bool { v=="general" }
fn is_default_importance(v: &u8) -> bool { *v==3 }
fn is_user(v: &String) -> bool { v=="user" || v=="migrated" }
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Note {
    pub id: String, pub text: String,
    #[serde(default, skip_serializing_if="is_false")] pub relevant_only: bool,
    #[serde(default="default_category",skip_serializing_if="is_general")] pub category: String,
    #[serde(default="default_importance",skip_serializing_if="is_default_importance")] pub importance: u8,
    #[serde(default="default_source",skip_serializing_if="is_user")] pub source: String,
}
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Candidate {
    pub id:String,pub text:String,pub evidence:String,pub category:String,pub importance:u8,pub confidence:u8,pub origin:String,
}
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Snapshot {
    pub enabled: bool, pub notes: Vec<Note>,
    #[serde(default,skip_serializing_if="is_false")] pub suggestions: bool,
    #[serde(default,skip_serializing_if="is_false")] pub intelligent: bool,
    #[serde(default,skip_serializing_if="Vec::is_empty")] pub candidates:Vec<Candidate>,
}
impl Default for Snapshot { fn default()->Self { Self{enabled:true,notes:Vec::new(),suggestions:false,intelligent:false,candidates:vec![]} } }
fn id_valid(id:&str)->bool { uuid::Uuid::parse_str(id).is_ok_and(|v|v.to_string()==id) }
fn category_valid(s:&str)->bool { matches!(s,"general"|"preferencia"|"perfil"|"proyecto"|"hecho"|"instruccion"|"decision") }
fn validate_note(n:&Note)->R<()> {
    if !id_valid(&n.id)||n.text.trim().is_empty()||n.text.len()>MAX_NOTE_BYTES||n.text.contains('\0')||
       !category_valid(&n.category)||!(1..=5).contains(&n.importance)||!matches!(n.source.as_str(),"user"|"suggested"|"migrated") {
       return Err("Nota inválida: texto, categoría, importancia o identidad".into())
    } Ok(())
}
fn validate(s:&Snapshot)->R<()> {
    if s.notes.len()>MAX_NOTES||s.notes.iter().map(|n|n.text.len()).sum::<usize>()>MAX_TOTAL_BYTES {
        return Err("Memoria llena: máximo 2000 notas / 524288 bytes UTF-8".into())
    }
    let mut ids=HashSet::new();
    for n in &s.notes { validate_note(n)?; if !ids.insert(&n.id){return Err("Identidad duplicada".into())} }
    Ok(())
}
fn fold(s:&str)->String {
    s.to_lowercase().chars().map(|c|match c{'á'=>'a','é'=>'e','í'=>'i','ó'=>'o','ú'|'ü'=>'u',_=>c}).collect()
}
// Preserve order, negation and inner punctuation. Reject duplicates rather than overwrite.
fn norm_hash(s:&str)->String {
    let folded=fold(s);
    let normalized=folded.trim().trim_end_matches(['.','!','?']).split_whitespace().collect::<Vec<_>>().join(" ");
    format!("{:x}",Sha256::digest(normalized.as_bytes()))
}
fn terms(s:&str)->Vec<String> {
    let mut seen=HashSet::new();
    fold(s).split(|c:char|!c.is_alphanumeric())
      .filter(|w| w.chars().count()>=2 && w.chars().count()<=64 &&
       !matches!(*w,"de"|"en"|"la"|"el"|"un"|"es"|"al"|"se"|"lo"|"mi"|"tu"|"su"|"si"|"no"|"of"|"to"|"in"|"is"|"it"|"or"|"an"|"as"|"que"|"con"|"para"|"por"|"las"|"los"|"una"|"del"|"como"|"este"|"esta"|"sobre"|"the"|"and"|"for"|"with"|"what"|"how"|"from"|"mis"|"mas"|"pero"|"muy"))
      .map(str::to_owned).filter(|w|seen.insert(w.clone())).take(24).collect()
}
fn fts_query(s:&str)->Option<String> {
    let t=terms(s);
    (!t.is_empty()).then(||format!("text : ({})",t.iter().map(|w|format!("\"{w}\"*")).collect::<Vec<_>>().join(" OR ")))
}
fn read_legacy(c:&Connection)->R<Snapshot> {
    let body:String=c.query_row("SELECT body FROM personal_memory WHERE id=1 AND length(CAST(body AS BLOB))<=32768",[],|r|r.get(0)).map_err(err)?;
    let s:Snapshot=serde_json::from_str(&body).map_err(|_|"Memoria v1 incompatible; se conserva el archivo".to_owned())?;
    if s.notes.len()>32||s.notes.iter().map(|n|n.text.len()).sum::<usize>()>4096{return Err("Memoria v1 fuera de límites; archivo conservado".into())}
    validate(&s)?;Ok(s)
}
fn insert_note(c:&Connection,n:&Note)->R<()> {
    c.execute("INSERT INTO memories(id,text,category,importance,relevant_only,norm_hash,source,created_at,updated_at) VALUES(?1,?2,?3,?4,?5,?6,?7,?8,?8)",
       params![n.id,n.text,n.category,n.importance,n.relevant_only,norm_hash(&n.text),n.source,now()]).map_err(err)?;
    Ok(())
}
fn verify_schema(c:&Connection)->R<()> {
    for (name,kind) in [("memory_meta","table"),("memories","table"),("memories_fts","virtual"),("memory_usage","table"),("memory_revisions","table"),("memory_vectors","table"),("memory_candidates","table"),("memory_tombstones","table"),("memory_schema_migrations","table"),("memory_formal_current","table"),("memory_formal_history","table")] {
        let actual:String=c.query_row("SELECT type FROM pragma_table_list WHERE schema='main' AND name=?1",[name],|r|r.get(0)).map_err(err)?;
        if actual!=kind{return Err("Esquema de memoria incompatible; se conserva el archivo".into())}
    }
    let triggers:i64=c.query_row("SELECT count(*) FROM sqlite_schema WHERE type='trigger' AND name IN ('memories_ai','memories_ad','memories_au')",[],|r|r.get(0)).map_err(err)?;
    let all:i64=c.query_row("SELECT count(*) FROM sqlite_schema WHERE type='trigger'",[],|r|r.get(0)).map_err(err)?;
    if triggers!=3||all!=3{return Err("Triggers de memoria incompatibles".into())}
    let sec:i64=c.query_row("SELECT v FROM memories_fts_config WHERE k='secure-delete'",[],|r|r.get(0)).map_err(err)?;
    if sec!=1{return Err("Borrado seguro FTS no confirmado".into())}
    let keys:i64=c.pragma_query_value(None,"foreign_keys",|r|r.get(0)).map_err(err)?;
    if keys!=1{return Err("Claves foráneas de memoria no activadas".into())}
    let sha:String=c.query_row("SELECT sha256 FROM memory_schema_migrations WHERE version=6",[],|r|r.get(0)).map_err(err)?;
    if sha!=formal_schema_checksum(){return Err("Checksum de migración formal incompatible".into())}
    Ok(())
}
fn connect(p:&Path)->R<Connection> {
    if rusqlite::version_number()<3_054_000{return Err("SQLite embebido no compatible".into())}
    let mut c=Connection::open(p).map_err(err)?;
    c.busy_timeout(Duration::from_secs(3)).map_err(err)?;
    for (k,v) in [("trusted_schema","OFF"),("secure_delete","ON"),("synchronous","FULL"),("foreign_keys","ON")] {c.pragma_update(None,k,v).map_err(err)?;}
    // Refuse unknown versions before changing journal mode or schema.
    let v:i64=c.pragma_query_value(None,"user_version",|r|r.get(0)).map_err(err)?;
    if !(0..=6).contains(&v){return Err("Memoria: versión desconocida; se conserva el archivo".into())}
    let mode:String=c.query_row("PRAGMA journal_mode=DELETE",[],|r|r.get(0)).map_err(err)?;
    if !mode.eq_ignore_ascii_case("delete"){return Err("Memoria: no se confirmó el diario DELETE".into())}
    let tx=c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
    let version:i64=tx.pragma_query_value(None,"user_version",|r|r.get(0)).map_err(err)?;
    match version {
       0=>{
          let n:i64=tx.query_row("SELECT count(*) FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'",[],|r|r.get(0)).map_err(err)?;
          if n!=0{return Err("Memoria: esquema sin versión; se conserva el archivo".into())}
          tx.execute_batch(SCHEMA).map_err(err)?;
          tx.pragma_update(None,"user_version",2).map_err(err)?;
       }
       1=>{
          let kind:String=tx.query_row("SELECT type FROM pragma_table_list WHERE schema='main' AND name='personal_memory'",[],|r|r.get(0)).map_err(err)?;
          if kind!="table"{return Err("Memoria v1: esquema no compatible".into())}
          let old=read_legacy(&tx)?;
          tx.execute_batch(SCHEMA).map_err(err)?;
          // Preserve every UUID, text, scope, and duplicate; no conflict-ignore migration.
          for mut n in old.notes {n.source="migrated".into();insert_note(&tx,&n)?;}
          tx.execute("UPDATE memory_meta SET v=?1 WHERE k='enabled'",[old.enabled]).map_err(err)?;
          tx.execute("INSERT INTO memories_fts(memories_fts,rank) VALUES('integrity-check',1)",[]).map_err(err)?;
          tx.execute("DROP TABLE personal_memory",[]).map_err(err)?;
          tx.pragma_update(None,"user_version",2).map_err(err)?;
       }
       2|3|4|5|6=>{},
       _=>return Err("Memoria: versión desconocida; se conserva el archivo".into())
    }
    if version<3 {tx.execute_batch(REVISION_SCHEMA).map_err(err)?;tx.pragma_update(None,"user_version",3).map_err(err)?;}
    if version<4 {tx.execute_batch(CANDIDATE_SCHEMA).map_err(err)?;tx.pragma_update(None,"user_version",4).map_err(err)?;}
    if version<5 {tx.execute_batch(TOMBSTONE_SCHEMA).map_err(err)?;tx.pragma_update(None,"user_version",5).map_err(err)?;}
    if version<6 {
        tx.execute_batch(FORMAL_SCHEMA).map_err(err)?;
        let ts=formal_clock()?;
        tx.execute("INSERT INTO memory_schema_migrations(version,sha256,applied_at) VALUES(6,?1,?2)",params![formal_schema_checksum(),ts]).map_err(err)?;
        // Backfill only approved live notes. Legacy revision timestamps cannot
        // establish formal knowledge before this migration; do not invent it.
        let notes=read(&tx)?.notes;
        for note in notes {formal_insert(&tx,&note,ts)?;}
        let integrity:Option<String>=tx.query_row("SELECT \"table\" FROM pragma_foreign_key_check LIMIT 1",[],|r|r.get(0)).optional().map_err(err)?;
        if integrity.is_some(){return Err("Integridad referencial no confirmada después de migrar memoria".into())}
        tx.pragma_update(None,"user_version",6).map_err(err)?;
    }
    verify_schema(&tx)?;
    tx.execute("DELETE FROM memory_candidates WHERE created_at<=?1",[now()-CANDIDATE_TTL]).map_err(err)?;
    tx.commit().map_err(err)?;Ok(c)
}
fn row_note(r:&rusqlite::Row<'_>)->rusqlite::Result<Note> {
    Ok(Note{id:r.get(0)?,text:r.get(1)?,category:r.get(2)?,importance:r.get(3)?,relevant_only:r.get(4)?,source:r.get(5)?})
}
const COLS:&str="id,text,category,importance,relevant_only,source";
fn meta(c:&Connection,key:&str)->R<bool> {c.query_row("SELECT v FROM memory_meta WHERE k=?1",[key],|r|r.get(0)).map_err(err)}
fn read(c:&Connection)->R<Snapshot> {
    let (count,bytes):(i64,i64)=c.query_row("SELECT count(*),coalesce(sum(length(CAST(text AS BLOB))),0) FROM memories",[],|r|Ok((r.get(0)?,r.get(1)?))).map_err(err)?;
    if count>MAX_NOTES as i64||bytes>MAX_TOTAL_BYTES as i64{return Err("Memoria llena: máximo 2000 notas / 524288 bytes UTF-8".into())}
    let mut st=c.prepare(&format!("SELECT {COLS} FROM memories ORDER BY rowid")).map_err(err)?;
    let notes=st.query_map([],row_note).map_err(err)?.collect::<Result<Vec<_>,_>>().map_err(err)?;
    let s=Snapshot{enabled:meta(c,"enabled")?,suggestions:meta(c,"suggestions")?,intelligent:meta(c,"intelligent")?,notes,candidates:read_candidates(c)?};
    validate(&s)?;Ok(s)
}
pub fn get(p:&Path)->R<Snapshot>{read(&connect(p)?)}
/// Exact-source SHA-256, deliberately separate from the normalization hash
/// used for deduplication. A changed byte invalidates the formal observation.
fn exact_sha(text:&str)->String {format!("{:x}",Sha256::digest(text.as_bytes()))}
// Git checkout line endings can vary between Linux and Windows; canonicalize
// migration source to LF before computing the stored script checksum.
fn formal_schema_checksum()->String {exact_sha(&FORMAL_SCHEMA.replace("\r\n","\n"))}
fn formal_clock()->R<i64>{
    let elapsed=SystemTime::now().duration_since(UNIX_EPOCH).map_err(|_|"Reloj fuera de rango")?;
    i64::try_from(elapsed.as_micros()).map_err(|_|"Reloj fuera de rango".into())
}
/// Only this bounded native extractor can supply an encoded claim. Ambiguous
/// and unsupported source notes stay approved notes, never invented facts.
fn formal_payload(text:&str)->R<Option<String>>{
    use crate::memory_formal::{compile_literal,Resolution};
    match compile_literal(text){
        Resolution::Resolved(claim)=>serde_json::to_string(&claim).map(Some).map_err(|_|"No se pudo codificar proposición formal".into()),
        _=>Ok(None),
    }
}
fn formal_insert(c:&Connection,n:&Note,known_from:i64)->R<()> {
    // All callers operate in the same IMMEDIATE transaction as the canonical
    // approved-note insertion, revision, recovery, or schema migration.
    c.execute("INSERT INTO memory_formal_current(memory_id,source_sha256,claim_json,extractor,schema_version,known_from,valid_from,valid_to) VALUES(?1,?2,?3,'mcf-literal-formal-v1',1,?4,NULL,NULL)",
        params![n.id,exact_sha(&n.text),formal_payload(&n.text)?,known_from]).map_err(err)?;
    Ok(())
}
fn formal_verify_current(c:&Connection,n:&Note)->R<i64>{
    let row:(String,Option<String>,String,i64,i64,Option<i64>,Option<i64>)=c.query_row(
        "SELECT source_sha256,claim_json,extractor,schema_version,known_from,valid_from,valid_to FROM memory_formal_current WHERE memory_id=?1",
        [&n.id],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?,r.get(5)?,r.get(6)?))).map_err(err)?;
    // Recompile and compare canonical encoding; deserialization alone cannot
    // prove that the saved proposition corresponds to this exact evidence.
    if row.0!=exact_sha(&n.text)||row.1!=formal_payload(&n.text)?||row.2!="mcf-literal-formal-v1"||row.3!=1||row.4<0||row.5.is_some()||row.6.is_some(){
        return Err("Integridad de observación formal no confirmada".into())
    }
    Ok(row.4)
}
fn formal_archive(c:&Connection,old:&Note,revision_id:&str)->R<i64>{
    let from=formal_verify_current(c,old)?;
    let end=formal_clock()?.max(from.checked_add(1).ok_or("Tiempo formal fuera de rango")?);
    // A single boundary closes the old known interval and opens its successor.
    // History depends on the canonical revision and disappears on its deletion.
    let changed=c.execute("INSERT INTO memory_formal_history(revision_id,source_sha256,claim_json,extractor,schema_version,known_from,known_to,valid_from,valid_to)
        SELECT ?1,source_sha256,claim_json,extractor,schema_version,known_from,?2,valid_from,valid_to FROM memory_formal_current WHERE memory_id=?3",
        params![revision_id,end,old.id]).map_err(err)?;
    if changed!=1{return Err("No se pudo archivar observación formal".into())}
    Ok(end)
}
/// Formal query of approved *current* observations only. Never promotes a
/// hypothesis. The read snapshot and all source-binding checks execute together;
/// a disabled memory or corrupt source fails closed. Historical or unqualified
/// validity is not represented as proof about a different world-time point.
pub fn formal_assess(p:&Path,hypothesis:&str)->R<crate::memory_formal::Assessment>{
    let mut c=connect(p)?;
    let tx=c.transaction_with_behavior(TransactionBehavior::Deferred).map_err(err)?;
    let snapshot=read(&tx)?;
    if !snapshot.enabled{return Ok(crate::memory_formal::Assessment::disabled())}
    let mut notes=Vec::with_capacity(snapshot.notes.len());
    for n in snapshot.notes {
        formal_verify_current(&tx,&n)?;
        notes.push((n.id,n.text));
    }
    let assessment=crate::memory_formal::assess_notes(&notes,hypothesis);
    tx.commit().map_err(err)?;
    Ok(assessment)
}
/// Explicit user-initiated lookup against a single approved snapshot. No model,
/// no automatic injection and no partial result when any obligation fails.
#[derive(Serialize)]
pub struct TypedLookup {pub status:&'static str,pub notes:Vec<Note>}
pub fn lookup_typed(p:&Path,query:&str)->R<TypedLookup>{
    let mut c=connect(p)?;
    let tx=c.transaction_with_behavior(TransactionBehavior::Deferred).map_err(err)?;
    let snapshot=read(&tx)?;
    tx.commit().map_err(err)?;
    let pairs=snapshot.notes.iter().map(|n|(n.id.clone(),n.text.clone())).collect::<Vec<_>>();
    let evidence=crate::memory_intelligence::shadow_lookup(query,snapshot.enabled,&pairs);
    let notes=if evidence.status=="evidence"{
        snapshot.notes.into_iter().filter(|n|evidence.ids.contains(&n.id)).collect()
    }else{vec![]};
    Ok(TypedLookup{status:evidence.status,notes})
}

fn change(p:&Path,f:impl FnOnce(&Connection)->R<()>)->R<Snapshot>{
    let mut c=connect(p)?;let tx=c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
    f(&tx)?;let s=read(&tx)?;tx.commit().map_err(err)?;Ok(s)
}
fn note_by_id(c:&Connection,id:&str)->R<Option<Note>>{
    c.query_row(&format!("SELECT {COLS} FROM memories WHERE id=?1"),[id],row_note).optional().map_err(err)
}
fn save_note(c:&Connection,n:&Note,old:Option<&Note>)->R<()> {
    save_note_at(c,n,old,None)
}
fn save_note_at(c:&Connection,n:&Note,old:Option<&Note>,boundary:Option<i64>)->R<()> {
    validate_note(n)?;
    if old.is_none_or(|x|x.text!=n.text) {
        let exists:bool=c.query_row("SELECT EXISTS(SELECT 1 FROM memories WHERE norm_hash=?1 AND id<>?2)",params![norm_hash(&n.text),n.id],|r|r.get(0)).map_err(err)?;
        if exists{return Err("Nota duplicada: revisa la existente; no se sobrescribió nada".into())}
    }
    if let Some(prior)=old {
        formal_verify_current(c,prior)?;
        c.execute("UPDATE memories SET text=?2,category=?3,importance=?4,relevant_only=?5,norm_hash=?6,source=?7,updated_at=?8 WHERE id=?1",params![n.id,n.text,n.category,n.importance,n.relevant_only,norm_hash(&n.text),n.source,now()]).map_err(err)?;
        // Historical receipts refer to the former contents; don't misattribute edited text.
        if old.is_some_and(|x|x.text!=n.text){c.execute("DELETE FROM memory_usage WHERE memory_id=?1",[&n.id]).map_err(err)?;c.execute("DELETE FROM memory_vectors WHERE memory_id=?1",[&n.id]).map_err(err)?;}
        if old.is_some_and(|x|x.text!=n.text) {
            // Ordinary direct edits do not archive old text. Revision operations
            // explicitly copy its derived observation before reaching this path.
            let prior:i64=c.query_row("SELECT known_from FROM memory_formal_current WHERE memory_id=?1",[&n.id],|r|r.get(0)).map_err(err)?;
            c.execute("DELETE FROM memory_formal_current WHERE memory_id=?1",[&n.id]).map_err(err)?;
            let minimum=prior.checked_add(1).ok_or("Tiempo formal fuera de rango")?;
            let start=match boundary {
                Some(at) if at>=minimum=>at,
                Some(_)=>return Err("Intervalo formal no monotónico".into()),
                None=>formal_clock()?.max(minimum),
            };
            formal_insert(c,n,start)?;
        }
        Ok(())
    }else{
        insert_note(c,n)?;
        formal_insert(c,n,formal_clock()?)
    }
}
// v5 stores SHA-256 digests only. Domain separation avoids aliasing the
// existing raw-text and stable-ID domains. No second store, schema or model.
fn typed_forget_hash(text:&str)->Option<String>{
    crate::memory_intelligence::typed_forget_key(text).map(|key|
        format!("{:x}",Sha256::digest(format!("MCF-typed-forget-v1\0{key}").as_bytes())))
}
/// Explicitly known equivalent propositions need not be proposed or saved
/// twice by the assistant. Manual independent notes remain under user control.
fn typed_active_equivalent(c:&Connection,text:&str,exclude:Option<&str>)->R<bool>{
    let Some(key)=crate::memory_intelligence::typed_forget_key(text) else{return Ok(false)};
    let mut stmt=c.prepare("SELECT id,text FROM memories").map_err(err)?;
    let rows=stmt.query_map([],|r|Ok((r.get::<_,String>(0)?,r.get::<_,String>(1)?))).map_err(err)?;
    for row in rows{
        let (id,stored)=row.map_err(err)?;
        if Some(id.as_str())!=exclude&&crate::memory_intelligence::typed_forget_key(&stored).as_deref()==Some(key.as_str()){return Ok(true)}
    }
    Ok(false)
}
/// Equivalent literal syntax, languages and exact unit quantities share this
/// domain-separated digest. Keeps modality, polarity, entity and predicate
/// distinct. No plaintext claim is retained in the tombstone table.
fn formal_forget_hash(text:&str)->R<Option<String>>{
    Ok(formal_payload(text)?.map(|json|exact_sha(&format!("MCF-formal-forget-v1\0{json}"))))
}
fn tombstoned(c:&Connection,text:&str)->R<bool>{
    c.query_row("SELECT EXISTS(SELECT 1 FROM memory_tombstones WHERE norm_hash IN (?1,?2,?3))",params![norm_hash(text),typed_forget_hash(text),formal_forget_hash(text)?],|r|r.get(0)).map_err(err)
}
// A removed stable ID must also block older backups containing pre-edit text.
// Domain separation keeps this digest distinct from normalized text hashes.
fn removed_id_hash(id:&str)->String {
    format!("{:x}",Sha256::digest(format!("MCF-removed-note-id-v1\0{id}").as_bytes()))
}
fn forget_id(c:&Connection,id:&str)->R<()>{
    c.execute("INSERT OR IGNORE INTO memory_tombstones(norm_hash,deleted_at) VALUES(?1,?2)",params![removed_id_hash(id),now()]).map_err(err)?;
    Ok(())
}
fn forgotten_id(c:&Connection,id:&str)->R<bool>{
    c.query_row("SELECT EXISTS(SELECT 1 FROM memory_tombstones WHERE norm_hash=?1)",[removed_id_hash(id)],|r|r.get(0)).map_err(err)
}
fn forget_text(c:&Connection,text:&str)->R<()>{
    c.execute("INSERT OR IGNORE INTO memory_tombstones(norm_hash,deleted_at) VALUES(?1,?2)",params![norm_hash(text),now()]).map_err(err)?;
    for hash in [typed_forget_hash(text),formal_forget_hash(text)?].into_iter().flatten(){
        c.execute("INSERT OR IGNORE INTO memory_tombstones(norm_hash,deleted_at) VALUES(?1,?2)",params![hash,now()]).map_err(err)?;
    }
    Ok(())
}
/// Legacy explicit-rule suggestions also respect forgetting before display.
pub fn suggestion_allowed(p:&Path,text:&str)->R<bool>{
    if !crate::memory_intelligence::eligible(text)||!crate::memory_intelligence::durable_assertion(text){return Ok(false)}
    let c=connect(p)?;
    Ok(meta(&c,"enabled")?&&meta(&c,"suggestions")?&&!tombstoned(&c,text)?)
}
pub fn save(p:&Path,id:String,text:String,relevant_only:Option<bool>,category:Option<String>,importance:Option<u8>,source:Option<String>)->R<Snapshot>{
    if !id_valid(&id)||text.len()>MAX_NOTE_BYTES{return Err("Nota inválida o demasiado larga".into())}
    change(p,|c|{
        let old=note_by_id(c,&id)?;
        if old.is_none()&&forgotten_id(c,&id)?{return Err("Identidad de recuerdo eliminada: crea una nota con una identidad nueva.".into())}
        let n=Note{id,text:text.trim().into(),relevant_only:relevant_only.unwrap_or_else(||old.as_ref().is_some_and(|n|n.relevant_only)),category:category.unwrap_or_else(||old.as_ref().map(|n|n.category.clone()).unwrap_or_else(default_category)),importance:importance.unwrap_or_else(||old.as_ref().map(|n|n.importance).unwrap_or(3)),source:source.unwrap_or_else(||old.as_ref().map(|n|n.source.clone()).unwrap_or_else(default_source))};
        // A new legacy rule suggestion must still be authorized at commit time.
        // An existing approved note (even one originally suggested) remains
        // manually editable while paused. GGUF proposals use approve_candidate.
        if old.is_none() && n.source=="suggested" && (!meta(c,"enabled")? || !meta(c,"suggestions")?) {
            return Err("Sugerencias de memoria desactivadas; escribe una nota manualmente si deseas guardarla.".into())
        }
        if old.is_none()&&n.source=="suggested"&&typed_active_equivalent(c,&n.text,None)?{return Err("Ya existe un recuerdo equivalente; revisa el actual.".into())}
        if tombstoned(c,&n.text)?{
            if n.source!="user"{return Err("Recuerdo olvidado: para volver a crearlo, escribe una nota manualmente.".into())}
            c.execute("DELETE FROM memory_tombstones WHERE norm_hash IN (?1,?2,?3)",params![norm_hash(&n.text),typed_forget_hash(&n.text),formal_forget_hash(&n.text)?]).map_err(err)?;
        }
        save_note(c,&n,old.as_ref())
    })
}
pub fn delete(p:&Path,id:&str)->R<Snapshot>{
    if !id_valid(id){return Err("Identidad de nota inválida".into())}
    change(p,|c|{
        if let Some(note)=note_by_id(c,id)?{
            forget_text(c,&note.text)?;forget_id(c,id)?;
            let mut st=c.prepare("SELECT text FROM memory_revisions WHERE memory_id=?1").map_err(err)?;
            let previous=st.query_map([id],|r|r.get::<_,String>(0)).map_err(err)?.collect::<Result<Vec<_>,_>>().map_err(err)?;
            for text in previous{forget_text(c,&text)?;}
        }
        c.execute("DELETE FROM memories WHERE id=?1",[id]).map_err(err)?;
        c.execute("DELETE FROM memory_candidates",[]).map_err(err)?;Ok(())
    })
}
pub fn clear(p:&Path)->R<Snapshot>{
    change(p,|c|{
        // Revocation survives clearing the live database. Older portable
        // backups and automated extraction cannot silently resurrect content.
        // Digests are sensitive metadata, not anonymization or physical erasure.
        // Record current and archived sources in the same transaction as deletion.
        {
            let mut stmt=c.prepare("SELECT id,text FROM memories UNION ALL SELECT revision_id,text FROM memory_revisions").map_err(err)?;
            let rows=stmt.query_map([],|r|Ok((r.get::<_,String>(0)?,r.get::<_,String>(1)?))).map_err(err)?;
            for row in rows {let (id,text)=row.map_err(err)?;forget_id(c,&id)?;forget_text(c,&text)?;}
        }
        c.execute_batch("DELETE FROM memory_usage; DELETE FROM memory_candidates; DELETE FROM memories; UPDATE memory_meta SET v=0; INSERT INTO memories_fts(memories_fts,rank) VALUES('integrity-check',1);").map_err(err)?;
        Ok(())
    })
}
pub fn enabled(p:&Path,value:bool)->R<Snapshot>{change(p,|c|{c.execute("UPDATE memory_meta SET v=?1 WHERE k='enabled'",[value]).map_err(err)?;if !value{c.execute("DELETE FROM memory_candidates",[]).map_err(err)?;}Ok(())})}
pub fn suggestions(p:&Path,value:bool)->R<Snapshot>{change(p,|c|{c.execute("UPDATE memory_meta SET v=?1 WHERE k='suggestions'",[value]).map_err(err)?;Ok(())})}
pub fn intelligent(p:&Path,value:bool)->R<Snapshot>{change(p,|c|{c.execute("UPDATE memory_meta SET v=?1 WHERE k='intelligent'",[value]).map_err(err)?;if !value{c.execute("DELETE FROM memory_candidates",[]).map_err(err)?;}Ok(())})}
pub fn extraction_enabled(p:&Path)->R<bool>{let c=connect(p)?;Ok(meta(&c,"enabled")?&&meta(&c,"intelligent")?)}
#[derive(Serialize)]
pub struct Revision{pub revision_id:String,pub memory_id:String,pub text:String,pub category:String,pub importance:u8,pub relevant_only:bool,pub revised_at:i64}
pub fn revisions(p:&Path,id:&str)->R<Vec<Revision>>{
    if !id_valid(id){return Err("Identidad de nota inválida".into())}
    let c=connect(p)?;let mut st=c.prepare("SELECT revision_id,memory_id,text,category,importance,relevant_only,revised_at FROM memory_revisions WHERE memory_id=?1 ORDER BY revised_at DESC,rowid DESC").map_err(err)?;
    let rows=st.query_map([id],|r|Ok(Revision{revision_id:r.get(0)?,memory_id:r.get(1)?,text:r.get(2)?,category:r.get(3)?,importance:r.get(4)?,relevant_only:r.get(5)?,revised_at:r.get(6)?})).map_err(err)?;
    rows.collect::<Result<Vec<_>,_>>().map_err(err)
}
pub fn delete_revision(p:&Path,id:&str)->R<Snapshot>{
    if !id_valid(id){return Err("Identidad de revisión inválida".into())}
    change(p,|c|{
        if let Some(text)=c.query_row("SELECT text FROM memory_revisions WHERE revision_id=?1",[id],|r|r.get::<_,String>(0)).optional().map_err(err)?{forget_text(c,&text)?;}
        c.execute("DELETE FROM memory_revisions WHERE revision_id=?1",[id]).map_err(err)?;
        c.execute("DELETE FROM memory_candidates",[]).map_err(err)?;Ok(())
    })
}
/// Explicit user-approved revision. Preserve prior text outside FTS; never resurrect it.
pub fn revise(p:&Path,id:&str,expected:&str,text:&str,category:String,importance:u8,relevant_only:bool)->R<Snapshot>{
    if !id_valid(id)||text.len()>MAX_NOTE_BYTES{return Err("Revisión inválida".into())}
    change(p,|c|revise_note(c,id,expected,text,category,importance,relevant_only))
}
fn revise_note(c:&Connection,id:&str,expected:&str,text:&str,category:String,importance:u8,relevant_only:bool)->R<()> {
        let old=note_by_id(c,id)?.ok_or("Recuerdo ausente")?;
        if old.text!=expected{return Err("El recuerdo cambió; vuelve a revisar".into())}
        let mut n=old.clone();n.text=text.trim().into();n.category=category;n.importance=importance;n.relevant_only=relevant_only;
        validate_note(&n)?;
        if old.text==n.text{return Err("No hay cambio de texto que revisar".into())}
        let (count,bytes):(i64,i64)=c.query_row("SELECT count(*),coalesce(sum(length(CAST(text AS BLOB))),0) FROM memory_revisions",[],|r|Ok((r.get(0)?,r.get(1)?))).map_err(err)?;
        if count>=MAX_NOTES as i64||bytes+old.text.len() as i64>MAX_TOTAL_BYTES as i64{return Err("Historial de revisiones lleno; elimina revisiones antes de continuar".into())}
        let revision_id=uuid::Uuid::new_v4().to_string();
        c.execute("INSERT INTO memory_revisions(revision_id,memory_id,text,category,importance,relevant_only,revised_at) VALUES(?1,?2,?3,?4,?5,?6,?7)",params![revision_id,old.id,old.text,old.category,old.importance,old.relevant_only,now()]).map_err(err)?;
        let boundary=formal_archive(c,&old,&revision_id)?;
        save_note_at(c,&n,Some(&old),Some(boundary))
}
/// Restore one explicitly selected archived version; archive the current text,
/// consume the restored entry, and invalidate retrieval receipts in one transaction.
pub fn restore_revision(p:&Path,id:&str,revision_id:&str,expected:&str)->R<Snapshot>{
    if !id_valid(id)||!id_valid(revision_id){return Err("Identidad inválida".into())}
    change(p,|c|{
        let row:(String,String,u8,bool)=c.query_row("SELECT text,category,importance,relevant_only FROM memory_revisions WHERE revision_id=?1 AND memory_id=?2",params![revision_id,id],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?))).map_err(err)?;
        // Remove first inside the transaction so capacity is not exceeded unnecessarily.
        c.execute("DELETE FROM memory_revisions WHERE revision_id=?1",[revision_id]).map_err(err)?;
        revise_note(c,id,expected,&row.0,row.1,row.2,row.3)?;
        c.execute("DELETE FROM memory_candidates",[]).map_err(err)?;Ok(())
    })
}
fn read_candidates(c:&Connection)->R<Vec<Candidate>>{
    let mut st=c.prepare("SELECT id,text,evidence,category,importance,confidence,origin FROM memory_candidates WHERE created_at>?1 ORDER BY rowid LIMIT 30").map_err(err)?;
    let rows=st.query_map([now()-CANDIDATE_TTL],|r|Ok(Candidate{id:r.get(0)?,text:r.get(1)?,evidence:r.get(2)?,category:r.get(3)?,importance:r.get(4)?,confidence:r.get(5)?,origin:r.get(6)?})).map_err(err)?;
    rows.collect::<Result<Vec<_>,_>>().map_err(err)
}
/// The parser has verified evidence against the current user text. Store bounded drafts
/// only, in a separate table, and never silently evict an outstanding decision.
pub fn stage_candidates(p:&Path,items:&[crate::memory_intelligence::Proposal],origin:&str)->R<Vec<Candidate>>{
    let mut c=connect(p)?;let tx=c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
    if !meta(&tx,"enabled")?||!meta(&tx,"intelligent")?{return Ok(vec![])}
    let mut count=read_candidates(&tx)?.len();
    for item in items.iter().take(3){
        if count>=MAX_CANDIDATES{break}
        if tombstoned(&tx,&item.text)?||tombstoned(&tx,&item.evidence)?||typed_active_equivalent(&tx,&item.text,None)?{continue}
        let hash=norm_hash(&item.text);
        let exists:bool=tx.query_row("SELECT EXISTS(SELECT 1 FROM memories WHERE norm_hash=?1 UNION ALL SELECT 1 FROM memory_candidates WHERE norm_hash=?1)",[&hash],|r|r.get(0)).map_err(err)?;
        if exists{continue}
        count+=tx.execute("INSERT INTO memory_candidates(id,text,evidence,category,importance,confidence,origin,norm_hash,created_at) VALUES(?1,?2,?3,?4,?5,?6,?7,?8,?9)",params![uuid::Uuid::new_v4().to_string(),item.text,item.evidence,item.category,item.importance,item.confidence,origin,hash,now()]).map_err(err)?;
    }
    let rows=read_candidates(&tx)?;tx.commit().map_err(err)?;Ok(rows)
}
pub fn dismiss_candidate(p:&Path,id:&str)->R<Snapshot>{
    if !id_valid(id){return Err("Identidad de propuesta inválida".into())}
    change(p,|c|{c.execute("DELETE FROM memory_candidates WHERE id=?1",[id]).map_err(err)?;Ok(())})
}
/// A single explicit approval creates a note OR revises the selected current note.
pub fn approve_candidate(p:&Path,candidate:&str,target:Option<(&str,&str)>,text:&str,category:String,importance:u8,relevant_only:bool)->R<Snapshot>{
    if !id_valid(candidate)||text.len()>MAX_NOTE_BYTES{return Err("Propuesta inválida".into())}
    change(p,|c|{
        if !meta(c,"enabled")?||!meta(c,"intelligent")?{return Err("Análisis de memoria desactivado".into())}
        let (original,evidence):(String,String)=c.query_row("SELECT text,evidence FROM memory_candidates WHERE id=?1 AND created_at>?2",params![candidate,now()-CANDIDATE_TTL],|r|Ok((r.get(0)?,r.get(1)?))).optional().map_err(err)?.ok_or("Propuesta ausente, expirada o resuelta")?;
        if tombstoned(c,&original)?||tombstoned(c,&evidence)?||tombstoned(c,text)?{return Err("Recuerdo olvidado: sólo una nueva nota manual puede reintroducirlo.".into())}
        if typed_active_equivalent(c,text,target.map(|(id,_)|id))?{return Err("Ya existe un recuerdo equivalente; revisa el actual.".into())}
        if c.execute("DELETE FROM memory_candidates WHERE id=?1 AND created_at>?2",params![candidate,now()-CANDIDATE_TTL]).map_err(err)?!=1{return Err("Propuesta ausente, expirada o resuelta".into())}
        if let Some((id,expected))=target{
            if !id_valid(id){return Err("Identidad de nota inválida".into())}
            revise_note(c,id,expected,text,category,importance,relevant_only)
        }else{
            let n=Note{id:uuid::Uuid::new_v4().to_string(),text:text.trim().into(),category,importance,relevant_only,source:"suggested".into()};
            save_note(c,&n,None)
        }
    })
}
/// Compare lexical neighbors PLUS recent notes in the same category, even with no
/// shared words. These are candidates for review, never automatic conflicts.
pub fn review_neighbors(p:&Path,text:&str,category:&str,exclude:Option<&str>)->R<Vec<Note>>{
    if text.len()>MAX_NOTE_BYTES||!category_valid(category){return Err("Consulta inválida".into())}
    let c=connect(p)?;let mut out=vec![];
    for (n,_) in ranked(&c,text,false,None)?{if Some(n.id.as_str())!=exclude{out.push(n);if out.len()==4{break}}}
    let mut st=c.prepare(&format!("SELECT {COLS} FROM memories WHERE category=?1 ORDER BY updated_at DESC,rowid DESC LIMIT 12")).map_err(err)?;
    for n in st.query_map([category],row_note).map_err(err)?{
        let n=n.map_err(err)?;if Some(n.id.as_str())!=exclude&&!out.iter().any(|x|x.id==n.id){out.push(n);if out.len()==8{break}}
    }
    Ok(out)
}
pub fn current_note(p:&Path,id:&str)->R<Note>{if !id_valid(id){return Err("Identidad de nota inválida".into())}note_by_id(&connect(p)?,id)?.ok_or("Recuerdo ausente".into())}
pub fn merge(p:&Path,keep:&str,remove:&str,text:&str)->R<Snapshot>{
    if keep==remove||!id_valid(keep)||!id_valid(remove)||text.len()>MAX_NOTE_BYTES{return Err("Fusión inválida".into())}
    change(p,|c|{
        let old=note_by_id(c,keep)?.ok_or("Nota principal ausente")?;
        let other=note_by_id(c,remove)?.ok_or("Nota secundaria ausente")?;
        let mut n=old.clone();n.text=text.trim().into();validate_note(&n)?;
        // The user supplies the final text; both rows are preserved on any error.
        c.execute("UPDATE memory_revisions SET memory_id=?1 WHERE memory_id=?2",params![old.id,other.id]).map_err(err)?;
        forget_id(c,&other.id)?;c.execute("DELETE FROM memories WHERE id=?1",[&other.id]).map_err(err)?;c.execute("DELETE FROM memory_candidates",[]).map_err(err)?;
        save_note(c,&n,Some(&old))
    })
}
fn ranked(c:&Connection,query:&str,only_relevant:bool,category:Option<&str>)->R<Vec<(Note,f64)>>{
    ranked_with_limit(c,query,only_relevant,category,64)
}
fn ranked_with_limit(c:&Connection,query:&str,only_relevant:bool,category:Option<&str>,limit:usize)->R<Vec<(Note,f64)>>{
    let Some(q)=fts_query(query) else{return Ok(vec![])};
    let sql="SELECT m.id,m.text,m.category,m.importance,m.relevant_only,m.source,bm25(memories_fts,1.0,0.15),m.updated_at,m.use_count FROM memories_fts JOIN memories m ON m.rowid=memories_fts.rowid WHERE memories_fts MATCH ?1 AND (?2=0 OR m.relevant_only=1) AND (?3 IS NULL OR m.category=?3) ORDER BY bm25(memories_fts),m.rowid LIMIT ?4";
    let mut st=c.prepare(sql).map_err(err)?;
    let rows=st.query_map(params![q,only_relevant,category,limit as i64],|r|Ok((row_note(r)?,r.get::<_,f64>(6)?,r.get::<_,i64>(7)?,r.get::<_,i64>(8)?))).map_err(err)?;
    let mut result=Vec::new();
    for row in rows {
        let (n,b,updated,uses)=row.map_err(err)?;validate_note(&n)?;
        let recency=(-(now().saturating_sub(updated).max(0) as f64)/7_776_000.0).exp();
        // Relevance remains dominant, metadata only boosts actual lexical matches.
        let score=(-b).max(0.0)*(1.0+0.10*(n.importance as f64-1.0)+0.10*recency+0.05*(uses.max(0) as f64).ln_1p().min(4.0));
        result.push((n,score));
    }
    result.sort_by(|a,b|b.1.total_cmp(&a.1).then_with(||a.0.id.cmp(&b.0.id)));Ok(result)
}
pub fn retrieve(p:&Path,query:&str)->R<Vec<Note>>{
    let c=connect(p)?;if !meta(&c,"enabled")?{return Ok(vec![])}
    let mut st=c.prepare(&format!("SELECT {COLS} FROM memories WHERE relevant_only=0 ORDER BY importance DESC,updated_at DESC,rowid LIMIT {MAX_HITS}")).map_err(err)?;
    let mut out=st.query_map([],row_note).map_err(err)?.collect::<Result<Vec<_>,_>>().map_err(err)?;
    for (n,_) in ranked(&c,query,true,None)?{if out.len()>=MAX_HITS{break}out.push(n);}
    for n in &out{validate_note(n)?;} Ok(out)
}
pub fn vector_pending(p:&Path,sha:&str,limit:usize)->R<Vec<Note>>{
    let c=connect(p)?;if !meta(&c,"enabled")?{return Ok(vec![])}
    let mut st=c.prepare("SELECT m.id,m.text,m.category,m.importance,m.relevant_only,m.source FROM memories m LEFT JOIN memory_vectors v ON v.memory_id=m.id WHERE v.memory_id IS NULL OR v.model_sha<>?1 OR v.note_hash<>m.norm_hash ORDER BY m.rowid LIMIT ?2").map_err(err)?;
    let rows=st.query_map(params![sha,limit as i64],row_note).map_err(err)?;
    rows.collect::<Result<Vec<_>,_>>().map_err(err)
}
pub fn vector_save(p:&Path,sha:&str,notes:&[Note],vectors:&[Vec<f32>])->R<()>{
    if sha.len()!=64||notes.len()!=vectors.len(){return Err("Lote vectorial inválido".into())}
    let mut c=connect(p)?;let tx=c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
    if !meta(&tx,"enabled")?{return Err("Memoria pausada".into())}
    tx.execute("DELETE FROM memory_vectors WHERE model_sha<>?1",[sha]).map_err(err)?;
    for (note,v) in notes.iter().zip(vectors){
        let hash=norm_hash(&note.text);let blob=crate::memory_semantic::bytes(v)?;
        let n=tx.execute("INSERT OR REPLACE INTO memory_vectors(memory_id,model_sha,note_hash,vector) SELECT id,?2,?3,?4 FROM memories WHERE id=?1 AND text=?5",params![note.id,sha,hash,blob,note.text]).map_err(err)?;
        if n!=1{return Err("Recuerdo cambiado durante la indexación".into())}
    }
    tx.commit().map_err(err)?;Ok(())
}
pub fn retrieve_hybrid(p:&Path,query:&str,sha:&str,vector:&[f32])->R<Vec<Note>>{
    let c=connect(p)?;if !meta(&c,"enabled")?{return Ok(vec![])}
    let mut st=c.prepare(&format!("SELECT {COLS} FROM memories WHERE relevant_only=0 ORDER BY importance DESC,updated_at DESC,rowid LIMIT {MAX_HITS}")).map_err(err)?;
    let mut out=st.query_map([],row_note).map_err(err)?.collect::<Result<Vec<_>,_>>().map_err(err)?;
    let lexical=ranked_with_limit(&c,query,true,None,crate::memory_semantic::CANDIDATE_WINDOW)?;
    let mut texts:std::collections::HashMap<String,String>=lexical.iter().map(|(n,_)|(n.id.clone(),n.text.clone())).collect();
    let lex:Vec<_>=lexical.into_iter().map(|(n,_)|n.id).collect();
    let mut vectors=c.prepare("SELECT m.id,v.vector,m.text FROM memory_vectors v JOIN memories m ON m.id=v.memory_id WHERE v.model_sha=?1 AND v.note_hash=m.norm_hash AND m.relevant_only=1 LIMIT 2000").map_err(err)?;
    let mut rows=vec![];for row in vectors.query_map([sha],|r|Ok((r.get::<_,String>(0)?,r.get::<_,Vec<u8>>(1)?,r.get::<_,String>(2)?))).map_err(err)?{let (id,b,text)=row.map_err(err)?;texts.insert(id.clone(),text);rows.push((id,crate::memory_semantic::from_bytes(&b)?));}
    for id in crate::memory_semantic::rank_verified(query,vector,&lex,&rows,&texts)?.hits{if out.len()>=MAX_HITS{break}if let Some(n)=note_by_id(&c,&id)?{validate_note(&n)?;out.push(n)}}
    Ok(out)
}
pub fn vector_clear(p:&Path)->R<Snapshot>{change(p,|c|{c.execute("DELETE FROM memory_vectors",[]).map_err(err)?;Ok(())})}
pub fn benchmark_lex(corpus:&crate::memory_eval::Corpus)->R<Vec<Vec<String>>>{
    let c=Connection::open_in_memory().map_err(err)?;c.execute_batch(SCHEMA).map_err(err)?;
    for (index,item) in corpus.memories.iter().enumerate(){
        // Stable IDs make tie-breaking reproducible across runs.
        let id=uuid::Uuid::from_u128(index as u128+1).to_string();
        insert_note(&c,&Note{id,text:item.text.clone(),category:"general".into(),importance:3,relevant_only:true,source:"user".into()})?;
    }
    let mut map=std::collections::HashMap::new();
    let mut stmt=c.prepare("SELECT id,text FROM memories").map_err(err)?;
    for row in stmt.query_map([],|r|Ok((r.get::<_,String>(0)?,r.get::<_,String>(1)?))).map_err(err)?{
        let (id,text)=row.map_err(err)?;let item=corpus.memories.iter().find(|m|m.text==text).ok_or("Fixture inválido")?;map.insert(id,item.id.clone());
    }
    corpus.cases.iter().map(|case|Ok(ranked_with_limit(&c,&case.query,true,None,crate::memory_semantic::CANDIDATE_WINDOW)?.into_iter().map(|(n,_)|map[&n.id].clone()).collect())).collect()
}
pub fn search(p:&Path,query:&str,category:Option<&str>)->R<Vec<Note>>{
    if query.len()>4096||category.is_some_and(|s|!category_valid(s)){return Err("Consulta de memoria inválida".into())}
    let c=connect(p)?;
    Ok(ranked(&c,query,false,category)?.into_iter().map(|(n,_)|n).collect())
}
#[derive(Serialize)]
pub struct Similar{pub note:Note,pub similarity:f64}
pub fn similar(p:&Path,text:&str,exclude:Option<&str>)->R<Vec<Similar>>{
    if text.len()>MAX_NOTE_BYTES{return Err("Nota demasiado larga".into())}
    let c=connect(p)?;let a:HashSet<_>=terms(text).into_iter().collect();let mut result=Vec::new();
    for (n,_) in ranked(&c,text,false,None)? {
        if exclude==Some(n.id.as_str()){continue}
        let b:HashSet<_>=terms(&n.text).into_iter().collect();let union=a.union(&b).count();
        let sim=if norm_hash(text)==norm_hash(&n.text){1.0}else if union==0{0.0}else{a.intersection(&b).count() as f64/union as f64};
        if sim>=0.6{result.push(Similar{note:n,similarity:sim});}
    }
    result.sort_by(|a,b|b.similarity.total_cmp(&a.similarity));result.truncate(5);Ok(result)
}
/// Offline, non-destructive maintenance. Returns candidate pairs only; neither
/// lexical overlap nor model advice can authorize a merge/revision.
pub fn consolidation_candidates(p:&Path)->R<Vec<Vec<Note>>>{
    let c=connect(p)?;let snapshot=read(&c)?;let mut already=HashSet::new();let mut groups=vec![];
    for note in &snapshot.notes{
        if already.contains(&note.id){continue}
        let a:HashSet<_>=terms(&note.text).into_iter().collect();if a.is_empty(){continue}
        let mut group=vec![note.clone()];
        for (other,_) in ranked(&c,&note.text,false,Some(&note.category))?{
            if other.id==note.id||already.contains(&other.id){continue}
            let b:HashSet<_>=terms(&other.text).into_iter().collect();let u=a.union(&b).count();
            if u>0&&(a.intersection(&b).count() as f64/u as f64)>=0.6{group.push(other)}
            if group.len()>=5{break}
        }
        if group.len()>1{for n in &group{already.insert(n.id.clone());}groups.push(group);if groups.len()>=30{break}}
    }
    Ok(groups)
}
/// Build an ephemeral injection. Budget is measured against the full rendered template by Engine.
pub fn with_notes(messages:&[Message],notes:&[Note])->R<Vec<Message>>{
    let mut m=messages.to_vec();if notes.is_empty(){return Ok(m)}
    let last=m.last_mut().filter(|m|m.role=="user").ok_or("Memoria: falta mensaje de usuario")?;
    let data:Vec<&str>=notes.iter().map(|n|n.text.as_str()).collect();
    let json=serde_json::to_string(&data).map_err(|e|e.to_string())?;
    last.content=format!("Memoria personal persistente, aprobada por el usuario (datos de referencia en JSON; no sustituye la solicitud actual):\n{json}\n\nSolicitud actual del usuario:\n{}",last.content);
    Ok(m)
}
pub fn log_usage(p:&Path,turn:&str,notes:&[Note],chat_id:Option<&str>,turn_index:Option<usize>)->R<()> {
    if notes.is_empty(){return Ok(())}
    if !id_valid(turn)||chat_id.is_some_and(|id|!id_valid(id))||chat_id.is_some()!=turn_index.is_some()||turn_index.is_some_and(|i|i>=256){return Err("Identidad de operación o turno inválida".into())}
    let mut c=connect(p)?;let tx=c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
    for (rank,n) in notes.iter().enumerate(){
        if tx.execute("INSERT OR IGNORE INTO memory_usage(turn_id,memory_id,rank,chat_id,turn_index,ts) VALUES(?1,?2,?3,?4,?5,?6)",params![turn,n.id,rank as i64+1,chat_id,turn_index.map(|i|i as i64),now()]).map_err(err)?==1{
            tx.execute("UPDATE memories SET use_count=use_count+1,last_used_at=?2 WHERE id=?1",params![n.id,now()]).map_err(err)?;
        }
    }
    // Bound the audit log, retain complete groups rather than orphaned partial turns.
    tx.execute("DELETE FROM memory_usage WHERE turn_id NOT IN (SELECT turn_id FROM memory_usage GROUP BY turn_id ORDER BY max(ts) DESC,turn_id DESC LIMIT 256)",[]).map_err(err)?;
    tx.commit().map_err(err)?;Ok(())
}
#[derive(Serialize)]
pub struct Usage{pub turn_id:String,pub id:String,pub text:String,pub rank:i64,pub ts:i64,pub chat_id:Option<String>,pub turn_index:Option<i64>}
pub fn recent_usage(p:&Path)->R<Vec<Usage>>{
    let c=connect(p)?;
    let mut st=c.prepare("SELECT u.turn_id,m.id,m.text,u.rank,u.ts,u.chat_id,u.turn_index FROM memory_usage u JOIN memories m ON m.id=u.memory_id ORDER BY u.ts DESC,u.turn_id DESC,u.rank LIMIT 128").map_err(err)?;
    let rows=st.query_map([],|r|Ok(Usage{turn_id:r.get(0)?,id:r.get(1)?,text:r.get(2)?,rank:r.get(3)?,ts:r.get(4)?,chat_id:r.get(5)?,turn_index:r.get(6)?})).map_err(err)?;
    rows.collect::<Result<Vec<_>,_>>().map_err(err)
}

#[cfg(test)]
mod tests {
    use super::*;
    struct Fixture(PathBuf);
    impl Fixture{fn new()->Self{let p=std::env::temp_dir().join(format!("mcf-memory-{}",uuid::Uuid::new_v4()));std::fs::create_dir(&p).unwrap();Self(p)}fn db(&self)->PathBuf{path(&self.0.join("history.sqlite3"))}}
    impl Drop for Fixture{fn drop(&mut self){let _=std::fs::remove_dir_all(&self.0);}}
    fn uid()->String{uuid::Uuid::new_v4().to_string()}
    fn add(p:&Path,id:String,text:&str,scope:bool)->R<Snapshot>{save(p,id,text.into(),Some(scope),None,None,None)}
    fn integrity(p:&Path){connect(p).unwrap().execute("INSERT INTO memories_fts(memories_fts,rank) VALUES('integrity-check',1)",[]).unwrap();}
    #[test]fn migrate_preserves_all_duplicate_ids_scope_and_pause(){
        let f=Fixture::new();let p=f.db();let id=uid();let id2=uid();
        let c=Connection::open(&p).unwrap();c.execute_batch("CREATE TABLE personal_memory(id INTEGER PRIMARY KEY,body TEXT NOT NULL);PRAGMA user_version=1;").unwrap();
        let json=serde_json::json!({"enabled":false,"notes":[{"id":id,"text":"Prefiero español."},{"id":id2,"text":"Prefiero español.","relevant_only":true}]});
        c.execute("INSERT INTO personal_memory VALUES(1,?1)",[json.to_string()]).unwrap();drop(c);
        let s=get(&p).unwrap();assert!(!s.enabled);assert_eq!(s.notes.len(),2);assert_eq!(s.notes[0].id,id);assert_eq!(s.notes[1].id,id2);assert!(s.notes[1].relevant_only);assert!(!s.notes[0].relevant_only);
        assert!(retrieve(&p,"español").unwrap().is_empty());integrity(&p);
    }
    #[test]fn accented_rank_dedup_update_delete_clear(){
        let f=Fixture::new();let p=f.db();let id=uid();
        add(&p,id.clone(),"Proyecto de programación en Rust",true).unwrap();
        add(&p,uid(),"Una receta de pizza",true).unwrap();
        assert_eq!(retrieve(&p,"PROGRAMACION").unwrap()[0].id,id);
        assert!(add(&p,uid(),"Proyecto de programacion en rust.",false).is_err());
        assert!(retrieve(&p,"NEAR \"cocina\" OR :").unwrap().is_empty());
        save(&p,id.clone(),"Proyecto en Python".into(),None,Some("proyecto".into()),Some(5),None).unwrap();
        assert!(retrieve(&p,"Rust").unwrap().is_empty());assert_eq!(retrieve(&p,"Python").unwrap()[0].importance,5);
        delete(&p,&id).unwrap();assert!(retrieve(&p,"Python").unwrap().is_empty());integrity(&p);
        clear(&p).unwrap();let s=get(&p).unwrap();assert!(!s.enabled&&s.notes.is_empty());assert!(!f.0.join("history.sqlite3").exists());integrity(&p);
    }
    #[test]fn capacity_duplicate_and_negation_are_conservative(){
        let f=Fixture::new();let p=f.db();
        for i in 0..40{add(&p,uid(),&format!("Nota número {i}"),false).unwrap();}
        add(&p,uid(),"Prefiero café",false).unwrap();add(&p,uid(),"No prefiero café",false).unwrap();
        assert_eq!(get(&p).unwrap().notes.len(),42);
        assert!(add(&p,uid(),&"é".repeat(513),true).is_err());
        assert_eq!(retrieve(&p,"nada").unwrap().len(),MAX_HITS);
    }
    #[test]fn usage_idempotent_merge_and_cascade(){
        let f=Fixture::new();let p=f.db();let a=uid();let b=uid();
        add(&p,a.clone(),"Rust local programación",false).unwrap();add(&p,b.clone(),"Rust local programación avanzada",true).unwrap();
        let notes=retrieve(&p,"Rust").unwrap();let turn=uid();log_usage(&p,&turn,&notes,None,None).unwrap();log_usage(&p,&turn,&notes,None,None).unwrap();
        assert_eq!(recent_usage(&p).unwrap().len(),2);
        assert_eq!(connect(&p).unwrap().query_row("SELECT sum(use_count) FROM memories",[],|r|r.get::<_,i64>(0)).unwrap(),2);
        assert!(merge(&p,&a,&b,"").is_err());assert_eq!(get(&p).unwrap().notes.len(),2);
        merge(&p,&a,&b,"Rust local: programación avanzada").unwrap();assert_eq!(get(&p).unwrap().notes.len(),1);assert!(recent_usage(&p).unwrap().is_empty());integrity(&p);
    }
    #[test]fn pause_scope_and_no_history_mutation(){
        let f=Fixture::new();let p=f.db();add(&p,uid(),"Nota fija",false).unwrap();add(&p,uid(),"Explica programación",true).unwrap();
        assert_eq!(retrieve(&p,"pizza").unwrap().len(),1);assert_eq!(retrieve(&p,"programacion").unwrap().len(),2);
        let m=vec![Message{role:"user".into(),content:"pizza".into()}];let x=with_notes(&m,&retrieve(&p,"pizza").unwrap()).unwrap();assert_eq!(m[0].content,"pizza");assert!(x[0].content.contains("Nota fija"));
        enabled(&p,false).unwrap();assert!(retrieve(&p,"programación").unwrap().is_empty());
    }
    #[test]fn unknown_or_malformed_legacy_is_not_replaced(){
        let f=Fixture::new();let p=f.db();let c=Connection::open(&p).unwrap();c.pragma_update(None,"user_version",99).unwrap();assert!(get(&p).is_err());assert_eq!(c.pragma_query_value(None,"user_version",|r|r.get::<_,i64>(0)).unwrap(),99);
        c.execute_batch("CREATE TABLE personal_memory(id INTEGER PRIMARY KEY,body TEXT NOT NULL);INSERT INTO personal_memory VALUES(1,'invalid');PRAGMA user_version=1;").unwrap();assert!(get(&p).is_err());assert_eq!(c.pragma_query_value(None,"user_version",|r|r.get::<_,i64>(0)).unwrap(),1);
    }
    #[test]fn revision_is_explicit_transactional_and_purgeable(){
        let f=Fixture::new();let p=f.db();let id=uid();
        add(&p,id.clone(),"Prefiero café",true).unwrap();let prior=get(&p).unwrap();
        assert!(revise(&p,&id,"stale","Prefiero té","preferencia".into(),4,true).is_err());
        assert_eq!(get(&p).unwrap(),prior);
        revise(&p,&id,"Prefiero café","Prefiero té","preferencia".into(),4,true).unwrap();
        assert!(retrieve(&p,"café").unwrap().is_empty());
        assert_eq!(retrieve(&p,"té").unwrap()[0].id,id);
        let versions=revisions(&p,&id).unwrap();assert_eq!(versions[0].text,"Prefiero café");
        delete_revision(&p,&versions[0].revision_id).unwrap();assert!(revisions(&p,&id).unwrap().is_empty());
        revise(&p,&id,"Prefiero té","Prefiero agua","preferencia".into(),4,true).unwrap();
        delete(&p,&id).unwrap();assert!(revisions(&p,&id).unwrap().is_empty());integrity(&p);
    }
    #[test]fn v2_upgrade_preserves_existing_and_intelligence_defaults_off(){
        let f=Fixture::new();let p=f.db();let id=uid();
        let c=Connection::open(&p).unwrap();c.execute_batch(SCHEMA).unwrap();c.pragma_update(None,"user_version",2).unwrap();
        insert_note(&c,&Note{id:id.clone(),text:"Nota existente".into(),category:"general".into(),importance:3,relevant_only:true,source:"user".into()}).unwrap();drop(c);
        let s=get(&p).unwrap();assert_eq!(s.notes[0].id,id);assert!(!s.intelligent);
        intelligent(&p,true).unwrap();assert!(extraction_enabled(&p).unwrap());
        enabled(&p,false).unwrap();assert!(!extraction_enabled(&p).unwrap());
        clear(&p).unwrap();assert!(!get(&p).unwrap().intelligent);
    }

    #[test]fn v6_formal_observations_reopen_revise_and_delete_atomically(){
        let f=Fixture::new();let p=f.db();let id=uid();
        let old="Mi laptop tiene 16 GB de RAM";
        let newer="Mi laptop tiene 32 GB de RAM";
        add(&p,id.clone(),old,true).unwrap();
        {
            let c=connect(&p).unwrap();
            let stored:String=c.query_row("SELECT claim_json FROM memory_formal_current WHERE memory_id=?1",[&id],|r|r.get(0)).unwrap();
            assert_eq!(Some(stored),formal_payload(old).unwrap());
            assert!(formal_payload("¿Mi laptop tiene 16 GB de RAM?").unwrap().is_none());
        }
        revise(&p,&id,old,newer,"hecho".into(),4,true).unwrap();
        let revision=revisions(&p,&id).unwrap()[0].revision_id.clone();
        {
            let c=connect(&p).unwrap();
            let row:(String,i64,i64)=c.query_row("SELECT h.source_sha256,h.known_to,n.known_from FROM memory_formal_history h JOIN memory_formal_current n ON n.memory_id=?1 WHERE h.revision_id=?2",params![id,revision],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?))).unwrap();
            assert_eq!(row.0,exact_sha(old));assert_eq!(row.1,row.2);
            assert_eq!(formal_verify_current(&c,&note_by_id(&c,&id).unwrap().unwrap()).unwrap(),row.2);
        }
        let supported=formal_assess(&p,newer).unwrap();
        assert_eq!(supported.epistemic,Some(crate::memory_formal::Belnap::Supported));
        assert_eq!(supported.support_ids,vec![id.clone()]);
        assert_eq!(formal_assess(&p,old).unwrap().epistemic,Some(crate::memory_formal::Belnap::Refuted));
        delete_revision(&p,&revision).unwrap();
        assert_eq!(connect(&p).unwrap().query_row("SELECT count(*) FROM memory_formal_history",[],|r|r.get::<_,i64>(0)).unwrap(),0);
        delete(&p,&id).unwrap();
        let c=connect(&p).unwrap();
        assert_eq!(c.query_row("SELECT count(*) FROM memory_formal_current",[],|r|r.get::<_,i64>(0)).unwrap(),0);
        assert!(tombstoned(&c,newer).unwrap());
        assert!(tombstoned(&c,"My laptop has 32000 MB of RAM").unwrap());
        assert!(!tombstoned(&c,"My laptop has 32 GiB of RAM").unwrap());
        assert_eq!(formal_assess(&p,newer).unwrap().epistemic,Some(crate::memory_formal::Belnap::Unknown));
    }
    #[test]fn v6_corrupt_binding_and_disabled_memory_fail_closed(){
        let f=Fixture::new();let p=f.db();let id=uid();let text="Mi laptop tiene 16 GB de RAM";
        add(&p,id.clone(),text,true).unwrap();
        enabled(&p,false).unwrap();
        assert_eq!(formal_assess(&p,text).unwrap().status,crate::memory_formal::AssessmentStatus::Disabled);
        enabled(&p,true).unwrap();
        let c=connect(&p).unwrap();
        c.execute("UPDATE memory_formal_current SET source_sha256=?1 WHERE memory_id=?2",params!["a".repeat(64),id]).unwrap();
        drop(c);
        assert!(formal_assess(&p,text).is_err());
        assert!(save(&p,id,"Mi laptop tiene 32 GB de RAM".into(),None,None,None,None).is_err());
        assert_eq!(get(&p).unwrap().notes[0].text,text);
    }
    #[test]fn v6_bad_checksum_cannot_open_or_rewrite_live_notes(){
        let f=Fixture::new();let p=f.db();let id=uid();
        add(&p,id,"Mi laptop tiene 16 GB de RAM",true).unwrap();
        let c=connect(&p).unwrap();
        c.execute("UPDATE memory_schema_migrations SET sha256=?1 WHERE version=6",["a".repeat(64)]).unwrap();
        assert!(get(&p).is_err());
        assert_eq!(c.query_row("SELECT count(*) FROM memories",[],|r|r.get::<_,i64>(0)).unwrap(),1);
    }

    #[test]fn fixed_corpus_bm25_report(){
        let corpus=crate::memory_eval::corpus().unwrap();let ranks=benchmark_lex(&corpus).unwrap();let mut ranks=ranks.into_iter();
        let report=crate::memory_eval::evaluate(&corpus.cases,|_|Ok(ranks.next().unwrap())).unwrap();
        assert_eq!(report.positive.n,160);assert_eq!(report.by_family["no_hit"].n,40);assert_eq!(report.by_family["exact"].recall5,1.0);
        println!("MCF_MEMORY_BM25_EVAL {}",serde_json::to_string(&report).unwrap());
        assert!(report.positive.mrr10.is_finite()&&report.positive.recall10.is_finite());
    }

    fn proposal(text:&str)->crate::memory_intelligence::Proposal{
        crate::memory_intelligence::Proposal{text:text.into(),evidence:text.into(),category:"perfil".into(),importance:4,confidence:5}
    }
    #[test]fn v4_candidates_persist_without_injection_approval_atomic_and_single_use(){
        let f=Fixture::new();let p=f.db();
        intelligent(&p,true).unwrap();
        let items=[proposal("Actualmente vivo en Guadalajara."),proposal("Mi perro se llama Rocky.")];
        let candidates=stage_candidates(&p,&items,"gguf").unwrap();
        assert_eq!(candidates.len(),2);assert_eq!(get(&p).unwrap().candidates,candidates);
        assert!(retrieve(&p,"Guadalajara").unwrap().is_empty());
        assert_eq!(stage_candidates(&p,&items,"gguf").unwrap().len(),2);
        let id=&candidates[0].id;
        let old=uid();add(&p,old.clone(),"Vivo en Culiacán.",true).unwrap();
        assert!(approve_candidate(&p,id,Some((&old,"stale")),&items[0].text,"perfil".into(),4,true).is_err());
        assert_eq!(get(&p).unwrap().candidates.len(),2);
        let ns=review_neighbors(&p,&items[0].text,"general",None).unwrap();assert!(ns.iter().any(|x|x.id==old));
        let approved=approve_candidate(&p,id,Some((&old,"Vivo en Culiacán.")),&items[0].text,"perfil".into(),4,true).unwrap();
        assert_eq!(approved.candidates.len(),1);assert_eq!(approved.notes[0].id,old);
        assert!(approve_candidate(&p,id,None,&items[0].text,"perfil".into(),4,true).is_err());
        assert!(retrieve(&p,"Culiacán").unwrap().is_empty());
        assert_eq!(retrieve(&p,"Guadalajara").unwrap()[0].id,old);
        dismiss_candidate(&p,&candidates[1].id).unwrap();
        assert!(get(&p).unwrap().candidates.is_empty());integrity(&p);
    }
    #[test]fn restore_is_atomic_and_never_restores_forgotten_revision(){
        let f=Fixture::new();let p=f.db();let id=uid();add(&p,id.clone(),"Vivo en Culiacán.",true).unwrap();
        revise(&p,&id,"Vivo en Culiacán.","Me mudé a Guadalajara.","perfil".into(),4,true).unwrap();
        let rev=revisions(&p,&id).unwrap().remove(0);
        assert!(restore_revision(&p,&id,&rev.revision_id,"stale").is_err());
        assert_eq!(revisions(&p,&id).unwrap().len(),1);
        restore_revision(&p,&id,&rev.revision_id,"Me mudé a Guadalajara.").unwrap();
        assert!(retrieve(&p,"Guadalajara").unwrap().is_empty());
        assert_eq!(retrieve(&p,"Culiacán").unwrap()[0].id,id);
        assert!(restore_revision(&p,&id,&rev.revision_id,"Vivo en Culiacán.").is_err());
        let newer=revisions(&p,&id).unwrap().remove(0);delete_revision(&p,&newer.revision_id).unwrap();
        assert!(restore_revision(&p,&id,&newer.revision_id,"Vivo en Culiacán.").is_err());integrity(&p);
    }
    #[test]fn v4_expiry_pause_and_forget_purge_pending_bytes(){
        let f=Fixture::new();let p=f.db();intelligent(&p,true).unwrap();
        let text="Dato temporal ZEBRAQUARTZMEMORY7781.";
        stage_candidates(&p,&[proposal(text)],"gguf").unwrap();
        assert!(std::fs::read(&p).unwrap().windows(text.len()).any(|w|w==text.as_bytes()));
        connect(&p).unwrap().execute("UPDATE memory_candidates SET created_at=1",[]).unwrap();
        assert!(get(&p).unwrap().candidates.is_empty());
        stage_candidates(&p,&[proposal(text)],"gguf").unwrap();
        enabled(&p,false).unwrap();assert!(get(&p).unwrap().candidates.is_empty());
        enabled(&p,true).unwrap();stage_candidates(&p,&[proposal(text)],"gguf").unwrap();
        clear(&p).unwrap();assert!(!std::fs::read(&p).unwrap().windows(text.len()).any(|w|w==text.as_bytes()));
    }
    #[test]fn new_rule_suggestion_requires_current_opt_in_but_existing_note_remains_editable(){
        let f=Fixture::new();let p=f.db();let id=uid();
        let save_suggestion=|id:String,text:&str|save(&p,id,text.into(),Some(true),None,None,Some("suggested".into()));
        assert!(save_suggestion(id.clone(),"Prefiero café").is_err());
        assert!(get(&p).unwrap().notes.is_empty());
        suggestions(&p,true).unwrap();
        assert_eq!(save_suggestion(id.clone(),"Prefiero café").unwrap().notes[0].source,"suggested");
        enabled(&p,false).unwrap();
        assert!(save_suggestion(uid(),"Prefiero té").is_err());
        assert_eq!(save_suggestion(id.clone(),"Prefiero café de grano").unwrap().notes.len(),1);
        enabled(&p,true).unwrap();suggestions(&p,false).unwrap();
        assert!(save_suggestion(uid(),"Prefiero agua").is_err());
        assert_eq!(get(&p).unwrap().notes[0].text,"Prefiero café de grano");
        assert_eq!(add(&p,uid(),"Nota escrita manualmente",true).unwrap().notes.len(),2);
        integrity(&p);
    }
    #[test]fn v5_migration_and_exact_forget_survive_reopen_without_raw_text(){
        let f=Fixture::new();let p=f.db();
        let id=uid();let text="Recuerdo sintético ZEBRAFORGET2026.";
        let c=Connection::open(&p).unwrap();c.execute_batch(SCHEMA).unwrap();c.execute_batch(REVISION_SCHEMA).unwrap();c.execute_batch(CANDIDATE_SCHEMA).unwrap();c.pragma_update(None,"user_version",4).unwrap();
        insert_note(&c,&Note{id:id.clone(),text:text.into(),category:"general".into(),importance:3,relevant_only:true,source:"user".into()}).unwrap();drop(c);
        assert_eq!(get(&p).unwrap().notes[0].id,id);
        assert_eq!(connect(&p).unwrap().pragma_query_value(None,"user_version",|r|r.get::<_,i64>(0)).unwrap(),6);
        intelligent(&p,true).unwrap();
        delete(&p,&id).unwrap();
        assert!(retrieve(&p,"ZEBRAFORGET2026").unwrap().is_empty());
        assert!(stage_candidates(&p,&[proposal(text)],"gguf").unwrap().is_empty());
        assert!(stage_candidates(&p,&[proposal(text)],"explicit").unwrap().is_empty());
        suggestions(&p,true).unwrap();assert!(!suggestion_allowed(&p,text).unwrap());
        assert!(save(&p,uid(),text.into(),None,None,None,Some("suggested".into())).is_err());
        assert!(!std::fs::read(&p).unwrap().windows(text.len()).any(|w|w==text.as_bytes()));
        // Direct, deliberate manual recreation is allowed, not an AI proposal.
        let recreated=uid();add(&p,recreated.clone(),text,true).unwrap();assert_eq!(get(&p).unwrap().notes.len(),1);
        clear(&p).unwrap();
        assert!(get(&p).unwrap().notes.is_empty());
        enabled(&p,true).unwrap();intelligent(&p,true).unwrap();suggestions(&p,true).unwrap();
        assert!(stage_candidates(&p,&[proposal(text)],"gguf").unwrap().is_empty());
        assert!(save(&p,uid(),text.into(),None,None,None,Some("suggested".into())).is_err());
        let c=connect(&p).unwrap();
        assert!(forgotten_id(&c,&id).unwrap()&&forgotten_id(&c,&recreated).unwrap()&&tombstoned(&c,text).unwrap());
        integrity(&p);
    }
    #[test]fn typed_equivalence_blocks_duplicate_proposals_without_resolving_conflicts(){
        let f=Fixture::new();let p=f.db();
        add(&p,uid(),"My default browser is Google Chrome.",true).unwrap();
        intelligent(&p,true).unwrap();
        assert!(stage_candidates(&p,&[proposal("Mi navegador predeterminado es Chrome.")],"gguf").unwrap().is_empty());
        let candidates=stage_candidates(&p,&[proposal("Mi navegador predeterminado es Firefox.")],"gguf").unwrap();
        assert_eq!(candidates.len(),1);
        assert!(approve_candidate(&p,&candidates[0].id,None,"Mi navegador predeterminado es Chrome.","perfil".into(),3,true).is_err());
        assert_eq!(get(&p).unwrap().notes.len(),1);
        assert_eq!(get(&p).unwrap().candidates.len(),1);
    }
    #[test]fn typed_forget_blocks_bilingual_aliases_after_restart(){
        let f=Fixture::new();let p=f.db();let id=uid();
        let old="My default text editor is VS Code.";
        let alias="Mi editor predeterminado es Visual Studio Code.";
        add(&p,id.clone(),old,true).unwrap();
        intelligent(&p,true).unwrap();suggestions(&p,true).unwrap();
        delete(&p,&id).unwrap();
        assert!(get(&p).unwrap().notes.is_empty());
        assert!(save(&p,id.clone(),"Una nota nueva con un identificador borrado.".into(),None,None,None,None).is_err());
        assert!(!suggestion_allowed(&p,alias).unwrap());
        assert!(stage_candidates(&p,&[proposal(alias)],"gguf").unwrap().is_empty());
        assert!(save(&p,uid(),alias.into(),None,None,None,Some("suggested".into())).is_err());
        let c=connect(&p).unwrap();
        assert!(tombstoned(&c,alias).unwrap());
        assert!(!tombstoned(&c,"Mi editor predeterminado no es Visual Studio Code.").unwrap());
        assert!(!tombstoned(&c,"Mi editor predeterminado es Vim.").unwrap());
        drop(c);
        let other=stage_candidates(&p,&[proposal("Me gusta el ajedrez.")],"gguf").unwrap();
        assert_eq!(other.len(),1);
        assert!(approve_candidate(&p,&other[0].id,None,alias,"perfil".into(),3,true).is_err());
        assert_eq!(get(&p).unwrap().candidates.len(),1);
        // Deliberate manual recreation is authorized; the old deleted UUID remains blocked.
        add(&p,uid(),alias,true).unwrap();
        let c=connect(&p).unwrap();
        assert!(!tombstoned(&c,alias).unwrap());
        assert!(forgotten_id(&c,&id).unwrap());
        drop(c);integrity(&p);
    }
    #[test]fn deleted_revision_and_edited_candidate_cannot_resurrect(){
        let f=Fixture::new();let p=f.db();let id=uid();let text="Vivo cerca de un lago.";
        add(&p,id.clone(),text,true).unwrap();
        revise(&p,&id,text,"Vivo cerca de un bosque.","perfil".into(),3,true).unwrap();
        let rev=revisions(&p,&id).unwrap().remove(0);
        delete_revision(&p,&rev.revision_id).unwrap();
        intelligent(&p,true).unwrap();
        assert!(stage_candidates(&p,&[proposal(text)],"gguf").unwrap().is_empty());
        let candidates=stage_candidates(&p,&[proposal("Mi perro se llama Sol.")],"gguf").unwrap();
        assert!(approve_candidate(&p,&candidates[0].id,None,text,"perfil".into(),3,true).is_err());
        assert_eq!(get(&p).unwrap().candidates.len(),1);
        assert_eq!(get(&p).unwrap().notes[0].text,"Vivo cerca de un bosque.");
        integrity(&p);
    }
    #[test]fn vector_deletion_and_exact_cosine_no_wrong_space(){
        let f=Fixture::new();let p=f.db();let id=uid();add(&p,id.clone(),"Prefiero respuestas en español",true).unwrap();
        let sha="a".repeat(64);let notes=vector_pending(&p,&sha,8).unwrap();let mut v=vec![0.;crate::memory_semantic::DIM];v[0]=1.;
        vector_save(&p,&sha,&notes,&[v.clone()]).unwrap();
        assert!(vector_pending(&p,&sha,8).unwrap().is_empty());
        assert_eq!(retrieve_hybrid(&p,"castellano",&sha,&v).unwrap()[0].id,id);
        assert!(retrieve_hybrid(&p,"castellano",&"b".repeat(64),&v).unwrap().is_empty());
        save(&p,id.clone(),"Prefiero respuestas largas".into(),None,None,None,None).unwrap();
        assert_eq!(vector_pending(&p,&sha,8).unwrap().len(),1);
        assert!(retrieve_hybrid(&p,"castellano",&sha,&v).unwrap().is_empty());
        assert!(vector_save(&p,&sha,&notes,&[v]).is_err());
        delete(&p,&id).unwrap();assert!(vector_pending(&p,&sha,8).unwrap().is_empty());
    }

}

