#!/usr/bin/env python3
"""Pull the owner's human-typed prompts from local agent histories.

Reads only prompts the owner typed. Drops agent briefs, watcher pings, skill
echoes and system reminders. Redacts secrets and email addresses. Drops
prompts with school-record terms (checked on the full text, before it is
cut to 900 characters) and counts them; never writes them.

Writes one TSV per harness (ts, project, text) and all-prompts.tsv
(ts, harness, project, repeats, text) into --out. Missing stores are skipped.
Standard library only.

  python3 -I extract-prompts.py --out <new dir outside any repo> [--since DATE]
"""
import argparse
import contextlib
import glob
import json
import os
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()

SECRET = re.compile(
    r"(sk-[A-Za-z0-9_\-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9\-]{10,}"
    r"|AKIA[0-9A-Z]{16}|eyJ[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{10,}"
    r"|(?i:(?:password|passwd|token|secret|api[_-]?key)\s*[:=]\s*\S+))"
)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SCHOOL = re.compile(
    r"\b(IEP|504|FERPA|students?|guardians?|parents?|grades?|diagnos\w*|medical|suspension)\b",
    re.IGNORECASE,
)
AGENT_START = re.compile(
    r"^(Repo: |Task: |Implement issue |Update on pull request|Act as |You are |"
    r"Delegated task|Continue where you left off|<system-reminder|<command-name>|"
    r"Base directory for this skill|<task-notification|\[Request interrupted|"
    r"Caveat:|<local-command|# Role|Review the |Read /tmp/)"
)


def to_dt(value):
    """Epoch seconds or milliseconds, or an ISO string, as an aware datetime."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        seconds = value / 1000 if value > 1e11 else value
        try:
            return datetime.fromtimestamp(seconds, timezone.utc)
        except (OverflowError, OSError, ValueError):
            return None
    if isinstance(value, str) and value.strip():
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError:
            return None
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
    return None


def jsonl(path, must=None):
    """Yield parsed JSON lines. `must` is a cheap substring test run before parsing."""
    try:
        with open(path, errors="ignore", encoding="utf-8") as handle:
            for line in handle:
                if must and not any(m in line for m in must):
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict):
                    yield row
    except OSError:
        return


@contextlib.contextmanager
def sqlite_ro(path):
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        yield db
    finally:
        db.close()


def claude_history():
    for row in jsonl(HOME / ".claude/history.jsonl"):
        yield row.get("timestamp"), row.get("project", ""), row.get("display", "")


def claude_projects():
    for path in glob.glob(str(HOME / ".claude/projects/*/*.jsonl")):
        project = os.path.basename(os.path.dirname(path))
        if project.startswith("-tmp") or "claude-title" in project or "permprobe" in project:
            continue
        for row in jsonl(path, must=('"type":"user"', '"type": "user"')):
            if row.get("type") != "user" or row.get("isSidechain") or row.get("userType") != "external":
                continue
            content = (row.get("message") or {}).get("content")
            if isinstance(content, list):
                content = " ".join(
                    part.get("text", "") for part in content
                    if isinstance(part, dict) and part.get("type") == "text"
                )
            if isinstance(content, str):
                yield row.get("timestamp"), project, content


def grok():
    for path in glob.glob(str(HOME / ".grok/sessions/*/prompt_history.jsonl")):
        project = os.path.basename(os.path.dirname(path))
        for row in jsonl(path):
            yield row.get("timestamp"), project, row.get("prompt", "")


def codex():
    paths = glob.glob(str(HOME / ".codex/sessions/**/*.jsonl"), recursive=True)
    paths += glob.glob(str(HOME / ".codex/archived_sessions/**/*.jsonl"), recursive=True)
    for path in paths:
        cwd, is_subagent, messages = "", False, []
        for row in jsonl(path):
            payload = row.get("payload") if isinstance(row.get("payload"), dict) else {}
            if row.get("type") == "session_meta":
                cwd = payload.get("cwd", "")
                is_subagent = payload.get("thread_source") == "subagent"
            elif row.get("type") == "event_msg" and payload.get("type") == "item_completed":
                item = payload.get("item") if isinstance(payload.get("item"), dict) else {}
                if item.get("type") == "UserMessage":
                    content = item.get("content") or item.get("text") or ""
                    if isinstance(content, list):
                        content = " ".join(p.get("text", "") for p in content if isinstance(p, dict))
                    if isinstance(content, str):
                        messages.append((row.get("timestamp"), content))
        if not is_subagent:
            for ts, content in messages:
                yield ts, cwd, content


def t3_code():
    v2 = HOME / ".t3/userdata/statev2.sqlite"
    if v2.exists():
        with sqlite_ro(v2) as db:
            query = ("select created_at, payload_json from "
                     "orchestration_v2_projection_messages where role = 'user'")
            for created, payload in db.execute(query):
                data = json.loads(payload)
                if data.get("createdBy") == "agent":
                    continue
                yield created, "t3-thread", data.get("text", "")
    v1 = HOME / ".t3/userdata/state.sqlite"
    if v1.exists():
        with sqlite_ro(v1) as db:
            query = "select created_at, text from projection_thread_messages where role = 'user'"
            for created, text in db.execute(query):
                yield created, "t3-v1", text


READERS = {
    "claude-history": claude_history,
    "claude-projects": claude_projects,
    "grok": grok,
    "codex": codex,
    "t3code": t3_code,
}


def clean(text):
    text = re.sub(r"<t3_code_instructions>.*?</t3_code_instructions>", "", text or "", flags=re.S)
    text = re.sub(r"^\s*<user_request>\s*", "", text)
    text = SECRET.sub("[REDACTED]", text)
    text = EMAIL.sub("[EMAIL]", text)
    return re.sub(r"\s+", " ", text).strip()


def is_human(text):
    if len(text) <= 3 or text.startswith("[T3 Code: the agent"):
        return False
    if "<system-reminder>" in text[:200]:
        return False
    return not AGENT_START.match(text)


def write_tsv(path, rows):
    with open(path, "w", encoding="utf-8") as handle:
        for when, project, text in rows:
            fields = [when.isoformat() if when else "", project, text]
            handle.write("\t".join(f.replace("\t", " ") for f in fields) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--out", required=True, help="empty private folder, outside any git repo")
    parser.add_argument("--since", help="keep prompts on or after this date or ISO time")
    args = parser.parse_args()

    since = None
    if args.since:
        try:
            since = datetime.fromisoformat(args.since)
            since = (since.astimezone(timezone.utc) if since.tzinfo
                     else since.replace(tzinfo=timezone.utc))
        except ValueError:
            parser.error("--since must look like YYYY-MM-DD or a full ISO time such as git log --format=%cI gives")

    out = Path(args.out).expanduser()
    if any((p / ".git").exists() for p in [out.resolve(), *out.resolve().parents]):
        parser.error("--out must not be inside a git repository")
    if out.exists() and any(out.iterdir()):
        parser.error("--out must be a new or empty folder")
    out.mkdir(parents=True, exist_ok=True, mode=0o700)
    out.chmod(0o700)

    epoch = datetime.min.replace(tzinfo=timezone.utc)
    combined = []
    for name, reader in READERS.items():
        try:
            raw_rows = list(reader())
        except (sqlite3.Error, OSError, ValueError) as err:
            print(f"{name}: skipped ({err})", file=sys.stderr)
            continue
        kept = set()
        stats = {"seen": len(raw_rows), "not_typed": 0, "school": 0, "too_old": 0}
        for raw_ts, project, raw_text in raw_rows:
            text = clean(raw_text if isinstance(raw_text, str) else "")
            if not is_human(text):
                stats["not_typed"] += 1
                continue
            if SCHOOL.search(text) or SCHOOL.search(str(project or "")):
                stats["school"] += 1
                continue
            when = to_dt(raw_ts)
            if since and (when is None or when < since):
                stats["too_old"] += 1
                continue
            kept.add((when, clean(str(project or ""))[:200], text[:900]))
        rows = sorted(kept, key=lambda r: (r[0] or epoch, r[1], r[2]))
        write_tsv(out / f"{name}.tsv", rows)
        combined.extend((r, name) for r in rows)
        print(f"{name}: kept {len(rows)} of {stats['seen']} "
              f"(not typed {stats['not_typed']}, school terms {stats['school']}, "
              f"too old {stats['too_old']})")

    combined.sort(key=lambda item: (item[0][0] or epoch, item[1], item[0][2]))
    # Mirrored copies (T3 Code and Claude Code) collapse to one row. The
    # repeats column counts every copy, so a correction made on several days
    # still shows up as a repeat.
    first, repeats = {}, {}
    for (when, project, text), name in combined:
        key = text.lower()
        repeats[key] = repeats.get(key, 0) + 1
        first.setdefault(key, (when, name, project, text))
    unique = [first[k] + (repeats[k],) for k in first]
    with open(out / "all-prompts.tsv", "w", encoding="utf-8") as handle:
        for when, name, project, text, count in unique:
            fields = [when.isoformat() if when else "", name, project, str(count), text]
            handle.write("\t".join(f.replace("\t", " ") for f in fields) + "\n")
    print(f"all-prompts.tsv: {len(unique)} unique prompts in {out}")
    print("Delete this folder when the skill is done.")


if __name__ == "__main__":
    main()
