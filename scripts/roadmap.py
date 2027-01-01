#!/usr/bin/env python3
"""Check ROADMAP.md, refresh its totals, and check pull requests.

  roadmap.py            check the file
  roadmap.py --write    refresh the totals, then check
  roadmap.py --pr       check a pull request (needs PR_BODY and CHANGED_FILES)
"""
import os
import re
import sys
from pathlib import Path

FILE = Path("ROADMAP.md")
STATUSES = {"Todo", "Doing", "Blocked", "Done", "Cut"}
WHO = {"Human", "Maintainer", "Open"}
START, END = "<!-- progress:start -->", "<!-- progress:end -->"
LINK = re.compile(
    r"^Roadmap:[ \t]*[A-Z]-\d{2}(?:,[ \t]*[A-Z]-\d{2})*[ \t]+"
    r"https://github\.com/[\w.-]+/proviso-contracts/pull/\d+\s*$", re.M)
NO_CHANGE = re.compile(r"^Roadmap:[ \t]*no change[ \t]*-[ \t]*(?!<)\S.{4,}$", re.M | re.I)


def parse(text):
    phases, tasks, errors, name = [], {}, [], None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:] if line.startswith("## Phase ") else None
            if name:
                phases.append(name)
        elif name and re.match(r"\| [A-Z]-\d+ ", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 8:
                errors.append(f"{cells[0]}: expected 8 columns, found {len(cells)}")
                continue
            tid, title, _, who, _, needs, status, evidence = cells
            if tid in tasks:
                errors.append(f"{tid}: duplicate ID")
            tasks[tid] = dict(phase=name, title=title, who=who, status=status,
                              needs=[] if needs == "-" else [n.strip() for n in needs.split(",")],
                              evidence=evidence)
    return phases, tasks, errors


def validate(tasks):
    errors = []
    for tid, t in tasks.items():
        if t["status"] not in STATUSES:
            errors.append(f"{tid}: unknown status '{t['status']}'")
        if t["who"] not in WHO:
            errors.append(f"{tid}: unknown owner type '{t['who']}'")
        if t["status"] in {"Doing", "Done", "Blocked", "Cut"} and not t["evidence"]:
            errors.append(f"{tid}: {t['status']} needs a note or link in Evidence")
        for need in t["needs"]:
            if need not in tasks:
                errors.append(f"{tid}: needs unknown task {need}")
            elif t["status"] == "Done" and tasks[need]["status"] not in {"Done", "Cut"}:
                errors.append(f"{tid}: Done, but {need} is {tasks[need]['status']}")
    seen, path = set(), []

    def visit(tid):
        if tid in path:
            errors.append("dependency loop: " + " > ".join(path[path.index(tid):] + [tid]))
            return
        if tid in seen or tid not in tasks:
            return
        path.append(tid)
        for need in tasks[tid]["needs"]:
            visit(need)
        path.pop()
        seen.add(tid)

    for tid in tasks:
        visit(tid)
    return errors


def table(phases, tasks):
    rows = ["| Phase | Done | Required | Ready |", "|---|---|---|---|"]
    total_done = total = 0
    for name in phases:
        req = [t for t in tasks.values()
               if t["phase"] == name and "(P1)" not in t["title"] and t["status"] != "Cut"]
        done = sum(t["status"] == "Done" for t in req)
        pct = 100 * done // len(req) if req else 100
        rows.append(f"| {name.split(' ', 1)[1]} | {done} | {len(req)} | {pct}% |")
        if not name.startswith("Phase 8"):
            total_done, total = total_done + done, total + len(req)
    pct = 100 * total_done // total if total else 0
    rows.append(f"| **Readiness (Phases 0 to 7)** | **{total_done}** | **{total}** | **{pct}%** |")
    return "\n".join(rows)


def check_pr():
    changed = os.environ.get("CHANGED_FILES", "").split("\n")
    body = os.environ.get("PR_BODY", "").replace("\r", "")
    if "ROADMAP.md" in changed or LINK.search(body) or NO_CHANGE.search(body):
        return []
    return ["this pull request does not update the roadmap. Update ROADMAP.md, or add "
            "'Roadmap: <ID> <link>' or 'Roadmap: no change - <reason>' to the description"]


def main():
    errors = check_pr() if "--pr" in sys.argv else []
    if FILE.exists():
        text = FILE.read_text(encoding="utf-8")
        phases, tasks, found = parse(text)
        errors += found + validate(tasks)
        if not tasks:
            errors.append("no tasks found")
        if text.count(START) != 1 or text.count(END) != 1:
            errors.append("progress markers are missing or repeated")
        else:
            head, rest = text.split(START)
            tail = rest.split(END)[1]
            fresh = f"{head}{START}\n{table(phases, tasks)}\n{END}{tail}"
            if "--write" in sys.argv and fresh != text:
                FILE.write_text(fresh, encoding="utf-8")
            elif fresh != text:
                errors.append("totals are out of date. Run: python3 scripts/roadmap.py --write")
            print(table(phases, tasks))
    elif "--pr" not in sys.argv:
        errors.append("ROADMAP.md not found. Run this from the repo root")
    for e in errors:
        print("ERROR:", e, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
