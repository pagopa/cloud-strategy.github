"""Run the recommended JavaScript examples that the review reference publishes."""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

REFERENCE = Path(__file__).resolve().parents[1] / "references/review-anti-patterns.md"
NODE = shutil.which("node")
SAFE_REMOVAL, BOUNDED_FETCH = 1, 3

pytestmark = pytest.mark.skipif(NODE is None, reason="node is not installed")


def run_example(index: int, driver: str, folder: Path, *args: str) -> str:
    text = REFERENCE.read_text(encoding="utf-8")
    blocks = re.findall(r"```javascript\n(.*?)```", text, re.DOTALL)
    (folder / "example.mjs").write_text(blocks[index], encoding="utf-8")
    (folder / "driver.mjs").write_text(driver, encoding="utf-8")
    result = subprocess.run(
        [str(NODE), "driver.mjs", *args],
        cwd=folder,
        # PATH holds only the rm stub, so no example can delete a real file.
        env={"PATH": str(folder / "bin"), "HOME": str(folder)},
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


@pytest.fixture
def rm_calls(tmp_path: Path) -> Path:
    log = tmp_path / "rm-calls.txt"
    stub = tmp_path / "bin/rm"
    stub.parent.mkdir()
    stub.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n', encoding="utf-8")
    stub.chmod(0o755)
    return log


REMOVAL_DRIVER = """
import { removeArtifact } from "./example.mjs";
try {
  removeArtifact(process.argv[2]);
  console.log("started");
} catch {
  console.log("rejected");
}
"""


@pytest.mark.parametrize("name", ["../outside", "..", ".", "", "nested/../../outside"])
def test_safe_removal_rejects_names_outside_the_artifact_folder(
    tmp_path: Path, rm_calls: Path, name: str
) -> None:
    assert run_example(SAFE_REMOVAL, REMOVAL_DRIVER, tmp_path, name) == "rejected"
    assert not rm_calls.exists()


def test_safe_removal_deletes_one_named_artifact(
    tmp_path: Path, rm_calls: Path
) -> None:
    assert run_example(SAFE_REMOVAL, REMOVAL_DRIVER, tmp_path, "build-1.2") == "started"
    assert (
        rm_calls.read_text(encoding="utf-8").split()[-1] == "/srv/artifacts/build-1.2"
    )


FETCH_DRIVER = """
import http from "node:http";
import { fetchUser } from "./example.mjs";
const realSetTimeout = globalThis.setTimeout;
globalThis.setTimeout = (callback, ms) => realSetTimeout(callback, ms / 20);
const server = http.createServer((request, response) => {
  response.writeHead(200, { "content-type": "application/json" });
  if (request.url === "/users/stalled") response.write("{");
  else response.end(JSON.stringify({ path: request.url }));
});
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const baseUrl = `http://127.0.0.1:${server.address().port}`;
const outcome = await Promise.race([
  fetchUser(baseUrl, process.argv[2]).then(
    (user) => user.path,
    (error) => error.name,
  ),
  new Promise((resolve) => realSetTimeout(() => resolve("still waiting"), 3000)),
]);
console.log(outcome);
process.exit(0);
"""


def test_bounded_fetch_returns_the_requested_user(tmp_path: Path) -> None:
    assert run_example(BOUNDED_FETCH, FETCH_DRIVER, tmp_path, "a/b") == "/users/a%2Fb"


def test_bounded_fetch_aborts_a_stalled_response_body(tmp_path: Path) -> None:
    assert run_example(BOUNDED_FETCH, FETCH_DRIVER, tmp_path, "stalled") == "AbortError"
