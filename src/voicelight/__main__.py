"""Command line: run, check, read."""

import argparse
import json
import logging
import sys
from pathlib import Path

import yaml

from . import replies, report, reviews, site, triage

log = logging.getLogger("voicelight")


def settings(root: Path) -> dict:
    cfg = yaml.safe_load((root / "config.yml").read_text(encoding="utf-8"))
    if set(cfg["reply"]["names_it"]) != set(cfg["topics"]):
        raise ValueError("config.yml: every topic needs a names_it pattern")
    return cfg


def run(root: Path) -> None:
    cfg = settings(root)
    rows = reviews.load(root / "data" / "unhappy.csv", set(cfg["topics"]))
    happy = reviews.load_happy(root / "data" / "happy_by_day.csv")
    practice = json.loads((root / "data" / "practice.json").read_text(encoding="utf-8"))
    for case in practice:
        problems = replies.check(case["model"], case["topic"], case["contacted_before"], cfg)
        if problems:
            raise ValueError(f"a model reply fails its own check: {case['says']} {problems}")
    s, queue = report.summary(rows, happy, cfg), triage.queue(rows, cfg)
    log.info("%s reviews read, %s unhappy, %s answered", s["read"], s["unhappy"], s["answered"])

    out = root / "results"
    out.mkdir(exist_ok=True)
    macros = [
        {"name": f"{cfg['topics'][c['topic']]['name']}: {'wrote before' if c['contacted_before'] else 'first contact'} {i}", "topic": c["topic"],
         "situation": c["says"], "reply": c["model"]}
        for i, c in enumerate(practice, 1)
    ]
    files = {
        "summary.json": json.dumps(s, indent=1, ensure_ascii=False) + "\n",
        "queue.csv": report.to_csv(queue),
        "reply_macros.csv": report.to_csv(macros),
        "weekly_note.md": report.weekly_note(rows, queue, cfg, s["to"]),
    }
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8", newline="\n")
    report.chart(root / "assets" / "replies.png", s, cfg)
    site.write_page(root / "docs" / "index.html", site.page_data(rows, practice, cfg, s))
    log.info("wrote %s, the chart and docs/index.html", ", ".join(files))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="voicelight", description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project folder (default: here)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("run", help="rebuild the queue, the weekly note, the chart and the page")
    c = sub.add_parser("check", help="check a reply before sending it")
    c.add_argument("reply")
    c.add_argument("--topic", required=True)
    c.add_argument("--wrote-before", action="store_true", help="the user already contacted support")
    r = sub.add_parser("read", help="suggest a topic, flags and points for one message")
    r.add_argument("message")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        if args.command == "run":
            run(args.root)
            return 0
        cfg = settings(args.root)
        if args.command == "check":
            if args.topic not in cfg["topics"]:
                raise ValueError(f"unknown topic; use one of {', '.join(cfg['topics'])}")
            problems = replies.check(args.reply, args.topic, args.wrote_before, cfg)
            print("\n".join(f"- {p}" for p in problems) or "Ready to send")
            return 1 if problems else 0
        found = triage.read(args.message)
        score, why = triage.points(found["topic"], found["paid"], found["contacted_before"], 0, cfg)
        info = cfg["topics"][found["topic"]]
        print(f"Topic: {info['name']} (a person should confirm)\nPoints: {score} ({'; '.join(why) or 'no urgent sign'})\nNext: {info['next']}")
        return 0
    except (OSError, KeyError, ValueError, yaml.YAMLError) as e:
        log.error("%s", e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
