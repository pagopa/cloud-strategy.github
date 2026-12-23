import pytest
from duration import parse_duration


@pytest.mark.parametrize(
    ("text", "seconds"),
    [
        ("0s", 0),
        ("90s", 90),
        ("15m", 900),
        ("2h", 7200),
        ("007m", 420),
        ("999999999s", 999999999),
    ],
)
def test_returns_seconds_for_each_unit(text: str, seconds: int) -> None:
    assert parse_duration(text) == seconds


@pytest.mark.parametrize(
    "text",
    [
        "",
        "s",
        "5",
        "5d",
        "5S",
        "-5s",
        "1.5h",
        " 5s",
        "5s ",
        "5s\n",
        "1h30m",
        "٥s",
        "1000000000s",
    ],
)
def test_rejects_any_other_string(text: str) -> None:
    with pytest.raises(ValueError):
        parse_duration(text)
