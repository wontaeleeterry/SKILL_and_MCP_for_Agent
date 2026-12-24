"""예정 이벤트(경제 캘린더·한국 시장 일정) 로딩/필터 모듈."""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "events.json"

TYPE_ICON = {
    "경제지표": "📊",
    "FOMC·중앙은행": "🏛️",
    "한국 시장일정": "🇰🇷",
    "휴장": "🔕",
    "지정학·기타": "🌐",
}

# 발표 전후 노이즈가 커서 점수를 중립 고정시킬 만한 이벤트 유형
MAJOR_TYPES = {"경제지표", "FOMC·중앙은행"}


def load_events() -> list[dict[str, Any]]:
    if not DATA_PATH.exists():
        return []
    try:
        data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        return data.get("events", [])
    except (json.JSONDecodeError, OSError):
        return []


def _event_dates(ev: dict[str, Any]) -> set[date]:
    start = date.fromisoformat(ev["date"])
    end_raw = ev.get("end_date")
    end = date.fromisoformat(end_raw) if end_raw else start
    days = (end - start).days
    return {start + timedelta(days=i) for i in range(max(days, 0) + 1)}


def filter_events(
    events: list[dict[str, Any]], start: date, end: date
) -> list[dict[str, Any]]:
    """[start, end] 기간과 겹치는 이벤트를 시작일순으로 반환."""
    out = []
    for ev in events:
        try:
            hit = any(start <= d <= end for d in _event_dates(ev))
        except (KeyError, ValueError):
            continue
        if hit:
            out.append(ev)
    return sorted(out, key=lambda e: e.get("date", ""))


def week_range(ref: date) -> tuple[date, date]:
    """ref가 속한 주의 월요일~일요일."""
    monday = ref - timedelta(days=ref.weekday())
    return monday, monday + timedelta(days=6)


def upcoming(events: list[dict[str, Any]] | None = None) -> dict[str, list[dict[str, Any]]]:
    """오늘 / 이번 주 / 다음 주로 나눈 이벤트 묶음."""
    events = events if events is not None else load_events()
    today = date.today()
    w_start, w_end = week_range(today)
    n_start, n_end = w_start + timedelta(days=7), w_end + timedelta(days=7)
    return {
        "today": filter_events(events, today, today),
        "this_week": filter_events(events, w_start, w_end),
        "next_week": filter_events(events, n_start, n_end),
    }


def major_event_ahead(events: list[dict[str, Any]] | None = None) -> dict[str, Any] | None:
    """지금부터 다음 거래일 시초 전까지 발표가 예정된 주요 이벤트 (점수 오버라이드용).

    단순화: 오늘 또는 내일로 예정된 주요 유형 이벤트를 반환한다.
    """
    events = events if events is not None else load_events()
    today = date.today()
    horizon = today + timedelta(days=1)
    for ev in filter_events(events, today, horizon):
        if ev.get("type") in MAJOR_TYPES:
            return ev
    return None
