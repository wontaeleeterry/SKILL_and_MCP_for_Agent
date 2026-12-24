"""스코어·레짐·이벤트 모듈 스모크 테스트 (네트워크 불필요).

실행: .venv/bin/python tests/smoke_test.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from core import events as events_mod
from core import manual_inputs as mi
from core import regime
from core.scorer import Scorer

PASS = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = ""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✓ {name}")
    else:
        FAIL += 1
        print(f"  ✗ {name} — {detail}")


def fake_quote(price, chg_pct, chg):
    return {"name": "fake", "unit": "pt", "scale": 1.0, "price": price,
            "prev_close": price - chg, "chg": chg, "chg_pct": chg_pct,
            "updated": "2026-12-23", "error": None}


scorer = Scorer()

# ------------------------------------------------------------------- 내일
print("[내일 점수]")
quotes = {
    "sox": fake_quote(6000, -4.57, -286),   # 12/23 실제 상황 재현
    "nasdaq": fake_quote(20000, -1.2, -240),
    "sp500": fake_quote(6000, -0.6, -36),
    "fx": fake_quote(1338.9, 0.0, -0.4),
    "us10y": fake_quote(4.90, 0, 0),
    "wti": fake_quote(70, 0, 0),
    "kospi": fake_quote(5223.44, 0.97, 50),
    "kosdaq": fake_quote(740.5, -0.5, -3.7),
    "vix": fake_quote(15, 0, 0),
}
entries = mi.load_entries()  # 시드: 12/15 외국인 -1조 → 12/23 +70억 (전환)
check("시드 입력 로드", len(entries) >= 2, f"{len(entries)}개")
check("전환 판정", mi.sign_transition(mi.last_n(entries, 'foreign_kospi', 5)) == 1)

res = scorer.score_tomorrow(quotes, entries, major_event=None)
ev_map = {e["label"]: e["points"] for e in res["evidence"]}
check("SOX -3 적용", ev_map.get("SOX 방향") == -3, str(ev_map))
check("외국인 전환 +2 적용", ev_map.get("외국인 수급") == 2, str(ev_map))
check("점수 범위 내", -10 <= res["score"] <= 10, str(res["score"]))
print(f"  → 내일 점수: {res['score']:+.1f} ({res['badge']})")

# 이벤트 오버라이드: 주요 이벤트가 있으면 중립 고정
res_ev = scorer.score_tomorrow(quotes, entries, major_event={"date": "2026-12-24", "title": "미국 PCE", "type": "경제지표"})
check("이벤트 대기 중립 고정", res_ev["score"] == 0.0 and res_ev["notes"], str(res_ev["score"]))

# ---------------------------------------------------------------- 이번 주
print("[이번 주 점수]")
tnx = pd.Series([48.6, 48.8, 49.0, 48.95, 49.0, 49.1])  # 상승 추세
res_w = scorer.score_this_week(quotes, tnx, entries, week_events=[{"type": "경제지표"}])
ev_map_w = {e["label"]: e["points"] for e in res_w["evidence"]}
check("10년물 상승 추세 -2", ev_map_w.get("10년물 추세") == -2.0, str(ev_map_w))
check("환율 1,339 = 보통 구간 0", ev_map_w.get("환율 레벨") == 0.0, str(ev_map_w))
# 환율이 1,300 아래로 내려가면 안정 구간 +2
quotes_fx_low = dict(quotes)
quotes_fx_low["fx"] = fake_quote(1290, 0, -2)
res_w2 = scorer.score_this_week(quotes_fx_low, tnx, entries, week_events=[])
ev_map_w2 = {e["label"]: e["points"] for e in res_w2["evidence"]}
check("환율 1,290 = 안정 구간 +2", ev_map_w2.get("환율 레벨") == 2.0, str(ev_map_w2))
check("이벤트 할인 -0.5", ev_map_w.get("이벤트 밀도") == -0.5, str(ev_map_w))
check("입력 2회 → 전환 지속 판정 불가", ev_map_w.get("외국인 전환 지속") == 0, str(ev_map_w))
print(f"  → 이번 주 점수: {res_w['score']:+.1f} ({res_w['badge']})")

# --------------------------------------------------------------- 다음 주
print("[다음 주 점수]")
res_n = scorer.score_next_week(quotes, "인상 사이클 유지")
ev_map_n = {e["label"]: e["points"] for e in res_n["evidence"]}
check("10년물 4.90% 민감 구간 -1.5", ev_map_n.get("10년물 레짐") == -1.5, str(ev_map_n))
check("인상 사이클 -2", ev_map_n.get("미 기준금리 사이클") == -2.0, str(ev_map_n))
check("환율 1,339 = 보통 레짐 0", ev_map_n.get("환율 레짐") == 0.0, str(ev_map_n))
quotes_fx_low2 = dict(quotes)
quotes_fx_low2["fx"] = fake_quote(1290, 0, -2)
ev_map_n_low = {e["label"]: e["points"] for e in scorer.score_next_week(quotes_fx_low2, "인상 사이클 유지")["evidence"]}
check("환율 1,290 = 안정 레짐 +2", ev_map_n_low.get("환율 레짐") == 2.0, str(ev_map_n_low))
check("VIX 안정 +1", ev_map_n.get("VIX") == 1.0, str(ev_map_n))
check("WTI 70달러 = 보통 구간 0", ev_map_n.get("유가") == 0.0, str(ev_map_n))
quotes_wti_high = dict(quotes)
quotes_wti_high["wti"] = fake_quote(95, 0, 0)
ev_map_n2 = {e["label"]: e["points"] for e in scorer.score_next_week(quotes_wti_high, "인상 사이클 유지")["evidence"]}
check("WTI 95달러 = 압박 구간 -1", ev_map_n2.get("유가") == -1.0, str(ev_map_n2))
print(f"  → 다음 주 점수: {res_n['score']:+.1f} ({res_n['badge']})")

# ------------------------------------------------------------------ 캡
print("[위험 동시 악화 캡]")
bad_quotes = dict(quotes)
bad_quotes["fx"] = fake_quote(1450, 1, 15)
bad_quotes["us10y"] = fake_quote(5.05, 0, 0)
entries_v = [dict(entries[-1], vkospi=28)]
scores_all = scorer.compute_all(bad_quotes, {}, entries_v, "인상 사이클 유지")
check("캡 발동 -8", all(r["score"] == -8 for r in scores_all.values()),
      {k: v["score"] for k, v in scores_all.items()}.__str__())

# ------------------------------------------------------------------ 레짐
print("[레짐 판정]")
reg = regime.judge(scorer.rules, "인상 사이클 유지", 4.90, 1338.9)
check("현재 상황 = 중립~약간 부정", "중립~약간 부정" in reg["label"], reg["label"])
reg_bad = regime.judge(scorer.rules, "인상 사이클 유지", 5.1, 1450)
check("위기 상황 = 위기 경계", reg_bad["label"] == "위기 경계 레짐", reg_bad["label"])

# ------------------------------------------------------------------ 이벤트
print("[이벤트]")
bundles = events_mod.upcoming()
check("오늘/주간 필터 동작", isinstance(bundles["today"], list) and isinstance(bundles["next_week"], list))
major = events_mod.major_event_ahead()
check("12/24 PCE 주요 이벤트 감지", major is not None and "PCE" in major.get("title", ""), str(major))

print(f"\n결과: {PASS} 통과 / {FAIL} 실패")
sys.exit(1 if FAIL else 0)
