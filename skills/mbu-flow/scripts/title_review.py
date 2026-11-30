"""Rank issue titles from an operator-supplied gh export for human duplicate review."""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from core import FlowError, repo_name, ticket_payloads


def title_terms(title: str) -> set[str]:
    normalized = unicodedata.normalize("NFKC", title).casefold()
    normalized = re.sub(r"^\s*\[u[0-9]+\]\s*", "", normalized)
    terms = set()
    word = []
    for char in normalized:
        if char.isalnum() or (word and unicodedata.category(char).startswith("M")):
            word.append(char)
        elif word:
            terms.add("".join(word))
            word.clear()
    if word:
        terms.add("".join(word))
    return terms


def review_titles(plan: dict, path: Path) -> dict:
    try:
        rows = json.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        raise FlowError("Invalid issue-list JSON export") from exc
    if not isinstance(rows, list):
        raise FlowError("Expected a gh issue list JSON array")
    repository = repo_name(plan["repository"])
    issues = {}
    for row in rows:
        if not isinstance(row, dict):
            raise FlowError("Invalid issue-list entry")
        number, title, state = row.get("number"), row.get("title"), row.get("state")
        if type(number) is not int or number <= 0 or number in issues:
            raise FlowError("Missing or repeated issue number")
        url = f"https://github.com/{repository}/issues/{number}"
        actual_url = row.get("url")
        if not isinstance(actual_url, str) or actual_url.lower() != url:
            raise FlowError("Issue URL does not match the plan repository and issue number")
        if not isinstance(title, str) or not title.strip() or state not in ("OPEN", "CLOSED"):
            raise FlowError("Missing issue title or invalid state")
        issues[number] = (title_terms(title), {"number": number, "title": title, "state": state, "url": url})

    reviews = []
    for ticket in ticket_payloads(plan):
        title = ticket["payload"]["title"]
        terms = title_terms(title)
        ranked = []
        for other, issue in issues.values():
            shared = terms & other
            if shared:
                score = len(shared) / len(terms | other)
                ranked.append((score, {**issue, "shared_terms": sorted(shared)}))
        ranked.sort(key=lambda pair: (-pair[0], pair[1]["number"]))
        reviews.append({"key": ticket["key"], "title": title, "overlapping_titles": len(ranked),
                        "candidates": [candidate for _, candidate in ranked[:5]]})
    return {"mode": "offline-title-review", "repository": repository, "issues_examined": len(rows),
            "tickets": reviews}
