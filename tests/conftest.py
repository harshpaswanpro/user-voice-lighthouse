from datetime import date
from pathlib import Path

import pytest

from voicelight.__main__ import settings
from voicelight.reviews import Review

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def root():
    return ROOT


@pytest.fixture(scope="session")
def cfg():
    return settings(ROOT)


@pytest.fixture
def make():
    def build(id=1, **changes):
        base = {"day": date(2026, 12, 1), "stars": 1, "helpful": 0, "language": "en", "topic": "vague", "paid": False, "contacted_before": False,
                "replied": date(2026, 12, 2), "reply": "details_by_email", "batch": "unseen", "rule_topic": "vague", "rule_paid": False,
                "rule_contacted": False}
        return Review(id=id, **{**base, **changes})

    return build
