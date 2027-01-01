#!/usr/bin/env python3
"""
Animation Generator - Lab 4
Converts questions to SVG animation instructions.

Usage:
  python src/animation_generator.py output/questions.json
"""

import sys
import json
from pathlib import Path


def generate_animation_instructions(questions: list) -> dict:
    """Convert questions to animation instructions."""
    animations = []

    for q in questions:
        animation = {
            'question_id': q['id'],
            'type': 'multiple_choice_reveal',
            'steps': [
                {
                    'action': 'show_question',
                    'content': q['text'],
                    'duration_ms': 1000,
                },
                {
                    'action': 'reveal_options',
                    'options': [
                        {'label': opt['label'], 'text': opt['text']}
                        for opt in q.get('options', [])
                    ],
                    'duration_ms': 500,
                },
                {
                    'action': 'pause',
                    'duration_ms': 2000,
                    'text': 'Choose your answer',
                },
            ],
            'has_diagram': q.get('has_diagram', False),
            'diagram_hint': 'pyramid' if q.get('has_diagram') else None,
        }
        animations.append(animation)

    return {
        'version': '1.0',
        'total_animations': len(animations),
        'animations': animations,
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python src/animation_generator.py <questions.json>")
        sys.exit(1)

    questions_file = Path(sys.argv[1])

    try:
        with open(questions_file) as f:
            data = json.load(f)
            questions = data.get('questions', [])

        animations = generate_animation_instructions(questions)

        # Save
        output_path = Path('output/animations.json')
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(animations, f, indent=2)

        print(f"Generated {len(animations['animations'])} animation sequences")
        print(f"Saved to: {output_path}")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
