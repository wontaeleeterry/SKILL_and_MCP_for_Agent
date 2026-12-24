"""레짐 4분면 판정 모듈.

칼럼 3-4의 정의 — 거시지표의 역할은 "지금이 어떤 레짐인가"를 정의하는 것 — 를
미 기준금리 사이클 × 10년물 × 환율 세 변수의 조합 배지로 구현했다.
"""
from __future__ import annotations

from typing import Any


def judge(
    rules: dict[str, Any],
    cycle: str,
    us10y: float | None,
    fx: float | None,
) -> dict[str, Any]:
    th = rules["thresholds"]

    # 금리 축
    if cycle == "인하 사이클":
        rate_state, rate_emoji = "완화", "🌤️"
    elif cycle == "피벗 (긴축 종료)":
        rate_state, rate_emoji = "전환", "⛅"
    else:
        rate_state, rate_emoji = "긴축", "🌩️"

    # 10년물 축
    if us10y is None:
        y_state = "데이터 없음"
    elif us10y < th["us10y"]["friendly"]:
        y_state = f"10년물 {us10y:.2f}% (친화)"
    elif us10y < th["us10y"]["sensitive"]:
        y_state = f"10년물 {us10y:.2f}% (보통)"
    elif us10y < th["us10y"]["danger"]:
        y_state = f"10년물 {us10y:.2f}% (성장주 부담)"
    else:
        y_state = f"10년물 {us10y:.2f}% (경계 레벨)"

    # 환율 축
    if fx is None:
        fx_state = "데이터 없음"
    elif fx < th["fx"]["warn"]:
        fx_state = f"환율 {fx:,.0f}원 (안정)"
    elif fx < th["fx"]["high"]:
        fx_state = f"환율 {fx:,.0f}원 (경고선 부근)"
    elif fx < th["fx"]["crisis"]:
        fx_state = f"환율 {fx:,.0f}원 (고환율 레짐)"
    else:
        fx_state = f"환율 {fx:,.0f}원 (위기 경보)"

    # 종합 레짐 배지
    if fx is None or us10y is None:
        label, color = "판정 보류 — 데이터 확인 필요", "gray"
    elif fx >= th["fx"]["high"] and us10y >= th["us10y"]["danger"]:
        label, color = "위기 경계 레짐", "red"
    elif fx >= th["fx"]["high"] or us10y >= th["us10y"]["danger"]:
        label, color = "방어적 레짐", "orange"
    elif rate_state == "긴축":
        label, color = "중립~약간 부정 레짐 (긴축 지속)", "amber"
    elif rate_state == "완화":
        label, color = "중립~긍정 레짐 (완화)", "green"
    else:
        label, color = "중립 레짐 (전환 관찰)", "blue"

    description = f"{rate_state} 사이클 · {y_state} · {fx_state}"
    return {"label": label, "color": color, "rate_state": rate_state,
            "rate_emoji": rate_emoji, "description": description}
