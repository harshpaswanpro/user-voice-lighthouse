"""Read a message, guess its topic and flags with fixed rules, and put the most urgent person first."""

import json
import re
from pathlib import Path

RULES = json.loads(Path(__file__).with_name("rules.json").read_text(encoding="utf-8"))


def hits(patterns: list[str], text: str) -> int:
    return sum(1 for p in patterns if re.search(p, text, re.I))


def read(text: str) -> dict:
    """The topic with the most matching patterns wins. No match means a person has to read it."""
    topic, most = "vague", 0
    for name, patterns in RULES["topics"].items():
        n = hits(patterns, text)
        if n > most:
            topic, most = name, n
    return {"topic": topic, **{flag: hits(patterns, text) > 0 for flag, patterns in RULES["flags"].items()}}


def points(topic: str, paid: bool, contacted_before: bool, helpful: int, cfg: dict) -> tuple[int, list[str]]:
    p, why = cfg["points"], []
    if contacted_before:
        why.append(("contacted_before", "already contacted support"))
    if topic == "money":
        why.append(("money", "money is involved"))
    if paid:
        why.append(("paid", "says they pay"))
    if topic in ("broken", "tutor"):
        why.append(("not_working", "something does not work"))
    if helpful >= cfg["seen_by_many_from"]:
        why.append(("seen_by_many", f"{helpful} people found it helpful"))
    return sum(p[k] for k, _ in why), [text for _, text in why]


def queue(reviews: list, cfg: dict) -> list[dict]:
    rows = []
    for r in reviews:
        score, why = points(r.topic, r.paid, r.contacted_before, r.helpful, cfg)
        info = cfg["topics"][r.topic]
        rows.append({
            "review": r.id, "points": score, "day": r.day.isoformat(), "stars": r.stars, "language": r.language, "topic": info["name"],
            "why": "; ".join(why) or "no urgent sign", "next_step": info["next"], "also_tell": info["owner"],
        })
    return sorted(rows, key=lambda x: (-x["points"], -int(x["day"].replace("-", "")), x["review"]))
