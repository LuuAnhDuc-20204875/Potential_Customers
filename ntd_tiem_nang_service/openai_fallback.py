import json
from typing import Optional

from .models import ClassificationResult

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - depends on local environment
    OpenAI = None


SYSTEM_PROMPT = """
Ban la bo phan loai cau tra loi cua nha tuyen dung cho dich vu ho tro tuyen dung.
Nhiem vu cua ban la danh dau khach hang tiem nang mot cach bao thu nhung dung.

Quy tac:
- Tra ve true neu khach hang dang tuyen, hoi ve chi phi/goi/mien phi, muon nhan thong tin,
  muon lien he lai, hoac chua can ngay nhung van muon giu lien lac.
- Tra ve false neu khach hang tu choi ro rang, noi nham so, noi dung khong lien quan,
  dang tim viec cho ban than, hoac de cap cong viec phi phap/xuc pham.
- Neu khach hang noi "chua co nhu cau" nhung van yeu cau gui thong tin/giu lien lac,
  xem do la true.
- Neu khach hang chi lich su "cam on, chua co nhu cau" ma khong muon tiep tuc trao doi,
  xem do la false.
- Neu khach hang chi neu ten vi tri cong viec hoac nhom cong viec, xem do la true.
""".strip()


def _classification_schema() -> dict:
    return {
        "type": "json_schema",
        "name": "lead_classification",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "is_potential_customer": {"type": "boolean"},
                "confidence": {"type": "number"},
                "reason": {"type": "string"},
                "stage": {
                    "type": "string",
                    "enum": [
                        "interested",
                        "future_interest",
                        "not_interested",
                        "candidate",
                        "unrelated",
                    ],
                },
            },
            "required": [
                "is_potential_customer",
                "confidence",
                "reason",
                "stage",
            ],
            "additionalProperties": False,
        },
    }


class OpenAILeadClassifier:
    def __init__(
        self,
        *,
        api_key: Optional[str],
        model: str,
        timeout_seconds: float,
    ) -> None:
        self.model = model
        self._client = None

        if OpenAI is not None and api_key:
            self._client = OpenAI(api_key=api_key, timeout=timeout_seconds)

    @property
    def available(self) -> bool:
        return self._client is not None

    def classify(self, text: str, normalized_text: str) -> ClassificationResult:
        if not self.available:
            raise RuntimeError("OpenAI fallback is not available.")

        response = self._client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        "Phan loai cau tra loi sau va tra ve JSON hop le.\n"
                        f"Cau tra loi goc: {text}\n"
                        f"Cau tra loi da chuan hoa: {normalized_text}"
                    ),
                },
            ],
            text={"format": _classification_schema()},
            temperature=0,
            max_output_tokens=250,
        )

        payload = json.loads(response.output_text)
        stage = payload.get("stage", "interested")
        confidence = float(payload.get("confidence", 0.7))

        return ClassificationResult(
            text=text,
            normalized_text=normalized_text,
            is_potential_customer=bool(payload["is_potential_customer"]),
            source="openai",
            reason=str(payload["reason"]),
            confidence=max(0.0, min(confidence, 1.0)),
            matched_rules=[f"model_stage:{stage}"],
            model_name=self.model,
            metadata={"stage": stage},
        )
