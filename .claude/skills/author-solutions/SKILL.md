---
name: author-solutions
description: Write verified worked solutions for extracted questions. Use after extraction whenever solution_generator.py reports missing solution content, or when output/solutions_missing.md exists.
---

# Author solution content

Solution pages must explain HOW to solve each question. Never guess an answer.

1. Read `output/solutions_missing.md` (lists each question and its `key`).
2. For each question, actually solve it, then add an entry to `data/solutions_content.json` under that key:
   - `question`: the question text
   - `answer`: option label (A-D) you verified by working it out, or `null`
   - `key_idea`: one line naming the concept
   - `steps`: 3-5 short steps a Grade 4 student can follow, ending with a check
   - `why_not`: one reason per wrong option (name the tempting mistake)
   - `status`: `verified`, or `needs_review` with a `review_note`
3. Use `needs_review` with `answer: null` when the question depends on a diagram or symbols that did not extract (view the PDF page if possible). Use `needs_review` with an answer when more than one option is defensible. Do not invent.
4. Re-run `python src/solution_generator.py output/questions.json` and confirm exit code 0.
5. Run `pytest tests/test_solution_generator.py -v`.
