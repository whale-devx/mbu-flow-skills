#!/usr/bin/env python3
"""MBUFlow's optional local helper; not a background multi-agent runtime."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import unicodedata
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("Install helper dependencies: python -m pip install -r <skill>/scripts/requirements.txt")

from changes import check_changes
from core import FlowError, load_yaml, repo_name, safe_path, ticket_payloads, validate_plan
from title_review import review_titles
from project_items import project_tickets
from ticketing import GitHubClient, apply_tickets, approved_write_repository, reconcile

ASSETS = Path(__file__).resolve().parent.parent / "assets"
PROFILES = {
    "minimal": ["INDEX", "PRD", "WORK_PLAN"],
    "backend": ["INDEX", "PRD", "TECHNICAL_DESIGN", "API_CONTRACTS", "WORK_PLAN", "TEST_STRATEGY", "INTEGRATION_PLAN"],
    "frontend": ["INDEX", "PRD", "UX_DESIGN", "UI_DESIGN", "DESIGN_SYSTEM", "API_CONTRACTS", "WORK_PLAN", "TEST_STRATEGY", "INTEGRATION_PLAN"],
    "full": ["INDEX", "VISION", "PRD", "USER_STORIES", "UX_DESIGN", "UI_DESIGN", "DESIGN_SYSTEM", "ARCHITECTURE", "TECHNICAL_DESIGN", "API_CONTRACTS", "DATA_MODEL", "SECURITY_DESIGN", "WORK_PLAN", "TEST_STRATEGY", "INTEGRATION_PLAN", "DEPLOYMENT", "RUNBOOK", "LEARNINGS"],
}


def scaffold(root: Path, profile: str, repository: str | None) -> dict:
    root.mkdir(parents=True, exist_ok=True)
    policy = load_yaml(ASSETS / "policy.example.yaml")
    if repository:
        policy["scope"]["repositories"] = [repo_name(repository)]
    templates = json.loads((ASSETS / "templates.json").read_text(encoding="utf-8"))
    files = {".mbu-flow/policy.yaml": yaml.safe_dump(policy, sort_keys=False),
             ".mbu-flow/.gitignore": "local/\n",
             ".mbu-flow/plan.yaml": yaml.safe_dump({"schema_version": 1, "project_id": "replace-project", "intent_id": "replace-intent",
                 "repository": repository or "owner/repository", "bolt_id": "B001",
                 "contract": {"id": "replace-contract-v1", "path": "docs/design/API_CONTRACTS.md", "sha256": "REPLACE_WITH_REAL_SHA256"},
                 "units": []}, sort_keys=False)}
    for key in PROFILES[profile]:
        item = templates[key]
        files[item["path"]] = (ASSETS / "templates" / f"{key}.md").read_text(encoding="utf-8")
    # Preflight all paths before writing. Reuse existing docs, never overwrite them.
    paths = {name: safe_path(root, name) for name in files}
    result = {"created": [], "preserved": [], "status": "draft; fill documents and freeze contracts before validation"}
    for name, destination in paths.items():
        if destination.exists():
            result["preserved"].append(name)
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("x", encoding="utf-8") as handle:
            handle.write(files[name])
        result["created"].append(name)
    return result


def search_text(text: str) -> str:
    return unicodedata.normalize("NFC", unicodedata.normalize("NFD", text).casefold())


def source_passage(body: str, terms: set[str], context_lines: int) -> dict | None:
    # read_text normalizes CRLF and CR. Other Unicode separators are part of the source line.
    lines = body.removesuffix("\n").split("\n")
    best = 0
    anchor = 0
    for index, line in enumerate(lines):
        folded = search_text(line)
        count = sum(term in folded for term in terms)
        if count > best:
            anchor, best = index, count
    if not best:
        return None
    start = max(0, anchor - context_lines)
    end = min(len(lines), anchor + context_lines + 1)
    return {"start_line": start + 1, "end_line": end, "match_line": anchor + 1,
            "text": "\n".join(lines[start:end])}


def search_notes(root: Path, query: str, limit: int, context_lines: int | None = None,
                 document: str | None = None) -> list[dict]:
    root = root.resolve()
    words = search_text(query).split()
    results = []
    if not words:
        raise FlowError("Search query must not be empty")
    if document is None:
        files = safe_path(root, "docs").rglob("*.md")
    else:
        selected = safe_path(root, document, file=True)
        if selected.suffix.lower() != ".md" or any(p.startswith(".") for p in selected.relative_to(root).parts):
            raise FlowError("Selected document must be a non-hidden Markdown (.md) file")
        if selected.stat().st_size > 128_000:
            raise FlowError("Selected document exceeds the 128000-byte search limit")
        files = (selected,)
    for file in files:
        rel = file.relative_to(root).as_posix()
        try:
            safe_path(root, rel, file=True)
        except FlowError:
            continue
        if file.stat().st_size > 128_000 or any(p.startswith(".") for p in file.relative_to(root).parts):
            continue
        body = file.read_text(encoding="utf-8")
        folded_body, folded_path = search_text(body), search_text(rel)
        score = sum(folded_body.count(word) + 3 * folded_path.count(word) for word in words)
        if score:
            lines = []
            for line in body.split("\n"):
                folded = search_text(line)
                if any(word in folded for word in words):
                    lines.append(line)
            entry = {"path": rel, "score": score, "excerpt": "\n".join(lines)[:600]}
            if context_lines is not None:
                entry["passage"] = source_passage(body, set(words), context_lines)
            results.append(entry)
    return sorted(results, key=lambda item: (-item["score"], item["path"]))[:limit]


def github_token(auth: str) -> str:
    if auth == "env":
        return os.environ.get("MBUFLOW_GITHUB_TOKEN", "")
    # Resolve from absolute PATH entries so a project-local gh cannot shadow the CLI.
    name = "gh.exe" if os.name == "nt" else "gh"
    for directory in os.get_exec_path():
        if not Path(directory).is_absolute() or Path(directory).resolve() == Path.cwd().resolve():
            continue
        executable = shutil.which(str(Path(directory) / name))
        if executable:
            break
    else:
        raise FlowError("GitHub CLI is unavailable on PATH")
    try:
        result = subprocess.run(
            [executable, "auth", "token", "--hostname", "github.com"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=10, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise FlowError("Could not read the GitHub CLI login for github.com") from None
    token = result.stdout.strip()
    if result.returncode or not token or not token.isascii() or any(c <= 32 or c >= 127 for c in token):
        raise FlowError("GitHub CLI has no usable login for github.com")
    return token.decode("ascii")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MBUFlow: Mob, Bolt & Unit workflow helpers (alpha)")
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Scaffold draft docs without overwriting existing files")
    init.add_argument("--root", type=Path, default=Path.cwd())
    init.add_argument("--profile", choices=PROFILES, default="backend")
    init.add_argument("--repository")
    search = commands.add_parser("search", help="Local lexical Markdown retrieval; no embeddings or network")
    search.add_argument("--root", type=Path, default=Path.cwd())
    search.add_argument("--query", required=True)
    search.add_argument("--document", help="Search one project-relative Markdown file instead of the docs directory")
    search.add_argument("--limit", type=int, choices=range(1, 21), default=5)
    search.add_argument("--context-lines", type=int, choices=range(0, 6),
                        help="Include a source passage with up to this many lines on each side of the match")
    for command in ("validate", "tickets", "check-changes", "project-items"):
        sub = commands.add_parser(command)
        sub.add_argument("--root", type=Path, default=Path.cwd())
        sub.add_argument("--plan", default=".mbu-flow/plan.yaml")
        sub.add_argument("--policy", default=".mbu-flow/policy.yaml")
        if command == "check-changes":
            sub.add_argument("--unit", required=True, help="Unit ID from the validated plan")
            source = sub.add_mutually_exclusive_group(required=True)
            source.add_argument("--base", help="Local ancestor commit or ref")
            source.add_argument("--staged", action="store_true", help="Compare the index with HEAD before committing")
            sub.add_argument("--head", help="Local tip to compare with --base (default: HEAD)")
        if command == "project-items":
            sub.add_argument("--snapshot", required=True, help="Project-relative gh project item-list JSON export")
        if command == "tickets":
            sub.add_argument("--auth", choices=("env", "gh"), default="env",
                             help="Credential source for live GitHub operations (default: env)")
            mode = sub.add_mutually_exclusive_group()
            mode.add_argument("--review-titles", metavar="FILE", help="Review similar titles in a local gh issue list export")
            mode.add_argument("--check", action="store_true", help="Read GitHub and reconcile; no remote writes")
            mode.add_argument("--apply", action="store_true", help="Create missing tickets under approved policy")
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve()
        if args.command == "init":
            output = scaffold(root, args.profile, args.repository)
        elif args.command == "search":
            output = search_notes(root, args.query, args.limit, args.context_lines, args.document)
        else:
            plan = load_yaml(safe_path(root, args.plan, file=True))
            policy = load_yaml(safe_path(root, args.policy, file=True))
            report = validate_plan(plan, policy, root)
            if args.command == "validate":
                output = report
            elif args.command == "project-items":
                output = project_tickets(plan, safe_path(root, args.snapshot, file=True))
            elif args.command == "check-changes":
                if args.staged and args.head is not None:
                    raise FlowError("--head cannot be used with --staged")
                output = check_changes(root, plan, args.unit, args.base, "HEAD" if args.head is None else args.head)
                print(json.dumps(output, indent=2))
                return 0 if output["within_scope"] else 1
            elif args.review_titles is not None:
                output = review_titles(plan, safe_path(root, args.review_titles, file=True))
            elif not args.apply and not args.check:
                output = {"mode": "offline-preview", "network_used": False, "tickets": ticket_payloads(plan)}
            else:
                if args.apply:
                    approved_write_repository(plan, policy)
                token = github_token(args.auth)
                if args.apply and not token:
                    raise FlowError("Use --auth gh with an existing github.com login or provide MBUFLOW_GITHUB_TOKEN through your secret manager")
                client = GitHubClient(token)
                output = (apply_tickets(plan, policy, root, client) if args.apply
                          else reconcile(ticket_payloads(plan), client.list_issues(plan["repository"])))
        print(json.dumps(output, indent=2))
        return 0
    except (FlowError, OSError, UnicodeError, sqlite3.Error) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
