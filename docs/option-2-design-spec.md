# Option 2: Tap to count (design spec and handoff)

Source: Pyramid vertices explainer, design canvas (Option 2 artboard). Content source: Detective Math Lab, Grade 4, square pyramid vertices. Answer: B, 5 vertices.

## 1. Ideation

**Problem.** Students often count only the base corners of a pyramid and miss the apex, or confuse a pyramid with a cube or a prism.

**Idea.** Make counting the interaction. The student taps each corner, and the tap order is the count. The tip is always last, so the apex can't be forgotten.

**Why this over the alternatives.**
- Option 1 (brand explainer) is static. Option 4 (full PDF) is a handout. Option 3 (one-screen card) tests recall but doesn't show the counting.
- Tap-to-count makes the student do the counting themselves, so the answer comes from their own action.

**Tone.** Calm and editorial, not childish. Serif headings, a readable body face, no mascots, no confetti.

**Palette decision.** The palette comes from Option 4 (the PDF-faithful version). Option 2's layout and type stay. The original Option 2 palette was paper, teal and coral. That has been replaced, but the design artboard still shows the old colors. See section 6.

## 2. Layout (top to bottom, single column, max width 560 px)

1. Eyebrow: "Mystery 1 · Option 2"
2. Title (display, 44 px): "Tap each corner to count it."
3. Definition line: "A vertex is a corner where edges meet."
4. Pyramid figure (SVG, 320 × 270 viewBox, max 340 px wide, centred)
   - Base: 4 corners (Base 1 to Base 4), square.
   - Apex: 1 corner (Tip), above the base.
5. Counter row: "N of 5 counted" (display, 24 px, live region). "Start over" link, shown only after the first tap.
6. Chip row: 5 chips in a 3-column grid (Base 1, Base 2, Base 3, Base 4, Tip). The last row is two chips.
7. Hint (shown until 5 are counted): "Tap all five corners. Start with the base, then count the tip last."
8. Answer card (shown at 5): "You counted" / "5 corners" / "4 on the base, plus 1 tip. The answer is B."
9. Choices: "Which answer?" with A 4, B 5, C 6, D 8 and one-line reasons.

## 3. Palette (from Option 4)

| Token | Hex | Use |
|---|---|---|
| page | #FAFAFC | Page background |
| ink | #1C2140 | Body text, outlines, unselected chip border |
| muted | #4F5675 | Definitions, hint, choice reasons |
| border | #E6E8F2 | Dividers, card borders |
| green | #0F7A52 | Counted base corners, answer card accent |
| green-soft | #EAF7F0 | Answer card background |
| green-line | #8ED3B1 | Answer card border |
| pink | #E0467C | Tip (apex) when counted |
| lavender | #4B2A8A | Title accent, section headings |
| lavender-soft | #F1ECFB | Choice letter background, unselected chip fill |

Contrast to check: ink on page, white on green #0F7A52, ink on pink #E0467C (use ink text on the pink tip, not white).

## 4. Typography

- Display: Fraunces, 600 to 700, letter-spacing -0.01em, line-height 1.1. Title 44 px, counter 24 px, answer 34 px, choices heading 26 px.
- Body: Atkinson Hyperlegible, 400 and 700, 18 px, line-height 1.55.
- Eyebrow: 14 px, uppercase, 0.08em tracking, 700, in lavender.
- Chip labels: 17 px, 700.

Fonts load from Google Fonts: Fraunces (opsz 9 to 144, wght 600 and 700) and Atkinson Hyperlegible (wght 400 and 700).

## 5. Behaviour and states

**State.** One array, `order`, holding the indices of tapped corners in tap order. Index 0 to 3 are the base, 4 is the tip.

**Tap (chip or corner).**
- If the corner is not yet in `order`, append it. Tapped corners fill and show their number (1 to 5) in tap order.
- Tapping a counted corner does nothing.
- Base corners fill teal-green. The tip fills pink.

**Start over.** Empties `order`. Shown only when `order` has at least one item.

**Counter.** "N of 5 counted", where N is `order.length`. Live region, polite.

**States by count.**
- 0: hint visible, no Start over, no answer card.
- 1 to 4: hint visible, Start over visible.
- 5: answer card visible (fade and rise in), hint hidden, Start over visible.

**Corners.** Unfilled corners: page fill, ink outline, ink number. Filled: coloured fill with white text (green) or ink text (pink).

**Suggested code shape.**
```
state: { order: number[] }           // tap order, indices 0..4
tap(i):   if (!order.includes(i)) order = [...order, i]
reset():  order = []
done   = order.length === 5
```

## 6. Design file status (to check before build)

- The Option 2 artboard on the canvas still shows the old palette (paper #FBF8F1, teal #1F6F6B, coral #E8795B). This spec uses the Option 4 palette from section 3.
- The doc edit is live. The canvas artboard has not been changed.
- Before build, confirm the palette. If the canvas should change, update it first, then build from this spec.

## 7. Motion

- Chips lift 2 px on hover with a soft shadow (250 ms).
- Chips scale to 0.96 on press (80 ms).
- Answer card rises 12 px and fades in (550 ms, ease-out).
- Corner fill transitions in 300 ms.
- Reduced motion: disable all of the above (no transitions, no animation).

## 8. Accessibility

- Every corner and chip is a button or has a keyboard-accessible equivalent. Chips are real `<button>` elements with `aria-pressed`.
- Visible focus: 3 px ink outline, 3 px offset.
- Counter is a polite live region, so screen readers hear "N of 5 counted".
- Each choice has its letter and reason as text, not colour alone.
- Touch targets: chips at least 44 px tall (current 14 px padding plus 17 px text gives about 50 px).

## 9. Copy (exact)

- Eyebrow: Mystery 1 · Option 2
- Title: Tap each corner to count it.
- Definition: A vertex is a corner where edges meet.
- Counter: N of 5 counted
- Reset: Start over
- Hint: Tap all five corners. Start with the base, then count the tip last.
- Answer eyebrow: You counted
- Answer title: 5 corners
- Answer body: 4 on the base, plus 1 tip. The answer is B.
- Choices heading: Which answer?
- A: 4. Only the base. The tip is missing.
- B: 5. 4 base corners + 1 tip.
- C: 6. That's a triangular prism, not a pyramid.
- D: 8. That's a cube.

## 10. Acceptance checklist

- [ ] Tapping the five corners in any order shows their order numbers 1 to 5.
- [ ] Tapping a counted corner has no effect.
- [ ] Counter text matches the count at every step.
- [ ] Start over clears everything and hides itself at 0.
- [ ] The answer card appears only at exactly 5.
- [ ] Palette matches section 3 and text contrast passes WCAG AA.
- [ ] Layout works from 360 px wide up; the pyramid scales down, not cropped.
- [ ] Reduced motion disables the transitions and the rise-in.
- [ ] Keyboard can reach and activate every chip; focus is visible.
- [ ] Choices text matches section 9 exactly.

## 11. Not in scope

- Option 1, Option 3 and Option 4 are not part of this handoff.
- No sound, scoring, or progress saving.
