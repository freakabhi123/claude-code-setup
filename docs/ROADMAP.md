# Roadmap: Labs 10-16

Renumbered from the pasted list (old 5-11 became 10-16). Labs 1-7 are done; 8-9 are unassigned.
Recommended order: 10, 11, 13, 12, 15, 14, 16.

| Lab | Topic | Concepts | Time | Status |
|---|---|---|---|---|
| 10 | Automated quality gates | Hooks, settings.json | 20 min | Done |
| 11 | External integration | MCP, tool discovery | 25 min | Partial |
| 12 | Batch processing | Parallel agents, context isolation | 20 min | Missing |
| 13 | Animated explainer skill | Skills, templates, agent collaboration | 35 min | Partial (Q1-Q7 done) |
| 14 | App integration | Plan mode, Git, browser verification | 25 min | Missing (needs app named) |
| 15 | Workflow automation | Headless CLI, Agent SDK | 25 min | Partial |
| 16 | Reusable toolkit | Plugins, manifests | 20 min | Missing |

## Lab 10: Automated quality gates
1. Add a PreToolUse hook that blocks Write/Edit on `input/*.pdf`.
2. Make the PostToolUse hook validate the JSON schema and exit non-zero on failure. Drop `|| true`.
3. Test: edit a PDF (must block); break `questions.json` (must flag).

## Lab 11: External integration
1. Add `.mcp.json` pointing at `src/question_bank_connector.py`.
2. Run `/mcp` and confirm the tools are listed.
3. Add a browser-testing tool (Chrome MCP) and check one lesson page with it.

## Lab 12: Batch processing
1. Put the second PDF in its own folder. Extract each PDF to its own output folder.
2. Add `src/batch_ingest.py` taking a list of PDFs.
3. Run one subagent per PDF with isolated context and its own output path.
4. Merge results and report per-PDF pass/fail.

## Lab 13: Animated explainer skill
1. Turn the Q1-Q7 lesson format into a skill template.
2. Author Q8-Q20 with subagents, one batch per topic. Diagram questions stay `needs_review`.
3. Regenerate all pages and run `pytest tests/ -v`.

## Lab 14: App integration
1. Name the app. (Blocker.)
2. Enter plan mode and read the app's structure.
3. Add a route or component that loads `questions.json` and the lesson pages.
4. Verify in the browser. Commit on a branch.

## Lab 15: Workflow automation
1. Extend `headless_runner.py` to ingest, classify and generate solutions.
2. Call it via the Agent SDK or `claude -p --output-format json`.
3. Return one JSON result with counts and failures.

## Lab 16: Reusable toolkit
1. Create `.claude-plugin/plugin.json`.
2. Move skills, hooks and MCP config into the plugin.
3. Install in a clean folder and run the full workflow.
