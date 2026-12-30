#!/usr/bin/env python3
import sys

if sys.version_info < (3, 13):
    sys.exit("knowledge requires Python 3.13 or newer; no files were changed")

sys.dont_write_bytecode = True


def main():
    import argparse
    import csv
    import json
    from pathlib import Path

    from documents import check, delete_plan, find, move_plan
    from graph import graph_files
    from layout import (
        INVENTORY,
        OUTCOMES,
        InputError,
        install_plan,
        inventory,
        place,
        transact,
    )

    parser = argparse.ArgumentParser(description="Manage repository knowledge.")
    commands = parser.add_subparsers(dest="command", required=True)
    handlers = {"place": place, "find": find, "check": check, "inventory": inventory,
                "graph-files": graph_files}
    plans = {"move": move_plan, "delete": delete_plan, "install": install_plan}
    sub = {name: commands.add_parser(name) for name in (*handlers, *plans)}
    for name, command in sub.items():
        command.add_argument("--root", action="append" if name == "find" else "store")
    sub["place"].add_argument("--artifact", required=True,
                              choices=("spec", "issue", "ticket", "glossary", "adr"))
    for option in ("slug", "feature", "domain", "subdomain", "path"):
        sub["place"].add_argument(f"--{option}")
    sub["place"].add_argument("--scope", choices=("repository",))
    sub["find"].add_argument("query")
    sub["find"].add_argument("--limit", type=int, default=25)
    sub["find"].add_argument("--archive", action="store_true")
    sub["inventory"].add_argument("--output", default=str(INVENTORY))
    sub["inventory"].add_argument("--decide", choices=sorted(OUTCOMES))
    sub["inventory"].add_argument("--destination")
    sub["inventory"].add_argument("--reason")
    sub["inventory"].add_argument("paths", nargs="*")
    sub["check"].add_argument("--inventory", nargs="?", const=str(INVENTORY))
    sub["check"].add_argument("--pre-commit", action="store_true")
    for command in (sub["check"], sub["inventory"]):
        command.add_argument("--exclude-root", action="append", default=[])
    sub["graph-files"].add_argument("domain")
    sub["graph-files"].add_argument("--confidential", action="append", default=[])
    sub["graph-files"].add_argument("--expect")
    for name in plans:
        command = sub[name]
        mode = command.add_mutually_exclusive_group()
        mode.add_argument("--apply", action="store_true")
        mode.add_argument("--resume", action="store_true")
        mode.add_argument("--rollback", action="store_true")
        command.add_argument("--expect")
    for name in ("move", "delete"):
        sub[name].add_argument("paths", nargs="*")
    sub["delete"].add_argument("--include-protected", action="store_true")
    sub["delete"].add_argument("--purge", action="store_true")
    args = parser.parse_args()

    def root(value):
        path = Path(value).expanduser().resolve()
        if not path.is_dir():
            raise InputError(f"invalid root: {value!r} is not a directory")
        return path

    try:
        selected = ([root(value) for value in args.root or ["."]] if args.command == "find"
                    else root(args.root or "."))
        if args.command in plans:
            result, status = transact(selected, args, plans[args.command])
        else:
            result, status = handlers[args.command](selected, args)
    except (InputError, csv.Error, UnicodeError) as error:
        print(f"knowledge: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"knowledge: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return status


if __name__ == "__main__":
    sys.exit(main())
