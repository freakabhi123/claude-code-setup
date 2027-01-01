#!/usr/bin/env python3
"""
Headless Runner - Lab 7
Command-line entry point for autonomous batch refinement without Claude Code UI.

Usage:
  python src/headless_runner.py \
    --plugins keyword_refiner,confidence_booster,subject_detector \
    --threshold 0.6 \
    --max-passes 3 \
    --verbose

Features:
  - Load plugins from registry
  - Run multiple refinement passes
  - Stop when threshold met or no improvements
  - Detailed reporting
  - Suitable for scheduled tasks/CI
"""

import argparse
import sys
sys.path.insert(0, 'src')

from question_bank_connector import QuestionBankConnector
from plugin_registry import create_default_registry
from typing import List


class HeadlessRunner:
    """Autonomous batch refinement runner."""

    def __init__(self,
                 questions_file: str = 'output/questions.json',
                 threshold: float = 0.5,
                 max_passes: int = 3,
                 verbose: bool = False):
        """Initialize headless runner."""
        self.connector = QuestionBankConnector(questions_file)
        self.threshold = threshold
        self.max_passes = max_passes
        self.verbose = verbose
        self.registry = create_default_registry()
        self.pass_results = []

    def run(self, plugin_ids: List[str] = None):
        """Execute refinement passes."""
        print("=" * 70)
        print("HEADLESS REFINEMENT RUNNER - Lab 7")
        print("=" * 70 + "\n")

        # Use default plugins if not specified
        if not plugin_ids:
            plugin_ids = list(self.registry.list_plugins().keys())

        # Validate plugins
        available = self.registry.list_plugins()
        for pid in plugin_ids:
            if pid not in available:
                print(f"[ERROR] Plugin not found: {pid}")
                return False

        print(f"Loaded plugins: {', '.join(plugin_ids)}")
        print(f"Target confidence: {self.threshold:.2f}")
        print(f"Max passes: {self.max_passes}\n")

        # Initial state
        initial_stats = self.connector.get_statistics()
        print(f"Initial state:")
        print(f"  Questions: {initial_stats['total_questions']}")
        print(f"  Avg confidence: {initial_stats['average_confidence']:.2f}")
        print(f"  Unknown subjects: {initial_stats['by_subject'].get('Unknown', 0)}\n")

        # Run refinement passes
        for pass_num in range(1, self.max_passes + 1):
            print(f"[PASS {pass_num}]")
            print("-" * 70)

            pass_results = self._run_pass(plugin_ids)
            self.pass_results.append(pass_results)

            # Check if we should continue
            current_stats = self.connector.get_statistics()
            if current_stats['average_confidence'] >= self.threshold:
                print(f"\n[SUCCESS] Threshold {self.threshold:.2f} reached!")
                print(f"Final confidence: {current_stats['average_confidence']:.2f}")
                break

            # Check if any improvements
            total_improved = sum(r['questions_improved'] for r in pass_results)
            if total_improved == 0:
                print(f"\n[INFO] No improvements in pass {pass_num}, stopping")
                break

        # Final report
        self._report_summary(initial_stats)

        return True

    def _run_pass(self, plugin_ids: List[str]) -> list:
        """Run a single refinement pass."""
        pass_results = []

        for plugin_id in plugin_ids:
            plugin = self.registry.get(plugin_id)
            result = plugin.run(self.connector)
            pass_results.append(result)

            # Print result
            print(f"\n  Plugin: {result['name']}")
            print(f"    Improved: {result['questions_improved']} questions")

            before_conf = result['before'].get('avg_confidence', 0)
            after_conf = result['after'].get('avg_confidence', 0)
            improvement = after_conf - before_conf

            print(f"    Confidence: {before_conf:.2f} => {after_conf:.2f} (+{improvement:.2f})")

            if 'unknowns' in result['before']:
                before_unknowns = result['before'].get('unknowns', 0)
                after_unknowns = result['after'].get('unknowns', 0)
                print(f"    Unknown subjects: {before_unknowns} => {after_unknowns}")

            if self.verbose and result.get('details'):
                print(f"    Sample improvements:")
                for detail in result['details'][:2]:
                    print(f"      - Q{detail.get('question_id')}: {detail}")

        return pass_results

    def _report_summary(self, initial_stats: dict):
        """Print final summary report."""
        final_stats = self.connector.get_statistics()

        print("\n" + "=" * 70)
        print("FINAL REPORT")
        print("=" * 70)

        print(f"\nInitial State:")
        print(f"  Avg confidence: {initial_stats['average_confidence']:.2f}")
        print(f"  Unknown subjects: {initial_stats['by_subject'].get('Unknown', 0)}")
        print(f"  Questions <0.5 confidence: {initial_stats.get('low_confidence_count', 'N/A')}")

        print(f"\nFinal State:")
        print(f"  Avg confidence: {final_stats['average_confidence']:.2f}")
        print(f"  Unknown subjects: {final_stats['by_subject'].get('Unknown', 0)}")

        total_improvement = final_stats['average_confidence'] - initial_stats['average_confidence']
        print(f"\nOverall Improvement: +{total_improvement:.2f} confidence")

        total_improved = sum(
            sum(r['questions_improved'] for r in pass_results)
            for pass_results in self.pass_results
        )
        print(f"Total questions improved: {total_improved}")
        print(f"Refinement passes: {len(self.pass_results)}")

        print(f"\nSubjects after refinement:")
        for subject, count in sorted(final_stats['by_subject'].items()):
            print(f"  {subject}: {count}")

        print("\n[OK] Headless refinement complete\n")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Headless batch refinement runner for question classification'
    )

    parser.add_argument(
        '--plugins',
        type=str,
        default='keyword_refiner,confidence_booster,subject_detector',
        help='Comma-separated list of plugins to run (default: all)'
    )

    parser.add_argument(
        '--threshold',
        type=float,
        default=0.6,
        help='Target average confidence threshold (default: 0.6)'
    )

    parser.add_argument(
        '--max-passes',
        type=int,
        default=3,
        help='Maximum refinement passes (default: 3)'
    )

    parser.add_argument(
        '--questions-file',
        type=str,
        default='output/questions.json',
        help='Path to questions.json file'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Verbose output with improvement details'
    )

    args = parser.parse_args()

    # Parse plugin list
    plugins = [p.strip() for p in args.plugins.split(',')]

    # Run
    runner = HeadlessRunner(
        questions_file=args.questions_file,
        threshold=args.threshold,
        max_passes=args.max_passes,
        verbose=args.verbose
    )

    success = runner.run(plugins)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
