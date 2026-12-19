"""Venture OS assignment ledger: validate one-writer-per-scope and print the board.

Standard library only. Usage:
    python3 ops/ledger.py check [--dir ops/assignments]
    python3 ops/ledger.py board [--dir ops/assignments]
Exit status 1 on any validation error (printed to stderr).
"""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import sys

FIELDS = {"id", "title", "issue", "repo", "owner", "status", "branch", "base", "scope",
          "acceptance", "next_action", "blockers", "evidence", "updated"}
OWNERS = {"Claude Code", "Claude", "Codex", "Muse", "Dot", "ChatGPT", "Grok", "Pedro", "unassigned"}
STATUSES = ("active", "review", "blocked", "queued", "done", "archived")
WRITING = {"active", "review"}
SHA = re.compile(r"[0-9a-f]{40}")
ID = re.compile(r"[A-Z][A-Z0-9]*(-[A-Z0-9]+)*")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
UTC = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")
DATE = re.compile(r"\d{4}-\d\d-\d\d")


class LedgerError(ValueError):
    pass


def need(ok, message):
    if not ok:
        raise LedgerError(message)


def no_duplicates(pairs):
    keys = [k for k, _ in pairs]
    need(len(keys) == len(set(keys)), "duplicate JSON key")
    return dict(pairs)


def text(value, empty=False):
    return type(value) is str and (empty or value.strip() != "")


def safe_scope(path):
    if not text(path) or path.startswith("/") or "\\" in path:
        return False
    parts = PurePosixPath(path.rstrip("/")).parts
    return bool(parts) and all(p not in ("", ".", "..") for p in parts)


def validate(data, filename):
    need(type(data) is dict and data.keys() == FIELDS,
         f"{filename}: fields must be exactly {sorted(FIELDS)}")
    ident = data["id"]
    need(type(ident) is str and ID.fullmatch(ident), f"{filename}: invalid id")
    need(filename == f"{ident}.json", f"{filename}: file name must be {ident}.json")
    need(text(data["title"]), f"{ident}: missing title")
    need(data["issue"] is None or (type(data["issue"]) is int and data["issue"] > 0),
         f"{ident}: issue must be a positive number or null")
    need(type(data["repo"]) is str and REPO.fullmatch(data["repo"]), f"{ident}: invalid repo")
    need(data["owner"] in OWNERS, f"{ident}: unknown owner {data['owner']!r}")
    need(data["status"] in STATUSES, f"{ident}: unknown status {data['status']!r}")
    need(data["branch"] is None or text(data["branch"]), f"{ident}: invalid branch")
    need(data["base"] is None or (type(data["base"]) is str and SHA.fullmatch(data["base"])),
         f"{ident}: base must be a full 40-character revision or null")
    scope = data["scope"]
    need(type(scope) is list and scope and all(safe_scope(p) for p in scope),
         f"{ident}: scope must be a non-empty list of relative repository paths")
    for key in ("acceptance", "blockers"):
        need(type(data[key]) is list and all(text(x) for x in data[key]),
             f"{ident}: {key} must be a list of strings")
    need(text(data["next_action"], empty=True), f"{ident}: next_action must be a string")
    need(type(data["evidence"]) is list and all(
        type(e) is dict and e.keys() == {"date", "claim", "source"}
        and type(e["date"]) is str and DATE.fullmatch(e["date"])
        and text(e["claim"]) and text(e["source"]) for e in data["evidence"]),
        f"{ident}: evidence items need exactly date (YYYY-MM-DD), claim and source")
    need(type(data["updated"]) is str and UTC.fullmatch(data["updated"]),
         f"{ident}: updated must be UTC like 2026-12-15T15:00:00Z")
    if data["status"] in WRITING:
        need(data["owner"] != "unassigned" and data["branch"] and data["base"]
             and text(data["next_action"]),
             f"{ident}: active/review work needs owner, branch, base and next_action")
    if data["status"] == "blocked":
        need(data["blockers"], f"{ident}: blocked work must name its blockers")
    return data


def overlaps(a, b):
    a, b = a.rstrip("/"), b.rstrip("/")
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def load(directory):
    directory = Path(directory)
    need(directory.is_dir(), f"{directory}: ledger directory not found")
    entries = []
    for path in sorted(directory.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicates)
        except json.JSONDecodeError as exc:
            raise LedgerError(f"{path.name}: invalid JSON ({exc.msg})") from None
        entries.append(validate(data, path.name))
    writing = [e for e in entries if e["status"] in WRITING]
    for i, a in enumerate(writing):
        for b in writing[i + 1:]:
            if a["repo"] != b["repo"]:
                continue
            need(a["branch"] != b["branch"],
                 f"writer conflict: {a['id']} and {b['id']} share branch {a['branch']}")
            clash = [(x, y) for x in a["scope"] for y in b["scope"] if overlaps(x, y)]
            if clash:
                raise LedgerError(f"writer conflict: {a['id']} and {b['id']} overlap on "
                                  f"{clash[0][0]} / {clash[0][1]} in {a['repo']}")
    return entries


def cell(value):
    return str(value if value not in (None, "") else "-").replace("|", "\\|").replace("\n", " ")


def focus_lines(focus):
    if not focus:
        return []
    period = focus.get("period", {})
    lines = [f"## Focus {period.get('start', '?')} to {period.get('end', '?')}", "",
             f"{focus.get('thesis', '')}. Source: `{focus.get('decision', '-')}`.", "",
             "| Stream | Share | Focus |", "|---|---|---|"]
    lines += [f"| {cell(a['stream'])} | {a['share']}% | {cell(a['focus'])} |"
              for a in focus.get("allocation", [])]
    lines += ["", "| Target | 30-day goal | Current |", "|---|---|---|"]
    lines += [f"| {cell(t['metric'])} | {cell(t['target'])} | {cell(t['current'])} |"
              for t in focus.get("targets", [])]
    if focus.get("not_progress"):
        lines += ["", f"**Not progress:** {focus['not_progress']}"]
    return lines + [""]


def board(entries, focus=None):
    lines = ["# Venture OS assignment board", "",
             "Generated by `python3 ops/ledger.py board`. Edit the JSON files, not this output.", ""]
    lines += focus_lines(focus)
    for status in STATUSES:
        group = [e for e in entries if e["status"] == status]
        if not group:
            continue
        lines += [f"## {status}", "",
                  "| ID | Owner | Repo / branch | Next action | Blockers | Updated |",
                  "|---|---|---|---|---|---|"]
        for e in group:
            where = e["repo"] + (f" `{e['branch']}`" if e["branch"] else "")
            lines.append("| " + " | ".join(cell(x) for x in (
                e["id"], e["owner"], where, e["next_action"], "; ".join(e["blockers"]),
                e["updated"])) + " |")
        lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("check", "board"))
    parser.add_argument("--dir", default=str(Path(__file__).with_name("assignments")))
    parser.add_argument("--focus", default=str(Path(__file__).with_name("FOCUS.json")))
    args = parser.parse_args(argv)
    try:
        entries = load(args.dir)
    except LedgerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.command == "check":
        print(f"ok: {len(entries)} assignments, no writer conflicts")
    else:
        focus_path = Path(args.focus)
        focus = json.loads(focus_path.read_text(encoding="utf-8")) if focus_path.is_file() else None
        print(board(entries, focus))
    return 0


if __name__ == "__main__":
    sys.exit(main())
