"""Stage/reopen an exact candidate in a user-owned functional LAB.
No accounts, drivers, networks, model downloads, production data or formal gates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from install_candidate import install
from verify_candidate import verify_candidate

SCOPE = "FUNCTIONAL_LAB_NOT_CERTIFICATION"
RECEIPT = "functional-session.json"
MARKER = "LAB_ONLY.txt"


def plain(path: Path, *, missing_leaf: bool = False) -> Path:
    path = path.absolute()
    if ".." in path.parts:
        raise ValueError("No se admiten componentes .. en rutas LAB")
    for entry in [*reversed(path.parents), path]:
        if entry == path and missing_leaf and not entry.exists() and not entry.is_symlink():
            continue
        meta = entry.lstat()
        if entry.is_symlink() or getattr(meta, "st_file_attributes", 0) & 0x400:
            raise ValueError("La ruta contiene un enlace o punto de reanálisis")
        if entry != path and not entry.is_dir():
            raise ValueError("Directorio padre inválido")
    return path


def identity(archive: Path, sha: str, head: str) -> dict:
    if not re.fullmatch(r"[0-9a-f]{64}", sha):
        raise ValueError("SHA-256 independiente de 64 caracteres minúsculos requerido")
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", head):
        raise ValueError("Revisión completa requerida")
    result = verify_candidate(plain(archive), sha)
    if result["revision"] != head:
        raise ValueError("El candidato no corresponde exactamente a la revisión indicada")
    return result


def write_new(path: Path, data: bytes) -> None:
    with path.open("xb") as f:
        f.write(data)


def confirm_payload(archive: Path, app: Path) -> None:
    # Verify all exact archived files before every launch; LAB data is separate.
    plain(app)
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            path = plain(app.joinpath(*item.filename.split("/")))
            if not path.is_file() or path.stat().st_size != item.file_size:
                raise ValueError("Archivo del candidato ausente o modificado: " + item.filename)
            with path.open("rb") as a, z.open(item) as b:
                if hashlib.file_digest(a, "sha256").digest() != hashlib.file_digest(b, "sha256").digest():
                    raise ValueError("Integridad del candidato no confirmada: " + item.filename)
    # No unexpected DLLs or other executable payload may be loaded from the staged tree.
    with zipfile.ZipFile(archive) as z:
        expected = set(z.namelist())
    for root, dirs, files in os.walk(app, followlinks=False):
        root = Path(root)
        if root == app and "LAB_DATA" in dirs:
            plain(app / "LAB_DATA")
            dirs.remove("LAB_DATA")
        for folder in dirs:
            plain(root / folder)
        for name in files:
            p = plain(root / name)
            if p.relative_to(app).as_posix() not in expected | {MARKER}:
                raise ValueError("Archivo no previsto en el candidato: " + p.name)


def stage(archive: Path, sha: str, head: str, directory: Path) -> dict:
    archive = plain(archive)
    result = identity(archive, sha, head)
    directory = plain(directory, missing_leaf=True)
    app = directory / "APP"
    if not directory.exists():
        directory.mkdir()  # parent must already exist; never replace
        install(archive, app, sha)
        write_new(app / MARKER, b"Functional LAB only. MCF_TEST_SESSION required.\n")
        session = uuid.uuid4().hex
        record = {"scope": SCOPE, "head": head, "archive_sha256": sha, "session": session}
        write_new(directory / RECEIPT, (json.dumps(record, indent=2) + "\n").encode("utf-8"))
    else:
        # Fail closed on an incomplete or unrelated existing directory. Keep its files.
        previous = plain(directory / RECEIPT)
        if previous.stat().st_size > 4096:
            raise ValueError("Recibo de sesión inválido")
        record = json.loads(previous.read_bytes())
        session = record.get("session", "")
        if record != {"scope": SCOPE, "head": head, "archive_sha256": sha, "session": session}:
            raise ValueError("La sesión pertenece a otro candidato o no es una sesión LAB")
        if not isinstance(session, str) or not re.fullmatch(r"[0-9a-f]{32}", session) or int(session, 16) == 0:
            raise ValueError("Identidad LAB inválida")
    marker = plain(app / MARKER)
    if marker.stat().st_size > 128 or marker.read_bytes() != b"Functional LAB only. MCF_TEST_SESSION required.\n":
        raise ValueError("Marcador LAB inválido")
    confirm_payload(archive, app)
    # Revalidate the original archive after all copying/verification.
    identity(archive, sha, head)
    lab_root = plain(app / "LAB_DATA", missing_leaf=True)
    if lab_root.exists():
        plain(lab_root / session, missing_leaf=True)
    return {**record, "app": str(app), "data": str(lab_root / session),
            "files": result["files"], "activated": False, "physical_certification": "NOT_RUN"}


def child_env(record: dict) -> dict:
    # Case-insensitive Windows environment; avoid inherited WebView2 overrides.
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("WEBVIEW2_")
           and k.upper() != "MCF_TEST_SESSION"}
    env["MCF_TEST_SESSION"] = record["session"]
    env["WEBVIEW2_USER_DATA_FOLDER"] = str(Path(record["data"]) / "webview")
    return env


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--sha256", required=True)
    p.add_argument("--head", required=True)
    p.add_argument("--directory", type=Path, required=True,
                   help="Nueva carpeta de prueba; reutiliza sólo el mismo recibo exacto.")
    p.add_argument("--launch", action="store_true", help="Abrir el candidato en el perfil LAB.")
    a = p.parse_args()
    if os.name != "nt":
        p.error("La preparación funcional sólo se ejecuta en Windows.")
    try:
        record = stage(a.archive, a.sha256, a.head, a.directory)
        print(json.dumps(record, ensure_ascii=True, indent=2), flush=True)
        if not a.launch:
            return 0
        app = Path(record["app"])
        proc = subprocess.Popen([str(app / "mini-chat-full.exe")], cwd=app, env=child_env(record))
        code = proc.wait()
        root = plain(Path(record["data"]))
        present = (root / "history.sqlite3").is_file()
        print(json.dumps({"scope": SCOPE, "process_exit_code": code, "isolated_history_observed": present,
                          "physical_certification": "NOT_RUN"}, ensure_ascii=False), flush=True)
        return 0 if code == 0 and present else 2
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as e:
        print(f"BLOCKED: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
