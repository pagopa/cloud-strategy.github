import fnmatch
import json
import os
import shlex
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

from layout import InputError, canonical, relative, safe, sha256, walk

FORBIDDEN = {"generated", "archive", "graphify-out", "tmp", "data", ".obsidian",
             ".knowledge", "confidential", "private", "secrets"}
RAW = {".csv", ".toml", ".xlsx", ".xls", ".parquet", ".db", ".sqlite", ".sqlite3", ".tsv"}

DETECT = """
import contextlib
import json
import sys
from pathlib import Path
from graphify.detect import detect

with contextlib.redirect_stdout(sys.stderr):
    result = detect(Path(sys.argv[1]), cache_root=Path(sys.argv[2]),
                    follow_symlinks=False, google_workspace=False)
print(json.dumps(result, default=str))
"""


def interpreter():
    command = shutil.which("graphify")
    if not command:
        raise InputError("graphify is not available on PATH")
    with Path(command).open("rb") as stream:
        header = stream.readline(4096).decode("utf-8")
    if not header.startswith("#!"):
        raise InputError("cannot identify the graphify Python interpreter")
    argv = shlex.split(header[2:])
    if argv and Path(argv[0]).name == "env":
        argv = argv[1:]
        if argv[:1] == ["-S"]:
            argv = argv[1:]
    if not argv or not Path(argv[0]).name.startswith(("python", "pypy")):
        raise InputError("graphify does not declare a supported Python interpreter")
    return argv


def graph_files(root, args):
    domain = relative(args.domain, "domain")
    if domain.parts[:2] != ("docs", "domains") or len(domain.parts) != 3:
        raise InputError("graph-files requires one docs/domains/<domain> directory")
    target = safe(root, domain)
    if not target.is_dir():
        raise InputError(f"domain does not exist: {domain}")
    base = {"root": str(root), "domain": domain.as_posix(),
            "warning": "Selection cannot detect confidential text inside ordinary files."}
    memory = target / "graphify-out" / "memory"
    if memory.exists() or memory.is_symlink() or memory.parent.is_symlink():
        return base | {"blocked": ["graphify-out/memory"]}, 1
    with tempfile.TemporaryDirectory(prefix="knowledge-graph-") as tmp:
        cache = Path(tmp).resolve()
        completed = subprocess.run(
            [*interpreter(), "-B", "-c", DETECT, str(target), str(cache)],
            cwd=cache, capture_output=True, text=True,
            env=os.environ | {"TMPDIR": str(cache), "XDG_CACHE_HOME": str(cache)}, check=False,
        )
        if completed.returncode:
            raise OSError(f"Graphify detector failed: {completed.stderr.strip()}")
        report = json.loads(completed.stdout)
        if (not isinstance(report.get("files"), dict) or type(report.get("needs_graph")) is not bool
                or report.get("scan_root") != str(target)):
            raise OSError("Graphify detector returned an unrecognized selection")
        if report.get("walk_errors"):
            return base | {"blocked": report["walk_errors"]}, 1
        files, blocked = [], []
        conversion_sources = {}
        converted_dir = cache / "graphify-out/converted"
        if converted_dir.is_dir():
            for path in walk(target):
                if path.suffix.casefold() in {".docx", ".xlsx"}:
                    name_hash = sha256(unicodedata.normalize("NFC", path.as_posix()).encode())[:8]
                    conversion_sources.setdefault(f"{path.stem}_{name_hash}.md", []).append(path)
        for category, selection in sorted(report["files"].items()):
            if not isinstance(selection, list) or not all(isinstance(value, str) for value in selection):
                raise OSError("Graphify detector returned invalid file paths")
            for name in selection:
                file = Path(name)
                try:
                    converted = file.parent == converted_dir
                    if converted:
                        origins = conversion_sources.get(file.name, [])
                        if len(origins) != 1 or file.is_symlink():
                            raise InputError("unverifiable converted file")
                        path = origins[0]
                    else:
                        path = file.relative_to(target)
                    label = path.as_posix()
                    if (FORBIDDEN.intersection(part.casefold() for part in path.parts)
                            or path.suffix.casefold() in RAW
                            or any(fnmatch.fnmatchcase(label, pattern) for pattern in args.confidential)):
                        blocked.append(label)
                        continue
                    original = safe(target, path)
                    data = (file if converted else original).read_bytes()
                    origin = {}
                    if converted:
                        prefix = f"<!-- converted from {original.name} -->\n".encode()
                        if not data.startswith(prefix):
                            raise InputError("unverifiable converted file")
                        origin = {"source_sha256": sha256(original.read_bytes())}
                except (InputError, ValueError):
                    blocked.append(name if not file.is_relative_to(cache) else file.name)
                    continue
                files.append({"path": label, "category": category, "sha256": sha256(data)} | origin)
        if blocked:
            return base | {"blocked": sorted(set(blocked))}, 1
        selection = base | {"files": sorted(files, key=lambda item: (item["path"], item["category"])),
                            "needs_graph": report["needs_graph"], "detector_warning": report["warning"],
                            "confidential": sorted(set(args.confidential))}
        digest = sha256(canonical(selection))
        if args.expect is not None and args.expect != digest:
            raise InputError("Graphify selection digest changed; approve the new file list")
        return selection | {"digest": digest}, 0
