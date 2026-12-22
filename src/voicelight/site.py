"""Write docs/index.html: one self-contained page, a lighthouse with every unhappy review as a boat."""

import json
from pathlib import Path

from . import replies
from .reviews import REPLIES
from .triage import RULES, points


def page_data(reviews: list, practice: list[dict], cfg: dict, summary: dict) -> dict:
    topics = list(cfg["topics"])
    first = min(r.day for r in reviews)
    return {
        "topics": [{"key": k, **cfg["topics"][k]} for k in topics],
        "replies": REPLIES,
        "start": first.isoformat(),
        "nights": (max(r.day for r in reviews) - first).days + 1,
        # id, night, stars, topic, pays, contacted before, reply kind, days waited, helpful votes, points
        "boats": [
            [r.id, (r.day - first).days, r.stars, topics.index(r.topic), int(r.paid), int(r.contacted_before), r.reply, r.wait, r.helpful,
             points(r.topic, r.paid, r.contacted_before, r.helpful, cfg)[0]]
            for r in reviews
        ],
        "practice": practice,
        "reply": cfg["reply"],
        "patterns": {k: getattr(replies, k) for k in ("WRITE_AGAIN", "NEXT_STEP", "WHEN", "STOCK", "BLAME", "SECRETS", "NEVER", "PROMISE")},
        "rules": RULES,
        "points": cfg["points"],
        "s": summary,
    }


def write_page(out: Path, data: dict) -> None:
    template = Path(__file__).with_name("lighthouse.html").read_text(encoding="utf-8")
    if template.count("/*DATA*/null") != 1:
        raise ValueError("the page template has no single data slot")
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("/*DATA*/null", text), encoding="utf-8", newline="\n")
