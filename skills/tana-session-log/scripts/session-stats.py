#!/usr/bin/env python3
"""Print start time and token usage for the current Claude Code session.

Usage: session-stats.py [--since LOCAL_ISO] [--until LOCAL_ISO] [--transcript PATH]

Finds the most recently modified transcript for the current directory under
~/.claude/projects/ unless --transcript is given. Times are local, no offset.
Exits 1 with a message on stderr if no transcript is found.
"""
import argparse, glob, json, os, re, sys
from datetime import datetime

ap = argparse.ArgumentParser()
ap.add_argument("--since", default="")
ap.add_argument("--until", default="")
ap.add_argument("--transcript", default="")
args = ap.parse_args()

transcript = args.transcript
if not transcript:
    slug = re.sub(r"[^A-Za-z0-9]", "-", os.getcwd())
    found = glob.glob(os.path.expanduser(f"~/.claude/projects/{slug}/*.jsonl"))
    if not found:
        sys.exit(f"no Claude Code transcript found for {os.getcwd()}")
    transcript = max(found, key=os.path.getmtime)

local = lambda s: datetime.fromisoformat(s).astimezone() if s else None
start, end = local(args.since), local(args.until)
files = [transcript] + glob.glob(os.path.join(transcript[:-6], "subagents", "*.jsonl"))

first_ts = None
responses = {}  # message id -> (first timestamp, usage); a response can span several lines
for path in files:
    for line in open(path):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if path == transcript and first_ts is None and d.get("timestamp"):
            first_ts = datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00"))
        m = d.get("message") or {}
        if d.get("type") == "assistant" and m.get("usage") and m.get("id"):
            ts = datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00"))
            responses.setdefault(m["id"], (ts, m["usage"]))

usage = [u for ts, u in responses.values() if (not start or ts >= start) and (not end or ts < end)]
total = lambda *keys: sum(u.get(k) or 0 for u in usage for k in keys)

if first_ts:
    print("Start: " + first_ts.astimezone().strftime("%Y-%m-%dT%H:%M:%S"))
print(f"Output: {total('output_tokens'):,}")
print(f"New input: {total('input_tokens', 'cache_creation_input_tokens'):,}")
print(f"Cache reads: {total('cache_read_input_tokens'):,}")
