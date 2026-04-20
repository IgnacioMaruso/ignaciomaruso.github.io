"""Email text classifier for consorcio inbox triage."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Protocol

from rules import DEFAULT_RULES, RuleSet
from utils import normalize_text


class AdvancedClassifier(Protocol):
    """Optional advanced classifier interface for future expansion."""

    def predict(self, text: str) -> tuple[str, str]:
        """Return (category, confidence) for full email text."""


@dataclass(frozen=True)
class ClassificationResult:
    category: str
    confidence: str
    scores: dict[str, int]


class RuleBasedClassifier:
    """Keyword-based classifier with deterministic confidence strategy."""

    def __init__(self, ruleset: RuleSet | None = None, advanced_model: AdvancedClassifier | None = None):
        self.ruleset = ruleset or DEFAULT_RULES
        self.advanced_model = advanced_model

    def classify(self, subject: str, snippet: str, body: str) -> ClassificationResult:
        text = normalize_text(" ".join(filter(None, [subject, snippet, body])))
        scores = self._score_by_keywords(text)

        best_category, best_score = self._best_category(scores)
        confidence = self._confidence(scores, best_score)

        if best_category is None:
            if self.advanced_model:
                predicted_category, predicted_confidence = self.advanced_model.predict(text)
                return ClassificationResult(predicted_category, predicted_confidence, scores)
            return ClassificationResult("Revisar_manual", "baja", scores)

        if confidence == "baja" and self.advanced_model:
            predicted_category, predicted_confidence = self.advanced_model.predict(text)
            return ClassificationResult(predicted_category, predicted_confidence, scores)

        if confidence == "baja":
            return ClassificationResult("Revisar_manual", confidence, scores)

        return ClassificationResult(best_category, confidence, scores)

    def _score_by_keywords(self, text: str) -> dict[str, int]:
        scores: dict[str, int] = defaultdict(int)

        for category, keywords in self.ruleset.category_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    scores[category] += 1

        for category in self.ruleset.category_keywords:
            scores.setdefault(category, 0)

        return dict(scores)

    @staticmethod
    def _best_category(scores: dict[str, int]) -> tuple[str | None, int]:
        sorted_scores = sorted(scores.items(), key=lambda item: item[1], reverse=True)
        if not sorted_scores or sorted_scores[0][1] == 0:
            return None, 0
        return sorted_scores[0]

    @staticmethod
    def _confidence(scores: dict[str, int], best_score: int) -> str:
        if best_score <= 0:
            return "baja"

        ordered = sorted(scores.values(), reverse=True)
        second_score = ordered[1] if len(ordered) > 1 else 0
        margin = best_score - second_score

        if best_score >= 3 and margin >= 2:
            return "alta"
        if best_score >= 2 and margin >= 1:
            return "media"
        return "baja"
