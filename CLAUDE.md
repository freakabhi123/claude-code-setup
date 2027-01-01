# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project: PDF Question Bank Extraction & Animation Workflow

**Purpose:** Extract exam questions from PDFs, structure them as a JSON question bank, classify by grade/subject/topic/difficulty, and generate animation instructions for interactive SVG-based explanations.

**Learning Objective:** Teach Claude Code workflows, CLI, Plan mode, subagents, skills, hooks, MCP, parallel execution, Git worktrees, headless execution, Agent SDK and plugins through incremental lab-based development.

## Architecture

```
src/
├── pdf_extractor.py      # PDF → structured data (questions, answers, diagrams)
├── question_classifier.py # Classify questions by grade, subject, topic, difficulty (Lab 5)
├── question_validator.py # QA against source PDFs, flag uncertain results
├── animation_generator.py # Structured questions → SVG animation instructions
├── solution_generator.py # Generate solution HTML page for each question
└── utils.py              # Common parsing, JSON schema, logging

input/                     # Exam PDFs (never modified)
output/
├── questions.json        # Structured question bank
├── validation_report.md  # Extraction issues flagged for review
└── solutions/            # Solution HTML with embedded SVG explainers

tests/
├── test_pdf_extractor.py
├── test_validator.py
└── test_animation_generator.py

.claude/
├── settings.json         # Permissions, hooks, MCP config
└── skills/               # Custom workflow skills
```

## Approach & Constraints

- **Lab-based:** Each feature taught incrementally; learn Claude Code concept before implementing it.
- **Simple first:** Prioritize working MVP over comprehensive feature set.
- **No silent invention:** Flag uncertain extractions; never invent missing questions or answers.
- **Non-destructive:** Input PDFs left untouched; all work in output/.
- **Teach by example:** Show configuration files, CLI syntax, and workflow patterns before code changes.

## Common Commands

```bash
# COMPLETE WORKFLOW (all labs in sequence)
python src/pdf_extractor.py input/sample_input_grade4_math_with_diagram.pdf
python src/question_validator.py output/questions.json --source input/sample_input_grade4_math_with_diagram.pdf
python src/animation_generator.py output/questions.json
python src/solution_generator.py output/questions.json

# Individual Lab Commands
python src/pdf_extractor.py input/sample_input_grade4_math_with_diagram.pdf      # Lab 2: Extract
python src/question_validator.py output/questions.json                             # Lab 3: Validate
python src/animation_generator.py output/questions.json                            # Lab 4: Animate
python src/solution_generator.py output/questions.json                             # Lab 4b: Solutions

# Run tests
pytest tests/test_pdf_extractor.py -v
pytest tests/ -v  # all tests
```

## Lab Structure

Each lab introduces one Claude Code concept + one implementation task:

- **Lab 1:** Plan mode, repository architecture, integration points (done)
- **Lab 2:** CLI, CLAUDE.md, basic PDF parsing → question extraction (done)
- **Lab 3:** Permissions, hooks, validation workflow (done)
- **Lab 4:** Skills, parallel execution, animation generation (done)
- **Lab 4b:** Solution generation for each extracted question (done)
- **Lab 5:** Git worktrees, subagent-driven refactoring, question classification (done)
- **Lab 6:** MCP configuration, Agent SDK integration
- **Lab 7:** Headless execution, plugin architecture

## JSON Question Schema (Lab 1 Design)

```json
{
  "id": "unique_question_id",
  "source_pdf": "filename",
  "page_number": 1,
  "original_text": "Question text as written in PDF",
  "grade": "4",
  "subject": "Math",
  "topic": "Fractions",
  "difficulty": "medium",
  "question_type": "multiple_choice",
  "options": [
    {"label": "A", "text": "Option A"},
    {"label": "B", "text": "Option B"}
  ],
  "correct_answer": "A",
  "has_diagram": true,
  "diagram_description": "A rectangle divided into fourths",
  "extraction_confidence": 0.95,
  "grade": "4",
  "subject": "Math",
  "topic": "Place Value",
  "difficulty": "medium",
  "classification_confidence": 0.85,
  "flags": []
}
```

## Classification Rules (Lab 5)

Each question is automatically classified by:

### Grade Detection
- Regex patterns match "grade 4", "class 4", "SOF" (School of First)
- Returns: "1", "2", "3", "4", "5", or "unknown"
- **Confidence reduction:** 0.5x if grade unknown

### Subject Detection
- Keyword-based matching (case-insensitive):
  - **Math:** number, fraction, decimal, percentage, multiplication, division, geometry, pyramid, angle, distance, time, clock
  - **English:** grammar, verb, noun, sentence, spelling, reading
  - **Science:** biology, physics, chemistry, atom, cell, energy, force
  - **Social Studies:** history, geography, culture, civics, government
- Returns: Subject name or "Unknown"
- **Confidence reduction:** 0.6x if subject unknown

### Topic Detection
- Context-specific patterns:
  - **Place Value:** place value, thousand, hundred, tens, ones, digit, standard form
  - **Fractions:** fraction, half, quarter, denominator, numerator
  - **Multiplication:** multiply, times, product, groups of
  - **Division:** divide, split, share, each
  - **Time:** clock, hour, minute, second, am/pm
  - **Geometry:** shape, pyramid, square, triangle, angle, vertex, protractor
  - **Measurement:** meter, kilometer, length, distance, height, area
  - **Data & Charts:** chart, graph, table, data, bar chart, picture graph
- Returns: Topic name or "{Subject} - General"
- **Confidence reduction:** 0.7x if general topic

### Difficulty Detection
- Complexity scoring based on language cues:
  - **Multi-step indicators:** "then", "next", "also", "finally", "after" (1 point each)
  - **Comparison/analysis:** "compare", "choose", "which", "best" (1.5 points each)
  - **Reasoning required:** "why", "how", "explain", "reason", "because" (2 points each)
- Scoring thresholds:
  - **Easy:** score < 1
  - **Medium:** score 1-2
  - **Hard:** score >= 3

### Classification Confidence
- Starts at 1.0 (100%)
- Multiply by reduction factors for each unknown/uncertain field
- Formula: `confidence = 1.0 × grade_factor × subject_factor × topic_factor`
- Range: 0.0-1.0 (0%-100%)
- **Interpretation:**
  - 0.8-1.0: High confidence (grade, subject, topic detected)
  - 0.4-0.7: Medium confidence (some fields uncertain)
  - 0.0-0.3: Low confidence (multiple unknowns, needs review)

## Key Files to Know

- `.claude/settings.json` — Hooks for auto-validation, MCP server config, permissions
- `CLAUDE.md` — This file; update as labs add commands and architecture
- `output/validation_report.md` — Human review log; flagged extraction issues
- `output/questions.json` — Extracted and classified questions
- `tests/` — Test each module after implementation; run before commits

## Next: Lab 6

MCP configuration and Agent SDK integration for autonomous refinement of classifications.
