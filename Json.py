from ntd_tiem_nang_service.config import Settings
from ntd_tiem_nang_service.normalization import normalize_text
from ntd_tiem_nang_service.storage import load_json_records, write_json_records


def transfer_data() -> None:
    settings = Settings.from_env()
    runtime_records = load_json_records(settings.runtime_data_path)
    reference_records = load_json_records(settings.reference_data_path)

    existing_normalized = {
        record.get("normalized_text") or normalize_text(record.get("text", ""))
        for record in reference_records
        if isinstance(record.get("text"), str)
    }

    moved_records = []
    for record in runtime_records:
        text = record.get("text")
        if not isinstance(text, str) or not text.strip():
            continue

        normalized_text = record.get("normalized_text") or normalize_text(text)
        if normalized_text in existing_normalized:
            continue

        moved_records.append(record)
        existing_normalized.add(normalized_text)

    if moved_records:
        write_json_records(
            settings.reference_data_path,
            reference_records + moved_records,
        )

    write_json_records(settings.runtime_data_path, [])

    print(
        f"Da chuyen {len(moved_records)} ban ghi sang "
        f"{settings.reference_data_path.name} va lam rong customer_data.json.",
    )


if __name__ == "__main__":
    transfer_data()
