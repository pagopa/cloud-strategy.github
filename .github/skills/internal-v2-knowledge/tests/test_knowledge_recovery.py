import errno
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from . import test_knowledge_cli
from .test_knowledge_cli import SCRIPT, apply, decide, run, write

repo = test_knowledge_cli.repo


@pytest.fixture
def cli(monkeypatch, capsys):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    import knowledge

    def invoke(root, command, *args):
        monkeypatch.setattr("sys.argv", [str(SCRIPT), command, "--root", str(root), *args])
        status = knowledge.main()
        output = capsys.readouterr()
        return status, json.loads(output.out) if output.out else output.err

    return invoke


@pytest.mark.parametrize("command", ["move", "delete", "install"])
@pytest.mark.parametrize("recovery", ["--resume", "--rollback"])
def test_recovers_at_each_atomic_replacement(repo, cli, monkeypatch, command, recovery):
    source = "docs/old.md"
    destination = "docs/new/notes.md"
    replacements = os.replace
    arguments = {"move": (source, destination), "delete": (source,), "install": ()}[command]
    original = write(repo, source, "# Original\n")
    reference = write(repo, "docs/README.md", "[notes](old.md)\n")
    plan = run(repo, command, *arguments)
    options = (*arguments, "--apply", "--expect", plan["digest"])
    # Journal, changed files, and (for install) the manifest.
    for stop in range(1, {"move": 4, "delete": 3, "install": 7}[command]):
        count = 0

        def interrupted(src, dst):
            nonlocal count
            replacements(src, dst)
            if str(dst).endswith("/.gitignore"):
                return
            count += 1
            if count == stop:
                raise KeyboardInterrupt

        with monkeypatch.context() as patch:
            patch.setattr(os, "replace", interrupted)
            with pytest.raises(KeyboardInterrupt):
                cli(repo, command, *options)
        run(repo, command, recovery)
        run(repo, command, recovery)
        if recovery == "--resume":
            if command == "install":
                assert (repo / "docs/.knowledge/manifest.json").is_file()
                for path in (repo / "docs/.knowledge").iterdir():
                    path.unlink()
                (repo / "docs/.knowledge").rmdir()
            else:
                assert not original.exists()
                if command == "move":
                    assert (repo / destination).read_text() == "# Original\n"
                    assert reference.read_text() == "[notes](new/notes.md)\n"
                    (repo / destination).unlink()
                    (repo / destination).parent.rmdir()
                    reference.write_text("[notes](old.md)\n")
                else:
                    purge = run(repo, "delete", "--purge")
                    apply(repo, "delete", purge["digest"], "--purge")
                original.write_text("# Original\n")
        else:
            assert original.read_text() == "# Original\n"
            assert reference.read_text() == "[notes](old.md)\n"
            assert not (repo / destination).exists()
            assert not (repo / "docs/.knowledge").exists()


@pytest.mark.parametrize("recovery", ["--resume", "--rollback"])
def test_interrupted_move_recovers_its_inventory(repo, cli, monkeypatch, recovery):
    paths = "notes/a.md", "docs/plans/a.md"
    write(repo, paths[0], "[map](../docs/README.md)\n")
    decide(repo, {paths[0]: ("move", paths[1])})
    inventory = repo / "tmp" / "knowledge-inventory.tsv"
    before = inventory.read_bytes()
    plan = run(repo, "move", *paths)
    replacements = os.replace

    def interrupted(src, dst):
        replacements(src, dst)
        if Path(dst).samefile(inventory):
            raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", interrupted)
        with pytest.raises(KeyboardInterrupt):
            cli(repo, "move", *paths, "--apply", "--expect", plan["digest"])
    run(repo, "move", recovery)
    if recovery == "--resume":
        assert run(repo, "check", "--inventory")["inventory"]["status"] == "complete"
    else:
        assert inventory.read_bytes() == before
        assert (repo / paths[0]).is_file()


@pytest.mark.parametrize("fault", [errno.ENOSPC, errno.EACCES])
def test_failed_write_preserves_restart_state_and_refuses_user_edit(repo, cli, monkeypatch, fault):
    source = "docs/old.md"
    destination = "docs/new.md"
    original = write(repo, source, "# Original\n")
    plan = run(repo, "move", source, destination)
    replacements = os.replace

    def failed(src, dst):
        if str(dst).endswith(destination):
            raise OSError(fault, os.strerror(fault))
        replacements(src, dst)

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", failed)
        status, message = cli(repo, "move", source, destination, "--apply", "--expect", plan["digest"])
    assert status == 1
    assert os.strerror(fault) in message
    original.write_text("# Edited by user\n")
    assert "changed" in run(repo, "move", "--resume", status=2)
    assert "changed" in run(repo, "move", "--rollback", status=2)
    assert original.read_text() == "# Edited by user\n"
    assert not (repo / destination).exists()


def test_second_apply_cannot_enter_while_first_holds_lock(repo, cli, monkeypatch):
    source = "docs/old.md"
    destination = "docs/new.md"
    write(repo, source, "# Original\n")
    plan = run(repo, "move", source, destination)
    options = (source, destination, "--apply", "--expect", plan["digest"])
    replacements = os.replace
    denied = []

    def concurrent(src, dst):
        if not denied:
            denied.append(run(repo, "move", *options, status=1))
        replacements(src, dst)

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", concurrent)
        status, _ = cli(repo, "move", *options)
    assert status == 0
    assert "lock" in denied[0]
    assert (repo / destination).read_text() == "# Original\n"


def test_revalidates_approved_plan_after_acquiring_lock(repo, cli, monkeypatch):
    from contextlib import contextmanager

    import layout

    source = "docs/old.md"
    destination = "docs/new.md"
    note = write(repo, source, "# Original\n")
    plan = run(repo, "move", source, destination)
    actual_lock = layout.locked

    @contextmanager
    def starting_after_user_edit(root):
        with actual_lock(root) as state:
            note.write_text("# New user content\n")
            yield state

    monkeypatch.setattr(layout, "locked", starting_after_user_edit)
    status, error = cli(repo, "move", source, destination, "--apply", "--expect", plan["digest"])
    assert status == 2 and "digest" in error
    assert note.read_text() == "# New user content\n"
    assert not (repo / destination).exists()


def test_purge_refuses_pending_operation(repo, cli, monkeypatch):
    source = "docs/old.md"
    original = write(repo, source, "# Original\n")
    plan = run(repo, "delete", source)
    replace = os.replace

    def interrupt(src, dst):
        replace(src, dst)
        if str(dst).endswith("/operation.json"):
            raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", interrupt)
        with pytest.raises(KeyboardInterrupt):
            cli(repo, "delete", source, "--apply", "--expect", plan["digest"])
    assert "interrupted" in run(repo, "delete", "--purge", status=2)
    assert original.read_text() == "# Original\n"
    run(repo, "delete", "--rollback")


def test_recovery_preflights_all_paths_before_writes(repo, cli, monkeypatch):
    source = "docs/old.md"
    destination = "docs/new.md"
    note = write(repo, source, "# Original\n")
    backlink = write(repo, "docs/README.md", "[Old](old.md)\n")
    plan = run(repo, "move", source, destination)
    replace = os.replace

    def interrupt(src, dst):
        replace(src, dst)
        if str(dst).endswith("/operation.json"):
            raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", interrupt)
        with pytest.raises(KeyboardInterrupt):
            cli(repo, "move", source, destination, "--apply", "--expect", plan["digest"])
    note.write_text("# Edited during interruption\n")
    assert "changed" in run(repo, "move", "--resume", status=2)
    assert backlink.read_text() == "[Old](old.md)\n"
    assert note.read_text() == "# Edited during interruption\n"
    assert not (repo / destination).exists()


def test_apply_refuses_to_store_recovery_in_nonprivate_directory(repo):
    source = "docs/old.md"
    original = write(repo, source, "# Original\n")
    plan = run(repo, "delete", source)
    state = repo / "tmp/.knowledge-state"
    state.mkdir(parents=True)
    state.chmod(0o755)
    assert "not private" in apply(repo, "delete", plan["digest"], source, status=2)
    assert original.read_text() == "# Original\n"
    assert not (state / "operation.json").exists()


def test_apply_keeps_journal_if_result_changes_before_final_verification(repo, cli, monkeypatch):
    source = "docs/old.md"
    destination = "docs/new.md"
    write(repo, source, "# Original\n")
    plan = run(repo, "move", source, destination)
    replace = os.replace

    def edit_after_write(src, dst):
        replace(src, dst)
        if str(dst).endswith(destination):
            Path(dst).write_text("# Changed after replacement\n")

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", edit_after_write)
        status, error = cli(repo, "move", source, destination, "--apply", "--expect", plan["digest"])
    assert status == 2 and "verification failed" in error
    assert (repo / destination).read_text() == "# Changed after replacement\n"
    assert (repo / "tmp/.knowledge-state/operation.json").exists()


@pytest.mark.parametrize("recovery", ["--resume", "--rollback"])
def test_inventory_refuses_to_refresh_during_an_interrupted_move(repo, cli, monkeypatch, recovery):
    write(repo, "docs/README.md", "[A](../notes/a.md)\n")
    write(repo, "notes/a.md", "# A\n")
    decide(repo, {"notes/a.md": ("move", "docs/a.md")})
    plan = run(repo, "move", "notes/a.md", "docs/a.md")
    replace = os.replace

    def interrupt(source, target):
        if str(target).endswith("/knowledge-inventory.tsv"):
            raise OSError(errno.EIO, "interrupted")
        replace(source, target)

    monkeypatch.setattr(os, "replace", interrupt)
    assert cli(repo, "move", "notes/a.md", "docs/a.md", "--apply", "--expect", plan["digest"])[0] == 1
    monkeypatch.setattr(os, "replace", replace)
    assert "interrupted" in run(repo, "inventory", status=2)
    run(repo, "move", recovery)
    status, expected = {"--resume": (0, "complete"), "--rollback": (1, "pending-application")}[recovery]
    assert run(repo, "check", "--inventory", status=status)["inventory"]["status"] == expected


@pytest.mark.parametrize("command", ["move", "delete", "install"])
def test_restart_removes_unpublished_journal_after_process_death(repo, command):
    source = "docs/old.md"
    original = write(repo, source, "# Original\n")
    arguments = {"move": (source, "docs/new.md"), "delete": (source,), "install": ()}[command]
    plan = run(repo, command, *arguments)
    child = """
import os
import sys
sys.path.insert(0, sys.argv.pop(1))
import knowledge
replace = os.replace
def interrupt(src, dst):
    if str(dst).endswith('/operation.json'):
        os._exit(79)
    replace(src, dst)
os.replace = interrupt
sys.exit(knowledge.main())
"""
    proc = subprocess.run([
        sys.executable, "-B", "-c", child, str(SCRIPT.parent), command,
        "--root", str(repo), *arguments, "--apply", "--expect", plan["digest"],
    ], check=False)
    assert proc.returncode == 79
    assert original.read_text() == "# Original\n"
    draft = repo / "tmp/.knowledge-state/journal.tmp"
    assert draft.is_file()
    run(repo, command, "--resume")
    run(repo, command, "--resume")
    assert not draft.exists()
    assert original.read_text() == "# Original\n"


@pytest.mark.parametrize("command", ["move", "delete", "install"])
@pytest.mark.parametrize("recovery", ["--resume", "--rollback"])
def test_process_death_after_each_persistence_primitive(tmp_path, command, recovery):
    child = """
import os
import sys
from pathlib import Path
sys.path.insert(0, sys.argv.pop(1))
stop = int(sys.argv.pop(1))
import knowledge
count = 0
def hook(original):
    def call(*args, **kwargs):
        global count
        result = original(*args, **kwargs)
        count += 1
        if count == stop:
            os._exit(79)
        return result
    return call
for name in ('mkdir', 'replace', 'unlink', 'rmdir', 'chmod', 'fchmod', 'fsync'):
    setattr(os, name, hook(getattr(os, name)))
original_open = Path.open
checked_open = hook(original_open)
def open_file(self, mode='r', *args, **kwargs):
    if mode == 'xb':
        return checked_open(self, mode, *args, **kwargs)
    return original_open(self, mode, *args, **kwargs)
Path.open = open_file
status = knowledge.main()
print(count)
sys.exit(status)
"""
    source = "docs/old/notes.md"
    target = "docs/new/notes.md"
    original_reference = "[Notes](old/notes.md)\n"
    arguments = {"move": ("docs/old", "docs/new"), "delete": (source,), "install": ()}[command]

    def scenario(stop):
        root = tmp_path / str(stop)
        write(root, "docs/README.md", original_reference)
        write(root, source, "# Original\n").parent.chmod(0o700)
        plan = run(root, command, *arguments)
        result = subprocess.run([
            sys.executable, "-B", "-c", child, str(SCRIPT.parent), str(stop), command,
            "--root", str(root), *arguments, "--apply", "--expect", plan["digest"],
        ], capture_output=True, text=True, check=False)
        return root, plan, result

    _, _, complete = scenario(0)
    assert complete.returncode == 0, complete.stderr
    events = int(complete.stdout.splitlines()[-1])
    assert events > 10
    for stop in range(1, events + 1):
        root, plan, result = scenario(stop)
        assert result.returncode == 79, (command, stop, result.stderr)
        pending = (root / "tmp/.knowledge-state/operation.json").is_file()
        already_finished = {
            "move": not (root / Path(source).parent).exists(),
            "delete": not (root / source).exists(),
            "install": (root / "docs/.knowledge/manifest.json").is_file(),
        }[command]
        run(root, command, recovery)
        run(root, command, recovery)
        finished = (pending and recovery == "--resume") or (not pending and already_finished)
        assert not (root / "tmp/.knowledge-state/operation.json").exists(), (command, stop)
        assert not list((root / "tmp/.knowledge-state").glob("*.tmp")), (command, stop)
        if command == "install":
            installed = root / "docs/.knowledge"
            assert installed.is_dir() == finished, stop
            if finished:
                assert {file.name for file in installed.iterdir()} == {
                    "knowledge.py", "layout.py", "documents.py", "graph.py", "manifest.json",
                }
        elif command == "move" and finished:
            assert not (root / Path(source).parent).exists(), stop
            assert (root / target).read_text() == "# Original\n"
            assert (root / Path(target).parent).stat().st_mode & 0o777 == 0o700
            assert (root / "docs/README.md").read_text() == "[Notes](new/notes.md)\n"
        elif command == "delete" and finished:
            assert not (root / source).exists(), stop
            assert (root / plan["trash"]).read_text() == "# Original\n"
        else:
            assert (root / source).read_text() == "# Original\n", stop
            assert (root / Path(source).parent).stat().st_mode & 0o777 == 0o700
            assert (root / "docs/README.md").read_text() == original_reference
            assert not (root / target).exists()
