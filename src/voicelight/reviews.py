"""Load and check the coded reviews. The files hold codes and dates only: no names and no review text."""

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path

REPLIES = {
    "answers": "Answered in the reply",
    "passed_on": "Passed to the team",
    "priority": "Given a priority contact",
    "details_by_email": "Asked to write in",
    "asks_rating": "Asked to raise the rating",
    "": "No reply",
}


@dataclass(frozen=True)
class Review:
    id: int
    day: date
    stars: int
    helpful: int
    language: str
    topic: str
    paid: bool
    contacted_before: bool
    replied: date | None
    reply: str
    batch: str
    rule_topic: str
    rule_paid: bool
    rule_contacted: bool

    @property
    def edited_later(self) -> bool:
        """The review now carries a later date than the reply, so the reply answered an older version."""
        return self.replied is not None and self.replied < self.day

    @property
    def wait(self) -> int | None:
        return None if self.replied is None or self.edited_later else (self.replied - self.day).days


def load(path: Path, topics: set[str]) -> list[Review]:
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        review = Review(
            id=int(r["id"]),
            day=date.fromisoformat(r["day"]),
            stars=int(r["stars"]),
            helpful=int(r["helpful"]),
            language=r["language"],
            topic=r["topic"],
            paid=r["paid"] == "1",
            contacted_before=r["contacted_before"] == "1",
            replied=date.fromisoformat(r["replied"]) if r["replied"] else None,
            reply=r["reply"],
            batch=r["batch"],
            rule_topic=r["rule_topic"],
            rule_paid=r["rule_paid"] == "1",
            rule_contacted=r["rule_contacted"] == "1",
        )
        if review.topic not in topics or review.reply not in REPLIES or not 1 <= review.stars <= 3 or review.helpful < 0:
            raise ValueError(f"review {review.id} has a value outside the code list")
        if bool(review.reply) != bool(review.replied):
            raise ValueError(f"review {review.id} has a reply without a date, or a date without a reply")
        out.append(review)
    if len({r.id for r in out}) != len(out):
        raise ValueError("a review appears twice")
    return out


def load_happy(path: Path) -> dict:
    """Four and five star reviews, counted by day."""
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return {"count": sum(int(r["four"]) + int(r["five"]) for r in rows), "first": min(r["day"] for r in rows), "last": max(r["day"] for r in rows)}
