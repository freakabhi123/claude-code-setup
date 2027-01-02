#!/usr/bin/env python3
"""
Solution Generator - Lab 4b
Generates one guided lesson page per extracted question, following
SOLUTION_SPEC.md (student explainer guideline) and the Option 2 design spec.

Lesson flow (5 steps, one concept per screen):
  1 Read    question, key words defined, clue phrases lit
  2 Picture model (concrete -> pictorial) and the equation trail; result hidden
  3 Try     the student acts: pick an answer (or tap each corner) - answer stays hidden
  4 Answer  reveal, every wrong choice with its named mistake
  5 Check   one check question, then stop

Answers and explanations come from data/solutions_content.json (keyed by
question text), never from guesses. A question with no usable entry gets a
"solution pending" page with no answer and is listed in
output/solutions_missing.md (see CLAUDE.md, "Solution content rule").

Usage:
  python src/solution_generator.py output/questions.json
  python src/solution_generator.py output/questions.json --only 1-7
Exit code 2 = some questions have no usable solution content yet.
"""

import sys
import re
import json
import html
from pathlib import Path

CONTENT_FILE = Path('data/solutions_content.json')
SOLUTIONS_DIR = Path('output/solutions')
MISSING_REPORT = Path('output/solutions_missing.md')

MODEL_TYPES = {'sum', 'bar', 'blocks', 'sequence'}
STEP_NAMES = ['Read', 'Picture', 'Try', 'Answer', 'Check']


def question_key(text: str) -> str:
    """Stable key for a question: lowercase letters and digits of its text."""
    return re.sub(r'[^a-z0-9]', '', text.lower())


def load_content() -> dict:
    if not CONTENT_FILE.exists():
        return {}
    with open(CONTENT_FILE, encoding='utf-8') as f:
        return json.load(f)


def clean(text: str) -> str:
    # A soft hyphen inside a word is a real hyphen in the printed question.
    return html.escape(text.replace('\u00ad', '-').strip())


def stem_of(text: str) -> str:
    """Question text without the inline '(A) ... (B) ...' options."""
    m = re.search(r'\s\(A\)\s', text)
    return text[:m.start()] if m else text


def validate_entry(entry: dict, options: list, stem: str = None) -> list:
    """Return a list of problems with a content entry (empty if fine)."""
    problems = []
    labels = {o['label'] for o in options}
    answer = entry.get('answer')
    if answer is None:
        if entry.get('status') != 'needs_review':
            problems.append('no answer and not marked needs_review')
        return problems
    if answer not in labels:
        problems.append(f"answer '{answer}' is not one of {sorted(labels)}")
    if not entry.get('steps'):
        problems.append('answer given but no solution steps')
    for field in ('key_idea', 'why_right', 'model_reason'):
        if not entry.get(field):
            problems.append(f"lesson field '{field}' missing")
    if not entry.get('vocab'):
        problems.append("lesson field 'vocab' missing")
    if len(entry.get('trail') or []) != 3:
        problems.append("lesson field 'trail' needs exactly 3 cards")
    elif not entry['trail'][-1].get('result'):
        problems.append("last trail card needs a 'result'")
    if (entry.get('model') or {}).get('type') not in MODEL_TYPES:
        problems.append(f"model.type must be one of {sorted(MODEL_TYPES)}")
    missing_why = sorted(labels - {answer} - set(entry.get('why_not', {})))
    if missing_why:
        problems.append(f"why_not missing for {missing_why}")
    check = entry.get('check') or {}
    if set(check.get('options', {})) != {'A', 'B', 'C', 'D'} or check.get('answer') not in check.get('options', {}):
        problems.append('check question needs options A-D and a valid answer')
    if stem is not None:
        plain = stem.replace('\u00ad', '-')
        for c in entry.get('clues', []):
            if plain.count(c['text']) != 1:
                problems.append(f"clue '{c['text']}' not found exactly once in the question")
    return problems


# ---------------------------------------------------------------- styles ---
# Tokens from SOLUTION_SPEC.md section 6 / option-2-design-spec.md section 3.
BASE_CSS = '''
:root {
  --page:#FAFAFC; --ink:#1C2140; --muted:#4F5675; --border:#E6E8F2;
  --green:#0F7A52; --green-soft:#EAF7F0; --green-line:#8ED3B1;
  --pink:#E0467C; --lavender:#4B2A8A; --lavender-soft:#F1ECFB;
}
* { margin:0; padding:0; box-sizing:border-box; }
body { font-family:'Atkinson Hyperlegible',system-ui,sans-serif; font-size:18px; line-height:1.55;
  background:var(--page); color:var(--ink); padding:2rem 1rem 3rem; }
main { max-width:560px; margin:0 auto; }
h1,h2,.display { font-family:'Fraunces',Georgia,serif; font-weight:700; letter-spacing:-0.01em; line-height:1.1; }
.eyebrow { font-size:14px; font-weight:700; text-transform:uppercase; letter-spacing:0.08em;
  color:var(--lavender); margin-bottom:0.75rem; }
h1 { font-size:44px; margin-bottom:0.75rem; }
h1.long { font-size:30px; line-height:1.25; margin-bottom:1.25rem; }
h2.section { font-size:26px; color:var(--lavender); margin:0 0 0.5rem; }
.muted { color:var(--muted); }
.note { border:2px solid var(--border); background:#fff; border-radius:12px; padding:0.9rem 1rem;
  margin-bottom:1.25rem; color:var(--muted); font-size:16px; }
.note strong { color:var(--ink); }
mark.clue { background:none; color:inherit; }
body[data-step="1"] mark.clue[data-step="1"], body[data-step="2"] mark.clue[data-step="2"],
body[data-step="3"] mark.clue[data-step="3"] {
  background:var(--lavender-soft); color:var(--lavender); font-weight:700;
  border-bottom:3px solid var(--lavender); padding:0 2px; }

/* step pills */
.pills { list-style:none; display:grid; grid-template-columns:repeat(5,1fr); gap:0.4rem; margin-bottom:0.5rem; }
.pill { width:100%; min-height:56px; padding:6px 2px; font:inherit; font-size:15px; font-weight:700; color:var(--ink);
  background:#fff; border:2px solid var(--border); border-radius:12px; cursor:pointer;
  display:flex; flex-direction:column; align-items:center; justify-content:center; line-height:1.2;
  transition:background 300ms, border-color 300ms; }
.pill .state { font-size:14px; font-weight:400; color:var(--muted); }
.pill[aria-current="step"] { background:var(--lavender-soft); border-color:var(--lavender); color:var(--lavender); }
.pill.done { border-color:var(--green-line); background:var(--green-soft); }
.pill:disabled { cursor:not-allowed; opacity:0.6; }
.counter { font-family:'Fraunces',Georgia,serif; font-weight:700; font-size:24px; margin:0.5rem 0 1rem; }

/* narrator + screens */
.screen { margin-bottom:1rem; }
.narrator { background:#fff; border:2px solid var(--border); border-radius:12px; padding:1rem 1.1rem; margin-bottom:1.25rem; }
.narrator .title { font-family:'Fraunces',Georgia,serif; font-weight:700; font-size:26px; color:var(--lavender); line-height:1.15; }
.narrator p { margin-top:0.35rem; }
.narrator .reason { color:var(--muted); }
dl.vocab { margin-bottom:1rem; }
dl.vocab dt { font-weight:700; margin-top:0.6rem; }
dl.vocab dd { color:var(--muted); }

/* models */
.model { background:#fff; border:2px solid var(--border); border-radius:12px; padding:1rem; margin-bottom:1rem; }
.model .caption { color:var(--muted); font-size:16px; margin-top:0.75rem; }
.sum-row { display:flex; flex-wrap:wrap; align-items:center; gap:0.6rem; font-weight:700; }
.chipbox { background:var(--lavender-soft); border:2px solid var(--ink); border-radius:12px; padding:0.6rem 0.9rem; }
.unknown { display:inline-block; min-width:1.6em; text-align:center; color:var(--pink); font-weight:700; }
.bar { display:flex; gap:3px; margin-top:0.4rem; }
.bar .seg { flex:1; min-height:44px; display:grid; place-items:center; background:var(--green-soft);
  border:2px solid var(--green); border-radius:6px; font-weight:700; font-size:16px; }
.bar-total { font-weight:700; border-bottom:3px solid var(--ink); padding-bottom:0.2rem; }
.bar-left { margin-top:0.5rem; display:inline-block; background:var(--lavender-soft); border:2px dashed var(--lavender);
  border-radius:8px; padding:0.3rem 0.7rem; font-weight:700; }
.blocks { display:flex; flex-wrap:wrap; align-items:flex-end; gap:1.25rem; }
.rods, .dots { display:flex; gap:0.5rem; align-items:flex-end; }
.rod { width:18px; height:90px; border:2px solid var(--green); border-radius:4px; background:
  repeating-linear-gradient(to bottom, var(--green-soft) 0 7px, var(--green-line) 7px 9px); }
.dot { width:18px; height:18px; border-radius:50%; background:var(--pink); border:2px solid var(--ink); }
.seq { display:flex; flex-wrap:wrap; align-items:center; gap:0.4rem; }
.seq .num { min-width:44px; min-height:44px; padding:0 0.5rem; display:grid; place-items:center; font-weight:700;
  background:var(--lavender-soft); border:2px solid var(--ink); border-radius:10px; }
.seq .arr { color:var(--muted); font-weight:700; font-size:16px; }
.anim { }
.trail { display:grid; gap:0.6rem; margin-bottom:1rem; }
.card { border:2px solid var(--border); border-radius:12px; background:#fff; padding:0.7rem 1rem; }
.card .lab { font-size:14px; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; color:var(--lavender); }
.card .eq { font-weight:700; }

/* choices and feedback */
ul.choices { list-style:none; }
.choice { display:flex; gap:0.9rem; align-items:flex-start; padding:0.8rem 0.9rem;
  border:2px solid var(--border); border-radius:12px; margin-bottom:0.6rem; background:#fff; }
.choice.right { border-color:var(--green-line); background:var(--green-soft); }
.letter { flex:none; width:2.2rem; height:2.2rem; border-radius:50%; background:var(--lavender-soft);
  color:var(--lavender); font-weight:700; display:grid; place-items:center; }
.choice.right .letter { background:var(--green); color:#fff; }
.choice .val { font-weight:700; }
.choice .why { color:var(--muted); font-size:16px; }
.choice .tag { color:var(--green); font-weight:700; font-size:14px; text-transform:uppercase; letter-spacing:0.05em; }
.choice .tag.trap { color:var(--pink); filter:brightness(0.75); }
button.pick { display:flex; width:100%; text-align:left; font:inherit; color:var(--ink); cursor:pointer; min-height:56px;
  align-items:center; gap:0.9rem; padding:0.6rem 0.9rem; border:2px solid var(--ink); border-radius:12px;
  background:var(--lavender-soft); margin-bottom:0.6rem;
  transition:transform 80ms, box-shadow 250ms, background 300ms; }
button.pick:hover:not(:disabled) { transform:translateY(-2px); box-shadow:0 6px 14px rgba(28,33,64,0.15); }
button.pick:active:not(:disabled) { transform:scale(0.98); }
button.pick .letter { background:#fff; }
button.pick.tried { background:#fff; border-color:var(--border); color:var(--muted); }
button.pick.right { background:var(--green); border-color:var(--green); color:#fff; }
button.pick.right .letter { background:#fff; color:var(--green); }
button.pick .mark { margin-left:auto; font-size:14px; font-weight:700; text-transform:uppercase; letter-spacing:0.05em; }
button.pick:disabled { cursor:default; }
.feedback { min-height:3.2rem; margin:0.25rem 0 0.75rem; font-weight:700; }
.feedback .ok { color:var(--green); }
.feedback .trap { color:var(--ink); }
.answer-card { background:var(--green-soft); border:2px solid var(--green-line); border-radius:12px;
  padding:1.5rem; margin:0 0 1.25rem; }
.answer-card .eyebrow { color:var(--green); margin-bottom:0.25rem; }
.answer-card .display { font-size:34px; color:var(--green); margin-bottom:0.4rem; }
details.steps { margin:0 0 1.25rem; }
details.steps summary { cursor:pointer; font-weight:700; color:var(--lavender); min-height:44px; display:flex; align-items:center; }
details.steps ol { padding-left:1.5rem; margin-top:0.4rem; }
details.steps li { margin-bottom:0.5rem; }

/* controls */
.controls { display:flex; flex-wrap:wrap; gap:0.6rem; align-items:center; margin:1.25rem 0 0.5rem; }
.btn { min-height:48px; min-width:48px; padding:0 1.1rem; font:inherit; font-weight:700; color:var(--ink); background:#fff;
  border:2px solid var(--ink); border-radius:12px; cursor:pointer; transition:transform 80ms, box-shadow 250ms; }
.btn.primary { background:var(--green); border-color:var(--green); color:#fff; }
.btn:hover:not(:disabled) { transform:translateY(-2px); box-shadow:0 6px 14px rgba(28,33,64,0.15); }
.btn:active:not(:disabled) { transform:scale(0.96); }
.btn:disabled { opacity:0.45; cursor:not-allowed; }
.linkbtn { background:none; border:0; color:var(--lavender); font:inherit; font-weight:700; text-decoration:underline;
  cursor:pointer; min-height:44px; padding:0 0.5rem; }
.hint { color:var(--muted); min-height:1.6rem; }
.back-link { display:inline-block; margin-top:1.5rem; color:var(--lavender); font-weight:700; }
a:focus-visible, button:focus-visible, [role=button]:focus-visible, summary:focus-visible { outline:3px solid var(--ink); outline-offset:3px; }
[hidden] { display:none !important; }
@keyframes rise { from { opacity:0; transform:translateY(12px); } to { opacity:1; transform:none; } }
.screen.replay .anim { animation:rise 550ms ease-out both; animation-delay:calc(var(--i, 0) * 120ms); }
.answer-card { animation:rise 550ms ease-out both; }
.fall { position:fixed; top:-12px; width:10px; height:14px; z-index:9; pointer-events:none;
  animation:fall 1600ms ease-in forwards; }
@keyframes fall { to { transform:translateY(105vh) rotate(540deg); opacity:0.9; } }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation:none !important; transition:none !important; }
  .fall { display:none !important; }
}
@media (max-width:420px) { h1 { font-size:34px; } .pill { font-size:14px; } }
'''

TAP_CSS = '''
.tap-fig { display:block; margin:1rem auto; width:100%; max-width:340px; height:auto; }
.edge { stroke:var(--ink); stroke-width:2; fill:none; }
.edge.hidden-edge { stroke-dasharray:6 5; }
.corner { cursor:pointer; }
.corner circle { fill:var(--page); stroke:var(--ink); stroke-width:3; transition:fill 300ms; }
.corner text { font-family:'Atkinson Hyperlegible',system-ui,sans-serif; font-weight:700; font-size:18px;
  fill:var(--ink); text-anchor:middle; dominant-baseline:central; pointer-events:none; }
.corner.on circle { fill:var(--green); stroke:var(--green); }
.corner.on text { fill:#fff; }
.corner.tip.on circle { fill:var(--pink); stroke:var(--pink); }
.corner.tip.on text { fill:var(--ink); }
.corner:focus-visible circle { stroke-width:5; }
.counter-row { display:flex; align-items:baseline; justify-content:space-between; gap:1rem; min-height:2.2rem; }
.tap-count { font-family:'Fraunces',Georgia,serif; font-weight:700; font-size:24px; }
.chips { display:grid; grid-template-columns:repeat(3,1fr); gap:0.6rem; margin:0.75rem 0 1rem; }
.chip { min-height:50px; padding:14px 8px; font:inherit; font-size:17px; font-weight:700; color:var(--ink);
  background:var(--lavender-soft); border:2px solid var(--ink); border-radius:12px; cursor:pointer;
  transition:transform 80ms, box-shadow 250ms, background 300ms; }
.chip:hover { transform:translateY(-2px); box-shadow:0 6px 14px rgba(28,33,64,0.15); }
.chip:active { transform:scale(0.96); }
.chip[aria-pressed=true] { background:var(--green); border-color:var(--green); color:#fff; }
.chip.tip[aria-pressed=true] { background:var(--pink); border-color:var(--pink); color:var(--ink); font-size:19px; }
@media (prefers-reduced-motion: reduce) { .chip:hover, .chip:active { transform:none; box-shadow:none; } }
'''

# One state object. Arrow keys ignore form controls. Reduced motion skips confetti.
LESSON_JS = r'''
(function () {
  var data = JSON.parse(document.getElementById('lesson-data').textContent);
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var state = { step: 1, solved: false, tried: {}, order: [], checkTried: {}, checkDone: false,
                confettiDone: false, playing: false, timer: null };
  var $ = function (s) { return document.querySelector(s); };
  var $$ = function (s) { return Array.prototype.slice.call(document.querySelectorAll(s)); };
  var screens = $$('.screen'), pills = $$('.pill');
  var back = $('#back'), next = $('#next'), play = $('#play'), replay = $('#replay'), reset = $('#reset');
  var hint = $('#hint'), counter = $('#step-counter');
  var TOTAL = 5;

  function maxStep() { return state.solved ? TOTAL : 3; }
  function dirty() {
    return state.step > 1 || state.solved || state.order.length > 0 ||
      Object.keys(state.tried).length > 0 || Object.keys(state.checkTried).length > 0;
  }

  function render() {
    document.body.setAttribute('data-step', String(state.step));
    screens.forEach(function (s) { s.hidden = Number(s.dataset.step) !== state.step; });
    pills.forEach(function (p) {
      var n = Number(p.dataset.step);
      var st = n < state.step ? 'done' : (n === state.step ? 'current' : 'next');
      p.classList.toggle('done', st === 'done');
      if (st === 'current') { p.setAttribute('aria-current', 'step'); } else { p.removeAttribute('aria-current'); }
      p.disabled = n > maxStep();
      p.querySelector('.state').textContent = st === 'done' ? 'done' : (st === 'current' ? 'now' : 'next');
    });
    counter.textContent = 'Step ' + state.step + ' of ' + TOTAL;
    back.disabled = state.step === 1;
    next.disabled = state.step >= maxStep();
    play.hidden = state.step >= 3;
    play.setAttribute('aria-pressed', state.playing ? 'true' : 'false');
    play.textContent = state.playing ? 'Stop' : 'Play';
    reset.hidden = !dirty();
    if (state.step === 3 && !state.solved) {
      hint.textContent = data.mode === 'tap' ? 'Tap all five corners to go on.' : 'Pick an answer to go on.';
    } else if (state.step === TOTAL) {
      hint.textContent = state.checkDone ? 'That is the end of this lesson.' : 'Pick an answer to finish.';
    } else if (state.step === 3) {
      hint.textContent = 'Press Next to see the answer.';
    } else {
      hint.textContent = '';
    }
    $$('.unknown').forEach(function (u) { u.textContent = state.solved ? u.dataset.result : '?'; });
    renderPick('#pick', state.tried, data.answer, data.whyNot, state.solved, '#pick-feedback');
    renderPick('#check', state.checkTried, data.check.answer, null, state.checkDone, '#check-feedback');
    if (data.mode === 'tap') { renderTap(); }
  }

  function renderPick(sel, tried, answer, whyNot, done, fbSel) {
    var box = $(sel);
    if (!box) { return; }
    var fb = $(fbSel);
    $$(sel + ' button.pick').forEach(function (b) {
      var l = b.dataset.label, t = !!tried[l];
      b.classList.toggle('tried', t && l !== answer);
      b.classList.toggle('right', t && l === answer);
      b.disabled = t || done;
      b.setAttribute('aria-pressed', t ? 'true' : 'false');
      b.querySelector('.mark').textContent = t ? (l === answer ? 'Right' : 'Not this') : '';
    });
    fb.textContent = '';
    if (tried.__last) {
      var l = tried.__last, span = document.createElement('span');
      if (l === answer) {
        span.className = 'ok';
        span.textContent = 'Yes, ' + l + ' is right. ' + (whyNot ? 'Press Next to see why.' : data.check.why);
      } else {
        span.className = 'trap';
        span.textContent = 'Not ' + l + '. ' + (whyNot ? whyNot[l] : 'Try again.');
      }
      fb.appendChild(span);
    }
  }

  function renderTap() {
    var corners = $$('.corner'), chips = $$('.chip');
    corners.forEach(function (c) {
      var i = Number(c.dataset.i), pos = state.order.indexOf(i);
      c.classList.toggle('on', pos > -1);
      c.setAttribute('aria-pressed', pos > -1 ? 'true' : 'false');
      c.querySelector('text').textContent = pos > -1 ? String(pos + 1) : '';
    });
    chips.forEach(function (c) {
      var i = Number(c.dataset.i), pos = state.order.indexOf(i);
      c.setAttribute('aria-pressed', pos > -1 ? 'true' : 'false');
      c.textContent = (pos > -1 ? (pos + 1) + ' \u00b7 ' : '') + c.dataset.label;
    });
    $('#tap-count').textContent = state.order.length + ' of 5 counted';
    $('#tap-start-over').hidden = state.order.length === 0;
    $('#tap-hint').hidden = state.solved;
    $('#tap-answer').hidden = !state.solved;
  }

  function go(n) {
    n = Math.max(1, Math.min(n, maxStep()));
    if (n === state.step) { return; }
    state.step = n;
    render();
    replayStep();
  }
  function replayStep() {
    var s = $('.screen[data-step="' + state.step + '"]');
    s.classList.remove('replay');
    void s.offsetWidth;
    s.classList.add('replay');
  }
  function pick(label) {
    if (state.tried[label] || state.solved) { return; }
    state.tried[label] = true; state.tried.__last = label;
    if (label === data.answer) { state.solved = true; }
    render();
  }
  function checkPick(label) {
    if (state.checkTried[label] || state.checkDone) { return; }
    state.checkTried[label] = true; state.checkTried.__last = label;
    if (label === data.check.answer) { state.checkDone = true; confetti(); }
    render();
  }
  function tap(i) {
    if (state.order.indexOf(i) !== -1) { return; }
    state.order = state.order.concat(i);
    if (state.order.length === 5) { state.solved = true; }
    render();
  }
  function confetti() {
    if (reduce || state.confettiDone) { return; }
    state.confettiDone = true;
    var colours = ['#0F7A52', '#E0467C', '#4B2A8A', '#8ED3B1'];
    for (var i = 0; i < 28; i++) {
      var s = document.createElement('span');
      s.className = 'fall'; s.setAttribute('aria-hidden', 'true');
      s.style.left = (Math.random() * 100) + 'vw';
      s.style.background = colours[i % colours.length];
      s.style.animationDelay = (Math.random() * 400) + 'ms';
      document.body.appendChild(s);
      (function (el) { setTimeout(function () { el.remove(); }, 2400); })(s);
    }
  }

  function stopPlay() { state.playing = false; clearTimeout(state.timer); state.timer = null; render(); }
  function advance() {
    if (!state.playing) { return; }
    state.step += 1; render(); replayStep();
    if (state.step >= 3) { state.playing = false; render(); hint.textContent = 'Paused. Your turn now.'; return; }
    state.timer = setTimeout(advance, 3500);
  }
  function startPlay() {
    state.playing = true; render();
    state.timer = setTimeout(advance, 3500);
  }

  $$('#pick button.pick').forEach(function (b) { b.addEventListener('click', function () { pick(b.dataset.label); }); });
  $$('#check button.pick').forEach(function (b) { b.addEventListener('click', function () { checkPick(b.dataset.label); }); });
  $$('.corner').forEach(function (c) {
    c.addEventListener('click', function () { tap(Number(c.dataset.i)); });
    c.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); tap(Number(c.dataset.i)); }
    });
  });
  $$('.chip').forEach(function (c) { c.addEventListener('click', function () { tap(Number(c.dataset.i)); }); });
  var startOver = $('#tap-start-over');
  if (startOver) { startOver.addEventListener('click', function () { state.order = []; state.solved = false; render(); }); }
  pills.forEach(function (p) { p.addEventListener('click', function () { go(Number(p.dataset.step)); }); });
  back.addEventListener('click', function () { go(state.step - 1); });
  next.addEventListener('click', function () { go(state.step + 1); });
  replay.addEventListener('click', replayStep);
  play.addEventListener('click', function () { if (state.playing) { stopPlay(); } else { startPlay(); } });
  reset.addEventListener('click', function () {
    clearTimeout(state.timer);
    state = { step: 1, solved: false, tried: {}, order: [], checkTried: {}, checkDone: false,
              confettiDone: state.confettiDone, playing: false, timer: null };
    render(); replayStep();
  });
  document.addEventListener('click', function (e) { if (state.playing && e.target !== play) { stopPlay(); } });
  document.addEventListener('keydown', function (e) {
    if (state.playing) { stopPlay(); }
    var t = e.target, tag = t && t.tagName ? t.tagName.toLowerCase() : '';
    if (tag === 'input' || tag === 'select' || tag === 'textarea' || (t && t.getAttribute && t.getAttribute('role') === 'slider')) { return; }
    if (e.altKey || e.ctrlKey || e.metaKey) { return; }
    if (e.key === 'ArrowRight') { go(state.step + 1); }
    if (e.key === 'ArrowLeft') { go(state.step - 1); }
  });
  render();
})();
'''

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700'
         '&family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">')


def page(num: int, body: str, extra_css: str = '', script: str = '', data: dict = None) -> str:
    data_tag = ''
    if data is not None:
        payload = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
        data_tag = f'<script type="application/json" id="lesson-data">{payload}</script>'
    script_tag = f'<script>{script}</script>' if script else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Q{num} Solution</title>
  {FONTS}
  <style>{BASE_CSS}{extra_css}</style>
</head>
<body data-step="1">
  <main>
{body}
    <a href="index.html" class="back-link">Back to Question Bank</a>
  </main>
  {data_tag}
  {script_tag}
</body>
</html>'''


# ------------------------------------------------------------ components ---
def unknown(text: str, result: str) -> str:
    """Escape a label; its single '?' becomes a placeholder revealed after the student acts."""
    parts = clean(text).split('?')
    if len(parts) == 1:
        return parts[0]
    span = f'<span class="unknown" data-result="{clean(result)}">?</span>'
    return span.join(parts)


def stem_html(stem: str, clues: list) -> str:
    """Stem with clue phrases wrapped in <mark data-step=n>. Phrases never overlap."""
    plain = stem.replace('\u00ad', '-').strip()
    spots = sorted(((plain.index(c['text']), c) for c in clues), key=lambda x: x[0])
    out, pos = [], 0
    for start, c in spots:
        if start < pos:
            continue
        out.append(html.escape(plain[pos:start]))
        out.append(f'<mark class="clue" data-step="{int(c["step"])}">{html.escape(c["text"])}</mark>')
        pos = start + len(c['text'])
    out.append(html.escape(plain[pos:]))
    return ''.join(out)


def model_html(model: dict) -> str:
    kind, res = model['type'], model.get('result', '')
    cap = f'<p class="caption">{clean(model["caption"])}</p>' if model.get('caption') else ''
    if kind == 'sum':
        chips = ' <span aria-hidden="true">+</span> '.join(
            f'<span class="chipbox anim" style="--i:{i}">{clean(p)}</span>' for i, p in enumerate(model['parts']))
        inner = f'<div class="sum-row" role="group" aria-label="Parts to add">{chips} <span aria-hidden="true">=</span> ' \
                f'<span class="unknown" data-result="{clean(res)}">?</span></div>'
    elif kind == 'bar':
        segs = ''.join(f'<div class="seg anim" style="--i:{min(i, 8)}">{unknown(model["seg_label"], res)}</div>'
                       for i in range(model['segments']))
        left = (f'<div class="bar-left">{unknown(model["leftover_label"], res)}</div>'
                if model.get('leftover_label') else '')
        inner = (f'<div class="bar-total">{unknown(model["total_label"], res)}</div>'
                 f'<div class="bar" role="img" aria-label="Bar split into {model["segments"]} equal parts">{segs}</div>{left}')
    elif kind == 'blocks':
        rods = ''.join(f'<span class="rod anim" style="--i:{i}"></span>' for i in range(model['tens']))
        dots = ''.join(f'<span class="dot anim" style="--i:{i}"></span>' for i in range(model['ones']))
        inner = (f'<div class="blocks" role="img" aria-label="{model["tens"]} tens rods and {model["ones"]} ones dots">'
                 f'<div class="rods">{rods}</div><div class="dots">{dots}</div></div>')
    else:  # sequence
        cells = []
        for i, item in enumerate(model['items']):
            cells.append(f'<span class="num anim" style="--i:{i}">{unknown(item, res)}</span>')
            if i < model.get('arrows_after', 0):
                cells.append(f'<span class="arr" aria-label="rule: {clean(model["arrow"])}">{clean(model["arrow"])}</span>')
        inner = f'<div class="seq">{"".join(cells)}</div>'
    return f'<div class="model">{inner}{cap}</div>'


def narrator(step: int, title: str, instruction: str, reason: str) -> str:
    return (f'<div class="narrator"><div class="title">Step {step} of 5 · {clean(title)}</div>'
            f'<p>{clean(instruction)}</p><p class="reason">{clean(reason)}</p></div>')


def pick_buttons(container_id: str, options: list) -> str:
    rows = ''.join(
        f'<button type="button" class="pick" data-label="{clean(o["label"])}" aria-pressed="false">'
        f'<span class="letter">{clean(o["label"])}</span><span class="val">{clean(o["text"])}</span>'
        f'<span class="mark"></span></button>' for o in options)
    return f'<div id="{container_id}">{rows}</div>'


def reveal_choices(options: list, entry: dict) -> str:
    """Every option with the mistake it stands for; the right one is marked in text."""
    answer = entry['answer']
    rows = []
    for o in options:
        right = o['label'] == answer
        tag = ('<div class="tag">Correct answer</div>' if right else '<div class="tag trap">Common mistake</div>')
        reason = entry['why_right'] if right else entry['why_not'][o['label']]
        rows.append(
            f'<li class="choice{" right" if right else ""}"><span class="letter">{clean(o["label"])}</span>'
            f'<div>{tag}<div class="val">{clean(o["text"])}</div><div class="why">{clean(reason)}</div></div></li>')
    return f'<ul class="choices">{"".join(rows)}</ul>'


def tap_figure(ia: dict) -> str:
    # corner index: 0-3 base, 4 tip. Labels and positions from the spec/PDF drawing.
    pts = [(45, 225, 'Base 1'), (205, 225, 'Base 2'), (285, 175, 'Base 3'), (125, 175, 'Base 4'), (135, 40, 'Tip')]
    e = lambda a, b, cls='': (f'<line class="edge {cls}" x1="{pts[a][0]}" y1="{pts[a][1]}" '
                              f'x2="{pts[b][0]}" y2="{pts[b][1]}"/>')
    edges = ''.join([e(0, 1), e(1, 2), e(3, 2, 'hidden-edge'), e(0, 3, 'hidden-edge'),
                     e(4, 0), e(4, 1), e(4, 2), e(4, 3, 'hidden-edge')])
    corner_g = ''.join(
        f'<g class="corner{" tip" if i == 4 else ""}" data-i="{i}" role="button" tabindex="0" aria-pressed="false" '
        f'aria-label="{label} corner"><circle cx="{x}" cy="{y}" r="22"/><text x="{x}" y="{y}"></text></g>'
        for i, (x, y, label) in enumerate(pts))
    chips = ''.join(
        f'<button type="button" class="chip{" tip" if i == 4 else ""}" data-i="{i}" data-label="{label}" '
        f'aria-pressed="false">{label}</button>' for i, (_, _, label) in enumerate(pts))
    return f'''<p class="muted">{clean(ia['eyebrow'])}</p>
      <h2 class="section">{clean(ia['title'])}</h2>
      <p class="muted">{clean(ia['definition'])}</p>
      <svg class="tap-fig" viewBox="0 0 320 270" role="group" aria-label="A square pyramid with five corners to tap">{edges}{corner_g}</svg>
      <div class="counter-row">
        <div class="tap-count" id="tap-count" aria-live="polite">0 of 5 counted</div>
        <button type="button" class="linkbtn" id="tap-start-over" hidden>Start over</button>
      </div>
      <div class="chips">{chips}</div>
      <p class="hint" id="tap-hint">{clean(ia['hint'])}</p>
      <section class="answer-card" id="tap-answer" hidden>
        <div class="eyebrow">{clean(ia['answer_eyebrow'])}</div>
        <div class="display">{clean(ia['answer_title'])}</div>
        <p>{clean(ia['answer_body'])}</p>
      </section>'''


# ----------------------------------------------------------------- pages ---
def pending_page(question: dict, num: int, entry: dict = None, problems: list = None) -> str:
    """No verified lesson: show the question and choices, never an answer."""
    stem = clean(stem_of(question['text']))
    parts = [f'    <div class="eyebrow">Question {num}</div>', f'    <h1 class="long">{stem}</h1>']
    if question.get('has_diagram'):
        parts.append('    <p class="note">This question uses a diagram from the original PDF.</p>')
    if entry and entry.get('status') == 'needs_review':
        parts.append(f'    <p class="note"><strong>Needs review:</strong> {clean(entry.get("review_note", "Answer not confirmed."))}</p>')
    if problems:
        parts.append(f'    <p class="note"><strong>Lesson not ready.</strong> {clean("; ".join(problems))}</p>')
    else:
        parts.append('    <p class="note"><strong>Solution pending.</strong> No verified solution has been written for this question yet, so no answer is shown.</p>')
    rows = ''.join(f'<li class="choice"><span class="letter">{clean(o["label"])}</span>'
                   f'<div><div class="val">{clean(o["text"])}</div></div></li>' for o in question['options'])
    parts.append(f'    <h2 class="section">The choices</h2><ul class="choices">{rows}</ul>')
    return page(num, '\n'.join(parts))


def generate_solution_html(question: dict, question_num: int, entry: dict = None) -> str:
    """Build the lesson page; `entry` is the authored content (None if missing)."""
    options = question['options']
    if not entry or entry.get('answer') is None:
        return pending_page(question, question_num, entry)
    problems = validate_entry(entry, options, stem_of(question['text']))
    if problems:
        return pending_page(question, question_num, entry, problems)

    tap = entry.get('interactive', {}).get('type') == 'tap_to_count_vertices'
    stem = stem_of(question['text'])
    check = entry['check']
    check_opts = [{'label': k, 'text': v} for k, v in sorted(check['options'].items())]

    review = ''
    if entry.get('status') == 'needs_review':
        review = f'    <p class="note"><strong>Needs review:</strong> {clean(entry.get("review_note", "Answer not confirmed."))}</p>\n'
    diagram = ('    <p class="note">This question uses a diagram from the original PDF.</p>\n'
               if question.get('has_diagram') and not tap else '')

    vocab = ''.join(f'<dt>{clean(v["term"])}</dt><dd>{clean(v["def"])}</dd>' for v in entry['vocab'])
    trail = ''.join(
        f'<div class="card anim" style="--i:{i}"><div class="lab">{clean(c["label"])}</div>'
        f'<div class="eq">{clean(c["eq"])}'
        + (f' <span class="unknown" data-result="{clean(c["result"])}">?</span>' if i == 2 else '')
        + '</div></div>' for i, c in enumerate(entry['trail']))
    steps_li = ''.join(f'<li>{clean(s)}</li>' for s in entry['steps'])
    text_of = lambda label: next(o['text'] for o in options if o['label'] == label)

    if tap:
        act_title, act_instr, act_reason = 'Your turn', 'Tap each corner once.', 'The order you tap is the count.'
        act_body = tap_figure(entry['interactive'])
    else:
        act_title, act_instr, act_reason = 'Your turn', 'Pick the answer you think is right.', 'A wrong pick shows you the trap.'
        act_body = (pick_buttons('pick', options) + '<div class="feedback" id="pick-feedback" aria-live="polite"></div>')

    body = f'''    <div class="eyebrow">Question {question_num} · Grade 4</div>
    <h1 class="long">{stem_html(stem, entry.get('clues', []))}</h1>
{diagram}{review}    <nav aria-label="Lesson steps"><ol class="pills">{''.join(
        f'<li><button type="button" class="pill" data-step="{i + 1}">{i + 1} {n}<span class="state">next</span></button></li>'
        for i, n in enumerate(STEP_NAMES))}</ol></nav>
    <div class="counter" id="step-counter" aria-live="polite">Step 1 of 5</div>

    <section class="screen replay" data-step="1" aria-label="Step 1: Read">
      {narrator(1, 'Read it', 'Find what the question asks.', entry['key_idea'])}
      <h2 class="section">Key words</h2>
      <dl class="vocab">{vocab}</dl>
    </section>

    <section class="screen" data-step="2" aria-label="Step 2: Picture" hidden>
      {narrator(2, 'Picture it', 'Look at the picture. Then read the equations.', entry['model_reason'])}
      {model_html(entry['model'])}
      <div class="trail">{trail}</div>
    </section>

    <section class="screen" data-step="3" aria-label="Step 3: Try" hidden>
      {narrator(3, act_title, act_instr, act_reason)}
      {act_body}
    </section>

    <section class="screen" data-step="4" aria-label="Step 4: Answer" hidden>
      {narrator(4, 'The answer', 'Here is the answer and why.', entry['why_right'])}
      <section class="answer-card"><div class="eyebrow">Correct answer</div>
        <div class="display">{clean(entry['answer'])}: {clean(text_of(entry['answer']))}</div></section>
      <details class="steps"><summary>See every step</summary><ol>{steps_li}</ol></details>
      <h2 class="section">Every choice</h2>
      {reveal_choices(options, entry)}
    </section>

    <section class="screen" data-step="5" aria-label="Step 5: Check" hidden>
      {narrator(5, 'Check', 'Try one more. Use the same idea.', 'Then you are done.')}
      <p><strong>{clean(check['question'])}</strong></p>
      {pick_buttons('check', check_opts)}
      <div class="feedback" id="check-feedback" aria-live="polite"></div>
    </section>

    <div class="controls">
      <button type="button" class="btn" id="back">Back</button>
      <button type="button" class="btn primary" id="next">Next</button>
      <button type="button" class="btn" id="play" aria-pressed="false">Play</button>
      <button type="button" class="linkbtn" id="replay">Replay this step</button>
      <button type="button" class="linkbtn" id="reset" hidden>Reset</button>
    </div>
    <p class="hint" id="hint" aria-live="polite"></p>'''

    data = {'mode': 'tap' if tap else 'pick', 'answer': entry['answer'], 'whyNot': entry['why_not'],
            'check': {'answer': check['answer'], 'why': check.get('why', '')}}
    return page(question_num, body, TAP_CSS if tap else '', LESSON_JS, data)


def parse_only(spec: str) -> set:
    """'1-7' or '3,5,8-9' -> set of ids."""
    ids = set()
    for part in spec.split(','):
        lo, _, hi = part.strip().partition('-')
        ids.update(range(int(lo), int(hi or lo) + 1))
    return ids


def main():
    args = sys.argv[1:]
    only = None
    if '--only' in args:
        i = args.index('--only')
        only = parse_only(args[i + 1])
        del args[i:i + 2]
    if not args:
        print("Usage: python src/solution_generator.py <questions.json> [--only 1-7]")
        sys.exit(1)

    try:
        with open(Path(args[0]), encoding='utf-8') as f:
            questions = json.load(f).get('questions', [])
        if only is not None:
            questions = [q for q in questions if int(q['id']) in only]
        content = load_content()
        SOLUTIONS_DIR.mkdir(parents=True, exist_ok=True)

        print(f"Generating {len(questions)} solution pages...")
        missing, review, invalid = [], [], []

        for question in questions:
            q_id = question['id']
            entry = content.get(question_key(question['text']))
            if entry:
                problems = validate_entry(entry, question['options'], stem_of(question['text']))
                if problems:
                    invalid.append((q_id, problems))
                elif entry.get('status') == 'needs_review':
                    review.append(q_id)
            else:
                missing.append(question)

            out = SOLUTIONS_DIR / f'q{q_id}_solution.html'
            out.write_text(generate_solution_html(question, q_id, entry), encoding='utf-8')
            ready = bool(entry and entry.get('answer') and not any(i == q_id for i, _ in invalid))
            print(f"  [{'OK' if ready else 'PENDING'}] Q{q_id}: {out}")

        if review:
            print(f"[WARNING] Needs human review: {', '.join('Q%s' % i for i in review)}")
        for q_id, problems in invalid:
            print(f"[ERROR] Q{q_id} content invalid: {'; '.join(problems)}")

        invalid_ids = {i for i, _ in invalid}
        to_author = missing + [q for q in questions if q['id'] in invalid_ids]
        if to_author:
            lines = ['# Solutions missing content', '',
                     'Add or fix an entry for each question below in data/solutions_content.json',
                     '(see CLAUDE.md, "Solution content rule"), then re-run solution_generator.py.', '']
            for q in to_author:
                lines += [f"## Q{q['id']}", f"key: `{question_key(q['text'])}`", '', q['text'], '']
            MISSING_REPORT.write_text('\n'.join(lines), encoding='utf-8')
            print(f"[MISSING] {len(to_author)} question(s) have no usable solution content. "
                  f"Pages show 'pending'. See {MISSING_REPORT}")
            sys.exit(2)

        MISSING_REPORT.unlink(missing_ok=True)
        print(f"[OK] Generated {len(questions)} solution pages with guided lessons")

    except Exception as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
