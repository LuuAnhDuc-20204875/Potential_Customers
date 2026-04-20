from dataclasses import dataclass, field
from typing import List, Optional

from .normalization import token_set


NEGATIVE_STRONG_PATTERNS = {
    "explicit_rejection": [
        "khong co nhu cau",
        "khong can",
        "khong tuyen",
        "khong quan tam",
        "khong muon",
        "khong phai",
        "khong nhe",
        "chua can",
        "het dot",
        "het tuyen",
        "du nguoi",
        "du ung vien",
        "tuyen du roi",
        "nham so",
        "goi lam phien",
        "khong phu hop",
        "khong co nhu cau tuyen dung",
        "da du nguoi",
        "da tim du ung vien",
        "not hiring",
        "no hiring need",
        "not interested",
        "wrong number",
        "already hired",
        "already full",
        "happy with current hiring status",
    ],
    "candidate_intent": [
        "tim viec",
        "xin viec",
        "ung tuyen",
        "nop cv",
        "ho so xin viec",
        "em dang tim viec",
        "toi dang tim viec",
        "minh tim viec",
        "looking for a job",
        "need a job",
        "apply for a job",
    ],
    "abuse_or_spam": [
        "lua dao",
        "dit me",
        "du me",
        "gai nganh",
        "gai diem",
        "ma tuy",
        "danh bac",
        "ban ma tuy",
    ],
}

POSITIVE_STRONG_PATTERNS = {
    "current_hiring": [
        "dang tuyen",
        "can tuyen",
        "can nhan vien",
        "ben anh co tuyen",
        "ben chi co tuyen",
        "hien tai ben anh co tuyen",
        "hien tai ben chi co tuyen",
        "dang tim nhan su",
        "dang can nguoi",
        "dang mo vi tri",
        "we are hiring",
        "hiring",
        "recruiting",
    ],
    "service_inquiry": [
        "chi phi",
        "gia",
        "bao nhieu",
        "mien phi",
        "khong mat phi",
        "goi dich vu",
        "goi nao",
        "uu dai",
        "khuyen mai",
        "dang tin mien phi",
        "ho tro tin mien phi",
        "pricing",
        "cost",
        "free posting",
        "service",
        "ben nao",
        "ho tro gi",
        "giup toi duoc khong",
    ],
    "contact_request": [
        "gui thong tin",
        "gui cho anh",
        "gui cho chi",
        "gui cho em",
        "gui minh",
        "gui qua zalo",
        "gui qua mail",
        "gui qua email",
        "inbox",
        "hotline",
        "website",
        "zalo",
        "facebook",
        "gmail",
        "email",
        "call back",
        "goi lai",
        "de lai thong tin",
        "lien he sau",
        "giu lien lac",
        "keep your contact",
        "send me information",
        "contact me later",
    ],
    "open_interest": [
        "can nhac",
        "xem da",
        "xem qua",
        "trao doi",
        "tim hieu",
        "de anh xem",
        "de chi xem",
        "de lai thong tin giup anh",
        "de lai thong tin giup chi",
        "sau nay co the can",
        "sau nay neu can",
        "check mail sau",
        "doc duoc roi",
        "da nhan",
        "ok duoc roi",
        "let s talk again",
        "will keep your contact",
    ],
}

QUESTION_SIGNALS = [
    "?",
    "nhu nao",
    "ben nao",
    "giup toi duoc khong",
    "ho tro duoc khong",
    "lam remote duoc khong",
    "luong bao nhieu",
]

HIRING_CONTEXT_TERMS = [
    "tuyen",
    "vi tri",
    "nhan vien",
    "nhan su",
    "cong viec",
    "remote",
    "online",
    "sale",
    "marketing",
    "ke toan",
    "lap trinh",
    "it",
    "kinh doanh",
    "hanh chinh",
    "van phong",
    "spa",
    "bao ve",
    "phuc vu",
    "lai xe",
    "giao vien",
    "cong nhan",
    "truong phong",
    "tro ly",
]

JOB_TITLE_HINTS = [
    "ke toan",
    "nhan vien",
    "kinh doanh",
    "marketing",
    "sale",
    "it",
    "lap trinh",
    "developer",
    "designer",
    "content",
    "seo",
    "cham soc khach hang",
    "tro ly",
    "thu ky",
    "van phong",
    "hanh chinh",
    "pha che",
    "bar",
    "phuc vu",
    "bao ve",
    "tai xe",
    "lai xe",
    "giao vien",
    "gia su",
    "tho",
    "ky su",
    "duoc si",
    "nhan su",
    "telesales",
    "receptionist",
    "accountant",
]

SHORT_NOISE = {
    "alo",
    "hello",
    "ok",
    "oke",
    "o day",
    "nuoc nao",
    "may anh",
    "thoi tiet di",
    "ha noi mua",
    "tra loi",
}


@dataclass
class RuleDecision:
    decision: Optional[bool]
    reason: str
    confidence: float
    matched_rules: List[str] = field(default_factory=list)


def _match_patterns(text: str, patterns: List[str]) -> List[str]:
    return [pattern for pattern in patterns if pattern in text]


def _looks_like_job_title(normalized_text: str) -> bool:
    tokens = normalized_text.split()
    if not tokens or len(tokens) > 7:
        return False

    return any(keyword in normalized_text for keyword in JOB_TITLE_HINTS)


def evaluate_rules(original_text: str, normalized_text: str) -> RuleDecision:
    if not normalized_text:
        return RuleDecision(
            decision=False,
            reason="Noi dung rong hoac chi co khoang trang.",
            confidence=1.0,
            matched_rules=["empty_text"],
        )

    tokens = token_set(normalized_text)
    matched_rules: List[str] = []

    for rule_name, patterns in NEGATIVE_STRONG_PATTERNS.items():
        matches = _match_patterns(normalized_text, patterns)
        if not matches:
            continue

        if rule_name == "explicit_rejection":
            positive_after_rejection = _match_patterns(
                normalized_text,
                POSITIVE_STRONG_PATTERNS["contact_request"]
                + POSITIVE_STRONG_PATTERNS["open_interest"],
            )
            if positive_after_rejection:
                matched_rules.extend(f"{rule_name}:{item}" for item in matches)
                matched_rules.extend(
                    f"override_future_interest:{item}"
                    for item in positive_after_rejection
                )
                return RuleDecision(
                    decision=True,
                    reason=(
                        "Khach hang chua co nhu cau ngay, nhung van muon giu lien lac "
                        "hoac nhan thong tin."
                    ),
                    confidence=0.79,
                    matched_rules=matched_rules,
                )

        matched_rules.extend(f"{rule_name}:{item}" for item in matches)
        return RuleDecision(
            decision=False,
            reason="Phat hien tin hieu tu choi, sai doi tuong hoac noi dung khong phu hop.",
            confidence=0.98,
            matched_rules=matched_rules,
        )

    for rule_name, patterns in POSITIVE_STRONG_PATTERNS.items():
        matches = _match_patterns(normalized_text, patterns)
        if not matches:
            continue
        matched_rules.extend(f"{rule_name}:{item}" for item in matches)
        return RuleDecision(
            decision=True,
            reason="Phat hien tin hieu quan tam ro rang den dich vu hoac nhu cau tuyen dung.",
            confidence=0.96,
            matched_rules=matched_rules,
        )

    if _looks_like_job_title(normalized_text):
        return RuleDecision(
            decision=True,
            reason="Tin nhan ngan va co dang mo ta vi tri dang can tuyen.",
            confidence=0.9,
            matched_rules=["job_title_like"],
        )

    positive_score = 0
    negative_score = 0

    question_matches = _match_patterns(normalized_text, QUESTION_SIGNALS)
    context_matches = _match_patterns(normalized_text, HIRING_CONTEXT_TERMS)

    if question_matches and context_matches:
        positive_score += 2
        matched_rules.append("question_with_hiring_context")

    if context_matches:
        positive_score += 1
        matched_rules.append("hiring_context")

    if "zalo" in tokens or "email" in tokens or "gmail" in tokens:
        positive_score += 1
        matched_rules.append("contact_channel")

    if normalized_text in SHORT_NOISE:
        negative_score += 3
        matched_rules.append("short_noise")

    if len(tokens) <= 2 and not context_matches:
        negative_score += 1
        matched_rules.append("too_short_without_context")

    if positive_score >= 2 and positive_score > negative_score:
        return RuleDecision(
            decision=True,
            reason="Tin nhan co nhieu dau hieu lien quan den nhu cau tuyen dung hoac trao doi tiep.",
            confidence=0.82,
            matched_rules=matched_rules,
        )

    if negative_score >= 2 and negative_score >= positive_score:
        return RuleDecision(
            decision=False,
            reason="Tin nhan qua ngan hoac khong co du ngu canh de coi la khach hang tiem nang.",
            confidence=0.8,
            matched_rules=matched_rules,
        )

    return RuleDecision(
        decision=None,
        reason="Can them danh gia boi model vi tin nhan mo ho.",
        confidence=0.0,
        matched_rules=matched_rules,
    )
