import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


def _load_dotenv(dotenv_path: Path) -> None:
    if not dotenv_path.exists():
        return

    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        os.environ.setdefault(key, value)


def _as_bool(value: Optional[str], default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def _resolve_path(raw_value: str, base_dir: Path) -> Path:
    candidate = Path(raw_value)
    return candidate if candidate.is_absolute() else base_dir / candidate


@dataclass(frozen=True)
class Settings:
    base_dir: Path
    runtime_data_path: Path
    reference_data_path: Path
    api_route: str = "/ntd_tiem_nang/final/8148"
    legacy_api_route: str = "/ntd_tiem_nang"
    health_route: str = "/health"
    host: str = "0.0.0.0"
    port: int = 8148
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"
    enable_openai_fallback: bool = True
    request_timeout_seconds: float = 20.0
    log_level: str = "INFO"

    @classmethod
    def from_env(cls, base_dir: Optional[Path] = None) -> "Settings":
        resolved_base_dir = base_dir or Path(__file__).resolve().parent.parent
        _load_dotenv(resolved_base_dir / ".env")

        runtime_data_path = _resolve_path(
            os.getenv("CUSTOMER_DATA_FILE", "customer_data.json"),
            resolved_base_dir,
        )
        reference_data_path = _resolve_path(
            os.getenv("REFERENCE_DATA_FILE", "final_customer_data.json"),
            resolved_base_dir,
        )

        return cls(
            base_dir=resolved_base_dir,
            runtime_data_path=runtime_data_path,
            reference_data_path=reference_data_path,
            api_route=os.getenv("API_ROUTE", "/ntd_tiem_nang/final/8148"),
            legacy_api_route=os.getenv("LEGACY_API_ROUTE", "/ntd_tiem_nang"),
            health_route=os.getenv("HEALTH_ROUTE", "/health"),
            host=os.getenv("HOST", "0.0.0.0"),
            port=int(os.getenv("PORT", "8148")),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            enable_openai_fallback=_as_bool(
                os.getenv("ENABLE_OPENAI_FALLBACK"),
                default=True,
            ),
            request_timeout_seconds=float(
                os.getenv("OPENAI_TIMEOUT_SECONDS", "20"),
            ),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )
