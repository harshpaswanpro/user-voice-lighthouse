"""The numbers behind the page and the README, the weekly note, and one chart."""

import csv
import io
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .reviews import REPLIES, Review

NIGHT, LAMP, SEA, INK = "#0b1a2b", "#e0a526", "#2f7f93", "#22303c"
NO_REASON = ("vague", "praise")


def summary(reviews: list[Review], happy: dict, cfg: dict) -> dict:
    waits = [r.wait for r in reviews if r.wait is not None]
    reasons = [r for r in reviews if r.topic not in NO_REASON]
    fair = [r for r in reviews if r.contacted_before and not r.edited_later]
    unseen = [r for r in reviews if r.batch == "unseen"]
    named = [r for r in unseen if r.rule_topic != "vague"]
    as_rule = {"praise": "vague"}

    def right(rows: list[Review]) -> int:
        return sum(as_rule.get(r.topic, r.topic) == r.rule_topic for r in rows)

    return {
        "read": len(reviews) + happy["count"],
        "from": min(happy["first"], min(r.day for r in reviews).isoformat()),
        "to": max(happy["last"], max(r.day for r in reviews).isoformat()),
        "happy": happy["count"],
        "unhappy": len(reviews),
        "answered": sum(1 for r in reviews if r.reply),
        "median_wait_days": median(waits),
        "within_a_day": sum(w <= 1 for w in waits),
        "longest_wait_days": max(waits),
        "waits_known": len(waits),
        "with_a_reason": len(reasons),
        "topics": dict(Counter(r.topic for r in reviews).most_common()),
        "replies": dict(Counter(r.reply for r in reviews).most_common()),
        "reason_replies": dict(Counter(r.reply for r in reasons).most_common()),
        "by_topic": {t: dict(Counter(r.reply for r in reviews if r.topic == t).most_common()) for t in cfg["topics"]},
        "say_they_pay": sum(r.paid for r in reviews),
        "contacted_before": sum(r.contacted_before for r in reviews),
        "contacted_and_answered_after": len(fair),
        "told_to_write_again": sum(r.reply == "details_by_email" for r in fair),
        "given_priority_contact": sum(r.reply == "priority" for r in fair),
        "rules": {
            "unseen": len(unseen),
            "topic_right": right(unseen),
            "topic_named": len(named),
            "named_right": right(named),
            "contacted_right": sum(r.rule_contacted == r.contacted_before for r in unseen),
            "paid_right": sum(r.rule_paid == r.paid for r in unseen),
        },
    }


def to_csv(rows: list[dict]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def weekly_note(reviews: list[Review], queue: list[dict], cfg: dict, week_ends: str) -> str:
    """One page for the Monday meeting: the last seven days, what repeats, and who needs to act."""
    end = date.fromisoformat(week_ends)
    start = end - timedelta(days=6)
    week = [r for r in reviews if start <= r.day <= end]
    before = [r for r in reviews if start - timedelta(days=7) <= r.day < start]
    now, then = Counter(r.topic for r in week), Counter(r.topic for r in before)
    lines = [f"# What users told us, {start:%d %b} to {end:%d %b %Y}", "", f"{len(week)} unhappy reviews, {len(before)} the week before.", ""]
    lines += ["| Topic | This week | Week before | Tell |", "|---|---|---|---|"]
    lines += [f"| {cfg['topics'][t]['name']} | {n} | {then[t]} | {cfg['topics'][t]['owner']} |" for t, n in now.most_common()]
    top = [q for q in queue if start.isoformat() <= q["day"] <= end.isoformat()][:5]
    lines += ["", "## Look at these five first", ""]
    lines += [f"{i}. Review {q['review']} ({q['topic']}): {q['why']}. {q['next_step']}." for i, q in enumerate(top, 1)]
    return "\n".join([*lines, "", "Counts are small, so treat a change of one or two as noise.", ""])


def chart(out: Path, s: dict, cfg: dict) -> None:
    kinds = {"answers": LAMP, "passed_on": "#7fa650", "priority": SEA, "details_by_email": "#b9c6cf", "asks_rating": "#d9d2c0", "": "#c4473a"}
    topics = sorted((t for t in cfg["topics"] if t not in NO_REASON), key=lambda t: s["topics"].get(t, 0))
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for y, topic in enumerate(topics):
        left = 0
        for kind, colour in kinds.items():
            n = s["by_topic"][topic].get(kind, 0)
            if n:
                ax.barh(y, n, left=left, color=colour, height=0.62, edgecolor="white", linewidth=1.5)
                ax.text(left + n / 2, y, n, ha="center", va="center", color="white" if kind in ("priority", "") else INK, fontsize=9)
            left += n
    ax.set_yticks(range(len(topics)), [cfg["topics"][t]["name"] for t in topics])
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)
    ax.set_xticks([])
    ax.tick_params(length=0, labelcolor=INK)
    used = [k for k in kinds if any(s["by_topic"][t].get(k) for t in topics)]
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=kinds[k]) for k in used], [REPLIES[k] for k in used], loc="upper center",
              bbox_to_anchor=(0.4, 0), ncol=3, frameon=False, fontsize=9, labelcolor=INK)
    ax.set_title(f"{s['with_a_reason']} reviews that gave a reason, and what the public reply did", loc="left", color=INK, fontsize=11)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)
