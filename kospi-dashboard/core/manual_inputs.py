"""수동 입력값(외국인 수급·VKOSPI 등) 저장/조회 모듈.

공개 API로 자동 수집이 불가능한 국내 수급 데이터는 사용자가 매일 입력하며,
입력 히스토리를 JSON으로 보존해 '부호 전환'·'연속 방향'을 자동 판정한다.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "manual_inputs.json"

NUMERIC_FIELDS = {
    "foreign_kospi": "코스피 외국인 현물 순매수 (억원)",
    "institution_kospi": "코스피 기관 순매수 (억원)",
    "foreign_kosdaq": "코스닥 외국인 순매수 (억원)",
    "vkospi": "VKOSPI",
    "customer_deposits": "고객예탁금 (조원)",
    "margin_balance": "신용잔고 (조원)",
}


def load_entries() -> list[dict[str, Any]]:
    if not DATA_PATH.exists():
        return []
    try:
        data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        entries = data.get("entries", [])
        return sorted(entries, key=lambda e: e.get("date", ""))
    except (json.JSONDecodeError, OSError):
        return []


def save_entry(entry: dict[str, Any]) -> None:
    """같은 날짜가 있으면 덮어쓰고, 없으면 추가한다."""
    entries = load_entries()
    entries = [e for e in entries if e.get("date") != entry["date"]]
    entries.append(entry)
    entries.sort(key=lambda e: e.get("date", ""))
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(
        json.dumps({"entries": entries}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def latest(entries: list[dict[str, Any]], field: str) -> Any | None:
    for e in reversed(entries):
        if e.get(field) is not None:
            return e[field]
    return None


def previous(entries: list[dict[str, Any]], field: str) -> Any | None:
    """최신 바로 이전의 유효값 (전환 판정용)."""
    found = False
    for e in reversed(entries):
        if e.get(field) is not None:
            if found:
                return e[field]
            found = True
    return None


def last_n(entries: list[dict[str, Any]], field: str, n: int) -> list[Any]:
    values = [e[field] for e in entries if e.get(field) is not None]
    return values[-n:]


def streak_sign(values: list[float]) -> int:
    """연속된 값들의 공통 부호. 전부 양수면 +1, 전부 음수면 -1, 섞이면 0."""
    if not values:
        return 0
    if all(v > 0 for v in values):
        return 1
    if all(v < 0 for v in values):
        return -1
    return 0


def sign_transition(values: list[float]) -> int:
    """최근 두 값의 부호가 바뀌었으면 새 방향을 반환 (+1/-1). 아니면 0."""
    if len(values) < 2:
        return 0
    prev, cur = values[-2], values[-1]
    if prev < 0 < cur:
        return 1
    if prev > 0 > cur:
        return -1
    return 0


def today_str() -> str:
    return date.today().strftime("%Y-%m-%d")
