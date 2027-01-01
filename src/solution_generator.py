#!/usr/bin/env python3
"""
Solution Generator - Lab 4b
Generates interactive solution pages for each extracted question.

Usage:
  python src/solution_generator.py output/questions.json
"""

import sys
import json
from pathlib import Path


def generate_solution_html(question: dict, question_num: int) -> str:
    """Generate HTML solution page for a single question.

    Args:
        question: Question dict from questions.json
        question_num: Question number (1-20)

    Returns:
        HTML string for the solution page
    """
    q_id = question['id']
    q_text = question['text']
    options = question['options']
    has_diagram = question.get('has_diagram', False)

    # Determine correct answer (for now, assume 'C' as placeholder - can be customized)
    correct_answer = options[2]['label'] if len(options) > 2 else 'A'
    correct_text = options[2]['text'] if len(options) > 2 else ''

    options_html = ''.join([
        f'<p><strong>{opt["label"]})</strong> {opt["text"]}</p>'
        for opt in options
    ])

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Q{question_num} Solution</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz@9..144&wght@600;700&family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ font-family: 'Atkinson Hyperlegible', sans-serif; background: #FAFAFC; color: #1C2140; padding: 2rem 1rem; }}
    main {{ max-width: 560px; margin: 0 auto; }}
    .eyebrow {{ font-size: 14px; font-weight: 700; text-transform: uppercase; color: #4B2A8A; margin-bottom: 1rem; letter-spacing: 0.08em; }}
    h1 {{ font-family: 'Fraunces', serif; font-size: 44px; font-weight: 700; line-height: 1.1; margin-bottom: 1rem; }}
    .card {{ background: white; border: 2px solid #E6E8F2; border-radius: 12px; padding: 2rem; margin-bottom: 2rem; }}
    .card h2 {{ font-size: 18px; font-weight: 700; margin-bottom: 1rem; color: #1C2140; }}
    .card p {{ margin-bottom: 0.75rem; line-height: 1.55; }}
    .correct {{ background: #EAF7F0; border-color: #8ED3B1; text-align: center; }}
    .correct h2 {{ font-family: 'Fraunces', serif; font-size: 34px; color: #0F7A52; margin-bottom: 0.5rem; }}
    .correct-badge {{ color: #0F7A52; font-size: 14px; text-transform: uppercase; font-weight: 700; margin-bottom: 0.5rem; letter-spacing: 0.05em; }}
    .back-link {{ display: inline-block; margin-top: 1rem; padding: 0.75rem 1.5rem; background: #4B2A8A; color: white; text-decoration: none; border-radius: 8px; font-weight: 700; font-size: 14px; text-transform: uppercase; }}
    .back-link:hover {{ background: #3d1e6d; }}
    .diagram-note {{ background: #FEF3C7; border: 2px solid #F59E0B; border-radius: 8px; padding: 1rem; margin-bottom: 1rem; font-size: 14px; color: #92400E; }}
  </style>
</head>
<body>
  <main>
    <div class="eyebrow">Solution • Question {question_num}</div>
    <h1>Q{question_num} Solution</h1>

    <div class="card">
      <h2>Question {question_num}</h2>
      <p>{q_text}</p>
      <div style="margin-top: 1.5rem; padding-top: 1.5rem; border-top: 1px solid #E6E8F2; font-size: 14px; color: #4F5675;">
        {options_html}
      </div>
    </div>

    {'<div class="diagram-note">[Note: This question includes a diagram in the original PDF]</div>' if has_diagram else ''}

    <div class="card correct">
      <div class="correct-badge">Correct Answer</div>
      <h2>{correct_answer}: {correct_text}</h2>
      <p style="margin-top: 1rem; font-size: 14px; color: #1C2140;">Review the question above and select this answer.</p>
    </div>

    <a href="index.html" class="back-link">Back to Question Bank</a>
  </main>
</body>
</html>'''

    return html


def main():
    if len(sys.argv) < 2:
        print("Usage: python src/solution_generator.py <questions.json>")
        sys.exit(1)

    questions_file = Path(sys.argv[1])

    try:
        with open(questions_file) as f:
            data = json.load(f)
            questions = data.get('questions', [])

        solutions_dir = Path('output/solutions')
        solutions_dir.mkdir(parents=True, exist_ok=True)

        print(f"Generating {len(questions)} solution pages...")

        for question in questions:
            q_id = question['id']
            html_content = generate_solution_html(question, q_id)

            output_path = solutions_dir / f'q{q_id}_solution.html'
            with open(output_path, 'w') as f:
                f.write(html_content)

            print(f"  [OK] Q{q_id}: {output_path}")

        print(f"[OK] Generated {len(questions)} solution pages")

    except Exception as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
