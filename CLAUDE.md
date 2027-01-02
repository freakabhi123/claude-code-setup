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
├── solution_generator.py      # Render worked-solution HTML from data/solutions_content.json
├── question_bank_connector.py # MCP server exposing question bank to agents (Lab 6)
├── refine_agent.py            # Autonomous agent for improving classifications (Lab 6)
├── plugin_registry.py         # Plugin system and registry (Lab 7)
├── refinement_plugins.py      # Concrete plugin implementations (Lab 7)
├── headless_runner.py         # CLI entry point for headless batch execution (Lab 7)
└── utils.py                   # Common parsing, JSON schema, logging

data/
└── solutions_content.json # Verified answers + step-by-step explanations, keyed by question text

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
python src/solution_generator.py output/questions.json   # exit 2 => author missing content (see "Solution content rule")

# Individual Lab Commands
python src/pdf_extractor.py input/sample_input_grade4_math_with_diagram.pdf      # Lab 2: Extract
python src/question_validator.py output/questions.json                             # Lab 3: Validate
python src/animation_generator.py output/questions.json                            # Lab 4: Animate
python src/solution_generator.py output/questions.json                             # Lab 4b: Solutions
python src/refine_agent.py                                                         # Lab 6: Refine with MCP
python src/headless_runner.py --threshold 0.6 --max-passes 3                       # Lab 7: Headless batch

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
- **Lab 7:** Headless execution, plugin architecture for batch processing (done)
- **Labs 10-16:** planned, see `docs/ROADMAP.md` (quality gates, MCP registration, batch, explainer skill, app integration, Agent SDK, plugin)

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

## Solution content rule

Solution pages must teach how to solve the question, not just state the answer.

- Answers and explanations live in `data/solutions_content.json` (key = question text, so it works for any PDF). Each entry has `answer`, `key_idea`, `steps`, `why_not` per wrong option, and `status` (`verified` or `needs_review`).
- `solution_generator.py` never guesses. A question with no entry gets a "Solution pending" page with no answer, is listed in `output/solutions_missing.md`, and the script exits with code 2.
- **After every extraction of a new PDF:** run the generator; if it reports missing content, use the `author-solutions` skill (`.claude/skills/author-solutions/`) to solve each question, add entries, and re-run until exit code 0.
- Solve each question by working it out. If it depends on a diagram or garbled symbols that did not extract, mark `needs_review` with `answer: null` instead of guessing.
- Page design follows `docs/option-2-design-spec.md` (palette tokens, Fraunces + Atkinson Hyperlegible, 560 px column, reduced-motion, focus rings). An entry with an `interactive` block (`tap_to_count_vertices`) renders the spec's tap-to-count page; all other questions get the standard worked page in the same style.
- `pytest tests/test_solution_generator.py -v` checks entries are well formed and spot-checks known answers.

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

## Lab 7: Headless Execution & Plugin Architecture

**Concept:** Run agents without UI, load plugins dynamically, enable batch automation.

**Problem:** Lab 6 agent requires Claude Code UI; no way to schedule recurring refinement or use different strategies.

**Solution:** Build headless runner + plugin system for autonomous batch processing.

### Architecture: Three Layers

**Layer 1 - Headless Runner** (`headless_runner.py`)
- CLI entry point: `python src/headless_runner.py --threshold 0.6 --max-passes 3`
- No UI dependency
- Supports argparse for configuration
- Runs plugins in sequence
- Stops when threshold met or no improvements

**Layer 2 - Plugin Registry** (`plugin_registry.py`)
- `RefinementPlugin` base class
- `PluginRegistry` loader
- `create_default_registry()` factory
- Dynamic plugin loading at runtime

**Layer 3 - Plugins** (`refinement_plugins.py`)
- `KeywordRefiner` - Subject detection via keywords
- `ConfidenceBooster` - Improve scores for partial classifications
- `SubjectDetector` - Aggressive detection for remaining unknowns

### Plugin Interface

All plugins inherit `RefinementPlugin`:

```python
class RefinementPlugin(ABC):
    def name(self) -> str: ...
    def run(self, connector) -> Dict[str, Any]:
        return {
            'name': 'Plugin Name',
            'questions_improved': 12,
            'before': {'avg_confidence': 0.49},
            'after': {'avg_confidence': 0.66}
        }
```

### Headless Workflow

```bash
# Single pass with all plugins
python src/headless_runner.py --threshold 0.6

# Multiple passes, specific plugins
python src/headless_runner.py \
  --plugins keyword_refiner,confidence_booster \
  --threshold 0.7 \
  --max-passes 5 \
  --verbose
```

**Example output:**
```
Initial state: Avg confidence 0.49, Unknown subjects 10

[PASS 1]
  Plugin: Keyword-based Subject Detector
    Improved: 2 questions (confidence: 0.49 => 0.53)
  Plugin: Confidence Score Improver  
    Improved: 6 questions (confidence: 0.53 => 0.61)
  Plugin: Aggressive Subject Detector
    Improved: 4 questions (confidence: 0.61 => 0.66)

[SUCCESS] Threshold 0.55 reached!
Final Report:
  Overall improvement: +0.17 confidence
  Total improved: 12 questions
  Unknown subjects: 10 => 4
```

### Key Features

- **Modular plugins** - Add new strategies without changing core
- **Composable** - Run plugins in any order/combination
- **Autonomous** - No human intervention needed
- **Deterministic** - Same input → same results every run
- **Scriptable** - Easy to integrate with cron, CI/CD, schedulers
- **Observable** - Detailed pass-by-pass reporting

### Use Cases

1. **Scheduled batch jobs** - Cron runs headless_runner nightly
2. **CI/CD pipeline** - Run after PDF extraction, before deployment
3. **A/B testing plugins** - Run same data with different plugins
4. **Iterative refinement** - Multiple passes until threshold met
5. **Data processing** - Integrate into larger pipelines

### Production Deployment

```bash
# In crontab or scheduling tool:
# Run refinement every night at 2 AM
0 2 * * * cd /app && python src/headless_runner.py \
  --plugins keyword_refiner,confidence_booster,subject_detector \
  --threshold 0.8 --max-passes 5 >> /var/log/refinement.log 2>&1
```

### Lab 7 Results

Starting state:
- Avg confidence: 0.49
- Unknown subjects: 10
- Questions <0.5 confidence: 9

After headless runner (1 pass, 3 plugins):
- Avg confidence: **0.66** (+0.17 improvement)
- Unknown subjects: **4** (6 detected)
- All questions >=0.5 confidence: Threshold met

This demonstrates the full Lab 7 system working end-to-end without UI intervention.

### Summary: Full System (Labs 1-7)

```
PDF Input → Extraction (Lab 2)
         → Validation (Lab 3)
         → Classification (Lab 5)
         → Animation (Lab 4)
         → Solution Pages (Lab 4b)
         ↓
         MCP Connector (Lab 6)
         ↓
         Refine Agent (Lab 6)
         ↓
         Plugin Registry (Lab 7)
         ↓
         Headless Runner (Lab 7) ← CLI/Scheduled
         ↓
    Output: Refined Questions
```

All 7 labs complete! You now have:
- PDF extraction pipeline
- Question classification system
- Interactive solution pages
- MCP-based agent integration
- Plugin architecture
- Headless batch processing
