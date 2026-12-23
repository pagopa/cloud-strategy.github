# Duration parser

`parse_duration` turns a short text into seconds:

- Accept one or more ASCII digits followed by one unit: `s`, `m`, or `h`.
- Return the duration in seconds as an integer.
- Raise `ValueError` for any other string.

`duration.py` and `duration_tests.py` are both new in this change. The parser
has no callers yet.
