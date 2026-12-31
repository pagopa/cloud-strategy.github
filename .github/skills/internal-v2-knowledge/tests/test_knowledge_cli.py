import csv
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(os.environ.get(
    "KNOWLEDGE_TEST_SCRIPT", Path(__file__).resolve().parents[1] / "scripts" / "knowledge.py",
))


def write(root, path, text):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    return target


def run(root, command, *args, status=0):
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPT), command, "--root", str(root), *args],
        capture_output=True,
        text=True, check=False,
    )
    assert result.returncode == status, (result.stdout, result.stderr)
    return json.loads(result.stdout) if result.stdout else result.stderr


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "workspace"
    write(root, "AGENTS.md", "Knowledge layout: internal-v2-knowledge\n")
    write(root, "docs/README.md", "# Map\n")
    return root


def test_place_uses_existing_adr_numbering_without_writes(repo):
    write(repo, "docs/adr/007-previous.md", "# Previous decision\n")
    before = sorted(repo.rglob("*"))
    result = run(repo, "place", "--artifact", "adr", "--slug", "new decision")
    assert result["destination"] == "docs/adr/008-new-decision.md"
    assert sorted(repo.rglob("*")) == before


def test_place_preserves_prefixed_adr_convention(repo):
    write(repo, "docs/adr/ADR-009-choices.md", "# Choices\n")
    write(repo, "docs/adr/0006-history.md", "# History\n")
    result = run(repo, "place", "--artifact", "adr", "--slug", "alternative")
    assert result["destination"] == "docs/adr/ADR-0010-alternative.md"


def test_place_lists_all_duplicate_subdomain_owners_without_domain(repo):
    for domain in ("gardens", "printing"):
        write(repo, f"docs/domains/{domain}/subdomains/spring/README.md", "# Spring\n")
    result = run(repo, "place", "--artifact", "glossary", "--subdomain", "spring", status=1)
    assert result["status"] == "ambiguous"
    assert result["candidates"] == [
        "docs/domains/gardens/subdomains/spring",
        "docs/domains/printing/subdomains/spring",
    ]


@pytest.mark.parametrize(("scope", "docs", "tickets"), [
    (("--scope", "repository"), "docs", "tmp/.issues"),
    (("--domain", "gardens"), "docs/domains/gardens", "tmp/.issues/gardens"),
    (("--domain", "gardens", "--subdomain", "spring"), "docs/domains/gardens/subdomains/spring",
     "tmp/.issues/gardens/subdomains/spring"),
])
def test_place_resolves_every_artifact_in_each_scope(repo, scope, docs, tickets):
    write(repo, "docs/domains/gardens/subdomains/spring/README.md", "# Spring\n")
    for kind, options, expected in (
        ("spec", ("--feature", "beds"), f"{docs}/specs/beds/spec.md"),
        ("issue", ("--slug", "frost"), f"{docs}/issues/frost.md"),
        ("ticket", ("--feature", "beds", "--slug", "dig"), f"{tickets}/beds/01-dig.md"),
        ("glossary", (), f"{docs}/GLOSSARY.md"),
        ("adr", ("--slug", "soil"), f"{docs}/adr/0001-soil.md"),
    ):
        assert run(repo, "place", "--artifact", kind, *scope, *options)["destination"] == expected


def test_place_continues_ticket_numbers_within_one_feature(repo):
    for path in ("beds/01-dig.md", "beds/09-plant.md", "paths/20-pave.md"):
        write(repo, f"tmp/.issues/{path}", "# Ticket\n")
    result = run(repo, "place", "--artifact", "ticket", "--feature", "beds", "--slug", "water")
    assert result["destination"] == "tmp/.issues/beds/10-water.md"


def test_place_asks_for_the_scope_when_domains_exist(repo):
    write(repo, "docs/domains/gardens/README.md", "# Gardens\n")
    for kind in ("glossary", "spec"):
        result = run(repo, "place", "--artifact", kind, "--slug", "beds", status=1)
        assert (result["status"], result["candidates"]) == ("ambiguous", ["docs/domains/gardens"])


@pytest.mark.parametrize(("scope", "candidates"), [
    (("--domain", "kitchen"), ["docs/domains/gardens", "docs/domains/printing"]),
    (("--domain", "kitchen", "--subdomain", "spring"),
     ["docs/domains/gardens", "docs/domains/printing"]),
    (("--domain", "gardens", "--subdomain", "winter"),
     ["docs/domains/gardens/subdomains/spring"]),
    (("--domain", "printing", "--subdomain", "spring"), []),
])
def test_place_refuses_a_scope_that_does_not_exist(repo, scope, candidates):
    write(repo, "docs/domains/gardens/subdomains/spring/README.md", "# Spring\n")
    write(repo, "docs/domains/printing/README.md", "# Printing\n")
    for kind in ("spec", "issue", "ticket", "glossary", "adr"):
        result = run(repo, "place", "--artifact", kind, *scope,
                     "--feature", "beds", "--slug", "frost", status=1)
        assert (result["status"], result["destination"]) == ("unknown-scope", None)
        assert result["candidates"] == candidates


def test_place_accepts_the_default_domain_before_it_exists(repo):
    result = run(repo, "place", "--artifact", "glossary", "--domain", "default")
    assert result["destination"] == "docs/domains/default/GLOSSARY.md"


def test_place_explicit_path_does_not_need_an_existing_scope(repo):
    result = run(repo, "place", "--artifact", "glossary", "--domain", "kitchen",
                 "--path", "docs/terms.md")
    assert result["destination"] == "docs/terms.md"


def test_place_keeps_domain_scope_when_subdomains_exist(repo):
    write(repo, "docs/domains/gardens/subdomains/spring/README.md", "# Spring\n")
    result = run(repo, "place", "--artifact", "ticket", "--domain", "gardens",
                 "--feature", "beds", "--slug", "prepare")
    assert result["destination"] == "tmp/.issues/gardens/beds/01-prepare.md"


def test_place_rejects_external_component(repo):
    assert "domain" in run(
        repo, "place", "--artifact", "glossary", "--domain", "../other", status=2,
    )


def test_place_rejects_symlink_destination(repo, tmp_path):
    (repo / "docs" / "guides").symlink_to(tmp_path, target_is_directory=True)
    assert "symlink" in run(
        repo, "place", "--artifact", "issue", "--slug", "seed",
        "--path", "docs/guides/seed.md", status=2,
    )


def test_place_refuses_conflicting_tracker_and_explicit_path(repo):
    write(repo, "AGENTS.local.md", "Knowledge layout: internal-v2-knowledge\nIssue tracker: external\n")
    assert "conflict" in run(
        repo, "place", "--artifact", "issue", "--slug", "work",
        "--path", "docs/issues/work.md", status=2,
    )


def test_place_uses_explicit_tracker_only_for_its_artifacts(repo):
    write(repo, "AGENTS.local.md",
          "Knowledge layout: internal-v2-knowledge\nIssue tracker: external queue\n")
    result = run(repo, "place", "--artifact", "issue", "--slug", "seed")
    assert result["destination"] == "external queue"
    assert result["status"] == "external"
    result = run(repo, "place", "--artifact", "glossary")
    assert result["destination"] == "docs/GLOSSARY.md"


def test_local_policy_mention_does_not_inherit_adoption(repo):
    write(repo, "AGENTS.local.md", "See internal-v2-knowledge for examples.\n")
    result = run(repo, "place", "--artifact", "glossary", status=1)
    assert result["status"] == "not-adopted"
    assert result["destination"] is None


def test_check_dates_documents_by_file_time_before_the_first_commit(repo):
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    write(repo, "docs/NOW.md", "# Now\n")
    os.utime(repo / "docs/NOW.md", (0, 0))
    result = run(repo, "check")
    assert result["errors"] == []
    assert {(item["code"], item["evidence"]) for item in result["warnings"]
            if item["path"] == "docs/NOW.md" and "evidence" in item} == {("stale-now", "mtime")}


def test_find_ranks_accent_insensitive_title_and_counts_omitted(repo):
    write(repo, "docs/notes.md", "# Notes\nLa citta\u0300 prepara un giardino.\n")
    write(repo, "docs/zz-city.md", "---\nstatus: active\n---\n# Città\n")
    write(repo, "docs/archive/old.md", "# Città\n")
    result = run(repo, "find", "CITTA", "--limit", "1")
    assert [(r["path"], r["scope"], r["status"], r["line"]) for r in result["results"]] == [
        ("docs/zz-city.md", "docs", "active", 4),
    ]
    assert result["omitted"] == 1
    result = run(repo, "find", "città", "--archive")
    assert {r["path"] for r in result["results"]} == {
        "docs/notes.md", "docs/zz-city.md", "docs/archive/old.md",
    }


def test_find_searches_explicit_roots_and_skips_symlinks(repo, tmp_path):
    other = tmp_path / "other"
    target = write(other, "docs/guide.md", "# Garden guide\n")
    (repo / "docs" / "alias.md").symlink_to(target)
    result = run(repo, "find", "garden", "--root", str(other))
    assert [(r["root"], r["path"]) for r in result["results"]] == [
        (str(other), "docs/guide.md"),
    ]


def test_find_rejects_empty_query_and_invalid_limit(repo):
    assert "query" in run(repo, "find", " ", status=2)
    assert "limit" in run(repo, "find", "garden", "--limit", "0", status=2)


def test_check_reports_broken_inbound_anchor_but_not_free_folders(repo):
    write(repo, "docs/free/form.md", "# Watering plans\n")
    write(repo, "README.md", "[wrong](docs/free/form.md#missing)\n")
    result = run(repo, "check", status=1)
    assert {(d["code"], d["path"]) for d in result["errors"]} == {
        ("broken-anchor", "README.md"),
    }


def test_check_does_not_follow_symlinked_document(repo, tmp_path):
    target = write(tmp_path, "outside.md", "# Remote\n")
    (repo / "docs" / "alias.md").symlink_to(target)
    write(repo, "docs/README.md", "[remote](alias.md#remote)\n")
    assert run(repo, "check", status=1)["errors"][0]["code"] == "unsafe-link"


def test_check_accepts_heading_anchor_with_inline_code(repo):
    write(repo, "docs/README.md", "# Using `git`\n\n[Jump](#using-git)\n")
    assert run(repo, "check")["errors"] == []


def test_check_distinguishes_empty_scope_from_success(repo):
    (repo / "docs" / "README.md").unlink()
    result = run(repo, "check", status=1)
    assert result["status"] == "nothing-checked"
    assert result["documents"] == 0


def read_inventory(repo):
    with (repo / "tmp" / "knowledge-inventory.tsv").open(newline="", encoding="utf-8") as stream:
        return list(csv.reader(stream, delimiter="\t"))


def test_inventory_preserves_only_decisions_for_unchanged_files(repo):
    write(repo, "docs/specimen.txt", "changed later\n")
    write(repo, "third-party/manual.pdf", "not read as text\n")
    write(repo, "material/raw.bin", "count only\n")
    result = run(repo, "inventory", "--exclude-root", "third-party")
    assert result["excluded"] == {"third-party": 1}
    assert result["other"] == {"material": 1}
    header, *rows = read_inventory(repo)
    assert header == ["path", "sha256", "outcome", "destination", "reason"]
    assert [row[0] for row in rows] == ["AGENTS.md", "docs/README.md", "docs/specimen.txt"]
    for row in rows:
        row[2:] = ["leave", "", "keep"]
    with (repo / "tmp" / "knowledge-inventory.tsv").open("w", newline="", encoding="utf-8") as stream:
        csv.writer(stream, delimiter="\t").writerows([header, *rows])
    write(repo, "docs/specimen.txt", "new bytes\n")
    result = run(repo, "inventory", "--exclude-root", "third-party")
    assert result["changed"] == ["docs/specimen.txt"]
    assert [row[2] for row in read_inventory(repo)[1:]] == ["leave", "leave", "undecided"]


def test_inventory_records_a_decision_only_for_the_named_rows(repo):
    write(repo, "docs/first.md", "# First\n")
    write(repo, "docs/second.md", "# Second\n")
    run(repo, "inventory", "--exclude-root", "AGENTS.md")
    result = run(repo, "inventory", "--decide", "leave", "--reason", "Still current",
                 "docs/first.md", "docs/README.md")
    assert result["decided"] == ["docs/README.md", "docs/first.md"]
    assert [[row[0], *row[2:]] for row in read_inventory(repo)[1:]] == [
        ["docs/README.md", "leave", "", "Still current"],
        ["docs/first.md", "leave", "", "Still current"],
        ["docs/second.md", "undecided", "", ""],
    ]
    run(repo, "inventory", "--decide", "move", "--destination", "docs/guides/second.md",
        "--reason", "Procedure", "docs/second.md")
    assert read_inventory(repo)[3][2:] == ["move", "docs/guides/second.md", "Procedure"]


@pytest.mark.parametrize(("arguments", "message"), [
    (("--decide", "leave", "--reason", "Keep", "docs/unknown.md"), "not in the inventory"),
    (("--decide", "leave", "--reason", "Keep", "docs/changed.md"), "changed since"),
    (("--decide", "leave", "--reason", "Keep"), "at least one path"),
    (("--decide", "leave", "docs/README.md"), "needs --reason"),
    (("--decide", "leave", "--reason", "  ", "docs/README.md"), "needs --reason"),
    (("--decide", "move", "--reason", "Better", "docs/README.md"), "needs --destination"),
    (("--decide", "leave", "--destination", "docs/a.md", "--reason", "Keep", "docs/README.md"),
     "only for move or merge"),
    (("--decide", "move", "--destination", "docs/a.md", "--reason", "Better",
      "docs/README.md", "AGENTS.md"), "one path"),
    (("--decide", "move", "--destination", "../a.md", "--reason", "Better", "docs/README.md"),
     "repository-relative"),
    (("--reason", "Keep", "docs/README.md"), "require --decide"),
])
def test_inventory_rejects_an_invalid_decision_without_writing(repo, arguments, message):
    write(repo, "docs/changed.md", "# Before\n")
    run(repo, "inventory")
    write(repo, "docs/changed.md", "# After\n")
    before = (repo / "tmp/knowledge-inventory.tsv").read_bytes()
    assert message in run(repo, "inventory", *arguments, status=2)
    assert (repo / "tmp/knowledge-inventory.tsv").read_bytes() == before


def test_inventory_refuses_external_and_symlink_outputs(repo, tmp_path):
    assert "output" in run(repo, "inventory", "--output", "../outside.tsv", status=2)
    assert "repository-relative" in run(
        repo, "inventory", "--output", "tmp/../escape.tsv", status=2,
    )
    assert not (repo / "escape.tsv").exists()
    (repo / "tmp").symlink_to(tmp_path, target_is_directory=True)
    assert "symlink" in run(repo, "inventory", status=2)
    assert not (tmp_path / "knowledge-inventory.tsv").exists()


def test_check_inventory_reports_unlisted_documents_separately(repo):
    run(repo, "inventory")
    header, *rows = read_inventory(repo)
    for row in rows:
        row[2:] = ["leave", "", "still current"]
    with (repo / "tmp" / "knowledge-inventory.tsv").open("w", newline="", encoding="utf-8") as stream:
        csv.writer(stream, delimiter="\t").writerows([header, *rows])
    write(repo, "docs/new.md", "# New\n")
    result = run(repo, "check", "--inventory", status=1)["inventory"]
    assert result["status"] == "partial"
    assert result["decided"] == result["applied"] == 2
    assert result["unlisted"] == ["docs/new.md"]


def test_check_inventory_does_not_report_unapplied_deletion_complete(repo):
    run(repo, "inventory")
    header, *rows = read_inventory(repo)
    rows[0][2:] = ["leave", "", "retain policy"]
    rows[1][2:] = ["delete", "", "approved but not applied"]
    with (repo / "tmp" / "knowledge-inventory.tsv").open("w", newline="", encoding="utf-8") as stream:
        csv.writer(stream, delimiter="\t").writerows([header, *rows])
    result = run(repo, "check", "--inventory", status=1)["inventory"]
    assert result["status"] == "pending-application"
    assert (result["decided"], result["applied"]) == (2, 1)


def decide(repo, decisions):
    run(repo, "inventory")
    header, *rows = read_inventory(repo)
    for row in rows:
        outcome, destination = decisions.get(row[0], ("leave", ""))
        row[2:] = [outcome, destination, "reviewed"]
    with (repo / "tmp" / "knowledge-inventory.tsv").open("w", newline="", encoding="utf-8") as stream:
        csv.writer(stream, delimiter="\t").writerows([header, *rows])


def test_inventory_completes_after_moves_that_rewrite_links(repo):
    write(repo, "docs/README.md", "[first](../notes/first.md)\n")
    write(repo, "notes/first.md", "[second](second.md)\n")
    write(repo, "notes/second.md", "[map](../docs/README.md)\n")
    moves = {"notes/first.md": "docs/first.md", "notes/second.md": "docs/plans/second.md"}
    decide(repo, {source: ("move", target) for source, target in moves.items()})
    for source, target in moves.items():
        plan = run(repo, "move", source, target)
        assert "tmp/knowledge-inventory.tsv" in {item["path"] for item in plan["operations"]}
        apply(repo, "move", plan["digest"], source, target)
    assert (repo / "docs/first.md").read_text() == "[second](plans/second.md)\n"
    result = run(repo, "check", "--inventory")["inventory"]
    assert (result["status"], result["applied"], result["unlisted"]) == ("complete", 4, [])
    before = read_inventory(repo)
    assert [row[2:] for row in before if row[0] in moves] == [
        ["move", target, "reviewed"] for target in moves.values()
    ]
    run(repo, "inventory")
    assert read_inventory(repo) == before


def test_inventory_completes_after_a_directory_move(repo):
    write(repo, "notes/a.md", "[map](../docs/README.md)\n")
    write(repo, "notes/deep/b.txt", "plain\n")
    decide(repo, {"notes/a.md": ("move", "docs/kept/tree/a.md"),
                  "notes/deep/b.txt": ("move", "docs/kept/tree/deep/b.txt")})
    plan = run(repo, "move", "notes", "docs/kept/tree")
    apply(repo, "move", plan["digest"], "notes", "docs/kept/tree")
    assert run(repo, "check", "--inventory")["inventory"]["status"] == "complete"


def test_inventory_still_detects_an_edit_to_a_moved_document(repo):
    write(repo, "notes/a.md", "# A\n")
    decide(repo, {"notes/a.md": ("move", "docs/a.md")})
    plan = run(repo, "move", "notes/a.md", "docs/a.md")
    apply(repo, "move", plan["digest"], "notes/a.md", "docs/a.md")
    write(repo, "docs/a.md", "# Changed later\n")
    result = run(repo, "check", "--inventory", status=1)["inventory"]
    assert (result["status"], result["unlisted"]) == ("partial", ["docs/a.md"])


def test_inventory_accepts_an_equivalent_destination_spelling(repo):
    write(repo, "notes/a.md", "# A\n")
    decide(repo, {"notes/a.md": ("move", "./docs/a.md")})
    plan = run(repo, "move", "notes/a.md", "docs/a.md")
    apply(repo, "move", plan["digest"], "notes/a.md", "docs/a.md")
    assert run(repo, "check", "--inventory")["inventory"]["status"] == "complete"


def test_move_does_not_confirm_a_different_inventory_decision(repo):
    write(repo, "notes/a.md", "[map](../docs/README.md)\n")
    write(repo, "notes/stale.md", "[a](a.md)\n")
    decide(repo, {"notes/a.md": ("move", "docs/planned.md")})
    write(repo, "notes/stale.md", "Edited after review: [a](a.md)\n")
    before = read_inventory(repo)
    plan = run(repo, "move", "notes/a.md", "docs/plans/elsewhere.md")
    apply(repo, "move", plan["digest"], "notes/a.md", "docs/plans/elsewhere.md")
    assert read_inventory(repo) == before
    result = run(repo, "check", "--inventory", status=1)["inventory"]
    assert result["changed"] == ["notes/stale.md"]
    assert result["unlisted"] == ["docs/plans/elsewhere.md"]


def test_check_reports_nested_subdomains_and_missing_scope_map(repo):
    write(repo, "docs/domains/gardens/README.md", "# Gardens\n")
    subdomain = "docs/domains/gardens/subdomains/spring"
    write(repo, f"{subdomain}/notes.md", "# Spring\n")
    write(repo, f"{subdomain}/subdomains/beds/README.md", "# Beds\n")
    result = run(repo, "check", status=1)
    assert {(d["code"], d["path"]) for d in result["errors"]} == {
        ("missing-readme", f"{subdomain}/README.md"),
        ("nested-subdomain", f"{subdomain}/subdomains/beds"),
    }


def test_check_reports_legacy_projects_folder(repo):
    write(repo, "docs/domains/gardens/README.md", "# Gardens\n")
    write(repo, "docs/domains/gardens/projects/spring/README.md", "# Spring\n")
    result = run(repo, "check", status=1)
    assert [(d["code"], d["path"]) for d in result["errors"]] == [
        ("legacy-projects", "docs/domains/gardens/projects"),
    ]


def test_check_warns_on_stale_now_and_source_without_failing(repo):
    write(repo, "docs/NOW.md", "---\nlast_verified: 2020-01-01\n---\n"
          "# Now\n[Log](sources/log.md)\n")
    write(repo, "docs/sources/log.md", "---\nlast_verified: 2020-02-01\n---\n# Log\n")
    result = run(repo, "check")
    assert {(d["code"], d["path"]) for d in result["warnings"]
            if d["code"] in {"stale-now", "newer-source"}} == {
        ("stale-now", "docs/NOW.md"),
        ("newer-source", "docs/NOW.md"),
    }


@pytest.mark.parametrize(("handoff_status", "expected"), [
    ("idle", []),
    ("active", [{"code": "stale-now", "path": "docs/NOW.md", "evidence": "last_verified"}]),
])
def test_check_ages_only_non_idle_handoffs(repo, handoff_status, expected):
    write(repo, "docs/NOW.md",
          f"---\nstatus: {handoff_status}\nlast_verified: 2020-01-01\n---\n# Current Work\n")
    result = run(repo, "check")
    assert [item for item in result["warnings"] if item["code"] == "stale-now"] == expected


@pytest.mark.parametrize(("map_status", "handoff_status", "warns"), [
    ("active", "idle", True),
    ("idle", "active", True),
    ("active", "active", False),
    ("retired", "idle", False),
    (None, "idle", False),
    ("active", None, False),
])
def test_check_warns_when_map_and_handoff_statuses_contradict(repo, map_status, handoff_status, warns):
    def document(status):
        return (f"---\nstatus: {status}\n---\n" if status else "") + "# Garden\n"

    write(repo, "docs/domains/garden/README.md", document(map_status))
    write(repo, "docs/domains/garden/NOW.md", document(handoff_status))
    result = run(repo, "check")
    assert [item for item in result["warnings"] if item["code"] == "status-mismatch"] == ([{
        "code": "status-mismatch", "path": "docs/domains/garden/NOW.md",
        "status": handoff_status, "map_status": map_status,
    }] if warns else [])


COLLECTIONS = ("adr", "archive", "generated", "guides", "issues", "sources", "specs")
WORKING_FILES = ("README.md", "NOW.md", "GLOSSARY.md", "architecture.md")


def scaffold(root, scope):
    for name in WORKING_FILES:
        write(root, f"{scope}/{name}", "# Garden\n")
    for name in COLLECTIONS:
        write(root, f"{scope}/{name}/.gitkeep", "")


def missing_scaffold(root):
    return {item["path"]: item["missing"] for item in run(root, "check")["warnings"]
            if item["code"] == "missing-scaffold"}


def test_check_reports_scaffold_gaps_in_every_scope_of_an_installed_vault(repo):
    write(repo, "docs/domains/garden/subdomains/greenhouse/guides/water.md", "# Water\n")
    write(repo, "docs/domains/garden/README.md", "# Garden\n")
    write(repo, "docs/domains/garden/subdomains/greenhouse/README.md", "# Greenhouse\n")
    assert missing_scaffold(repo) == {}

    plan = run(repo, "install")
    apply(repo, "install", plan["digest"])
    kit = ("knowledge-guide.md", "knowledge-templates.md")
    gaps = missing_scaffold(repo)
    assert set(gaps) == {
        "docs", "docs/domains/default", "docs/domains/garden",
        "docs/domains/garden/subdomains/greenhouse",
    }
    assert set(gaps["docs"]) == {*WORKING_FILES[1:], *COLLECTIONS, *kit}
    assert set(gaps["docs/domains/default"]) == {*WORKING_FILES, *COLLECTIONS}
    assert set(gaps["docs/domains/garden/subdomains/greenhouse"]) == {
        *WORKING_FILES[1:], *COLLECTIONS} - {"guides"}

    for scope in gaps:
        scaffold(repo, scope)
    for name in kit:
        write(repo, f"docs/{name}", "# Kit\n")
    assert missing_scaffold(repo) == {}

    (repo / "docs/domains/garden/NOW.md").unlink()
    assert missing_scaffold(repo) == {"docs/domains/garden": ["NOW.md"]}


def test_check_warns_when_an_archive_has_no_live_replacement(repo):
    write(repo, "docs/current.md", "# Current\n")
    archived = write(repo, "docs/archive/old.md", "# Old\n[Self](old.md)\n")
    result = run(repo, "check")
    assert ("archive-missing-replacement", "docs/archive/old.md") in {
        (d["code"], d["path"]) for d in result["warnings"]
    }
    archived.write_text("# Old\n[Replacement][current]\n\n[current]: ../current.md\n")
    assert "archive-missing-replacement" not in {d["code"] for d in run(repo, "check")["warnings"]}


def test_check_warns_only_for_missing_or_misplaced_provenance(repo):
    write(repo, "docs/generated/bad.md", "# Missing provenance\n")
    write(repo, "docs/generated/good.md", "\n# Generated by scripts/build.py\n")
    write(repo, "docs/misplaced.md", "<!-- Generated by scripts/build.py -->\n# Notes\n")
    write(repo, "docs/generated/image.bin", "not a document\n")
    result = run(repo, "check")
    assert {(d["code"], d["path"]) for d in result["warnings"] if d["code"].startswith("generated-")} == {
        ("generated-missing-header", "docs/generated/bad.md"),
        ("generated-outside-folder", "docs/misplaced.md"),
    }


def test_check_warns_about_disconnected_cycles_not_reachable_cycles(repo):
    write(repo, "docs/README.md", "# Map\n[Reachable](a.md)\n")
    write(repo, "docs/a.md", "[Back](README.md)\n")
    write(repo, "docs/b.md", "[Forward](c.md)\n")
    write(repo, "docs/c.md", "[Back](b.md)\n")
    assert {d["path"] for d in run(repo, "check")["warnings"] if d["code"] == "orphan-note"} == {
        "docs/b.md", "docs/c.md",
    }


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "core.hooksPath=/dev/null", *args],
        capture_output=True, check=True,
    )


def test_precommit_uses_staged_tree_not_unstaged_repair(repo):
    git(repo, "init")
    write(repo, "docs/README.md", "# Map\n[Log](log.md#log)\n")
    git(repo, "add", ".")
    write(repo, "docs/log.md", "# Log\n")
    result = run(repo, "check", "--pre-commit", status=1)
    assert [(d["code"], d["path"], d["target"]) for d in result["errors"]] == [
        ("broken-link", "docs/README.md", "log.md#log"),
    ]


@pytest.mark.parametrize("old_link,new_link,relevant", [
    ("# Outside\n", "[Map](docs/README.md#map)\n", True),
    ("[Map](docs/README.md#map)\n", "# Removed inbound link\n", True),
    ("# Outside\n", "# Still outside\n", False),
])
def test_precommit_classifies_changes_to_inbound_links(repo, monkeypatch, old_link, new_link, relevant):
    git(repo, "init")
    write(repo, "README.md", old_link)
    git(repo, "add", ".")
    baseline = git(repo, "write-tree").stdout.decode().strip()
    write(repo, "README.md", new_link)
    git(repo, "add", "README.md")
    write(repo, "README.md", "[Unstaged](docs/missing.md)\n")
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    import documents

    actual_git = documents.git

    def against_tree(root, *args, **kwargs):
        if args == ("rev-parse", "--verify", "HEAD"):
            return actual_git(root, "rev-parse", "--verify", baseline, **kwargs)
        if args[:2] == ("diff", "--cached"):
            return actual_git(root, *args[:-1], baseline, "--", **kwargs)
        return actual_git(root, *args, **kwargs)

    monkeypatch.setattr(documents, "git", against_tree)
    result, status = documents.staged_check(repo.resolve())
    assert status == 0
    assert result["status"] == ("checked" if relevant else "nothing-checked")
    assert result["documents"] == int(relevant)


def apply(root, command, digest, *args, status=0):
    return run(root, command, *args, "--apply", "--expect", digest, status=status)


def test_move_preserves_link_targets_and_non_destination_bytes(repo):
    source = "docs/guides/track_(old).md"
    target = "docs/field/new track.md"
    body = b"# Trail\r\n\r\n[map](../README.md#map \"Title\")\r\n"
    write(repo, source, "").write_bytes(body)
    original = b"# Map\r\n[trail](<guides/track_(old).md#trail> 'Title')\r\n" \
               b"[trail]: guides/track_(old).md#trail\r\n" \
               b"`[literal](guides/track_(old).md#trail)`\r\n"
    write(repo, "docs/README.md", "").write_bytes(original)
    issue = write(repo, "tmp/.issues/garden/01-trail.md",
                  "[trail](../../../docs/guides/track_(old).md#trail)\n")
    plan = run(repo, "move", source, target)
    assert (repo / source).read_bytes() == body
    assert not (repo / target).exists()
    apply(repo, "move", plan["digest"], source, target)
    assert (repo / target).read_bytes() == body
    assert not (repo / source).exists()
    assert (repo / "docs/README.md").read_bytes() == (
        b"# Map\r\n[trail](<field/new%20track.md#trail> 'Title')\r\n"
        b"[trail]: field/new%20track.md#trail\r\n"
        b"`[literal](guides/track_(old).md#trail)`\r\n"
    )
    assert issue.read_text() == "[trail](../../../docs/field/new%20track.md#trail)\n"


def test_move_reports_unrewritten_references_from_protected_and_html(repo):
    source = "docs/old.md"
    target = "docs/new.md"
    write(repo, source, "# Old\n")
    refs = {
        "docs/sources/record.md": "[old](../old.md)\n",
        "docs/generated/record.md": "[old](../old.md)\n",
        ".github/skills/fixture/SKILL.md": "[old](../../../docs/old.md)\n",
        "docs/links.md": '<a href="old.md">old</a>\n[old](/docs/old.md)\nold.md\n',
    }
    for path, text in refs.items():
        write(repo, path, text)
    plan = run(repo, "move", source, target)
    assert {item["path"] for item in plan["unrewritten"]} == refs.keys()
    assert sum(item["path"] == "docs/links.md" for item in plan["unrewritten"]) == 3
    apply(repo, "move", plan["digest"], source, target)
    assert {path: (repo / path).read_text() for path in refs} == refs


def test_move_reports_ambiguous_prose_and_html_without_rewriting_them(repo):
    write(repo, "docs/old.md", "# Old\n")
    write(repo, "docs/nested/docs/old.md", "# A different note\n")
    text = (
        "# See docs/old.md\n"
        "- `../old.md#old`\n"
        "<a href=../old.md#old>Old</a>\n"
        "[root](/docs/old.md#old)\n"
        "[unused]: <../old.md#old> \"Title\"\n"
    )
    caller = write(repo, "docs/nested/refs.md", text)
    plan = run(repo, "move", "docs/old.md", "docs/moved.md")
    assert {(item["code"], item["target"]) for item in plan["unrewritten"]} == {
        ("ambiguous", "docs/old.md"), ("plain-text", "../old.md#old"),
        ("html", "../old.md#old"), ("root-relative", "/docs/old.md#old"),
    }
    apply(repo, "move", plan["digest"], "docs/old.md", "docs/moved.md")
    assert caller.read_text() == text.replace("[unused]: <../old.md", "[unused]: <../moved.md")


def test_move_reports_repository_relative_basename_in_prose(repo):
    source = write(repo, "root-note.md", "# Root note\n")
    nested = write(repo, "docs/root-note.md", "# Different note\n")
    caller = write(repo, "docs/README.md", "# Map\nSee `root-note.md`.\n")
    plan = run(repo, "move", "root-note.md", "docs/new-name.md")
    assert plan["unrewritten"] == [{
        "code": "ambiguous", "path": "docs/README.md", "target": "root-note.md",
        "candidates": ["docs/root-note.md", "root-note.md"],
    }]
    apply(repo, "move", plan["digest"], "root-note.md", "docs/new-name.md")
    assert not source.exists()
    assert nested.read_text() == "# Different note\n"
    assert caller.read_text() == "# Map\nSee `root-note.md`.\n"


def test_move_lock_directory_creation_does_not_change_its_own_plan(repo):
    source = "notes/old.md"
    target = "docs/new/notes.md"
    text = "# Notes\nSee `tmp/` for the working copy.\n"
    write(repo, source, text)
    assert not (repo / "tmp").exists()
    plan = run(repo, "move", source, target)
    apply(repo, "move", plan["digest"], source, target)
    assert (repo / target).read_text() == text


def test_move_rewrites_only_accepted_decision_destination(repo):
    write(repo, "docs/old.md", "# Old\n")
    adr = write(repo, "docs/adr/001-choice.md", "# Choice\n[Keep this wording](../old.md)\n")
    plan = run(repo, "move", "docs/old.md", "docs/new.md")
    assert plan["decisions"] == ["docs/adr/001-choice.md"]
    apply(repo, "move", plan["digest"], "docs/old.md", "docs/new.md")
    assert adr.read_text() == "# Choice\n[Keep this wording](../new.md)\n"


@pytest.mark.parametrize("target", ["../outside.md", "docs/agents/new.md", "docs/alias/new.md"])
def test_move_rejects_external_reserved_and_symlink_paths(repo, tmp_path, target):
    source = write(repo, "docs/old.md", "# Old\n")
    (repo / "docs" / "alias").symlink_to(tmp_path, target_is_directory=True)
    assert "knowledge:" in run(repo, "move", "docs/old.md", target, status=2)
    assert source.read_text() == "# Old\n"


def test_move_refuses_case_collision_and_stale_plan(repo):
    source = write(repo, "docs/old.md", "# Old\n")
    write(repo, "docs/Guide/other.md", "# Existing\n")
    assert "collision" in run(repo, "move", "docs/old.md", "docs/guide/new.md", status=2)
    options = ("docs/old.md", "docs/new.md")
    plan = run(repo, "move", *options)
    source.write_text("# Changed after review\n")
    before = sorted(repo.rglob("*"))
    assert "digest" in apply(repo, "move", plan["digest"], *options, status=2)
    assert sorted(repo.rglob("*")) == before
    assert not (repo / options[1]).exists()


def test_move_refuses_overwrite_instead_of_merging(repo):
    old = write(repo, "docs/old.md", "# Old\n")
    new = write(repo, "docs/new.md", "# New\n")
    assert "collision" in run(repo, "move", "docs/old.md", "docs/new.md", status=2)
    assert old.read_text() == "# Old\n"
    assert new.read_text() == "# New\n"


def test_move_preserves_literal_brackets_and_indented_code(repo):
    write(repo, "docs/old.md", "# Old\n")
    text = "# Map\n\n    [example](old.md)\n\nnot a link ](old.md)\n\n[actual](old.md)\n"
    notes = write(repo, "docs/README.md", text)
    plan = run(repo, "move", "docs/old.md", "docs/deeper/new.md")
    apply(repo, "move", plan["digest"], "docs/old.md", "docs/deeper/new.md")
    assert notes.read_text() == (
        "# Map\n\n    [example](old.md)\n\nnot a link ](old.md)\n\n[actual](deeper/new.md)\n"
    )


def test_move_removes_old_tree_and_retargets_directory_links(repo):
    write(repo, "docs/README.md", "[directory](old/)\n\nSee `docs/old`.\n")
    write(repo, "docs/old/stories/main.md", "# Tale\n")
    plan = run(repo, "move", "docs/old", "docs/new")
    assert plan["unrewritten"] == [{
        "code": "plain-text", "path": "docs/README.md", "target": "docs/old",
    }]
    apply(repo, "move", plan["digest"], "docs/old", "docs/new")
    assert not (repo / "docs/old").exists()
    assert (repo / "docs/new/stories/main.md").read_text() == "# Tale\n"
    assert (repo / "docs/README.md").read_text() == "[directory](new/)\n\nSee `docs/old`.\n"


def test_move_refuses_to_place_content_inside_protected_skill(repo):
    source = write(repo, "docs/old.md", "# Old\n")
    write(repo, ".github/skills/example/SKILL.md", "# Protected skill\n")
    target = ".github/skills/example/notes.md"
    assert "protected" in run(repo, "move", "docs/old.md", target, status=2)
    assert source.exists()
    assert not (repo / target).exists()


def test_move_preserves_private_directory_permissions(repo):
    source = write(repo, "docs/restricted/notes.md", "# Notes\n").parent
    source.chmod(0o700)
    write(repo, "docs/restricted/nested/record.md", "# Record\n").parent.chmod(0o750)
    plan = run(repo, "move", "docs/restricted", "docs/relocated")
    apply(repo, "move", plan["digest"], "docs/restricted", "docs/relocated")
    assert (repo / "docs/relocated").stat().st_mode & 0o777 == 0o700
    assert (repo / "docs/relocated/nested").stat().st_mode & 0o777 == 0o750


def test_move_rejects_misspelled_source_component_without_guessing(repo):
    source = write(repo, "docs/Folder/notes.md", "# Notes\n")
    result = run(repo, "move", "docs/folder/notes.md", "docs/relocated.md", status=2)
    assert "spelling" in result
    assert source.exists()


def test_delete_requires_explicit_protected_file_and_matching_plan(repo):
    path = "docs/adr/001-choice.md"
    written = write(repo, path, "# Unlabelled decision\n")
    assert "protected" in run(repo, "delete", path, status=2)
    plan = run(repo, "delete", path, "--include-protected")
    assert written.exists()
    assert "digest" in apply(repo, "delete", "0" * 64, path, "--include-protected", status=2)
    assert written.exists()
    apply(repo, "delete", plan["digest"], path, "--include-protected")
    assert not written.exists()
    assert (repo / plan["trash"]).read_text() == "# Unlabelled decision\n"


def test_delete_allows_a_decision_superseded_by_a_named_record(repo):
    path = "docs/adr/0004-paper.md"
    written = write(repo, path, "---\nstatus: superseded by ADR-0007\n---\n# Paper\n")
    assert run(repo, "delete", path)["digest"]
    assert written.exists()


@pytest.mark.parametrize("status", [
    "superseded in part by ADR-0007", "superseded by ADR-0007 for clause 2",
    "superseded by ADR-0007\n  for clause 2",
])
def test_delete_protects_a_partly_superseded_decision(repo, status):
    path = "docs/adr/0004-paper.md"
    write(repo, path, f"---\nstatus: {status}\n---\n# Paper\n")
    assert "protected" in run(repo, "delete", path, status=2)


def test_delete_requires_confirmation_for_sources_but_never_forces_generated(repo):
    write(repo, "docs/sources/record.md", "# Original\n")
    write(repo, "docs/generated/record.md", "# Derived\n")
    assert "protected" in run(repo, "delete", "docs/sources/record.md", status=2)
    assert run(repo, "delete", "docs/sources/record.md", "--include-protected")["recovery"] == "trash"
    assert "protected" in run(
        repo, "delete", "docs/generated/record.md", "--include-protected", status=2,
    )


def test_delete_separates_exact_copies_references_and_unverified_areas(repo):
    original = write(repo, "docs/old.md", "# Old\n")
    write(repo, "docs/generated/copy.txt", "# Old\n")
    write(repo, "docs/near.md", "# OLD\n")
    write(repo, "graphify-out/excluded.md", "# Old\n")
    write(repo, "docs/README.md", "[ref](old.md#old)\n")
    plan = run(repo, "delete", "docs/old.md")
    assert plan["residues"]["identical_copies"] == [
        {"location": "worktree", "path": "docs/generated/copy.txt"},
    ]
    assert [(entry["path"], entry["target"]) for entry in plan["references"]] == [
        ("docs/README.md", "old.md#old"),
    ]
    assert {"git-history", "graphify-out", "derived-content"} <= set(plan["residues"]["unverified_areas"])
    assert plan["trash"] not in str(plan["residues"]["identical_copies"])
    assert original.read_text() == "# Old\n"


def test_delete_distinguishes_existing_trash_copy_from_planned_trash(repo):
    source = "docs/old.md"
    write(repo, source, "# Old\n")
    first = run(repo, "delete", source)
    apply(repo, "delete", first["digest"], source)
    write(repo, "docs/recreated.md", "# Old\n")
    second = run(repo, "delete", "docs/recreated.md")
    assert second["residues"]["identical_copies"] == [
        {"location": "trash", "path": first["trash"]},
    ]
    assert second["trash"] != first["trash"]


@pytest.mark.parametrize("variant,recovery", [
    ("exact", "HEAD"), ("unstaged", "trash"), ("staged", "trash"), ("filter", "trash"),
])
def test_delete_git_requires_clean_unfiltered_head_bytes(repo, monkeypatch, variant, recovery):
    from types import SimpleNamespace

    git(repo, "init")
    git(repo, "config", "core.autocrlf", "false")
    note = write(repo, "docs/old.md", "# Original bytes\n")
    git(repo, "add", ".")
    baseline = git(repo, "write-tree").stdout.decode().strip()
    if variant in {"unstaged", "staged"}:
        note.write_text("# Changed bytes\n")
    if variant == "staged":
        git(repo, "add", "docs/old.md")
        note.write_text("# Original bytes\n")
    if variant == "filter":
        write(repo, ".gitattributes", "docs/old.md filter=fixture\n")

    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    import documents

    actual_git = documents.git

    def against_tree(root, *args, **kwargs):
        if args[:2] == ("diff", "--cached"):
            return actual_git(root, *args[:3], baseline, *args[3:], **kwargs)
        adjusted = [baseline if arg == "HEAD" else baseline + arg[4:] if arg.startswith("HEAD:") else arg
                    for arg in args]
        return actual_git(root, *adjusted, **kwargs)

    monkeypatch.setattr(documents, "git", against_tree)
    result, _ = documents.delete_plan(
        repo.resolve(), SimpleNamespace(purge=False, include_protected=False, paths=["docs/old.md"]),
    )
    assert result["recovery"] == recovery
    expected = [] if variant == "unstaged" else [{"location": "HEAD", "path": "docs/old.md"}]
    assert result["residues"]["identical_copies"] == expected


def test_delete_reports_broken_links_and_keeps_private_git_ignored_trash(repo):
    git(repo, "init")
    write(repo, "docs/README.md", "# Map\n[Notes](notes.md#garden)\n")
    written = write(repo, "docs/notes.md", "# Garden\n")
    plan = run(repo, "delete", "docs/notes.md")
    assert plan["recovery"] == "trash"
    assert [(ref["path"], ref["target"]) for ref in plan["references"]] == [
        ("docs/README.md", "notes.md#garden"),
    ]
    apply(repo, "delete", plan["digest"], "docs/notes.md")
    assert not written.exists()
    assert (repo / plan["trash"]).read_text() == "# Garden\n"
    assert not ((repo / plan["trash"]).stat().st_mode & 0o077)
    git(repo, "check-ignore", plan["trash"])
    purge = run(repo, "delete", "--purge")
    assert (repo / plan["trash"]).exists()
    apply(repo, "delete", purge["digest"], "--purge")
    assert not (repo / plan["trash"]).exists()


def test_delete_refuses_symlink_and_external_file(repo, tmp_path):
    outside = write(tmp_path, "outside.md", "# Outside\n")
    (repo / "docs/alias.md").symlink_to(outside)
    assert "symlink" in run(repo, "delete", "docs/alias.md", status=2)
    assert "repository-relative" in run(repo, "delete", str(outside), status=2)
    assert outside.read_text() == "# Outside\n"


def test_install_runs_without_skill_and_detects_modified_copy(repo):
    plan = run(repo, "install")
    assert not (repo / "docs/.knowledge").exists()
    apply(repo, "install", plan["digest"])
    installed = repo / "docs/.knowledge/knowledge.py"
    found = subprocess.run(
        [sys.executable, "-B", str(installed), "find", "--root", str(repo), "map"],
        capture_output=True, text=True, check=True,
    )
    assert json.loads(found.stdout)["results"][0]["path"] == "docs/README.md"
    result = run(repo, "check")
    assert result["installation"] == "verified"
    check_installed = subprocess.run(
        [sys.executable, "-B", str(installed), "check", "--root", str(repo)],
        capture_output=True, text=True, check=True,
    )
    assert json.loads(check_installed.stdout)["installation"] == "unverifiable"
    manifest = installed.with_name("manifest.json")
    manifest.write_text(manifest.read_text() + " ")
    assert run(repo, "check", status=1)["installation"] == "modified"
    tampered = subprocess.run(
        [sys.executable, "-B", str(installed), "check", "--root", str(repo)],
        capture_output=True, text=True, check=False,
    )
    assert tampered.returncode == 1
    assert json.loads(tampered.stdout)["installation"] == "modified"


def test_install_refuses_symlink_without_writing(repo, tmp_path):
    (repo / "docs/.knowledge").symlink_to(tmp_path, target_is_directory=True)
    assert "symlink" in run(repo, "install", status=2)
    assert not (tmp_path / "manifest.json").exists()


def test_install_replaces_obsolete_files_only_with_current_digest(repo):
    first = run(repo, "install")
    apply(repo, "install", first["digest"])
    obsolete = write(repo, "docs/.knowledge/obsolete.py", "# Previous file\n")
    update = run(repo, "install")
    obsolete.write_text("# Changed after plan\n")
    assert "digest" in apply(repo, "install", update["digest"], status=2)
    assert obsolete.read_text() == "# Changed after plan\n"
    update = run(repo, "install")
    apply(repo, "install", update["digest"])
    assert not obsolete.exists()
    assert run(repo, "check")["installation"] == "verified"


def test_older_python_rejects_inventory_before_writing(repo):
    older = Path("/usr/bin/python3")
    if not older.is_file() or subprocess.run(
        [str(older), "-c", "import sys; sys.exit(sys.version_info >= (3, 13))"],
        capture_output=True, check=False,
    ).returncode:
        pytest.skip("older Python interpreter unavailable")
    result = subprocess.run(
        [str(older), "-B", str(SCRIPT), "inventory", "--root", str(repo)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode != 0
    assert "Python 3.13 or newer" in result.stderr
    assert not (repo / "tmp").exists()


def test_graph_rejects_non_domain_external_and_symlink_roots(repo, tmp_path):
    target = tmp_path / "external"
    target.mkdir()
    write(repo, "docs/domains/garden/README.md", "# Garden\n")
    (repo / "docs/domains/alias").symlink_to(target, target_is_directory=True)
    assert "domain" in run(repo, "graph-files", "docs", status=2)
    assert "repository-relative" in run(repo, "graph-files", str(target), status=2)
    assert "symlink" in run(repo, "graph-files", "docs/domains/alias", status=2)


def test_graph_blocks_graphify_memory_before_running_detector(repo):
    write(repo, "docs/domains/garden/graphify-out/memory/note.md", "# Never select\n")
    result = run(repo, "graph-files", "docs/domains/garden", status=1)
    assert result["blocked"] == ["graphify-out/memory"]
    assert "digest" not in result


@pytest.mark.skipif(not shutil.which("graphify"), reason="Graphify detector not installed")
def test_graph_digest_is_content_bound_and_selection_stays_local(repo):
    domain = "docs/domains/garden"
    note = write(repo, f"{domain}/README.md", "# Garden notes\n")
    plan = run(repo, "graph-files", domain)
    assert [item["path"] for item in plan["files"]] == ["README.md"]
    assert not plan["needs_graph"]
    assert not (repo / domain / "graphify-out").exists()
    run(repo, "graph-files", domain, "--expect", plan["digest"])
    note.write_text("# Updated note\n")
    assert "digest" in run(repo, "graph-files", domain, "--expect", plan["digest"], status=2)


@pytest.mark.skipif(not shutil.which("graphify"), reason="Graphify detector not installed")
def test_graph_blocks_reincluded_and_custom_confidential_inputs(repo):
    domain = "docs/domains/garden"
    write(repo, f"{domain}/README.md", "# Garden notes\n")
    write(repo, f"{domain}/confidential/note.md", "# Reserved fixture\n")
    write(repo, f"{domain}/another.md", "# Custom exclusion fixture\n")
    write(repo, f"{domain}/.graphifyignore", "confidential/*\n!confidential/note.md\n")
    result = run(repo, "graph-files", domain, "--confidential", "another.md", status=1)
    assert result["blocked"] == ["another.md", "confidential/note.md"]
    assert "digest" not in result


def test_graph_blocks_raw_generated_archived_and_unknown_conversion(repo, tmp_path, monkeypatch):
    domain = "docs/domains/garden"
    for path in ("export.csv", "generated/summary.md", "archive/old.md"):
        write(repo, f"{domain}/{path}", "# Fixture\n")
    launcher = write(tmp_path, "bin/graphify", f"#!{sys.executable}\n")
    launcher.chmod(0o700)
    write(tmp_path, "provider/graphify/__init__.py", "")
    write(tmp_path, "provider/graphify/detect.py", """
def detect(root, *, cache_root, follow_symlinks, google_workspace):
    assert root.is_absolute() and cache_root != root
    assert follow_symlinks is False and google_workspace is False
    conversion = cache_root / 'graphify-out/converted/unmapped.md'
    conversion.parent.mkdir(parents=True)
    conversion.write_text('unverifiable synthetic conversion')
    return {
        'scan_root': str(root), 'needs_graph': True, 'warning': None,
        'files': {'test': [str(root / name) for name in
                           ('export.csv', 'generated/summary.md', 'archive/old.md')] + [str(conversion)]},
    }
""")
    monkeypatch.setenv("PATH", str(launcher.parent) + os.pathsep + os.environ["PATH"])
    monkeypatch.setenv("PYTHONPATH", str(tmp_path / "provider"))
    result = run(repo, "graph-files", domain, status=1)
    assert result["blocked"] == ["archive/old.md", "export.csv", "generated/summary.md", "unmapped.md"]
    assert "digest" not in result
    assert not (repo / domain / "graphify-out").exists()


def test_pre_commit_starts_the_same_number_of_git_processes_for_more_documents(repo, tmp_path, monkeypatch):
    trace = tmp_path / "trace"
    git(repo, "init", "-q")

    def processes():
        git(repo, "add", ".")
        trace.unlink(missing_ok=True)
        with monkeypatch.context() as patch:
            patch.setenv("GIT_TRACE", str(trace))
            result = run(repo, "check", "--pre-commit", status=1)
        assert [item["target"] for item in result["errors"]] == ["missing.md"]
        return trace.read_text(encoding="utf-8").count("built-in: git")

    write(repo, "docs/guides/first.md", "[broken](missing.md)\n")
    few = processes()
    for number in range(20):
        write(repo, f"docs/guides/caffè-{number}.md", f"# Guide {number}\n\n[map](../README.md)\n")

    assert processes() == few
