#!/usr/bin/env python3
"""PreToolUse hook: block any change to input/ (original exam PDFs are never modified).
Exit 2 = block; the message on stderr goes back to Claude.

Bash commands are checked per simple command (split on newline ; && || |): the command's
first word must be a modifying verb and a target must be inside input/. Reading from
input/ (extraction, cp input/x output/) is allowed."""
import json
import re
import shlex
import sys

try:
    event = json.load(sys.stdin)
except Exception:
    sys.exit(0)

tool = event.get('tool_name', '')
inp = event.get('tool_input', {}) or {}
PROTECTED = re.compile(r'(^|[\\/])input[\\/]', re.I)
MODIFYING = ('rm', 'mv', 'touch', 'truncate', 'tee', 'chmod', 'del', 'Remove-Item')


def in_input(tok: str) -> bool:
    tok = tok.lstrip('>').replace('\\', '/')
    return bool(PROTECTED.search(tok) or tok.startswith('input/'))


def modifies_input(segment: str) -> bool:
    try:
        toks = shlex.split(segment, posix=True)
    except ValueError:
        toks = segment.split()
    if not toks:
        return False
    for i, t in enumerate(toks):  # redirects: `> input/x`, `>input/x`, `>> input/x`
        if t.startswith('>') and (in_input(t) or (t.strip('>') == '' and i + 1 < len(toks) and in_input(toks[i + 1]))):
            return True
    verb = toks[0]
    args = [t for t in toks[1:] if not t.startswith('-')]
    if verb in MODIFYING:
        return any(in_input(t) for t in args)
    if verb == 'sed' and any(t.startswith('-i') for t in toks[1:]):
        return any(in_input(t) for t in args)
    if verb in ('cp', 'copy'):
        return bool(args) and in_input(args[-1])
    return False


if tool in ('Write', 'Edit', 'NotebookEdit'):
    path = inp.get('file_path') or inp.get('notebook_path') or ''
    if PROTECTED.search(path.replace('\\', '/')):
        print(f"BLOCKED: '{path}' is an original input file. Input PDFs are never modified; "
              f"write to output/ instead.", file=sys.stderr)
        sys.exit(2)
elif tool == 'Bash':
    for seg in re.split(r'\n|;|&&|\|\||\|', inp.get('command', '')):
        if modifies_input(seg.strip()):
            print("BLOCKED: this command would modify input/. Input PDFs are never modified.", file=sys.stderr)
            sys.exit(2)
sys.exit(0)
