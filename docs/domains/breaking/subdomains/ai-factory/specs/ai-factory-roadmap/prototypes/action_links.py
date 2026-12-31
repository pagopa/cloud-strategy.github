"""Prototype: imports between script folders joined with sys.path."""

import ast
import collections
import pathlib
import subprocess

fs = [
    pathlib.Path(p)
    for p in subprocess.check_output(
        ["git", "ls-files", ".github/actions/*.py"], text=True
    ).split()
    if "/tests/" not in p
]
def ctx(p):
    return p.parts[2]
owner = collections.defaultdict(set)
for p in fs:
    def has(d):
        return (d / "__init__.py").exists()
    d = p.parent
    if has(d):
        while has(d.parent):
            d = d.parent
        owner[d.name].add(ctx(p))
    owner[p.stem].add(ctx(p))
    if p.parent.name not in ("scripts", ctx(p)) and not has(p.parent):
        owner[p.parent.name].add(ctx(p))
e = collections.defaultdict(list)
amb = []
for p in fs:
    for n in ast.walk(ast.parse(p.read_text())):
        ms = (
            [n.module or ""]
            if isinstance(n, ast.ImportFrom)
            else [a.name for a in n.names]
            if isinstance(n, ast.Import)
            else []
        )
        for m in ms:
            o = owner.get(m.split(".")[0], set())
            if ctx(p) in o or not o:
                continue
            if len(o) > 1:
                amb.append((str(p), m))
                continue
            e[(ctx(p), next(iter(o)))].append(f"{p}:{n.lineno} {m}")
for k, v in sorted(e.items()):
    print(" -> ".join(k), len(v), v[0])
print("ambiguous", len(amb))
