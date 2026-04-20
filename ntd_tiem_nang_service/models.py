from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


def current_timestamp() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class ClassificationResult:
    text: str
    normalized_text: str
    is_potential_customer: bool
    source: str
    reason: str
    confidence: float
    matched_rules: List[str] = field(default_factory=list)
    model_name: Optional[str] = None
    created_at: str = field(default_factory=current_timestamp)
    cached: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_response(self) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "is_potential_customer": self.is_potential_customer,
            "source": self.source,
            "reason": self.reason,
            "confidence": round(max(0.0, min(self.confidence, 1.0)), 3),
            "matched_rules": self.matched_rules,
            "cached": self.cached,
            "timestamp": self.created_at,
        }
        if self.model_name:
            payload["model"] = self.model_name
        if self.metadata:
            payload["metadata"] = self.metadata
        return payload

    def to_storage_record(self) -> Dict[str, Any]:
        return {
            "text": self.text,
            "normalized_text": self.normalized_text,
            "is_potential_customer": self.is_potential_customer,
            "source": self.source,
            "reason": self.reason,
            "confidence": self.confidence,
            "matched_rules": self.matched_rules,
            "model_name": self.model_name,
            "timestamp": self.created_at,
            "metadata": self.metadata,
        }

    @classmethod
    def from_storage_record(
        cls,
        record: Dict[str, Any],
        *,
        source_override: Optional[str] = None,
        cached: bool = True,
    ) -> "ClassificationResult":
        return cls(
            text=record["text"],
            normalized_text=record.get("normalized_text", ""),
            is_potential_customer=bool(record["is_potential_customer"]),
            source=source_override or record.get("source", "historical_cache"),
            reason=record.get("reason", "Ket qua tim thay trong du lieu da luu."),
            confidence=float(record.get("confidence", 1.0)),
            matched_rules=list(record.get("matched_rules", [])),
            model_name=record.get("model_name"),
            created_at=record.get("timestamp") or current_timestamp(),
            cached=cached,
            metadata=dict(record.get("metadata", {})),
        )
