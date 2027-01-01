#!/usr/bin/env python3
"""
Question Bank MCP Connector - Lab 6
Exposes question bank to autonomous agents via MCP (Model Context Protocol).

MCP Tools Available:
  - get_questions: Fetch questions by filters
  - get_low_confidence: Get questions with confidence < threshold
  - update_classification: Refine question classification
  - analyze_question: Deep analysis for borderline cases

Usage (with Agent SDK):
  agent = RefineClassificationsAgent()
  await agent.connect_to_mcp(QuestionBankConnector())
  results = await agent.refine_low_confidence_questions()
"""

import json
from pathlib import Path
from typing import Optional, List, Dict, Any


class QuestionBankConnector:
    """MCP Connector for question bank access."""

    def __init__(self, questions_file: str = "output/questions.json"):
        """Initialize connector with path to questions file."""
        self.questions_file = Path(questions_file)
        self.questions = self._load_questions()

    def _load_questions(self) -> Dict[str, Any]:
        """Load questions from JSON file."""
        if not self.questions_file.exists():
            raise FileNotFoundError(f"Questions file not found: {self.questions_file}")

        with open(self.questions_file) as f:
            return json.load(f)

    def get_questions(self,
                     subject: Optional[str] = None,
                     min_confidence: Optional[float] = None,
                     max_confidence: Optional[float] = None) -> List[Dict[str, Any]]:
        """
        Fetch questions by filters.

        Args:
            subject: Filter by subject (e.g., "Math", "Unknown")
            min_confidence: Minimum confidence score (0.0-1.0)
            max_confidence: Maximum confidence score (0.0-1.0)

        Returns:
            List of questions matching filters
        """
        results = self.questions.get('questions', [])

        # Filter by subject
        if subject:
            results = [q for q in results if q.get('subject') == subject]

        # Filter by confidence
        if min_confidence is not None:
            results = [q for q in results if q.get('classification_confidence', 0) >= min_confidence]

        if max_confidence is not None:
            results = [q for q in results if q.get('classification_confidence', 0) <= max_confidence]

        return results

    def get_low_confidence(self, threshold: float = 0.5) -> List[Dict[str, Any]]:
        """
        Get questions with confidence below threshold.

        Args:
            threshold: Confidence threshold (default 0.5)

        Returns:
            List of low-confidence questions
        """
        return self.get_questions(max_confidence=threshold)

    def update_classification(self,
                            question_id: int,
                            grade: Optional[str] = None,
                            subject: Optional[str] = None,
                            topic: Optional[str] = None,
                            difficulty: Optional[str] = None,
                            confidence: Optional[float] = None) -> bool:
        """
        Update classification for a single question.

        Args:
            question_id: ID of question to update
            grade: New grade (optional)
            subject: New subject (optional)
            topic: New topic (optional)
            difficulty: New difficulty (optional)
            confidence: New confidence score (optional)

        Returns:
            True if successful, False if question not found
        """
        questions = self.questions.get('questions', [])

        for q in questions:
            if q.get('id') == question_id:
                if grade is not None:
                    q['grade'] = grade
                if subject is not None:
                    q['subject'] = subject
                if topic is not None:
                    q['topic'] = topic
                if difficulty is not None:
                    q['difficulty'] = difficulty
                if confidence is not None:
                    q['classification_confidence'] = confidence

                # Save changes
                self._save_questions()
                return True

        return False

    def analyze_question(self, question_id: int) -> Dict[str, Any]:
        """
        Perform deep analysis on a question for refinement.

        Args:
            question_id: ID of question to analyze

        Returns:
            Analysis results with suggestions
        """
        questions = self.questions.get('questions', [])

        for q in questions:
            if q.get('id') == question_id:
                text = q.get('text', '')
                subject = q.get('subject', 'Unknown')
                topic = q.get('topic', 'General')
                confidence = q.get('classification_confidence', 0)

                analysis = {
                    'question_id': question_id,
                    'current_classification': {
                        'subject': subject,
                        'topic': topic,
                        'confidence': confidence
                    },
                    'analysis': self._analyze_text(text),
                    'suggestions': self._suggest_improvements(text, subject)
                }

                return analysis

        return {'error': f'Question {question_id} not found'}

    def _analyze_text(self, text: str) -> Dict[str, Any]:
        """Analyze question text for classification hints."""
        text_lower = text.lower()

        # Count complexity indicators
        multi_step = len([w for w in ['then', 'next', 'also', 'finally'] if w in text_lower])
        keywords = len([w for w in ['compare', 'choose', 'which', 'why', 'how'] if w in text_lower])

        return {
            'length': len(text),
            'multi_step_indicators': multi_step,
            'analysis_keywords': keywords,
            'estimated_difficulty': 'hard' if (multi_step + keywords) >= 3 else 'medium' if multi_step >= 1 else 'easy'
        }

    def _suggest_improvements(self, text: str, current_subject: str) -> List[str]:
        """Suggest subject/topic improvements based on text analysis."""
        text_lower = text.lower()
        suggestions = []

        # Subject suggestions
        subject_keywords = {
            'Math': ['number', 'fraction', 'decimal', 'multiply', 'divide', 'pyramid', 'geometry'],
            'English': ['verb', 'noun', 'sentence', 'grammar', 'spelling'],
            'Science': ['energy', 'force', 'biology', 'physics', 'atom'],
        }

        if current_subject == 'Unknown':
            for subject, keywords in subject_keywords.items():
                if any(kw in text_lower for kw in keywords):
                    suggestions.append(f"Consider subject: {subject}")

        return suggestions

    def _save_questions(self) -> None:
        """Save questions back to JSON file."""
        with open(self.questions_file, 'w') as f:
            json.dump(self.questions, f, indent=2)

    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics on question classifications."""
        questions = self.questions.get('questions', [])

        subjects = {}
        difficulties = {}
        confidences = []

        for q in questions:
            subject = q.get('subject', 'Unknown')
            difficulty = q.get('difficulty', 'unknown')
            confidence = q.get('classification_confidence', 0)

            subjects[subject] = subjects.get(subject, 0) + 1
            difficulties[difficulty] = difficulties.get(difficulty, 0) + 1
            confidences.append(confidence)

        avg_confidence = sum(confidences) / len(confidences) if confidences else 0

        return {
            'total_questions': len(questions),
            'by_subject': subjects,
            'by_difficulty': difficulties,
            'average_confidence': round(avg_confidence, 2),
            'low_confidence_count': len([c for c in confidences if c < 0.5])
        }


# Example usage as MCP server
if __name__ == '__main__':
    connector = QuestionBankConnector()

    print("Question Bank MCP Connector - Lab 6")
    print("=" * 50)

    # Show statistics
    stats = connector.get_statistics()
    print("\nStatistics:")
    print(f"  Total questions: {stats['total_questions']}")
    print(f"  Average confidence: {stats['average_confidence']}")
    print(f"  Low confidence (<0.5): {stats['low_confidence_count']}")
    print(f"\nBy Subject:")
    for subject, count in sorted(stats['by_subject'].items()):
        print(f"    {subject}: {count}")

    # Show low confidence questions
    low_conf = connector.get_low_confidence(threshold=0.5)
    print(f"\nLow Confidence Questions ({len(low_conf)}):")
    for q in low_conf[:3]:
        print(f"  Q{q['id']}: {q['text'][:60]}...")
        print(f"    Current: {q.get('subject')}, Confidence: {q.get('classification_confidence')}")

    print("\n[OK] MCP Connector ready for Agent SDK integration")
