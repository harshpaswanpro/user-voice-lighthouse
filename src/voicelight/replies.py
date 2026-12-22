"""Check a reply before it is sent. Fixed rules, so the same reply always gets the same answer."""

import re

WRITE_AGAIN = r"(e-?mail|write|reach out|contact|drop|message|send).{0,40}(\bus\b|support|@)"
NEXT_STEP = r"\b(tap|open|go to|settings|switch|turn (on|off)|update|restart|reinstall|check|try|tell (me|us)|which|what)\b|\?"
WHEN = r"\b(today|tonight|tomorrow|now|by (mon|tues|wednes|thurs|fri|satur|sun)day|within|in \d+ (minutes?|hours?|days?)|hours?|already)\b"
STOCK = r"(sorry|apolog\w+) for (the|any) (inconvenience|trouble)|valued (user|customer)|(value|appreciate) your feedback|smooth and easy|dear (user|customer)"
BLAME = r"you (should have|failed|forgot|must have)|as (already |previously )?(mentioned|stated|explained)|your (fault|mistake)|calm down"
SECRETS = r"\b(password|otp|pin|cvv|card number|full card)\b"
NEVER = r"(never|don't|do not|no need to) (send|share|post)"
PROMISE = r"(we|i)('ll| will| have|'ve)( now)?( be)? (refund|process(ed)? your refund)|refund (is|has been) (approved|done)|guarantee"


def check(reply: str, topic: str, contacted_before: bool, cfg: dict) -> list[str]:
    """Reasons to hold the reply back. An empty list means it can go out."""
    rules, text, problems = cfg["reply"], " ".join(reply.split()), []

    def has(pattern: str) -> bool:
        return re.search(pattern, text, re.I) is not None

    if not text:
        return ["It is empty"]
    if len(text) > rules["most_characters"]:
        problems.append(f"It is {len(text)} characters; Google Play allows {rules['most_characters']}")
    if not has(rules["names_it"][topic]):
        problems.append("It does not name their problem, so it could be sent to anyone")
    if contacted_before and has(WRITE_AGAIN):
        problems.append("They already wrote to support; do not ask them to write again")
    if not has(NEXT_STEP) and not has(WHEN):
        problems.append("It gives no next step and no time")
    if contacted_before and not has(WHEN):
        problems.append("They have waited once already; say when they will hear back")
    if has(STOCK):
        problems.append("It uses a stock phrase")
    if has(BLAME):
        problems.append("It blames the user")
    if has(SECRETS) and not has(NEVER):
        problems.append("It asks for something a support reply must never ask for")
    if has(PROMISE):
        problems.append("It promises a refund; only Billing can confirm one")
    return problems
