from datetime import date

import pytest

from voicelight import triage


@pytest.mark.parametrize("text, topic", [
    ("I want a refund for the yearly plan", "money"),
    ("They charged me and I cannot cancel", "money"),
    ("Too expensive for a student", "price"),
    ("The mic does not recognise my voice", "tutor"),
    ("It repeats the same question every day", "tutor"),
    ("Only for beginners, all very basic", "lessons"),
    ("App crashed and is now stuck", "broken"),
    ("Please add a dark theme", "idea"),
    ("rubbish", "vague"),
    ("", "vague"),
])
def test_topic(text, topic):
    assert triage.read(text)["topic"] == topic


@pytest.mark.parametrize("text", ["I emailed you twice", "I have contacted support", "nobody is replying, no response", "sent many mails to support"])
def test_people_who_wrote_before_are_spotted(text):
    assert triage.read(text)["contacted_before"]


@pytest.mark.parametrize("text", ["I like the lessons", "Please support Hindi", "good app"])
def test_others_are_not_marked_as_having_written(text):
    assert not triage.read(text)["contacted_before"]


def test_points_add_up_and_say_why(cfg):
    score, why = triage.points("money", True, True, 12, cfg)
    assert score == 4 + 3 + 2 + 2 and len(why) == 4
    assert triage.points("vague", False, False, 0, cfg) == (0, [])


def test_repeat_writers_with_money_at_stake_come_first(cfg, make):
    rows = [make(1), make(2, topic="money", paid=True, contacted_before=True), make(3, topic="broken")]
    assert [q["review"] for q in triage.queue(rows, cfg)] == [2, 3, 1]


def test_ties_go_to_the_newest(cfg, make):
    rows = [make(1, day=date(2026, 11, 1)), make(2, day=date(2026, 12, 1))]
    assert [q["review"] for q in triage.queue(rows, cfg)] == [2, 1]
