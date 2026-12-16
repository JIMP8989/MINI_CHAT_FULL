//! Functional data separation, not an OS security boundary or PhysicalFull.
use std::{fs,io,path::{Path,PathBuf}};
pub const SESSION: &str = "MCF_TEST_SESSION";
pub const MARKER: &str = "LAB_ONLY.txt";

fn invalid(message: &str) -> io::Error { io::Error::new(io::ErrorKind::InvalidInput,message) }
fn reparse(m: &fs::Metadata) -> bool {
    #[cfg(windows)] { use std::os::windows::fs::MetadataExt; return m.file_attributes() & 0x400 != 0; }
    #[cfg(not(windows))] { m.file_type().is_symlink() }
}
fn session_id(s: &str) -> io::Result<String> {
    let id=uuid::Uuid::parse_str(s).map_err(|_| invalid("MCF_TEST_SESSION requiere UUID N minusculo"))?;
    if id.is_nil() || id.simple().to_string()!=s { return Err(invalid("MCF_TEST_SESSION invalido")); }
    Ok(s.to_owned())
}
fn check_dir(p: &Path) -> io::Result<()> {
    if !p.is_absolute() { return Err(invalid("LAB requiere ruta absoluta")); }
    for parent in p.ancestors() {
        let m=fs::symlink_metadata(parent)?;
        if reparse(&m) || !m.is_dir() { return Err(invalid("Directorio LAB invalido o enlace")); }
    }
    Ok(())
}
fn ensure_dir(p: &Path) -> io::Result<()> {
    match fs::create_dir(p) {
        Ok(()) => (),
        Err(e) if e.kind()==io::ErrorKind::AlreadyExists => (),
        Err(e) => return Err(e)
    }
    check_dir(p)
}
pub fn verify_root(p: &Path) -> io::Result<()> {
    check_dir(p)?;
    // Do not traverse a symlink or reparse point anywhere in an existing LAB.
    let mut pending=vec![p.to_path_buf()];
    while let Some(dir)=pending.pop() {
        for entry in fs::read_dir(dir)? {
            let path=entry?.path();
            let m=fs::symlink_metadata(&path)?;
            if reparse(&m) || !(m.is_dir() || m.is_file()) { return Err(invalid("Entrada LAB invalida o enlace")); }
            if m.is_dir() { pending.push(path); }
        }
    }
    Ok(())
}
fn root_for(exe_dir: &Path, requested: Option<&str>) -> io::Result<Option<PathBuf>> {
    let lab_only=match fs::symlink_metadata(exe_dir.join(MARKER)) {
        Ok(_) => true,
        Err(e) if e.kind()==io::ErrorKind::NotFound => false,
        Err(e) => return Err(e)
    };
    let Some(s)=requested else {
        if lab_only { return Err(invalid("Candidato LAB: MCF_TEST_SESSION obligatorio")); }
        return Ok(None);
    };
    let id=session_id(s)?;
    check_dir(exe_dir)?;
    let parent=exe_dir.join("LAB_DATA");
    ensure_dir(&parent)?;
    let root=parent.join(id);
    ensure_dir(&root)?;
    verify_root(&root)?;
    Ok(Some(root))
}
pub fn current() -> io::Result<Option<PathBuf>> {
    let exe=std::env::current_exe()?;
    let parent=exe.parent().ok_or_else(|| invalid("Ruta EXE invalida"))?;
    let requested=match std::env::var(SESSION) {
        Ok(s) => Some(s),
        Err(std::env::VarError::NotPresent) => None,
        Err(_) => return Err(invalid("MCF_TEST_SESSION no Unicode"))
    };
    root_for(parent, requested.as_deref())
}
#[cfg(test)]
mod tests {
    use super::*;
    const ID:&str="4a550860217943a39ee3b7b8e42d8904";
    struct Temp(PathBuf);
    impl Temp {
        fn new()->Self {
            let p=std::env::temp_dir().join(format!("mcf-lab-test-{}",uuid::Uuid::new_v4().simple()));
            fs::create_dir(&p).unwrap(); Self(p)
        }
    }
    impl Drop for Temp { fn drop(&mut self){ let _=fs::remove_dir_all(&self.0); } }
    #[test] fn normal_and_marker() {
        let t=Temp::new();
        assert_eq!(root_for(&t.0,None).unwrap(),None);
        assert!(!t.0.join("LAB_DATA").exists());
        fs::write(t.0.join(MARKER),b"lab").unwrap();
        assert!(root_for(&t.0,None).is_err());
    }
    #[test] fn invalid_ids_do_not_create_dirs() {
        let t=Temp::new();
        for id in ["","../history","C:\\data","00000000000000000000000000000000","4A550860217943A39EE3B7B8E42D8904","4a550860-2179-43a3-9ee3-b7b8e42d8904"] {
            assert!(root_for(&t.0,Some(id)).is_err());
        }
        assert!(!t.0.join("LAB_DATA").exists());
    }
    #[test] fn same_session_preserves_and_other_session_is_separate() {
        let t=Temp::new();
        let a=root_for(&t.0,Some(ID)).unwrap().unwrap();
        fs::write(a.join("history.sqlite3"),b"fixture").unwrap();
        assert_eq!(root_for(&t.0,Some(ID)).unwrap().unwrap(),a);
        let b=root_for(&t.0,Some("de550860217943a39ee3b7b8e42d8904")).unwrap().unwrap();
        assert_ne!(a,b); assert!(!b.join("history.sqlite3").exists());
        assert_eq!(fs::read(a.join("history.sqlite3")).unwrap(),b"fixture");
    }
    #[test] fn existing_file_is_not_a_directory() {
        let t=Temp::new();
        fs::write(t.0.join("LAB_DATA"),b"preserve").unwrap();
        assert!(root_for(&t.0,Some(ID)).is_err());
        assert_eq!(fs::read(t.0.join("LAB_DATA")).unwrap(),b"preserve");
    }
}
