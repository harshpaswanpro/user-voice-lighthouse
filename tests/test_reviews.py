import re
from datetime import date

import pytest

from voicelight import report
from voicelight.reviews import load, load_happy


def test_the_file_is_complete(root, cfg):
    rows = load(root / "data" / "unhappy.csv", set(cfg["topics"]))
    assert len(rows) == 118 and load_happy(root / "data" / "happy_by_day.csv")["count"] == 482


def test_only_codes_are_published(root):
    """No free text can hide in the file: every cell is a number, a date or a short code."""
    for name in ("unhappy.csv", "happy_by_day.csv"):
        for line in (root / "data" / name).read_text(encoding="utf-8").splitlines()[1:]:
            assert all(re.fullmatch(r"\d*|\d{4}-\d\d-\d\d|[A-Za-z_-]{2,16}", cell) for cell in line.split(","))


@pytest.mark.parametrize("old, new", [("tutor", "banana"), (",answers,", ",shouted,"), ("2026-12-21,1,", "2026-12-21,5,"), ("2026-12-22", "")])
def test_bad_rows_are_refused(old, new, root, cfg, tmp_path):
    lines = (root / "data" / "unhappy.csv").read_text(encoding="utf-8").splitlines()
    path = tmp_path / "x.csv"
    path.write_text("\n".join([lines[0], lines[1].replace(old, new, 1)]), encoding="utf-8")
    with pytest.raises(ValueError):
        load(path, set(cfg["topics"]))


def test_a_repeated_review_is_refused(root, cfg, tmp_path):
    lines = (root / "data" / "unhappy.csv").read_text(encoding="utf-8").splitlines()
    path = tmp_path / "x.csv"
    path.write_text("\n".join([lines[0], lines[1], lines[1]]), encoding="utf-8")
    with pytest.raises(ValueError, match="twice"):
        load(path, set(cfg["topics"]))


def test_an_edited_review_has_no_known_wait(make):
    late = make(day=date(2026, 12, 5), replied=date(2026, 12, 2))
    assert late.edited_later and late.wait is None and make().wait == 1


def test_edited_reviews_are_left_out_of_the_write_again_count(make, cfg):
    rows = [make(1, contacted_before=True), make(2, contacted_before=True, replied=date(2026, 11, 1))]
    s = report.summary(rows, {"count": 0, "first": "2026-12-01", "last": "2026-12-01"}, cfg)
    assert (s["contacted_before"], s["contacted_and_answered_after"], s["told_to_write_again"]) == (2, 1, 1)


def test_rule_score_counts_only_unseen_reviews(make, cfg):
    rows = [make(1, topic="money", rule_topic="money"), make(2, topic="price"), make(3, topic="praise"), make(4, topic="money", batch="tuned")]
    r = report.summary(rows, {"count": 0, "first": "2026-12-01", "last": "2026-12-01"}, cfg)["rules"]
    assert (r["unseen"], r["topic_right"], r["topic_named"], r["named_right"]) == (3, 2, 1, 1)
