"""Build or verify exactly one paper. No network or credentials required."""
from dataclasses import dataclass
from hashlib import md5, sha256
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def safe_name(name):
    path = PurePosixPath(name)
    return (bool(name) and not path.is_absolute() and path.as_posix() == name
            and not any(x.startswith(".") or x == "__pycache__" for x in path.parts)
            and not re.search(r"[\\:\x00-\x1f]", name))


def manifest(data):
    result = {}
    for line in data.decode("utf-8").splitlines():
        digest, sep, name = line.partition("  ")
        require(sep and re.fullmatch(r"[0-9a-f]{64}", digest)
                and safe_name(name) and name not in result, "Invalid checksum manifest")
        result[name] = digest
    return result


def check_zip(path, count):
    with ZipFile(path) as z:
        names = set()
        for member in z.infolist():
            name = member.filename
            require(safe_name(name) and name.casefold() not in names
                    and not stat.S_ISLNK(member.external_attr >> 16), "Unsafe or duplicate ZIP entry")
            names.add(name.casefold())
        require(len(names) == count and count > 1, "Unexpected file count")
        sums = manifest(z.read("SHA256SUMS"))
        require(set(sums) == set(z.namelist()) - {"SHA256SUMS"}, "Incomplete ZIP manifest")
        for name, expected in sums.items():
            require(sha256(z.read(name)).hexdigest() == expected, "Checksum mismatch: " + name)


def pack(folder, target):
    """Only package the checked-in files/ subtree. No workflow or sibling files."""
    require(folder.is_dir() and not folder.is_symlink(), "Missing files/ directory")
    sums = {}
    with ZipFile(target, "w") as z:
        def add(name, data):
            entry = ZipInfo(name, (2000, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            z.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        for f in sorted(folder.rglob("*"), key=lambda p: p.relative_to(folder).as_posix()):
            require(not f.is_symlink(), "Symlinks are not allowed")
            if f.is_dir():
                continue
            name = f.relative_to(folder).as_posix()
            require(safe_name(name) and name != "SHA256SUMS", "Unexpected input: " + name)
            data = f.read_bytes()
            sums[name] = sha256(data).hexdigest()
            add(name, data)
        add("SHA256SUMS", "".join(f"{h}  {n}\n" for n, h in sums.items()).encode())


@dataclass(frozen=True)
class Package:
    paper: str
    meta: dict
    path: Path
    sha: str
    md5: str


def prepare(paper, root=ROOT):
    require(SLUG.fullmatch(paper), "Expected a single paper folder name")
    folder = root / paper
    require(folder.resolve() == folder and folder.is_dir(), "Unknown paper")
    meta = json.loads((folder / "paper.json").read_text(encoding="utf-8"))
    require(VERSION.fullmatch(meta["version"]) and meta["title"] and meta["description"]
            and meta["creators"] and all(c["name"] for c in meta["creators"]), "Invalid metadata")
    name = paper + "_Replication.zip"
    require(meta["archive"] == name, "Archive name does not match paper")
    out = root / "build" / paper
    out.mkdir(exist_ok=True, parents=True)
    target = out / name
    source = folder / name
    if source.exists():
        require(not source.is_symlink() and not (folder / "files").exists(), "Ambiguous package")
        shutil.copyfile(source, target)
        expected = manifest((folder / "SHA256SUMS").read_bytes())
        require(expected == {name: sha256(target.read_bytes()).hexdigest()}, "ZIP digest mismatch")
    else:
        pack(folder / "files", target)
    check_zip(target, meta["files"])
    data = target.read_bytes()
    digest = sha256(data).hexdigest()
    (out / "SHA256SUMS").write_text(f"{digest}  {name}\n", encoding="utf-8", newline="\n")
    return Package(paper, meta, target, digest, md5(data, usedforsecurity=False).hexdigest())


if __name__ == "__main__":
    package = prepare(sys.argv[1])
    print(f"{package.paper} · {package.meta['version']} · {package.meta['files']} verified files")
    print("SHA-256", package.sha)
