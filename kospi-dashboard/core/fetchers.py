"""yfinance 기반 시장 데이터 수집 모듈.

Streamlit 캐시와 분리하기 위해 순수 함수로만 구성했다.
호출 실패 시 예외를 던지지 않고 error 필드를 채워 반환한다 —
오프라인이어도 나머지 카드와 점수는 동작해야 하기 때문이다.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import pandas as pd
import yfinance as yf

# 표시명 → yfinance 티커. ^TNX는 CBOE 특성상 수치가 10배수이므로 scale로 보정한다.
TICKERS: dict[str, dict[str, Any]] = {
    "sox":    {"ticker": "^SOX",    "name": "SOX (필라델피아 반도체)", "scale": 1.0,  "unit": "pt"},
    "nasdaq": {"ticker": "^IXIC",   "name": "나스닥",                  "scale": 1.0,  "unit": "pt"},
    "sp500":  {"ticker": "^GSPC",   "name": "S&P500",                  "scale": 1.0,  "unit": "pt"},
    "fx":     {"ticker": "USDKRW=X", "name": "원/달러 환율",            "scale": 1.0,  "unit": "원"},
    "us10y":  {"ticker": "^TNX",    "name": "미 10년물",               "scale": 1.0,  "unit": "%"},
    "wti":    {"ticker": "CL=F",    "name": "WTI 유가",                "scale": 1.0,  "unit": "달러"},
    "kospi":  {"ticker": "^KS11",   "name": "코스피",                  "scale": 1.0,  "unit": "pt"},
    "kosdaq": {"ticker": "^KQ11",   "name": "코스닥",                  "scale": 1.0,  "unit": "pt"},
    "vix":    {"ticker": "^VIX",    "name": "VIX",                     "scale": 1.0,  "unit": "pt"},
}

HIST_PERIOD = "3mo"


def fetch_quotes() -> tuple[dict[str, dict[str, Any]], dict[str, pd.Series]]:
    """전체 지표의 최신 스냅샷과 3개월 종가 시계열을 수집한다.

    Returns:
        quotes: {key: {name, price, prev_close, chg, chg_pct, unit, scale, updated, error}}
        histories: {key: 종가 Series (index=날짜)}
    """
    quotes: dict[str, dict[str, Any]] = {}
    histories: dict[str, pd.Series] = {}

    for key, meta in TICKERS.items():
        quote = {
            "name": meta["name"], "unit": meta["unit"], "scale": meta["scale"],
            "price": None, "prev_close": None, "chg": None, "chg_pct": None,
            "updated": None, "error": None,
        }
        try:
            hist = yf.Ticker(meta["ticker"]).history(
                period=HIST_PERIOD, interval="1d", auto_adjust=True
            )
            closes = hist["Close"].dropna() * meta["scale"]
            # ^TNX 단위 자동 보정: 전통적으로 10배수(4.9% → 49.0)로 오지만,
            # 데이터 소스에 따라 이미 퍼센트(≈5.0)로 오는 경우가 있다.
            # 20%를 넘는 수치는 물리적으로 10배수 값이므로 그때만 1/10으로 환산한다.
            if key == "us10y" and len(closes) and float(closes.iloc[-1]) > 20:
                closes = closes * 0.1
            if len(closes) >= 2:
                last_idx = closes.index[-1]
                price = float(closes.iloc[-1])
                prev = float(closes.iloc[-2])
                chg = price - prev
                quote.update(
                    price=round(price, 2),
                    prev_close=round(prev, 2),
                    chg=round(chg, 2),
                    chg_pct=round(chg / prev * 100, 2) if prev else None,
                    updated=last_idx.strftime("%Y-%m-%d"),
                )
                histories[key] = closes
            else:
                quote["error"] = "데이터 부족"
        except Exception as exc:  # noqa: BLE001 — 오프라인 내성이 목적
            quote["error"] = f"조회 실패: {exc}"
        quotes[key] = quote

    return quotes, histories


def now_kst() -> datetime:
    return datetime.now(timezone(timedelta(hours=9)))
