import json
import logging
import re
import shutil
import subprocess
from pathlib import Path

import pytest

EXAMPLES = (Path(__file__).resolve().parents[1] / "references/examples.md").read_text(
    encoding="utf-8"
)
# The Python runtime formats text logs like this and drops `extra` values.
LAMBDA_TEXT_FORMAT = "[%(levelname)s]\t%(asctime)s\t%(message)s"


def example(language: str) -> str:
    match = re.search(
        rf"^```{language}\n(.*?)^```$", EXAMPLES, re.DOTALL | re.MULTILINE
    )
    assert match
    return match[1]


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
@pytest.mark.parametrize(
    ("status_code", "expected"),
    [
        (404, (404, "Not found")),
        (400, (500, "Internal server error")),
        (None, (500, "Internal server error")),
    ],
)
def test_http_error_status_matches_its_body(
    tmp_path: Path, status_code: int | None, expected: tuple[int, str]
) -> None:
    script = tmp_path / "handler.mjs"
    script.write_text(
        example("javascript")
        + f"""
console.error = () => {{}};
globalThis.getItem = async () => {{
  throw Object.assign(new Error("failed"), {{ statusCode: {json.dumps(status_code)} }});
}};
const event = {{ pathParameters: {{ id: "1" }} }};
console.log(JSON.stringify(await handler(event, {{ awsRequestId: "r" }})));
""",
        encoding="utf-8",
    )
    result = subprocess.run(
        ["node", str(script)], capture_output=True, text=True, check=True, timeout=20
    )
    response = json.loads(result.stdout)

    status, error = expected
    assert response["statusCode"] == status
    assert json.loads(response["body"]) == {"error": error}


def test_sqs_failure_log_names_the_message(caplog: pytest.LogCaptureFixture) -> None:
    processed = []

    def process_message(message: dict) -> None:
        if message["id"] == 2:
            raise ValueError("poison")
        processed.append(message["id"])

    namespace = {"__name__": "sqs_example", "process_message": process_message}
    exec(example("python"), namespace)
    records = [{"messageId": f"m{i}", "body": json.dumps({"id": i})} for i in (1, 2, 3)]

    response = namespace["handler"]({"Records": records}, None)

    assert response == {"batchItemFailures": [{"itemIdentifier": "m2"}]}
    assert processed == [1, 3]
    line = logging.Formatter(LAMBDA_TEXT_FORMAT).format(caplog.records[0])
    assert "m2" in line
    assert "poison" in line
