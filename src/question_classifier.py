#!/usr/bin/env python3
"""
Question Classifier - Lab 5 Feature
Classifies questions by grade, subject, topic, and difficulty.

Usage:
  classifier = QuestionClassifier()
  result = classifier.classify(question_text)
  # Returns: {"grade": "4", "subject": "Math", "topic": "...", "difficulty": "medium"}
"""

import re


class QuestionClassifier:
    """Classify questions by grade, subject, topic, and difficulty."""

    # Grade level detection
    GRADE_PATTERNS = {
        "1": r"\bgrade\s+1\b|\bclass\s+1\b",
        "2": r"\bgrade\s+2\b|\bclass\s+2\b",
        "3": r"\bgrade\s+3\b|\bclass\s+3\b",
        "4": r"\bgrade\s+4\b|\bclass\s+4\b|\bSOF\b",  # SOF = School of First (grade 4 indicator)
        "5": r"\bgrade\s+5\b|\bclass\s+5\b",
    }

    # Subject detection
    SUBJECT_PATTERNS = {
        "Math": r"\b(math|arithmetic|number|fraction|decimal|percentage|multiplication|division|addition|subtraction|geometry|pyramid|vertices|angle|protractor|distance|kilometer|time|clock)\b",
        "English": r"\b(english|language|grammar|verb|noun|sentence|spelling|reading|comprehension)\b",
        "Science": r"\b(science|biology|physics|chemistry|atom|cell|energy|force|motion)\b",
        "Social Studies": r"\b(history|geography|social|civics|government|culture|map|region)\b",
    }

    # Topic detection (context-specific)
    TOPIC_PATTERNS = {
        "Place Value": r"\b(place\s+value|thousand|hundred|tens|ones|digit|number\s+form|standard\s+form)\b",
        "Fractions": r"\b(fraction|half|quarter|denominator|numerator|divide|parts)\b",
        "Multiplication": r"\b(multiply|multiplication|times|product|groups? of)\b",
        "Division": r"\b(divide|division|quotient|split|share|each)\b",
        "Time": r"\b(time|clock|hour|minute|second|am|pm)\b",
        "Geometry": r"\b(geometry|shape|pyramid|square|rectangle|triangle|angle|vertex|vertices|edge|face|protractor)\b",
        "Measurement": r"\b(meter|kilometer|length|distance|height|width|area)\b",
        "Data & Charts": r"\b(chart|graph|table|data|bar\s+chart|picture\s+graph|count)\b",
    }

    # Difficulty detection
    DIFFICULTY_PATTERNS = {
        "easy": r"\b(simple|basic|straightforward|direct|obvious)\b",
        "medium": r"\b(multi-step|requires|calculate|determine|solve|find)\b",
        "hard": r"\b(complex|advanced|analyze|compare|reason|explain|why)\b",
    }

    def __init__(self):
        pass

    def classify(self, question_text: str) -> dict:
        """Classify a single question.

        Args:
            question_text: The question text to classify

        Returns:
            Dict with grade, subject, topic, difficulty, confidence
        """
        text_lower = question_text.lower()

        grade = self._detect_grade(text_lower)
        subject = self._detect_subject(text_lower)
        topic = self._detect_topic(text_lower, subject)
        difficulty = self._detect_difficulty(text_lower)
        confidence = self._calculate_confidence(grade, subject, topic, difficulty)

        return {
            "grade": grade,
            "subject": subject,
            "topic": topic,
            "difficulty": difficulty,
            "classification_confidence": round(confidence, 2),
        }

    def _detect_grade(self, text: str) -> str:
        """Detect grade level from text."""
        for grade, pattern in self.GRADE_PATTERNS.items():
            if re.search(pattern, text, re.IGNORECASE):
                return grade
        return "unknown"

    def _detect_subject(self, text: str) -> str:
        """Detect subject from text."""
        for subject, pattern in self.SUBJECT_PATTERNS.items():
            if re.search(pattern, text, re.IGNORECASE):
                return subject
        return "Unknown"

    def _detect_topic(self, text: str, subject: str) -> str:
        """Detect topic from text."""
        for topic, pattern in self.TOPIC_PATTERNS.items():
            if re.search(pattern, text, re.IGNORECASE):
                return topic
        return f"{subject} - General" if subject != "Unknown" else "General"

    def _detect_difficulty(self, text: str) -> str:
        """Detect difficulty level from text."""
        # Count complexity indicators
        multi_step = len(re.findall(r'\b(then|next|also|finally|after)\b', text, re.IGNORECASE))
        comparisons = len(re.findall(r'\b(compare|choose|which|best)\b', text, re.IGNORECASE))
        reasoning = len(re.findall(r'\b(why|how|explain|reason|because)\b', text, re.IGNORECASE))

        complexity_score = multi_step + (comparisons * 1.5) + (reasoning * 2)

        if complexity_score >= 3:
            return "hard"
        elif complexity_score >= 1:
            return "medium"
        else:
            return "easy"

    def _calculate_confidence(self, grade: str, subject: str, topic: str, difficulty: str) -> float:
        """Calculate overall classification confidence."""
        confidence = 1.0

        # Reduce confidence for unknowns
        if grade == "unknown":
            confidence *= 0.5
        if subject == "Unknown":
            confidence *= 0.6
        if "General" in topic:
            confidence *= 0.7
        if difficulty == "easy" and topic == "General":  # Both uncertain
            confidence *= 0.5

        return min(confidence, 1.0)


def classify_questions(questions: list) -> list:
    """Classify all questions in a list.

    Args:
        questions: List of question dicts

    Returns:
        List of questions with classification fields added
    """
    classifier = QuestionClassifier()

    for question in questions:
        text = question.get('text', '')
        classification = classifier.classify(text)

        # Add classification fields to question
        question.update(classification)

    return questions
