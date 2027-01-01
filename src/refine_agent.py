#!/usr/bin/env python3
"""
Refinement Agent - Lab 6
Autonomous agent that uses MCP Connector to improve question classifications.

This agent demonstrates:
  1. Connecting to MCP server (question_bank_connector)
  2. Fetching low-confidence questions
  3. Analyzing each question
  4. Proposing classification improvements
  5. Updating via MCP connector

Usage:
  python src/refine_agent.py

With Agent SDK:
  agent = RefinementAgent()
  await agent.run()
"""

import sys
sys.path.insert(0, 'src')

from question_bank_connector import QuestionBankConnector
from question_classifier import classify_questions
import json


class RefinementAgent:
    """Autonomous agent for improving question classifications."""

    def __init__(self, connector: QuestionBankConnector = None):
        """Initialize agent with MCP connector."""
        self.connector = connector or QuestionBankConnector()
        self.improvements = []

    def run(self):
        """Main refinement workflow."""
        print("=" * 60)
        print("REFINEMENT AGENT - Lab 6 Demo")
        print("=" * 60 + "\n")

        # Step 1: Get statistics
        stats = self.connector.get_statistics()
        print("[*] Current State:")
        print(f"   Total questions: {stats['total_questions']}")
        print(f"   Average confidence: {stats['average_confidence']}")
        print(f"   Low confidence (<0.5): {stats['low_confidence_count']}\n")

        # Step 2: Find questions to improve
        low_conf = self.connector.get_low_confidence(threshold=0.4)
        print(f"[>] Focusing on {len(low_conf)} questions with confidence <0.4\n")

        # Step 3: Analyze and refine each question
        for i, question in enumerate(low_conf[:5], 1):
            self._refine_question(question, i)

        # Step 4: Report improvements
        self._report_results(stats)

    def _refine_question(self, question: dict, index: int):
        """Analyze and refine a single question."""
        q_id = question['id']
        current = {
            'subject': question.get('subject'),
            'topic': question.get('topic'),
            'difficulty': question.get('difficulty'),
            'confidence': question.get('classification_confidence')
        }

        print(f"Question {index}: Q{q_id}")
        print(f"  Text: {question['text'][:70]}...")
        print(f"  Current: {current['subject']}, confidence {current['confidence']:.2f}")

        # Analyze the question
        analysis = self.connector.analyze_question(q_id)
        if 'error' in analysis:
            print(f"  [ERROR] {analysis['error']}\n")
            return

        # Get suggestions
        suggestions = analysis.get('suggestions', [])
        text_analysis = analysis.get('analysis', {})

        if suggestions:
            print(f"  Suggestions: {', '.join(suggestions)}")

        # Propose improvement
        proposed = self._propose_improvement(question, analysis)

        if proposed and proposed != current:
            print(f"  Proposed: {proposed['subject']} (confidence {proposed.get('confidence', 0):.2f})")

            # Update via MCP
            self.connector.update_classification(
                q_id,
                subject=proposed.get('subject'),
                topic=proposed.get('topic'),
                difficulty=proposed.get('difficulty'),
                confidence=proposed.get('confidence')
            )

            self.improvements.append({
                'question_id': q_id,
                'from': current,
                'to': proposed
            })
            print(f"  [OK] Updated\n")
        else:
            print(f"  → No improvement found\n")

    def _propose_improvement(self, question: dict, analysis: dict) -> dict:
        """Propose improved classification based on analysis."""
        text = question['text'].lower()
        current_subject = question.get('subject', 'Unknown')
        text_analysis = analysis.get('analysis', {})

        # Enhanced subject detection
        subject_keywords = {
            'Math': ['fraction', 'decimal', 'multiply', 'divide', 'pyramid', 'geometry',
                    'number', 'addition', 'subtraction', 'calculation', 'percent', 'algebra',
                    'measurement', 'distance', 'time', 'clock', 'square', 'triangle'],
            'English': ['verb', 'noun', 'sentence', 'grammar', 'spelling', 'reading', 'writing',
                       'punctuation', 'story', 'book', 'word'],
            'Science': ['energy', 'force', 'biology', 'physics', 'atom', 'cell', 'plant',
                       'animal', 'weather', 'water', 'light'],
        }

        # Detect subject
        detected_subject = current_subject
        for subject, keywords in subject_keywords.items():
            if any(kw in text for kw in keywords):
                detected_subject = subject
                break

        # Enhanced difficulty detection
        difficulty_score = question.get('difficulty', 'medium')
        keywords_found = text_analysis.get('analysis_keywords', 0)
        multi_step = text_analysis.get('multi_step_indicators', 0)

        if keywords_found >= 2 or multi_step >= 2:
            difficulty_score = 'hard'
        elif keywords_found >= 1 or multi_step >= 1:
            difficulty_score = 'medium'
        else:
            difficulty_score = 'easy'

        # Topic is usually subject-specific, keep as-is but could refine
        proposed_topic = question.get('topic', f'{detected_subject} - General')

        # Boost confidence if improved
        base_confidence = 1.0
        if detected_subject == 'Unknown':
            base_confidence *= 0.6
        if proposed_topic.endswith('General'):
            base_confidence *= 0.7

        proposed_confidence = round(base_confidence, 2)

        return {
            'subject': detected_subject,
            'topic': proposed_topic,
            'difficulty': difficulty_score,
            'confidence': proposed_confidence
        }

    def _report_results(self, initial_stats: dict):
        """Report overall improvements."""
        print("\n" + "=" * 60)
        print("IMPROVEMENT SUMMARY")
        print("=" * 60)

        if self.improvements:
            print(f"\nImproved {len(self.improvements)} questions:\n")

            for imp in self.improvements:
                print(f"  Q{imp['question_id']}:")
                print(f"    Subject: {imp['from']['subject']} => {imp['to']['subject']}")
                print(f"    Difficulty: {imp['from']['difficulty']} => {imp['to']['difficulty']}")
                print(f"    Confidence: {imp['from']['confidence']:.2f} => {imp['to']['confidence']:.2f}\n")

            # New stats
            new_stats = self.connector.get_statistics()
            print(f"\nBefore: Avg confidence {initial_stats['average_confidence']:.2f}")
            print(f"After:  Avg confidence {new_stats['average_confidence']:.2f}")
            print(f"Improvement: +{(new_stats['average_confidence'] - initial_stats['average_confidence']):.2f}")
        else:
            print("\nNo improvements found in this run.")

        print("\n[OK] Refinement agent complete\n")


if __name__ == '__main__':
    agent = RefinementAgent()
    agent.run()
