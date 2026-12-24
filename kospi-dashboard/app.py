"""KOSPI Regime Dashboard — 메인 앱.

칼럼 "거시와 미시 사이 — 코스피는 예측되는가?" (2026-12-24)를 대시보드로 구현한 것.
- 상단: 레짐 배지 + 지표 카드(분기점 눈금 포함)
- 하단: 내일 / 이번 주 / 다음 주 룰 기반 점수 (근거 규칙 표시)
- 우측: 예정 이벤트 패널
실행: streamlit run app.py
"""
from __future__ import annotations

from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yaml

from core import events as events_mod
from core import fetchers
from core import manual_inputs as mi
from core import regime
from core.scorer import Scorer

# ---------------------------------------------------------------- 페이지 설정
st.set_page_config(page_title="KOSPI Regime Dashboard", page_icon="📈", layout="wide")

RULES_PATH = "config/rules.yaml"


def load_rules() -> dict:
    with open(RULES_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


@st.cache_data(ttl=1800, show_spinner="시장 데이터를 수집하는 중…")
def cached_quotes() -> tuple[dict, dict]:
    quotes, histories = fetchers.fetch_quotes()
    # st.cache_data는 DataFrame 반환을 지원하므로 Series를 dict로 변환해 저장한다
    hist_dict = {k: v.to_dict() for k, v in histories.items()}
    return quotes, hist_dict


rules = load_rules()
scorer = Scorer(rules)

# ---------------------------------------------------------------- 사이드바
with st.sidebar:
    st.header("⚙️ 컨트롤")
    if st.button("🔄 데이터 갱신", width="stretch"):
        st.cache_data.clear()
        st.rerun()

    cycle = st.selectbox(
        "미 기준금리 사이클 (수동 선택)",
        rules["regime"]["cycle_options"],
        index=rules["regime"]["cycle_options"].index("인상 사이클 유지"),
        help="칼럼 2-3: 절대 수치보다 사이클 전환점이 분기점입니다. 현재 상황에 맞게 선택하세요.",
    )

    st.divider()
    st.subheader("✍️ 오늘의 수급 입력")
    st.caption("공개 API가 없는 국내 수급 지표입니다. 매일 아침 확정치를 입력하세요.")

    entries = mi.load_entries()
    defaults = entries[-1] if entries else {}

    inp = {}
    inp["foreign_kospi"] = st.number_input(
        "코스피 외국인 현물 순매수 (억원)", value=float(defaults.get("foreign_kospi") or 0.0), step=100.0
    )
    inp["institution_kospi"] = st.number_input(
        "코스피 기관 순매수 (억원)", value=float(defaults.get("institution_kospi") or 0.0), step=100.0
    )
    inp["foreign_kosdaq"] = st.number_input(
        "코스닥 외국인 순매수 (억원)", value=float(defaults.get("foreign_kosdaq") or 0.0), step=100.0
    )
    inp["vkospi"] = st.number_input(
        "VKOSPI", min_value=0.0, max_value=60.0,
        value=float(defaults.get("vkospi") or 0.0), step=0.1,
        help="미입력 시 0으로 두면 규칙에서 제외됩니다. 실측값 입력 권장.",
    )
    inp["customer_deposits"] = st.number_input(
        "고객예탁금 (조원)", value=float(defaults.get("customer_deposits") or 0.0), step=0.5
    )
    inp["margin_balance"] = st.number_input(
        "신용잔고 (조원)", value=float(defaults.get("margin_balance") or 0.0), step=0.1
    )
    inp["note"] = st.text_input("메모 (출처 등)", defaults.get("note", ""))

    if st.button("💾 오늘 값 저장", width="stretch", type="primary"):
        entry = {k: (None if (k != "note" and v == 0 and defaults.get(k) is None) else v) for k, v in inp.items()}
        entry["date"] = mi.today_str()
        if entry.get("vkospi") == 0:
            entry["vkospi"] = None  # 0은 '미입력'으로 처리
        mi.save_entry(entry)
        st.success(f"{entry['date']} 입력 저장 완료")
        st.rerun()

    st.divider()
    with st.expander("📜 입력 히스토리"):
        if entries:
            st.dataframe(
                pd.DataFrame(entries).sort_values("date", ascending=False),
            )
        else:
            st.caption("저장된 입력이 없습니다.")

# ---------------------------------------------------------------- 데이터 로드
quotes_raw, hist_dict = cached_quotes()
# Series 복원
histories = {k: pd.Series(v) for k, v in hist_dict.items()}
entries = mi.load_entries()
event_bundles = events_mod.upcoming()
scores = scorer.compute_all(quotes_raw, histories, entries, cycle, event_bundles)

# ---------------------------------------------------------------- 헤더
now = fetchers.now_kst()
st.markdown(
    f"### 📈 KOSPI Regime Dashboard &nbsp;·&nbsp; <span style='font-size:0.8em;color:gray'>"
    f"조회: {now.strftime('%Y-%m-%d %H:%M')} KST (30분 캐시)</span>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- ① 레짐 배지
reg = regime.judge(rules, cycle, quotes_raw.get("us10y", {}).get("price"), quotes_raw.get("fx", {}).get("price"))
color_map = {
    "red": "#c0392b", "orange": "#d35400", "amber": "#b7791f",
    "green": "#1e7d32", "blue": "#1f618d", "gray": "#5d6d7e",
}
st.markdown(
    f"""<div style="border-left:6px solid {color_map[reg['color']]}; background:rgba(0,0,0,0.03);
    padding:0.8em 1.2em; border-radius:0.4em; margin-bottom:0.6em;">
    <span style="font-size:1.15em;font-weight:700">{reg['rate_emoji']} {reg['label']}</span><br>
    <span style="font-size:0.9em;color:gray">{reg['description']}</span></div>""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- ② 지표 카드
def zone_ruler_html(value: float | None, zones: list[tuple[float, str]], unit: str) -> str:
    """분기점 눈금: 지정 경계들 사이 현재 위치를 마커로 표시. 경계가 없으면 빈 문자열."""
    if value is None or not zones:
        return ""
    bounds = [z[0] for z in zones]
    lo, hi = min(bounds), max(bounds)
    span = hi - lo
    pos = max(0.0, min(1.0, (value - lo) / span)) * 100
    ticks = "".join(
        f"<div style='position:absolute;left:{(b - lo) / span * 100:.0f}%;top:14px;"
        f"transform:translateX(-50%);font-size:0.62em;color:#888;white-space:nowrap'>{b:,.0f}{unit}<br>{label}</div>"
        for b, label in zones
    )
    return (
        f"<div style='position:relative;height:34px;margin-top:2px'>"
        f"<div style='position:absolute;top:6px;left:0;right:0;height:4px;"
        f"background:linear-gradient(to right,#63be7b,#f5c542,#e05c5c);border-radius:2px'></div>"
        f"<div style='position:absolute;left:{pos:.0f}%;top:0;transform:translateX(-50%);"
        f"font-size:0.85em'>▼<span style='font-size:0.7em'>&nbsp;{value:,.1f}</span></div>"
        f"{ticks}</div>"
    )


def render_card(col, quote: dict, ruler: str | None = None):
    with col:
        if quote.get("error") and quote.get("price") is None:
            st.error(f"**{quote['name']}**\n\n{quote['error']}")
        else:
            chg = quote.get("chg")
            st.metric(
                quote["name"],
                f"{quote.get('price'):,.2f}{'' if quote.get('unit') in ('pt',) else ' ' + quote.get('unit', '')}"
                if quote.get("price") is not None else "N/A",
                delta=f"{chg:+,.2f} ({quote.get('chg_pct'):+.2f}%)" if chg is not None else None,
            )
            if ruler:
                st.markdown(ruler, unsafe_allow_html=True)


th = rules["thresholds"]
cards = [
    ("sox", zone_ruler_html(quotes_raw["sox"].get("price"), [], "")),
    ("nasdaq", None),
    ("sp500", None),
    ("fx", zone_ruler_html(
        quotes_raw["fx"].get("price"),
        [(th["fx"]["stable"], "안정"), (th["fx"]["warn"], "경고"), (th["fx"]["high"], "고환율"), (th["fx"]["crisis"], "위기")],
        "",
    )),
    ("us10y", zone_ruler_html(
        quotes_raw["us10y"].get("price"),
        [(th["us10y"]["friendly"], "친화"), (th["us10y"]["sensitive"], "민감"), (th["us10y"]["danger"], "경계")],
        "%",
    )),
    ("wti", zone_ruler_html(
        quotes_raw["wti"].get("price"),
        [(th["wti"]["low"], "중립"), (th["wti"]["high"], "압박"), (th["wti"]["crisis"], "위기")],
        "",
    )),
    ("kospi", zone_ruler_html(
        quotes_raw["kospi"].get("price"),
        [(th["kospi"]["support"], "지지"), (th["kospi"]["resistance"], "저항")],
        "",
    )),
    ("kosdaq", None),
]

# 메인 영역(좌) + 이벤트 패널(우) 분할
main_col, side_col = st.columns([4, 1.2])

with main_col:
    for row_start in range(0, len(cards), 4):
        row = cards[row_start:row_start + 4]
        cols = st.columns(4)
        for c, (key, ruler) in zip(cols, row):
            render_card(c, quotes_raw[key], ruler)

    st.divider()

    # ---------------------------------------------------------------- ③ 점수판
    st.subheader("🎯 코스피 방향 점수 (룰 기반)")
    st.caption(
        "칼럼의 관찰 규칙을 정량화한 체크리스트 점수입니다. 예측 확약이 아니며, "
        "동방향 적중률 상한은 SOX 상관 기준 58~62%에서 출발합니다. 상관은 인과가 아닙니다."
    )

    labels = {"tomorrow": "내일", "this_week": "이번 주", "next_week": "다음 주"}
    score_cols = st.columns(3)
    for col, (key, label) in zip(score_cols, labels.items()):
        res = scores[key]
        with col:
            badge_color = {"🟢 긍정": "#1e7d32", "⚪ 중립": "#5d6d7e", "🔴 부정": "#c0392b"}[res["badge"]]
            st.markdown(
                f"""<div style="text-align:center;border:2px solid {badge_color};border-radius:0.6em;padding:0.7em">
                <div style="font-size:0.85em;color:gray">{label}</div>
                <div style="font-size:1.6em;font-weight:800">{res['score']:+.1f}</div>
                <div style="font-size:1.05em;font-weight:700;color:{badge_color}">{res['badge']}</div>
                </div>""",
                unsafe_allow_html=True,
            )
            with st.expander("근거 규칙 보기"):
                for e in res["evidence"]:
                    p = e["points"]
                    p_str = f"{p:+.1f}" if p else " 0.0"
                    st.markdown(f"`{p_str}` **{e['label']}** — {e['detail']}")
            for note in res.get("notes", []):
                st.warning(note)

    st.divider()

    # ---------------------------------------------------------------- ⑤ 미니 차트
    st.subheader("📊 최근 3개월 추이")
    chart_cols = st.columns(3)
    chart_keys = [("kospi", "코스피"), ("sox", "SOX"), ("fx", "원/달러 환율")]
    for col, (key, title) in zip(chart_cols, chart_keys):
        with col:
            hist = histories.get(key)
            if hist is None or len(hist) < 2:
                st.info("차트 데이터 없음")
            else:
                fig = go.Figure(go.Scatter(x=hist.index, y=hist.values, mode="lines", line=dict(width=2)))
                fig.update_layout(
                    title=title, height=240, margin=dict(l=10, r=10, t=36, b=10),
                    xaxis=dict(showgrid=False), yaxis=dict(showgrid=True),
                )
                st.plotly_chart(fig)

# ---------------------------------------------------------------- ④ 이벤트 패널
with side_col:
    st.subheader("🗓️ 예정 이벤트")
    st.caption("칼럼의 시나리오 트리거가 되는 일정 (data/events.json)")

    sections = [
        ("오늘", event_bundles["today"]),
        ("이번 주", [e for e in event_bundles["this_week"] if e not in event_bundles["today"]]),
        ("다음 주", event_bundles["next_week"]),
    ]
    for title, items in sections:
        st.markdown(f"**{title}**")
        if not items:
            st.markdown("<span style='color:gray;font-size:0.85em'>— 없음</span>", unsafe_allow_html=True)
        for ev in items:
            icon = events_mod.TYPE_ICON.get(ev.get("type", ""), "•")
            when = ev.get("time", "")
            impacts = ", ".join(ev.get("impact", []))
            st.markdown(
                f"{icon} **{ev.get('date')}** {when} — {ev.get('title')}"
                + (f"<br><span style='font-size:0.75em;color:gray'>영향: {impacts}</span>" if impacts else ""),
                unsafe_allow_html=True,
            )
        st.markdown("")

    st.divider()
    with st.expander("➕ 이벤트 추가"):
        with st.form("add_event"):
            ev_date = st.text_input("날짜 (YYYY-MM-DD)", mi.today_str())
            ev_title = st.text_input("제목")
            ev_type = st.selectbox("유형", list(events_mod.TYPE_ICON.keys()))
            ev_impact = st.text_input("영향 지표 (쉼표 구분)", "미 10년물, 내일 점수")
            if st.form_submit_button("추가"):
                try:
                    date.fromisoformat(ev_date)
                    all_events = events_mod.load_events()
                    all_events.append({
                        "date": ev_date, "title": ev_title, "type": ev_type,
                        "impact": [s.strip() for s in ev_impact.split(",") if s.strip()],
                    })
                    import json
                    from pathlib import Path
                    p = Path("data/events.json")
                    p.write_text(
                        json.dumps({"events": all_events}, ensure_ascii=False, indent=2),
                        encoding="utf-8",
                    )
                    st.success("이벤트 추가 완료")
                    st.rerun()
                except ValueError:
                    st.error("날짜 형식을 YYYY-MM-DD로 입력하세요.")

# ---------------------------------------------------------------- 푸터
st.divider()
st.caption(
    "⚠️ 상관은 인과가 아닙니다. 2026년 고점 9,385 → 5개월 반토막은 전망치의 한계를 보여준 사례입니다. "
    "본 대시보드는 칼럼의 관찰 규칙을 정량화한 참고 도구이며 투자 자문이 아닙니다. "
    "투자의 최종 책임은 투자자 본인에게 있습니다."
)
