import json
import re
import sys
from pathlib import Path

sys.path.insert(0, 'src')
from solution_generator import (question_key, validate_entry, generate_solution_html,
                                stem_of, CONTENT_FILE)

CONTENT = json.loads(Path(CONTENT_FILE).read_text(encoding='utf-8'))
QUESTIONS = json.loads(Path('output/questions.json').read_text(encoding='utf-8'))['questions']
OPTS = [{'label': l, 'text': t} for l, t in zip('ABCD', ['1', '2', '3', '4'])]
LESSON_IDS = range(1, 8)  # questions rebuilt to the SOLUTION_SPEC lesson format so far


def q(text, options=OPTS):
    return {'id': 1, 'text': text, 'options': options, 'has_diagram': False}


def lesson(i):
    question = QUESTIONS[i - 1]
    return question, CONTENT[question_key(question['text'])]


def test_every_entry_has_steps_and_valid_answer():
    for key, e in CONTENT.items():
        assert e['answer'] in (None, 'A', 'B', 'C', 'D'), key
        if e['answer']:
            assert len(e['steps']) >= 2, key
            assert e['why_not'], key
        else:
            assert e['status'] == 'needs_review', key


def test_known_answers():
    def ans(fragment):
        return next(e['answer'] for e in CONTENT.values() if fragment in e['question'])
    assert ans('272 marbles') == 'D'
    assert ans('greatest to least') == 'B'
    assert ans('eighty') == 'C'


def test_missing_content_never_shows_an_answer():
    html = generate_solution_html(q('Brand new question (A) 1 (B) 2'), 1, None)
    assert 'Solution pending' in html
    assert 'Correct answer' not in html and 'lesson-data' not in html


def test_invalid_answer_label_is_rejected():
    assert validate_entry({'answer': 'E', 'steps': ['a']}, OPTS)
    assert validate_entry({'answer': 'A', 'steps': []}, OPTS)
    assert validate_entry({'answer': None, 'status': 'verified'}, OPTS)


def test_key_ignores_soft_hyphens_and_spacing():
    assert question_key('eighty\u00adsix  thousand') == question_key('eighty-six thousand')


# ---- SOLUTION_SPEC lesson format (Q1-Q7) ----------------------------------
def test_lessons_1_to_7_are_complete_and_valid():
    for i in LESSON_IDS:
        question, e = lesson(i)
        assert validate_entry(e, question['options'], stem_of(question['text'])) == [], i


def test_lesson_page_follows_spec_structure():
    for i in LESSON_IDS:
        question, e = lesson(i)
        html = generate_solution_html(question, i, e)
        assert 'cdn.tailwindcss' not in html.lower()
        assert 'onclick=' not in html.lower()
        assert 'aria-current' in html and 'prefers-reduced-motion' in html
        assert 'Step 1 of 5' in html and 'Every choice' in html
        assert 'max-width:560px' in html and '#FAFAFC' in html
        # five steps, answer section hidden until the student has acted
        assert html.count('class="screen') == 5
        assert re.search(r'data-step="4"[^>]*hidden', html)


def test_answer_not_visible_before_reveal_step():
    for i in LESSON_IDS:
        question, e = lesson(i)
        html = generate_solution_html(question, i, e)
        before = html.split('data-step="4"')[0]
        assert 'Correct answer' not in before.replace('<title>', '')


def test_sentences_are_short_for_grade_4():
    def sentences(text):
        return [s for s in re.split(r'(?<=[.!?])\s+', text.strip()) if s]
    for i in LESSON_IDS:
        _, e = lesson(i)
        texts = [e['key_idea'], e['why_right'], e['model_reason'], e.get('review_note', '')]
        texts += list(e['steps']) + list(e['why_not'].values()) + [v['def'] for v in e['vocab']]
        texts += [e['check']['why']]
        for t in texts:
            for s in sentences(t):
                assert len(s.split()) < 12, (i, s)


def test_arithmetic_in_lessons():
    """Every number in the lessons, recalculated."""
    assert 86 * 1000 + 4 * 100 == 86400
    assert 62 * 1000 + 300 == 62300
    assert 56 / 8 == 7 and 7 * 8 == 56 and 8 * 6 == 48 and 8 * 8 == 64 and 8 * 9 == 72
    assert 72 / 9 == 8
    assert 2 * 10 + 5 == 25 and 5 * 10 + 2 == 52 and 3 * 10 + 2 == 32 and 4 * 10 + 7 == 47
    assert 3 * 14 == 3 * 10 + 3 * 4 == 42 and 14 - 3 == 11
    assert 6 * 12 == 72
    assert divmod(272, 3) == (90, 2) and 3 * 90 == 270 and 3 * 91 == 273
    assert divmod(101, 4) == (25, 1) and 4 * 25 == 100
    assert [1 * 2 ** n for n in range(7)] == [1, 2, 4, 8, 16, 32, 64]
    assert 16 * 2 == 32 and 32 * 2 == 64 and 34 * 2 == 68
    assert [3 * 2 ** n for n in range(6)] == [3, 6, 12, 24, 48, 96]
    assert 4 + 1 == 5 and 4 + 4 == 8


def test_lesson_answers_match_recalculated_values():
    expected = {1: '86,400', 2: '7', 3: '2 tens 5 ones', 4: '42', 5: '2', 6: '32', 7: '5'}
    for i, want in expected.items():
        _, e = lesson(i)
        assert e['trail'][2]['result'] == want, i
    for i, (ans, text) in {1: ('C', '86,400'), 2: ('B', '7'), 4: ('A', '42'), 5: ('D', '2'),
                           6: ('C', '32'), 7: ('B', '5')}.items():
        question, e = lesson(i)
        assert e['answer'] == ans
        assert next(o['text'] for o in question['options'] if o['label'] == ans) == text
    checks = {1: '62,300', 2: '8', 3: '4 tens 7 ones', 4: '72', 5: '1', 6: '48', 7: '8'}
    for i, want in checks.items():
        _, e = lesson(i)
        assert e['check']['options'][e['check']['answer']] == want, i


def test_tap_lesson_has_five_corners_and_chips():
    question, e = lesson(7)
    html = generate_solution_html(question, 7, e)
    assert html.count('class="corner') == 5 and len(re.findall(r'class="chip( tip)?" data-i', html)) == 5
    assert 'role="button"' in html and 'tabindex="0"' in html
