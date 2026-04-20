import logging

from .config import Settings
from .models import ClassificationResult
from .normalization import normalize_text
from .openai_fallback import OpenAILeadClassifier
from .rules import evaluate_rules
from .storage import JsonClassificationStore


class LeadClassifier:
    def __init__(
        self,
        settings: Settings,
        store: JsonClassificationStore,
        ai_classifier: OpenAILeadClassifier,
    ) -> None:
        self.settings = settings
        self.store = store
        self.ai_classifier = ai_classifier
        self.logger = logging.getLogger(self.__class__.__name__)

    @property
    def openai_enabled(self) -> bool:
        return self.settings.enable_openai_fallback and self.ai_classifier.available

    def classify(self, text: str) -> ClassificationResult:
        cleaned_text = (text or "").strip()
        normalized_text = normalize_text(cleaned_text)

        cached = self.store.lookup(normalized_text)
        if cached is not None:
            return cached

        rule_decision = evaluate_rules(cleaned_text, normalized_text)
        if rule_decision.decision is not None:
            result = ClassificationResult(
                text=cleaned_text,
                normalized_text=normalized_text,
                is_potential_customer=rule_decision.decision,
                source="rules",
                reason=rule_decision.reason,
                confidence=rule_decision.confidence,
                matched_rules=rule_decision.matched_rules,
            )
            self.store.save(result)
            return result

        if self.openai_enabled:
            try:
                result = self.ai_classifier.classify(cleaned_text, normalized_text)
                self.store.save(result)
                return result
            except Exception as exc:  # pragma: no cover - depends on API/runtime
                self.logger.warning("OpenAI fallback failed: %s", exc)

        fallback = ClassificationResult(
            text=cleaned_text,
            normalized_text=normalized_text,
            is_potential_customer=False,
            source="fallback",
            reason=(
                "Tin nhan mo ho va khong du dieu kien goi OpenAI, nen duoc danh dau "
                "an toan la khong tiem nang."
            ),
            confidence=0.55,
            matched_rules=rule_decision.matched_rules or ["ambiguous_without_model"],
        )
        self.store.save(fallback)
        return fallback


def build_classifier(settings: Settings) -> LeadClassifier:
    store = JsonClassificationStore(
        runtime_path=settings.runtime_data_path,
        reference_path=settings.reference_data_path,
    )
    ai_classifier = OpenAILeadClassifier(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
        timeout_seconds=settings.request_timeout_seconds,
    )
    return LeadClassifier(settings=settings, store=store, ai_classifier=ai_classifier)
