//! Portable, user-reviewed approved-note backups. Never replace the live database.
use super::*;
use std::{fs::{self, File, OpenOptions}, io::{Read, Write}};

const MAX_FILE_BYTES:usize=8*1024*1024;
const VERSION:u32=1;

#[derive(Clone,Serialize,Deserialize)]
#[serde(deny_unknown_fields)]
struct BackupNote {
    id:String,text:String,relevant_only:bool,category:String,importance:u8,source:String,
}
impl From<Note> for BackupNote {
    fn from(n:Note)->Self{Self{id:n.id,text:n.text,relevant_only:n.relevant_only,category:n.category,importance:n.importance,source:n.source}}
}
impl From<BackupNote> for Note {
    fn from(n:BackupNote)->Self{Self{id:n.id,text:n.text,relevant_only:n.relevant_only,category:n.category,importance:n.importance,source:n.source}}
}
#[derive(Serialize,Deserialize)]
#[serde(deny_unknown_fields)]
struct Document {version:u32,notes:Vec<BackupNote>,sha256:String}
#[derive(Serialize)]
pub struct BackupEntry {pub name:String,pub modified_epoch:u64}
#[derive(Serialize)]
pub struct BackupPreview {
    pub sha256:String,pub notes:Vec<Note>,pub existing:usize,pub conflicts:usize,pub forgotten:usize,pub duplicates:usize,
}
fn io_error(e:std::io::Error)->String{format!("Copia de notas: {e}")}
fn sha(bytes:&[u8])->String{format!("{:x}",Sha256::digest(bytes))}
fn body_hash(notes:&[BackupNote])->R<String>{
    Ok(sha(&serde_json::to_vec(notes).map_err(|_|"No se pudo codificar la copia")?))
}
fn valid_name(name:&str)->bool{
    name.strip_prefix("memory-").and_then(|n|n.strip_suffix(".json")).is_some_and(id_valid)
}
fn linked(m:&fs::Metadata)->bool{
    if m.file_type().is_symlink(){return true}
    #[cfg(windows)]{use std::os::windows::fs::MetadataExt;if m.file_attributes()&0x400!=0{return true}}
    false
}
fn root(p:&Path,create:bool)->R<Option<PathBuf>>{
    let r=p.parent().ok_or("Ruta de datos inválida")?.join("backups");
    if create{fs::create_dir_all(&r).map_err(io_error)?;}
    match fs::symlink_metadata(&r){
        Ok(m) if m.is_dir()&&!linked(&m)=>Ok(Some(r)),
        Ok(_)=>Err("Carpeta de copias no regular o enlazada".into()),
        Err(e) if !create&&e.kind()==std::io::ErrorKind::NotFound=>Ok(None),
        Err(e)=>Err(io_error(e)),
    }
}
pub fn create_backup(p:&Path)->R<String>{
    // Use a consistent SQLite read transaction; serialize only active approved notes.
    let mut c=connect(p)?;
    let tx=c.transaction_with_behavior(TransactionBehavior::Deferred).map_err(err)?;
    let notes:Vec<BackupNote>=read(&tx)?.notes.into_iter().map(Into::into).collect();
    tx.commit().map_err(err)?;
    let doc=Document{version:VERSION,sha256:body_hash(&notes)?,notes};
    let raw=serde_json::to_vec(&doc).map_err(|_|"No se pudo codificar la copia")?;
    if raw.len()>MAX_FILE_BYTES{return Err("Copia demasiado grande".into())}
    let dir=root(p,true)?.ok_or("Carpeta de copias ausente")?;
    let name=format!("memory-{}.json",uuid::Uuid::new_v4());
    let final_path=dir.join(&name);
    let pending=dir.join(format!("{name}.pending"));
    let mut f=OpenOptions::new().write(true).create_new(true).open(&pending).map_err(io_error)?;
    let result=(||->R<String>{
        f.write_all(&raw).map_err(io_error)?;
        f.sync_all().map_err(io_error)?;
        drop(f);
        let mut verified=Vec::with_capacity(raw.len());
        File::open(&pending).map_err(io_error)?.take(MAX_FILE_BYTES as u64+1).read_to_end(&mut verified).map_err(io_error)?;
        if verified!=raw{return Err("La copia escrita no coincide con su contenido".into())}
        // Random unique filename; do not replace a pre-existing backup.
        match fs::symlink_metadata(&final_path){
            Err(e) if e.kind()==std::io::ErrorKind::NotFound=>{},
            Ok(_)=>return Err("Ya existe una copia con esa identidad".into()),
            Err(e)=>return Err(io_error(e)),
        }
        fs::rename(&pending,&final_path).map_err(io_error)?;
        Ok(name)
    })();
    if result.is_err(){let _=fs::remove_file(&pending);}
    result
}
pub fn list_backups(p:&Path)->R<Vec<BackupEntry>>{
    let Some(dir)=root(p,false)? else{return Ok(vec![])};
    let mut entries=vec![];
    for (i,item) in fs::read_dir(dir).map_err(io_error)?.enumerate(){
        if i>=10000{return Err("Demasiados archivos de copias; no se devolvió una lista parcial".into())}
        let item=item.map_err(io_error)?;
        let name=item.file_name().to_string_lossy().into_owned();
        if !valid_name(&name){continue}
        let m=fs::symlink_metadata(item.path()).map_err(io_error)?;
        if !m.is_file()||linked(&m)||m.len()>MAX_FILE_BYTES as u64{continue}
        let modified_epoch=m.modified().ok().and_then(|t|t.duration_since(UNIX_EPOCH).ok()).map(|d|d.as_secs()).unwrap_or(0);
        entries.push(BackupEntry{name,modified_epoch});
    }
    entries.sort_by(|a,b|b.modified_epoch.cmp(&a.modified_epoch).then_with(||a.name.cmp(&b.name)));
    Ok(entries)
}
fn load(p:&Path,name:&str)->R<(String,Vec<Note>)>{
    if !valid_name(name){return Err("Nombre de copia inválido".into())}
    let source=root(p,false)?.ok_or("No hay carpeta de copias")?.join(name);
    let m=fs::symlink_metadata(&source).map_err(io_error)?;
    if !m.is_file()||linked(&m)||m.len()>MAX_FILE_BYTES as u64{return Err("Copia no regular o demasiado grande".into())}
    let f=File::open(&source).map_err(io_error)?;
    let mut raw=vec![];
    f.take(MAX_FILE_BYTES as u64+1).read_to_end(&mut raw).map_err(io_error)?;
    if raw.len()>MAX_FILE_BYTES{return Err("Copia demasiado grande".into())}
    let d:Document=serde_json::from_slice(&raw).map_err(|_|"Formato de copia inválido")?;
    if d.version!=VERSION||d.sha256!=body_hash(&d.notes)?{return Err("Versión incompatible o integridad de copia incorrecta".into())}
    let notes:Vec<Note>=d.notes.into_iter().map(Into::into).collect();
    let snapshot=Snapshot{notes,..Snapshot::default()};
    validate(&snapshot)?;
    Ok((sha(&raw),snapshot.notes))
}
fn eligible(c:&Connection,sha256:String,notes:Vec<Note>)->R<BackupPreview>{
    let current=read(c)?.notes;
    let current_ids:std::collections::HashMap<_,_>=current.iter().map(|n|(n.id.as_str(),n)).collect();
    let mut seen:HashSet<String>=current.iter().map(|n|norm_hash(&n.text)).collect();
    let mut out=BackupPreview{sha256,notes:vec![],existing:0,conflicts:0,forgotten:0,duplicates:0};
    for n in notes{
        if tombstoned(c,&n.text)?||forgotten_id(c,&n.id)?{out.forgotten+=1;continue}
        if let Some(old)=current_ids.get(n.id.as_str()){
            if *old==&n{out.existing+=1}else{out.conflicts+=1}
            continue
        }
        if !seen.insert(norm_hash(&n.text)){out.duplicates+=1;continue}
        out.notes.push(n);
    }
    Ok(out)
}
pub fn preview_backup(p:&Path,name:&str)->R<BackupPreview>{
    let (hash,notes)=load(p,name)?;
    let mut c=connect(p)?;
    let tx=c.transaction_with_behavior(TransactionBehavior::Deferred).map_err(err)?;
    let out=eligible(&tx,hash,notes)?;
    tx.commit().map_err(err)?;
    Ok(out)
}
pub fn restore_backup(p:&Path,name:&str,expected_sha256:&str,ids:Vec<String>)->R<Snapshot>{
    if ids.is_empty()||ids.len()>MAX_NOTES||ids.iter().any(|id|!id_valid(id)){
        return Err("Selecciona notas válidas de la copia".into())
    }
    let selected:HashSet<_>=ids.iter().map(String::as_str).collect();
    if selected.len()!=ids.len(){return Err("Selección duplicada".into())}
    let (hash,notes)=load(p,name)?;
    if hash!=expected_sha256{return Err("La copia cambió; vuelve a revisarla".into())}
    change(p,|c|{
        // Recheck within the write transaction. Never silently apply a stale subset.
        let preview=eligible(c,hash,notes)?;
        let chosen:Vec<_>=preview.notes.into_iter().filter(|n|selected.contains(n.id.as_str())).collect();
        if chosen.len()!=selected.len(){return Err("Alguna nota ya no es recuperable; revisa la copia otra vez".into())}
        for n in chosen{save_note(c,&n,None)?;}
        // This explicit restore never toggles memory, suggestions, or the encoder.
        Ok(())
    })
}

#[cfg(test)]
mod tests{
    use super::*;
    struct Fixture(PathBuf);
    impl Fixture{fn new()->Self{let p=std::env::temp_dir().join(format!("mcf-note-backup-{}",uuid::Uuid::new_v4()));fs::create_dir(&p).unwrap();Self(p)}fn db(&self)->PathBuf{self.0.join("personal-memory.sqlite3")}}
    impl Drop for Fixture{fn drop(&mut self){let _=fs::remove_dir_all(&self.0);}}
    fn add(p:&Path,text:&str)->String{let id=uuid::Uuid::new_v4().to_string();save(p,id.clone(),text.into(),Some(true),Some("proyecto".into()),Some(5),None).unwrap();id}
    #[test]fn selected_restore_preserves_metadata_paused_state_and_other_notes(){
        let f=Fixture::new();let p=f.db();let id=add(&p,"Proyecto Azul");let second=add(&p,"Proyecto Rojo");
        let expected=get(&p).unwrap().notes[0].clone();let name=create_backup(&p).unwrap();
        assert_eq!(list_backups(&p).unwrap()[0].name,name);
        // A fresh, independent destination has no revocations. Clearing a
        // destination is no longer a valid way to prepare a restore.
        let p=f.0.join("recovery.sqlite3");enabled(&p,false).unwrap();
        let other=add(&p,"Proyecto Verde");
        let preview=preview_backup(&p,&name).unwrap();assert_eq!(preview.notes.len(),2);
        assert!(restore_backup(&p,&name,&preview.sha256,vec![]).is_err());
        let result=restore_backup(&p,&name,&preview.sha256,vec![id.clone()]).unwrap();
        assert!(!result.enabled&&!result.suggestions&&!result.intelligent);
        assert_eq!(result.notes.len(),2);assert!(result.notes.contains(&expected));assert!(result.notes.iter().any(|n|n.id==other));
        assert!(result.notes.iter().all(|n|n.id!=second));
        assert_eq!(get(&p).unwrap(),result);
        assert_eq!(search(&p,"Azul",None).unwrap(),vec![expected]);
        assert!(retrieve(&p,"Azul").unwrap().is_empty());
        assert!(restore_backup(&p,&name,&preview.sha256,vec![id]).is_err());
        connect(&p).unwrap().execute("INSERT INTO memories_fts(memories_fts,rank) VALUES('integrity-check',1)",[]).unwrap();
    }
    #[test]fn clear_revokes_live_and_archived_sources_against_older_backup(){
        let f=Fixture::new();let p=f.db();
        let id=add(&p,"Mi laptop tiene 16 GB de RAM");
        let name=create_backup(&p).unwrap();
        revise(&p,&id,"Mi laptop tiene 16 GB de RAM","Mi laptop tiene 32 GB de RAM","hecho".into(),4,true).unwrap();
        let other=add(&p,"Otro recuerdo vigente");let latest=create_backup(&p).unwrap();
        assert_eq!(get(&p).unwrap().notes.len(),2);
        clear(&p).unwrap();
        let earlier=preview_backup(&p,&name).unwrap();
        assert_eq!(earlier.forgotten,1);assert!(earlier.notes.is_empty());
        assert!(restore_backup(&p,&name,&earlier.sha256,vec![id.clone()]).is_err());
        let later=preview_backup(&p,&latest).unwrap();
        assert_eq!(later.forgotten,2);assert!(later.notes.is_empty());
        assert!(restore_backup(&p,&latest,&later.sha256,vec![id,other]).is_err());
        assert!(get(&p).unwrap().notes.is_empty());
        let c=connect(&p).unwrap();
        assert!(tombstoned(&c,"My laptop has 16000 MB of RAM").unwrap());
        assert!(tombstoned(&c,"My laptop has 32000 MB of RAM").unwrap());
    }
    #[test]fn forgotten_id_blocks_pre_edit_content_and_exact_deleted_text(){
        let f=Fixture::new();let p=f.db();let id=add(&p,"Proyecto original");let other=add(&p,"Proyecto olvidado");
        let name=create_backup(&p).unwrap();
        save(&p,id.clone(),"Proyecto actualizado".into(),None,None,None,None).unwrap();
        let preview=preview_backup(&p,&name).unwrap();assert_eq!(preview.conflicts,1);assert_eq!(preview.existing,1);
        delete(&p,&id).unwrap();delete(&p,&other).unwrap();
        let preview=preview_backup(&p,&name).unwrap();assert_eq!(preview.forgotten,2);assert!(preview.notes.is_empty());
        assert!(restore_backup(&p,&name,&preview.sha256,vec![id]).is_err());
        assert!(get(&p).unwrap().notes.is_empty());
        assert!(preview_backup(&p,"../personal-memory.sqlite3").is_err());
    }
    #[test]fn typed_alias_in_old_backup_is_not_restorable(){
        let f=Fixture::new();let p=f.db();
        let alias=add(&p,"Mi editor predeterminado es Visual Studio Code.");
        let literal=add(&p,"My default text editor is VS Code.");
        let name=create_backup(&p).unwrap();
        save(&p,alias.clone(),"Mi editor predeterminado es Vim.".into(),None,None,None,None).unwrap();
        delete(&p,&literal).unwrap();
        let preview=preview_backup(&p,&name).unwrap();
        assert_eq!(preview.forgotten,2);
        assert!(preview.notes.is_empty());
        assert!(restore_backup(&p,&name,&preview.sha256,vec![alias]).is_err());
        assert_eq!(get(&p).unwrap().notes.len(),1);
    }
    #[test]fn forgotten_text_blocks_different_id_and_merge_blocks_old_backup(){
        let f=Fixture::new();let p=f.db();let a=add(&p,"Recuerdo de prueba");let b=add(&p,"Segundo recuerdo");
        let name=create_backup(&p).unwrap();merge(&p,&a,&b,"Recuerdo consolidado").unwrap();
        let preview=preview_backup(&p,&name).unwrap();assert_eq!(preview.forgotten,1);assert_eq!(preview.conflicts,1);
        let c=add(&p,"Recuerdo de prueba");delete(&p,&c).unwrap();
        let preview=preview_backup(&p,&name).unwrap();assert_eq!(preview.forgotten,2);assert!(preview.notes.is_empty());
    }
    #[test]fn stale_selection_and_changed_file_do_not_partially_restore(){
        let f=Fixture::new();let p=f.db();let a=add(&p,"Proyecto A");let b=add(&p,"Proyecto B");
        let name=create_backup(&p).unwrap();let p=f.0.join("recovery.sqlite3");
        let preview=preview_backup(&p,&name).unwrap();assert_eq!(preview.notes.len(),2);
        add(&p,"Proyecto B");
        assert!(restore_backup(&p,&name,&preview.sha256,vec![a.clone(),b]).is_err());
        assert_eq!(get(&p).unwrap().notes.len(),1);
        let path=f.0.join("backups").join(&name);let mut raw=fs::read(&path).unwrap();raw.push(b' ');fs::write(&path,&raw).unwrap();
        assert!(restore_backup(&p,&name,&preview.sha256,vec![a]).is_err());
        assert_eq!(get(&p).unwrap().notes.len(),1);
        let mut doc:Document=serde_json::from_slice(&raw).unwrap();doc.notes[0].text="Contenido modificado".into();fs::write(&path,serde_json::to_vec(&doc).unwrap()).unwrap();
        assert!(preview_backup(&p,&name).is_err());
    }
}

