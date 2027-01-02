#!/usr/bin/env python3
"""PostToolUse hook: after an edit to a JSON file under output/ or data/, check it parses
and, for questions.json, matches the question schema. Exit 2 = tell Claude to fix it."""
import json
import subprocess
import sys
from pathlib import Path

try:
    event = json.load(sys.stdin)
except Exception:
    sys.exit(0)

path = (event.get('tool_input') or {}).get('file_path', '').replace('\\', '/')
if not path.endswith('.json') or not ('/output/' in path or '/data/' in path or path.startswith(('output/', 'data/'))):
    sys.exit(0)


def fail(msg):
    print(f"INVALID JSON: {path}: {msg}", file=sys.stderr)
    sys.exit(2)


try:
    data = json.loads(Path(path).read_text(encoding='utf-8'))
except Exception as e:
    fail(f"does not parse ({e})")

if path.endswith('questions.json'):
    qs = data.get('questions') if isinstance(data, dict) else None
    if not isinstance(qs, list) or not qs:
        fail("needs a non-empty 'questions' list")
    if data.get('total_questions') != len(qs):
        fail(f"total_questions={data.get('total_questions')} but {len(qs)} questions present")
    ids = [q.get('id') for q in qs]
    if len(set(ids)) != len(ids):
        fail("duplicate question ids")
    for q in qs:
        for f in ('id', 'text', 'options'):
            if f not in q:
                fail(f"question {q.get('id')} missing '{f}'")
        labels = [o.get('label') for o in q['options']]
        if len(labels) < 2 or len(set(labels)) != len(labels):
            fail(f"question {q['id']} has bad options {labels}")
    # refresh the human review log (non-blocking)
    subprocess.run([sys.executable, 'src/question_validator.py', 'output/questions.json'],
                   capture_output=True)
sys.exit(0)
