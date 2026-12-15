"""Read-only intake of the owner-supplied upstream archive; never execute/extract."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "NEBULA_UPSTREAM_SCRIPTS/"
EXTRAS = {PREFIX + p for p in (
    "MANIFEST.json", "INDICE_ARCHIVOS.csv", "LEEME.md", "VERIFICAR_ORIGINALES.py"
)}
MAX_ARCHIVE = 32 * 1024 * 1024
MAX_EXPANDED = 32 * 1024 * 1024
MAX_MEMBER = 4 * 1024 * 1024
MAX_ENTRIES = 512


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def decode(data):
    return json.loads(data, object_pairs_hook=unique_object)


def safe_member(name):
    return (name.startswith(PREFIX) and "\\" not in name and ":" not in name
            and all(p not in ("", ".", "..") for p in name.split("/"))
            and not any(ord(c) < 32 for c in name))


def audit(path, lock):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("regular archive required")
    with path.open("rb") as source:
        if path.stat().st_size > MAX_ARCHIVE:
            raise ValueError("archive too large")
        archive_sha = hashlib.file_digest(source, "sha256").hexdigest()
        if archive_sha != lock["archive_sha256"]:
            raise ValueError("archive SHA256 mismatch")
        source.seek(0)
        with zipfile.ZipFile(source) as archive:
            infos = archive.infolist()
            if len(infos) > MAX_ENTRIES or sum(i.file_size for i in infos) > MAX_EXPANDED:
                raise ValueError("archive exceeds limits")
            members = {}
            casefolded = set()
            for info in infos:
                name = info.filename
                mode = stat.S_IFMT(info.external_attr >> 16)
                if (not safe_member(name) or name.casefold() in casefolded
                        or info.is_dir() or mode not in (0, stat.S_IFREG)
                        or info.flag_bits & 1 or info.file_size > MAX_MEMBER):
                    raise ValueError("unsafe or duplicate archive member")
                casefolded.add(name.casefold())
                members[name] = info
            if not EXTRAS.issubset(members):
                raise ValueError("missing archive metadata")
            raw = archive.read(members[PREFIX + "MANIFEST.json"])
            if hashlib.sha256(raw).hexdigest() != lock["manifest_sha256"]:
                raise ValueError("manifest SHA256 mismatch")
            manifest = decode(raw)
            if manifest["schema_version"] != lock["manifest_schema"]:
                raise ValueError("unsupported manifest schema")
            expected = set(EXTRAS)
            repositories = set()
            files = []
            total = 0
            counts = {"source": 0, "license": 0}
            for repo in manifest["sources"]:
                name, commit = repo["repo"], repo["commit"]
                if name in repositories or name not in lock["repositories"]:
                    raise ValueError("unexpected duplicate/unknown repository")
                policy = lock["repositories"][name]
                if commit != policy["commit"] or len(repo["files"]) != policy["files"]:
                    raise ValueError("repository revision/count mismatch")
                repositories.add(name)
                for row in repo["files"]:
                    filename = row["path"]
                    member = PREFIX + "upstream/" + name + "/" + filename
                    if (not safe_member(member) or member in expected or member not in members
                            or PREFIX + row["archive_path"] != member or row["repo"] != name
                            or row["commit"] != commit or row["kind"] not in counts
                            or row["mode"] not in ("100644", "100755")
                            or not re.fullmatch(r"[0-9a-f]{40}", row["sha"])):
                        raise ValueError("manifest path or repository mismatch")
                    expected.add(member)
                    data = archive.read(members[member])
                    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
                    digest = hashlib.sha256(data).hexdigest()
                    if len(data) != row["size"] or blob != row["sha"] or digest != row["sha256"]:
                        raise ValueError("original content mismatch: " + name + "/" + filename)
                    total += len(data)
                    counts[row["kind"]] += 1
                    files.append({"repo": name, "commit": commit, "path": filename,
                                  "bytes": len(data), "sha256": digest, "git_blob_sha1": blob,
                                  "kind": row["kind"], "disposition": policy["disposition"]})
            if (set(members) != expected or repositories != set(lock["repositories"])
                    or len(files) != lock["original_files"] or counts != lock["counts"]
                    or total != lock["original_bytes"]):
                raise ValueError("incomplete or unexpected archive contents")
    return {"status": "PASS_ARCHIVE_INTEGRITY", "archive_sha256": archive_sha,
            "manifest_sha256": lock["manifest_sha256"], "repositories": len(repositories),
            "original_files": len(files), "counts": counts, "bytes": total,
            "scope": "identity against pinned intake, not security review, license approval, or implementation",
            "files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    args = parser.parse_args()
    try:
        lock = decode((ROOT / "config/upstream_intake.lock.json").read_bytes())
        report = audit(args.archive, lock)
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile) as exc:
        parser.exit(2, "BLOCKED: " + str(exc) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
