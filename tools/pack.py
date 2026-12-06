"""Produce or verify immutable release parts; not a routing graph builder."""
import argparse, hashlib, json, os, re, tempfile
from pathlib import Path
CHUNK = 1024 * 1024
MAX_PART = 512 * CHUNK

def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(CHUNK), b""):
            h.update(b)
    return h.hexdigest()

def safe_name(name):
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,150}", name) or name in (".", ".."):
        raise ValueError("Unsafe file name")
    return name

def split(src, dest, part_size=MAX_PART):
    src, dest = Path(src), Path(dest)
    name = safe_name(src.name)
    if not 0 < part_size <= MAX_PART:
        raise ValueError("Invalid part size")
    if dest.exists() and any(dest.iterdir()):
        raise FileExistsError("Output directory must be empty")
    dest.mkdir(parents=True, exist_ok=True)
    full = hashlib.sha256()
    parts, total = [], 0
    with src.open("rb") as f:
        while True:
            first = f.read(min(CHUNK, part_size))
            if not first:
                break
            pname = f"{name}.part{len(parts):05d}"
            h, size = hashlib.sha256(), 0
            with (dest / pname).open("xb") as out:
                data = first
                while data:
                    out.write(data)
                    full.update(data)
                    h.update(data)
                    size += len(data)
                    if size == part_size:
                        break
                    data = f.read(min(CHUNK, part_size - size))
            total += size
            parts.append({"name": pname, "bytes": size, "sha256": h.hexdigest()})
    if total == 0:
        raise ValueError("Empty asset")
    m = {"schemaVersion": 1, "name": name, "bytes": total, "sha256": full.hexdigest(), "parts": parts}
    (dest / "manifest.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
    return m

def assemble(manifest, dest):
    manifest, dest = Path(manifest), Path(dest)
    m = json.loads(manifest.read_text(encoding="utf-8"))
    name = safe_name(m["name"])
    if m["schemaVersion"] != 1 or not m["parts"]:
        raise ValueError("Invalid manifest")
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / name
    h, total = hashlib.sha256(), 0
    fd, tmp = tempfile.mkstemp(prefix=".staging-", dir=dest)
    try:
        with os.fdopen(fd, "wb") as out:
            for i, p in enumerate(m["parts"]):
                pn = safe_name(p["name"])
                if pn != f"{name}.part{i:05d}" or not 0 < p["bytes"] <= MAX_PART:
                    raise ValueError("Invalid part sequence or size")
                part = manifest.parent / pn
                ph, size = hashlib.sha256(), 0
                with part.open("rb") as f:
                    for b in iter(lambda: f.read(CHUNK), b""):
                        out.write(b); h.update(b); ph.update(b); size += len(b)
                if size != p["bytes"] or ph.hexdigest() != p["sha256"]:
                    raise ValueError(f"Corrupt part: {pn}")
                total += size
        if total != m["bytes"] or h.hexdigest() != m["sha256"]:
            raise ValueError("Assembled file does not match manifest")
        os.replace(tmp, target)
        return target
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["split", "assemble"])
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    print(split(a.input, a.output) if a.action == "split" else assemble(a.input, a.output))

if __name__ == "__main__":
    main()