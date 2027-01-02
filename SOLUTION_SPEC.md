# Student explainer guideline

Follow this for any question a student asks, in any subject and at any grade. Default grade: 4 unless the question says otherwise. Reference builds: `piggy-bank` (word problem, bar model) and `protractor` (angle reading).

## 1. Scope

- One question per explainer. One concept per screen.
- Calm, editorial tone. No mascots, no confetti on load, no childish styling.
- The student does the work before the answer appears.
- Math must be checked by running it. Both reference builds were checked.

## 2. Lesson flow (every explainer)

1. **Question and answer.** Write both down first. Keep the answer hidden until step 6.
2. **Define the key words.** One sentence each, everyday words. Example: "A vertex is a corner where edges meet."
3. **Show the situation.** Highlight the clue phrases in the problem text as each step uses them.
4. **Show the model.** Concrete first (counters, bars, coins, a protractor), then pictorial (bar model), then abstract (equation). Keep this order.
5. **Student acts.** One interaction that produces the answer: tap, count, sort, slide, or pick. Check it before revealing.
6. **Reveal the answer.** State it with the reason in one sentence. Celebrate once, here.
7. **Wrong choices.** Show every option with the mistake it represents, named plainly.
8. **One check question.** Then stop.

## 3. Pattern library

Use these patterns. Each one is from a reference build.

- **Clue highlighting.** Problem text stays on screen. Each step lights the phrase it uses ("that money" in step 3). Colour the phrase and add a ring or underline, so the highlight does not rely on colour alone.
- **Step pills.** A 5-step nav. Each pill shows its state (done, current, upcoming) with text, and `aria-current="step"` on the current one.
- **Narrator callout.** One title plus one instruction and one reason per step. Two to three sentences total. Not a paragraph.
- **Representation switch.** Let the student swap the model (e.g. chocolate bars vs coins). The math stays the same. Use it only when the two models show the same idea.
- **Detective check.** A prediction step with traps. Each trap names the mistake it stands for ("The classic 4th-grade trap"). Correct choice gets a short "why it's right" line.
- **Sandbox.** Collapsed by default, with a visible label that says how to open it. Presets plus sliders. A "Check / Reveal" gate: the student works out the answer before it shows.
- **Equation trail.** Three cards: each cut or step as an equation, then the result. Keep it under the model.
- **Optional auto-play.** Off until the student presses play. Each step stays on screen for at least 3 seconds. Auto-play pauses at any step that needs a student choice, and it stops on any click or key press.

## 4. Interaction rules

- Arrow keys move steps, but are ignored when focus is in an input, select, textarea or slider.
- Every control has a visible focus state.
- Repeated actions do nothing. Reset clears all state and hides itself when empty.
- Replay re-runs the current step only. It does not reset the whole lesson.
- Use `addEventListener`. Do not use inline `onclick` strings.
- Keep all lesson state in one object.
- Confetti: only on completing the final step, at most once per visit, and only if reduced motion is off.

## 5. Writing rules

- Sentences under 12 words at Grade 4.
- Body text at least 16px on mobile. Never `text-xs` for explanations.
- Number the steps: "Step 2 of 5".
- Hint text says the exact next action.
- Use the wording from the spec exactly. Do not rename labels.
- Maths terms are defined where they first appear ("50% = one-half").
- Answers are text, not colour alone.

## 6. Output format

- One self-contained HTML file: inline CSS and JavaScript. No build step.
- **No Tailwind CDN.** Use hand-written CSS tokens. The preview only allows cdnjs and jsdelivr, and the reference builds break without Tailwind.
- Save as `/<topic>/<slug>/index.html`.
- Fonts: Fraunces (display), Atkinson Hyperlegible (body). Fallbacks: Georgia, system-ui.
- Palette: page `#FAFAFC`, ink `#1C2140`, muted `#4F5675`, border `#E6E8F2`, green `#0F7A52`, green-soft `#EAF7F0`, green-line `#8ED3B1`, pink `#E0467C`, lavender `#4B2A8A`, lavender-soft `#F1ECFB`.
- Contrast: white on green passes (5.4:1). Ink on pink is 4.1:1, so use ink text on pink only at 19px bold or larger.
- Layout: single column, max 560px wide, works from 360px. Diagrams scale down, never crop.
- Motion: hover lift 250ms, press 80ms, reveal rise 550ms, fill 300ms.
- **Reduced motion:** disable all transitions and animations, and jump to the final state. Both reference builds fail this. Do not repeat it.
- Accessibility: buttons are `<button>` with `aria-pressed` where they toggle. Diagram nodes are `role="button"` with `tabindex="0"` and respond to Enter and Space. Counts sit in a polite live region. Touch targets at least 44px.

## 7. Mistakes to avoid

Found in the reference builds:

- **Auto-play skips student steps.** The piggy-bank auto-play advances through step 3 without waiting for the detective choice. Pause at any student-action step.
- **Reduced motion ignored.** Both builds run the full animation and confetti regardless.
- **Confetti on every visit.** It fires on load and on each step 5 render. Fire once on completion.
- **Tiny text.** Reasons at `text-xs` are hard to read on phones. Use 16px minimum.
- **Dense callouts.** A step can carry a title, a bubble, a description, and a callout all at once. Keep one instruction and one reason per step.
- **Too many text sources.** Narration is repeated in the bubble, the description, and the callout. Show it once.
- **Colour-only cues.** Red and blue rays need labels in the legend. Keep the labels.
- **Arrow keys fire in sliders.** Ignore them when focus is in a form control.

## 8. Acceptance checklist

- [ ] Each action in step 4 works in any order, and its position number shows.
- [ ] A repeated action does nothing.
- [ ] Counter text matches the state at every step.
- [ ] Reset clears everything and hides itself when empty.
- [ ] The answer appears only after the student has acted and the lesson reaches the reveal.
- [ ] Replay runs the same steps as the student's own actions, with one caption per step.
- [ ] Auto-play pauses at every student-action step and stops on any input.
- [ ] Reduced motion disables animation and confetti.
- [ ] No Tailwind CDN. Palette matches section 6. Text contrast passes WCAG AA.
- [ ] Body text is at least 16px. Layout works at 360px.
- [ ] Keyboard reaches and activates every control. Focus is visible. Arrow keys ignore form controls.
- [ ] Choice text matches the spec exactly.
- [ ] Every number in the lesson has been recalculated in code.

## 9. Delivery

- Send the HTML file.
- Reply in three lines or fewer: what it teaches, and any spec conflicts found.
- Before building, check the source design file. If it conflicts with the written spec, follow the written spec and say so.
