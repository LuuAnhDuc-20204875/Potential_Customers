import json
import threading
from pathlib import Path
from typing import Dict, List, Optional

from .models import ClassificationResult
from .normalization import normalize_text


def load_json_records(file_path: Path) -> List[dict]:
    if not file_path.exists():
        return []

    try:
        raw_content = file_path.read_text(encoding="utf-8").strip()
    except OSError:
        return []

    if not raw_content:
        return []

    try:
        data = json.loads(raw_content)
    except json.JSONDecodeError:
        return []

    return data if isinstance(data, list) else []


def write_json_records(file_path: Path, records: List[dict]) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


class JsonClassificationStore:
    def __init__(self, runtime_path: Path, reference_path: Optional[Path] = None):
        self.runtime_path = runtime_path
        self.reference_path = reference_path
        self._lock = threading.Lock()

        self.runtime_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.runtime_path.exists():
            write_json_records(self.runtime_path, [])

        self._runtime_records = load_json_records(self.runtime_path)
        self._reference_records = (
            load_json_records(reference_path) if reference_path else []
        )
        self._runtime_index = self._build_index(self._runtime_records)
        self._reference_index = self._build_index(self._reference_records)

    @staticmethod
    def _build_index(records: List[dict]) -> Dict[str, dict]:
        index: Dict[str, dict] = {}
        for record in records:
            text = record.get("text")
            if not isinstance(text, str) or not text.strip():
                continue
            normalized_text = record.get("normalized_text") or normalize_text(text)
            merged_record = dict(record)
            merged_record["normalized_text"] = normalized_text
            index[normalized_text] = merged_record
        return index

    def lookup(self, normalized_text: str) -> Optional[ClassificationResult]:
        if normalized_text in self._runtime_index:
            return ClassificationResult.from_storage_record(
                self._runtime_index[normalized_text],
                source_override="runtime_cache",
                cached=True,
            )

        if normalized_text in self._reference_index:
            return ClassificationResult.from_storage_record(
                self._reference_index[normalized_text],
                source_override="reference_dataset",
                cached=True,
            )

        return None

    def save(self, result: ClassificationResult) -> None:
        if result.cached:
            return

        with self._lock:
            if result.normalized_text in self._runtime_index:
                return

            record = result.to_storage_record()
            self._runtime_records.append(record)
            self._runtime_index[result.normalized_text] = record
            write_json_records(self.runtime_path, self._runtime_records)
