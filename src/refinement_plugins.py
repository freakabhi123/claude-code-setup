#!/usr/bin/env python3
"""
Refinement Plugins - Lab 7
Concrete implementations of refinement strategies.

Three plugins demonstrate different improvement approaches:
1. KeywordRefiner - Detects subjects via enhanced keywords
2. ConfidenceBooster - Improves confidence scores for partially-resolved questions
3. SubjectDetector - Focuses on finding subject for "Unknown" questions
"""

import sys
sys.path.insert(0, 'src')

from plugin_registry import RefinementPlugin
from typing import Dict, Any


class KeywordRefiner(RefinementPlugin):
    """Refine classifications using enhanced keyword detection."""

    def name(self) -> str:
        return "Keyword-based Subject Detector"

    def run(self, connector) -> Dict[str, Any]:
        """Refine using keyword analysis."""
        before = connector.get_statistics()
        improved_count = 0
        improvements = []

        # Enhanced subject keywords
        subject_keywords = {
            'Math': ['fraction', 'decimal', 'multiply', 'divide', 'pyramid', 'geometry',
                    'number', 'addition', 'subtraction', 'calculation', 'percent', 'algebra',
                    'measurement', 'distance', 'time', 'clock', 'square', 'triangle', 'order',
                    'set', 'least', 'greatest', 'pattern'],
            'English': ['verb', 'noun', 'sentence', 'grammar', 'spelling', 'reading', 'writing',
                       'punctuation', 'story', 'book', 'word', 'paragraph'],
            'Science': ['energy', 'force', 'biology', 'physics', 'atom', 'cell', 'plant',
                       'animal', 'weather', 'water', 'light', 'heat'],
        }

        # Get all questions
        questions = connector.get_questions()

        for q in questions:
            if q.get('subject') != 'Unknown':
                continue

            text = q.get('text', '').lower()

            # Try to detect subject
            detected_subject = None
            for subject, keywords in subject_keywords.items():
                if any(kw in text for kw in keywords):
                    detected_subject = subject
                    break

            if detected_subject:
                # Update with improved confidence
                new_confidence = 0.70
                connector.update_classification(
                    q['id'],
                    subject=detected_subject,
                    confidence=new_confidence
                )
                improved_count += 1
                improvements.append({
                    'question_id': q['id'],
                    'from': 'Unknown',
                    'to': detected_subject,
                    'confidence': new_confidence
                })

        after = connector.get_statistics()

        return {
            'name': self.name(),
            'questions_improved': improved_count,
            'before': {
                'avg_confidence': before['average_confidence'],
                'unknowns': before['by_subject'].get('Unknown', 0)
            },
            'after': {
                'avg_confidence': after['average_confidence'],
                'unknowns': after['by_subject'].get('Unknown', 0)
            },
            'details': improvements[:3] if improvements else []
        }


class ConfidenceBooster(RefinementPlugin):
    """Boost confidence for questions with partial classification."""

    def name(self) -> str:
        return "Confidence Score Improver"

    def run(self, connector) -> Dict[str, Any]:
        """Improve confidence scores."""
        before = connector.get_statistics()
        improved_count = 0
        improvements = []

        # Get all low-to-medium confidence questions
        questions = connector.get_questions(min_confidence=0.3, max_confidence=0.6)

        for q in questions:
            subject = q.get('subject', 'Unknown')
            topic = q.get('topic', '')
            difficulty = q.get('difficulty', 'medium')

            # Only improve if subject is known (not Unknown)
            if subject == 'Unknown':
                continue

            # Boost confidence if we have good info
            current_conf = q.get('classification_confidence', 0.5)

            # Calculate improvement bonus
            bonus = 0.0
            if subject != 'Unknown':
                bonus += 0.15
            if not topic.endswith('General'):
                bonus += 0.1
            if difficulty != 'medium':
                bonus += 0.05

            new_confidence = min(1.0, current_conf + bonus)

            if new_confidence > current_conf:
                connector.update_classification(
                    q['id'],
                    confidence=new_confidence
                )
                improved_count += 1
                improvements.append({
                    'question_id': q['id'],
                    'from_confidence': round(current_conf, 2),
                    'to_confidence': round(new_confidence, 2),
                    'subject': subject
                })

        after = connector.get_statistics()

        return {
            'name': self.name(),
            'questions_improved': improved_count,
            'before': {
                'avg_confidence': before['average_confidence']
            },
            'after': {
                'avg_confidence': after['average_confidence']
            },
            'details': improvements[:3] if improvements else []
        }


class SubjectDetector(RefinementPlugin):
    """Aggressive subject detection for remaining Unknown questions."""

    def name(self) -> str:
        return "Aggressive Subject Detector"

    def run(self, connector) -> Dict[str, Any]:
        """Detect subjects even with low confidence."""
        before = connector.get_statistics()
        improved_count = 0
        improvements = []

        # Comprehensive subject keywords (broader patterns)
        subject_keywords = {
            'Math': ['count', 'number', 'sum', 'total', 'add', 'minus', 'less', 'more',
                    'row', 'column', 'square', 'circle', 'line', 'point', 'unit', 'bag',
                    'marble', 'quilt', 'shared'],
            'English': ['word', 'letter', 'read', 'write', 'sentence', 'speak', 'sound'],
            'Science': ['animal', 'plant', 'leaf', 'flower', 'sun', 'rain', 'color'],
        }

        # Get Unknown subjects
        questions = connector.get_questions(subject='Unknown')

        for q in questions:
            text = q.get('text', '').lower()

            # Try broader detection
            detected_subject = None
            match_count = 0

            for subject, keywords in subject_keywords.items():
                count = sum(1 for kw in keywords if kw in text)
                if count > match_count:
                    match_count = count
                    detected_subject = subject

            if detected_subject and match_count > 0:
                # Lower confidence for aggressive detection
                new_confidence = 0.50 + (match_count * 0.05)
                new_confidence = min(0.75, new_confidence)

                connector.update_classification(
                    q['id'],
                    subject=detected_subject,
                    confidence=new_confidence
                )
                improved_count += 1
                improvements.append({
                    'question_id': q['id'],
                    'detected': detected_subject,
                    'confidence': round(new_confidence, 2),
                    'matches': match_count
                })

        after = connector.get_statistics()

        return {
            'name': self.name(),
            'questions_improved': improved_count,
            'before': {
                'avg_confidence': before['average_confidence'],
                'unknowns': before['by_subject'].get('Unknown', 0)
            },
            'after': {
                'avg_confidence': after['average_confidence'],
                'unknowns': after['by_subject'].get('Unknown', 0)
            },
            'details': improvements[:3] if improvements else []
        }
