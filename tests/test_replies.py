import json

import pytest

from voicelight.replies import check

GOOD = "A call that restarts is no use. I logged it for our speech team today. Which phone do you have?"


def test_a_good_reply_passes(cfg):
    assert check(GOOD, "tutor", False, cfg) == []


@pytest.mark.parametrize("reply, topic, before, part", [
    ("", "tutor", False, "empty"),
    (GOOD + " x" * 200, "tutor", False, "characters"),
    ("Please try again today.", "tutor", False, "does not name"),
    ("Your refund matters. Please email us today.", "money", True, "already wrote"),
    ("Your refund matters a lot.", "money", False, "no next step"),
    ("Your refund is with Billing. Which date was it?", "money", True, "waited once"),
    ("Sorry for the inconvenience with your call. Which phone?", "tutor", False, "stock phrase"),
    ("You should have cancelled the plan. Check it today.", "money", False, "blames"),
    ("Tell me your card number for the refund today.", "money", False, "must never ask"),
    ("We will refund your payment today.", "money", False, "promises a refund"),
])
def test_each_problem_is_caught(reply, topic, before, part, cfg):
    assert any(part in p for p in check(reply, topic, before, cfg))


def test_warning_against_sharing_a_card_number_is_allowed(cfg):
    assert check("Two charges is wrong. Tell me the dates today. Do not post your card number.", "money", False, cfg) == []


def test_first_contact_may_be_asked_to_write(cfg):
    assert check("A stuck screen is no fun. Please email us a photo of it today.", "broken", False, cfg) == []


def test_length_is_counted_after_tidying_spaces(cfg):
    assert check(GOOD.replace(" ", "      "), "tutor", False, cfg) == []


def test_every_practice_reply_passes_its_own_check(root, cfg):
    cases = json.loads((root / "data" / "practice.json").read_text(encoding="utf-8"))
    assert {c["topic"] for c in cases} == set(cfg["topics"])
    for c in cases:
        assert check(c["model"], c["topic"], c["contacted_before"], cfg) == []
