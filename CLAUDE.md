# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project: PDF Question Bank Extraction & Animation Workflow

**Purpose:** Extract exam questions from PDFs, structure them as a JSON question bank, classify by grade/subject/topic/difficulty, and generate animation instructions for interactive SVG-based explanations.

**Learning Objective:** Teach Claude Code workflows, CLI, Plan mode, subagents, skills, hooks, MCP, parallel execution, Git worktrees, headless execution, Agent SDK and plugins through incremental lab-based development.

## Architecture

```
src/
├── pdf_extractor.py           # PDF → structured data (questions, answers, diagrams)
├── question_classifier.py     # Classify questions by grade, subject, topic, difficulty (Lab 5)
├── question_validator.py      # QA against source PDFs, flag uncertain results
├── animation_generator.py     # Structured questions → SVG animation instructions
├── solution_generator.py      # Generate solution HTML page for each question
├── question_bank_connector.py # MCP server exposing question bank to agents (Lab 6)
├── refine_agent.py            # Autonomous agent for improving classifications (Lab 6)
└── utils.py                   # Common parsing, JSON schema, logging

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
python src/refine_agent.py                                                         # Lab 6: Refine with MCP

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
- **Lab 6:** MCP configuration, Agent SDK integration for autonomous refinement (done)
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

## Lab 6: MCP Configuration & Agent SDK Integration

**Concept:** Model Context Protocol (MCP) servers expose tools that autonomous agents can use via standard protocol.

**Problem:** 12 questions have "Unknown" subject; 15 questions have <0.5 confidence. Lab 5 classified them but accuracy is low. Manual refinement doesn't scale.

**Solution:** Build an MCP server that agents can query to autonomously improve classifications.

### MCP Server: question_bank_connector.py

Exposes question bank to agents via standard tools:

- `get_questions(filters)` — Fetch questions by subject/confidence range
- `get_low_confidence(threshold)` — Find questions needing improvement
- `update_classification(...)` — Refine classifications persistently
- `analyze_question(id)` — Deep analysis with suggestions
- `get_statistics()` — Overall accuracy metrics

**Key pattern:** Agent → MCP Client → question_bank_connector.py → questions.json

### Refinement Agent: refine_agent.py

Demonstrates autonomous improvement workflow:

1. **Connect to MCP server** — Access question_bank_connector
2. **Fetch low-confidence questions** — threshold < 0.4
3. **Analyze each question** — Check for keywords, multi-step indicators
4. **Propose improvements** — Enhanced subject/difficulty detection
5. **Update via MCP** — Persist changes to questions.json
6. **Report results** — Show confidence improvements

**Example run result:**
```
Before: Average confidence 0.41
After:  Average confidence 0.49
Improved: 5 questions (Q8, Q9, Q10, Q11, Q13)
  Q11: Unknown => Math (confidence 0.21 => 0.70)
```

### Configuration: .claude/settings.json

```json
{
  "enableAllProjectMcpServers": true,
  "hooks": { ... }
}
```

### Workflow (Production)

1. Agent SDK starts session
2. Loads question_bank_connector as MCP resource
3. Calls refine_agent(threshold=0.4)
4. Agent uses MCP tools to analyze and improve questions
5. Results persisted to output/questions.json
6. Can be re-run iteratively to further improve confidence

### Next: Lab 7

Headless execution and plugin architecture for fully autonomous batch refinement.
