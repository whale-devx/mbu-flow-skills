"""Compare planned tickets with an offline GitHub CLI Projects V2 item export."""
from __future__ import annotations

import json
from pathlib import Path

from core import FlowError, ticket_payloads


def project_tickets(plan: dict, path: Path) -> dict:
    try:
        snapshot = json.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        raise FlowError("Invalid project item JSON") from exc
    if not isinstance(snapshot, dict) or not isinstance(snapshot.get("items"), list):
        raise FlowError("Expected a gh project item-list JSON object")
    items = snapshot["items"]
    if type(snapshot.get("totalCount")) is not int or snapshot["totalCount"] != len(items):
        raise FlowError("Incomplete project snapshot: export all visible items")
    tickets = ticket_payloads(plan)
    by_marker = {t["marker"]: t["key"] for t in tickets}
    matches = {}
    seen = set()
    issue_numbers = set()
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("content"), dict):
            raise FlowError("Unreadable project item content")
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id.strip() or item_id in seen:
            raise FlowError("Missing or duplicate project item ID")
        seen.add(item_id)
        content = item["content"]
        kind = content.get("type")
        if kind in ("PullRequest", "DraftIssue"):
            continue
        if kind != "Issue" or not isinstance(content.get("repository"), str) or not content["repository"].strip():
            raise FlowError("Unknown project item type or missing issue repository")
        if content["repository"].casefold() != plan["repository"].casefold():
            continue
        number = content.get("number")
        if type(number) is not int or number < 1 or not isinstance(content.get("body"), str):
            raise FlowError("Missing issue number or body in project snapshot")
        if number in issue_numbers:
            raise FlowError("Duplicate repository issue in project snapshot")
        issue_numbers.add(number)
        keys = [by_marker[line] for line in content["body"].splitlines() if line in by_marker]
        if len(keys) > 1 or (keys and keys[0] in matches):
            raise FlowError("Ambiguous ticket marker in project snapshot")
        if keys:
            match = {"issue_number": number, "project_item_id": item_id}
            status = item.get("status")
            if status is not None:
                if not isinstance(status, str) or not status.strip():
                    raise FlowError("Invalid project status on matched issue")
                match["project_status"] = status
            matches[keys[0]] = match
    return {"repository": plan["repository"], "items_examined": len(items), "tickets": [
        {"key": t["key"], "title": t["payload"]["title"], "match": matches.get(t["key"])}
        for t in tickets]}
