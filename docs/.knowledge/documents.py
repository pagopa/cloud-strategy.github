import os
import posixpath
import re
import stat
import subprocess
import unicodedata
from collections import Counter
from dataclasses import dataclass
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote

from layout import (
    COLLECTIONS,
    DEFAULT_DOMAIN,
    DOCS,
    EXCLUDED,
    INSTALLATION,
    KIT_FILES,
    MARKDOWN,
    SCOPE_FILES,
    STATE,
    InputError,
    adopted,
    audit_inventory,
    canonical,
    image,
    installation_state,
    inventory_edit,
    read_policy,
    relative,
    safe,
    scope_for,
    sha256,
    walk,
)

FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)^---[ \t]*(?:\r?\n|$)", re.S | re.M)
HEADING = re.compile(r"^[ ]{0,3}#{1,6}[ \t]+(.+?)\s*#*\s*$", re.M)
BLOCKS = re.compile(r"(?m)^[ ]{0,3}(`{3,}|~{3,})[^\r\n]*\r?\n[\s\S]*?"
                    r"(?:^[ ]{0,3}\1[ \t]*(?:\r?\n|$)|\Z)|<!--[\s\S]*?(?:-->|\Z)")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)[\s\S]*?(?<!`)\1(?!`)")
INDENTED_CODE = re.compile(r"(?m)(?:(?<=\n\n)|(?<=\r\n\r\n)|\A)"
                           r"(?:(?: {4}|\t)[^\r\n]*(?:\r?\n|$))+")
START_LINK = re.compile(
    r"(?<!\\)\[(?:\\.|[^\[\]\\]|\[[^\[\]]*\])*\]\([ \t\r\n]*"
    r"|(?m:^[ ]{0,3}\[(?:\\.|[^\]\\\r\n])+\]:[ \t]*)"
)
EXTERNAL = re.compile(r"^[a-z][a-z0-9+.-]*:|^//", re.I)
HTML_TAG = re.compile(r"""</?[A-Za-z][\w:-]*(?=[\s/>])(?:[^<>"']|"[^"]*"|'[^']*')*>""")
PROSE_PATH = re.compile(
    r"""(?<![\w/"':])(?P<value>(?:\.{1,2}/|/)?(?:[\w.%()-]+/)*[\w%()-]+\.[\w]+"""
    r"""(?:[?#][\w%?&=./-]+)?|(?:\.{1,2}/|/)?(?:[\w.%()-]+/)+)(?![\w/])"""
)


@dataclass(frozen=True)
class Link:
    start: int
    end: int
    value: str


def field(text, name):
    match = FRONTMATTER.match(text)
    if match:
        value = re.search(rf"^{re.escape(name)}:[ \t]*(.+(?:\n[ \t]+.+)*)$", match[1], re.M)
        if value:
            return " ".join(value[1].split()).strip("'\"")
    return None


def fold(text):
    return "".join(char for char in unicodedata.normalize("NFKD", text.casefold())
                   if not unicodedata.combining(char))


def find(roots, args):
    query = fold(args.query.strip())
    if not query:
        raise InputError("query must not be empty")
    if not 1 <= args.limit <= 200:
        raise InputError("limit must be between 1 and 200")
    matches = []
    for root in dict.fromkeys(roots):
        safe(root, DOCS)
        for path in walk(root):
            if (not path.is_relative_to(DOCS) or path.suffix.casefold() not in MARKDOWN | {".txt"}
                    or ("archive" in path.parts and not args.archive)):
                continue
            text = safe(root, path).read_bytes().decode("utf-8-sig")
            for number, line in enumerate(text.splitlines(), 1):
                offset = fold(line).find(query)
                if offset < 0:
                    continue
                start = max(0, offset - 45)
                snippet = line[start:start + 180].strip()
                matches.append((not bool(HEADING.fullmatch(line)), str(root), path.as_posix(), number,
                                {"scope": scope_for(path).as_posix(), "status": field(text, "status"),
                                 "excerpt": snippet}))
    matches.sort(key=lambda hit: hit[:4])
    return {"results": [
        {"root": root, "path": path, "line": line} | fields
        for _, root, path, line, fields in matches[:args.limit]
    ], "omitted": max(0, len(matches) - args.limit)}, 0


def mask_code(text):
    return mask(INLINE_CODE, mask(INDENTED_CODE, mask(BLOCKS, text)))


def mask(pattern, text):
    return pattern.sub(lambda match: re.sub(r"[^\r\n]", " ", match[0]), text)


def links(text):
    clean = mask_code(text)
    cursor = 0
    for match in START_LINK.finditer(clean):
        start = match.end()
        if start < cursor or start >= len(clean):
            continue
        opens = 0
        angled = clean[start] == "<"
        start += angled
        stop = start
        while stop < len(clean):
            char = clean[stop]
            if char == "\\" and stop + 1 < len(clean):
                stop += 2
                continue
            if angled:
                if char in ">\r\n":
                    break
            elif char.isspace() or (char == ")" and opens == 0):
                break
            elif char == "(":
                opens += 1
            elif char == ")":
                opens -= 1
            stop += 1
        if stop == start or opens or (angled and clean[stop:stop + 1] != ">"):
            continue
        cursor = stop + angled
        trailer = clean[cursor:]
        if "](" in match[0] and not re.match(
            r"""[ \t\r\n]*(?:(?:"[^"\r\n]*"|'[^'\r\n]*'|\([^)\r\n]*\))[ \t\r\n]*)?\)""",
            trailer,
        ):
            continue
        yield Link(start, stop, text[start:stop])


def target_for(path, value):
    raw = re.sub(r"\\([!\"#$%&'()*+,\-./:;<=>?@\[\]\\^_`{|}~])", r"\1", value)
    if EXTERNAL.match(raw):
        return None
    filename, _, anchor = raw.partition("#")
    filename = unquote(filename.partition("?")[0])
    if not filename:
        return path, unquote(anchor)
    target = Path(posixpath.normpath(filename.lstrip("/") if filename.startswith("/")
                                    else posixpath.join(path.parent.as_posix(), filename)))
    return target, unquote(anchor)


def anchors(text):
    clean = mask(BLOCKS, FRONTMATTER.sub("", text))
    matches = [(match.start(), match[1]) for match in HEADING.finditer(clean)]
    matches += [(match.start(), match[1]) for match in re.finditer(
        r"(?m)^([^\r\n]+)\r?\n[ ]{0,3}(?:=+|-+)[ \t]*$", clean)]
    result = set(re.findall(r"""(?i)<(?:a|span)\b[^>]*\b(?:id|name)=["']([^"']+)["']""", clean))
    for _, title in sorted(matches):
        title = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", title.strip())
        slug = "".join(char for char in title.lower()
                       if char.isalnum() or char in "-_ " or unicodedata.category(char).startswith("M"))
        slug = slug.replace(" ", "-")
        candidate, count = slug, 0
        while candidate in result:
            count += 1
            candidate = f"{slug}-{count}"
        result.add(candidate)
    return result


def diagnostic(code, path, target=None, **extra):
    result = {"code": code, "path": path.as_posix()} | extra
    return result if target is None else result | {"target": target}


def git(root, *args, data=None, allowed=(0,)):
    result = subprocess.run(
        ["git", "-C", str(root), *args], input=data, capture_output=True,
        env=os.environ | {"GIT_OPTIONAL_LOCKS": "0", "GIT_LITERAL_PATHSPECS": "1"}, check=False,
    )
    if result.returncode not in allowed:
        raise InputError(result.stderr.decode("utf-8", "replace").strip()
                         or f"git {args[0]} failed ({result.returncode})")
    return result


class Snapshot:
    def __init__(self, root, revision=None):
        self.root = root
        self.revision = revision
        self.texts = {}
        self.entries = {}
        if revision is None:
            self.paths = set(walk(root, tickets=True))
            installed = root / INSTALLATION
            if installed.is_dir() and not installed.is_symlink() and not installed.parent.is_symlink():
                self.paths.update(path.relative_to(root) for path in installed.iterdir())
            return
        if revision == "index":
            raw = git(root, "ls-files", "-z", "--stage").stdout
        else:
            raw = git(root, "ls-tree", "-r", "-z", revision).stdout if revision else b""
        for record in raw.split(b"\0")[:-1]:
            meta, name = record.split(b"\t", 1)
            mode, middle, last = meta.decode("ascii").split()
            if revision == "index" and last != "0":
                raise InputError("pre-commit cannot check an unmerged index")
            path = Path(os.fsdecode(name))
            if any(part in EXCLUDED - {".knowledge"} for part in path.parts):
                continue
            self.entries[path] = (mode, middle if revision == "index" else last)
        self.paths = self.entries.keys()

    def load_documents(self):
        """Read every tracked Markdown file with one Git process instead of one per file."""
        names = sorted({name for path, (mode, name) in self.entries.items()
                        if mode.startswith("100") and path.suffix.casefold() in MARKDOWN
                        and name not in self.texts})
        if not names:
            return
        raw = git(self.root, "cat-file", "--batch",
                  data="".join(f"{name}\n" for name in names).encode("ascii")).stdout
        cursor = 0
        for name in names:
            end = raw.index(b"\n", cursor)
            header = raw[cursor:end].split()
            if len(header) != 3:
                raise InputError(f"Git cannot read {name}")
            cursor = end + 1 + int(header[2])
            self.texts[name] = raw[end + 1:cursor]
            cursor += 1

    def read(self, path):
        if self.revision is None:
            file = safe(self.root, path)
            return file.read_bytes() if file.is_file() else None
        record = self.entries.get(path)
        if record is None or not record[0].startswith("100"):
            return None
        if record[1] not in self.texts:
            self.texts[record[1]] = git(self.root, "cat-file", "blob", record[1]).stdout
        return self.texts[record[1]]

    def exists(self, path):
        if self.revision is None:
            return path == Path(".") or safe(self.root, path).exists()
        if any(self.entries.get(parent, ("", ""))[0] == "120000" for parent in (path, *path.parents)):
            raise InputError(f"symlink not allowed: {path}")
        return path in self.paths or any(candidate.is_relative_to(path) for candidate in self.paths)

    def text(self, path):
        raw = self.read(path)
        return raw.decode("utf-8-sig") if raw is not None else None


def link_errors(snapshot, path, text):
    for link in links(text):
        resolved = target_for(path, link.value)
        if resolved is None:
            continue
        target, anchor = resolved
        if not (path.is_relative_to(DOCS) or target.is_relative_to(DOCS)):
            continue
        try:
            exists = snapshot.exists(target)
        except InputError:
            yield diagnostic("unsafe-link", path, link.value)
            continue
        if not exists:
            yield diagnostic("broken-link", path, link.value)
        elif anchor and target.suffix.casefold() in MARKDOWN:
            target_text = snapshot.text(target)
            if target_text is not None and anchor not in anchors(target_text):
                yield diagnostic("broken-anchor", path, link.value)


def checks(snapshot):
    declared = adopted(read_policy(snapshot.read))
    if not declared:
        return [], {}, declared
    snapshot.load_documents()
    docs, errors = {}, []
    directories = {parent for path in snapshot.paths if path.is_relative_to(DOCS) for parent in path.parents}
    for path in sorted(directories | {DOCS}):
        parts = path.parts
        if path == DOCS or (parts[:2] == ("docs", "domains") and (
            len(parts) == 3 or (len(parts) == 5 and parts[3] == "subdomains")
        )):
            if len(parts) > 1 and not snapshot.exists(path / "README.md"):
                errors.append(diagnostic("missing-readme", path / "README.md"))
        elif len(parts) >= 7 and parts[3] == "subdomains" and parts[-2] == "subdomains":
            errors.append(diagnostic("nested-subdomain", path))
        elif len(parts) == 4 and parts[:2] == ("docs", "domains") and parts[3] == "projects":
            errors.append(diagnostic("legacy-projects", path))
    if snapshot.exists(Path("domains")):
        errors.append(diagnostic("legacy-domains", Path("domains")))
    for path in sorted(snapshot.paths):
        if path.suffix.casefold() not in MARKDOWN or ".knowledge" in path.parts:
            continue
        text = snapshot.text(path)
        if text is None:
            continue
        if path.is_relative_to(DOCS):
            docs[path] = text
        errors.extend(link_errors(snapshot, path, text))
    if docs and not snapshot.exists(DOCS / "README.md"):
        errors.append(diagnostic("missing-readme", DOCS / "README.md"))
    return errors, docs, declared


def ages(root, docs):
    cache = {}
    inside_git = git(root, "rev-parse", "--show-toplevel", allowed=(0, 128))
    has_history = (inside_git.returncode == 0
                   and Path(os.fsdecode(inside_git.stdout.rstrip(b"\n"))).resolve() == root
                   and git(root, "rev-parse", "--verify", "HEAD", allowed=(0, 128)).returncode == 0)

    def observed(path):
        if path not in cache:
            value = field(docs[path], "last_verified")
            if value:
                try:
                    cache[path] = date.fromisoformat(value), "last_verified"
                    return cache[path]
                except ValueError:
                    warnings.append(diagnostic("invalid-last-verified", path, value))
            if has_history:
                stamp = git(root, "log", "-1", "--format=%cs", "--", path.as_posix()).stdout.strip()
                if stamp:
                    cache[path] = date.fromisoformat(stamp.decode("ascii")), "git"
                    return cache[path]
            cache[path] = date.fromtimestamp(safe(root, path).stat().st_mtime), "mtime"
        return cache[path]

    warnings = []
    for path, text in docs.items():
        if path.name == "NOW.md" and field(docs[path], "status") != "idle":
            recorded, evidence = observed(path)
            if (date.today() - recorded).days > 30:
                warnings.append(diagnostic("stale-now", path, evidence=evidence))
        for link in links(text):
            resolved = target_for(path, link.value)
            if resolved is None:
                continue
            target, _ = resolved
            if target in docs and "sources" in target.parts:
                recorded, evidence = observed(path)
                source_date, source_evidence = observed(target)
                if source_date > recorded:
                    warnings.append(diagnostic("newer-source", path, target.as_posix(),
                                               evidence=evidence, source_evidence=source_evidence))
    return warnings


def document_warnings(snapshot, docs):
    warnings = []
    edges = {}
    for path, text in docs.items():
        outgoing = set()
        for link in links(text):
            resolved = target_for(path, link.value)
            if resolved:
                outgoing.add(resolved[0])
        edges[path] = outgoing
        if "archive" in path.parts and not any(
            "archive" not in target.parts and target in docs for target in outgoing
        ):
            warnings.append(diagnostic("archive-missing-replacement", path))
        first = next((line.strip() for line in text.splitlines() if line.strip()), "")
        provenance = re.search(r"\bgenerated by\s+[\w./]+\w", first, re.I)
        if "generated" in path.parts and not provenance:
            warnings.append(diagnostic("generated-missing-header", path))
        elif "generated" not in path.parts and "archive" not in path.parts and provenance:
            warnings.append(diagnostic("generated-outside-folder", path))
        if path.name == "NOW.md" and path.parent == scope_for(path):
            status = field(text, "status")
            map_status = field(docs.get(path.with_name("README.md"), ""), "status")
            if {status, map_status} == {"active", "idle"}:
                warnings.append(diagnostic("status-mismatch", path, status=status, map_status=map_status))
    for path in sorted(snapshot.paths):
        if ("generated" not in path.parts or path in docs or not path.is_relative_to(DOCS)
                or path.suffix.casefold() not in {".txt", ".rst"}):
            continue
        first = next((line.strip() for line in (snapshot.text(path) or "").splitlines()
                      if line.strip()), "")
        if not re.search(r"\bgenerated by\s+[\w./]+\w", first, re.I):
            warnings.append(diagnostic("generated-missing-header", path))
    pending = [
        path for path in docs if path.name in {"README.md", "NOW.md"} and path.parent == scope_for(path)
    ]
    reachable = set()
    while pending:
        path = pending.pop()
        if path not in reachable:
            reachable.add(path)
            pending.extend(edges.get(path, set()) & docs.keys() - reachable)
    for path in sorted(docs.keys() - reachable):
        if not {"sources", "archive", "generated", "_template"} & set(path.parts):
            warnings.append(diagnostic("orphan-note", path))
    return warnings


def scaffold_warnings(snapshot):
    """Report the parts of the complete setup that a scope lacks."""
    scopes = {DOCS, DEFAULT_DOMAIN}
    for path in snapshot.paths:
        if path.is_relative_to(DOCS):
            scope = scope_for(path)
            scopes.add(scope)
            if scope.parent.name == "subdomains":
                scopes.add(scope.parent.parent)
    for scope in sorted(scopes):
        expected = (*SCOPE_FILES, *(KIT_FILES if scope == DOCS else ()), *COLLECTIONS)
        missing = [name for name in expected if not snapshot.exists(scope / name)]
        if missing:
            yield diagnostic("missing-scaffold", scope, missing=missing)


def staged_check(root):
    toplevel = Path(os.fsdecode(git(root, "rev-parse", "--show-toplevel").stdout.rstrip(b"\n"))).resolve()
    if toplevel != root:
        raise InputError("pre-commit requires the Git repository root")
    base = git(root, "rev-parse", "--verify", "HEAD", allowed=(0, 128)).stdout.decode("ascii").strip()
    current, old = Snapshot(root, "index"), Snapshot(root, base)
    changes = git(root, "diff", "--cached", "--name-status", "-z", "-M", "--").stdout.split(b"\0")
    renames = {}
    changed = set()
    tokens = iter(changes[:-1])
    for kind in tokens:
        source = os.fsdecode(next(tokens))
        changed.add(source)
        if kind.startswith((b"R", b"C")):
            destination = os.fsdecode(next(tokens))
            changed.add(destination)
            if kind.startswith(b"R"):
                renames[destination] = source
    errors, docs, declared = checks(current)
    before, _, was_declared = checks(old)
    if declared and installation_state(current) == "modified":
        errors.append(diagnostic("modified-installation", INSTALLATION))
    if was_declared and installation_state(old) == "modified":
        before.append(diagnostic("modified-installation", INSTALLATION))

    def key(item, rename=False):
        path = item["path"]
        return item["code"], renames.get(path, path) if rename else path, item.get("target")

    previous = Counter(key(item) for item in before)
    new = []
    for item in errors:
        match = key(item, rename=True)
        if previous[match]:
            previous[match] -= 1
        else:
            new.append(item)
    def inbound(snapshot, path):
        if path not in snapshot.paths or path.suffix.casefold() not in MARKDOWN:
            return False
        return any(
            (target := target_for(path, link.value)) and target[0].is_relative_to(DOCS)
            for link in links(snapshot.text(path) or "")
        )

    relevant = bool(new or (changed and (declared != was_declared or any(
        path.is_relative_to(DOCS) or path.is_relative_to("domains")
        or (declared and inbound(current, path)) or (was_declared and inbound(old, path))
        for path in map(Path, changed)
    ))))
    return {"status": "checked" if relevant else "nothing-checked",
            "documents": len(docs) if relevant else 0, "errors": new, "warnings": []}, bool(new)


def check(root, args):
    if args.pre_commit:
        if args.inventory:
            raise InputError("inventory cannot be checked in pre-commit mode")
        return staged_check(root)
    snapshot = Snapshot(root)
    errors, docs, declared = checks(snapshot)
    warnings = document_warnings(snapshot, docs) + ages(root, docs)
    if not declared:
        warnings.append(diagnostic("not-adopted", DOCS))
    elif snapshot.exists(INSTALLATION):
        warnings.extend(scaffold_warnings(snapshot))
    try:
        installation = installation_state(snapshot)
    except InputError:
        installation = "modified"
    if installation == "modified":
        errors.append(diagnostic("modified-installation", INSTALLATION))
    elif installation == "unverifiable":
        warnings.append(diagnostic("version-unverifiable", INSTALLATION,
                                   message="Installed version cannot be verified without the skill."))
    result = {"status": "checked" if docs else "nothing-checked",
              "documents": len(docs), "errors": errors, "warnings": warnings,
              "installation": installation}
    if args.inventory:
        result["inventory"] = audit_inventory(root, args)
    return result, bool(errors or not docs or result.get("inventory", {}).get("status", "complete") != "complete")


def managed_path(root, value, *, destination=False):
    path = relative(value)
    if (path == DOCS or path.is_relative_to("docs/agents") or path.is_relative_to(STATE)
            or any(part in EXCLUDED for part in path.parts)
            or (path.is_relative_to("tmp") and not path.is_relative_to("tmp/.issues"))):
        raise InputError(f"reserved path: {path}")
    file = safe(root, path)
    for parent in path.parents:
        if parent == Path("."):
            continue
        directory = root / parent
        if directory.exists() and not directory.is_dir():
            raise InputError(f"path collision: {parent}")
    for item in (path, *path.parents):
        folder = root / item.parent
        if item != Path(".") and folder.is_dir():
            names = {entry.name for entry in folder.iterdir()}
            if item.name not in names and any(
                unicodedata.normalize("NFC", name).casefold() ==
                unicodedata.normalize("NFC", item.name).casefold() for name in names
            ):
                reason = "case collision" if destination else "incorrect path spelling"
                raise InputError(f"{reason}: {item}")
    if destination:
        if file.exists():
            raise InputError(f"destination collision: {path}")
    return path, file


def protected(root, path):
    if any((root / directory / "SKILL.md").is_file() for directory in path.parents):
        return "skill"
    return next((part for part in path.parts if part in {"sources", "generated"}), None)


def accepted(path, text):
    status = (field(text, "status") or "").casefold()
    return "adr" in path.parts and status not in {
        "draft", "proposed", "rejected", "superseded", "deprecated",
    } and not re.fullmatch(r"superseded by adr-\d+", status)


def markdown_inputs(root):
    for path in walk(root, tickets=True):
        if path.suffix.casefold() in MARKDOWN:
            data, mode = image(root, path)
            yield path, data, mode


class HTMLReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references = []

    def handle_starttag(self, tag, attrs):
        self.references.extend(value for key, value in attrs
                               if key in {"href", "src", "poster", "data"} and value)


def mentions(text, occupied):
    non_code = mask(INDENTED_CODE, mask(BLOCKS, text))
    for inline in INLINE_CODE.finditer(non_code):
        value = inline[0].strip("`").strip()
        if PROSE_PATH.fullmatch(value) or (
            "/" in value and (
                re.fullmatch(r"[^][<>\r\n]+\.[\w]+(?:#[\w%-]+)?", value)
                or re.fullmatch(r"/?[\w.%() -]+(?:/[\w.%() -]+)+", value)
            )
        ):
            yield value, "plain-text"
    clean = list(mask(INLINE_CODE, non_code))
    for start, stop in occupied:
        clean[start:stop] = " " * (stop - start)
    parser = HTMLReferences()
    for match in HTML_TAG.finditer("".join(clean)):
        parser.feed(match[0])
        clean[match.start():match.end()] = " " * len(match[0])
    parser.close()
    yield from ((value, "html") for value in parser.references)
    stripped = "".join(clean)
    for quoted in re.finditer(
        r"""(["'])([^"'<>[\]\r\n]*\s[^"'<>[\]\r\n]*\.[\w]+(?:#[\w%-]+)?)\1""", stripped
    ):
        value = quoted[2]
        if "/" in value or quoted[0].startswith('"'):
            yield value, "plain-text"
            clean[quoted.start():quoted.end()] = " " * len(quoted[0])
    for word in PROSE_PATH.finditer("".join(clean)):
        yield word["value"], "plain-text"


def mention_targets(root, path, value, kind):
    target = target_for(path, value)
    if target is None:
        return {}
    candidates = {target}
    if kind == "plain-text" and not value.startswith(("./", "../", "/")):
        root_target = target_for(Path("prose.md"), value)
        if root_target and root_target != target:
            matches = set()
            for candidate in (target, root_target):
                name = candidate[0]
                if (name != Path(".") and ".." not in name.parts and not EXCLUDED.intersection(name.parts)
                        and (not name.is_relative_to("tmp") or name.is_relative_to("tmp/.issues"))):
                    try:
                        if safe(root, name).exists():
                            matches.add(candidate)
                    except InputError:
                        continue
            candidates = matches or candidates
    return candidates


def move_plan(root, args):
    if len(args.paths) != 2:
        raise InputError("move requires SOURCE and DESTINATION")
    source, old = managed_path(root, args.paths[0])
    destination, _ = managed_path(root, args.paths[1], destination=True)
    if (source == destination or destination.is_relative_to(source)
            or not old.exists() or protected(root, source) == "skill"):
        raise InputError(f"invalid or protected move source: {source}")
    if protected(root, destination) == "skill":
        raise InputError(f"protected move destination: {destination}")
    contents, removed = [], []
    if old.is_dir():
        def fail(error):
            raise error

        for directory, dirs, names in os.walk(old, onerror=fail, followlinks=False):
            removed.append(Path(directory).relative_to(root))
            if not names and not dirs:
                raise InputError("cannot move an empty directory")
            for name in sorted(dirs + names):
                item = Path(directory) / name
                path = item.relative_to(root)
                if (item.is_symlink() or protected(root, path) == "skill"
                        or any(part in EXCLUDED for part in path.parts)):
                    raise InputError(f"unsafe or protected move member: {path}")
                if name in names:
                    contents.append(path)
    else:
        contents = [source]
    mapping = {path: destination / path.relative_to(source) for path in sorted(contents)}

    def mapped(path):
        return destination / path.relative_to(source) if path.is_relative_to(source) else path

    edits, originals, output = {}, {}, {}
    unrewritten, decisions, inputs = [], [], {}
    for path in mapping:
        originals[path] = image(root, path)
        output[path] = originals[path]
    for path, data, mode in markdown_inputs(root):
        inputs[path.as_posix()] = sha256(data)
        text = data.decode("utf-8")
        changes, occupied = [], []
        new_path = mapped(path)
        rule = protected(root, path) or protected(root, new_path)
        for link in links(text):
            occupied.append((link.start, link.end))
            resolved = target_for(path, link.value)
            if resolved is None:
                continue
            target, _ = resolved
            new_target = mapped(target)
            if new_target == target and path == new_path:
                continue
            if link.value.startswith("/") or rule:
                if new_target != target or (
                    not link.value.startswith("/") and target_for(new_path, link.value) != resolved
                ):
                    unrewritten.append(diagnostic(rule or "root-relative", path, link.value))
                continue
            if target_for(new_path, link.value) == (new_target, resolved[1]):
                continue
            if ".." in target.parts:
                raise InputError(f"link points outside root in {path}: {link.value}")
            suffix = re.search(r"[?#].*$", link.value)
            replacement = quote(posixpath.relpath(new_target.as_posix(), new_path.parent.as_posix()),
                                safe="/-._~")
            if link.value.partition("#")[0].partition("?")[0].endswith("/"):
                replacement += "/"
            changes.append((link.start, link.end, replacement + (suffix[0] if suffix else "")))
        for value, kind in mentions(text, occupied):
            candidates = mention_targets(root, path, value, kind)
            relative_target = target_for(path, value)
            if (any(mapped(target) != target for target, _ in candidates)
                    or (relative_target in candidates and target_for(new_path, value) != relative_target)):
                details = {"candidates": sorted(target.as_posix() for target, _ in candidates)
                           } if len(candidates) > 1 else {}
                unrewritten.append(diagnostic("ambiguous" if details else kind, path, value, **details))
        if changes:
            if accepted(path, text):
                decisions.append(path.as_posix())
            for start, end, replacement in reversed(changes):
                text = text[:start] + replacement + text[end:]
            after = (text.encode("utf-8"), mode)
            if path in mapping:
                output[path] = after
            else:
                edits[path] = ((data, mode), after)
    for path, new_path in mapping.items():
        managed_path(root, new_path, destination=True)
        edits[new_path] = (None, output[path])
    for path in mapping:
        edits[path] = (originals[path], None)
    edits |= inventory_edit(root, mapping, edits)
    return {"source": str(source), "destination": str(destination),
            "unrewritten": unrewritten, "decisions": sorted(decisions),
            "directory_moves": [
                {"source": str(path), "destination": str(mapped(path)),
                 "mode": stat.S_IMODE(safe(root, path).stat().st_mode)}
                for path in sorted(removed, key=lambda value: (-len(value.parts), value.as_posix()))
            ],
            "not_scanned": ["tmp/ except tmp/.issues/", *sorted(EXCLUDED)],
            "input_fingerprint": sha256(canonical(inputs))}, edits


def head_has_bytes(root, path, data):
    if not (root / ".git").exists():
        return False
    object_name = f"HEAD:{path.as_posix()}"
    if git(root, "cat-file", "-t", object_name, allowed=(0, 128)).stdout.strip() != b"blob":
        return False
    if git(root, "cat-file", "blob", object_name).stdout != data:
        return False
    tracked = git(root, "ls-tree", "-z", "HEAD", "--", path.as_posix()).stdout
    return tracked.startswith(b"100")


def git_recovery(root, path, identical_head):
    if not identical_head:
        return False
    if git(root, "diff", "--cached", "--name-only", "-z", "--", path.as_posix()).stdout:
        return False
    attributes = git(root, "check-attr", "-z", "filter", "working-tree-encoding",
                     "text", "eol", "--", path.as_posix()).stdout.split(b"\0")
    autocrlf = git(root, "config", "--get", "core.autocrlf", allowed=(0, 1)).stdout.strip().lower()
    return (autocrlf in {b"", b"false", b"no", b"off", b"0"}
            and all(value in {b"unspecified", b"unset"} for value in attributes[2::3]))


def delete_plan(root, args):
    trash = STATE / "trash"
    folder = safe(root, trash)
    trash_paths = sorted(folder.iterdir()) if folder.is_dir() else []
    residues = {"identical_copies": [],
                "unverified_areas": ["git-history", "graphify-out", "derived-content",
                                     "excluded-and-external-paths"]}
    if args.purge:
        if args.paths or args.include_protected:
            raise InputError("--purge takes no file or --include-protected")
        return {"purge": [path.name for path in trash_paths],
                "residues": residues}, {
            path.relative_to(root): (image(root, path.relative_to(root)), None) for path in trash_paths
        }
    if len(args.paths) != 1:
        raise InputError("delete requires exactly one file")
    path, _ = managed_path(root, args.paths[0])
    before = image(root, path)
    if before is None:
        raise InputError(f"file does not exist: {path}")
    kind = protected(root, path)
    if (kind in {"skill", "generated"}
            or (not args.include_protected and (
                kind == "sources" or ("adr" in path.parts and
                                      accepted(path, before[0].decode("utf-8")))
            ))):
        raise InputError(f"protected file: {path}")
    references, inputs = [], {}
    for caller, data, _ in markdown_inputs(root):
        if caller == path:
            continue
        inputs[caller.as_posix()] = sha256(data)
        text = data.decode("utf-8")
        markdown = list(links(text))
        addressed = [(link.value, "markdown") for link in markdown]
        addressed.extend(mentions(text, [(link.start, link.end) for link in markdown]))
        for value, label in addressed:
            candidates = mention_targets(root, caller, value, label)
            if any(target == path for target, _ in candidates):
                details = {"candidates": sorted(target.as_posix() for target, _ in candidates)
                           } if len(candidates) > 1 else {}
                references.append(diagnostic("ambiguous" if details else label, caller, value, **details))
    for candidate in sorted(walk(root, tickets=True)):
        if candidate == path:
            continue
        file = safe(root, candidate)
        if file.stat().st_size == len(before[0]) and file.read_bytes() == before[0]:
            residues["identical_copies"].append({"location": "worktree", "path": str(candidate)})
    for existing in trash_paths:
        candidate = existing.relative_to(root)
        contents = image(root, candidate)
        if contents is not None and contents[0] == before[0]:
            residues["identical_copies"].append({"location": "trash", "path": str(candidate)})
    identical_head = head_has_bytes(root, path, before[0])
    if identical_head:
        residues["identical_copies"].append({"location": "HEAD", "path": str(path)})
    record = {"references": references, "input_fingerprint": sha256(canonical(inputs)),
              "residues": residues,
              "recovery_data": "Private recovery data exists until the operation is verified."}
    edits = {}
    if git_recovery(root, path, identical_head):
        record["recovery"] = "HEAD"
    else:
        destination = trash / sha256(canonical([path.as_posix(), sha256(before[0])]))
        if image(root, destination) is not None:
            raise InputError("trash destination already exists; preserve or purge it explicitly")
        edits[destination] = (None, (before[0], 0o600))
        record.update(recovery="trash", trash=destination.as_posix())
    edits[path] = (before, None)
    return record, edits
