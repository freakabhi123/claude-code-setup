#!/usr/bin/env python3
"""
PDF Question Extractor - Lab 2
Extracts questions, options, and metadata from exam PDFs.

Usage:
  python src/pdf_extractor.py input/sample_input_grade4_math_with_diagram.pdf
"""

import sys
import json
import re
from pathlib import Path
import PyPDF2
from question_classifier import classify_questions


def extract_questions(pdf_path: str) -> list:
    """Extract questions from a PDF file.

    Args:
        pdf_path: Path to the exam PDF

    Returns:
        List of question dicts with id, text, options, page number
    """
    pdf_file = Path(pdf_path)
    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    questions = []
    question_id = 1

    with open(pdf_file, 'rb') as f:
        reader = PyPDF2.PdfReader(f)

        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text()
            if not text:
                continue

            # Clean up text: remove extra spaces and normalize
            text = re.sub(r'\s+', ' ', text)

            # Split by question number pattern (handles spaces): "1 . ", "1. ", etc.
            question_blocks = re.split(r'(\d+)\s*\.\s+', text)

            # Process blocks (skip header, process pairs of [number, content])
            for i in range(1, len(question_blocks), 2):
                if i + 1 < len(question_blocks):
                    q_num = question_blocks[i]
                    q_content = question_blocks[i + 1]

                    # Extract options: (A) ... (B) ... etc.
                    options_match = re.findall(
                        r'\(([A-D])\)\s*(.+?)(?=\([A-D]\)|$)',
                        q_content,
                        re.DOTALL
                    )

                    if options_match:
                        # First part is question text, rest are options
                        lines = q_content.split('\n')
                        q_text = lines[0].strip()

                        question = {
                            'id': question_id,
                            'original_number': q_num,
                            'text': q_text,
                            'page': page_num,
                            'options': [
                                {'label': label, 'text': text.strip()}
                                for label, text in options_match
                            ],
                            'has_diagram': 'pyramid' in q_content.lower() or 'diagram' in q_content.lower(),
                        }
                        questions.append(question)
                        question_id += 1

    return questions


def main():
    if len(sys.argv) < 2:
        print("Usage: python src/pdf_extractor.py <pdf_file>")
        print("Example: python src/pdf_extractor.py input/sample_input_grade4_math_with_diagram.pdf")
        sys.exit(1)

    pdf_path = sys.argv[1]

    try:
        print(f"Extracting from: {pdf_path}")
        questions = extract_questions(pdf_path)

        # Lab 5: Classify questions (grade, subject, topic, difficulty)
        print(f"Classifying {len(questions)} questions...")
        questions = classify_questions(questions)

        # Save to output
        output_path = Path('output/questions.json')
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump({
                'source_pdf': pdf_path,
                'total_questions': len(questions),
                'questions': questions,
            }, f, indent=2)

        print(f"[OK] Extracted {len(questions)} questions")
        print(f"[OK] Saved to: {output_path}")

        # Print first question as preview
        if questions:
            q = questions[0]
            print(f"\nPreview - Question 1:")
            print(f"  Text: {q['text'][:80]}...")
            print(f"  Options: {len(q['options'])} choices")
            if q['has_diagram']:
                print(f"  Includes: diagram")

    except Exception as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
