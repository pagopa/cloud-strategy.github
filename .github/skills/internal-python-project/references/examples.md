# Python Project Examples

## Minimal importable contract

`account_status.py`

```python
"""Purpose: Resolve account status based on domain rules."""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class AccountId:
    value: str

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise ValueError("account id is required")


@dataclass(frozen=True)
class AccountStatus:
    account_id: AccountId
    state: Literal["active", "locked"]


def resolve_account_state(account_id: AccountId, is_locked: bool) -> AccountStatus:
    if is_locked:
        return AccountStatus(account_id, "locked")
    return AccountStatus(account_id, "active")
```

## Focused test

Follow the repository's configured import ordering and test naming. This
example keeps the subject importable and tests its public contract.

```python
import pytest

from account_status import AccountId, resolve_account_state


@pytest.mark.parametrize("value", ["", " ", "\t\n"])
def test_blank_identifier_is_rejected(value: str) -> None:
    with pytest.raises(ValueError, match="account id is required"):
        AccountId(value)


@pytest.mark.parametrize(
    ("value", "locked", "expected"), [("a-1", True, "locked"), ("b-2", False, "active")]
)
def test_account_state_obeys_lock_decision(
    value: str, locked: bool, expected: str
) -> None:
    status = resolve_account_state(AccountId(value), locked)
    assert (status.account_id.value, status.state) == (value, expected)
```
