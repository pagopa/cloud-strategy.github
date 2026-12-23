"""Dashboard handler for subscription renewals."""

from datetime import date


def renewal_payload(
    renewal_id: str, due_date: date, evaluation_date: date
) -> dict[str, object]:
    """Return the JSON data for one renewal card."""
    return {
        "id": renewal_id,
        "due_date": due_date.isoformat(),
        "days_left": (due_date - evaluation_date).days,
    }
