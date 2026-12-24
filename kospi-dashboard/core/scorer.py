"""룰 기반 점수 엔진.

칼럼의 분기점·시나리오 트리거(config/rules.yaml)를 그대로 코드화했다.
각 규칙은 (기여 점수, 근거 문장)을 반환하고, 합계가 시점별 점수가 된다.
점수는 예측 확약이 아니라 '관찰 규칙의 정량화'라는 점을 evidence로 상시 노출한다.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

from core import events as events_mod
from core import manual_inputs as mi

BADGE_POS = "🟢 긍정"
BADGE_NEU = "⚪ 중립"
BADGE_NEG = "🔴 부정"


def _load_rules(yaml_path: str | None = None) -> dict[str, Any]:
    import yaml
    from pathlib import Path

    path = Path(yaml_path) if yaml_path else Path(__file__).resolve().parent.parent / "config" / "rules.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _badge(score: float, rules: dict[str, Any]) -> str:
    badge_cfg = rules["badge"]
    if score >= badge_cfg["positive_at"]:
        return BADGE_POS
    if score <= badge_cfg["negative_at"]:
        return BADGE_NEG
    return BADGE_NEU


def _zone(value: float | None, cuts: list[float]) -> int | None:
    """value가 cuts 경계(오름차순)에서 몇 번째 구간인지 반환 (0~len(cuts)). None이면 None."""
    if value is None:
        return None
    zone = 0
    for cut in cuts:
        if value >= cut:
            zone += 1
    return zone


def _fmt(value: float | None, suffix: str = "", sign: bool = False) -> str:
    if value is None:
        return "N/A"
    fmt = "{:+,.2f}" if sign else "{:,.2f}"
    return fmt.format(value) + suffix


class Scorer:
    def __init__(self, rules: dict[str, Any] | None = None):
        self.rules = rules or _load_rules()
        self.th = self.rules["thresholds"]

    # ------------------------------------------------------------------ 내일
    def score_tomorrow(
        self,
        quotes: dict[str, dict[str, Any]],
        entries: list[dict[str, Any]],
        major_event: dict[str, Any] | None,
    ) -> dict[str, Any]:
        cfg = self.rules["scoring"]["tomorrow"]
        ev: list[dict[str, Any]] = []

        # SOX 방향 (칼럼 1-2: 개장 전 확정되는 유일한 '선행' 값)
        sox = quotes.get("sox", {})
        if sox.get("chg_pct") is None:
            ev.append({"label": "SOX 방향", "points": 0, "detail": "데이터 없음 — 규칙 미적용"})
        else:
            chg = sox["chg_pct"]
            if abs(chg) < cfg["sox"]["flat_pct"]:
                pts, note = 0.0, f"SOX 전일 {_fmt(chg, '%', True)} — ±{cfg['sox']['flat_pct']}% 미만 중립"
            else:
                pts = cfg["sox"]["up"] if chg > 0 else cfg["sox"]["down"]
                note = f"SOX 전일 {_fmt(chg, '%', True)} → {'상승' if chg > 0 else '하락'} (동방향 확률 58~62% 기반)"
            ev.append({"label": "SOX 방향", "points": pts, "detail": note})

        # 나스닥·S&P500 (lag-1 신호)
        for key, label, c in (("nasdaq", "나스닥", cfg["nasdaq"]), ("sp500", "S&P500", cfg["sp500"])):
            chg = quotes.get(key, {}).get("chg_pct")
            if chg is None:
                ev.append({"label": label, "points": 0, "detail": "데이터 없음"})
            else:
                pts = c["up"] if chg > 0 else c["down"]
                ev.append({"label": label, "points": pts, "detail": f"전일 {_fmt(chg, '%', True)}"})

        # 환율 전일 변동
        fx = quotes.get("fx", {})
        if fx.get("chg") is None:
            ev.append({"label": "환율 변동", "points": 0, "detail": "데이터 없음"})
        else:
            won = fx["chg"]
            big = cfg["fx_day"]["big_move_won"]
            if won <= -big:
                pts = cfg["fx_day"]["down"]
            elif won >= big:
                pts = cfg["fx_day"]["up"]
            else:
                pts = 0.0
            ev.append({
                "label": "환율 변동", "points": pts,
                "detail": f"전일 {_fmt(won, '원', True)} ({'유의 변동' if abs(won) >= big else '보통'})",
            })

        # 외국인 수급 전환 (칼럼 2-5)
        foreign = mi.last_n(entries, "foreign_kospi", 5)
        if len(foreign) < 2:
            ev.append({"label": "외국인 수급", "points": 0, "detail": "입력 2회 미만 — 전환 판정 불가"})
        else:
            trans = mi.sign_transition(foreign)
            pts = cfg["foreign_transition"] * trans
            word = "순매수 전환" if trans > 0 else ("순매도 전환" if trans < 0 else "방향 유지")
            ev.append({
                "label": "외국인 수급", "points": pts,
                "detail": f"최근 {_fmt(foreign[-1], '억원', True)} → {word}",
            })
            streak = mi.streak_sign(mi.last_n(entries, "foreign_kospi", cfg["foreign_streak"]["days"]))
            if streak != 0 and len(foreign) >= cfg["foreign_streak"]["days"]:
                ev.append({
                    "label": "외국인 연속 방향",
                    "points": cfg["foreign_streak"]["points"] * streak,
                    "detail": f"{cfg['foreign_streak']['days']}거래일 연속 {'순매수' if streak > 0 else '순매도'}",
                })

        # VKOSPI 구간 (칼럼 2-5: 20/25/30 분기점)
        v = mi.latest(entries, "vkospi")
        if v is None:
            ev.append({"label": "VKOSPI", "points": 0, "detail": "미입력 — 규칙 미적용"})
        else:
            z = _zone(v, [self.th["vkospi"]["calm"], self.th["vkospi"]["fear"], self.th["vkospi"]["crisis"]])
            assert z is not None
            ev.append({
                "label": "VKOSPI", "points": cfg["vkospi_points"][z],
                "detail": f"{v} — 구간 {['안정', '보통', '공포', '위기'][z]}",
            })

        score = sum(e["points"] for e in ev)
        notes: list[str] = []
        if major_event:
            notes.append(
                f"⚠️ 주요 이벤트 대기: {major_event.get('title')}({major_event.get('date')}) — "
                "발표 전후 방향 신뢰도가 낮아 '중립(이벤트 대기)'으로 고정합니다. "
                "아래 근거는 규칙 계산값 참고용입니다."
            )
            score = 0.0  # 이벤트 대기 중에는 중립 고정 (근거는 그대로 표시)
        lo, hi = cfg["clamp"]
        score = max(min(score, hi), lo)
        return {"score": score, "badge": _badge(score, self.rules), "evidence": ev, "notes": notes}

    # --------------------------------------------------------------- 이번 주
    def score_this_week(
        self,
        quotes: dict[str, dict[str, Any]],
        tnx_hist: pd.Series | None,
        entries: list[dict[str, Any]],
        week_events: list[dict[str, Any]],
    ) -> dict[str, Any]:
        cfg = self.rules["scoring"]["this_week"]
        ev: list[dict[str, Any]] = []

        foreign = mi.last_n(entries, "foreign_kospi", cfg["foreign_sustained"]["days"])
        if len(foreign) < cfg["foreign_sustained"]["days"]:
            ev.append({"label": "외국인 전환 지속", "points": 0, "detail": "입력 부족"})
        else:
            s = mi.streak_sign(foreign)
            pts = cfg["foreign_sustained"]["points"] * s
            ev.append({
                "label": "외국인 전환 지속", "points": pts,
                "detail": f"{len(foreign)}거래일 연속 {'순매수' if s > 0 else '순매도' if s < 0 else '혼조'} — 칼럼 시나리오 트리거",
            })

        weekly = mi.last_n(entries, "foreign_kospi", 5)
        if weekly:
            total = sum(weekly)
            th = cfg["foreign_weekly_sum"]["threshold_won_eok"]
            pts = 0.0
            if total >= th:
                pts = cfg["foreign_weekly_sum"]["points"]
            elif total <= -th:
                pts = -cfg["foreign_weekly_sum"]["points"]
            ev.append({"label": "외국인 주간 누적", "points": pts, "detail": f"최근 입력 누적 {_fmt(total, '억원', True)}"})

        # 10년물 주중 추세
        if tnx_hist is None or len(tnx_hist) < cfg["us10y_trend"]["lookback_days"] + 1:
            ev.append({"label": "10년물 추세", "points": 0, "detail": "데이터 없음"})
        else:
            look = cfg["us10y_trend"]["lookback_days"]
            net = float(tnx_hist.iloc[-1] - tnx_hist.iloc[-1 - look])
            flat = cfg["us10y_trend"]["flat_pt"]
            if net <= -flat:
                pts = cfg["us10y_trend"]["down"]
                direction = "하락(완화)"
            elif net >= flat:
                pts = cfg["us10y_trend"]["up"]
                direction = "상승(긴축)"
            else:
                pts, direction = 0.0, "횡보"
            ev.append({"label": "10년물 추세", "points": pts, "detail": f"최근 {look}일 순변동 {_fmt(net, '%p', True)} — {direction}"})

        # 환율 레벨 (이번 주: 1,300 안정 / 1,350 경고 / 1,400 고환율 기준)
        fx = quotes.get("fx", {}).get("price")
        if fx is None:
            ev.append({"label": "환율 레벨", "points": 0, "detail": "데이터 없음"})
        else:
            z = _zone(fx, [self.th["fx"]["stable"], self.th["fx"]["warn"], self.th["fx"]["high"]])
            assert z is not None
            ev.append({
                "label": "환율 레벨", "points": cfg["fx_level_points"][z],
                "detail": f"{fx:,.1f}원 — 구간 {['안정', '보통', '경고', '고환율'][z]}",
            })

        # 기관 방향
        inst = mi.latest(entries, "institution_kospi")
        if inst is None:
            ev.append({"label": "기관 수급", "points": 0, "detail": "미입력"})
        else:
            pts = cfg["institution_points"]["up"] if inst > 0 else cfg["institution_points"]["down"]
            ev.append({"label": "기관 수급", "points": pts, "detail": f"최근 {_fmt(inst, '억원', True)} (정책 자금 관찰)"})

        # 이벤트 밀도 할인
        n_major = sum(1 for e in week_events if e.get("type") in events_mod.MAJOR_TYPES)
        pts = -cfg["event_discount"] * n_major
        ev.append({
            "label": "이벤트 밀도", "points": pts,
            "detail": f"금주 주요 이벤트 {n_major}건 — 불확실성 할인 (건당 −{cfg['event_discount']})",
        })

        lo, hi = cfg["clamp"]
        score = max(min(sum(e["points"] for e in ev), hi), lo)
        return {"score": score, "badge": _badge(score, self.rules), "evidence": ev, "notes": []}

    # --------------------------------------------------------------- 다음 주
    def score_next_week(
        self,
        quotes: dict[str, dict[str, Any]],
        cycle: str,
    ) -> dict[str, Any]:
        cfg = self.rules["scoring"]["next_week"]
        ev: list[dict[str, Any]] = []

        us10y = quotes.get("us10y", {}).get("price")
        if us10y is None:
            ev.append({"label": "10년물 레짐", "points": 0, "detail": "데이터 없음"})
        else:
            z = _zone(us10y, [self.th["us10y"]["friendly"], self.th["us10y"]["sensitive"], self.th["us10y"]["danger"]])
            assert z is not None
            zone_name = ["친화(<4.0)", "보통(4.0~4.5)", "민감(4.5~5.0)", "경계(≥5.0)"][z]
            ev.append({"label": "10년물 레짐", "points": cfg["us10y_regime_points"][z], "detail": f"{us10y:.2f}% — {zone_name}"})

        pts = cfg["cycle_points"].get(cycle, 0.0)
        ev.append({"label": "미 기준금리 사이클", "points": pts, "detail": f"선택: {cycle} (사이드바에서 변경 가능)"})

        fx = quotes.get("fx", {}).get("price")
        if fx is None:
            ev.append({"label": "환율 레짐", "points": 0, "detail": "데이터 없음"})
        else:
            z = _zone(fx, [self.th["fx"]["stable"], self.th["fx"]["high"], self.th["fx"]["crisis"]])
            assert z is not None
            ev.append({
                "label": "환율 레짐", "points": cfg["fx_regime_points"][z],
                "detail": f"{fx:,.1f}원 — 구간 {['안정', '보통', '경고', '위기'][z]}",
            })

        wti = quotes.get("wti", {}).get("price")
        if wti is None:
            ev.append({"label": "유가", "points": 0, "detail": "데이터 없음"})
        else:
            z = _zone(wti, [self.th["wti"]["low"], self.th["wti"]["high"], self.th["wti"]["crisis"]])
            assert z is not None
            pts = cfg["wti_points"][z]
            name = ["저유가(수요 우려 가능)", "보통(70~90)", "압박(90~100)", "위기(≥100)"][z]
            ev.append({"label": "유가", "points": pts, "detail": f"{wti:,.1f}달러 — {name}"})

        vix = quotes.get("vix", {}).get("price")
        if vix is None:
            ev.append({"label": "VIX", "points": 0, "detail": "데이터 없음"})
        else:
            z = _zone(vix, [self.th["vkospi"]["calm"], self.th["vkospi"]["fear"]])
            assert z is not None
            ev.append({"label": "VIX", "points": cfg["vix_points"][z], "detail": f"{vix:,.1f} — 구간 {['안정', '보통', '경계'][z]}"})

        lo, hi = cfg["clamp"]
        score = max(min(sum(e["points"] for e in ev), hi), lo)
        return {"score": score, "badge": _badge(score, self.rules), "evidence": ev, "notes": []}

    # ------------------------------------------------------------------ 종합
    def compute_all(
        self,
        quotes: dict[str, dict[str, Any]],
        histories: dict[str, pd.Series],
        entries: list[dict[str, Any]],
        cycle: str,
        event_bundles: dict[str, list[dict[str, Any]]] | None = None,
    ) -> dict[str, dict[str, Any]]:
        event_bundles = event_bundles or events_mod.upcoming()
        major = events_mod.major_event_ahead()

        results = {
            "tomorrow": self.score_tomorrow(quotes, entries, major),
            "this_week": self.score_this_week(
                quotes, histories.get("us10y"), entries, event_bundles["this_week"]
            ),
            "next_week": self.score_next_week(quotes, cycle),
        }

        # 위험 동시 악화 캡 (칼럼: 붕괴 리스크 구간 판정)
        cap = self.rules["scoring"]["danger_cap"]
        fx = quotes.get("fx", {}).get("price")
        us10y = quotes.get("us10y", {}).get("price")
        v = mi.latest(entries, "vkospi")
        hit_fx = fx is not None and fx >= cap["conditions"]["fx_at_or_above"]
        hit_y = us10y is not None and us10y >= cap["conditions"]["us10y_at_or_above"]
        hit_v = v is not None and v >= cap["conditions"]["vkospi_at_or_above"]
        triggered = hit_fx and hit_y and (hit_v or not cap["require_all"])
        if triggered:
            note = (
                f"🚨 위험 동시 악화: 환율 {fx:,.0f}원 / 10년물 {us10y:.2f}% / VKOSPI {v} — "
                f"모든 시점 점수를 {cap['score']}로 상한 처리(붕괴 리스크 구간 판정)."
            )
            for res in results.values():
                res["score"] = cap["score"]
                res["badge"] = BADGE_NEG
                res.setdefault("notes", []).append(note)
        elif any([hit_fx and hit_y]):
            for res in results.values():
                res.setdefault("notes", []).append(
                    "⚠️ 환율·10년물이 동시에 위험 레벨에 접근 중입니다. VKOSPI 입력 시 캡 판정이 활성화됩니다."
                )
        return results
