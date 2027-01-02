import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HOOKS = Path('.claude/hooks')


def run(script, event):
    r = subprocess.run([sys.executable, str(HOOKS / script)], input=json.dumps(event),
                       capture_output=True, text=True)
    return r.returncode


def bash(cmd):
    return {'tool_name': 'Bash', 'tool_input': {'command': cmd}}


def files(tool, path):
    return {'tool_name': tool, 'tool_input': {'file_path': path}}


def test_blocks_editing_input_pdf():
    assert run('protect_input.py', files('Edit', 'C:\\p\\input\\a.pdf')) == 2
    assert run('protect_input.py', files('Write', '/home/p/input/a.pdf')) == 2


def test_allows_output_writes():
    assert run('protect_input.py', files('Write', 'C:\\p\\output\\a.json')) == 0


def test_blocks_shell_writes_to_input():
    for cmd in ['rm input/a.pdf', 'rm -f ./input/a.pdf', 'echo x > input/a.pdf',
                'sed -i s/a/b/ input/a.txt', 'cp x.pdf input/', 'ls && mv input/a.pdf /tmp']:
        assert run('protect_input.py', bash(cmd)) == 2, cmd


def test_allows_reading_input():
    for cmd in ['python src/pdf_extractor.py input/a.pdf', 'cp input/a.pdf output/',
                "cat > plan.md <<'E'\nblocks rm, mv on input/ files\nE"]:
        assert run('protect_input.py', bash(cmd)) == 0, cmd


def test_validate_json_real_question_bank_passes():
    assert run('validate_json.py', files('Edit', os.path.abspath('output/questions.json'))) == 0


def test_validate_json_rejects_bad_files():
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / 'output'
        out.mkdir()
        target = out / 'questions.json'
        good = json.loads(Path('output/questions.json').read_text(encoding='utf-8'))
        target.write_text(json.dumps(dict(good, total_questions=3)), encoding='utf-8')
        assert run('validate_json.py', files('Edit', str(target))) == 2
        target.write_text('{oops', encoding='utf-8')
        assert run('validate_json.py', files('Edit', str(target))) == 2


def test_validate_json_ignores_other_files():
    assert run('validate_json.py', files('Edit', os.path.abspath('CLAUDE.md'))) == 0
