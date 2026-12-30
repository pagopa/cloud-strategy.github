import base64
import csv
import fcntl
import hashlib
import io
import json
import os
import re
import stat
import tempfile
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

DOCS = Path("docs")
INVENTORY = Path("tmp/knowledge-inventory.tsv")
ADOPTION = "Knowledge layout: internal-v2-knowledge"
EXCLUDED = {".git", ".knowledge", ".obsidian", "graphify-out", "__pycache__", "node_modules", ".venv", "venv"}
MARKDOWN = {".md", ".markdown"}
DOCUMENT = MARKDOWN | {".txt", ".rst", ".pdf", ".doc", ".docx", ".odt", ".xls",
                       ".xlsx", ".ods", ".ppt", ".pptx", ".odp", ".rtf"}
COLUMNS = ("path", "sha256", "outcome", "destination", "reason")
OUTCOMES = {"move", "leave", "merge", "delete", "undecided"}
STATE = Path("tmp/.knowledge-state")
INSTALLATION = DOCS / ".knowledge"
BUNDLE_FILES = ("knowledge.py", "layout.py", "documents.py", "graph.py")
SCOPE_FILES = ("README.md", "NOW.md", "GLOSSARY.md", "architecture.md")
COLLECTIONS = ("adr", "guides", "specs", "issues", "sources", "generated", "archive")
KIT_FILES = ("knowledge-guide.md", "knowledge-templates.md")
DEFAULT_DOMAIN = DOCS / "domains" / "default"


class InputError(ValueError):
    pass


def relative(value, label="path"):
    path = Path(value)
    if (path.is_absolute() or not path.parts or ".." in path.parts
            or "\\" in str(value) or ":" in str(value)
            or any(ord(char) < 32 for char in str(value))):
        raise InputError(f"invalid {label}: {value!r} must be a repository-relative path")
    return path


def safe(root, path):
    current = root
    for part in relative(path).parts:
        current /= part
        if current.is_symlink():
            raise InputError(f"symlink not allowed: {current.relative_to(root)}")
    return current


def walk(root, *, tickets=False):
    def fail(error):
        raise error

    for directory, dirs, names in os.walk(root, onerror=fail):
        base = Path(directory)
        if base == root / "tmp" and not tickets:
            dirs.clear()
            continue
        allowed = {".issues"} if base == root / "tmp" else set(dirs) - EXCLUDED
        dirs[:] = sorted(name for name in allowed if name in dirs and not (base / name).is_symlink())
        if base == root / "tmp":
            continue
        for name in sorted(names):
            path = base / name
            if name not in EXCLUDED and not path.is_symlink() and path.is_file():
                yield path.relative_to(root)


def read_policy(read):
    text = read(Path("AGENTS.local.md"))
    if text is None:
        text = read(Path("AGENTS.md"))
    return text.decode("utf-8") if text is not None else ""


def adopted(text):
    return ADOPTION in text.splitlines()


def policy_on_disk(root):
    def read(path):
        file = safe(root, path)
        return file.read_bytes() if file.exists() else None

    return read_policy(read)


def scope_for(path):
    parts = path.parts
    if len(parts) >= 6 and parts[:2] == ("docs", "domains") and parts[3] == "subdomains":
        return Path(*parts[:5])
    if len(parts) >= 4 and parts[:2] == ("docs", "domains"):
        return Path(*parts[:3])
    return DOCS


def dirs(root, path):
    folder = safe(root, path)
    return sorted(item.name for item in folder.iterdir()
                  if item.is_dir() and not item.is_symlink()) if folder.is_dir() else []


def component(value, label, slug=False):
    if value is None:
        raise InputError(f"missing {label}")
    path = relative(value, label)
    if len(path.parts) != 1 or path.name != value:
        raise InputError(f"invalid {label}: {value!r}")
    if slug:
        value = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
        if not value:
            raise InputError(f"invalid {label}: no usable slug")
    return value


def numbered(root, folder, slug, width, adr=False):
    directory = safe(root, folder)
    pattern = r"(ADR-)?([0-9]+)-.+\.md" if adr else r"()([0-9]+)-.+\.md"
    matches = [
        match for path in directory.iterdir()
        if path.is_file() and (match := re.fullmatch(pattern, path.name, re.I))
    ] if directory.is_dir() else []
    largest = max((int(match[2]) for match in matches), default=0)
    width = max((len(match[2]) for match in matches), default=width)
    prefix = "ADR-" if any(match[1] for match in matches) else ""
    return folder / f"{prefix}{largest + 1:0{width}d}-{slug}.md"


def place(root, args):
    result = {"status": "ok", "destination": None, "warnings": []}
    domain = component(args.domain, "domain") if args.domain is not None else None
    subdomain = component(args.subdomain, "subdomain") if args.subdomain is not None else None
    if args.scope == "repository" and (domain or subdomain):
        raise InputError("repository scope conflicts with a domain or subdomain")
    kind = args.artifact
    policy = policy_on_disk(root)
    configured = re.findall(rf"(?im)^{re.escape(kind)} path:\s*([^\r\n]+)", policy)
    explicit = {value.strip() for value in [*configured, args.path] if value}
    if len(explicit) > 1:
        raise InputError("explicit placement paths conflict")
    trackers = {
        value.strip() for value in re.findall(
            rf"(?im)^{re.escape(kind)} tracker:\s*([^\r\n]+)", policy
        )
    }
    if kind in {"issue", "ticket"}:
        trackers.update(value.strip() for value in re.findall(
            r"(?im)^(?:issue )?tracker:\s*([^\r\n]+)", policy
        ))
    if len(trackers) > 1 or (explicit and trackers):
        raise InputError("explicit tracker and placement declarations conflict")
    if trackers:
        return result | {"status": "external", "destination": trackers.pop(),
                         "warnings": ["Explicit tracker takes precedence."]}, 0
    if explicit:
        target = relative(explicit.pop(), "destination")
    elif not adopted(policy):
        return result | {"status": "not-adopted",
                         "warnings": ["No exact knowledge layout declaration."]}, 1
    else:
        domains = dirs(root, DOCS / "domains")
        if not domain and (subdomain or (domains and args.scope != "repository")):
            candidates = [
                (DOCS / "domains" / owner / "subdomains" / subdomain).as_posix()
                for owner in domains
                if subdomain in dirs(root, DOCS / "domains" / owner / "subdomains")
            ] if subdomain else [(DOCS / "domains" / owner).as_posix() for owner in domains]
            return result | {"status": "ambiguous", "candidates": candidates}, 1
        unit = Path("domains") / domain if domain else Path()
        if subdomain:
            unit /= Path("subdomains") / subdomain
        scope = DOCS / unit
        safe(root, scope)
        # Setup always includes `default`, so it is the only scope that needs no approval.
        for name, parent in ((domain, DOCS / "domains"),
                             (subdomain, DOCS / "domains" / (domain or "") / "subdomains")):
            if name and parent / name != DOCS / "domains" / "default" and name not in dirs(root, parent):
                return result | {
                    "status": "unknown-scope",
                    "candidates": [(parent / other).as_posix() for other in dirs(root, parent)],
                    "warnings": [f"{(parent / name).as_posix()} does not exist."],
                }, 1
        feature = (component(args.feature or (args.slug if kind == "spec" else None),
                             "feature", slug=True) if kind in {"spec", "ticket"} else None)
        slug = component(args.slug, "slug", slug=True) if kind in {"issue", "ticket", "adr"} else None
        if kind == "ticket":
            ticket_scope = Path(domain) if domain else Path()
            if subdomain:
                ticket_scope /= Path("subdomains") / subdomain
            target = numbered(root, Path("tmp/.issues") / ticket_scope / feature, slug, 2)
        elif kind == "adr":
            target = numbered(root, scope / "adr", slug, 4, adr=True)
        elif kind == "issue":
            target = scope / "issues" / f"{slug}.md"
        elif kind == "spec":
            target = scope / "specs" / feature / "spec.md"
        else:
            target = scope / "GLOSSARY.md"
    destination = safe(root, target)
    if destination.exists() and (not destination.is_file() or kind not in {"glossary", "spec"}):
        return result | {"status": "collision", "destination": target.as_posix()}, 1
    if any(parent.exists() and not parent.is_dir() for parent in destination.parents if parent != root):
        return result | {"status": "collision", "destination": target.as_posix()}, 1
    return result | {"destination": target.as_posix()}, 0


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def inventory_dirs(root, raw):
    return sorted({relative(value, "excluded root") for value in raw})


def inventory_scan(root, excluded):
    docs, other, counts = {}, Counter(), dict.fromkeys(map(str, excluded), 0)
    for path in walk(root):
        exclusion = next((area for area in excluded if path.is_relative_to(area)), None)
        if exclusion is not None:
            counts[exclusion.as_posix()] += 1
        elif path.suffix.casefold() in DOCUMENT:
            docs[path.as_posix()] = sha256(safe(root, path).read_bytes())
        else:
            other[path.parent.as_posix()] += 1
    return docs, dict(other), counts


def inventory_path(root, value):
    path = relative(value, "inventory output")
    if not path.is_relative_to("tmp") or path == Path("tmp") or path.suffix != ".tsv":
        raise InputError("inventory output must be a TSV below tmp/")
    return safe(root, path)


def inventory_read(path):
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.reader(stream, delimiter="\t", strict=True)
        if tuple(next(reader, ())) != COLUMNS:
            raise InputError("invalid inventory header")
        rows = {}
        for row in reader:
            if len(row) == 5:
                row[0] = relative(row[0], "inventory path").as_posix()
            if len(row) != 5 or row[2] not in OUTCOMES or row[0] in rows:
                raise InputError(f"invalid inventory row {reader.line_num}")
            if row[3]:
                row[3] = relative(row[3], "inventory destination").as_posix()
            if row[2] in {"move", "merge"} and not row[3]:
                raise InputError(f"missing inventory destination on row {reader.line_num}")
            rows[row[0]] = row
        return rows


def inventory_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(rows[name] for name in sorted(rows))
    return stream.getvalue().encode("utf-8")


def moved_documents(rows, docs):
    return {row[3] for name, row in rows.items()
            if row[2] == "move" and name not in docs and docs.get(row[3]) == row[1]}


def inventory_edit(root, mapping, edits):
    """Keep reviewed decisions current for the link corrections in one move."""
    before = image(root, INVENTORY)
    if before is None:
        return {}
    rows = inventory_read(safe(root, INVENTORY))
    changed = False
    for name, row in rows.items():
        source, destination = Path(name), Path(row[3])
        if source in mapping:
            if row[2] != "move" or mapping[source] != destination:
                continue
            old, new = edits[source][0], edits[destination][1]
        else:
            applied = row[2] == "move" and not safe(root, source).exists()
            old, new = edits.get(destination if applied else source, (None, None))
        if old is not None and new is not None and row[1] == sha256(old[0]) != sha256(new[0]):
            row[1] = sha256(new[0])
            changed = True
    return {INVENTORY: (before, (inventory_bytes(rows), before[1]))} if changed else {}


def inventory_write(output, rows):
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent, delete_on_close=False) as stream:
        stream.write(inventory_bytes(rows))
        stream.close()
        os.replace(stream.name, output)


def decide(root, args, output, rows):
    """Record one reviewed outcome without rescanning, so exclusions stay as they are."""
    names = sorted({relative(value, "inventory path").as_posix() for value in args.paths})
    reason = (args.reason or "").strip()
    if not names:
        raise InputError("--decide needs at least one path")
    if not reason:
        raise InputError("--decide needs --reason")
    if args.decide in {"move", "merge"}:
        if not args.destination:
            raise InputError(f"{args.decide} needs --destination")
        if len(names) > 1:
            raise InputError(f"{args.decide} accepts one path at a time")
    elif args.destination:
        raise InputError("--destination is only for move or merge")
    destination = (relative(args.destination, "inventory destination").as_posix()
                   if args.destination else "")
    for name in names:
        if name not in rows:
            raise InputError(f"{name} is not in the inventory; run inventory first")
        file = safe(root, name)
        if not file.is_file() or sha256(file.read_bytes()) != rows[name][1]:
            raise InputError(f"{name} changed since the inventory; run inventory again")
    for name in names:
        rows[name][2:] = [args.decide, destination, reason]
    inventory_write(output, rows)
    return {"path": output.relative_to(root).as_posix(), "outcome": args.decide, "decided": names}, 0


def inventory(root, args):
    output = inventory_path(root, args.output)
    if safe(root, STATE / "operation.json").exists():
        raise InputError("operation interrupted; use --resume or --rollback first")
    previous = inventory_read(output)
    if args.decide:
        return decide(root, args, output, previous)
    if args.paths or args.reason or args.destination:
        raise InputError("paths, --reason and --destination require --decide")
    docs, other, excluded = inventory_scan(root, inventory_dirs(root, args.exclude_root))
    settled = moved_documents(previous, docs)
    rows = {
        name: previous[name] if name in previous and previous[name][1] == digest
        else [name, digest, "undecided", "", ""]
        for name, digest in docs.items() if name in previous or name not in settled
    }
    for name in previous.keys() - rows.keys():
        if previous[name][2] in {"move", "merge", "delete"} and not any(
            Path(name).is_relative_to(area) for area in excluded
        ):
            rows[name] = previous[name]
    inventory_write(output, rows)
    changed = sorted(name for name in previous.keys() & docs.keys() if previous[name][1] != docs[name])
    return {"path": output.relative_to(root).as_posix(), "documents": len(docs),
            "changed": changed, "other": other, "excluded": excluded}, 0


def audit_inventory(root, args):
    path = inventory_path(root, args.inventory)
    rows = inventory_read(path)
    current, other, excluded = inventory_scan(root, inventory_dirs(root, args.exclude_root))
    unlisted = sorted(current.keys() - rows.keys() - moved_documents(rows, current))
    changed = sorted(name for name in current.keys() & rows.keys() if rows[name][1] != current[name])
    decided = applied = 0
    for name, (_, digest, outcome, destination, _) in rows.items():
        if outcome == "undecided" or name in changed:
            continue
        decided += 1
        present = current.get(name)
        if (outcome == "leave" and present == digest
                or outcome == "delete" and not safe(root, name).exists()
                or outcome == "move" and not safe(root, name).exists() and current.get(destination) == digest
                or outcome == "merge" and not safe(root, name).exists() and destination in current):
            applied += 1
    complete = path.is_file() and decided == len(rows) and not unlisted and not changed
    status = "partial" if not complete else "pending-application" if applied < decided else "complete"
    return {"status": status, "decided": decided,
            "applied": applied, "unlisted": unlisted, "changed": changed,
            "other": other, "excluded": excluded}


def canonical(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def image(root, path):
    target = safe(root, path)
    try:
        mode = target.stat().st_mode
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(mode):
        raise InputError(f"not a regular file: {path}")
    return target.read_bytes(), stat.S_IMODE(mode)


def fingerprint(value):
    return None if value is None else {"sha256": sha256(value[0]), "mode": value[1]}


def packed(value):
    return None if value is None else [base64.b64encode(value[0]).decode("ascii"), value[1]]


def unpacked(value):
    return None if value is None else (base64.b64decode(value[0], validate=True), value[1])


def sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_atomic(path, data, mode, scratch):
    scratch.unlink(missing_ok=True)
    try:
        with scratch.open("xb") as stream:
            os.fchmod(stream.fileno(), mode)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(scratch, path)
    finally:
        scratch.unlink(missing_ok=True)
    sync_dir(path.parent)


def ensure_dir(path, mode):
    if not path.exists():
        ensure_dir(path.parent, mode)
        path.mkdir(mode=mode, exist_ok=True)
        sync_dir(path.parent)
    if path.is_symlink() or not path.is_dir():
        raise InputError(f"unsafe directory: {path}")


@contextmanager
def locked(root):
    state = safe(root, STATE)
    ensure_dir(state, 0o700)
    if state.stat().st_uid != os.getuid() or state.stat().st_mode & 0o077:
        raise InputError(f"recovery directory is not private: {STATE}")
    lock = safe(root, STATE / "lock")
    fd = os.open(lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise OSError("knowledge workspace lock is held by another operation") from error
        ignore = safe(root, STATE / ".gitignore")
        # A first-time lock must not expose recovery data before the ignore exists.
        if not ignore.exists():
            write_atomic(ignore, b"*\n", 0o600, safe(root, STATE / "ignore.tmp"))
        elif ignore.read_bytes() != b"*\n":
            raise InputError(f"recovery ignore file changed: {STATE / '.gitignore'}")
        yield state
    finally:
        os.close(fd)


def transaction_plan(root, command, metadata, edits):
    operations = []
    for path, (before, after) in edits.items():
        if before != after:
            operations.append({"path": path.as_posix(), "before": fingerprint(before),
                               "after": fingerprint(after)})
    result = {"root": str(root), "command": command, "operations": operations} | metadata
    return result | {"digest": sha256(canonical(result))}


def recover(root, journal, record, rollback):
    if record["root"] != str(root):
        raise InputError("recovery root changed")
    if record["command"] not in {"move", "delete", "install"}:
        raise InputError("unrecognized recovery operation")
    states = [(relative(name), unpacked(before), unpacked(after))
              for name, before, after in record["files"]]
    scratch = safe(root, STATE / "payload.tmp")
    directory_moves = [(relative(item["source"]), relative(item["destination"]), item["mode"])
                       for item in record["directory_moves"]]
    directory_modes = {path: mode for source, target, mode in directory_moves for path in (source, target)}
    known_members = {path for path, _, _ in states} | directory_modes.keys()
    for path, mode in directory_modes.items():
        folder = safe(root, path)
        if folder.exists() and (not folder.is_dir()
                or stat.S_IMODE(folder.stat().st_mode) not in {mode, 0o700} or any(
            item.relative_to(root) not in known_members for item in folder.iterdir()
        )):
            raise InputError(f"directory changed after interruption: {path}")
    for path, before, after in states:
        if image(root, path) not in (before, after):
            raise InputError(f"file changed after interruption: {path}; nothing was overwritten")
    for source, target, mode in sorted(directory_moves, key=lambda move: len(move[0].parts)):
        folder = safe(root, source if rollback else target)
        if not folder.exists():
            ensure_dir(folder, 0o700)
        if stat.S_IMODE(folder.stat().st_mode) != mode:
            folder.chmod(mode)
            sync_dir(folder)
    for path, before, after in reversed(states) if rollback else states:
        expected = before if rollback else after
        current = image(root, path)
        if current == expected:
            continue
        if current not in (before, after):
            raise InputError(f"file changed during recovery: {path}")
        file = safe(root, path)
        if expected is None:
            file.unlink()
            sync_dir(file.parent)
        else:
            ensure_dir(file.parent, 0o700 if path.is_relative_to(STATE) else 0o755)
            write_atomic(file, *expected, scratch)
    for path, before, after in states:
        if image(root, path) != (before if rollback else after):
            raise InputError(f"verification failed after write: {path}")
    if rollback:
        for value in record["new_directories"]:
            folder = safe(root, value)
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
                sync_dir(folder.parent)
    else:
        for path, _, _ in directory_moves:
            folder = safe(root, path)
            if folder.exists():
                folder.rmdir()
                sync_dir(folder.parent)
    scratch.unlink(missing_ok=True)
    journal.unlink()
    sync_dir(journal.parent)


def transact(root, args, build):
    recovery = args.resume or args.rollback
    if recovery and (args.apply or args.expect or getattr(args, "paths", ())):
        raise InputError("recovery takes no paths, --apply or --expect")
    if not recovery and args.apply != (args.expect is not None):
        raise InputError("--apply requires --expect digest, and --expect requires --apply")
    journal = safe(root, STATE / "operation.json")
    if recovery and not journal.parent.exists():
        return {"status": "no-pending-operation"}, 0
    if not args.apply and not recovery:
        if journal.exists():
            raise InputError("operation interrupted; use --resume or --rollback first")
        return transaction_plan(root, args.command, *build(root, args)), 0
    if args.apply and not journal.exists():
        proposal = transaction_plan(root, args.command, *build(root, args))
        if proposal["digest"] != args.expect:
            raise InputError("plan digest changed or does not match; review a new plan")
    with locked(root):
        if recovery:
            if not journal.exists():
                for name in ("journal.tmp", "payload.tmp"):
                    safe(root, STATE / name).unlink(missing_ok=True)
                sync_dir(journal.parent)
                return {"status": "no-pending-operation"}, 0
            try:
                record = json.loads(journal.read_bytes())
            except json.JSONDecodeError as error:
                raise InputError("invalid recovery journal; no files were changed") from error
            if record["command"] != args.command:
                raise InputError(f"pending operation belongs to {record['command']}")
            recover(root, journal, record, args.rollback)
            return {"status": "rolled-back" if args.rollback else "resumed"}, 0
        if journal.exists():
            raise InputError("operation interrupted; use --resume or --rollback first")
        metadata, edits = build(root, args)
        plan = transaction_plan(root, args.command, metadata, edits)
        if args.expect != plan["digest"]:
            raise InputError("plan digest changed or does not match; review a new plan")
        changes = {path: pair for path, pair in edits.items() if pair[0] != pair[1]}
        directory_moves = metadata.get("directory_moves", [])
        if changes or directory_moves:
            new_dirs = {parent for path in changes for parent in path.parents
                        if parent != Path(".") and not safe(root, parent).exists()}
            record = {"root": str(root), "command": args.command,
                      "new_directories": [str(path) for path in sorted(
                          new_dirs, key=lambda value: (-len(value.parts), value.as_posix()))],
                      "directory_moves": directory_moves,
                      "files": [[path.as_posix(), packed(before), packed(after)]
                                for path, (before, after) in changes.items()]}
            write_atomic(journal, canonical(record), 0o600, safe(root, STATE / "journal.tmp"))
            recover(root, journal, record, False)
        return plan | {"status": "applied",
                       "recovery_data": "Removed after verification; trash remains until explicitly purged."}, 0


def bundle_manifest(directory):
    copies = {name: (directory / name).read_bytes() for name in BUNDLE_FILES}
    copies["manifest.json"] = canonical({"version": 1, "files": {
        name: sha256(value) for name, value in copies.items()
    }}) + b"\n"
    return copies


def install_plan(root, args):
    source = Path(__file__).resolve().parent
    if source.name == INSTALLATION.name:
        raise InputError("install and update require the original skill bundle")
    copies = bundle_manifest(source)
    folder = safe(root, INSTALLATION)
    existing = sorted(folder.iterdir()) if folder.exists() else []
    edits = {}
    for path in existing:
        relative_path = path.relative_to(root)
        before = image(root, relative_path)
        if path.name not in copies:
            edits[relative_path] = (before, None)
    for name, contents in copies.items():
        target = INSTALLATION / name
        edits[target] = (image(root, target), (contents, 0o644))
    return {"obsolete": [path.name for path in existing if path.name not in copies]}, edits


def installation_state(snapshot):
    if not snapshot.exists(INSTALLATION):
        return "absent"
    source = Path(__file__).resolve().parent
    have_original = source.name != INSTALLATION.name
    data = {name: snapshot.read(INSTALLATION / name) for name in (*BUNDLE_FILES, "manifest.json")}
    existing = {path.name for path in snapshot.paths if path.parent == INSTALLATION}
    if set(data) != existing or any(value is None for value in data.values()):
        return "modified"
    if have_original:
        return "verified" if data == bundle_manifest(source) else "modified"
    manifest = canonical({"version": 1, "files": {
        name: sha256(data[name]) for name in BUNDLE_FILES
    }}) + b"\n"
    return "unverifiable" if data["manifest.json"] == manifest else "modified"
