# NTD_tiem_nang

Service Flask phan tich cau tra loi cua nha tuyen dung de xac dinh khach hang tiem nang cho dich vu tuyen dung.

## Muc tieu

- Tach cau hinh khoi source code.
- Han che goi OpenAI khong can thiet bang cach ket hop dataset + rule-based + AI fallback.
- Co the dua len Git ma khong day kem secret hoac file runtime.

## Cau truc chinh

- `NTD_tiem_nang.py`: entrypoint chay Flask app.
- `ntd_tiem_nang_service/`: logic chinh cua ung dung.
- `tests/`: test hoi quy cho bo phan loai.
- `.env.example`: mau cau hinh duoc commit len Git.
- `.env`: cau hinh local, khong commit.

## Cai dat nhanh

1. Tao moi truong ao neu can:

```bash
python -m venv .venv
```

2. Cai dependency:

```bash
pip install -r requirements.txt
```

3. Tao file cau hinh local:

```bash
copy .env.example .env
```

4. Dien gia tri that vao `.env`, dac biet la `OPENAI_API_KEY` neu muon bat AI fallback.

5. Chay service:

```bash
python NTD_tiem_nang.py
```

## Bien moi truong

Mot so bien quan trong:

- `OPENAI_API_KEY`: API key local, khong commit.
- `OPENAI_MODEL`: model dung cho AI fallback.
- `ENABLE_OPENAI_FALLBACK`: `true/false`.
- `CUSTOMER_DATA_FILE`: file cache runtime.
- `REFERENCE_DATA_FILE`: file dataset tham chieu.
- `MONGO_URI`: cau hinh cho script dong bo MongoDB.

## API

Route chinh:

- `POST /ntd_tiem_nang/final/8148`
- `POST /ntd_tiem_nang`
- `GET /health`

Payload mau:

```json
{
  "text": "Ben anh dang can tuyen ke toan, gui thong tin giup anh nhe"
}
```

Response mau:

```json
{
  "is_potential_customer": true,
  "source": "rules",
  "reason": "Phat hien tin hieu quan tam ro rang den dich vu hoac nhu cau tuyen dung.",
  "confidence": 0.96,
  "matched_rules": [
    "current_hiring:can tuyen"
  ],
  "cached": false,
  "timestamp": "2026-04-20T09:00:00",
  "request_id": "..."
}
```

## Day len Git an toan

Repo da duoc tach theo huong an toan cho Git:

- Commit `.env.example`, khong commit `.env`.
- Bo qua `__pycache__`, `.venv`, log, file cache runtime va file test output.
- Khong luu `OPENAI_API_KEY` trong source code.

Truoc khi push, nen tu kiem tra nhanh:

```bash
python -m unittest -q
```

Va neu dang dung Git:

```bash
git status
```

## Ghi chu

- Neu khong co `OPENAI_API_KEY`, service van chay va dung fallback bao thu.
- `customer_data.json` la cache runtime, khong nen dua len repo.
- `final_customer_data.json` la dataset tham chieu, co the commit neu muon giu bo du lieu mau.
