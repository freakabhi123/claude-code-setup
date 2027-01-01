#!/usr/bin/env python3
"""
Question Validator - Lab 3
Validates extracted questions against the source PDF.

Usage:
  python src/question_validator.py output/questions.json [--source <pdf>]
"""

import sys
import json
import re
from pathlib import Path
from dataclasses import dataclass


@dataclass
class ValidationIssue:
    """A validation problem found."""
    question_id: int
    severity: str  # "error" | "warning" | "info"
    message: str


class QuestionValidator:
    """Validates extracted questions."""

    def __init__(self, questions_file: str, source_pdf: str = None):
        self.questions_file = Path(questions_file)
        self.source_pdf = Path(source_pdf) if source_pdf else None
        self.issues = []
        self.questions = []

    def load_questions(self) -> bool:
        """Load extracted questions from JSON."""
        try:
            with open(self.questions_file) as f:
                data = json.load(f)
                self.questions = data.get('questions', [])
                return True
        except Exception as e:
            self.issues.append(ValidationIssue(0, "error", f"Cannot load questions: {e}"))
            return False

    def validate_structure(self):
        """Check that each question has required fields."""
        for q in self.questions:
            qid = q.get('id', '?')

            # Required fields
            if not q.get('text'):
                self.issues.append(
                    ValidationIssue(qid, "error", "Missing question text")
                )

            if not q.get('options'):
                self.issues.append(
                    ValidationIssue(qid, "error", "No options found")
                )
            else:
                # Each option must have label and text
                for i, opt in enumerate(q['options']):
                    if not opt.get('label'):
                        self.issues.append(
                            ValidationIssue(qid, "error", f"Option {i} missing label")
                        )
                    if not opt.get('text'):
                        self.issues.append(
                            ValidationIssue(qid, "warning", f"Option {i} has empty text")
                        )

    def validate_content(self):
        """Check for suspicious patterns in question text."""
        for q in self.questions:
            qid = q.get('id')
            text = q.get('text', '')

            # Too short
            if len(text) < 5:
                self.issues.append(
                    ValidationIssue(qid, "warning", f"Question text very short ({len(text)} chars)")
                )

            # Incomplete (ends with preposition or "and")
            if text.rstrip().endswith(('and', 'or', 'is', 'are', 'be')):
                self.issues.append(
                    ValidationIssue(qid, "warning", "Question text may be incomplete")
                )

            # Check option distribution
            if len(q.get('options', [])) != 4:
                self.issues.append(
                    ValidationIssue(qid, "warning", f"Expected 4 options, found {len(q.get('options', []))}")
                )

    def validate_against_source(self):
        """Compare extracted data against source PDF."""
        if not self.source_pdf or not self.source_pdf.exists():
            self.issues.append(
                ValidationIssue(0, "info", f"Source PDF not found ({self.source_pdf}) - skipping verification")
            )
            return

        try:
            import PyPDF2
            with open(self.source_pdf, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                pdf_text = ''.join(page.extract_text() or '' for page in reader.pages)

            # Check if each question appears in the PDF
            for q in self.questions:
                qid = q.get('id')
                text = q.get('text', '')

                # Search for first few words of question in PDF
                search_terms = text.split()[:3]
                search_str = ' '.join(search_terms).lower()

                if search_str and search_str not in pdf_text.lower():
                    self.issues.append(
                        ValidationIssue(qid, "warning", f"Question text not found in source PDF (searched for: {search_str!r})")
                    )

                # Check if all options appear
                for opt in q.get('options', []):
                    opt_text = opt.get('text', '').lower()
                    if opt_text and opt_text not in pdf_text.lower():
                        self.issues.append(
                            ValidationIssue(qid, "info", f"Option '{opt.get('label')}' not found in source PDF")
                        )

        except ImportError:
            self.issues.append(
                ValidationIssue(0, "warning", "PyPDF2 not available - skipping source verification")
            )
        except Exception as e:
            self.issues.append(
                ValidationIssue(0, "warning", f"Source verification error: {e}")
            )

    def validate(self) -> bool:
        """Run all validations."""
        if not self.load_questions():
            return False

        self.validate_structure()
        self.validate_content()
        self.validate_against_source()

        return True

    def report(self) -> str:
        """Generate validation report."""
        lines = ["# Question Validation Report\n"]

        lines.append(f"**Questions checked:** {len(self.questions)}")
        lines.append(f"**Issues found:** {len(self.issues)}\n")

        # Group by severity
        errors = [i for i in self.issues if i.severity == "error"]
        warnings = [i for i in self.issues if i.severity == "warning"]
        infos = [i for i in self.issues if i.severity == "info"]

        if errors:
            lines.append(f"## [ERROR] Errors ({len(errors)})")
            for issue in errors:
                lines.append(f"- Q{issue.question_id}: {issue.message}")
            lines.append("")

        if warnings:
            lines.append(f"## [WARNING] Warnings ({len(warnings)})")
            for issue in warnings:
                lines.append(f"- Q{issue.question_id}: {issue.message}")
            lines.append("")

        if infos:
            lines.append(f"## [INFO] Info ({len(infos)})")
            for issue in infos:
                lines.append(f"- Q{issue.question_id}: {issue.message}")
            lines.append("")

        if not self.issues:
            lines.append("[OK] All validations passed!")

        return '\n'.join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: python src/question_validator.py <questions.json> [--source <pdf>]")
        sys.exit(1)

    questions_file = sys.argv[1]
    source_pdf = None

    # Parse --source flag
    if '--source' in sys.argv:
        idx = sys.argv.index('--source')
        if idx + 1 < len(sys.argv):
            source_pdf = sys.argv[idx + 1]

    validator = QuestionValidator(questions_file, source_pdf)
    validator.validate()

    # Print report
    report = validator.report()
    print(report)

    # Save report
    report_path = Path('output/validation_report.md')
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, 'w') as f:
        f.write(report)

    # Exit with error if there are errors
    errors = [i for i in validator.issues if i.severity == "error"]
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
