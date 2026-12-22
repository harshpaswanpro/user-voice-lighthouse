import csv
import json
import re
import shutil

import pytest

from voicelight.__main__ import main


@pytest.fixture(scope="module")
def built(root, tmp_path_factory):
    out = tmp_path_factory.mktemp("project")
    shutil.copytree(root / "data", out / "data")
    shutil.copy(root / "config.yml", out)
    assert main(["--root", str(out), "run"]) == 0
    return out


@pytest.mark.parametrize("name", ["results/summary.json", "results/queue.csv", "results/weekly_note.md", "results/reply_macros.csv", "docs/index.html"])
def test_published_files_are_reproduced(name, built, root):
    assert (built / name).read_text(encoding="utf-8") == (root / name).read_text(encoding="utf-8")


def test_the_readme_quotes_the_real_numbers(root):
    s = json.loads((root / "results" / "summary.json").read_text(encoding="utf-8"))
    text, r = (root / "README.md").read_text(encoding="utf-8"), s["rules"]
    for part in (
        f"{s['answered']} of {s['unhappy']}", f"{s['within_a_day']} of {s['waits_known']}", f"**{s['reason_replies']['answers']} of {s['with_a_reason']}**",
        f"**{s['reason_replies']['details_by_email']}**", f"{s['told_to_write_again']} of {s['contacted_and_answered_after']}",
        f"{r['contacted_right']} of {r['unseen']}", f"{r['topic_named']} of {r['unseen']}", f"{r['named_right']} of those",
    ):
        assert part in text, part


def test_the_page_is_one_file_with_every_boat(built):
    html = (built / "docs" / "index.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r"^const D=(.*);$", html, re.M).group(1))
    assert len(data["boats"]) == 118 and "<script src" not in html and "<link" not in html
    assert all(0 <= b[1] < data["nights"] for b in data["boats"])


def test_the_queue_holds_everyone_once(built):
    with (built / "results" / "queue.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len({r["review"] for r in rows}) == 118
    scores = [int(r["points"]) for r in rows]
    assert scores == sorted(scores, reverse=True)


def test_check_command(built, capsys):
    assert main(["--root", str(built), "check", "Sorry for the inconvenience, email us.", "--topic", "money", "--wrote-before"]) == 1
    assert "already wrote" in capsys.readouterr().out
    assert main(["--root", str(built), "check", "Your refund is with Billing. I will reply here by Friday.", "--topic", "money", "--wrote-before"]) == 0
    assert main(["--root", str(built), "check", "hello", "--topic", "weather"]) == 1


def test_read_command(built, capsys):
    assert main(["--root", str(built), "read", "I paid, then emailed you about a refund"]) == 0
    assert "Points: 9" in capsys.readouterr().out


def test_a_missing_file_gives_a_clean_error(tmp_path):
    assert main(["--root", str(tmp_path), "run"]) == 1
