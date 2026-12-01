import datetime as dt
import html
import re
import unicodedata
from typing import List, Dict

import numpy as np
import pandas as pd
import plotly.graph_objs as go
import streamlit as st
import yfinance as yf

import json
import os
import uuid
import scipy.stats as stats

PORTFOLIO_FILE = "portfolio.json"

def load_portfolio():
    if os.path.exists(PORTFOLIO_FILE):
        try:
            with open(PORTFOLIO_FILE, "r", encoding="utf-8") as f:
                cards = json.load(f)
                for c in cards:
                    if "id" not in c:
                        c["id"] = str(uuid.uuid4())
                return cards
        except:
            pass
    return None

def save_portfolio(cards):
    try:
        with open(PORTFOLIO_FILE, "w", encoding="utf-8") as f:
            json.dump(cards, f, ensure_ascii=False, indent=2)
    except:
        pass

TAX_BADGE_CSS = """
<style>
/* Remove default margin/padding from markdown paragraphs */
div[data-testid="stMarkdownContainer"] p {
    margin: 0 !important;
    padding: 0 !important;
}

/* --- FLEX ROW LAYOUT FOR NAME + BADGE + SELECTBOX --- */
div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) {
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: flex-start !important;
    flex-wrap: nowrap !important;
    gap: 8px !important;
}
div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) > div {
    margin: 0 !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
}
div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) div[data-testid="element-container"] {
    margin: 0 !important;
    padding: 0 !important;
}
div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) > :nth-child(1) {
    flex: 0 1 auto !important;
    min-width: 0 !important;
    width: auto !important;
}
div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) > :nth-child(1) * {
    min-width: 0 !important;
}
div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) div[data-testid="stMarkdownContainer"] {
    margin: 0 !important;
    padding: 0 !important;
}
div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) > :nth-child(2) {
    flex: 0 0 auto !important;
    width: max-content !important;
}
div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) div[data-testid="stSelectbox"] {
    width: max-content !important;
    min-height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
}
div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) div[data-testid="stWidgetLabel"] {
    display: none !important;
}

/* Style the selectbox */

div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) div[data-baseweb="select"] > div:nth-child(1) {
    background-color: #fef3c7 !important;
    border: none !important;
    border-radius: 4px !important;
    padding: 0 6px !important;
    min-height: 28px !important;
    height: 28px !important;
    display: flex !important;
    align-items: center !important;
    box-sizing: border-box !important;
    cursor: pointer !important;
    box-shadow: none !important;
    outline: none !important;
}

div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) div[data-baseweb="select"] > div:nth-child(1) > div {
    color: #92400e !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    padding: 0 !important;
    margin: 0 !important;
}

div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) div[data-baseweb="select"] svg {
    fill: #92400e !important;
    width: 14px !important;
    height: 14px !important;
}

div[data-baseweb="popover"] ul {
    width: max-content !important;
    min-width: 140px !important;
}
div[data-baseweb="popover"] ul li {
    font-size: 0.8rem !important;
}
div[data-baseweb="popover"] ul li span {
    text-overflow: unset !important;
    white-space: nowrap !important;
    overflow: visible !important;
}
div[data-testid="stVerticalBlock"]:has(.tax-badge-row):not(:has(div[data-testid="stVerticalBlock"] .tax-badge-row)) div[data-baseweb="select"] input {
    caret-color: transparent !important;
}

/* --- MOBILE RESPONSIVE HELPERS & MEDIA QUERIES (PC 100% 유지, 모바일 <= 768px 최적화) --- */
.mob-only-label {
    display: none;
}
div[data-testid="stElementContainer"]:has(.mob-only-label),
div[data-testid="element-container"]:has(.mob-only-label) {
    display: none !important;
}
.pc-only-label {
    display: block;
}
.table-scroll-wrap {
    width: 100%;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
}
.port-metric-box {
    text-align: right;
}

/* 휴지통(삭제) 버튼: 바깥 테두리·박스 완전 제거 및 컬럼 정중앙 정렬 */
div[data-testid="stHorizontalBlock"] button[kind="tertiary"],
div[data-testid="stHorizontalBlock"] button[data-testid="stBaseButton-tertiary"] {
    border: none !important;
    background: transparent !important;
    box-shadow: none !important;
    padding: 0 !important;
    min-height: 38px !important;
    width: 100% !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    opacity: 0.65;
    transition: opacity 0.15s ease, transform 0.15s ease;
}
div[data-testid="stHorizontalBlock"] button[kind="tertiary"]:hover,
div[data-testid="stHorizontalBlock"] button[data-testid="stBaseButton-tertiary"]:hover {
    opacity: 1 !important;
    background: rgba(239, 68, 68, 0.08) !important;
    border-radius: 6px !important;
    transform: scale(1.08);
}

/* 숫자 입력창 3자리 콤마(,) 오버레이 스타일 (포커스 아닐 때 천단위 콤마 표시, 클릭/입력 시 원본 노출) */
div[data-testid="stNumberInput"] div[data-baseweb="base-input"] {
    position: relative !important;
}
div[data-testid="stNumberInput"] input.st-comma-active:not(:focus) {
    color: transparent !important;
    -webkit-text-fill-color: transparent !important;
}
.st-comma-overlay {
    position: absolute;
    left: 12px;
    right: 4px;
    top: 50%;
    transform: translateY(-50%);
    pointer-events: none;
    color: #0f172a;
    font-size: 0.95rem;
    font-weight: 400;
    font-family: inherit;
    white-space: nowrap;
    overflow: hidden;
    user-select: none;
}
div[data-testid="stNumberInput"] input:focus + .st-comma-overlay {
    display: none !important;
}

/* 빠른 종목 선택 바 버튼: 절대 줄바꿈되지 않고 항상 1줄(동일 높이 38px)로 깔끔하게 유지 */
div[data-testid="stHorizontalBlock"]:has(.single-line-btn-row) button,
div[data-testid="stVerticalBlock"]:has(.single-line-btn-box) div[data-testid="stHorizontalBlock"] button {
    height: 36px !important;
    min-height: 36px !important;
    max-height: 36px !important;
    padding: 0 8px !important;
    white-space: nowrap !important;
    overflow: hidden !important;
}
div[data-testid="stHorizontalBlock"]:has(.single-line-btn-row) button div[data-testid="stMarkdownContainer"],
div[data-testid="stHorizontalBlock"]:has(.single-line-btn-row) button p,
div[data-testid="stVerticalBlock"]:has(.single-line-btn-box) div[data-testid="stHorizontalBlock"] button div[data-testid="stMarkdownContainer"],
div[data-testid="stVerticalBlock"]:has(.single-line-btn-box) div[data-testid="stHorizontalBlock"] button p {
    white-space: nowrap !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
    display: block !important;
    width: 100% !important;
    margin: 0 !important;
    font-size: 0.82rem !important;
    line-height: 34px !important;
}

/* 포트폴리오 상단 총 평가 자산 요약 배너 및 카드 내부 지표 그리드 (반응형 대응) */
.top-port-banner {
    display: grid;
    grid-template-columns: 1.25fr 1.35fr 1fr 1.25fr 0.9fr;
    gap: 12px;
    align-items: stretch;
}
.top-port-banner-notax {
    display: grid;
    grid-template-columns: 1.4fr 1.5fr 1.1fr;
    gap: 12px;
    align-items: stretch;
}
.port-card-metrics-4 {
    display: grid;
    grid-template-columns: 1.15fr 1.15fr 0.85fr 0.85fr;
    gap: 8px;
}
.port-card-metrics-3 {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
}

/* 주요 시장 지표 & 매수 타이밍 포착 요약 카드: 동일 높이(큰 박스 기준) + 대칭 상하 여백 */
.market-card-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    grid-auto-rows: 1fr;
    gap: 12px;
    align-items: stretch;
    margin-bottom: 12px;
}
.market-card {
    background: #ffffff;
    border: 1px solid rgba(49, 51, 63, 0.2);
    border-radius: 0.5rem;
    padding: 15px 16px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    box-sizing: border-box;
    min-width: 0;
}
.timing-metric-grid {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    grid-auto-rows: 1fr;
    gap: 12px;
    align-items: stretch;
    margin-bottom: 14px;
}
.timing-metric-card {
    background: #ffffff;
    border: 1px solid rgba(49, 51, 63, 0.2);
    border-radius: 0.5rem;
    padding: 15px 16px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    gap: 6px;
    box-sizing: border-box;
    min-width: 0;
}

/* 모든 Plotly 차트: 모바일/터치 기기에서 한 손가락 상하 스와이프 스크롤 + 두 손가락 핀치 확대/축소(이미지처럼) 동시 지원 */
.js-plotly-plot,
.js-plotly-plot .plot-container,
.js-plotly-plot .svg-container,
.js-plotly-plot svg,
.js-plotly-plot .draglayer,
.js-plotly-plot .nsewdrag {
    touch-action: pan-y pinch-zoom !important;
}
@media (max-width: 768px), (hover: none) and (pointer: coarse) {
    .js-plotly-plot .modebar-container {
        display: none !important;
    }
    .js-plotly-plot .draglayer,
    .js-plotly-plot .nsewdrag,
    .js-plotly-plot .cursor-crosshair,
    .js-plotly-plot .cursor-ew-resize,
    .js-plotly-plot .cursor-ns-resize {
        pointer-events: none !important;
        touch-action: pan-y pinch-zoom !important;
    }
    .js-plotly-plot .main-svg {
        touch-action: pan-y pinch-zoom !important;
    }
}

/* --- 태블릿 및 창 축소(절반 화면 <= 1180px) 반응형 레이아웃 보완 --- */
@media (max-width: 1180px) {
    /* 1. 주요 시장 지표 4열 -> 2열(2x2) 전환하여 지표명('나스...', '원/달러...') 잘림 및 숫자 겹침 원천 방지 */
    .market-card-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: 10px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.market-card-marker) {
        display: grid !important;
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: 10px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.market-card-marker) > div[data-testid="column"],
    div[data-testid="stHorizontalBlock"]:has(.market-card-marker) > div[data-testid="stColumn"] {
        width: 100% !important;
        min-width: 0 !important;
        flex: unset !important;
    }
    /* 2. 포트폴리오 상단 총 평가 자산 배너: 상단 2칸(총평가자산 | 세후순수익) + 하단 3칸(매수원금 | 세전수익 | 예상세금) 2단 그리드로 자동 전환 */
    .top-port-banner {
        grid-template-columns: repeat(6, minmax(0, 1fr)) !important;
    }
    .top-port-banner > div:nth-child(1) {
        grid-column: span 3 !important;
        border-bottom: 1px dashed #e2e8f0;
        padding-bottom: 8px;
    }
    .top-port-banner > div:nth-child(2) {
        grid-column: span 3 !important;
        border-right: none !important;
        border-bottom: 1px dashed #e2e8f0;
        padding-bottom: 8px;
    }
    .top-port-banner > div:nth-child(3),
    .top-port-banner > div:nth-child(4),
    .top-port-banner > div:nth-child(5) {
        grid-column: span 2 !important;
    }
    /* 3. 포트폴리오 좌측 개별 종목 카드 내부 4열 지표 -> 2x2 격자로 자동 전환하여 '원' 줄바꿈 및 세금 라벨 겹침 방지 */
    .port-card-metrics-4 {
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    }
    /* 4. 매수 타이밍 포착 하단 5개 요약 카드 -> 화면 폭에 맞춰 자동 줄바꿈 그리드 전환 */
    .timing-metric-grid {
        grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)) !important;
        gap: 10px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.metric-card-marker) {
        display: grid !important;
        grid-template-columns: repeat(auto-fit, minmax(155px, 1fr)) !important;
        gap: 10px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.metric-card-marker) > div[data-testid="column"],
    div[data-testid="stHorizontalBlock"]:has(.metric-card-marker) > div[data-testid="stColumn"] {
        width: 100% !important;
        min-width: 0 !important;
        flex: unset !important;
    }
}

/* 창을 더 좁혔을 때(<= 980px): 3열 백테스팅 비교 카드 및 3열 MDD 비교 카드를 1열로 세로 배치하여 우측 글자 잘림 완전 차단 */
@media (max-width: 980px) {
    div[data-testid="stHorizontalBlock"]:has(.sim-result-card),
    div[data-testid="stHorizontalBlock"]:has(.mdd-result-card) {
        display: grid !important;
        grid-template-columns: minmax(0, 1fr) !important;
        gap: 12px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.sim-result-card) > div[data-testid="column"],
    div[data-testid="stHorizontalBlock"]:has(.sim-result-card) > div[data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:has(.mdd-result-card) > div[data-testid="column"],
    div[data-testid="stHorizontalBlock"]:has(.mdd-result-card) > div[data-testid="stColumn"] {
        width: 100% !important;
        min-width: 0 !important;
        flex: unset !important;
    }
}

@media (max-width: 768px) {
    .mob-only-label {
        display: block !important;
    }
    div[data-testid="stElementContainer"]:has(.mob-only-label),
    div[data-testid="element-container"]:has(.mob-only-label) {
        display: block !important;
    }
    .pc-only-label {
        display: none !important;
    }
    div[data-testid="stElementContainer"]:has(.pc-only-label),
    div[data-testid="element-container"]:has(.pc-only-label) {
        display: none !important;
    }
    /* 1. 상단 주요 시장 지표 카드 및 요약 지표 카드: 모바일에서 2열(2x2) 바둑판 그리드 배치 */
    .market-card-grid,
    .timing-metric-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: 8px !important;
    }
    .market-card,
    .timing-metric-card {
        padding: 12px 13px !important;
    }
    /* 모바일 2열 시장 지표 카드: 지표명이 배지에 밀려 '...'으로 잘리지 않도록 1줄 지표명 / 2줄 배지로 분리 (PC는 기존 1줄 유지) */
    .market-card-marker {
        flex-direction: column !important;
        align-items: flex-start !important;
        gap: 4px !important;
    }
    .market-card-marker > span:first-child {
        width: 100% !important;
        font-size: 0.88rem !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.market-card-marker),
    div[data-testid="stHorizontalBlock"]:has(.metric-card-marker) {
        display: grid !important;
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: 8px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.market-card-marker) > div[data-testid="column"],
    div[data-testid="stHorizontalBlock"]:has(.market-card-marker) > div[data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:has(.metric-card-marker) > div[data-testid="column"],
    div[data-testid="stHorizontalBlock"]:has(.metric-card-marker) > div[data-testid="stColumn"] {
        width: 100% !important;
        min-width: 0 !important;
        flex: unset !important;
    }
    /* 모바일에서 총 평가 자산 배너: 상단 1열씩 큼직하게 + 하단 박스 정렬 */
    .top-port-banner,
    .top-port-banner-notax {
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    }
    .top-port-banner > div:nth-child(1),
    .top-port-banner > div:nth-child(2),
    .top-port-banner-notax > div:nth-child(1),
    .top-port-banner-notax > div:nth-child(2) {
        grid-column: 1 / -1 !important;
        border-right: none !important;
        border-bottom: 1px dashed #e2e8f0;
        padding-bottom: 8px;
    }
    .top-port-banner > div:nth-child(3),
    .top-port-banner > div:nth-child(4) {
        grid-column: span 1 !important;
    }
    .top-port-banner > div:nth-child(5),
    .top-port-banner-notax > div:nth-child(3) {
        grid-column: 1 / -1 !important;
    }
    /* 2. 개별 자산 상세 카드 */
    div[data-testid="stHorizontalBlock"]:has(.asset-detail-row-marker) > div[data-testid="column"]:first-child,
    div[data-testid="stHorizontalBlock"]:has(.asset-detail-row-marker) > div[data-testid="stColumn"]:first-child {
        grid-column: 1 / -1 !important;
    }
    /* 3. 포트폴리오 우측 정렬 숫자들을 모바일에서는 깔끔한 좌측 정렬 카드 박스로 변환 */
    .port-metric-box {
        text-align: left !important;
        background: #f8fafc;
        padding: 8px 10px;
        border-radius: 6px;
        border: 1px solid #e2e8f0;
    }
    /* 4. 모바일 2열 카드 내부 숫자 폰트 크기 미세 조정 (시인성 확보 및 잘림 방지) */
    .market-card-val {
        font-size: 1.30rem !important;
    }
    .metric-card-val {
        font-size: 1.22rem !important;
    }
}
</style>
"""

SETTINGS_FILE = "settings.json"

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {}

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except:
        pass

def sync_settings():
    _settings = load_settings()
    keys_to_sync = [
        "cmp_1", "cmp_2", "cmp_3", "cmp_start", "cmp_period_preset", "cmp_chart_mode",
        "sim_t1", "sim_t2", "sim_t3", "sim_type", "sim_amount", "sim_amount_usd", "sim_start",
        "sim_apply_tax", "sim_currency_mode", "port_usd_view",
        "timing_ticker", "c_ind_ticker", "c_ind_preset", "c_ind_lookback",
        "market_dash_view", "ci_chart_mode"
    ]
    updated = False
    for k in keys_to_sync:
        if k in st.session_state:
            val = st.session_state[k]
            if isinstance(val, dt.date):
                val = val.isoformat()
            if _settings.get(k) != val:
                _settings[k] = val
                updated = True
    if updated:
        save_settings(_settings)


def _fmt_kr_axis_num(v: float) -> str:
    """차트 축 숫자를 깔끔한 한국어 단위(천/만/억)로 짧게 포맷합니다."""
    if v == 0:
        return "0"
    sign = "-" if v < 0 else ""
    av = abs(float(v))

    def _trim(num: float, decimals: int = 1) -> str:
        s = f"{num:.{decimals}f}"
        if "." in s:
            s = s.rstrip("0").rstrip(".")
        return s

    if av >= 1e8:
        return f"{sign}{_trim(av / 1e8, 1)}억"
    if av >= 1e7:
        return f"{sign}{_trim(av / 1e7, 1)}천만"
    if av >= 1e5:
        return f"{sign}{_trim(av / 1e4, 0)}만"
    if av >= 1e4:
        return f"{sign}{_trim(av / 1e4, 1)}만"
    if av >= 1e3:
        return f"{sign}{_trim(av / 1e3, 1)}천"
    if av >= 10:
        return f"{sign}{av:,.0f}"
    return f"{sign}{_trim(av, 1)}"


def _build_korean_ticks(vmin: float, vmax: float, *, is_log: bool = False, n_ticks: int = 5):
    """PC·모바일 모두 동일하고 깔끔한 반올림 눈금(tickvals, ticktext)을 한국어 단위로 생성합니다."""
    import math
    if not np.isfinite(vmin) or not np.isfinite(vmax) or vmax <= vmin:
        return None, None
    if is_log:
        if vmin <= 0:
            vmin = max(vmax * 1e-4, 1e-4)
        lo_exp = int(math.floor(math.log10(vmin))) - 1
        hi_exp = int(math.ceil(math.log10(vmax))) + 1
        cands = []
        for exp in range(lo_exp, hi_exp + 1):
            base = 10.0 ** exp
            for m in (1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 7.0):
                val = m * base
                if vmin * 0.999 <= val <= vmax * 1.001:
                    cands.append(val)
        if len(cands) < 2:
            vals = [float(x) for x in np.geomspace(vmin, vmax, n_ticks)]
        else:
            targets = np.linspace(math.log10(vmin), math.log10(vmax), n_ticks)
            picked = []
            for t in targets:
                best = min(cands, key=lambda c: abs(math.log10(c) - t))
                if not picked or abs(math.log10(best) - math.log10(picked[-1])) > 0.08:
                    picked.append(best)
            vals = picked
        return vals, [_fmt_kr_axis_num(v) for v in vals]
    else:
        span = vmax - vmin
        raw_step = span / max(n_ticks - 1, 1)
        mag = 10.0 ** math.floor(math.log10(raw_step))
        norm = raw_step / mag
        if norm <= 1.2:
            step = 1.0 * mag
        elif norm <= 2.2:
            step = 2.0 * mag
        elif norm <= 3.0:
            step = 2.5 * mag
        elif norm <= 6.5:
            step = 5.0 * mag
        else:
            step = 10.0 * mag
        start = math.ceil((vmin - 1e-9) / step) * step
        vals = []
        cur = start
        while cur <= vmax + 1e-9 and len(vals) < 12:
            vals.append(0.0 if abs(cur) < step * 1e-9 else float(cur))
            cur += step
        if len(vals) < 2:
            vals = [float(x) for x in np.linspace(vmin, vmax, n_ticks)]
        return vals, [_fmt_kr_axis_num(v) for v in vals]


def render_plotly_chart(fig: go.Figure, *, allow_x_range: bool = False):
    """모든 Plotly 차트를 모바일 스와이프 확대 방지 및 부드러운 스크롤 설정으로 일괄 렌더링합니다."""
    fig.update_layout(dragmode=False)
    if not allow_x_range:
        fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    if getattr(fig.layout, "yaxis2", None) is not None:
        fig.update_layout(yaxis2=dict(fixedrange=True))

    chart_config = {
        "scrollZoom": False,
        "doubleClick": False,
        "displaylogo": False,
        "modeBarButtonsToRemove": [
            "zoom2d",
            "pan2d",
            "select2d",
            "lasso2d",
            "zoomIn2d",
            "zoomOut2d",
            "autoScale2d",
            "resetScale2d",
        ],
    }
    st.plotly_chart(fig, use_container_width=True, config=chart_config)


# -----------------------------
# 기본 티커 목록 / 한글 매핑
# -----------------------------

COMMON_TICKERS: List[str] = [
    # 미국 대형주 / ETF
    "AAPL",
    "MSFT",
    "TSLA",
    "AMZN",
    "GOOGL",
    "QQQ",
    "SPY",
    "SCHD",
    "VOO",
    # 한국 대표주
    "005930.KS",  # 삼성전자
    "000660.KS",  # SK하이닉스
    "035720.KS",  # 카카오
    "035420.KQ",  # 네이버(코스닥 예시)
]

KOREAN_TICKER_MAP: Dict[str, str] = {
    # 미국
    "애플": "AAPL",
    "마이크로소프트": "MSFT",
    "테슬라": "TSLA",
    "아마존": "AMZN",
    "구글": "GOOGL",
        "엔비디아": "NVDA",
        "메타": "META",
        "넷플릭스": "NFLX",
    "qqq": "QQQ",
    "QQQ": "QQQ",
    "나스닥100": "QQQ",
    "schd": "SCHD",
    "SCHD": "SCHD",
    # 한국
    "삼성전자": "005930.KS",
    "sk하이닉스": "000660.KS",
    "하이닉스": "000660.KS",
    "카카오": "035720.KS",
    "네이버": "035420.KS",
    "에코프로비엠": "247540.KQ",
    "kodex미국나스닥100(h)": "449190.KS",
    "kodex미국나스닥100h": "449190.KS",
    "449190": "449190.KS",
    "kodex미국나스닥100레버리지(합성h)": "409820.KS",
    "kodex미국나스닥100레버리지(합성 h)": "409820.KS",
    "kodex미국나스닥100레버리지": "409820.KS",
    "kodex미국나스닥100레버리지h": "409820.KS",
    "409820": "409820.KS",
    "kodex200": "069500.KS",
    "069500": "069500.KS",
    "kodex레버리지": "122630.KS",
    "122630": "122630.KS",
    "kodex인버스": "114800.KS",
    "114800": "114800.KS",
    "kodex200선물인버스2x": "252670.KS",
    "곱버스": "252670.KS",
    "252670": "252670.KS",
    "kodex코스닥150레버리지": "233740.KS",
    "233740": "233740.KS",
    "kodex코스닥150선물인버스": "251340.KS",
    "251340": "251340.KS",
    # 지수
    "코스피": "^KS11",
    "코스닥": "^KQ11",
    "나스닥": "^IXIC",
    "다우": "^DJI",
    "다우지수": "^DJI",
    "s&p500": "^GSPC",
    "S&P500": "^GSPC",
    "sp500": "^GSPC",
}

DISPLAY_NAME_MAP: Dict[str, str] = {
    "^KS11": "코스피",
    "^KQ11": "코스닥",
    "^IXIC": "나스닥",
    "^NDX": "나스닥 100",
    "^DJI": "다우지수",
    "^GSPC": "S&P 500",
    "USDKRW=X": "원/달러 환율",
    "GC=F": "금 (Gold)",
    "CL=F": "WTI 원유",
}


@st.cache_data(ttl=3600)
def search_naver_stock_code(name: str) -> str:
    """한글 종목명으로 네이버 증권 검색을 통해 6자리 티커 코드 또는 미국 주식 티커 찾기."""
    import requests
    import re
    if not name or not name.strip():
        return ""
    try:
        url = "https://ac.stock.naver.com/ac"
        params = {"q": name.strip(), "target": "stock"}
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, params=params, headers=headers, timeout=3)
        if res.status_code == 200:
            items = res.json().get("items", [])
            target_name = name.replace(" ", "").lower()
            for it in items:
                it_name = it.get("name", "").replace(" ", "").lower()
                if it_name == target_name:
                    code = it.get("code", "")
                    nation = it.get("nationCode", "")
                    type_cd = it.get("typeCode", "")
                    if nation == "KOR" or (code.isdigit() and len(code) == 6):
                        return f"{code}.KQ" if type_cd == "KOSDAQ" else f"{code}.KS"
                    return code.upper()
            if items:
                it = items[0]
                code = it.get("code", "")
                nation = it.get("nationCode", "")
                type_cd = it.get("typeCode", "")
                if nation == "KOR" or (code.isdigit() and len(code) == 6):
                    return f"{code}.KQ" if type_cd == "KOSDAQ" else f"{code}.KS"
                return code.upper()
    except Exception:
        pass
    return ""

def normalize_ticker(user_input: str) -> str:
    """사용자 입력을 yfinance용 티커로 정규화."""
    if not user_input:
        return ""
    raw = unicodedata.normalize("NFC", str(user_input))
    raw = re.sub(r"[\u200b\u200c\u200d\ufeff\xa0]", "", raw).strip()
    if not raw:
        return ""

    key = raw.replace(" ", "")
    lower = key.lower()

    # 한글/별칭 매핑 우선
    if key in KOREAN_TICKER_MAP:
        return KOREAN_TICKER_MAP[key]
    if lower in KOREAN_TICKER_MAP:
        return KOREAN_TICKER_MAP[lower]

    # "KODEX 미국나스닥100(H) 449190" 같이 숫자 코드가 포함된 입력 처리
    m = re.search(r"(\d{6})", key)
    if m:
        return f"{m.group(1)}.KS"

    # 알파벳/숫자만 있고 . 이 없으면 미국 종목으로 보고 대문자
    if "." not in key and all(ord(c) < 128 for c in key):
        return key.upper()

    # 한글이 포함된 경우 네이버 검색 시도
    if re.search(r'[가-힣]', key):
        code = search_naver_stock_code(key)
        if code:
            return code

    # 그 외는 그대로 사용 (이미 .KS / .KQ 등이 붙은 경우 등)
    return key


def ticker_candidates(user_input: str) -> List[str]:
    """입력값으로 시도할 티커 후보 목록 생성."""
    base = normalize_ticker(user_input)
    if not base:
        return []

    cands = [base]
    # 6자리 숫자 코드는 .KS/.KQ를 순차 시도
    pure = re.sub(r"\D", "", user_input or "")
    if len(pure) != 6:
        pure = re.sub(r"\D", "", base or "")
        
    if len(pure) == 6:
        for s in [f"{pure}.KS", f"{pure}.KQ"]:
            if s not in cands:
                cands.append(s)
    return cands


# -----------------------------
# 유틸 함수들
# -----------------------------

@st.cache_data(ttl=300)
def fetch_price_history(ticker: str, start: dt.date, end: dt.date) -> pd.DataFrame:
    """yfinance로 가격 데이터 가져오기 (일봉 종가 기준, end 날짜 당일 포함)."""
    end_inclusive = end + dt.timedelta(days=1)
    for cand in ticker_candidates(ticker):
        try:
            data = yf.download(
                cand,
                start=start,
                end=end_inclusive,
                interval="1d",
                auto_adjust=True,
                progress=False,
            )
        except Exception:
            continue
            
        if data.empty:
            continue

        # yfinance 버전에 따라 단일 티커도 MultiIndex 컬럼일 수 있음.
        close_series = None
        if "Close" in data.columns:
            close_series = data["Close"]
        elif isinstance(data.columns, pd.MultiIndex):
            for col in data.columns:
                if col[0] == "Close":
                    close_series = data[col]
                    break

        if close_series is not None:
            if isinstance(close_series, pd.Series):
                close_df = close_series.to_frame(name="close")
            elif isinstance(close_series, pd.DataFrame):
                close_df = close_series.iloc[:, [0]].copy()
                close_df.columns = ["close"]
            else:
                close_df = pd.DataFrame({"close": close_series}, index=data.index)
            return close_df.dropna()
    return pd.DataFrame()


@st.cache_data(ttl=300)
def fetch_backtest_history(ticker: str, start: dt.date, end: dt.date) -> pd.DataFrame:
    """백테스팅 전용: 액면분할만 반영된 순수 주가(close)와 1주당 현금 배당금(div) 시계열을 함께 조회합니다."""
    end_inclusive = end + dt.timedelta(days=1)
    for cand in ticker_candidates(ticker):
        try:
            hist = yf.Ticker(cand).history(
                start=start,
                end=end_inclusive,
                interval="1d",
                auto_adjust=False,
                actions=True,
            )
        except Exception:
            continue

        if hist.empty or "Close" not in hist.columns:
            continue

        close_s = hist["Close"].iloc[:, 0] if isinstance(hist["Close"], pd.DataFrame) else hist["Close"]
        if "Dividends" in hist.columns:
            div_s = hist["Dividends"].iloc[:, 0] if isinstance(hist["Dividends"], pd.DataFrame) else hist["Dividends"]
            div_s = div_s.fillna(0.0)
        else:
            div_s = pd.Series(0.0, index=hist.index)

        out_df = pd.DataFrame({"close": close_s, "div": div_s}, index=hist.index).dropna(subset=["close"])
        if not out_df.empty:
            out_df.index = pd.to_datetime(out_df.index).tz_localize(None)
            return out_df
    return fetch_price_history(ticker, start, end)


@st.cache_data(ttl=60)
def fetch_latest_quote(ticker: str) -> Dict:
    """현재가 및 전일 대비 정보 (실시간)."""
    for cand in ticker_candidates(ticker):
        ticker_obj = yf.Ticker(cand)
        
        # 1. fast_info를 통한 실시간 가격 조회 시도
        try:
            f_info = ticker_obj.fast_info
            latest = float(f_info['lastPrice'])
            prev = float(f_info['previousClose'])
            if latest > 0 and prev > 0:
                change = latest - prev
                change_pct = (change / prev * 100)
                return {
                    "symbol": cand,
                    "price": latest,
                    "change": change,
                    "change_pct": change_pct,
                }
        except Exception:
            pass

        # 2. 실패시 history를 통한 일봉 데이터 조회 (대체 수단)
        try:
            # 일부 한국 ETF/종목은 2일 데이터가 비어오는 경우가 있어 기간을 넉넉히 조회
            info = ticker_obj.history(period="1mo", interval="1d", auto_adjust=True)
        except Exception:
            continue
        if info.empty or "Close" not in info.columns:
            continue
        close = info["Close"].dropna()
        if close.empty:
            continue
        latest = float(close.iloc[-1])
        prev = float(close.iloc[-2]) if len(close) > 1 else latest
        change = latest - prev
        change_pct = (change / prev * 100) if prev != 0 else 0.0
        return {
            "symbol": cand,
            "price": latest,
            "change": change,
            "change_pct": change_pct,
        }
    return {}


def get_naver_stock_name(ticker: str) -> str:
    """네이버 증권에서 한글 종목명을 가져옵니다."""
    pure_code = re.sub(r"\D", "", str(ticker))
    if len(pure_code) != 6:
        return ""
    try:
        import requests
        url = "https://ac.stock.naver.com/ac"
        params = {"q": pure_code, "target": "stock"}
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, params=params, headers=headers, timeout=3)
        if res.status_code == 200:
            items = res.json().get("items", [])
            for it in items:
                if it.get("code") == pure_code:
                    return it.get("name", "").strip()
            if items:
                return items[0].get("name", "").strip()
    except Exception:
        pass
    return ""

@st.cache_data(ttl=3600)
def fetch_symbol_name(ticker: str) -> str:
    """가능하면 사람이 읽기 쉬운 종목명 반환 (한국=종목명, 미국=티커)."""
    norm = normalize_ticker(ticker)
    if not norm:
        return ticker
        
    if norm.upper() in DISPLAY_NAME_MAP:
        return DISPLAY_NAME_MAP[norm.upper()]
        
    # 한국 종목(6자리 숫자)인 경우 네이버에서 조회
    if re.search(r"\d{6}", norm):
        kr_name = get_naver_stock_name(norm)
        if kr_name:
            return kr_name
            
    # 그 외(주로 미국 주식)는 티커 앞부분만 반환
    return norm.split('.')[0] if norm else ticker


def compute_cumulative_return(prices: pd.Series) -> pd.Series:
    """누적 수익률 (첫날을 0% 기준)."""
    if prices.empty:
        return prices
    return prices / prices.iloc[0] - 1.0


def compute_drawdown(prices: pd.Series) -> pd.Series:
    """드로우다운 시계열 계산."""
    if prices.empty:
        return prices
    running_max = prices.cummax()
    drawdown = prices / running_max - 1.0
    return drawdown


def calculate_c_indicator(raw_ticker: str = "^NDX", lookback_years: Optional[int] = 30) -> dict:
    """CI 지수 계산 (lookback_years 지정 시 최근 N년 데이터를 기준으로 로그선형 회귀 추세 산출)"""
    norm_ticker = normalize_ticker(raw_ticker)
    if not norm_ticker:
        return {"error": "올바른 종목을 입력해주세요."}
    display_name = fetch_symbol_name(norm_ticker)
    
    data = yf.download(norm_ticker, period="max", progress=False)
    if data.empty or "Close" not in data.columns:
        return {"error": f"'{display_name}' ({norm_ticker}) 데이터를 불러올 수 없습니다."}
        
    close = data["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    close = close.dropna().copy()
    
    if len(close) < 20:
        return {"error": "데이터가 충분하지 않습니다."}

    # 실시간 최신가(fast_info)가 있으면 마지막 종가에 즉시 반영
    live_q = fetch_latest_quote(norm_ticker)
    if live_q and float(live_q.get("price", 0)) > 0:
        close.iloc[-1] = float(live_q["price"])

    full_start_date = close.index[0].date()
    if lookback_years is not None and lookback_years > 0:
        cutoff_ts = close.index[-1] - pd.DateOffset(years=lookback_years)
        sliced = close[close.index >= cutoff_ts]
        if len(sliced) >= 252:
            close = sliced

    start_date = close.index[0].date()

    log_returns = np.log(close / close.shift(1)).dropna()
    sigma = float(log_returns.std())
    
    t_array = np.arange(1, len(close) + 1)
    log_prices = np.log(close.values)
    slope, intercept, r_value, p_value, std_err = stats.linregress(t_array, log_prices)
    residuals = log_prices - (intercept + slope * t_array)
    sigma_reg = float(np.std(residuals))

    # 사용자의 지적대로 첫 날의 가격(폭락/폭등장일 수 있음)을 기준(S0)으로 잡는 오류를 방지하기 위해,
    # 30년 전체의 '중앙 추세선'이 가리키는 이론적 시작점(Fitted S0)을 복리 시뮬레이션의 기준일로 설정합니다.
    S0 = float(np.exp(intercept))
    # 추세선(Median)과의 오차를 없애기 위해 기하평균수익률(mu)도 회귀 기울기(slope)로 일치시킵니다.
    mu = float(slope)

    current_price = float(close.iloc[-1])
    t = len(close)
    
    # 몬테카를로 시뮬레이션 대신 수학적 엄밀해(정규분포 CDF)를 사용하여 오차 제거 및 속도 최적화
    median_price = float(S0 * np.exp(mu * t))
    Z_current = (np.log(current_price / S0) - mu * t) / (sigma * np.sqrt(t))
    percentile = float(stats.norm.cdf(Z_current) * 100)
    ci_val = 100.0 - percentile
    
    if ci_val <= 25:
        status = "초고위험"
        color = "#d32f2f"
    elif ci_val <= 37.5:
        status = "지나친 고평가 구간"
        color = "#ef5350"
    elif ci_val <= 45:
        status = "약간의 고평가 구간"
        color = "#e57373"
    elif ci_val <= 55:
        status = "확률상 적정범위"
        color = "#2e7d32"
    elif ci_val <= 62.5:
        status = "약간의 저평가 구간"
        color = "#64b5f6"
    elif ci_val <= 75:
        status = "지나친 저평가 구간"
        color = "#1e88e5"
    else:
        status = "초저평가"
        color = "#1976d2"
        
    t_fut = t + 21
    gbm_fut = S0 * np.exp(mu * t_fut)
    reg_fut = np.exp(intercept + slope * t_fut)
        
    t_future = np.log(current_price / S0) / mu
    wait_years = float((t_future - t) / 252.0) # 1년을 252 거래일로 가정

    return {
        "display_name": display_name,
        "norm_ticker": norm_ticker,
        "current_price": current_price,
        "median_price": median_price,
        "percentile": percentile,
        "ci_val": ci_val,
        "status": status,
        "color": color,
        "S0": S0,
        "mu": mu,
        "sigma": sigma,
        "t": int(t),
        "start_date": start_date,
        "full_start_date": full_start_date,
        "lookback_years": lookback_years,
        "slope": float(slope),
        "intercept": float(intercept),
        "sigma_reg": sigma_reg,
        "reg_fut": float(reg_fut),
        "wait_years": wait_years
    }


def format_change_text(change: float, change_pct: float) -> str:
    arrow = "▲" if change > 0 else "▼" if change < 0 else "-"
    return f"{arrow} {change:,.2f} ({change_pct:+.2f}%)"


def is_korean_listed_ticker(ticker: str) -> bool:
    """코스피/코스닥 등 한국 상장으로 간주 (yfinance 티커 규칙)."""
    t = ticker.upper()
    return t.endswith(".KS") or t.endswith(".KQ")


def infer_tax_type(ticker: str, display_name: str = "") -> str:
    """종목 코드와 종목명을 기반으로 일반 계좌의 기본 세금 유형을 자동 추론합니다."""
    kr = is_korean_listed_ticker(ticker)
    if not kr:
        return "미국직투(22%)"

    name_upper = display_name.upper()
    name_lower = display_name.lower()
    etf_brands = ["KODEX", "TIGER", "ACE", "SOL", "KBSTAR", "RISE", "HANARO", "KOSEF", "ARIRANG", "PLUS", "TIMEFOLIO", "WOORI", "ETF", "UNICORN", "KOACT", "히어로즈", "마이티"]
    is_etf = any(b in name_upper for b in etf_brands)
    if not is_etf:
        try:
            info = yf.Ticker(ticker).info
            is_etf = (info.get("quoteType", "EQUITY") == "ETF")
        except Exception:
            is_etf = False

    if is_etf:
        # 국내 상장 해외지수·파생(레버리지/인버스/선물)·원자재·채권 ETF는 배당소득세(15.4%) 과세 대상
        taxable_etf_keywords = [
            "미국", "나스닥", "s&p", "글로벌", "차이나", "중국", "인도", "베트남", "유로", "일본", "항셍", "다우", "선진국", "신흥국",
            "선물", "레버리지", "인버스", "합성", "골드", "금선물", "은선물", "원유", "구리", "채권", "국채", "회사채", "금리", "머니마켓", "cd", "kofr", "달러", "엔선물", "커버드콜", "배당다우"
        ]
        if any(kw in name_lower for kw in taxable_etf_keywords):
            return "해외ETF(15.4%)"
        return "국내주식(비과세)"

    return "국내주식(비과세)"


def resolve_account_tax_type(account_choice: str, ticker: str, display_name: str = "") -> str:
    """계좌 구분(일반 / ISA / 연금)과 종목의 상장 국가·유형에 따라 실제 세법상 적용 가능한 세금 유형을 반환합니다."""
    # 1. 미국 직투 종목(해외 상장)은 국내 ISA나 연금저축·IRP 계좌에서 매수할 수 없으므로 항상 일반 해외주식(22%) 적용
    if not is_korean_listed_ticker(ticker):
        return "미국직투(22%)"

    # 2. 국내 상장 종목
    base_tax = infer_tax_type(ticker, display_name)
    acc = str(account_choice or "").strip()
    if "ISA" in acc:
        # 국내상장 해외ETF/파생ETF 등은 ISA에서 200만 원 비과세 후 9.9% 분리과세 혜택을 받음
        # 반면 국내 개별 주식(삼성전자, SK하이닉스 등) 및 국내주식형 ETF의 매매차익은 ISA에서도 원래 비과세(0%)임
        if base_tax == "해외ETF(15.4%)":
            return "ISA(9.9%)"
        return "국내주식(비과세)"
    elif "연금" in acc or "IRP" in acc:
        # 연금저축·IRP 계좌에서는 개별 주식을 매수할 수 없고 국내 상장 ETF만 매수 가능 (인출 시 5.5% 연금소득세)
        name_upper = display_name.upper()
        etf_brands = ["KODEX", "TIGER", "ACE", "SOL", "KBSTAR", "RISE", "HANARO", "KOSEF", "ARIRANG", "PLUS", "TIMEFOLIO", "WOORI", "ETF", "UNICORN", "KOACT", "히어로즈", "마이티"]
        is_etf = (base_tax == "해외ETF(15.4%)") or any(b in name_upper for b in etf_brands)
        if is_etf:
            return "연금계좌(5.5%)"
        return "국내주식(비과세)"
    return base_tax


def fmt_dollar(value: float) -> str:
    return f"{value:,.2f} 달러"


def _cell(text: str, *, align: str = "right", color: str = "#111827", weight: int = 400) -> str:
    """보유자산 표 셀: 높이·정렬 통일."""
    safe = html.escape(str(text))
    return (
        f"<div style='min-height:44px;display:flex;align-items:center;justify-content:{align};"
        f"font-size:0.95rem;line-height:1.25;color:{color};font-weight:{weight};'>{safe}</div>"
    )


def _hdr(text: str, *, align: str = "center") -> str:
    safe = html.escape(str(text))
    return (
        f"<div style='min-height:24px;display:flex;align-items:center;justify-content:{align};"
        f"font-size:0.82rem;color:#6b7280;font-weight:600;letter-spacing:0.02em;'>{safe}</div>"
    )


def _input_like_box(text: str, *, align: str = "right", color: str = "#111827", weight: int = 400) -> str:
    safe = html.escape(str(text))
    return (
        "<div style='height:38px;display:block;line-height:36px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;"
        f"text-align:{align};padding:0 10px;border:1px solid #d1d5db;border-radius:8px;"
        f"background:#f8fafc;font-size:0.95rem;color:{color};font-weight:{weight};' title='{safe}'>{safe}</div>"
    )


# -----------------------------
# 레이아웃 / 컴포넌트 함수들
# -----------------------------

@st.cache_data(ttl=300)
def fetch_52w_high(ticker: str) -> float:
    """최근 52주(1년) 일봉 종가 기준 최고가를 반환합니다."""
    for cand in ticker_candidates(ticker):
        try:
            hist = yf.Ticker(cand).history(period="1y", interval="1d", auto_adjust=True)
            if not hist.empty and "Close" in hist.columns:
                c = hist["Close"].dropna()
                if not c.empty:
                    return float(c.max())
        except Exception:
            continue
    return 0.0


@st.cache_data(ttl=180)
def fetch_vkospi_dashboard_quote() -> Dict:
    """상단 시장 지표 전광판용 한국 VKOSPI 공포지수 현재값, 전일 대비, 52주 최고가, 3년 평균."""
    try:
        end_d = dt.date.today() + dt.timedelta(days=1)
        start_d = end_d - dt.timedelta(days=365 * 3 + 30)
        ks_df = yf.download("^KS11", start=start_d, end=end_d, progress=False)
        vix_df = yf.download("^VIX", start=start_d, end=end_d, progress=False)
        vk_api = fetch_vkospi_history(1000)
        if not ks_df.empty and "Close" in ks_df.columns:
            ks_c = ks_df["Close"].iloc[:, 0] if isinstance(ks_df["Close"], pd.DataFrame) else ks_df["Close"]
            ks_c = _normalize_dt_index(ks_c.dropna())
            v_s = pd.Series(20.0, index=ks_c.index)
            if not vix_df.empty and "Close" in vix_df.columns:
                raw_v = vix_df["Close"].iloc[:, 0] if isinstance(vix_df["Close"], pd.DataFrame) else vix_df["Close"]
                raw_v = _normalize_dt_index(raw_v)
                v_s = raw_v.reindex(ks_c.index).ffill().bfill().fillna(20.0)
            vk_series, _ = build_korean_fear_series(ks_c.index, v_s, ks_df, vk_api)
            if len(vk_series) >= 2:
                latest = float(vk_series.iloc[-1])
                prev = float(vk_series.iloc[-2])
                change = latest - prev
                change_pct = (change / prev * 100.0) if prev != 0 else 0.0
                high_52w = float(vk_series.tail(252).max())
                avg_3y = float(vk_series.tail(252 * 3).mean())
                return {
                    "symbol": "VKOSPI",
                    "price": latest,
                    "change": change,
                    "change_pct": change_pct,
                    "high_52w": high_52w,
                    "avg_3y": avg_3y,
                }
    except Exception:
        pass
    return {}


def _fetch_single_dashboard_item(ticker: str, fallback: str = "", scale: float = 1.0) -> Dict:
    """단일 시장 지표의 현재가, 전일대비, 52주 최고가, 3년 평균을 한 번에 조회합니다."""
    if ticker == "VKOSPI_SYNTH":
        return fetch_vkospi_dashboard_quote()

    cands = [ticker]
    if fallback:
        cands.append(fallback)

    for cand in cands:
        try:
            t_obj = yf.Ticker(cand)
            hist = t_obj.history(period="3y", interval="1d", auto_adjust=True)
            if hist.empty or "Close" not in hist.columns:
                continue
            close = hist["Close"].dropna()
            if close.empty:
                continue

            latest = float(close.iloc[-1])
            prev = float(close.iloc[-2]) if len(close) > 1 else latest

            # fast_info 실시간 값이 유효하면 최신가/전일종가 우선 반영
            try:
                f_info = t_obj.fast_info
                f_last = float(f_info["lastPrice"])
                f_prev = float(f_info["previousClose"])
                if f_last > 0 and f_prev > 0:
                    latest = f_last
                    prev = f_prev
            except Exception:
                pass

            high_52w = float(close.tail(252).max())
            high_52w = max(high_52w, latest)
            avg_3y = float(close.tail(252 * 3).mean())

            # JPYKRW=X 등 1엔 기준 시세를 100엔 기준으로 환산
            eff_scale = scale if (scale != 1.0 and latest < 50.0) else 1.0
            latest *= eff_scale
            prev *= eff_scale
            high_52w *= eff_scale
            avg_3y *= eff_scale

            change = latest - prev
            change_pct = (change / prev * 100.0) if prev != 0 else 0.0
            return {
                "symbol": cand,
                "price": latest,
                "change": change,
                "change_pct": change_pct,
                "high_52w": high_52w,
                "avg_3y": avg_3y,
                "used_fallback": (cand == fallback and fallback != ""),
            }
        except Exception:
            continue
    return {}


@st.cache_data(ttl=180)
def fetch_all_market_dashboard_data(items_spec: tuple) -> Dict[str, Dict]:
    """병렬(ThreadPool) 조회를 통해 20개 주요 시장 지표와 3년 평균·52주 고점을 고속으로 수집합니다."""
    from concurrent.futures import ThreadPoolExecutor

    results: Dict[str, Dict] = {}

    def _worker(spec_tuple):
        key_t, fb_t, sc_v = spec_tuple
        return key_t, _fetch_single_dashboard_item(key_t, fb_t, sc_v)

    with ThreadPoolExecutor(max_workers=10) as ex:
        for k, val in ex.map(_worker, items_spec):
            results[k] = val
    return results


@st.fragment
def render_market_dashboard():
    dash_options = ["⭐ 핵심 요약 보기 (8종)", "📋 전체 지표 보기 (20종)"]
    cur_view = str(st.session_state.get("market_dash_view", ""))
    if cur_view not in dash_options:
        if cur_view.startswith("📋"):
            st.session_state["market_dash_view"] = dash_options[1]
        else:
            st.session_state["market_dash_view"] = dash_options[0]

    hdr_c1, hdr_c2 = st.columns([2.2, 1.8])
    with hdr_c1:
        st.markdown("### 📈 주요 시장 지표")
    with hdr_c2:
        dash_view = st.radio(
            "지표 표시 범위",
            dash_options,
            horizontal=True,
            key="market_dash_view",
            on_change=sync_settings,
            label_visibility="collapsed"
        )

    is_summary_mode = dash_view.startswith("⭐")

    market_groups = [
        {
            "group_title": "🏛️ 1. 한·미 대표 주가지수 (52주 고점 대비 하락률 & 3년 평균)",
            "core": True,
            "items": [
                {"ticker": "^GSPC", "name": "🇺🇸 S&P 500", "badge_type": "dd", "unit": "pt"},
                {"ticker": "^NDX", "name": "🇺🇸 나스닥 100", "badge_type": "dd", "unit": "pt"},
                {"ticker": "^KS11", "name": "🇰🇷 코스피 (KOSPI)", "badge_type": "dd", "unit": "pt"},
                {"ticker": "^KQ11", "name": "🇰🇷 코스닥 (KOSDAQ)", "badge_type": "dd", "unit": "pt"},
            ],
        },
        {
            "group_title": "⚡ 2. 미 증시 선물 · 전통산업 · 반도체 (야간 선행 & 핵심 주도 섹터)",
            "core": False,
            "items": [
                {"ticker": "NQ=F", "name": "⚡ 나스닥 100 선물", "badge_type": "dd", "unit": "pt"},
                {"ticker": "ES=F", "name": "⚡ S&P 500 선물", "badge_type": "dd", "unit": "pt"},
                {"ticker": "^DJI", "name": "🇺🇸 다우존스 산업지수", "badge_type": "dd", "unit": "pt"},
                {"ticker": "^SOX", "name": "💾 필라델피아 반도체", "badge_type": "dd", "unit": "pt", "fallback": "SOXX"},
            ],
        },
        {
            "group_title": "💱 3. 핵심 환율 & 글로벌 달러·엔화 (최근 3년 이동평균 대비 고·저평가 진단)",
            "core": True,
            "items": [
                {"ticker": "USDKRW=X", "name": "💱 원/달러 환율", "badge_type": "fx_krw", "unit": "krw"},
                {"ticker": "DX-Y.NYB", "name": "💵 달러 인덱스 (DXY)", "badge_type": "fx_dxy", "unit": "pt", "fallback": "UUP"},
                {"ticker": "JPYKRW=X", "name": "🇯🇵 원/엔 (100엔)", "badge_type": "fx_jpykrw", "unit": "krw", "scale": 100.0},
                {"ticker": "JPY=X", "name": "💴 엔/달러 (USD/JPY)", "badge_type": "fx_usdjpy", "unit": "jpy"},
            ],
        },
        {
            "group_title": "😨 4. 시장 공포지수(VIX·VKOSPI) & 🏦 미국채 장·단기 금리",
            "core": True,
            "items": [
                {"ticker": "^VIX", "name": "😨 미국 VIX 공포지수", "badge_type": "fear", "unit": "fear"},
                {"ticker": "VKOSPI_SYNTH", "name": "🇰🇷 한국 VKOSPI 공포지수", "badge_type": "fear", "unit": "fear"},
                {"ticker": "^TNX", "name": "🏦 미국채 10년물 금리", "badge_type": "yield_10y", "unit": "yield"},
                {"ticker": "^IRX", "name": "📉 미 단기금리(3M)", "badge_type": "yield_spread", "unit": "yield"},
            ],
        },
        {
            "group_title": "🥇 5. 원자재 · 실물경기(구리) · 글로벌 유동성(비트코인)",
            "core": False,
            "items": [
                {"ticker": "GC=F", "name": "🥇 국제 금 (Gold)", "badge_type": "dd", "unit": "usd"},
                {"ticker": "CL=F", "name": "🛢️ WTI 원유", "badge_type": "dd", "unit": "usd"},
                {"ticker": "HG=F", "name": "🧱 국제 구리 (Dr.Copper)", "badge_type": "dd", "unit": "usd_lb"},
                {"ticker": "BTC-USD", "name": "🪙 비트코인 (BTC)", "badge_type": "dd", "unit": "usd_int"},
            ],
        },
    ]

    # 핵심 요약(8종) 모드일 때는 딱 2줄(1행: 한·미 4대 지수 / 2행: 환율·VIX·미국채10년·금)로 간결하게 구성
    if is_summary_mode:
        display_groups = [
            {
                "group_title": "🏛️ 주요 주가지수",
                "items": market_groups[0]["items"],  # S&P 500, 나스닥 100, 코스피, 코스닥
            },
            {
                "group_title": "💱 환율 · 공포지수 · 금리 · 금",
                "items": [
                    market_groups[2]["items"][0],  # 원/달러 환율
                    market_groups[3]["items"][0],  # 미국 VIX 공포지수
                    market_groups[3]["items"][2],  # 미국채 10년물 금리
                    market_groups[4]["items"][0],  # 국제 금 (Gold)
                ],
            },
        ]
    else:
        display_groups = market_groups

    # 병렬 데이터 수집용 명세 생성
    spec_set = []
    seen_keys = set()
    for grp in display_groups:
        for it in grp["items"]:
            k = it["ticker"]
            if k not in seen_keys:
                seen_keys.add(k)
                spec_set.append((k, it.get("fallback", ""), float(it.get("scale", 1.0))))
    if "^TNX" not in seen_keys:
        spec_set.append(("^TNX", "", 1.0))

    bundle = fetch_all_market_dashboard_data(tuple(spec_set))
    tnx_quote = bundle.get("^TNX", {})

    def _fmt_val(v: float, unit_str: str, used_fb: bool = False) -> str:
        if used_fb:
            return f"${v:,.2f}"
        if unit_str == "krw":
            return f"{v:,.2f}원"
        elif unit_str == "jpy":
            return f"{v:,.2f}엔"
        elif unit_str == "usd":
            return f"${v:,.2f}"
        elif unit_str == "usd_lb":
            return f"${v:,.3f}"
        elif unit_str == "usd_int":
            return f"${v:,.0f}"
        elif unit_str == "yield":
            return f"{v:,.2f}%"
        return f"{v:,.2f}"

    for grp in display_groups:
        row_cards_html = []
        for item in grp["items"]:
            ticker = item["ticker"]
            name = item["name"]
            badge_type = item.get("badge_type", "dd")
            unit = item.get("unit", "pt")
            quote = bundle.get(ticker, {})

            if not quote:
                row_cards_html.append(
                    f"<div class='market-card'>"
                    f"<div class='market-card-marker' style='font-size:0.86rem; color:#6b7280; font-weight:600; margin-bottom:6px;'>{name}</div>"
                    f"<div class='market-card-val' style='font-size:1.35rem; font-weight:700; color:#0f172a;'>데이터 없음</div>"
                    f"</div>"
                )
            else:
                price = float(quote["price"])
                change = float(quote["change"])
                change_pct = float(quote["change_pct"])
                h52 = float(quote.get("high_52w", price))
                avg3y = float(quote.get("avg_3y", price))
                used_fb = bool(quote.get("used_fallback", False))

                if used_fb and ticker == "^SOX":
                    name_disp = f"{name} (SOXX)"
                else:
                    name_disp = name

                price_str = _fmt_val(price, unit, used_fb)
                peak_52 = max(h52, price) if h52 > 0 else price
                dd_pct = ((price - peak_52) / peak_52 * 100.0) if peak_52 > 0 else 0.0
                diff_3y_pct = ((price - avg3y) / avg3y * 100.0) if avg3y > 0 else 0.0

                right_badge_html = ""
                sub_info_html = ""

                if badge_type == "dd":
                    if dd_pct <= -20.0:
                        b_bg, b_col = "#fee2e2", "#dc2626"
                    elif dd_pct <= -10.0:
                        b_bg, b_col = "#ffedd5", "#ea580c"
                    elif dd_pct <= -5.0:
                        b_bg, b_col = "#fef9c3", "#ca8a04"
                    else:
                        b_bg, b_col = "#eff6ff", "#1d4ed8"
                    right_badge_html = (
                        f"<span title='최근 52주 최고점({_fmt_val(peak_52, unit, used_fb)}) 대비 현재 하락률' "
                        f"style='flex-shrink:0; font-size:0.73rem; font-weight:700; background:{b_bg}; color:{b_col}; "
                        f"padding:2px 6px; border-radius:6px; white-space:nowrap;'>고점대비 {dd_pct:+.1f}%</span>"
                    )
                    sub_info_html = f"52주 최고 {_fmt_val(peak_52, unit, used_fb)} · 3년평균 {_fmt_val(avg3y, unit, used_fb)}"

                elif badge_type in ["fx_krw", "fx_dxy", "fx_jpykrw", "fx_usdjpy"]:
                    if badge_type == "fx_krw":
                        is_stage4 = (price >= 1400.0) or (diff_3y_pct >= 3.5)
                        s4_txt = "🔴 고환율 (달러비쌈)"
                        s3_txt = "🟠 평균상회 (달러강세)"
                        s2_txt = "🟢 3년평균 적정"
                        s1_txt = "🔵 저환율 (환전적기)"
                    elif badge_type == "fx_dxy":
                        is_stage4 = (diff_3y_pct >= 3.0)
                        s4_txt = "🔴 고점과열 (강달러)"
                        s3_txt = "🟠 평균상회 (달러강세)"
                        s2_txt = "🟢 3년평균 적정"
                        s1_txt = "🔵 저점구간 (약달러)"
                    elif badge_type == "fx_jpykrw":
                        is_stage4 = (diff_3y_pct >= 3.0)
                        s4_txt = "🔴 고환율 (엔화비쌈)"
                        s3_txt = "🟠 평균상회 (엔화강세)"
                        s2_txt = "🟢 3년평균 적정"
                        s1_txt = "🔵 저환율 (환전적기)"
                    else:
                        is_stage4 = (diff_3y_pct >= 3.0)
                        s4_txt = "🔴 고환율 (엔저심화)"
                        s3_txt = "🟠 평균상회 (엔저우세)"
                        s2_txt = "🟢 3년평균 적정"
                        s1_txt = "🔵 저환율 (엔고전환)"

                    if is_stage4:
                        f_label, b_bg, b_col = s4_txt, "#fee2e2", "#dc2626"
                    elif diff_3y_pct >= 1.0:
                        f_label, b_bg, b_col = s3_txt, "#ffedd5", "#ea580c"
                    elif diff_3y_pct <= -1.0:
                        f_label, b_bg, b_col = s1_txt, "#dbeafe", "#1d4ed8"
                    else:
                        f_label, b_bg, b_col = s2_txt, "#ecfdf5", "#047857"

                    right_badge_html = (
                        f"<span title='최근 3년 평균({_fmt_val(avg3y, unit)}) 대비 {diff_3y_pct:+.1f}% 위치입니다.' "
                        f"style='flex-shrink:0; font-size:0.72rem; font-weight:700; background:{b_bg}; color:{b_col}; "
                        f"padding:2px 6px; border-radius:6px; white-space:nowrap;'>{f_label}</span>"
                    )
                    if badge_type == "fx_krw":
                        sub_info_html = f"3년평균 <b>{avg3y:,.1f}원</b> ({diff_3y_pct:+.1f}%) · 52주최고 {peak_52:,.0f}원"
                    else:
                        sub_info_html = f"3년평균 <b>{_fmt_val(avg3y, unit)}</b> ({diff_3y_pct:+.1f}%) · 52주최고 {_fmt_val(peak_52, unit)}"

                elif badge_type == "fear":
                    if price >= 32:
                        f_label, b_bg, b_col = "🔴 패닉 투매", "#fee2e2", "#dc2626"
                    elif price >= 24:
                        f_label, b_bg, b_col = "🟠 공포 구간", "#ffedd5", "#ea580c"
                    elif price >= 19:
                        f_label, b_bg, b_col = "🟡 단기 경계", "#fef9c3", "#ca8a04"
                    else:
                        f_label, b_bg, b_col = "🟢 시장 안정", "#ecfdf5", "#047857"
                    right_badge_html = (
                        f"<span style='flex-shrink:0; font-size:0.73rem; font-weight:700; background:{b_bg}; color:{b_col}; "
                        f"padding:2px 6px; border-radius:6px; white-space:nowrap;'>{f_label}</span>"
                    )
                    sub_info_html = f"3년평균 {avg3y:.1f} · 52주최고 {peak_52:.1f} (24↑공포·32↑패닉)"

                elif badge_type == "yield_10y":
                    if price >= 4.4:
                        y_label, b_bg, b_col = "🔴 고금리 부담", "#fee2e2", "#dc2626"
                    elif price >= 3.8:
                        y_label, b_bg, b_col = "⚪ 중립 구간", "#f1f5f9", "#475569"
                    else:
                        y_label, b_bg, b_col = "🟢 금리 안정", "#ecfdf5", "#047857"
                    right_badge_html = (
                        f"<span style='flex-shrink:0; font-size:0.73rem; font-weight:700; background:{b_bg}; color:{b_col}; "
                        f"padding:2px 6px; border-radius:6px; white-space:nowrap;'>{y_label}</span>"
                    )
                    sub_info_html = f"3년평균 {avg3y:.2f}% · 52주최고 {peak_52:.2f}%"

                elif badge_type == "yield_spread":
                    tnx_p = float(tnx_quote.get("price", price)) if tnx_quote else price
                    spread = tnx_p - price
                    if spread < 0:
                        s_label, b_bg, b_col = f"⚠️ 금리역전 ({spread:+.2f}%p)", "#fee2e2", "#dc2626"
                    else:
                        s_label, b_bg, b_col = f"🟢 금리정상 ({spread:+.2f}%p)", "#ecfdf5", "#047857"
                    right_badge_html = (
                        f"<span title='미국채 10년물({tnx_p:.2f}%) - 3개월 단기금리({price:.2f}%) 스프레드입니다. 음수(역전) 후 정상화 시점에는 경기 침체 여부를 주시해야 합니다.' "
                        f"style='flex-shrink:0; font-size:0.72rem; font-weight:700; background:{b_bg}; color:{b_col}; "
                        f"padding:2px 6px; border-radius:6px; white-space:nowrap;'>{s_label}</span>"
                    )
                    sub_info_html = f"10년물({tnx_p:.2f}%) - 단기({price:.2f}%) = <b>{spread:+.2f}%p</b>"

                color = "#d32f2f" if change > 0 else "#1976d2" if change < 0 else "gray"
                arrow = "▲" if change > 0 else "▼" if change < 0 else "-"
                plain_tip = re.sub(r"<[^>]+>", "", sub_info_html)

                if is_summary_mode:
                    # 핵심 요약 보기: 1줄(지표명+배지) / 2줄(현재가) / 3줄(전일대비 등락) — 3줄 안정 레이아웃
                    card_body_html = (
                        f"<div class='market-card' title='{plain_tip}'>"
                        f"<div class='market-card-marker' style='display:flex; justify-content:space-between; align-items:center; gap:6px; margin-bottom:7px; flex-wrap:nowrap;'>"
                        f"<span style='flex:1 1 auto; min-width:0; font-size:0.95rem; color:#334155; font-weight:700; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;'>{name_disp}</span>"
                        f"{right_badge_html}</div>"
                        f"<div class='market-card-val' style='font-size:clamp(1.42rem, 2.0vw, 1.68rem); font-weight:800; color:#0f172a; line-height:1.25; white-space:nowrap; margin-bottom:5px;'>{price_str}</div>"
                        f"<div style='font-size:0.96rem; font-weight:700; color:{color}; line-height:1.25; white-space:nowrap;'>{arrow} {abs(change):,.2f} ({change_pct:+.2f}%)</div>"
                        f"</div>"
                    )
                else:
                    # 전체 지표 보기: 기존 3줄 구조(1줄 지표명+배지 / 2줄 현재가+등락 / 3줄 52주최고·3년평균) + 대칭 여백
                    card_body_html = (
                        f"<div class='market-card' title='{plain_tip}'>"
                        f"<div class='market-card-marker' style='display:flex; justify-content:space-between; align-items:center; gap:4px; margin-bottom:7px; flex-wrap:nowrap;'>"
                        f"<span style='flex:1 1 auto; min-width:0; font-size:0.94rem; color:#334155; font-weight:700; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;'>{name_disp}</span>"
                        f"{right_badge_html}</div>"
                        f"<div style='display:flex; justify-content:space-between; align-items:baseline; gap:4px; flex-wrap:wrap; row-gap:2px;'>"
                        f"<span class='market-card-val' style='font-size:clamp(1.28rem, 1.85vw, 1.52rem); font-weight:800; color:#0f172a; line-height:1.25; white-space:nowrap;'>{price_str}</span>"
                        f"<span style='font-size:0.88rem; font-weight:700; color:{color}; white-space:nowrap; margin-left:auto;'>{arrow} {abs(change):,.2f} ({change_pct:+.2f}%)</span>"
                        f"</div>"
                        f"<div style='font-size:0.75rem; color:#64748b; margin-top:6px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;'>{sub_info_html}</div>"
                        f"</div>"
                    )
                row_cards_html.append(card_body_html)

        st.markdown(f"<div class='market-card-grid'>{''.join(row_cards_html)}</div>", unsafe_allow_html=True)

    with st.expander("🏷️ 상태 라벨(배지) 판별 기준표 보기", expanded=False):
        st.markdown("""<div style='font-size:0.88rem; line-height:1.7; color:#1e293b;'>
<b>1️⃣ 환율 및 달러·엔화 지표 (최근 3년 이동평균 대비 4단계)</b>
<div class='table-scroll-wrap'>
<table style='width:100%; min-width:580px; border-collapse:collapse; margin-top:6px; margin-bottom:14px; font-size:0.83rem; text-align:center; border:1px solid #cbd5e1;'>
<thead>
<tr style='background:#f1f5f9; color:#0f172a; border-bottom:2px solid #cbd5e1;'>
<th style='padding:6px;'>단계 (색상)</th>
<th style='padding:6px;'>판별 기준 (3년 평균 대비)</th>
<th style='padding:6px;'>💱 원/달러 (1달러=원)</th>
<th style='padding:6px;'>💵 달러 인덱스 (DXY)</th>
<th style='padding:6px;'>🇯🇵 원/엔 (100엔=원)</th>
<th style='padding:6px;'>💴 엔/달러 (1달러=엔)</th>
</tr>
</thead>
<tbody>
<tr style='border-bottom:1px solid #e2e8f0; background:#fef2f2;'>
<td style='padding:6px; font-weight:700; color:#dc2626;'>🔴 4단계 (과열/경계)</td>
<td style='padding:6px;'>3년 평균 <b>+3.0% 이상</b><br><span style='font-size:0.75rem; color:#64748b;'>(원/달러는 +3.5%↑ 또는 1,400원↑)</span></td>
<td style='padding:6px; font-weight:700; color:#dc2626;'>🔴 고환율 (달러비쌈)</td>
<td style='padding:6px; font-weight:700; color:#dc2626;'>🔴 고점과열 (강달러)</td>
<td style='padding:6px; font-weight:700; color:#dc2626;'>🔴 고환율 (엔화비쌈)</td>
<td style='padding:6px; font-weight:700; color:#dc2626;'>🔴 고환율 (엔저심화)</td>
</tr>
<tr style='border-bottom:1px solid #e2e8f0; background:#fff7ed;'>
<td style='padding:6px; font-weight:700; color:#ea580c;'>🟠 3단계 (평균 상회)</td>
<td style='padding:6px;'>3년 평균 <b>+1.0% ~ +3.0%</b><br><span style='font-size:0.75rem; color:#64748b;'>(원/달러는 +1.0% ~ +3.5%)</span></td>
<td style='padding:6px; font-weight:700; color:#ea580c;'>🟠 평균상회 (달러강세)</td>
<td style='padding:6px; font-weight:700; color:#ea580c;'>🟠 평균상회 (달러강세)</td>
<td style='padding:6px; font-weight:700; color:#ea580c;'>🟠 평균상회 (엔화강세)</td>
<td style='padding:6px; font-weight:700; color:#ea580c;'>🟠 평균상회 (엔저우세)</td>
</tr>
<tr style='border-bottom:1px solid #e2e8f0; background:#f0fdf4;'>
<td style='padding:6px; font-weight:700; color:#047857;'>🟢 2단계 (적정 구간)</td>
<td style='padding:6px;'>3년 평균 <b>-1.0% ~ +1.0% 이내</b></td>
<td style='padding:6px; font-weight:700; color:#047857;'>🟢 3년평균 적정</td>
<td style='padding:6px; font-weight:700; color:#047857;'>🟢 3년평균 적정</td>
<td style='padding:6px; font-weight:700; color:#047857;'>🟢 3년평균 적정</td>
<td style='padding:6px; font-weight:700; color:#047857;'>🟢 3년평균 적정</td>
</tr>
<tr style='border-bottom:1px solid #cbd5e1; background:#eff6ff;'>
<td style='padding:6px; font-weight:700; color:#1d4ed8;'>🔵 1단계 (저점/환전적기)</td>
<td style='padding:6px;'>3년 평균 <b>-1.0% 이하</b></td>
<td style='padding:6px; font-weight:700; color:#1d4ed8;'>🔵 저환율 (환전적기)</td>
<td style='padding:6px; font-weight:700; color:#1d4ed8;'>🔵 저점구간 (약달러)</td>
<td style='padding:6px; font-weight:700; color:#1d4ed8;'>🔵 저환율 (환전적기)</td>
<td style='padding:6px; font-weight:700; color:#1d4ed8;'>🔵 저환율 (엔고전환)</td>
</tr>
</tbody>
</table>
</div>
<div style='background:#f8fafc; border-left:4px solid #3b82f6; padding:8px 12px; border-radius:4px; margin-bottom:12px; font-size:0.83rem;'>
💡 <b>헷갈리기 쉬운 환율 용어 10초 정리: 왜 '고환율'이 원화·엔화 약세인가요?</b><br>
• <b>원/달러 환율(예: 1,400원)</b>은 <b>"1달러를 사기 위해 내야 하는 원화 가격"</b>입니다. 따라서 숫자가 올라가면(<b>고환율</b>) <b>달러 가치가 비싸지고(달러 강세), 반대로 원화 가치는 떨어진 것(원화 약세)</b>입니다. 반대로 숫자가 내려가면(<b>저환율</b>) 적은 원화로 달러를 싸게 바꿀 수 있는 <b>환전 적기(원화 강세)</b>입니다.<br>
• <b>엔/달러 환율(USD/JPY, 예: 155엔)</b>도 마찬가지로 <b>"1달러를 사기 위해 내야 하는 엔화 가격"</b>입니다. 따라서 숫자가 150엔, 160엔으로 올라가면(<b>고환율</b>) <b>달러 대비 엔화 가치가 떨어진 상태('엔저')</b>이며, 반대로 숫자가 140엔 아래로 내려가면(<b>저환율</b>) <b>엔화 가치가 다시 비싸지는 상태('엔고 전환')</b>입니다.
</div>
<b>2️⃣ 주가지수 · 선물 · 원자재 · 공포지수 · 금리 라벨 전체 요약</b>
<div class='table-scroll-wrap'>
<table style='width:100%; min-width:520px; border-collapse:collapse; margin-top:6px; font-size:0.83rem; text-align:left; border:1px solid #cbd5e1;'>
<thead>
<tr style='background:#f1f5f9; color:#0f172a; border-bottom:2px solid #cbd5e1;'>
<th style='padding:6px 10px; width:24%;'>지표 구분</th>
<th style='padding:6px 10px;'>표시되는 상태 라벨(배지) 및 기준</th>
</tr>
</thead>
<tbody>
<tr style='border-bottom:1px solid #e2e8f0;'>
<td style='padding:6px 10px; font-weight:700;'>🏛️ 주가지수 · 선물 · 원자재 · BTC<br><span style='font-size:0.75rem; color:#64748b; font-weight:400;'>(최근 52주 최고가 대비 하락률)</span></td>
<td style='padding:6px 10px;'>
<span style='background:#eff6ff; color:#1d4ed8; padding:2px 6px; border-radius:4px; font-weight:700;'>고점대비 0% ~ -5.0%</span> (전고점 부근 강세) &nbsp;·&nbsp;
<span style='background:#fef9c3; color:#ca8a04; padding:2px 6px; border-radius:4px; font-weight:700;'>고점대비 -5.0% ~ -10.0%</span> (단기 눌림목) &nbsp;·&nbsp;
<span style='background:#ffedd5; color:#ea580c; padding:2px 6px; border-radius:4px; font-weight:700;'>고점대비 -10.0% ~ -20.0%</span> (중기 가격 조정) &nbsp;·&nbsp;
<span style='background:#fee2e2; color:#dc2626; padding:2px 6px; border-radius:4px; font-weight:700;'>고점대비 -20.0% 이하</span> (약세장/깊은 조정)
</td>
</tr>
<tr style='border-bottom:1px solid #e2e8f0;'>
<td style='padding:6px 10px; font-weight:700;'>😨 공포지수 (미국 VIX · 한국 VKOSPI)</td>
<td style='padding:6px 10px;'>
<span style='background:#ecfdf5; color:#047857; padding:2px 6px; border-radius:4px; font-weight:700;'>🟢 시장 안정</span> (19 미만) &nbsp;·&nbsp;
<span style='background:#fef9c3; color:#ca8a04; padding:2px 6px; border-radius:4px; font-weight:700;'>🟡 단기 경계</span> (19 ~ 24) &nbsp;·&nbsp;
<span style='background:#ffedd5; color:#ea580c; padding:2px 6px; border-radius:4px; font-weight:700;'>🟠 공포 구간</span> (24 ~ 32, 분할매수 유리) &nbsp;·&nbsp;
<span style='background:#fee2e2; color:#dc2626; padding:2px 6px; border-radius:4px; font-weight:700;'>🔴 패닉 투매</span> (32 이상, 적극 매수 기회)
</td>
</tr>
<tr style='border-bottom:1px solid #e2e8f0;'>
<td style='padding:6px 10px; font-weight:700;'>🏦 미국채 10년물 금리</td>
<td style='padding:6px 10px;'>
<span style='background:#ecfdf5; color:#047857; padding:2px 6px; border-radius:4px; font-weight:700;'>🟢 금리 안정</span> (3.8% 미만) &nbsp;·&nbsp;
<span style='background:#f1f5f9; color:#475569; padding:2px 6px; border-radius:4px; font-weight:700;'>⚪ 중립 구간</span> (3.8% ~ 4.4%) &nbsp;·&nbsp;
<span style='background:#fee2e2; color:#dc2626; padding:2px 6px; border-radius:4px; font-weight:700;'>🔴 고금리 부담</span> (4.4% 이상, 성장주 할인율 부담)
</td>
</tr>
<tr style='border-bottom:1px solid #cbd5e1;'>
<td style='padding:6px 10px; font-weight:700;'>📉 미국 장단기 금리차 (10년 - 3개월)</td>
<td style='padding:6px 10px;'>
<span style='background:#ecfdf5; color:#047857; padding:2px 6px; border-radius:4px; font-weight:700;'>🟢 금리차 정상 (+0.00%p 이상)</span> (장기 금리가 단기 금리보다 높은 정상 상태) &nbsp;·&nbsp;
<span style='background:#fee2e2; color:#dc2626; padding:2px 6px; border-radius:4px; font-weight:700;'>⚠️ 장단기 역전 (음수)</span> (단기 고금리로 인한 경기 둔화 선행 신호)
</td>
</tr>
</tbody>
</table>
</div>
</div>""", unsafe_allow_html=True)


@st.fragment
def render_portfolio_section():
    st.markdown("### 💰 내 포트폴리오")

    fx_q = fetch_latest_quote("USDKRW=X")
    usd_krw = float(fx_q["price"]) if fx_q else 0.0

    if "portfolio_cards" not in st.session_state:
        import uuid
        loaded = load_portfolio()
        if loaded is not None:
            st.session_state.portfolio_cards = loaded
        else:
            st.session_state.portfolio_cards = [
                {"id": str(uuid.uuid4()), "종목": "QQQ", "평단가": 200.0, "수량": 10.0, "세금유형": "자동 추론", "buy_fx": usd_krw if usd_krw > 0 else 1300.0}
            ]

    account_select_options = ["일반", "ISA", "연금"]

    # 화면 배치 순서: 상단 = 포트폴리오 현황 & 원 그래프 대시보드 / 하단 = 보유 종목 입력 · 관리
    dashboard_spot = st.container()
    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    editor_spot = st.container()

    # 1. 하단 영역에 보유 종목 입력 · 편집 위젯을 먼저 렌더링하여 입력 변경 즉시 상단 대시보드에 반영
    with editor_spot:
        with st.container(border=True):
            top_c1, top_c2, top_c3 = st.columns([2.8, 0.8, 0.8])
            with top_c1:
                st.markdown("<div style='font-size:1.02rem; font-weight:800; color:#0f172a; padding-top:4px;'>📝 보유 종목 입력 · 관리</div>", unsafe_allow_html=True)
            with top_c2:
                if st.button("➕ 종목 추가", use_container_width=True):
                    import uuid
                    st.session_state.portfolio_cards.append(
                        {"id": str(uuid.uuid4()), "종목": "", "평단가": 0.0, "수량": 0.0, "세금유형": "일반", "buy_fx": usd_krw if usd_krw > 0 else 1300.0}
                    )
                    save_portfolio(st.session_state.portfolio_cards)
                    st.rerun()
            with top_c3:
                if st.button("🗑️ 전체 초기화", use_container_width=True):
                    for card in st.session_state.portfolio_cards:
                        cid = card.get("id")
                        for key in [f"card_nick_{cid}", f"card_symbol_{cid}", f"card_tax_{cid}", f"card_tax_override_{cid}", f"card_avg_{cid}", f"card_qty_{cid}", f"card_del_{cid}"]:
                            if key in st.session_state:
                                del st.session_state[key]
                    st.session_state.portfolio_cards = []
                    save_portfolio([])
                    st.rerun()

            show_account_col = bool(st.session_state.get("port_apply_tax", True))
            col_ratios = [0.95, 2.35, 1.65, 1.25, 0.68, 0.30] if show_account_col else [1.05, 2.55, 1.75, 1.35, 0.30]
            if st.session_state.portfolio_cards:
                # PC 전용 단일 테이블 헤더 바
                h_cols = st.columns(col_ratios)
                headers = (
                    ["별명/증권사(선택)", "종목 (이름 또는 티커)", "매수 평단가 (원 / $)", "보유 수량 (주)", "계좌", ""]
                    if show_account_col
                    else ["별명/증권사(선택)", "종목 (이름 또는 티커)", "매수 평단가 (원 / $)", "보유 수량 (주)", ""]
                )
                for h_col, h_txt in zip(h_cols, headers):
                    with h_col:
                        st.markdown(f"<div class='pc-only-label' style='font-size:0.79rem; color:#475569; font-weight:700; padding:2px 2px 0 2px; white-space:nowrap;'>{h_txt}</div>", unsafe_allow_html=True)

            next_cards = []
            delete_index = None

            for i, item in enumerate(st.session_state.portfolio_cards):
                card_id = item.get("id")
                if not card_id:
                    import uuid
                    card_id = str(uuid.uuid4())
                    item["id"] = card_id

                if i > 0:
                    st.markdown(f"<div class='mob-only-label' style='font-size:0.82rem; font-weight:700; color:#1e3a8a; border-top:1px dashed #cbd5e1; padding-top:10px; margin-top:6px; margin-bottom:4px;'>📌 보유 종목 #{i+1}</div>", unsafe_allow_html=True)
                else:
                    st.markdown("<div class='mob-only-label' style='font-size:0.82rem; font-weight:700; color:#1e3a8a; margin-bottom:4px;'>📌 보유 종목 #1</div>", unsafe_allow_html=True)

                raw_saved_tax = str(item.get("세금유형") or st.session_state.get(f"card_tax_override_{card_id}", "일반"))
                if "ISA" in raw_saved_tax:
                    saved_tax = "ISA"
                elif "연금" in raw_saved_tax or "IRP" in raw_saved_tax:
                    saved_tax = "연금"
                else:
                    saved_tax = "일반"

                if st.session_state.get(f"card_tax_{card_id}") not in account_select_options:
                    st.session_state[f"card_tax_{card_id}"] = saved_tax

                cols = st.columns(col_ratios, vertical_alignment="center")
                with cols[0]:
                    st.markdown("<div class='mob-only-label' style='font-size:0.76rem; color:#64748b; font-weight:600; margin-bottom:2px;'>별명/증권사 (선택)</div>", unsafe_allow_html=True)
                    nickname = st.text_input(
                        "별명",
                        value=str(item.get("별명", "")),
                        key=f"card_nick_{card_id}",
                        placeholder="예: 키움, 토스",
                        label_visibility="collapsed"
                    )
                with cols[1]:
                    st.markdown("<div class='mob-only-label' style='font-size:0.76rem; color:#64748b; font-weight:600; margin-bottom:2px;'>종목 (이름 또는 티커)</div>", unsafe_allow_html=True)
                    raw_symbol = st.text_input(
                        "종목",
                        value=str(item.get("종목", "")),
                        key=f"card_symbol_{card_id}",
                        placeholder="예: QQQ, 삼성전자, SCHD",
                        label_visibility="collapsed"
                    )
                with cols[2]:
                    st.markdown("<div class='mob-only-label' style='font-size:0.76rem; color:#64748b; font-weight:600; margin-bottom:2px;'>매수 평단가 (원 또는 $)</div>", unsafe_allow_html=True)
                    avg = st.number_input(
                        "평단가",
                        min_value=0.0,
                        value=float(item.get("평단가", 0.0)),
                        step=1.0,
                        format="%g",
                        key=f"card_avg_{card_id}",
                        label_visibility="collapsed"
                    )
                with cols[3]:
                    st.markdown("<div class='mob-only-label' style='font-size:0.76rem; color:#64748b; font-weight:600; margin-bottom:2px;'>보유 수량 (주)</div>", unsafe_allow_html=True)
                    qty = st.number_input(
                        "수량",
                        min_value=0.0,
                        value=float(item.get("수량", 0.0)),
                        step=1.0,
                        format="%g",
                        key=f"card_qty_{card_id}",
                        label_visibility="collapsed"
                    )
                if show_account_col:
                    norm_preview = normalize_ticker(raw_symbol)
                    is_us_direct_item = bool(norm_preview and not is_korean_listed_ticker(norm_preview))
                    if is_us_direct_item:
                        st.session_state[f"card_tax_{card_id}"] = "일반"
                        saved_tax = "일반"
                    with cols[4]:
                        st.markdown("<div class='mob-only-label' style='font-size:0.76rem; color:#64748b; font-weight:600; margin-bottom:2px;'>계좌 구분</div>", unsafe_allow_html=True)
                        sel_tax = st.selectbox(
                            "계좌 구분",
                            account_select_options,
                            index=account_select_options.index(saved_tax),
                            key=f"card_tax_{card_id}",
                            disabled=is_us_direct_item,
                            label_visibility="collapsed"
                        )
                    del_col = cols[5]
                else:
                    sel_tax = saved_tax
                    del_col = cols[4]
                with del_col:
                    if st.button("🗑️", key=f"card_del_{card_id}", type="tertiary", use_container_width=True):
                        delete_index = i

                prev_symbol = str(item.get("종목", "") or "")
                prev_buy_fx = float(item.get("buy_fx", usd_krw if usd_krw > 0 else 1300.0))
                norm_prev = normalize_ticker(prev_symbol)
                norm_now = normalize_ticker(raw_symbol)
                buy_fx = prev_buy_fx
                if norm_now and norm_now != norm_prev and usd_krw > 0:
                    buy_fx = usd_krw

                next_cards.append({
                    "id": card_id,
                    "별명": nickname,
                    "종목": raw_symbol,
                    "평단가": float(avg),
                    "수량": float(qty),
                    "세금유형": sel_tax,
                    "buy_fx": buy_fx
                })

            if delete_index is not None:
                deleted_card = next_cards.pop(delete_index)
                for key in [f"card_nick_{deleted_card['id']}", f"card_symbol_{deleted_card['id']}", f"card_tax_{deleted_card['id']}", f"card_tax_override_{deleted_card['id']}", f"card_avg_{deleted_card['id']}", f"card_qty_{deleted_card['id']}", f"card_del_{deleted_card['id']}"]:
                    if key in st.session_state:
                        del st.session_state[key]
                st.session_state.portfolio_cards = next_cards
                save_portfolio(next_cards)
                st.rerun()

            if st.session_state.portfolio_cards != next_cards:
                st.session_state.portfolio_cards = next_cards
                save_portfolio(next_cards)

    if not st.session_state.portfolio_cards:
        with dashboard_spot:
            st.info("등록된 보유 종목이 없습니다. 아래 `➕ 종목 추가` 버튼을 눌러 종목을 추가해 주세요.")
        return

    rows = [
        (c["id"], str(c.get("별명", "")).strip(), c["종목"].strip(), c["평단가"], c["수량"], c.get("세금유형", "자동 추론"), c["buy_fx"])
        for c in st.session_state.portfolio_cards
        if c["종목"].strip() and c["평단가"] > 0 and c["수량"] > 0
    ]

    if not rows:
        with dashboard_spot:
            st.info("아래 입력창에 종목명(또는 티커), 평단가, 수량을 입력하면 상단에 실시간 포트폴리오 현황과 자산 비중 원 그래프가 표시됩니다.")
        return

    sum_cost_krw = 0.0
    sum_value_krw = 0.0
    sum_us_profit_krw = 0.0
    sum_us_pos_profit_krw = 0.0
    sum_isa_profit_krw = 0.0
    sum_isa_pos_profit_krw = 0.0
    sum_pension_profit_krw = 0.0
    sum_pension_pos_profit_krw = 0.0
    total_tax_krw = 0.0
    asset_results = []
    error_messages = []
    name_counts: Dict[str, int] = {}
    PALETTE = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#06b6d4", "#ec4899", "#6366f1", "#14b8a6", "#f97316"]

    for card_id, nickname, raw, avg, qty, user_tax_type, buy_fx in rows:
        sym = normalize_ticker(raw)
        quote = fetch_latest_quote(sym) if sym else {}
        if not quote:
            error_messages.append(raw)
            continue

        resolved_symbol = quote.get("symbol", sym)
        base_name = fetch_symbol_name(resolved_symbol)
        actual_tax_type = resolve_account_tax_type(user_tax_type, resolved_symbol, base_name)

        if nickname:
            display_name = base_name
            chart_label = f"{base_name} ({nickname})"
        else:
            cnt = name_counts.get(base_name, 0) + 1
            name_counts[base_name] = cnt
            display_name = f"{base_name} ({cnt})" if cnt > 1 else base_name
            chart_label = display_name

        cur = float(quote["price"])
        kr = is_korean_listed_ticker(resolved_symbol)

        cost_native = avg * qty
        val_native = cur * qty
        pnl_native = val_native - cost_native

        if kr:
            cost_krw = cost_native
            val_krw = val_native
            pnl_krw = pnl_native
        else:
            buy_fx_eff = buy_fx if buy_fx > 0 else usd_krw
            cost_krw = cost_native * buy_fx_eff
            val_krw = val_native * usd_krw
            pnl_krw = val_krw - cost_krw

        sum_cost_krw += cost_krw
        sum_value_krw += val_krw

        indiv_tax = 0.0
        if actual_tax_type == "해외ETF(15.4%)" and pnl_krw > 0:
            indiv_tax = pnl_krw * 0.154
            total_tax_krw += indiv_tax
        elif actual_tax_type == "미국직투(22%)":
            sum_us_profit_krw += pnl_krw
            if pnl_krw > 0:
                sum_us_pos_profit_krw += pnl_krw
        elif actual_tax_type == "ISA(9.9%)":
            sum_isa_profit_krw += pnl_krw
            if pnl_krw > 0:
                sum_isa_pos_profit_krw += pnl_krw
        elif actual_tax_type == "연금계좌(5.5%)":
            sum_pension_profit_krw += pnl_krw
            if pnl_krw > 0:
                sum_pension_pos_profit_krw += pnl_krw

        asset_results.append({
            "name": display_name,
            "nickname": nickname,
            "chart_label": chart_label,
            "kr": kr,
            "avg": avg,
            "qty": qty,
            "cur": cur,
            "cost_native": cost_native,
            "val_native": val_native,
            "pnl_native": pnl_native,
            "pnl_native_pct": (pnl_native / cost_native * 100) if cost_native else 0.0,
            "cost_krw": cost_krw,
            "val_krw": val_krw,
            "pnl_krw": pnl_krw,
            "pnl_pct": (pnl_krw / cost_krw * 100) if cost_krw else 0.0,
            "tax_type": actual_tax_type,
            "indiv_tax": indiv_tax,
            "card_id": card_id,
            "color": "#3b82f6",
        })

    # [아이디어 C] 보유 종목 리스트를 평가금액(비중)이 큰 순서로 자동 정렬하고 도넛 차트 색상과 1:1 매칭
    asset_results.sort(key=lambda x: x["val_krw"], reverse=True)
    for idx_sort, r_item in enumerate(asset_results):
        r_item["color"] = PALETTE[idx_sort % len(PALETTE)]

    with dashboard_spot:
        if usd_krw <= 0:
            st.warning("원/달러 환율(USDKRW)을 가져오지 못했습니다. 미국 자산의 원화 환산이 부정확할 수 있습니다.")

        if error_messages:
            for err in error_messages:
                st.warning(f"'{err}': 가격 데이터를 가져오지 못했습니다. 종목 이름이나 티커를 확인해 주세요.")

        if not asset_results:
            return

        # 상단 옵션 컨트롤 바: 세금 계산 적용을 해제하면 공제·통산 체크박스 등 세금 관련 메뉴가 완전히 숨겨지도록 처리
        hdr_c1, hdr_c2, hdr_c3 = st.columns([2.3, 0.85, 1.05], vertical_alignment="center")
        with hdr_c1:
            fx_info_str = f"<span style='font-size:0.82rem; color:#64748b; font-weight:500; white-space:nowrap;'>(실시간 환율 1$ = {usd_krw:,.1f}원)</span>" if usd_krw > 0 else ""
            st.markdown(f"<div style='font-size:1.22rem; font-weight:800; color:#0f172a;'>📊 포트폴리오 현황 & 자산 비중 {fx_info_str}</div>", unsafe_allow_html=True)
        with hdr_c2:
            apply_tax = st.checkbox("세금 계산 적용", value=st.session_state.get("port_apply_tax", True), key="port_apply_tax")
        with hdr_c3:
            if apply_tax:
                apply_deduction = st.checkbox(
                    "연 250만 공제·통산 반영",
                    value=st.session_state.get("port_apply_deduct", True),
                    key="port_apply_deduct",
                    help="체크 시 미국직투 전체 손익통산 후 연 250만 원(ISA는 200만 원) 기본공제를 적용합니다. 해제하면 수익 난 모든 종목에 즉시 세율(22% 등)을 곱해 계산합니다.",
                )
            else:
                apply_deduction = False

        if apply_deduction:
            us_tax = (sum_us_profit_krw - 2500000) * 0.22 if sum_us_profit_krw > 2500000 else 0.0
            isa_tax = (sum_isa_profit_krw - 2000000) * 0.099 if sum_isa_profit_krw > 2000000 else 0.0
            pension_tax = sum_pension_profit_krw * 0.055 if sum_pension_profit_krw > 0 else 0.0
        else:
            us_tax = sum_us_pos_profit_krw * 0.22
            isa_tax = sum_isa_pos_profit_krw * 0.099
            pension_tax = sum_pension_pos_profit_krw * 0.055

        if apply_tax:
            total_tax_krw += (us_tax + isa_tax + pension_tax)
        else:
            total_tax_krw = 0.0

        total_pnl_krw = sum_value_krw - sum_cost_krw
        total_pct = (total_pnl_krw / sum_cost_krw * 100) if sum_cost_krw > 0 else 0.0
        total_after_tax_pnl = total_pnl_krw - total_tax_krw
        total_after_tax_pct = (total_after_tax_pnl / sum_cost_krw * 100) if sum_cost_krw > 0 else 0.0
        display_eval_krw = (sum_value_krw - total_tax_krw) if apply_tax else sum_value_krw
        eff_total_pnl = total_after_tax_pnl if apply_tax else total_pnl_krw
        eff_total_pct = total_after_tax_pct if apply_tax else total_pct

        tot_color = "#d32f2f" if eff_total_pnl > 0 else "#1976d2" if eff_total_pnl < 0 else "#0f172a"
        pre_color = "#d32f2f" if total_pnl_krw > 0 else "#1976d2" if total_pnl_krw < 0 else "#0f172a"
        eval_title = "총 평가 자산 (세후 원화)" if apply_tax else "총 평가 자산 (세전 원화)"
        pnl_title = "세후 순수익금 (수익률)" if apply_tax else "총 수익금 (수익률)"

        # 1. 맨 위 전체 폭(100%) 1줄 총 평가 자산 요약 배너 (창 축소 시 2단 그리드로 자동 전환되어 글자 겹침 방지)
        if apply_tax:
            if total_tax_krw > 0:
                tax_str_tot = f"{total_tax_krw:,.0f}원"
            elif apply_deduction and (sum_us_pos_profit_krw > 0 or sum_isa_pos_profit_krw > 0):
                tax_str_tot = "0원 <span style='font-size:0.74rem; color:#64748b; font-weight:500;'>(공제 내)</span>"
            else:
                tax_str_tot = "0원"
            top_banner_html = (
                f"<div class='top-port-banner' style='background:#ffffff; border:1px solid #cbd5e1; border-radius:12px; padding:14px 18px; margin-bottom:14px; box-shadow:0 2px 6px rgba(0,0,0,0.03);'>"
                f"<div style='border-right:1px dashed #e2e8f0; padding-right:10px; display:flex; flex-direction:column; justify-content:center; min-width:0; overflow:hidden;'>"
                f"<div style='font-size:0.79rem; color:#64748b; font-weight:600; white-space:nowrap;'>{eval_title}</div>"
                f"<div style='font-size:clamp(1.22rem, 1.65vw, 1.52rem); font-weight:800; color:#0f172a; line-height:1.25; margin-top:3px; white-space:nowrap;'>{display_eval_krw:,.0f}원</div>"
                f"</div>"
                f"<div style='border-right:1px dashed #e2e8f0; padding-right:10px; display:flex; flex-direction:column; justify-content:center; min-width:0; overflow:hidden;'>"
                f"<div style='font-size:0.79rem; color:#64748b; font-weight:600; white-space:nowrap;'>{pnl_title}</div>"
                f"<div style='font-size:clamp(1.12rem, 1.45vw, 1.32rem); font-weight:800; color:{tot_color}; line-height:1.25; margin-top:3px; white-space:nowrap;'>{eff_total_pnl:+,.0f}원 <span style='font-size:0.92rem; font-weight:700;'>({eff_total_pct:+.2f}%)</span></div>"
                f"</div>"
                f"<div style='background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:9px 11px; display:flex; flex-direction:column; justify-content:center; min-height:58px; box-sizing:border-box; min-width:0; overflow:hidden;'>"
                f"<div style='font-size:0.75rem; color:#64748b; font-weight:500; white-space:nowrap;'>총 매수 원금</div>"
                f"<div style='font-size:0.96rem; font-weight:700; color:#1e293b; margin-top:3px; white-space:nowrap;'>{sum_cost_krw:,.0f}원</div>"
                f"</div>"
                f"<div style='background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:9px 11px; display:flex; flex-direction:column; justify-content:center; min-height:58px; box-sizing:border-box; min-width:0; overflow:hidden;'>"
                f"<div style='font-size:0.75rem; color:#64748b; font-weight:500; white-space:nowrap;'>세전 총 수익금</div>"
                f"<div style='font-size:0.96rem; font-weight:700; color:{pre_color}; margin-top:3px; white-space:nowrap;'>{total_pnl_krw:+,.0f}원 <span style='font-size:0.82rem; font-weight:600;'>({total_pct:+.2f}%)</span></div>"
                f"</div>"
                f"<div style='background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:9px 11px; display:flex; flex-direction:column; justify-content:center; min-height:58px; box-sizing:border-box; min-width:0; overflow:hidden;'>"
                f"<div style='font-size:0.75rem; color:#64748b; font-weight:500; white-space:nowrap;'>예상 세금 합계</div>"
                f"<div style='font-size:0.96rem; font-weight:700; color:#eab308; margin-top:3px; white-space:nowrap;'>{tax_str_tot}</div>"
                f"</div>"
                f"</div>"
            )
        else:
            top_banner_html = (
                f"<div class='top-port-banner-notax' style='background:#ffffff; border:1px solid #cbd5e1; border-radius:12px; padding:14px 18px; margin-bottom:14px; box-shadow:0 2px 6px rgba(0,0,0,0.03);'>"
                f"<div style='border-right:1px dashed #e2e8f0; padding-right:10px; display:flex; flex-direction:column; justify-content:center; min-width:0; overflow:hidden;'>"
                f"<div style='font-size:0.79rem; color:#64748b; font-weight:600; white-space:nowrap;'>총 평가 자산 (원화)</div>"
                f"<div style='font-size:clamp(1.22rem, 1.65vw, 1.52rem); font-weight:800; color:#0f172a; line-height:1.25; margin-top:3px; white-space:nowrap;'>{display_eval_krw:,.0f}원</div>"
                f"</div>"
                f"<div style='border-right:1px dashed #e2e8f0; padding-right:10px; display:flex; flex-direction:column; justify-content:center; min-width:0; overflow:hidden;'>"
                f"<div style='font-size:0.79rem; color:#64748b; font-weight:600; white-space:nowrap;'>총 수익금 (수익률)</div>"
                f"<div style='font-size:clamp(1.12rem, 1.45vw, 1.32rem); font-weight:800; color:{tot_color}; line-height:1.25; margin-top:3px; white-space:nowrap;'>{eff_total_pnl:+,.0f}원 <span style='font-size:0.92rem; font-weight:700;'>({eff_total_pct:+.2f}%)</span></div>"
                f"</div>"
                f"<div style='background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:9px 11px; display:flex; flex-direction:column; justify-content:center; min-height:58px; box-sizing:border-box; min-width:0; overflow:hidden;'>"
                f"<div style='font-size:0.75rem; color:#64748b; font-weight:500; white-space:nowrap;'>총 매수 원금</div>"
                f"<div style='font-size:0.96rem; font-weight:700; color:#1e293b; margin-top:3px; white-space:nowrap;'>{sum_cost_krw:,.0f}원</div>"
                f"</div>"
                f"</div>"
            )
        st.markdown(top_banner_html, unsafe_allow_html=True)

        # 2. 하단 2열 대시보드 배치: 좌측(보유 종목 카드 리스트) / 우측(자산 비중 원 그래프) — 상단 시작선 완벽 일치
        main_left, main_right = st.columns([1.45, 1.0])

        with main_left:
            for res in asset_results:
                asset_tax = 0.0
                tax_sub_note = ""
                if apply_tax:
                    if res['tax_type'] == "해외ETF(15.4%)":
                        asset_tax = res['indiv_tax'] if res['indiv_tax'] > 0 else 0.0
                        if asset_tax == 0:
                            tax_sub_note = "손실·과세없음"
                    elif res['tax_type'] == "미국직투(22%)":
                        if res['pnl_krw'] > 0 and sum_us_pos_profit_krw > 0:
                            asset_tax = us_tax * (res['pnl_krw'] / sum_us_pos_profit_krw)
                            if asset_tax == 0 and apply_deduction:
                                tax_sub_note = "250만 공제·통산내"
                        else:
                            tax_sub_note = "손실·과세없음"
                    elif res['tax_type'] == "ISA(9.9%)":
                        if res['pnl_krw'] > 0 and sum_isa_pos_profit_krw > 0:
                            asset_tax = isa_tax * (res['pnl_krw'] / sum_isa_pos_profit_krw)
                            if asset_tax == 0 and apply_deduction:
                                tax_sub_note = "200만 비과세내"
                        else:
                            tax_sub_note = "손실·과세없음"
                    elif res['tax_type'] == "연금계좌(5.5%)":
                        if res['pnl_krw'] > 0 and sum_pension_pos_profit_krw > 0:
                            asset_tax = pension_tax * (res['pnl_krw'] / sum_pension_pos_profit_krw)
                            tax_sub_note = "연금수령 5.5%"
                        else:
                            tax_sub_note = "과세이연·손실"
                    else:
                        tax_sub_note = "국내주식 비과세"

                after_tax_pnl = res['pnl_krw'] - asset_tax
                after_tax_val_krw = res['val_krw'] - asset_tax
                weight_pct = (res['val_krw'] / sum_value_krw * 100.0) if sum_value_krw > 0 else 0.0

                usd_tax = (asset_tax / usd_krw) if (not res['kr'] and usd_krw > 0) else 0.0
                after_tax_val_usd = res['val_native'] - usd_tax

                show_both_curr = not res['kr']
                val_main = f"{after_tax_val_krw:,.0f}원" if apply_tax else f"{res['val_krw']:,.0f}원"
                val_sub = f"(${after_tax_val_usd:,.2f})" if (show_both_curr and apply_tax) else f"(${res['val_native']:,.2f})" if show_both_curr else ""
                pnl_main = f"{res['pnl_krw']:+,.0f}원"
                pnl_sub = f"({'+' if res['pnl_native'] > 0 else '-' if res['pnl_native'] < 0 else ''}${abs(res['pnl_native']):,.2f})" if show_both_curr else ""
                tax_main = f"-{asset_tax:,.0f}원" if (apply_tax and asset_tax > 0) else "0원"
                pct_val = (after_tax_pnl / res['cost_krw'] * 100) if (apply_tax and res['cost_krw'] > 0) else res['pnl_pct']
                p_col_eff = "#d32f2f" if res['pnl_krw'] > 0 else "#1976d2" if res['pnl_krw'] < 0 else "#0f172a"
                a_col_eff = "#d32f2f" if after_tax_pnl > 0 else "#1976d2" if after_tax_pnl < 0 else "#0f172a"

                nick_badge_html = (
                    f"<span style='font-size:0.74rem; background:#f1f5f9; color:#334155; border:1px solid #cbd5e1; padding:1px 7px; border-radius:4px; font-weight:700;'>{html.escape(res['nickname'])}</span>"
                    if res.get("nickname")
                    else ""
                )
                if res['kr']:
                    sub_price_txt = f"평단 {res['avg']:,.0f}원 · 현재 {res['cur']:,.0f}원 · <b>{res['qty']:g}주</b>"
                else:
                    sub_price_txt = f"평단 ${res['avg']:,.2f} · 현재 ${res['cur']:,.2f} · <b>{res['qty']:g}주</b> <span style='color:#64748b;'>(순수 달러수익률 {res['pnl_native_pct']:+.2f}%)</span>"

                eval_col_lbl = "세후 평가액" if apply_tax else "평가액"
                pnl_col_lbl = "세전 수익금" if apply_tax else "총 수익금"
                pct_col_lbl = "세후 수익률" if apply_tax else "총 수익률"
                tax_col_lbl = "예상 세금"
                card_tax_pill = (
                    f"<span style='font-size:0.72rem; background:#fef3c7; color:#92400e; padding:1px 7px; border-radius:4px; font-weight:700; white-space:nowrap;'>{res['tax_type']}</span>"
                    if apply_tax
                    else ""
                )
                val_sub_html = f"<div style='font-size:0.74rem; color:#64748b; font-weight:500; white-space:nowrap;'>{val_sub}</div>" if val_sub else ""
                pnl_sub_html = f"<div style='font-size:0.74rem; color:{p_col_eff}; opacity:0.85; font-weight:500; white-space:nowrap;'>{pnl_sub}</div>" if pnl_sub else ""
                tax_sub_html = f"<div style='font-size:0.71rem; color:#94a3b8; font-weight:500; white-space:nowrap;'>({tax_sub_note})</div>" if tax_sub_note else ""

                if apply_tax:
                    metrics_row_html = (
                        f"<div class='port-card-metrics-4' style='background:#f8fafc; padding:8px 12px; border-radius:8px; border:1px solid #f1f5f9;'>"
                        f"<div style='min-width:0;'>"
                        f"<div style='font-size:0.75rem; color:#64748b; white-space:nowrap;'>{eval_col_lbl}</div>"
                        f"<div style='font-size:0.96rem; font-weight:700; color:#0f172a; margin-top:1px; white-space:nowrap;'>{val_main}</div>"
                        f"{val_sub_html}"
                        f"</div>"
                        f"<div style='min-width:0;'>"
                        f"<div style='font-size:0.75rem; color:#64748b; white-space:nowrap;'>{pnl_col_lbl}</div>"
                        f"<div style='font-size:0.96rem; font-weight:700; color:{p_col_eff}; margin-top:1px; white-space:nowrap;'>{pnl_main}</div>"
                        f"{pnl_sub_html}"
                        f"</div>"
                        f"<div style='min-width:0;'>"
                        f"<div style='font-size:0.75rem; color:#64748b; white-space:nowrap;'>{tax_col_lbl}</div>"
                        f"<div style='font-size:0.96rem; font-weight:700; color:#eab308; margin-top:1px; white-space:nowrap;'>{tax_main}</div>"
                        f"{tax_sub_html}"
                        f"</div>"
                        f"<div style='text-align:right; min-width:0;'>"
                        f"<div style='font-size:0.75rem; color:#64748b; white-space:nowrap;'>{pct_col_lbl}</div>"
                        f"<div style='font-size:1.02rem; font-weight:800; color:{a_col_eff}; margin-top:1px; white-space:nowrap;'>{pct_val:+.2f}%</div>"
                        f"</div>"
                        f"</div>"
                    )
                else:
                    metrics_row_html = (
                        f"<div class='port-card-metrics-3' style='background:#f8fafc; padding:8px 12px; border-radius:8px; border:1px solid #f1f5f9;'>"
                        f"<div style='min-width:0;'>"
                        f"<div style='font-size:0.75rem; color:#64748b; white-space:nowrap;'>{eval_col_lbl}</div>"
                        f"<div style='font-size:0.96rem; font-weight:700; color:#0f172a; margin-top:1px; white-space:nowrap;'>{val_main}</div>"
                        f"{val_sub_html}"
                        f"</div>"
                        f"<div style='min-width:0;'>"
                        f"<div style='font-size:0.75rem; color:#64748b; white-space:nowrap;'>{pnl_col_lbl}</div>"
                        f"<div style='font-size:0.96rem; font-weight:700; color:{p_col_eff}; margin-top:1px; white-space:nowrap;'>{pnl_main}</div>"
                        f"{pnl_sub_html}"
                        f"</div>"
                        f"<div style='text-align:right; min-width:0;'>"
                        f"<div style='font-size:0.75rem; color:#64748b; white-space:nowrap;'>{pct_col_lbl}</div>"
                        f"<div style='font-size:1.02rem; font-weight:800; color:{a_col_eff}; margin-top:1px; white-space:nowrap;'>{pct_val:+.2f}%</div>"
                        f"</div>"
                        f"</div>"
                    )

                st.markdown(
                    f"<div style='background:#ffffff; border:1px solid #e2e8f0; border-left:5px solid {res['color']}; border-radius:10px; padding:12px 16px; margin-bottom:8px;'>"
                    f"<div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:3px;'>"
                    f"<div style='display:flex; align-items:center; gap:6px; flex-wrap:wrap;'>"
                    f"<span style='font-weight:800; font-size:1.05rem; color:#0f172a;'>{res['name']}</span>"
                    f"{nick_badge_html}"
                    f"{card_tax_pill}"
                    f"</div>"
                    f"<span style='font-size:0.76rem; background:#eff6ff; color:#1d4ed8; padding:2px 9px; border-radius:999px; font-weight:700; white-space:nowrap;'>비중 {weight_pct:.1f}%</span>"
                    f"</div>"
                    f"<div style='font-size:0.81rem; color:#64748b; margin-bottom:10px;'>{sub_price_txt}</div>"
                    f"{metrics_row_html}"
                    f"</div>",
                    unsafe_allow_html=True
                )

        with main_right:
            with st.container(border=True):
                st.markdown("<div style='font-size:0.98rem; font-weight:800; color:#0f172a; padding-top:4px; margin-bottom:4px;'>🍩 보유 자산 비중 (원 그래프)</div>", unsafe_allow_html=True)
                labels = [r["chart_label"] for r in asset_results]
                values = [round(r["val_krw"]) for r in asset_results]
                colors = [r["color"] for r in asset_results]

                # 도넛 조각 내부에는 깨알 같은 긴 종목명 대신 큼직한 '비중(%)' 숫자만 표시하고, 아래에 깔끔한 종목별 비중 리스트를 배치
                pie_fig = go.Figure(
                    data=[
                        go.Pie(
                            labels=labels,
                            values=values,
                            hole=0.55,
                            marker=dict(colors=colors, line=dict(color="#ffffff", width=2)),
                            textinfo="percent",
                            textposition="inside",
                            insidetextorientation="horizontal",
                            insidetextfont=dict(size=13, color="#ffffff", family="Arial, sans-serif"),
                            hovertemplate="<b>%{label}</b><br>평가액(원화): %{value:,.0f}원<br>비중: %{percent}<extra></extra>",
                        )
                    ]
                )
                pie_fig.update_layout(
                    height=265,
                    margin=dict(l=10, r=10, t=8, b=8),
                    showlegend=False,
                    annotations=[
                        dict(
                            text=f"<b>총 {len(asset_results)}종목</b><br><span style='font-size:12px; color:#64748b;'>{sum_value_krw/10000:,.0f}만 원</span>",
                            x=0.5,
                            y=0.5,
                            font_size=14,
                            showarrow=False,
                        )
                    ],
                )
                render_plotly_chart(pie_fig)

                # 종목별 색상·이름·평가액·비중 한눈에 보기 리스트 + 하단 국가별 비중 막대 (충분한 하단 여백 확보)
                sorted_assets = sorted(asset_results, key=lambda x: x["val_krw"], reverse=True)
                legend_rows_html = "<div style='display:flex; flex-direction:column; gap:6px; margin-top:6px; margin-bottom:14px;'>"
                for r in sorted_assets:
                    w_p = (r["val_krw"] / sum_value_krw * 100.0) if sum_value_krw > 0 else 0.0
                    legend_rows_html += (
                        f"<div style='display:flex; justify-content:space-between; align-items:center; font-size:0.82rem; padding:5px 10px; background:#f8fafc; border-radius:6px;'>"
                        f"<div style='display:flex; align-items:center; gap:6px; min-width:0; flex:1 1 auto;'>"
                        f"<span style='display:inline-block; width:10px; height:10px; border-radius:50%; background:{r['color']}; flex-shrink:0;'></span>"
                        f"<span style='font-weight:700; color:#1e293b; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;' title='{html.escape(r['chart_label'])}'>{html.escape(r['chart_label'])}</span>"
                        f"</div>"
                        f"<div style='flex-shrink:0; font-weight:700; color:#0f172a; margin-left:8px;'>"
                        f"<span style='color:#64748b; font-weight:500; font-size:0.78rem; margin-right:6px;'>{r['val_krw']:,.0f}원</span>"
                        f"<span style='color:#1d4ed8;'>{w_p:.1f}%</span>"
                        f"</div>"
                        f"</div>"
                    )
                legend_rows_html += "</div>"

                # 국가별(미국 vs 한국) 비중 바 요약
                us_val_sum = sum(r["val_krw"] for r in asset_results if not r["kr"])
                kr_val_sum = sum(r["val_krw"] for r in asset_results if r["kr"])
                us_w = (us_val_sum / sum_value_krw * 100.0) if sum_value_krw > 0 else 0.0
                kr_w = (kr_val_sum / sum_value_krw * 100.0) if sum_value_krw > 0 else 0.0

                legend_rows_html += (
                    f"<div style='padding:12px 4px 14px 4px; border-top:1px dashed #e2e8f0;'>"
                    f"<div style='display:flex; justify-content:space-between; font-size:0.8rem; font-weight:700; color:#334155; margin-bottom:8px;'>"
                    f"<span><span style='color:#2563eb;'>●</span> 미국 직투 {us_w:.1f}% ({us_val_sum:,.0f}원)</span>"
                    f"<span><span style='color:#10b981;'>●</span> 국내 상장 {kr_w:.1f}% ({kr_val_sum:,.0f}원)</span>"
                    f"</div>"
                    f"<div style='display:flex; height:14px; border-radius:999px; overflow:hidden; background:#e2e8f0;'>"
                    f"<div style='width:{us_w:.1f}%; background:#2563eb;'></div>"
                    f"<div style='width:{kr_w:.1f}%; background:#10b981;'></div>"
                    f"</div>"
                    f"</div>"
                )
                st.markdown(legend_rows_html, unsafe_allow_html=True)


def run_comparison_analysis(tickers_in: List[str], start_date: dt.date, end_date: dt.date) -> None:
    valid_raw_tickers = [t.strip() for t in tickers_in if t.strip()]
    if not valid_raw_tickers:
        return

    if start_date >= end_date:
        st.error("시작일은 종료일보다 빠른 날짜여야 합니다.")
        return

    series_list = []
    col_to_symbol = {}
    
    for raw_t in valid_raw_tickers:
        sym = normalize_ticker(raw_t)
        if not sym:
            continue
            
        # 보유자산과 동일하게 현재가 조회를 통해 정확한 심볼과 이름 확보
        quote = fetch_latest_quote(sym)
        resolved_symbol = quote.get("symbol", sym) if quote else sym
        display_name = fetch_symbol_name(resolved_symbol)
        
        # 이름 조회가 안된 경우 입력값 기반으로 폴백
        if not display_name or display_name == resolved_symbol:
            if re.match(r'^[a-zA-Z]+$', raw_t):
                display_name = raw_t.upper()
            else:
                display_name = resolved_symbol

        # 중복된 이름 처리
        col_name = display_name
        counter = 1
        while any(s.name == col_name for s in series_list):
            col_name = f"{display_name} ({counter})"
            counter += 1

        data = fetch_price_history(resolved_symbol, start_date, end_date)
        if data.empty:
            st.warning(f"'{raw_t}' ({resolved_symbol}): 가격 데이터를 가져오지 못했습니다.")
            continue
            
        s = data["close"].copy().rename(col_name)
        # 종료일이 오늘 이후인 경우 실시간 현재가(fast_info)를 마지막 데이터에 반영하여 포트폴리오 탭과 100% 일치시킴
        if end_date >= dt.date.today() and quote and float(quote.get("price", 0)) > 0 and not s.empty:
            s.iloc[-1] = float(quote["price"])
        series_list.append(s)
        col_to_symbol[col_name] = resolved_symbol

    if not series_list:
        st.error("가져온 가격 데이터가 없습니다. 종목 이름이나 코드를 확인해 주세요.")
        return
    # 날짜 정렬 및 병합 (pandas 3.0 호환)
    price_df = pd.concat(series_list, axis=1).sort_index()

    # MDD 계산
    dd_df = pd.DataFrame(
        {col: compute_drawdown(price_df[col].dropna()) for col in price_df.columns}
    )

    # ---------------- 고점 대비 하락률(MDD) 추이 그래프 ----------------
    dd_fig = go.Figure()
    mdd_info = []
    DEFAULT_COLORS = ['#636EFA', '#EF553B', '#00CC96', '#AB63FA', '#FFA15A', '#19D3F3', '#FF6692']

    for idx, col in enumerate(dd_df.columns):
        series = dd_df[col].dropna()
        if series.empty:
            continue
        mdd = series.min()
        current_dd = series.iloc[-1]
        line_color = DEFAULT_COLORS[idx % len(DEFAULT_COLORS)]
        mdd_info.append((col, mdd, current_dd, line_color, col_to_symbol.get(col, col)))

        y_vals = series.values * 100
        custom_text = [f"<span style=\"color:{'#d32f2f' if v > 0 else '#1976d2' if v < 0 else 'inherit'}\">{v:+.2f}%</span>" for v in y_vals]
        dd_fig.add_trace(
            go.Scatter(
                x=series.index,
                y=y_vals,
                mode="lines",
                name=col,
                line=dict(color=line_color),
                customdata=custom_text,
                hovertemplate=f'{col}: %{{customdata}}<extra></extra>',
            )
        )

    st.markdown(
        """
        <div style='display:flex; flex-wrap:wrap; justify-content:space-between; align-items:baseline; gap:4px 10px; margin:6px 0 4px 2px;'>
            <div style='font-size:0.98rem; font-weight:700; color:#1e293b;'>📉 고점 대비 하락률 추이 비교</div>
            <div style='font-size:0.80rem; font-weight:600; color:#64748b;'>◀ 좌측: 하락률 (%) · 최저점 = 역대 최대 낙폭(MDD)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    dd_fig.update_layout(
        xaxis=dict(hoverformat="%Y-%m-%d", tickfont=dict(size=10, color="#64748b")),
        yaxis=dict(ticksuffix="%", tickfont=dict(size=10, color="#475569")),
        hovermode="x unified",
        template="plotly_white",
        height=350,
        margin=dict(l=4, r=8, t=10, b=46),
        legend=dict(orientation="h", yanchor="top", y=-0.14, xanchor="center", x=0.5, font=dict(size=11)),
        showlegend=True
    )
    render_plotly_chart(dd_fig)

    if mdd_info:
        cols = st.columns(len(mdd_info))
        for col_idx, (col, mdd, current_dd, line_color, resolved_sym) in enumerate(mdd_info):
            mdd_val = mdd * 100
            cur_val = current_dd * 100
            mdd_color = "#d32f2f" if mdd_val > 0 else "#1976d2" if mdd_val < 0 else "inherit"
            cur_color = "#d32f2f" if cur_val > 0 else "#1976d2" if cur_val < 0 else "inherit"
            
            with cols[col_idx]:
                with st.container(border=True):
                    series = dd_df[col].dropna()
                    price_series = price_df[col].dropna()
                    total_days = len(series)
                    
                    # 실제 데이터 기간 및 MDD 발생일
                    s_start = series.index[0].strftime("%Y.%m.%d") if total_days > 0 else "-"
                    s_end = series.index[-1].strftime("%Y.%m.%d") if total_days > 0 else "-"
                    mdd_date_str = series.idxmin().strftime("%Y.%m.%d") if total_days > 0 else "-"
                    years_cnt = total_days / 252.0
                    
                    # 현재가 및 전고점 가격 산출 (추가 하락폭 및 목표 주가 역산용)
                    cur_price = float(price_series.iloc[-1]) if not price_series.empty else 0.0
                    peak_price = cur_price / (1.0 + current_dd) if (1.0 + current_dd) > 0 else cur_price
                    is_kr = is_korean_listed_ticker(resolved_sym)
                    is_idx = resolved_sym.startswith("^")

                    def _fmt_p(p_val: float) -> str:
                        if is_kr:
                            return f"{p_val:,.0f}원"
                        elif is_idx:
                            return f"{p_val:,.2f}pt"
                        return f"${p_val:,.2f}"

                    cond_days_cur = (series >= current_dd).sum()
                    rec_rate_cur = cond_days_cur / total_days * 100 if total_days > 0 else 0
                    
                    if rec_rate_cur >= 90:
                        rec_color = "#2563eb"  # Blue (개별주 매수권)
                    elif rec_rate_cur >= 80:
                        rec_color = "#059669"  # Green (ETF 매수권)
                    else:
                        rec_color = "#d97706"  # Amber (관망/대기)

                    st.markdown(
                        f"<div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:2px;'>"
                        f"<span style='font-weight:700; font-size:1.05rem;'><span style='color:{line_color};'>■</span> {col}</span>"
                        f"<span style='font-size:0.75rem; color:#64748b; background:#f1f5f9; padding:2px 7px; border-radius:4px;'>{s_start}~{s_end} ({years_cnt:.1f}년)</span>"
                        f"</div>"
                        f"<div style='display:flex; justify-content:space-between; align-items:baseline; margin-bottom:0.4rem;'>"
                        f"<div><span style='font-size:0.84rem; color:#6b7280;' title='조회 기간 중 고점 대비 가장 많이 빠졌던 최악의 하락 기록'>역대 최대 낙폭 (MDD)</span>"
                        f"<div style='font-size:1.45rem; font-weight:700; color:{mdd_color};'>{mdd_val:+.2f}% <span style='font-size:0.78rem; color:#94a3b8; font-weight:400;'>({mdd_date_str})</span></div></div>"
                        f"<div style='text-align:right;'><span style='font-size:0.84rem; color:#6b7280;'>현재가 / 전고점</span>"
                        f"<div style='font-size:0.95rem; font-weight:600; color:#334155;'>{_fmt_p(cur_price)} <span style='color:#94a3b8; font-weight:400;'>/ {_fmt_p(peak_price)}</span></div></div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                    
                    html_cur = f"""
                    <div style='display: flex; justify-content: space-between; align-items: flex-end; padding: 10px 12px; background:#f8fafc; border-radius:8px; border:1px solid #e2e8f0; margin-bottom:0.65rem;'>
                        <div>
                            <div style='font-size:0.82rem; color:#64748b; margin-bottom:0.1rem;' title='전고점(가장 비쌌던 가격) 대비 현재 주가가 몇 % 할인되어 있는지 나타냅니다.'>현재 고점 대비 하락률</div>
                            <div style='font-size:1.4rem; font-weight:700; color:{cur_color};'>{cur_val:+.2f}%</div>
                        </div>
                        <div style='text-align: right;'>
                            <div style='font-size:0.82rem; color:#64748b; margin-bottom:0.1rem;' title='과거 전체 거래일 중 오늘보다 고점 대비 하락률이 얕았던 날의 비율입니다.'>현재 역사적 회복률</div>
                            <div style='font-size:1.4rem; font-weight:700; color:{rec_color};'>{rec_rate_cur:.1f}%</div>
                        </div>
                    </div>
                    """
                    st.markdown(html_cur, unsafe_allow_html=True)

                    # --- 통합 5% 단위 고점 대비 하락률 & 목표 회복률·매수 기준표 (상단 요약표를 흡수하여 한눈에 표시) ---
                    stock_max_mdd_abs = abs(mdd_val) if not pd.isna(mdd_val) else 0
                    stock_max_bin = max(10, int(np.ceil(stock_max_mdd_abs / 5.0) * 5))
                    stock_bins = list(range(5, stock_max_bin + 5, 5))

                    html = "<div style='display: flex; flex-direction: column; gap: 5px; font-size: 0.85rem; margin-top: 4px;'>"
                    html += "<div style='display: flex; justify-content: space-between; padding: 0 10px 3px 10px; font-size: 0.77rem; color: #64748b; font-weight: 600;'>"
                    html += "<span>고점 대비 하락률 (목표 주가 · 매수 기준)</span><span>현재가 대비 · 회복률</span></div>"

                    current_bucket_idx = -1
                    if -cur_val >= stock_bins[-1]:
                        current_bucket_idx = len(stock_bins) - 1
                    elif -cur_val >= 2.5:
                        for i in range(len(stock_bins)):
                            low_b = stock_bins[i] - 2.5
                            high_b = stock_bins[i] + 2.5
                            if low_b <= -cur_val < high_b:
                                current_bucket_idx = i
                                break

                    marked_80 = False
                    marked_90 = False
                    marked_95 = False

                    for i, th_val in enumerate(stock_bins):
                        th = -th_val / 100.0
                        cond_days = (series >= th).sum()
                        rec_rate = cond_days / total_days * 100 if total_days > 0 else 0
                        bin_price = peak_price * (1.0 + th)
                        label = f"<b>-{th_val}%</b> <span style='font-size:0.78rem; opacity:0.9;'>({_fmt_p(bin_price)})</span>"

                        # 80%(ETF 기준), 90%(개별주 기준), 95%(극저점) 최초 진입 구간 배지 표시
                        milestone_badge = ""
                        if not marked_80 and rec_rate >= 80.0:
                            marked_80 = True
                            if rec_rate < 90.0:
                                milestone_badge = "<span style='font-size:0.7rem; background:#d1fae5; color:#047857; padding:1px 6px; border-radius:4px; font-weight:700; margin-left:4px; white-space:nowrap;'>⭐ ETF매수선(80%↑)</span>"
                        if not marked_90 and rec_rate >= 90.0:
                            marked_90 = True
                            milestone_badge = "<span style='font-size:0.7rem; background:#dbeafe; color:#1d4ed8; padding:1px 6px; border-radius:4px; font-weight:700; margin-left:4px; white-space:nowrap;'>🎯 개별주매수선(90%↑)</span>"
                        elif not marked_95 and rec_rate >= 95.0:
                            marked_95 = True
                            milestone_badge = "<span style='font-size:0.7rem; background:#fee2e2; color:#b91c1c; padding:1px 6px; border-radius:4px; font-weight:700; margin-left:4px; white-space:nowrap;'>🔥 극저점(95%↑)</span>"

                        is_current = (i == current_bucket_idx)
                        if is_current:
                            bg_color = "#dbeafe"
                            current_style = "border: 2px solid #2563eb; box-shadow: 0 2px 4px rgba(37, 99, 235, 0.15);"
                            val_color = "#1d4ed8"
                            label_color = "#1e3a8a"
                        elif rec_rate >= 95:
                            bg_color = "#fef2f2"
                            current_style = "border: 1px solid #fecaca;"
                            val_color = "#b91c1c"
                            label_color = "#991b1b"
                        elif rec_rate >= 90:
                            bg_color = "#eff6ff"
                            current_style = "border: 1px solid #bfdbfe;"
                            val_color = "#1d4ed8"
                            label_color = "#1e40af"
                        elif rec_rate >= 80:
                            bg_color = "#ecfdf5"
                            current_style = "border: 1px solid #a7f3d0;"
                            val_color = "#047857"
                            label_color = "#065f46"
                        else:
                            bg_color = "transparent"
                            current_style = "border: 1px solid #f1f5f9;"
                            val_color = "#0f172a"
                            label_color = "#475569"

                        cur_tag = " <span style='font-weight:700; color:#1d4ed8; white-space:nowrap;'>👈 현재 부근</span>" if is_current else ""
                        if not is_current and th < current_dd and (1.0 + current_dd) > 0:
                            add_drop_pct = ((1.0 + th) / (1.0 + current_dd) - 1.0) * 100.0
                            add_drop_html = f"<span style='font-size:0.73rem; color:#64748b; font-weight:500; margin-right:6px;'>추가 {add_drop_pct:+.1f}%</span>"
                        else:
                            add_drop_html = ""

                        font_weight = "700" if (rec_rate >= 80 or is_current) else "500"
                        html += f"<div style='display: flex; justify-content: space-between; align-items: center; background-color: {bg_color}; padding: 6px 10px; border-radius: 6px; {current_style}'>"
                        html += f"<span style='color: {label_color}; display:flex; align-items:center; flex-wrap:wrap; gap:2px;'>{label}{milestone_badge}{cur_tag}</span>"
                        html += f"<span style='white-space:nowrap;'>{add_drop_html}<span style='font-weight: {font_weight}; color: {val_color};'>{rec_rate:.1f}%</span></span>"
                        html += "</div>"

                    html += "</div>"
                    st.markdown(html, unsafe_allow_html=True)

        with st.expander("🌱 핵심 용어 정리 (고점 대비 하락률 · MDD · 역사적 회복률)", expanded=False):
            st.markdown("""
            <div style='font-size: 0.88rem; color: #334155; line-height: 1.65;'>
                • <b>현재 고점 대비 하락률:</b> 이전 최고가(전고점)에서 <b>지금 현재</b> 주가가 몇 % 할인(하락)되어 있는지를 뜻합니다.<br>
                • <b>역대 최대 낙폭 (MDD, Maximum Drawdown):</b> 조회한 전체 기간 중 주가가 고점 대비 <b>가장 많이 떨어졌던 최악의 폭락 기록(역대 최저점)</b> 딱 하나를 뜻합니다.<br>
                • <b>역사적 회복률:</b> 과거 전체 거래일 중 오늘보다 고점 대비 하락률이 얕았던(덜 빠졌던) 날의 비율입니다. 예를 들어 <b>회복률 80%</b>는 과거 전체 기간 중 상위 20% 안에 드는 깊은 조정 구간에 왔다는 뜻이며, 우상향하는 자산에서 이 시점에 매수했을 때 결국 전고점을 회복했던 역사적 확률을 의미합니다.<br>
                • <b>권장 매수 기준:</b> 변동성이 완만한 <b>지수·ETF는 회복률 80% 이상(⭐)</b>, 개별 기업 리스크가 있는 <b>개별 주식은 회복률 90% 이상(🎯)</b>일 때 분할 매수에 유리합니다.
            </div>
            """, unsafe_allow_html=True)



def _get_portfolio_top_tickers(max_count: int = 3) -> List[str]:
    """내 포트폴리오 보유 종목을 평가 금액(비중)이 큰 순서(내림차순)로 상위 max_count개 반환합니다."""
    cards = st.session_state.get("portfolio_cards")
    if cards is None:
        cards = load_portfolio()
    if not cards:
        return []

    fx_q = fetch_latest_quote("USDKRW=X")
    usd_krw = float(fx_q["price"]) if fx_q and fx_q.get("price") else 1350.0

    ticker_val_map: Dict[str, float] = {}
    ticker_label_map: Dict[str, str] = {}
    for c in cards:
        raw_t = str(c.get("종목", "")).strip()
        if not raw_t:
            continue
        avg = float(c.get("평단가", 0.0) or 0.0)
        qty = float(c.get("수량", 0.0) or 0.0)
        norm_t = normalize_ticker(raw_t) or raw_t
        kr = is_korean_listed_ticker(norm_t)
        quote = fetch_latest_quote(norm_t)
        cur_p = float(quote["price"]) if quote and quote.get("price") else avg
        eff_qty = qty if qty > 0 else 1.0
        val_krw = (cur_p * eff_qty) if kr else (cur_p * eff_qty * usd_krw)
        ticker_val_map[norm_t] = ticker_val_map.get(norm_t, 0.0) + val_krw
        if norm_t not in ticker_label_map:
            ticker_label_map[norm_t] = raw_t

    sorted_norms = sorted(ticker_val_map.keys(), key=lambda k: ticker_val_map[k], reverse=True)
    return [ticker_label_map[k] for k in sorted_norms[:max_count]]


def _set_shared_tickers(t1: str, t2: str, t3: str):
    for k, v in [("cmp_1", t1), ("cmp_2", t2), ("cmp_3", t3)]:
        st.session_state[k] = v
        st.session_state[f"mdd_{k}"] = v
        st.session_state[f"sim_{k}"] = v
    sync_settings()


def _sync_shared_toolbar(src_prefix: str):
    other_prefix = "sim" if src_prefix == "mdd" else "mdd"
    for base_k in ["cmp_1", "cmp_2", "cmp_3", "cmp_period_preset", "cmp_start", "cmp_end"]:
        src_k = f"{src_prefix}_{base_k}"
        if src_k in st.session_state:
            val = st.session_state[src_k]
            st.session_state[base_k] = val
            st.session_state[f"{other_prefix}_{base_k}"] = val
    sync_settings()


def render_shared_ticker_bar(tab_prefix: str) -> tuple:
    """하락률(MDD) 탭과 백테스팅 탭에서 공통으로 사용하는 스마트 종목·기간 입력 툴바."""
    today = dt.date.today()
    min_allowed_date = dt.date(1920, 1, 1)
    period_presets = {
        "최근 1년": 1,
        "최근 3년": 3,
        "최근 5년": 5,
        "최근 10년 (기본)": 10,
        "최근 20년": 20,
        "📅 직접 날짜 설정": 0,
    }
    if st.session_state.get("cmp_period_preset") not in period_presets:
        st.session_state["cmp_period_preset"] = "최근 10년 (기본)"

    for base_k, default_v in [
        ("cmp_1", st.session_state.get("cmp_1", "QQQ")),
        ("cmp_2", st.session_state.get("cmp_2", "")),
        ("cmp_3", st.session_state.get("cmp_3", "")),
        ("cmp_period_preset", st.session_state.get("cmp_period_preset", "최근 10년 (기본)")),
        ("cmp_start", st.session_state.get("cmp_start", today - dt.timedelta(days=365 * 10))),
        ("cmp_end", st.session_state.get("cmp_end", today)),
    ]:
        pref_k = f"{tab_prefix}_{base_k}"
        if pref_k not in st.session_state:
            st.session_state[pref_k] = default_v

    with st.container(border=True):
        # 상단 원클릭 빠른 종목 채우기 바 (on_click 콜백으로 위젯 렌더링 전 세션 상태 안전하게 변경)
        pf_top = _get_portfolio_top_tickers(3)
        padded_pf = (pf_top + ["", "", ""])[:3]
        q_cols = st.columns([1.05, 1.35, 1.45, 1.55, 1.65], vertical_alignment="center")
        with q_cols[0]:
            st.markdown("<div class='single-line-btn-row' style='font-size:0.82rem; font-weight:700; color:#475569; white-space:nowrap;'>⚡ 빠른 종목 채우기</div>", unsafe_allow_html=True)
        with q_cols[1]:
            pf_label = f"💼 내 포트폴리오 TOP {len(pf_top)}" if pf_top else "💼 내 포트폴리오"
            st.button(
                pf_label,
                key=f"{tab_prefix}_btn_pf",
                use_container_width=True,
                disabled=(len(pf_top) == 0),
                on_click=_set_shared_tickers,
                args=(padded_pf[0], padded_pf[1], padded_pf[2]),
            )
        with q_cols[2]:
            st.button(
                "🇺🇸 미 대표 (QQQ·SPY·SCHD)",
                key=f"{tab_prefix}_btn_us",
                use_container_width=True,
                on_click=_set_shared_tickers,
                args=("QQQ", "SPY", "SCHD"),
            )
        with q_cols[3]:
            st.button(
                "🔥 나스닥 1·2·3배 (QQQ·QLD·TQQQ)",
                key=f"{tab_prefix}_btn_lev",
                use_container_width=True,
                on_click=_set_shared_tickers,
                args=("QQQ", "QLD", "TQQQ"),
            )
        with q_cols[4]:
            st.button(
                "🇰🇷 국내 대표 (삼전·하이닉스·KODEX200)",
                key=f"{tab_prefix}_btn_kr",
                use_container_width=True,
                on_click=_set_shared_tickers,
                args=("삼성전자", "SK하이닉스", "KODEX 200"),
            )

        # 메인 4열 컴팩트 입력창 (종목 1, 2, 3 + 기간 빠른 선택)
        in_cols = st.columns([1.2, 1.2, 1.2, 1.1])
        with in_cols[0]:
            t1_raw = st.text_input(
                "종목 1 (필수)",
                key=f"{tab_prefix}_cmp_1",
                placeholder="예: QQQ, 나스닥100",
                on_change=_sync_shared_toolbar,
                args=(tab_prefix,),
            )
        with in_cols[1]:
            t2_raw = st.text_input(
                "종목 2 (비교 선택)",
                key=f"{tab_prefix}_cmp_2",
                placeholder="예: SCHD, 삼성전자",
                on_change=_sync_shared_toolbar,
                args=(tab_prefix,),
            )
        with in_cols[2]:
            t3_raw = st.text_input(
                "종목 3 (비교 선택)",
                key=f"{tab_prefix}_cmp_3",
                placeholder="예: QLD, KODEX 200",
                on_change=_sync_shared_toolbar,
                args=(tab_prefix,),
            )
        with in_cols[3]:
            sel_preset = st.selectbox(
                "조회 기간",
                list(period_presets.keys()),
                key=f"{tab_prefix}_cmp_period_preset",
                on_change=_sync_shared_toolbar,
                args=(tab_prefix,),
            )

        years_sel = period_presets.get(sel_preset, 10)
        if years_sel > 0:
            start_date = today - dt.timedelta(days=365 * years_sel)
            end_date = today
            st.session_state["cmp_start"] = start_date
            st.session_state["cmp_end"] = end_date
        else:
            d_cols = st.columns(2)
            with d_cols[0]:
                start_date = st.date_input(
                    "시작일",
                    min_value=min_allowed_date,
                    max_value=today,
                    key=f"{tab_prefix}_cmp_start",
                    on_change=_sync_shared_toolbar,
                    args=(tab_prefix,),
                )
            with d_cols[1]:
                end_date = st.date_input(
                    "종료일",
                    min_value=min_allowed_date,
                    max_value=today,
                    key=f"{tab_prefix}_cmp_end",
                    on_change=_sync_shared_toolbar,
                    args=(tab_prefix,),
                )

    st.session_state["sim_t1"] = t1_raw
    st.session_state["sim_t2"] = t2_raw
    st.session_state["sim_t3"] = t3_raw
    st.session_state["sim_start"] = start_date
    st.session_state["sim_end"] = end_date
    return [t1_raw, t2_raw, t3_raw], start_date, end_date


def render_mdd_section():
    st.markdown("### 📉 고점 대비 하락률(MDD) · 목표 매수가 역산")
    tickers, start_date, end_date = render_shared_ticker_bar("mdd")
    run_comparison_analysis(tickers, start_date, end_date)


def run_investment_simulation(
    tickers_with_id: List[tuple],
    start_date: dt.date,
    end_date: dt.date,
    sim_type: str,
    amount_krw: float,
):
    fx_q_now = fetch_latest_quote("USDKRW=X")
    usd_krw_now = float(fx_q_now["price"]) if (fx_q_now and float(fx_q_now.get("price", 0)) > 0) else 1350.0

    # 상단 결과 비교 헤더 바: 세금 계산 적용을 해제하면 계좌 구분 등 세금 관련 메뉴가 완전히 숨겨지도록 처리
    curr_options = ["원화 기준 (환율 반영)", "미국주식 달러($) (환율 제외)"]
    if st.session_state.get("sim_currency_mode") not in curr_options:
        st.session_state["sim_currency_mode"] = curr_options[0]

    acc_options = ["일반 계좌 (자동)", "ISA 계좌 (9.9%)", "연금계좌 (5.5%)"]
    cur_acc_saved = str(st.session_state.get("sim_account_type", ""))
    if cur_acc_saved not in acc_options:
        if "ISA" in cur_acc_saved:
            st.session_state["sim_account_type"] = acc_options[1]
        elif "연금" in cur_acc_saved or "IRP" in cur_acc_saved:
            st.session_state["sim_account_type"] = acc_options[2]
        else:
            st.session_state["sim_account_type"] = acc_options[0]

    # 비교 종목 중 국내 상장 종목이 하나라도 있는지 확인 (미국 직투 종목은 ISA·연금 가입 불가)
    has_kr_ticker = any(
        is_korean_listed_ticker(normalize_ticker(raw_t))
        for _, raw_t in tickers_with_id
        if normalize_ticker(raw_t)
    )
    show_tax_now = bool(st.session_state.get("sim_apply_tax", True))

    hdr_c1, hdr_c2, hdr_c3, hdr_c4 = st.columns([1.55, 1.35, 0.95, 0.72], vertical_alignment="center")
    with hdr_c1:
        st.markdown(
            f"<div style='font-size:1.18rem; font-weight:800; color:#0f172a;'>💰 백테스팅 결과 비교 "
            f"<span style='font-size:0.8rem; color:#64748b; font-weight:500;'>(현재 환율 1$ = {usd_krw_now:,.1f}원)</span></div>",
            unsafe_allow_html=True,
        )
    with hdr_c2:
        currency_mode = st.radio(
            "미국주식 통화 기준",
            curr_options,
            horizontal=True,
            key="sim_currency_mode",
            on_change=sync_settings,
            label_visibility="collapsed",
        )
    with hdr_c4:
        apply_tax = st.checkbox(
            "세금 계산 적용",
            value=show_tax_now,
            key="sim_apply_tax",
        )
    with hdr_c3:
        if apply_tax and has_kr_ticker:
            sim_account_type = st.selectbox(
                "국내상장 절세계좌",
                acc_options,
                key="sim_account_type",
                on_change=sync_settings,
                label_visibility="collapsed",
                help="미국 직투 종목(QQQ, QLD, SCHD 등)은 ISA·연금계좌에서 매수할 수 없으므로 일반 해외주식(22%)이 고정 적용되며, 국내 상장 ETF에만 선택한 절세계좌 세율이 적용됩니다.",
            )
        else:
            sim_account_type = "일반 계좌 (자동)"

    is_usd_mode = currency_mode.startswith("미국주식 달러")

    fig = go.Figure()
    ret_fig = go.Figure()
    results = []
    valid_df_for_plot = None

    for sim_id, raw_t in tickers_with_id:
        norm_ticker = normalize_ticker(raw_t)
        if not norm_ticker:
            continue

        quote = fetch_latest_quote(norm_ticker)
        resolved_symbol = quote.get("symbol", norm_ticker) if quote else norm_ticker
        display_name = fetch_symbol_name(resolved_symbol)

        if not display_name or display_name == resolved_symbol:
            if re.match(r"^[a-zA-Z]+$", raw_t):
                display_name = raw_t.upper()
            else:
                display_name = resolved_symbol

        df = fetch_price_history(resolved_symbol, start_date, end_date)
        if df.empty:
            st.warning(f"'{raw_t}' ({resolved_symbol}): 가격 데이터를 가져오지 못했습니다.")
            continue

        df = df.sort_index().copy()
        if end_date >= dt.date.today() and quote and float(quote.get("price", 0)) > 0 and not df.empty:
            df.iloc[-1, df.columns.get_loc("close")] = float(quote["price"])
        kr = is_korean_listed_ticker(resolved_symbol)

        # 환율 시계열 준비
        fx_df = fetch_price_history("USDKRW=X", start_date, end_date)
        if fx_df.empty:
            df["fx"] = usd_krw_now
        else:
            fx_df = fx_df.sort_index()
            df = df.join(fx_df["close"].rename("fx"), how="left")
            df["fx"] = df["fx"].ffill().bfill().fillna(usd_krw_now)

        # 종목 및 계좌 구분에 따른 실제 적용 세금 유형 판별 (미국 직투는 ISA·연금 불가 -> 항상 미국직투 22%)
        actual_tax_type = resolve_account_tax_type(sim_account_type, resolved_symbol, display_name)

        # [방안 1] 배당금 재투자는 수정주가(close)에 기본으로 항상 동일하게 반영하며, 세금 계산 적용 여부로 세전 수익이 변하지 않도록 고정
        df["price_krw"] = np.where(kr, df["close"], df["close"] * df["fx"])
        unit_amount_usd = amount_krw / usd_krw_now if usd_krw_now > 0 else amount_krw / 1350.0

        buy_krw = pd.Series(0.0, index=df.index)
        inv_krw = pd.Series(0.0, index=df.index)
        buy_usd = pd.Series(0.0, index=df.index)
        inv_usd = pd.Series(0.0, index=df.index)

        if sim_type == "거치식 (Lump Sum)":
            target_indices = [df.index[0]]
        elif sim_type == "적립식 (매일/DCA)":
            target_indices = df.index
        elif sim_type == "적립식 (매월/DCA)":
            target_indices = df.groupby([df.index.year, df.index.month]).head(1).index
        else:
            target_indices = df.groupby(df.index.year).head(1).index

        buy_krw.loc[target_indices] = amount_krw / df.loc[target_indices, "price_krw"]
        inv_krw.loc[target_indices] = amount_krw
        if not kr:
            buy_usd.loc[target_indices] = unit_amount_usd / df.loc[target_indices, "close"]
            inv_usd.loc[target_indices] = unit_amount_usd

        cum_shares_krw = buy_krw.cumsum()
        cum_inv_krw = inv_krw.cumsum()
        df["Total Invested"] = cum_inv_krw
        df["Portfolio Value"] = cum_shares_krw * df["price_krw"]
        df["Profit"] = df["Portfolio Value"] - df["Total Invested"]

        use_card_usd = (is_usd_mode and not kr)
        if use_card_usd:
            cum_shares_u = buy_usd.cumsum()
            cum_inv_u = inv_usd.cumsum()
            val_series_u = cum_shares_u * df["close"]
            total_invested = float(cum_inv_u.iloc[-1])
            final_value_pre = float(val_series_u.iloc[-1])
        else:
            total_invested = float(df["Total Invested"].iloc[-1])
            final_value_pre = float(df["Portfolio Value"].iloc[-1])

        profit_pre = final_value_pre - total_invested

        # 최종 매도/만기 시점의 세금만 깔끔하게 계산 (미국직투 22%, 해외ETF 15.4%, ISA 9.9%, 연금 5.5%, 국내주식 비과세 0원)
        deduct_250m = (2500000.0 / usd_krw_now) if use_card_usd else 2500000.0
        deduct_200m = (2000000.0 / usd_krw_now) if use_card_usd else 2000000.0

        tax_amount = 0.0
        if apply_tax:
            if actual_tax_type == "미국직투(22%)" and profit_pre > deduct_250m:
                tax_amount = (profit_pre - deduct_250m) * 0.22
            elif actual_tax_type == "해외ETF(15.4%)" and profit_pre > 0:
                tax_amount = profit_pre * 0.154
            elif actual_tax_type == "ISA(9.9%)" and profit_pre > deduct_200m:
                tax_amount = (profit_pre - deduct_200m) * 0.099
            elif actual_tax_type == "연금계좌(5.5%)" and profit_pre > 0:
                tax_amount = profit_pre * 0.055

        final_value_after_tax = final_value_pre - tax_amount
        profit_after_tax = profit_pre - tax_amount
        profit_pct_after_tax = (profit_after_tax / total_invested) * 100 if total_invested > 0 else 0.0
        profit_pct_before_tax = (profit_pre / total_invested) * 100 if total_invested > 0 else 0.0

        DEFAULT_COLORS = ["#3b82f6", "#ef4444", "#10b981", "#8b5cf6", "#f59e0b", "#06b6d4", "#ec4899"]
        line_color = DEFAULT_COLORS[len(results) % len(DEFAULT_COLORS)]

        # 주가 누적 수익률 (첫날 대비 %)
        pure_ret_series = (df["close"] / df["close"].iloc[0] - 1.0) * 100.0
        pure_ret_final = float(pure_ret_series.iloc[-1]) if not pure_ret_series.empty else 0.0

        actual_period_str = f"{df.index[0].strftime('%Y.%m.%d')}~{df.index[-1].strftime('%Y.%m.%d')}"
        results.append({
            "name": display_name,
            "total_invested": total_invested,
            "final_value": final_value_pre,
            "profit": profit_pre,
            "tax_amount": tax_amount,
            "profit_after_tax": profit_after_tax,
            "final_value_after_tax": final_value_after_tax,
            "profit_pct": profit_pct_after_tax,
            "profit_pct_pre": profit_pct_before_tax,
            "pure_ret_pct": pure_ret_final,
            "line_color": line_color,
            "kr": kr,
            "use_card_usd": use_card_usd,
            "tax_type": actual_tax_type,
            "sim_id": sim_id,
            "period_str": actual_period_str,
        })

        df["ROI"] = np.where(df["Total Invested"] > 0, (df["Profit"] / df["Total Invested"]) * 100, 0.0)
        custom_html = [
            f"<span style=\"color:{'#d32f2f' if r > 0 else '#1976d2' if r < 0 else 'inherit'}\">{r:+.2f}%</span>"
            for r in df["ROI"]
        ]

        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df["Portfolio Value"].round(0),
                mode="lines",
                name=f"{display_name}",
                line=dict(color=line_color),
                hovertemplate=f"{display_name}: %{{customdata}}<extra></extra>",
                customdata=custom_html,
            )
        )

        pure_custom_html = [
            f"<span style=\"color:{'#d32f2f' if r > 0 else '#1976d2' if r < 0 else 'inherit'}\">{r:+.2f}%</span>"
            for r in pure_ret_series
        ]
        ret_fig.add_trace(
            go.Scatter(
                x=df.index,
                y=pure_ret_series,
                mode="lines",
                name=f"{display_name}",
                line=dict(color=line_color),
                hovertemplate=f"{display_name}: %{{customdata}}<extra></extra>",
                customdata=pure_custom_html,
            )
        )
        if valid_df_for_plot is None or len(df) > len(valid_df_for_plot):
            valid_df_for_plot = df

    if not results:
        return

    def _fmt_card_val(val: float, in_usd: bool, signed: bool = False) -> str:
        if in_usd:
            if signed:
                return f"{'+' if val > 0 else '-' if val < 0 else ''}${abs(val):,.2f}"
            return f"${val:,.2f}"
        else:
            if signed:
                return f"{val:+,.0f}원"
            return f"{val:,.0f}원"

    # 종목들을 가로 나란히(1~3열 비교 카드) 배치: 3열 좁은 폭(~300px)에서도 10억 단위 숫자와 긴 ETF명이 절대 겹치거나 잘리지 않도록 1행 1항목 구조화
    card_cols = st.columns(len(results))
    for idx, res in enumerate(results):
        in_usd = res["use_card_usd"]
        eff_profit = res["profit_after_tax"] if apply_tax else res["profit"]
        eff_val = res["final_value_after_tax"] if apply_tax else res["final_value"]
        eff_pct = res["profit_pct"] if apply_tax else res["profit_pct_pre"]

        color = "#d32f2f" if eff_profit > 0 else "#1976d2" if eff_profit < 0 else "#0f172a"
        p_color = "#d32f2f" if res["profit"] > 0 else "#1976d2" if res["profit"] < 0 else "#0f172a"
        pure_c = "#d32f2f" if res["pure_ret_pct"] > 0 else "#1976d2" if res["pure_ret_pct"] < 0 else "#475569"
        pct_bg = "#fef2f2" if eff_profit > 0 else "#eff6ff" if eff_profit < 0 else "#f1f5f9"

        line_color = res.get("line_color", "#3b82f6")
        market_tag = "국내 상장" if res.get("kr") else "미국 직투"
        tax_tag = res["tax_type"]
        period_badge = res.get("period_str", "")

        eval_lbl = "최종 평가액 (세후)" if apply_tax else "최종 평가액"
        net_lbl = "세후 순수익" if apply_tax else "총 수익금"

        # 우측 상단 보조 환산 문구
        if in_usd:
            sub_equiv_txt = f"≈ {eff_val * usd_krw_now:,.0f}원"
        elif not res["kr"] and usd_krw_now > 0:
            sub_equiv_txt = f"≈ ${eff_val / usd_krw_now:,.2f}"
        else:
            sub_equiv_txt = "원화(KRW) 자산"

        tax_badge_html = (
            f"<span style='font-size:0.72rem; background:#fef3c7; color:#92400e; padding:2px 7px; border-radius:4px; font-weight:700; white-space:nowrap;'>{tax_tag}</span>"
            if apply_tax
            else ""
        )

        if apply_tax:
            if res["tax_amount"] > 0:
                tax_str = f"-{_fmt_card_val(res['tax_amount'], in_usd)}"
            elif "비과세" in tax_tag:
                tax_str = "0원 (비과세)"
            else:
                tax_str = ("$0.00 (공제내)" if in_usd else "0원 (공제내)")

            tax_row_html = (
                f"<div style='display:flex; justify-content:space-between; align-items:center; font-size:0.82rem; border-top:1px solid #f1f5f9; padding-top:6px;'>"
                f"<span style='color:#64748b; font-weight:600; white-space:nowrap; flex-shrink:0;'>예상 세금</span>"
                f"<span style='color:#d97706; font-weight:700; white-space:nowrap;'>{tax_str}</span>"
                f"</div>"
            )
            pre_profit_row_html = (
                f"<div style='display:flex; justify-content:space-between; align-items:center; font-size:0.82rem; border-top:1px solid #f1f5f9; padding-top:6px;'>"
                f"<span style='color:#64748b; font-weight:600; white-space:nowrap; flex-shrink:0;'>세전 총 수익</span>"
                f"<span style='color:{p_color}; font-weight:700; white-space:nowrap;'>{_fmt_card_val(res['profit'], in_usd, signed=True)} <span style='font-size:0.76rem; font-weight:600;'>({res['profit_pct_pre']:+.1f}%)</span></span>"
                f"</div>"
            )
        else:
            tax_row_html = ""
            pre_profit_row_html = ""

        with card_cols[idx]:
            card_html = (
                f"<div style='background:#ffffff; border:1px solid #cbd5e1; border-left:5px solid {line_color}; border-radius:12px; padding:14px 16px 16px 16px; margin-bottom:8px; box-shadow:0 2px 5px rgba(0,0,0,0.02); box-sizing:border-box;'>"
                # 1. 종목명 (전체 폭을 사용하여 긴 ETF 이름도 잘리지 않고 표시)
                f"<div style='font-weight:800; font-size:1.05rem; color:#0f172a; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; margin-bottom:5px;' title='{res['name']}'>{res['name']}</div>"
                # 2. 시장·세금 배지 + 조회 기간 (좌우 분리 정렬)
                f"<div style='display:flex; justify-content:space-between; align-items:center; gap:6px; margin-bottom:10px;'>"
                f"<div style='display:flex; align-items:center; gap:4px; flex-shrink:0;'>"
                f"<span style='font-size:0.72rem; background:#f1f5f9; color:#475569; padding:2px 7px; border-radius:4px; font-weight:600; white-space:nowrap;'>{market_tag}</span>"
                f"{tax_badge_html}"
                f"</div>"
                f"<span style='font-size:0.74rem; color:#64748b; white-space:nowrap;'>📅 {period_badge}</span>"
                f"</div>"
                # 3. 메인 핵심 결과 박스 (상단 주인공 1: 최종 평가액 / 하단 주인공 2: 세후 최종 수익률을 둘 다 큼직하게 강조)
                f"<div style='padding:12px 14px; background:#f8fafc; border:1px solid #cbd5e1; border-radius:10px; margin-bottom:9px;'>"
                f"<div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:2px;'>"
                f"<span style='font-size:0.78rem; color:#475569; font-weight:700; white-space:nowrap;'>{eval_lbl}</span>"
                f"<span style='font-size:0.75rem; color:#64748b; font-weight:500; white-space:nowrap;'>{sub_equiv_txt}</span>"
                f"</div>"
                f"<div style='font-size:1.52rem; font-weight:900; color:#0f172a; line-height:1.22; white-space:nowrap; margin-bottom:9px;'>{_fmt_card_val(eff_val, in_usd)}</div>"
                f"<div style='border-top:1px dashed #cbd5e1; padding-top:8px; display:flex; justify-content:space-between; align-items:baseline; gap:6px;'>"
                f"<div style='white-space:nowrap; flex-shrink:0;'>"
                f"<div style='font-size:0.78rem; color:#475569; font-weight:700;'>{'세후 최종 수익률' if apply_tax else '총 누적 수익률'}</div>"
                f"<div style='font-size:0.75rem; color:#64748b; font-weight:600; margin-top:1px;'>{net_lbl} {_fmt_card_val(eff_profit, in_usd, signed=True)}</div>"
                f"</div>"
                f"<div style='font-size:1.55rem; font-weight:900; color:{color}; background:{pct_bg}; padding:2px 10px; border-radius:8px; line-height:1.2; letter-spacing:-0.02em; white-space:nowrap;'>{eff_pct:+.2f}%</div>"
                f"</div>"
                f"</div>"
                # 4. 하단 산출 내역 표 (1줄에 1항목씩 좌:라벨 / 우:숫자로 정렬하여 절대 숫자끼리 충돌하지 않음)
                f"<div style='background:#ffffff; border:1px solid #e2e8f0; border-radius:8px; padding:9px 12px; display:flex; flex-direction:column; gap:6px;'>"
                f"<div style='display:flex; justify-content:space-between; align-items:center; font-size:0.82rem;'>"
                f"<span style='color:#64748b; font-weight:600; white-space:nowrap; flex-shrink:0;'>총 투자 원금</span>"
                f"<span style='color:#1e293b; font-weight:700; white-space:nowrap;'>{_fmt_card_val(res['total_invested'], in_usd)}</span>"
                f"</div>"
                f"{pre_profit_row_html}"
                f"{tax_row_html}"
                f"<div style='display:flex; justify-content:space-between; align-items:center; font-size:0.82rem; border-top:1px solid #f1f5f9; padding-top:6px;'>"
                f"<span style='color:#64748b; font-weight:600; white-space:nowrap; flex-shrink:0;'>기간 주가 자체 등락</span>"
                f"<span style='color:{pure_c}; font-weight:700; white-space:nowrap;'>{res['pure_ret_pct']:+.2f}%</span>"
                f"</div>"
                f"</div>"
                f"</div>"
            )
            st.markdown(card_html, unsafe_allow_html=True)

    unit_axis = "금액 (원)"
    inv_hover = "누적 투자금: %{y:,.0f}원<extra></extra>"
    if valid_df_for_plot is not None:
        fig.add_trace(
            go.Scatter(
                x=valid_df_for_plot.index,
                y=valid_df_for_plot["Total Invested"].round(0),
                mode="lines",
                name="누적 투자금",
                line=dict(dash="dash", color="#9e9e9e"),
                hovertemplate=inv_hover,
            )
        )
    sim_y_vals_all = []
    for tr in fig.data:
        if getattr(tr, "y", None) is not None:
            for yv in tr.y:
                try:
                    fv = float(yv)
                    if np.isfinite(fv):
                        sim_y_vals_all.append(fv)
                except Exception:
                    pass
    sim_yaxis_cfg = dict(tickfont=dict(size=10, color="#475569"))
    if sim_y_vals_all:
        sy_min, sy_max = min(sim_y_vals_all), max(sim_y_vals_all)
        tv, tt = _build_korean_ticks(sy_min, sy_max, is_log=False, n_ticks=5)
        if tv and tt:
            sim_yaxis_cfg.update(tickmode="array", tickvals=tv, ticktext=tt)

    fig.update_layout(
        xaxis=dict(hoverformat="%Y-%m-%d", tickfont=dict(size=10, color="#64748b")),
        yaxis=sim_yaxis_cfg,
        hovermode="x unified",
        template="plotly_white",
        height=360,
        margin=dict(l=4, r=8, t=10, b=46),
        legend=dict(orientation="h", yanchor="top", y=-0.14, xanchor="center", x=0.5, font=dict(size=11)),
        showlegend=True,
    )
    ret_fig.update_layout(
        xaxis=dict(hoverformat="%Y-%m-%d", tickfont=dict(size=10, color="#64748b")),
        yaxis=dict(ticksuffix="%", tickfont=dict(size=10, color="#475569")),
        hovermode="x unified",
        template="plotly_white",
        height=360,
        margin=dict(l=4, r=8, t=10, b=46),
        legend=dict(orientation="h", yanchor="top", y=-0.14, xanchor="center", x=0.5, font=dict(size=11)),
        showlegend=True,
    )

    sim_chart_options = ["💰 투자 평가금액 추이 차트", "📈 순수 주가 누적 수익률 차트 (%)"]
    if st.session_state.get("cmp_chart_mode") not in sim_chart_options:
        st.session_state["cmp_chart_mode"] = sim_chart_options[0]

    st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
    sc1, sc2 = st.columns([1.6, 1.4])
    with sc1:
        st.markdown("#### 📊 백테스팅 & 누적 수익률 차트")
    with sc2:
        sel_sim_chart = st.radio(
            "백테스팅 차트 선택",
            sim_chart_options,
            horizontal=True,
            key="cmp_chart_mode",
            on_change=sync_settings,
            label_visibility="collapsed",
        )

    if sel_sim_chart.startswith("💰"):
        st.markdown(
            f"""
            <div style='display:flex; flex-wrap:wrap; justify-content:space-between; align-items:baseline; gap:4px 10px; margin:2px 0 4px 2px;'>
                <span style='font-size:0.86rem; font-weight:700; color:#334155;'>💰 투자 시뮬레이션 평가금액 추이 ({html.escape(str(sim_type))} · 원화 환산)</span>
                <span style='font-size:0.78rem; font-weight:600; color:#64748b;'>◀ 좌측: {html.escape(str(unit_axis))}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_plotly_chart(fig)
    else:
        st.markdown(
            """
            <div style='display:flex; flex-wrap:wrap; justify-content:space-between; align-items:baseline; gap:4px 10px; margin:2px 0 4px 2px;'>
                <span style='font-size:0.86rem; font-weight:700; color:#334155;'>📈 종목별 순수 주가 누적 수익률 추이 비교</span>
                <span style='font-size:0.78rem; font-weight:600; color:#64748b;'>◀ 좌측: 누적 수익률 (%)</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_plotly_chart(ret_fig)


def render_simulation_section():
    st.markdown("### ⏳ 수익률 비교 & 투자 백테스팅")
    tickers, sim_start, sim_end = render_shared_ticker_bar("sim")

    with st.container(border=True):
        c_sim1, c_sim2 = st.columns([1.3, 1.3])
        with c_sim1:
            sim_type = st.selectbox(
                "투자 방식",
                [
                    "거치식 (Lump Sum)",
                    "적립식 (매월/DCA)",
                    "적립식 (매년/DCA)",
                    "적립식 (매일/DCA)",
                ],
                key="sim_type",
                on_change=sync_settings,
            )
        with c_sim2:
            amount = st.number_input(
                "1회 투자금 (원)",
                min_value=1000,
                value=int(st.session_state.get("sim_amount", 1000000)),
                step=100000,
                key="sim_amount",
                on_change=sync_settings,
            )

    if sim_start >= sim_end:
        st.error("시작일은 종료일보다 빨라야 합니다.")
        return

    sim_tickers = [("sim_1", tickers[0]), ("sim_2", tickers[1]), ("sim_3", tickers[2])]
    valid_sim_tickers = [(sid, t.strip()) for sid, t in sim_tickers if t.strip()]

    if valid_sim_tickers:
        run_investment_simulation(valid_sim_tickers, sim_start, sim_end, sim_type, float(amount))


def calculate_c_indicator_history(ticker: str, S0: float, mu: float, sigma: float, start_date: dt.date) -> pd.DataFrame:
    data = yf.download(ticker, period="max", progress=False)
    if data.empty or "Close" not in data.columns:
        return pd.DataFrame()
    
    close = data["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    close = close.dropna()
    if start_date is not None:
        sliced = close[close.index.date >= start_date]
        if len(sliced) >= 20:
            close = sliced
    
    plot_data = close
    if plot_data.empty:
        return pd.DataFrame()
        
    t_series = pd.Series(np.arange(1, len(close) + 1), index=close.index)
    plot_t = t_series[plot_data.index]
    
    z_scores = (np.log(plot_data / S0) - mu * plot_t) / (sigma * np.sqrt(plot_t))
    percentiles = stats.norm.cdf(z_scores) * 100
    
    z_99 = stats.norm.ppf(0.99)   # CI ~0%
    z_75 = stats.norm.ppf(0.75)   # CI 25%
    z_625 = stats.norm.ppf(0.625) # CI 37.5%
    z_55 = stats.norm.ppf(0.55)   # CI 45%
    z_45 = stats.norm.ppf(0.45)   # CI 55%
    z_375 = stats.norm.ppf(0.375) # CI 62.5%
    z_25 = stats.norm.ppf(0.25)   # CI 75%
    z_01 = stats.norm.ppf(0.01)   # CI ~100%
    
    return pd.DataFrame({
        "Date": plot_data.index,
        "Price": plot_data.values,
        "CI_Percentile": 100.0 - percentiles,
        "Median": S0 * np.exp(mu * plot_t),
        "Band_99": S0 * np.exp(mu * plot_t + sigma * np.sqrt(plot_t) * z_99),
        "Band_75": S0 * np.exp(mu * plot_t + sigma * np.sqrt(plot_t) * z_75),
        "Band_625": S0 * np.exp(mu * plot_t + sigma * np.sqrt(plot_t) * z_625),
        "Band_55": S0 * np.exp(mu * plot_t + sigma * np.sqrt(plot_t) * z_55),
        "Band_45": S0 * np.exp(mu * plot_t + sigma * np.sqrt(plot_t) * z_45),
        "Band_375": S0 * np.exp(mu * plot_t + sigma * np.sqrt(plot_t) * z_375),
        "Band_25": S0 * np.exp(mu * plot_t + sigma * np.sqrt(plot_t) * z_25),
        "Band_01": S0 * np.exp(mu * plot_t + sigma * np.sqrt(plot_t) * z_01)
    })

def _get_data_go_kr_key() -> str:
    """환경변수(.env 포함) 또는 Streamlit Secrets에서 공공데이터포털 API 키를 안전하게 조회합니다."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except Exception:
        pass

    service_key = os.environ.get("DATA_GO_KR_KEY", "")
    if not service_key:
        try:
            service_key = st.secrets.get("DATA_GO_KR_KEY", "")
        except Exception:
            service_key = ""
    return str(service_key or "").strip()


def _normalize_dt_index(obj):
    """시계열/데이터프레임의 DatetimeIndex를 tz-naive 일자 인덱스로 정규화하고 중복 날짜를 제거합니다."""
    if obj is None or len(obj) == 0:
        return obj
    res = obj.copy()
    try:
        idx = pd.to_datetime(res.index)
        if getattr(idx, "tz", None) is not None:
            idx = idx.tz_localize(None)
        res.index = idx.normalize()
        if res.index.has_duplicates:
            res = res[~res.index.duplicated(keep="last")]
    except Exception:
        pass
    return res


@st.cache_data(ttl=300)
def fetch_vkospi_from_public_api() -> float:
    """공공데이터포털 API 또는 대체 경로에서 최신 VKOSPI(코스피200 변동성지수)를 가져옵니다."""
    import requests
    import re

    # 1. 공공데이터포털 API 시도 (API 키가 설정된 경우)
    service_key = _get_data_go_kr_key()
    if service_key:
        try:
            url = "http://apis.data.go.kr/1160100/service/GetMarketIndexInfoService/getStockMarketIndex"
            params = {
                "serviceKey": requests.utils.unquote(service_key),
                "numOfRows": "1",
                "pageNo": "1",
                "resultType": "json",
                "idxNm": "코스피 200 변동성지수"
            }
            res = requests.get(url, params=params, timeout=3, verify=False)
            if res.status_code == 200:
                data = res.json()
                items = data.get("response", {}).get("body", {}).get("items", {}).get("item", [])
                if items:
                    return float(items[0].get("clpr", 0.0))
        except Exception:
            pass

    # 2. 인베스팅닷컴 폴백
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        url = "https://kr.investing.com/indices/kospi-volatility"
        res = requests.get(url, headers=headers, timeout=3)
        if res.status_code == 200:
            match = re.search(r'data-test="instrument-price-last">([\d,.]+)', res.text)
            if match:
                return float(match.group(1).replace(',', ''))
    except Exception:
        pass
        
    return 0.0


@st.cache_data(ttl=600)
def fetch_vkospi_history(days: int = 1500) -> dict:
    """공공데이터포털 API를 통해 VKOSPI 최근 히스토리 데이터를 가져옵니다."""
    import requests
    import pandas as pd

    vk_dict = {}
    
    service_key = _get_data_go_kr_key()
    if service_key:
        try:
            url = "http://apis.data.go.kr/1160100/service/GetMarketIndexInfoService/getStockMarketIndex"
            params = {
                "serviceKey": requests.utils.unquote(service_key),
                "numOfRows": str(days),
                "pageNo": "1",
                "resultType": "json",
                "idxNm": "코스피 200 변동성지수"
            }
            res = requests.get(url, params=params, timeout=5, verify=False)
            if res.status_code == 200:
                data = res.json()
                items = data.get("response", {}).get("body", {}).get("items", {}).get("item", [])
                for item in items:
                    dt_str = item.get("basDt", "")
                    clpr = item.get("clpr", "0")
                    if dt_str and clpr:
                        dt_obj = pd.to_datetime(dt_str).date()
                        vk_dict[dt_obj] = float(clpr)
        except Exception:
            pass
            
    return vk_dict


def build_korean_fear_series(index_dates: pd.Index, vix_series: pd.Series, ks11_df: pd.DataFrame, vk_api_dict: dict) -> tuple:
    """
    한국 시장용 공포지수(VKOSPI) 시계열 생성:
    1순위: 공공데이터포털 KRX 공식 VKOSPI 히스토리 매핑
    2순위: API 미설정 구간은 코스피(^KS11) 실현/일중 변동성(HV + Parkinson)과 글로벌 VIX를 결합해 정밀 추정
    """
    vix_clean = _normalize_dt_index(vix_series)
    vix_aligned = vix_clean.reindex(index_dates).ffill().bfill().fillna(20.0)
    
    ks11_clean = _normalize_dt_index(ks11_df) if (ks11_df is not None and not ks11_df.empty) else pd.DataFrame()
    if not ks11_clean.empty and "Close" in ks11_clean.columns:
        ks_close = ks11_clean["Close"].iloc[:, 0] if isinstance(ks11_clean["Close"], pd.DataFrame) else ks11_clean["Close"]
        ks_high = ks11_clean["High"].iloc[:, 0] if isinstance(ks11_clean["High"], pd.DataFrame) else ks11_clean["High"]
        ks_low = ks11_clean["Low"].iloc[:, 0] if isinstance(ks11_clean["Low"], pd.DataFrame) else ks11_clean["Low"]
        
        ks_ret = np.log((ks_close / ks_close.shift(1)).replace([0, np.inf, -np.inf], np.nan))
        # 15거래일 연환산 역사적 변동성 (%)
        hv_15 = ks_ret.rolling(15).std() * np.sqrt(252) * 100.0
        # 일중 고가-저가 기반 Parkinson 변동성 (%)
        hl_ratio = np.log((ks_high / ks_low).replace([0, np.inf, -np.inf], np.nan)).abs()
        parkinson_10 = np.sqrt((hl_ratio ** 2).rolling(10).mean() / (4.0 * np.log(2.0))) * np.sqrt(252) * 100.0
        # 하락일 비대칭 공포 프리미엄 (급락 시 변동성 급등 반영)
        downside_shock = np.where(ks_ret < -0.015, (-ks_ret * 100.0) * 2.2, 0.0)
        downside_ema = pd.Series(downside_shock, index=ks_close.index).ewm(span=5, adjust=False).mean()
        
        kr_vol_raw = (0.55 * hv_15.fillna(16.0) + 0.45 * parkinson_10.fillna(16.0)) + downside_ema.fillna(0.0)
        kr_vol_aligned = kr_vol_raw.reindex(index_dates).ffill().bfill().fillna(18.0)
        
        # 한국 자체 변동성(65%) + 글로벌 VIX 동조분(35%), 최소 바닥 11.5 클리핑
        synth_vkospi = (0.65 * kr_vol_aligned + 0.35 * vix_aligned).clip(lower=11.5)
    else:
        synth_vkospi = vix_aligned.copy()

    used_official_api = False
    if vk_api_dict:
        used_official_api = True
        override_vals = []
        for dt_idx in index_dates:
            d_key = dt_idx.date()
            if d_key in vk_api_dict:
                override_vals.append(vk_api_dict[d_key])
            else:
                val = synth_vkospi.loc[dt_idx]
                if isinstance(val, pd.Series):
                    val = val.iloc[-1]
                override_vals.append(float(val))
        final_series = pd.Series(override_vals, index=index_dates)
    else:
        final_series = synth_vkospi.copy()

    # 실시간 최신값 확인
    live_vk = fetch_vkospi_from_public_api()
    if live_vk > 0 and len(final_series) > 0:
        final_series.iloc[-1] = live_vk
        used_official_api = True

    return final_series, used_official_api


def calculate_rsi_ema(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.where(delta > 0, 0).ewm(alpha=1/period, adjust=False).mean()
    loss = (-delta.where(delta < 0, 0)).ewm(alpha=1/period, adjust=False).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))


def classify_timing_asset(norm_t: str, display_name: str, quote_type: str, long_name: str) -> dict:
    """
    종목을 5대 자산군으로 분류하고, 기초자산 시장(국내 vs 해외)에 맞는 공포지수(VKOSPI vs VIX) 및 임계값을 반환합니다.
    1) INVERSE_LEVERAGE : 인버스 레버리지 / 곱버스 ETF (2x/3x Short)
    2) INVERSE          : 일반 인버스 ETF (1x Short)
    3) LEVERAGE         : 레버리지 ETF (2x/3x Bull)
    4) EQUITY           : 국내외 개별 주식
    5) ETF_INDEX        : 지수 및 일반 패시브/배당 ETF (1x)
    """
    import re
    check_text = f"{norm_t} {display_name} {long_name}".upper()
    t_upper = norm_t.upper().split(".")[0]
    is_kr_listed = norm_t.upper().endswith(".KS") or norm_t.upper().endswith(".KQ")

    # 1. 한국 상장 종목의 ETF vs 개별주식 정확 판별
    kr_etf_brands = [
        "KODEX", "TIGER", "ACE", "RISE", "SOL", "KBSTAR", "ARIRANG", "HANARO",
        "KOSEF", "TIMEFOLIO", "PLUS", "WOORI", "1Q", "히어로즈", "마이티", "파워",
        "TREX", "FOCUS", "SMART", "MASTER", "ETF", "ETN"
    ]
    is_kr_etf = is_kr_listed and (
        any(b in check_text for b in kr_etf_brands)
        or any(k in check_text for k in ["레버리지", "인버스", "곱버스", "선물", "합성", "액티브", "채권", "배당"])
    )

    if is_kr_listed:
        effective_quote_type = "ETF" if is_kr_etf else "EQUITY"
    else:
        effective_quote_type = quote_type if quote_type in ["ETF", "INDEX", "MUTUALFUND"] else "EQUITY"
        if norm_t.startswith("^"):
            effective_quote_type = "INDEX"

    # 2. 인버스(Short/Bear) 여부 판별
    inverse_keywords = ["인버스", "곱버스", "INVERSE", "ULTRASHORT", "SHORT", "BEAR", "-1X", "-2X", "-3X"]
    inverse_tickers = {
        "SQQQ", "SOXS", "SPXU", "SDS", "QID", "SH", "PSQ", "DOG", "RWM",
        "TZA", "SDOW", "FAZ", "LABD", "YANG", "NVDS", "TSLS",
        "114800", "252670", "251340", "145670", "217770", "253160"
    }
    is_inverse = any(kw in check_text for kw in inverse_keywords) or (t_upper in inverse_tickers)

    # 3. 레버리지(2x/3x) 여부 판별
    leverage_keywords = [
        "레버리지", "곱버스", "2X", "3X", "LEVERAGED", "ULTRA",
        "PROSHARES ULTRA", "DIREXION DAILY", "2배", "3배"
    ]
    leverage_tickers = {
        "TQQQ", "QLD", "SOXL", "UPRO", "SSO", "BULL", "LABU", "TECL", "FAS",
        "FNGU", "NVDL", "TSLL", "CONL", "MSTU", "BITX",
        "SQQQ", "SOXS", "SPXU", "SDS", "QID", "TZA", "SDOW", "FAZ", "LABD",
        "122630", "233740", "409820", "252670", "253150", "253160", "243880", "243890"
    }
    is_leverage = any(kw in check_text for kw in leverage_keywords) or (t_upper in leverage_tickers)

    # 4. 기초자산 시장 판별 (한국 상장 ETF라도 미국/해외 지수 추종이면 미국 VIX 사용)
    overseas_keywords = [
        "미국", "나스닥", "S&P", "글로벌", "차이나", "중국", "항셍", "인도", "일본", "니케이",
        "베트남", "유럽", "유로", "필라델피아", "빅테크", "테슬라", "엔비디아", "애플", "다우존스", "선진국"
    ]
    is_overseas_underlying = any(kw in check_text for kw in overseas_keywords)
    use_kr_fear = (is_kr_listed or norm_t.upper() in ["^KS11", "^KQ11"]) and (not is_overseas_underlying)

    # 5. 5대 자산군별 임계값(th) 구성 (회복률 기준: ETF/지수 80%, 개별주식 90% 원칙 적용)
    if is_inverse and is_leverage:
        return {
            "asset_cat": "INVERSE_LEVERAGE",
            "cat_name": "인버스 레버리지 / 곱버스 ETF (2x/3x Short)",
            "mdd1": -15, "mdd2": -28, "mdd3": -40, "mdd_tail": -22, "rec_th": 80,
            "ma_days": 120,
            "is_inverse": True,
            "use_kr_fear": use_kr_fear
        }
    elif is_inverse:
        return {
            "asset_cat": "INVERSE",
            "cat_name": "인버스 ETF (1x Short / 하락 헤지)",
            "mdd1": -8, "mdd2": -15, "mdd3": -22, "mdd_tail": -12, "rec_th": 80,
            "ma_days": 120,
            "is_inverse": True,
            "use_kr_fear": use_kr_fear
        }
    elif is_leverage:
        return {
            "asset_cat": "LEVERAGE",
            "cat_name": "레버리지 ETF (2x/3x Bull)",
            "mdd1": -15, "mdd2": -30, "mdd3": -45, "mdd_tail": -25, "rec_th": 80,
            "ma_days": 200,
            "is_inverse": False,
            "use_kr_fear": use_kr_fear
        }
    elif effective_quote_type == "EQUITY":
        return {
            "asset_cat": "EQUITY",
            "cat_name": "개별 종목 (주식)",
            "mdd1": -12, "mdd2": -20, "mdd3": -30, "mdd_tail": -18, "rec_th": 90,
            "ma_days": 120,
            "is_inverse": False,
            "use_kr_fear": use_kr_fear
        }
    else:
        return {
            "asset_cat": "ETF_INDEX",
            "cat_name": "지수 및 일반 ETF (1x)",
            "mdd1": -7, "mdd2": -13, "mdd3": -20, "mdd_tail": -12, "rec_th": 80,
            "ma_days": 200,
            "is_inverse": False,
            "use_kr_fear": use_kr_fear
        }


def evaluate_timing_state(mdd, ma_diff, ma_slope, ma20_diff, is_ma20_reclaim, vix, rsi, is_tail_vol_spike, th, recovery_rate):
    """
    변곡점 중심 다중 경로(Multi-path) 매수 시점 판별 엔진 (장기 하락 추세 · 역배열 필터 탑재):
    - 단순 하락률 유지(경로 C)로 인해 몇 달~몇 년 내내 매일 매수 신호가 켜지는 '물타기 함정'을 차단합니다.
    - 장기 이동평균선이 우하향(역배열)하는 하락 추세 종목은 일상적인 약세 구간을 '관망(역배열 주의)'으로 필터링하고,
      ① 극단적 투매 클라이막스(3단계), ② 단기 급락 패닉 과매도(2단계), ③ 과매도 후 20일선 돌파 반등(1단계) 변곡점만 정밀 포착합니다.
    """
    is_rec_hit = recovery_rate >= th['rec_th']                      # 핵심 바닥인증 회복률 도달 (ETF 80% / 개별주 90%)
    is_rec_stage1 = recovery_rate >= max(65, th['rec_th'] - 10)     # 1차 분할 관심 회복률 도달 (ETF 70% / 개별주 80%)
    is_rec_stage3 = recovery_rate >= min(95, th['rec_th'] + 8)      # 극저점 회복률 도달 (ETF 88% / 개별주 95%)
    badge = " [바닥 확인 ✅]" if is_rec_hit else ""
    is_inverse = th.get("is_inverse", False)

    # 자산군 표준 하락률(mdd1/2/3) 또는 종목 고유 역사적 회복률(70/80/90%) 중 하나라도 충족 시 가격 조정 조건 인정
    drop_cond_3 = (mdd <= th['mdd3']) or is_rec_stage3
    drop_cond_2 = (mdd <= th['mdd2']) or is_rec_hit
    drop_cond_1 = (mdd <= th['mdd1']) or is_rec_stage1

    # --- [A] 인버스 / 곱버스 전용 판별 (시장 과열·낙관 극대화 변곡점 = 인버스 저점 진입 타점) ---
    if is_inverse:
        # 3단계: 증시 극단적 과열 & 인버스 투매 바닥 변곡점
        cond3_a = drop_cond_3 and (vix <= 14.0 or rsi <= 26)
        cond3_b = drop_cond_3 and (ma_diff <= -8.0) and is_rec_hit and (rsi <= 33 or ma20_diff <= -4.0)
        cond3_c = (mdd <= th['mdd_tail']) and is_tail_vol_spike and (ma20_diff <= -3.0 or rsi <= 38)
        if cond3_a or cond3_b or cond3_c:
            return (
                3,
                f"🔴 3단계: 증시 극단적 과열 / 인버스 핵심 저점{badge}",
                "#ef4444",
                "공포지수가 바닥권이고 인버스가 극단적 과매도 변곡점에 도달했습니다. 단기 헤지(Hedge)·역추세 스윙 관점의 분할 진입 적기입니다. (※ 장기 보유 자제)"
            )

        # 2단계: 증시 과열 & 인버스 단기 급락 과매도 구간
        cond2_a = drop_cond_2 and (vix <= 16.5 or rsi <= 33) and (ma20_diff <= -2.5 or rsi <= 31)
        cond2_b = drop_cond_2 and (ma_diff < 0) and is_rec_hit and (rsi <= 38 and ma20_diff <= -3.0)
        if cond2_a or cond2_b:
            return (
                2,
                f"🟠 2단계: 증시 과열권 / 인버스 분할 매수 타점{badge}",
                "#f97316",
                "증시 단기 과열로 인버스가 과매도권에 진입했습니다. 하락 방어(헤지) 비중을 2차로 확대하기 좋은 시점입니다."
            )

        # 1단계: 증시 강세 속 인버스 단기 눌림목 또는 20일선 탈환 반등
        cond1_a = drop_cond_1 and ((vix <= 18.0 and ma20_diff <= -2.5) or rsi <= 38)
        cond1_b = (mdd <= th['mdd1'] * 0.7) and (rsi <= 34)
        cond1_c = drop_cond_1 and is_ma20_reclaim
        if cond1_a or cond1_b or cond1_c:
            return (
                1,
                f"🟡 1단계: 인버스 단기 과매도 / 1차 정찰병 타점{badge}",
                "#eab308",
                "인버스 단기 과매도 지지선 또는 20일선 반등 변곡점입니다. 헤지 예비 자금 10~20% 내외로 가볍게 1차 진입해 볼 수 있습니다."
            )

        return (
            0,
            "💤 관망 구간 (인버스 진입 메리트 낮음)",
            "#94a3b8",
            "현재 인버스 과매도 신호가 없습니다. 추격 매수를 자제하고 관망하세요."
        )

    # --- [B] 정방향 자산: 장기 하락 추세(역배열) 여부 판별 ---
    slope_limit = -1.5 if th.get("asset_cat") == "ETF_INDEX" else -1.0
    is_downtrend = (ma_diff < -2.0) and (ma_slope < slope_limit)

    if is_downtrend:
        dt_cond3 = drop_cond_3 and (
            (rsi <= 26 and ma20_diff <= -5.0)
            or ((mdd <= th['mdd_tail']) and is_tail_vol_spike and ma20_diff <= -3.5)
        )
        if dt_cond3:
            return (
                3,
                f"🔴 3단계: 하락 추세 속 극단적 투매 클라이막스{badge}",
                "#ef4444",
                f"장기 역배열({ma_slope:+.1f}%) 구간이나 20일선 이격({ma20_diff:+.1f}%)과 극단적 투매(RSI {rsi:.1f})가 동시에 터진 진바닥 변곡점입니다."
            )

        dt_cond2 = drop_cond_2 and (rsi <= 31 and ma20_diff <= -4.5)
        if dt_cond2:
            return (
                2,
                f"🟠 2단계: 하락 추세 속 단기 패닉 과매도 타점{badge}",
                "#f97316",
                f"역배열 하락 추세 중 단기 급락(20일선 {ma20_diff:+.1f}% · RSI {rsi:.1f})이 출현한 변곡점입니다. 제한적인 분할 매수로만 접근하세요."
            )

        dt_cond1 = drop_cond_1 and is_ma20_reclaim
        if dt_cond1:
            return (
                1,
                f"🟡 1단계: 바닥 다지기 후 20일선 돌파 반등 타점{badge}",
                "#eab308",
                "단기 과매도 바닥을 다진 뒤 오늘 20일 이동평균선을 상향 돌파(추세 반전 확인)한 안전한 1차 진입 타점입니다."
            )

        return (
            0,
            f"💤 관망 구간 (⚠️ 장기 하락 추세 · 역배열 주의){badge}",
            "#64748b",
            f"고점 대비 {mdd:+.1f}% 하락했으나 장기 이평선이 우하향({ma_slope:+.1f}%)하는 역배열 추세입니다. 진짜 투매(RSI≤31)나 20일선 돌파 반등 전까지 물타기를 멈추고 관망하세요."
        )

    # --- [C] 정방향 자산: 정상 추세(우상향 또는 완만한 횡보)에서의 변곡점 판별 ---
    cond3_a = drop_cond_3 and (vix >= 32 or rsi <= 28)
    cond3_b = drop_cond_3 and (ma_diff <= -5.0) and is_rec_hit and (rsi <= 35 or ma20_diff <= -4.5 or vix >= 25)
    cond3_c = (mdd <= th['mdd_tail']) and is_tail_vol_spike and (ma20_diff <= -2.5 or rsi <= 40)
    if cond3_a or cond3_b or cond3_c:
        return (
            3,
            f"🔴 3단계: 찐 저점 포착 (시스템 투매 / 역사적 바닥권){badge}",
            "#ef4444",
            "역사적 바닥권 변곡점입니다! 적립금의 3~4배수 및 예비 현금을 적극 투입해 비중을 크게 늘릴 강력 매수 시점입니다."
        )

    cond2_a = drop_cond_2 and (vix >= 24 or rsi <= 35) and (ma20_diff <= -2.0 or rsi <= 33 or vix >= 26)
    cond2_b = drop_cond_2 and (ma_diff < 0) and ((rsi <= 40 and ma20_diff <= -2.5) or (is_rec_hit and (rsi <= 42 or ma20_diff <= -3.0)))
    if cond2_a or cond2_b:
        return (
            2,
            f"🟠 2단계: 본격 조정 구간 (비중 확대 타점){badge}",
            "#f97316",
            "유의미한 가격 조정과 단기 과매도가 동반된 핵심 타점입니다. 정기 매수액을 2~2.5배로 늘리고 대기 자금 20~30%를 분할 투입하세요."
        )

    cond1_a = drop_cond_1 and (
        (vix >= 20 and ma20_diff <= -1.5)
        or (rsi <= 42)
        or (ma_diff < 0 and (rsi <= 44 or ma20_diff <= -2.5))
    )
    cond1_b = (mdd <= th['mdd1'] * 0.7) and (rsi <= 36)
    cond1_c = drop_cond_1 and is_ma20_reclaim
    if cond1_a or cond1_b or cond1_c:
        return (
            1,
            f"🟡 1단계: 단기 눌림목 구간 (비중 일부 확대){badge}",
            "#eab308",
            "건전한 단기 눌림목 또는 20일선 반등 변곡점입니다. 적립금을 평소의 1.5배로 늘리거나 예비 현금 10% 내외로 분할 진입하세요."
        )

    return (
        0,
        "💤 관망 / 정기 적립식 매수 구간",
        "#94a3b8",
        "특별한 과매도 신호가 없는 평시 흐름입니다. 추격 매수 대신 정기 적립식(1.0배수)만 꾸준히 유지하세요."
    )


@st.cache_data(ttl=600)
def fetch_timing_base_data(norm_t: str) -> dict:
    """
    조회 기간 라디오 버튼을 변경해도 '역사적 회복률'과 '현재 진단 결과'가 흔들리지 않도록,
    항상 최근 10년(+버퍼 400일) 전체 데이터를 기준으로 지표를 일괄 계산하고 캐싱합니다.
    """
    end_d = dt.date.today() + dt.timedelta(days=1)
    start_d = dt.date.today() - dt.timedelta(days=365 * 10 + 400)
    df = yf.download(norm_t, start=start_d, end=end_d, progress=False)
    if df.empty or "Close" not in df.columns:
        return {}
    vix_df = yf.download("^VIX", start=start_d, end=end_d, progress=False)
    ks11_df = pd.DataFrame()
    if norm_t.upper().endswith(".KS") or norm_t.upper().endswith(".KQ") or norm_t.upper() in ["^KS11", "^KQ11"]:
        ks11_df = yf.download("^KS11", start=start_d, end=end_d, progress=False)

    try:
        info = yf.Ticker(norm_t).info
        quote_type = info.get("quoteType", "EQUITY")
        long_name = info.get("longName", "") or info.get("shortName", "")
    except Exception:
        quote_type = "EQUITY"
        long_name = ""

    return {
        "df": df,
        "vix_df": vix_df,
        "ks11_df": ks11_df,
        "quote_type": quote_type,
        "long_name": long_name
    }


def _set_timing_ticker(sym: str):
    st.session_state["timing_ticker"] = sym
    sync_settings()


def render_timing_section():
    st.markdown("### 🎯 매수 타이밍 포착")

    with st.container(border=True):
        pf_all = _get_portfolio_top_tickers(6)
        quick_candidates = pf_all if pf_all else ["QQQ", "SPY", "SCHD", "TQQQ", "삼성전자", "SK하이닉스"]
        q_title = "💼 내 보유종목 빠른 선택" if pf_all else "⚡ 인기 종목 빠른 선택"
        # 종목 글자 길이에 비례하여 버튼 폭을 배분해 짧은 티커(QQQ, QLD)는 컴팩트하게, 긴 ETF명은 1줄에 다 들어오도록 조정
        btn_weights = [
            max(0.7, min(2.2, 0.35 + sum(1.7 if ord(ch) > 127 else 1.0 for ch in s) * 0.065))
            for s in quick_candidates
        ]
        q_cols = st.columns([1.15] + btn_weights, vertical_alignment="center")
        with q_cols[0]:
            st.markdown(f"<div class='single-line-btn-row' style='font-size:0.82rem; font-weight:700; color:#475569; white-space:nowrap;'>{q_title}</div>", unsafe_allow_html=True)
        for q_idx, q_sym in enumerate(quick_candidates):
            with q_cols[q_idx + 1]:
                st.button(
                    q_sym,
                    key=f"tim_q_{q_idx}",
                    use_container_width=True,
                    on_click=_set_timing_ticker,
                    args=(q_sym,),
                )

        if "timing_ticker" not in st.session_state:
            st.session_state["timing_ticker"] = "QQQ"

        col1, col2 = st.columns([1.1, 1.9])
        with col1:
            t_ticker = st.text_input(
                "타이밍 진단 종목 (이름 또는 티커)",
                key="timing_ticker",
                placeholder="예: QQQ, 삼성전자, TQQQ",
                on_change=sync_settings,
            )
        with col2:
            history_period = st.radio(
                "과거 차트 조회 기간",
                ["6개월", "1년", "3년", "5년", "최대(10년)"],
                horizontal=True,
                index=1
            )
    
    if t_ticker.strip():
        with st.spinner("타이밍 지표 및 히스토리를 연산하는 중입니다..."):
            norm_t = normalize_ticker(t_ticker)
            if not norm_t:
                st.error("잘못된 종목 코드입니다.")
                return
            
            base_bundle = fetch_timing_base_data(norm_t)
            if not base_bundle:
                st.error("종목 데이터를 가져오지 못했습니다.")
                return
                
            df = base_bundle["df"]
            vix_df = base_bundle["vix_df"]
            ks11_df = base_bundle["ks11_df"]
            quote_type = base_bundle["quote_type"]
            long_name = base_bundle["long_name"]
            display_name = fetch_symbol_name(norm_t)

            close_s = df["Close"].iloc[:, 0] if isinstance(df["Close"], pd.DataFrame) else df["Close"]
            open_s = df["Open"].iloc[:, 0] if isinstance(df["Open"], pd.DataFrame) else df["Open"]
            low_s = df["Low"].iloc[:, 0] if isinstance(df["Low"], pd.DataFrame) else df["Low"]
            vol_s = df["Volume"].iloc[:, 0] if isinstance(df["Volume"], pd.DataFrame) else df["Volume"]
            
            close_s = _normalize_dt_index(close_s.dropna().copy())
            if len(close_s) < 20:
                st.error("데이터 기간이 너무 짧습니다.")
                return
            open_s = _normalize_dt_index(open_s).reindex(close_s.index).ffill().bfill()
            low_s = _normalize_dt_index(low_s).reindex(close_s.index).ffill().bfill()
            vol_s = _normalize_dt_index(vol_s).reindex(close_s.index).fillna(0.0)

            # 실시간 현재가(fast_info)를 마지막 일봉 가격에 반영하여 장중 실시간 변동 즉시 반영
            live_q = fetch_latest_quote(norm_t)
            if live_q and float(live_q.get("price", 0)) > 0:
                close_s.iloc[-1] = float(live_q["price"])
                
            # 5대 자산군 및 기초시장 자동 분류
            th = classify_timing_asset(norm_t, display_name, quote_type, long_name)
            cat_name = th["cat_name"]
            ma_days = th["ma_days"]
            use_kr_fear = th["use_kr_fear"]
            is_inverse = th["is_inverse"]

            cur_price = float(close_s.iloc[-1])
            high_52w = float(close_s.tail(252).max())
            mdd = (cur_price - high_52w) / high_52w * 100.0
            
            ma_val_series = close_s.rolling(ma_days).mean()
            ma_val = float(ma_val_series.iloc[-1])
            ma_diff = (cur_price - ma_val) / ma_val * 100.0 if not np.isnan(ma_val) else 0.0
            
            # 장기 이평선 20거래일(약 1개월) 기울기 (%) 및 단기 20일선 이격도 계산
            ma_slope_series = ((ma_val_series - ma_val_series.shift(20)) / ma_val_series.shift(20) * 100.0).fillna(0.0)
            ma_slope_now = float(ma_slope_series.iloc[-1]) if not ma_slope_series.empty else 0.0

            ma20_series = close_s.rolling(20).mean()
            ma20_diff_series = ((close_s - ma20_series) / ma20_series * 100.0).fillna(0.0)
            ma20_diff_now = float(ma20_diff_series.iloc[-1]) if not ma20_diff_series.empty else 0.0
            
            # 전체 10년 데이터 기준 역사적 회복률 산출 (라디오 버튼 변경 시에도 일관성 유지)
            full_high_52w = close_s.rolling(252, min_periods=60).max()
            full_mdd_series = (close_s - full_high_52w) / full_high_52w
            mdd_for_stat = full_mdd_series.dropna()
            mdd_stat_values = np.sort(mdd_for_stat.values)
            total_stat_days = len(mdd_stat_values)
            current_dd = mdd / 100.0
            recovery_rate_now = float((mdd_stat_values >= current_dd).sum() / total_stat_days * 100.0) if total_stat_days > 0 else 0.0
            
            rsi_s = calculate_rsi_ema(close_s)
            rsi = float(rsi_s.iloc[-1]) if not rsi_s.dropna().empty else 50.0

            # 최근 10거래일 내 단기 과매도(RSI <= 38 또는 20일선 이격 <= -4%)를 겪은 뒤 오늘 20일선을 상향 돌파했는지 여부
            recent_min_rsi_10d = rsi_s.rolling(10, min_periods=1).min()
            recent_min_ma20_10d = ma20_diff_series.rolling(10, min_periods=1).min()
            is_ma20_reclaim_series = (
                (ma20_diff_series >= 0.0)
                & (ma20_diff_series.shift(1) < 0.0)
                & ((recent_min_rsi_10d <= 38.0) | (recent_min_ma20_10d <= -4.0))
            )
            is_ma20_reclaim_now = bool(is_ma20_reclaim_series.iloc[-1])
            
            # 공포지수 시계열 생성 (미국/해외 추종 -> VIX, 국내 주식/지수 -> VKOSPI)
            v_s = pd.Series(20.0, index=close_s.index)
            if not vix_df.empty and "Close" in vix_df.columns:
                raw_v = vix_df["Close"].iloc[:, 0] if isinstance(vix_df["Close"], pd.DataFrame) else vix_df["Close"]
                raw_v = _normalize_dt_index(raw_v)
                v_s = raw_v.reindex(close_s.index).ffill().bfill().fillna(20.0)

            used_official_vk = False
            if use_kr_fear:
                fear_idx_name = "VKOSPI"
                try:
                    vk_api_dict = fetch_vkospi_history(1500)
                    fear_series, used_official_vk = build_korean_fear_series(close_s.index, v_s, ks11_df, vk_api_dict)
                except Exception:
                    fear_series = v_s
            else:
                fear_idx_name = "VIX"
                fear_series = v_s

            fear_val = float(fear_series.iloc[-1])
                    
            vol_20ma_series = vol_s.rolling(20).mean()
            body_series = (close_s - open_s).abs()
            lower_tail_series = pd.concat([open_s, close_s], axis=1).min(axis=1) - low_s
            # 투매 클라이막스 아랫꼬리: 거래량 20일 평균의 1.8배 초과 & 아랫꼬리가 몸통의 1.5배 초과
            is_tail_vol_spike_series = (vol_s > vol_20ma_series * 1.8) & (lower_tail_series > body_series * 1.5) & (body_series > 0)
            is_tail_vol_spike = bool(is_tail_vol_spike_series.iloc[-1])
            
            state_idx, state_title, state_color, guide_txt = evaluate_timing_state(
                mdd, ma_diff, ma_slope_now, ma20_diff_now, is_ma20_reclaim_now, fear_val, rsi, is_tail_vol_spike, th, recovery_rate_now
            )

            # 현재가 및 단계별 기준 주가 / 바닥인증 목표 주가 계산
            is_kr_t = is_korean_listed_ticker(norm_t)
            is_idx_t = norm_t.startswith("^")
            def _fmt_tp(v: float) -> str:
                if is_kr_t:
                    return f"{v:,.0f}원"
                elif is_idx_t:
                    return f"{v:,.2f}pt"
                return f"${v:,.2f}"

            rec_th_1 = max(65, th['rec_th'] - 10)
            rec_th_2 = th['rec_th']
            rec_th_3 = min(95, th['rec_th'] + 8)
            dd_rec_1 = float(np.percentile(mdd_stat_values, 100.0 - rec_th_1)) if total_stat_days > 0 else (th['mdd1'] / 100.0)
            dd_rec_2 = float(np.percentile(mdd_stat_values, 100.0 - rec_th_2)) if total_stat_days > 0 else (th['mdd2'] / 100.0)
            dd_rec_3 = float(np.percentile(mdd_stat_values, 100.0 - rec_th_3)) if total_stat_days > 0 else (th['mdd3'] / 100.0)
            req_dd_for_rec = dd_rec_2

            eff_dd1 = max(th['mdd1'] / 100.0, dd_rec_1)
            eff_dd2 = max(th['mdd2'] / 100.0, dd_rec_2)
            eff_dd3 = max(th['mdd3'] / 100.0, dd_rec_3)

            p_stage1 = high_52w * (1.0 + eff_dd1)
            p_stage2 = high_52w * (1.0 + eff_dd2)
            p_stage3 = high_52w * (1.0 + eff_dd3)
            p_rec_target = high_52w * (1.0 + req_dd_for_rec)

            # 상단 신호등 통합 배너 (상태 결론 + 핵심 사유 1줄 + 현재가 및 종목 맞춤형 실전 단계별 기준가 통합)
            st.markdown(f"""
            <div style='background-color:{state_color}; color:white; padding:16px 20px; border-radius:12px; margin-bottom:14px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);'>
                <div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:6px;'>
                    <span style='font-size:1.22rem; font-weight:800;'>{state_title}</span>
                    <span style='font-size:0.8rem; background:rgba(255,255,255,0.22); padding:3px 10px; border-radius:999px; font-weight:700;'>분류: {cat_name} · 현재가 {_fmt_tp(cur_price)} (52주 고점 {_fmt_tp(high_52w)})</span>
                </div>
                <div style='font-size:0.98rem; font-weight:600; line-height:1.45; opacity:0.96; margin-bottom:10px;'>{guide_txt}</div>
                <div style='background:rgba(15,23,42,0.22); padding:7px 12px; border-radius:8px; font-size:0.82rem; display:flex; flex-wrap:wrap; gap:12px; align-items:center;'>
                    <span style='font-weight:700;'>🎯 종목 맞춤 단계별 기준 주가:</span>
                    <span>🟡 1단계({eff_dd1*100:+.1f}%) <b>{_fmt_tp(p_stage1)}</b></span>
                    <span>🟠 2단계({eff_dd2*100:+.1f}%) <b>{_fmt_tp(p_stage2)}</b></span>
                    <span>🔴 3단계({eff_dd3*100:+.1f}%) <b>{_fmt_tp(p_stage3)}</b></span>
                    <span>✅ 바닥인증(회복률 {th['rec_th']}%, {req_dd_for_rec*100:+.1f}%) <b>{_fmt_tp(p_rec_target)}</b></span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            m1_v, m2_v, m3_v, rec_v = th['mdd1'], th['mdd2'], th['mdd3'], th['rec_th']
            val_color_1 = "#ef4444" if mdd <= th['mdd2'] else "#eab308" if mdd <= th['mdd1'] else "#334155"

            if is_inverse:
                val_color_2 = "#ef4444" if fear_val <= 15 else "#eab308" if fear_val <= 18.5 else "#334155"
                tip_txt_2 = "인버스 상품은 시장 공포지수가 낮아(14~18 이하) 증시가 과열·안도 상태일 때가 저점 매수 기회입니다."
            else:
                val_color_2 = "#ef4444" if fear_val >= 28 else "#eab308" if fear_val >= 20 else "#334155"
                tip_txt_2 = "시장 변동성/공포 지수. 20 이상이면 단기 경계, 24 이상이면 공포, 32 이상이면 패닉 투매(강력 매수 기회)로 봅니다."

            val_color_3 = "#ef4444" if rsi <= 35 else "#eab308" if rsi <= 42 else "#10b981" if rsi >= 70 else "#334155"

            slope_limit_ui = -1.5 if th.get("asset_cat") == "ETF_INDEX" else -1.0
            is_dt_ui = (not is_inverse) and (ma_diff < -2.0) and (ma_slope_now < slope_limit_ui)
            if is_dt_ui:
                val_color_4 = "#dc2626"
                pos_txt_4 = f"⚠️ 역배열 하락 ({ma_diff:+.1f}%)"
            elif ma_diff < 0:
                val_color_4 = "#eab308"
                pos_txt_4 = f"하향 이탈 ({ma_diff:+.1f}%)"
            else:
                val_color_4 = "#10b981"
                pos_txt_4 = f"상단 유지 ({ma_diff:+.1f}%)"

            is_rec_hit = recovery_rate_now >= th['rec_th']
            val_color_5 = "#ef4444" if is_rec_hit else "#334155"

            st.markdown(
                f"<div class='timing-metric-grid'>"
                f"<div class='timing-metric-card' title='최근 52주 최고가 대비 현재 주가의 하락률입니다. 자산군 기준(1단계 {m1_v}%, 2단계 {m2_v}%, 3단계 {m3_v}%) 이하일 때 매수 후보가 됩니다.'>"
                f"<div class='metric-card-marker' style='font-size:0.86rem; color:#6b7280; font-weight:600; line-height:1.3;'>현재 고점 대비 하락률 <span style='font-size:0.7rem; color:#9ba3af;'>ⓘ</span></div>"
                f"<div class='metric-card-val' style='font-size:1.38rem; font-weight:800; color:{val_color_1}; line-height:1.3;'>{mdd:+.1f}%</div>"
                f"</div>"
                f"<div class='timing-metric-card' title='{tip_txt_2}'>"
                f"<div class='metric-card-marker' style='font-size:0.86rem; color:#6b7280; font-weight:600; line-height:1.3;'>현재 {fear_idx_name} 공포지수 <span style='font-size:0.7rem; color:#9ba3af;'>ⓘ</span></div>"
                f"<div class='metric-card-val' style='font-size:1.38rem; font-weight:800; color:{val_color_2}; line-height:1.3;'>{fear_val:.1f}</div>"
                f"</div>"
                f"<div class='timing-metric-card' title='상대강도지수(14일) 및 20일선 이격도({ma20_diff_now:+.1f}%). 42 이하면 단기 눌림목, 35 이하면 본격 과매도, 28 이하면 극단적 과매도 상태입니다.'>"
                f"<div class='metric-card-marker' style='font-size:0.86rem; color:#6b7280; font-weight:600; line-height:1.3;'>RSI 과매도 지수 <span style='font-size:0.7rem; color:#9ba3af;'>ⓘ</span></div>"
                f"<div class='metric-card-val' style='font-size:1.38rem; font-weight:800; color:{val_color_3}; line-height:1.3;'>{rsi:.1f} <span style='font-size:0.8rem; font-weight:600; color:#64748b; white-space:nowrap;'>(20일선 {ma20_diff_now:+.1f}%)</span></div>"
                f"</div>"
                f"<div class='timing-metric-card' title='{ma_days}일 기준 이동평균선 대비 위치({ma_diff:+.1f}%)와 최근 1개월 이평선 기울기({ma_slope_now:+.1f}%)입니다. 이평선이 우하향하는 역배열 상태에서는 섣부른 물타기를 차단합니다.'>"
                f"<div class='metric-card-marker' style='font-size:0.86rem; color:#6b7280; font-weight:600; line-height:1.3;'>기준 이평선({ma_days}일) <span style='font-size:0.7rem; color:#9ba3af;'>ⓘ</span></div>"
                f"<div class='metric-card-val' style='font-size:1.15rem; font-weight:800; color:{val_color_4}; line-height:1.35;'>{pos_txt_4}</div>"
                f"</div>"
                f"<div class='timing-metric-card' title='과거 10년 전체 거래일 중 현재보다 고점 대비 하락률이 얕았던 날의 비율입니다. {rec_v}% 이상이면 바닥 인증 마크가 부여됩니다.'>"
                f"<div class='metric-card-marker' style='font-size:0.86rem; color:#6b7280; font-weight:600; line-height:1.3;'>역사적 회복률 <span style='font-size:0.7rem; color:#9ba3af;'>ⓘ</span></div>"
                f"<div class='metric-card-val' style='font-size:1.38rem; font-weight:800; color:{val_color_5}; line-height:1.3;'>{recovery_rate_now:.1f}%</div>"
                f"</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
                     
            # --- Historical State Evaluation & Graph ---
            ma_diff_series = (close_s - ma_val_series) / ma_val_series * 100.0
            mdd_series = full_mdd_series * 100.0
            
            state_history = []
            for dt_idx in close_s.index:
                c_mdd = mdd_series.loc[dt_idx]
                c_ma = ma_diff_series.loc[dt_idx]
                c_slope = ma_slope_series.loc[dt_idx]
                c_ma20_d = ma20_diff_series.loc[dt_idx]
                c_reclaim = bool(is_ma20_reclaim_series.loc[dt_idx])
                c_feat = fear_series.loc[dt_idx]
                c_rsi = rsi_s.loc[dt_idx]
                c_tail = is_tail_vol_spike_series.loc[dt_idx]
                
                if pd.isna(c_mdd) or pd.isna(c_ma):
                    state_history.append(0)
                else:
                    c_mdd_val = c_mdd / 100.0
                    # np.searchsorted를 이용해 고속으로 백분위 회복률 계산
                    idx_pos = np.searchsorted(mdd_stat_values, c_mdd_val, side="left")
                    c_rec_rate = (total_stat_days - idx_pos) / total_stat_days * 100.0 if total_stat_days > 0 else 0.0
                    s_idx, _, _, _ = evaluate_timing_state(
                        c_mdd, c_ma, c_slope, c_ma20_d, c_reclaim, c_feat, c_rsi, c_tail, th, c_rec_rate
                    )
                    state_history.append(s_idx)
            
            state_series = pd.Series(state_history, index=close_s.index)
            
            # 조회 기간별 거래일 수
            period_map = {
                "6개월": 126,
                "1년": 252,
                "3년": 252 * 3,
                "5년": 252 * 5,
                "최대(10년)": 252 * 10
            }
            dt_days = period_map.get(history_period, 252)
                
            plot_df = pd.DataFrame({"Price": close_s, "State": state_series}).dropna().tail(dt_days)
            
            # 선택 구간 내 단계별 발생 일수 요약
            c1_days = int((plot_df["State"] == 1).sum())
            c2_days = int((plot_df["State"] == 2).sum())
            c3_days = int((plot_df["State"] == 3).sum())
            total_buy_days = c1_days + c2_days + c3_days
            buy_ratio = (total_buy_days / len(plot_df) * 100.0) if len(plot_df) > 0 else 0.0

            fig = go.Figure()
            color_map = {
                1: 'rgba(234, 179, 8, 0.50)',
                2: 'rgba(249, 115, 22, 0.72)',
                3: 'rgba(220, 38, 38, 0.88)'
            }

            # 연속된 매수 신호 구간을 깔끔한 사각형(shape)으로 병합해 날짜 축에서도 끊김 없이 표시
            signal_shapes = []
            if not plot_df.empty:
                dates_list = list(plot_df.index)
                states_list = [int(v) for v in plot_df["State"].tolist()]
                run_state = 0
                run_start = None
                run_end = None
                half_day = pd.Timedelta(hours=12)
                for cur_dt, cur_st in zip(dates_list, states_list):
                    if cur_st in color_map:
                        if cur_st == run_state:
                            run_end = cur_dt
                        else:
                            if run_state in color_map and run_start is not None:
                                signal_shapes.append(dict(
                                    type="rect", xref="x", yref="paper", y0=0, y1=1,
                                    x0=run_start - half_day, x1=run_end + half_day,
                                    fillcolor=color_map[run_state], line_width=0, layer="below"
                                ))
                            run_state = cur_st
                            run_start = cur_dt
                            run_end = cur_dt
                    else:
                        if run_state in color_map and run_start is not None:
                            signal_shapes.append(dict(
                                type="rect", xref="x", yref="paper", y0=0, y1=1,
                                x0=run_start - half_day, x1=run_end + half_day,
                                fillcolor=color_map[run_state], line_width=0, layer="below"
                            ))
                            run_state = 0
                            run_start = None
                            run_end = None
                if run_state in color_map and run_start is not None:
                    signal_shapes.append(dict(
                        type="rect", xref="x", yref="paper", y0=0, y1=1,
                        x0=run_start - half_day, x1=run_end + half_day,
                        fillcolor=color_map[run_state], line_width=0, layer="below"
                    ))

            # 범례 표시용 더미 트레이스
            fig.add_trace(go.Scatter(
                x=[None], y=[None], mode='markers',
                marker=dict(symbol='square', size=11, color='rgba(249, 115, 22, 0.78)'),
                name="매수 신호 구간", hoverinfo="skip"
            ))

            fig.add_trace(go.Scatter(
                x=plot_df.index, y=plot_df['Price'],
                mode='lines', name=f'{display_name} 주가',
                line=dict(color='#1e3a8a', width=2),
                customdata=plot_df['State'].astype(int).tolist(),
                hovertemplate="주가: %{y:,.2f}<br>매수 등급: %{customdata}단계<extra></extra>"
            ))
            
            price_unit_lbl = "원" if is_kr_t else ("pt" if is_idx_t else "$")
            st.markdown(
                f"""
                <div style='display:flex; flex-wrap:wrap; justify-content:space-between; align-items:baseline; gap:4px 10px; margin:10px 0 4px 2px;'>
                    <div style='font-size:0.98rem; font-weight:700; color:#1e293b;'>📈 {html.escape(display_name)} — {history_period} 타이밍 히스토리</div>
                    <div style='font-size:0.80rem; font-weight:600; color:#475569;'>🟡 1단계 {c1_days}일 · 🟠 2단계 {c2_days}일 · 🔴 3단계 {c3_days}일 (총 {buy_ratio:.1f}%) · <span style='color:#64748b;'>우측: 주가({price_unit_lbl}) ▶</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            t_yaxis_cfg = dict(side="right", showgrid=True, gridcolor="rgba(226, 232, 240, 0.7)", tickfont=dict(size=10, color="#475569"))
            if not plot_df.empty:
                tp_min, tp_max = float(plot_df["Price"].min()), float(plot_df["Price"].max())
                t_pad = (tp_max - tp_min) * 0.06 if tp_max > tp_min else max(tp_max * 0.05, 1.0)
                tv, tt = _build_korean_ticks(max(0.0, tp_min - t_pad), tp_max + t_pad, is_log=False, n_ticks=5)
                if tv and tt:
                    t_yaxis_cfg.update(tickmode="array", tickvals=tv, ticktext=tt)

            fig.update_layout(
                shapes=signal_shapes,
                yaxis=t_yaxis_cfg,
                xaxis=dict(
                    type='date',
                    hoverformat="%Y-%m-%d",
                    tickangle=0,
                    tickfont=dict(size=10, color="#64748b"),
                    tickformatstops=[
                        dict(dtickrange=[None, "M1"], value="%y.%m.%d"),
                        dict(dtickrange=["M1", "M12"], value="%y.%m"),
                        dict(dtickrange=["M12", None], value="%Y"),
                    ],
                ),
                hovermode="x unified", template="plotly_white", height=345,
                margin=dict(l=4, r=4, t=10, b=46),
                legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="center", x=0.5, font=dict(size=11))
            )
            
            render_plotly_chart(fig)

            with st.expander("🌱 핵심 용어 & 타이밍 원리 설명 보기", expanded=False):
                st.markdown(f"""
                <div style='line-height: 1.8; font-size: 0.93rem; color: #1e293b;'>
                    <div style='background:#f0fdf4; border-left:4px solid #16a34a; padding:10px 14px; border-radius:6px; margin-bottom:12px;'>
                        💡 <b>'종목 비교 & 백테스팅' 탭과 '매수 타이밍 포착' 탭은 무엇이 다른가요?</b><br>
                        • <b>종목 비교 & 백테스팅 탭</b>은 과거 통계(<b>역사적 회복률 70%·80%·90%</b>)만을 기준으로 <i>"이 종목이 평소보다 얼마나 많이 세일 중인가? 얼마에 예약 매수를 걸어둘까?"</i>를 역산하는 <b>목표가 계산기</b>입니다.<br>
                        • <b>매수 타이밍 포착 탭(현재 탭)</b>은 여기에 <b>고점 대비 하락률 + 역사적 회복률 + 장기 추세 기울기(역배열 필터) + 실시간 단기 과매도 변곡점(VIX·RSI·20일선 돌파·투매꼬리)</b>을 모두 결합해 <i>"오늘 당장 매수 버튼을 눌러도 되는가?"</i>를 판별하는 <b>실전 종합 신호등</b>입니다.
                    </div>
                    <b>📌 어렵게 느껴지는 핵심 용어 7가지, 일상 비유로 쉽게 이해하기</b>
                    <ul style='margin-top:6px;'>
                        <li><b>① 현재 고점 대비 하락률 vs 역대 최대 낙폭(MDD)</b><br>
                            • <b>현재 고점 대비 하락률:</b> 최근 1년 중 가장 비쌌던 가격(전고점)에서 <b>오늘 몇 % 할인(세일) 중인지</b>를 뜻합니다. (예: 10만 원짜리가 오늘 8만 5천 원이면 <b>-15.0%</b>)<br>
                            • <b>역대 최대 낙폭 (MDD):</b> 과거 전체 기간 중 고점 대비 <b>가장 많이 떨어졌던 최악의 폭락 기록 딱 하나</b>를 뜻합니다.</li>
                        <li><b>② 바닥 인증 회복률 (역사적 회복률 — ETF 80% / 개별주 90%)</b><br>
                            • 과거 10년(약 2,500거래일) 동안 <b>오늘보다 주가가 덜 빠졌던(평온했던) 날의 비율</b>입니다.<br>
                            • 예를 들어 <b>회복률이 80%</b>라는 것은 <i>"과거 10년 중 오늘만큼 많이 떨어진 날은 상위 20%밖에 없었고, 나머지 80%의 날들은 오늘보다 주가가 높았다"</i>는 뜻입니다. 우상향하는 ETF는 <b>80% 이상</b>, 변동성이 큰 개별 주식은 <b>90% 이상</b>일 때 역사적 바닥권(`바닥 확인 ✅`)으로 인증합니다.</li>
                        <li><b>③ 장기 하락 추세 (역배열 필터) — 왜 계속 떨어지는 주식은 매수 신호를 막아주나요?</b><br>
                            • 에코프로비엠처럼 버블이 꺼지며 몇 년째 흘러내리거나, 실적이 꺾여 장기 이동평균선(120일선) 자체가 아래로 꺾인 상태를 <b>'역배열 하락 추세'</b>라고 합니다.<br>
                            • 이런 주식은 단순히 고점 대비 많이 빠졌다고 매일 사면(물타기) 끝없이 손실이 커집니다. 그래서 본 시스템은 역배열 하락 추세일 때 일상적인 매수 신호를 <b>'관망(역배열 주의)'</b>으로 자동 차단하고, <b>진짜 패닉 투매(RSI 31 이하)</b>가 터지거나 바닥을 다진 뒤 <b>20일 이동평균선을 뚫고 올라오는 반등 첫날</b>에만 엄격하게 매수 신호를 켭니다.</li>
                        <li><b>④ 20일선 돌파 반등 타점 (바닥 확인 신호)</b><br>
                            • 최근 한 달(20거래일) 평균 가격선인 <b>20일선</b>은 단기 생명선입니다. 과매도로 폭락했던 주식이 20일선을 다시 위로 뚫고 올라왔다는 것은 <b>"공포 매도세가 끝나고 매수세가 이기기 시작했다"</b>는 뜻으로, 떨어지는 칼날을 피하고 무릎에서 사는 가장 현명한 방법입니다.</li>
                        <li><b>⑤ 투매 아랫꼬리 (클라이막스 반전 캔들)</b><br>
                            • 주가가 이미 많이 하락한 상태에서, 공포에 질린 사람들이 주식을 한꺼번에 던져 <b>평소 거래량의 1.8배 이상이 폭발</b>하며 장중에 폭락했다가, 대기하던 저가 매수세가 강하게 유입되며 <b>장 마감 때 주가를 다시 끌어올려 차트 봉 아래에 긴 꼬리가 달린 현상</b>입니다. 급락장의 '진짜 바닥(손바뀜)'에서 자주 나타납니다.</li>
                        <li><b>⑥ 공포지수 (미국 VIX / 한국 VKOSPI)</b><br>
                            • 시장 참여자들이 느끼는 <b>불안과 공포의 온도계</b>입니다. 평온할 때는 12~18 수준이지만, 시장이 급락하면 <b>20(경계) → 24(공포) → 32 이상(패닉 투매)</b>으로 치솟습니다.</li>
                        <li><b>⑦ RSI 과매도 지수 (14일 상대강도지수)</b><br>
                            • 최근 14일 동안 상승한 힘과 하락한 힘의 비율(0~100)입니다. 단기간에 너무 많이 팔려서 <b>42 이하(단기 눌림목) → 35 이하(과매도) → 28 이하(극단적 투매)</b>로 내려가면 조만간 반등할 가능성이 높다고 봅니다.</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            with st.expander("📖 자산군별 매수 판별 기준표 보기"):
                st.markdown(f"""<div style='line-height: 1.75; font-size: 0.94rem;'>
<b>1️⃣ 5대 자산군 맞춤 임계값 기준표 (현재 종목: {cat_name})</b>
<div class='table-scroll-wrap'>
<table style='width:100%; min-width:640px; border-collapse:collapse; margin-top:8px; margin-bottom:18px; font-size:0.88rem; text-align:center;'>
<thead>
<tr style='background-color:#f1f5f9; color:#1e293b; border-bottom:2px solid #cbd5e1;'>
<th style='padding:8px;'>자산군 분류</th>
<th style='padding:8px;'>대표 종목 예시</th>
<th style='padding:8px;'>🟡 1단계 고점대비 하락률</th>
<th style='padding:8px;'>🟠 2단계 고점대비 하락률</th>
<th style='padding:8px;'>🔴 3단계 고점대비 하락률</th>
<th style='padding:8px;'>투매꼬리 인정 하락률</th>
<th style='padding:8px;'>바닥인증 회복률</th>
<th style='padding:8px;'>기준 이평선</th>
</tr>
</thead>
<tbody>
<tr style='border-bottom:1px solid #e2e8f0;'>
<td style='padding:7px; font-weight:600;'>지수 및 일반 ETF (1x)</td>
<td style='padding:7px;'>QQQ, SPY, SCHD, KODEX 200, 나스닥100</td>
<td style='padding:7px;'>-7% 이하 (또는 회복률 70%↑)</td>
<td style='padding:7px;'>-13% 이하 (또는 회복률 80%↑)</td>
<td style='padding:7px; color:#dc2626; font-weight:600;'>-20% 이하 (또는 회복률 88%↑)</td>
<td style='padding:7px;'>-12% 이하</td>
<td style='padding:7px; font-weight:600; color:#047857;'>80% 이상</td>
<td style='padding:7px;'>200일선 (1년)</td>
</tr>
<tr style='border-bottom:1px solid #e2e8f0;'>
<td style='padding:7px; font-weight:600;'>개별 종목 (주식)</td>
<td style='padding:7px;'>삼성전자, SK하이닉스, AAPL, NVDA, TSLA</td>
<td style='padding:7px;'>-12% 이하 (또는 회복률 80%↑)</td>
<td style='padding:7px;'>-20% 이하 (또는 회복률 90%↑)</td>
<td style='padding:7px; color:#dc2626; font-weight:600;'>-30% 이하 (또는 회복률 95%↑)</td>
<td style='padding:7px;'>-18% 이하</td>
<td style='padding:7px; font-weight:600; color:#1d4ed8;'>90% 이상</td>
<td style='padding:7px;'>120일선 (6개월)</td>
</tr>
<tr style='border-bottom:1px solid #e2e8f0;'>
<td style='padding:7px; font-weight:600;'>레버리지 ETF (2x/3x Bull)</td>
<td style='padding:7px;'>TQQQ, QLD, SOXL, KODEX 레버리지, 409820</td>
<td style='padding:7px;'>-15% 이하 (또는 회복률 70%↑)</td>
<td style='padding:7px;'>-30% 이하 (또는 회복률 80%↑)</td>
<td style='padding:7px; color:#dc2626; font-weight:600;'>-45% 이하 (또는 회복률 88%↑)</td>
<td style='padding:7px;'>-25% 이하</td>
<td style='padding:7px; font-weight:600; color:#047857;'>80% 이상</td>
<td style='padding:7px;'>200일선 (1년)</td>
</tr>
<tr style='border-bottom:1px solid #e2e8f0;'>
<td style='padding:7px; font-weight:600;'>인버스 ETF (1x Short)</td>
<td style='padding:7px;'>KODEX 인버스(114800), SH, PSQ</td>
<td style='padding:7px;'>-8% 이하 (또는 회복률 70%↑)</td>
<td style='padding:7px;'>-15% 이하 (또는 회복률 80%↑)</td>
<td style='padding:7px; color:#dc2626; font-weight:600;'>-22% 이하 (또는 회복률 88%↑)</td>
<td style='padding:7px;'>-12% 이하</td>
<td style='padding:7px; font-weight:600; color:#047857;'>80% 이상</td>
<td style='padding:7px;'>120일선 (6개월)</td>
</tr>
<tr style='border-bottom:1px solid #cbd5e1;'>
<td style='padding:7px; font-weight:600;'>인버스 레버리지 / 곱버스 (2x/3x)</td>
<td style='padding:7px;'>KODEX 200선물인버스2X(252670), SQQQ, SOXS</td>
<td style='padding:7px;'>-15% 이하 (또는 회복률 70%↑)</td>
<td style='padding:7px;'>-28% 이하 (또는 회복률 80%↑)</td>
<td style='padding:7px; color:#dc2626; font-weight:600;'>-40% 이하 (또는 회복률 88%↑)</td>
<td style='padding:7px;'>-22% 이하</td>
<td style='padding:7px; font-weight:600; color:#047857;'>80% 이상</td>
<td style='padding:7px;'>120일선 (6개월)</td>
</tr>
</tbody>
</table>
</div>
<b>2️⃣ 장기 하락 추세(역배열) 필터 및 변곡점 포착 원리</b><br>
<span style='color:#475569; font-size:0.88rem;'>고점 대비 많이 떨어졌다는 이유만으로 몇 달~몇 년 내내 매수 신호가 켜지는 문제를 방지하기 위해, <b>{ma_days}일 이동평균선의 기울기(최근 20거래일 변화율)</b>와 <b>단기 20일선 이격도/돌파 여부</b>를 함께 검증합니다.</span>
<div style='background-color:#f8fafc; border:1px solid #cbd5e1; padding:12px 14px; border-radius:8px; margin-top:8px; margin-bottom:10px;'>
<span style='color:#334155; font-weight:bold; font-size:0.96rem;'>🛡️ 장기 역배열 하락 추세 필터 ({ma_days}일선 하향 이탈 & 최근 1개월 기울기 -1.0% 이하 우하향 시 작동)</span><br>
• <b>일반적인 질질 흘러내림 차단:</b> 주가가 고점 대비 -20%, -50% 빠져 있더라도 단기 과매도 없이 완만히 흘러내리는 날들은 모두 <b>💤 관망 (역배열 주의)</b>으로 차단하여 무분별한 물타기를 방지합니다.<br>
• <b>역배열 중 허용되는 3대 진바닥 변곡점:</b><br>
&nbsp;&nbsp;① <b>🔴 3단계 (극단적 투매 클라이막스):</b> 3단계 하락폭 충족 + (<b>RSI 26 이하 & 20일선 이격 -5% 이하</b> 또는 <b>투매 아랫꼬리 거래량 폭발</b>)<br>
&nbsp;&nbsp;② <b>🟠 2단계 (단기 패닉 과매도 타점):</b> 2단계 하락폭 충족 + <b>RSI 31 이하 & 20일선 이격 -4.5% 이하</b> (단기 급락 파동 발생 시점)<br>
&nbsp;&nbsp;③ <b>🟡 1단계 (20일선 돌파 반등 타점):</b> 최근 10일 내 과매도(RSI ≤ 38 또는 20일선 -4% 이하)를 거친 후 <b>오늘 주가가 20일선을 상향 돌파</b>한 추세 반전 첫날
</div>
<div style='background-color:#fee2e2; padding:12px 14px; border-radius:8px; margin-bottom:8px;'>
<span style='color:#dc2626; font-weight:bold; font-size:0.98rem;'>🔴 3단계: 찐 저점 포착 (시스템 투매 / 역사적 바닥권) — 권장: 적립금 3~4배수 + 예비현금 적극 투입</span><br>
• <b>경로 A (패닉 투매)</b>: <b>고점 대비 하락률 {th['mdd3']}% 이하(또는 극저점 회복률)</b> 이면서 (<b>{fear_idx_name} {'14.0 이하' if is_inverse else '32 이상'}</b> OR <b>RSI {'26' if is_inverse else '28'} 이하</b>)<br>
• <b>경로 B (깊은 과매도 바닥)</b>: <b>고점 대비 하락률 {th['mdd3']}% 이하(또는 극저점 회복률)</b> + <b>{ma_days}일선 {'-8%' if is_inverse else '-5%'} 이하 이탈</b> + <b>회복률 {th['rec_th']}% 이상</b> + 단기 과매도(RSI ≤ 35 또는 20일선 -4.5% 이하)<br>
• <b>경로 C (투매 아랫꼬리 캔들)</b>: <b>고점 대비 하락률 {th['mdd_tail']}% 이하</b> 상태에서 <b>거래량 20일 평균 대비 1.8배 폭발 + 아랫꼬리가 몸통의 1.5배 이상인 반전 캔들</b> 출현
</div>
<div style='background-color:#ffedd5; padding:12px 14px; border-radius:8px; margin-bottom:8px;'>
<span style='color:#ea580c; font-weight:bold; font-size:0.98rem;'>🟠 2단계: 본격 조정 구간 (비중 확대 타점) — 권장: 적립금 2~2.5배수 + 대기 자금 20~30% 분할 투입</span><br>
• <b>경로 A (공포·과매도 변곡점)</b>: <b>고점 대비 하락률 {th['mdd2']}% 이하(또는 회복률 {th['rec_th']}%↑)</b> 이면서 (<b>{fear_idx_name} {'16.5 이하' if is_inverse else '24 이상'}</b> OR <b>RSI {'33' if is_inverse else '35'} 이하</b>) + 단기 눌림 동반<br>
• <b>경로 B (이평선 하단 과매도)</b>: <b>고점 대비 하락률 {th['mdd2']}% 이하(또는 회복률 {th['rec_th']}%↑)</b> + <b>{ma_days}일선 하향 이탈</b> + (<b>RSI ≤ 40 & 20일선 -2.5% 이하</b> 또는 <b>바닥인증 회복률 & 단기 과매도</b>)
</div>
<div style='background-color:#fef9c3; padding:12px 14px; border-radius:8px; margin-bottom:8px;'>
<span style='color:#ca8a04; font-weight:bold; font-size:0.98rem;'>🟡 1단계: 단기 눌림목 / 20일선 반등 타점 — 권장: 적립금 1.5배수 + 예비 자금 10% 분할 진입</span><br>
• <b>경로 A (표준 눌림목)</b>: <b>고점 대비 하락률 {th['mdd1']}% 이하(또는 회복률 {max(65, th['rec_th']-10)}%↑)</b> 이면서 (<b>RSI ≤ 42</b> 또는 <b>20일선 -2.5% 이하 눌림</b> 또는 <b>공포지수 20 이상 동반</b>)<br>
• <b>경로 B (단기 급락 과매도)</b>: 고점 대비 하락률이 <b>{th['mdd1'] * 0.7:.1f}% 이하</b>로 시작되었으나 단기 급락으로 <b>RSI가 {'34' if is_inverse else '36'} 이하</b>까지 빠르게 떨어진 초기 타점<br>
• <b>경로 C (20일선 재돌파 반등)</b>: 단기 과매도를 거친 뒤 주가가 <b>20일 이동평균선을 상향 돌파</b>한 반등 변곡점
</div>
<div style='background-color:#f1f5f9; padding:12px 14px; border-radius:8px; margin-bottom:12px;'>
<span style='color:#64748b; font-weight:bold; font-size:0.98rem;'>💤 0단계: 관망 / 정기 적립식 유지 구간 — 권장: 기본 적립금(1.0배수)만 유지</span><br>
• 위 1~3단계 변곡점 조건에 해당하지 않는 평시 상승·횡보 구간이거나, 장기 하락 추세(역배열) 중 아직 바닥 신호가 나오지 않은 구간입니다.
</div>
<div style='background-color:#eff6ff; padding:10px 14px; border-radius:8px; border-left:4px solid #3b82f6; font-size:0.88rem; color:#1e3a8a;'>
💡 <b>인버스(Short) 및 레버리지(2x/3x) 상품 투자 시 필수 유의사항</b><br>
• <b>인버스/곱버스</b>는 증시의 장기 우상향 속성과 일일 리밸런싱으로 인한 <b>음(-)의 복리 효과(변동성 끌림)</b> 때문에 장기 보유 시 원금이 지속적으로 녹아내립니다. 따라서 본 타이밍 신호는 장기 적립식이 아닌 <b>증시 과열 시점의 단기 포트폴리오 헤지(방어) 또는 짧은 스윙 타점</b>으로만 활용하셔야 합니다.<br>
• <b>레버리지 ETF(TQQQ, SOXL, KODEX 레버리지 등)</b> 역시 횡보·하락장에서 변동성 끌림이 크므로, 평시(0단계) 무리한 거치식 진입보다 <b>2~3단계 조정 변곡점에서 분할 매수</b>할 때 수익률이 극대화됩니다.
</div>
</div>""", unsafe_allow_html=True)

def render_c_indicator_section():
    st.markdown("### 🧭 시장 고·저평가 (CI 지수)")

    preset_map = {
        "🇺🇸 나스닥 100": "^NDX",
        "🇺🇸 나스닥 종합": "^IXIC",
        "🇺🇸 S&P 500": "^GSPC",
        "🇺🇸 다우존스": "^DJI",
        "🇰🇷 코스피": "^KS11",
        "🇰🇷 코스닥": "^KQ11",
        "✍️ 직접 입력": "CUSTOM",
    }
    lookback_map = {
        "최근 30년 (권장)": 30,
        "최근 20년": 20,
        "최근 40년": 40,
        "전체 기간": None,
    }

    if st.session_state.get("c_ind_preset") not in preset_map:
        st.session_state["c_ind_preset"] = "🇺🇸 나스닥 100"
    cur_lb = str(st.session_state.get("c_ind_lookback", ""))
    if cur_lb not in lookback_map:
        for k in lookback_map:
            if cur_lb.startswith(k[:5]):
                st.session_state["c_ind_lookback"] = k
                break
        else:
            st.session_state["c_ind_lookback"] = "최근 30년 (권장)"

    is_custom_preset = (st.session_state.get("c_ind_preset") == "✍️ 직접 입력")
    if is_custom_preset:
        c1, c2, c3 = st.columns([1.3, 1.3, 1.6])
    else:
        c1, c3 = st.columns([1.4, 1.8])
        c2 = None

    with c1:
        selected_preset = st.selectbox(
            "대표 지수 선택",
            list(preset_map.keys()),
            key="c_ind_preset"
        )
    if preset_map[selected_preset] == "CUSTOM":
        if c2 is not None:
            with c2:
                ticker = st.text_input("지수 또는 종목 직접 입력", value=st.session_state.get("c_ind_ticker", "나스닥"), key="c_ind_ticker")
        else:
            ticker = st.text_input("지수 또는 종목 직접 입력", value=st.session_state.get("c_ind_ticker", "나스닥"), key="c_ind_ticker")
    else:
        ticker = preset_map[selected_preset]

    with c3:
        selected_lb_label = st.selectbox(
            "장기 추세선 산출 기준 기간",
            list(lookback_map.keys()),
            key="c_ind_lookback",
            help="S&P 500(1928년~)처럼 100년치 데이터를 그대로 쓰면 대공황·세계대전 구간 때문에 현대 추세선이 왜곡될 수 있어 '최근 30년' 또는 '최근 20년'을 권장합니다."
        )
        lookback_years = lookback_map[selected_lb_label]

    if ticker.strip():
        with st.spinner("지표를 계산하고 통계를 불러오는 중입니다..."):
            res = calculate_c_indicator(ticker, lookback_years=lookback_years)
            
        if "error" in res:
            st.error(res["error"])
        else:
            display_name = res["display_name"]
            norm_ticker = res["norm_ticker"]
            
            # 개별 종목이나 단기 상장 ETF 입력 시 한 줄 안내
            years_approx = res["t"] / 252.0
            if not norm_ticker.startswith("^"):
                st.caption(f"💡 '{display_name}' 안내: CI 지수는 장기 우상향하는 시장 대표 지수(나스닥 100, S&P 500, 코스피 등)에 최적화된 지표입니다.")

            df_plot = calculate_c_indicator_history(norm_ticker, res["S0"], res["mu"], res["sigma"], res["start_date"])
            years_int = max(1, int(round(years_approx)))
            period_desc = f"최근 {lookback_years}년 기준 (실제 {res['start_date']} ~ 현재, 약 {years_int}년)" if lookback_years else f"전체 집계 기간 ({res['start_date']} ~ 현재, 약 {years_int}년)"
            
            ci_v = float(res["ci_val"])
            ci_pos_pct = max(2.0, min(98.0, ci_v))
            wait_y = res.get('wait_years', 0)
            wait_text = f"약 {wait_y:.1f}년 소요" if wait_y > 0 else "저평가 (대기 불필요)"

            if ci_v <= 25:
                s_ratio, c_ratio, action_txt = 20, 80, "적극적 이익 실현 및 현금 확보 (리스크 관리)"
            elif ci_v <= 37.5:
                s_ratio, c_ratio, action_txt = 30, 70, "주식 비중 축소 및 보수적 대응"
            elif ci_v <= 45:
                s_ratio, c_ratio, action_txt = 40, 60, "신규 거치식 매수 자제, 정기 적립식만 관망 유지"
            elif ci_v <= 55:
                s_ratio, c_ratio, action_txt = 50, 50, "중립 (정기적인 적립식 매수 유지)"
            elif ci_v <= 62.5:
                s_ratio, c_ratio, action_txt = 65, 35, "점진적인 주식 비중 확대"
            elif ci_v <= 75:
                s_ratio, c_ratio, action_txt = 85, 15, "적극적인 분할 매수 (저점 매수 기회)"
            else:
                s_ratio, c_ratio, action_txt = 100, 0, "강력 매수 (공포 장세에서의 과감한 진입)"

            # 상단 통합 종합 계기판 카드 (점수 + 온도계 바 + 현재/적정지수/대기기간 + 권장 주식:현금 비중을 한 박스로 통합)
            st.markdown(f"""
            <div style='background:#ffffff; border:1px solid #cbd5e1; border-radius:12px; padding:16px 20px; margin-top:6px; margin-bottom:14px; box-shadow:0 2px 6px rgba(0,0,0,0.04);'>
                <div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;'>
                    <span style='font-size:1.08rem; font-weight:800; color:#0f172a;'>🌡️ {display_name} CI 진단: <span style='color:{res['color']}; font-size:1.25rem;'>{ci_v:.1f}점 ({res['status']})</span></span>
                    <span style='font-size:0.84rem; color:#334155; background:#f8fafc; padding:4px 10px; border-radius:6px; border:1px solid #e2e8f0;'>
                        현재 지수 <b>{res['current_price']:,.2f}</b> &nbsp;·&nbsp; 중앙 적정 지수 <b>{res['median_price']:,.2f}</b> &nbsp;·&nbsp; 추세 회귀 대기 <b>{wait_text}</b>
                    </span>
                </div>
                <div style='position:relative; height:24px; border-radius:12px; background:linear-gradient(90deg, #ef4444 0%, #f97316 25%, #eab308 42%, #22c55e 50%, #38bdf8 65%, #2563eb 80%, #1d4ed8 100%); box-shadow:inset 0 2px 4px rgba(0,0,0,0.15);'>
                    <div style='position:absolute; left:{ci_pos_pct:.1f}%; top:-5px; transform:translateX(-50%); background:#0f172a; color:#ffffff; font-size:0.75rem; font-weight:800; padding:3px 9px; border-radius:999px; border:2px solid #ffffff; box-shadow:0 2px 6px rgba(0,0,0,0.3); white-space:nowrap;'>
                        📍 현재 {ci_v:.1f}점
                    </div>
                </div>
                <div style='display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px; font-size:0.75rem; color:#475569; font-weight:600; margin-top:7px; margin-bottom:12px;'>
                    <span style='color:#dc2626;'>🔴 0~25점: 초고위험 과열</span>
                    <span style='color:#ea580c;'>🟠 25~45점: 고평가</span>
                    <span style='color:#16a34a;'>🟢 45~55점: 적정(50점)</span>
                    <span style='color:#0284c7;'>🩵 55~75점: 저평가</span>
                    <span style='color:#1d4ed8;'>🔵 75~100점: 초저평가(강력매수)</span>
                </div>
                <div style='display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px; padding-top:10px; border-top:1px dashed #e2e8f0;'>
                    <div style='font-size:0.88rem; color:#1e293b;'><b>💡 권장 비중 & 전략:</b> {action_txt}</div>
                    <div style='display:flex; width:260px; max-width:100%; height:22px; border-radius:6px; overflow:hidden; font-size:0.76rem; font-weight:700;'>
                        <div style='width:{s_ratio}%; background:#3b82f6; color:white; display:flex; align-items:center; justify-content:center; white-space:nowrap;'>📈 주식 {s_ratio}%</div>
                        <div style='width:{c_ratio}%; background:#10b981; color:white; display:flex; align-items:center; justify-content:center; white-space:nowrap;'>💵 현금 {c_ratio}%</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            ci_mode_options = ["📊 0~100점 수평 계기판 차트", "📈 로그 추세선 밴드 차트"]
            cur_ci_m = str(st.session_state.get("ci_chart_mode", ""))
            if cur_ci_m not in ci_mode_options:
                st.session_state["ci_chart_mode"] = ci_mode_options[1] if cur_ci_m.startswith("📈") else ci_mode_options[0]

            hdr_col1, hdr_col2 = st.columns([1.4, 1.6])
            with hdr_col1:
                st.markdown(
                    f"<div style='font-size:1.12rem; font-weight:800; color:#0f172a; line-height:1.3;'>{html.escape(display_name)} CI 지수 추이 "
                    f"<span style='font-size:0.78rem; font-weight:600; color:#64748b;'>({res['start_date']} ~ 현재 · {years_int}년 기준)</span></div>",
                    unsafe_allow_html=True,
                )
            with hdr_col2:
                chart_mode = st.radio(
                    "차트 보기 방식",
                    ci_mode_options,
                    horizontal=True,
                    key="ci_chart_mode",
                    on_change=sync_settings,
                    label_visibility="collapsed"
                )

            max_period_label = f"{years_int}년" if (lookback_years is not None and years_int > 10) else f"전체({years_int}년)"
            ci_period_options = [p for p, y in [("1년", 1), ("3년", 3), ("5년", 5), ("10년", 10)] if y < years_int]
            ci_period_options.append(max_period_label)
            if st.session_state.get("ci_view_period") not in ci_period_options:
                st.session_state["ci_view_period"] = max_period_label

            ci_view_period = st.radio(
                "차트 조회 기간",
                ci_period_options,
                horizontal=True,
                key="ci_view_period",
            )

            fig_ci = go.Figure()
            ci_footer_html = ""
            if not df_plot.empty:
                # 장기 기준 기간으로 계산된 CI 수치는 유지하고, 차트 표시 구간만 깔끔하게 필터링 (양쪽 축 자동 맞춤)
                last_dt = pd.to_datetime(df_plot["Date"].iloc[-1])
                period_year_map = {"1년": 1, "3년": 3, "5년": 5, "10년": 10}
                if ci_view_period in period_year_map:
                    cutoff_dt = last_dt - pd.DateOffset(years=period_year_map[ci_view_period])
                    df_view = df_plot[pd.to_datetime(df_plot["Date"]) >= cutoff_dt].copy()
                    if df_view.empty:
                        df_view = df_plot.copy()
                else:
                    df_view = df_plot.copy()

                last_dt_disp = df_view["Date"].iloc[-1]
                last_price = float(df_view["Price"].iloc[-1])
                last_ci = float(df_view["CI_Percentile"].iloc[-1])

                if chart_mode.startswith("📊"):
                    # [A안] 0~100점 수평 계기판 차트 — B안(CI 강조 + 연한 그림자 실루엣) 확정 적용
                    st.markdown(
                        f"""
                        <div style='display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:4px 10px; margin:4px 0 4px 2px;'>
                            <span style='font-size:0.78rem; font-weight:700; color:#334155;'>◀ 좌측: CI 점수 (0~100 · 높을수록 저평가)</span>
                            <span style='font-size:0.78rem; font-weight:700; color:{res["color"]}; background:#f8fafc; border:1px solid #e2e8f0; padding:2px 8px; border-radius:999px;'>📍 현재 {last_ci:.1f}점 ({res["status"]})</span>
                            <span style='font-size:0.78rem; font-weight:600; color:#64748b;'>우측: 실제 지수 ({'선형' if ci_view_period in ['1년', '3년'] else 'Log'}) ▶</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    fig_ci.add_hrect(y0=75, y1=100, fillcolor="rgba(37, 99, 235, 0.20)", line_width=0)
                    fig_ci.add_hrect(y0=55, y1=75, fillcolor="rgba(56, 189, 248, 0.13)", line_width=0)
                    fig_ci.add_hrect(y0=45, y1=55, fillcolor="rgba(34, 197, 94, 0.16)", line_width=0)
                    fig_ci.add_hrect(y0=25, y1=45, fillcolor="rgba(249, 115, 22, 0.13)", line_width=0)
                    fig_ci.add_hrect(y0=0, y1=25, fillcolor="rgba(239, 68, 68, 0.20)", line_width=0)

                    # 기준선 (75점, 50점 중앙선, 25점)
                    fig_ci.add_hline(y=75, line_dash="dot", line_color="rgba(37, 99, 235, 0.50)", line_width=1)
                    fig_ci.add_hline(y=50, line_dash="dash", line_color="rgba(5, 150, 105, 0.75)", line_width=1.5)
                    fig_ci.add_hline(y=25, line_dash="dot", line_color="rgba(220, 38, 38, 0.50)", line_width=1)

                    # 장기(10년 이상)에서는 5일 이동평균으로 뭉침(먹물 현상) 완화 (마지막 현재값은 정확히 유지)
                    use_smooth = ci_view_period not in ["1년", "3년", "5년"]
                    if use_smooth and len(df_view) >= 10:
                        ci_y_series = df_view["CI_Percentile"].rolling(5, min_periods=1).mean().copy()
                        ci_y_series.iloc[-1] = last_ci
                        price_y_series = df_view["Price"].rolling(5, min_periods=1).mean().copy()
                        price_y_series.iloc[-1] = last_price
                    else:
                        ci_y_series = df_view["CI_Percentile"]
                        price_y_series = df_view["Price"]

                    # 보조 Y축(우측): 실제 지수 흐름 (B안 — 은은한 그림자 실루엣)
                    fig_ci.add_trace(go.Scatter(
                        x=df_view["Date"], y=price_y_series,
                        mode="lines", name="실제 지수 (우측)",
                        fill="tozeroy", fillcolor="rgba(15, 23, 42, 0.06)",
                        line=dict(color="rgba(100, 116, 139, 0.22)", width=1.0),
                        yaxis="y2",
                        hovertemplate="실제 지수: %{y:,.2f}<extra></extra>"
                    ))

                    # 배경 파스텔 색과 CI 선을 깔끔하게 분리하는 얇은 흰색 후광(halo)
                    fig_ci.add_trace(go.Scatter(
                        x=df_view["Date"], y=ci_y_series,
                        mode="lines", showlegend=False, hoverinfo="skip",
                        line=dict(color="rgba(255, 255, 255, 0.65)", width=3.7),
                    ))

                    # 주 Y축(좌측): CI 지수 (0~100점)
                    fig_ci.add_trace(go.Scatter(
                        x=df_view["Date"], y=ci_y_series,
                        mode="lines", name="CI 지수 (좌측)",
                        line=dict(color="#1e293b", width=1.9),
                        customdata=df_view["Price"],
                        hovertemplate="<b>CI 지수: %{y:.1f}점</b> (높을수록 저평가)<br>당시 지수: %{customdata:,.2f}<extra></extra>"
                    ))

                    # 현재 위치 강조 마커
                    fig_ci.add_trace(go.Scatter(
                        x=[last_dt_disp], y=[last_ci],
                        mode="markers",
                        name=f"현재 ({last_ci:.1f}점)",
                        marker=dict(size=11, color=res["color"], line=dict(width=2.5, color="#ffffff"), symbol="circle"),
                        hovertemplate=f"<b>현재 CI 지수: {last_ci:.1f}점 ({res['status']})</b><br>현재 지수: {last_price:,.2f}<extra></extra>"
                    ))

                    p_min = float(df_view["Price"].min())
                    p_max = float(df_view["Price"].max())
                    use_linear_y2 = ci_view_period in ["1년", "3년"]
                    if use_linear_y2:
                        y2_pad = (p_max - p_min) * 0.08 if p_max > p_min else max(p_max * 0.05, 1.0)
                        y2_lo, y2_hi = max(0.0, p_min - y2_pad), p_max + y2_pad
                        y2_tv, y2_tt = _build_korean_ticks(y2_lo, y2_hi, is_log=False, n_ticks=5)
                        y2_cfg = dict(
                            overlaying="y", side="right", type="linear",
                            range=[y2_lo, y2_hi],
                            showgrid=False,
                            tickfont=dict(size=10, color="#94a3b8"), color="#94a3b8"
                        )
                        if y2_tv and y2_tt:
                            y2_cfg.update(tickmode="array", tickvals=y2_tv, ticktext=y2_tt)
                    else:
                        import math
                        y2_lo, y2_hi = max(p_min * 0.92, 1e-6), max(p_max * 1.08, 1e-5)
                        y2_tv, y2_tt = _build_korean_ticks(y2_lo, y2_hi, is_log=True, n_ticks=5)
                        y2_cfg = dict(
                            overlaying="y", side="right", type="log",
                            range=[math.log10(y2_lo), math.log10(y2_hi)],
                            showgrid=False,
                            tickfont=dict(size=10, color="#94a3b8"), color="#94a3b8"
                        )
                        if y2_tv and y2_tt:
                            y2_cfg.update(tickmode="array", tickvals=y2_tv, ticktext=y2_tt)

                    fig_ci.update_layout(
                        height=420,
                        margin=dict(l=4, r=4, t=12, b=44),
                        yaxis=dict(
                            range=[0, 100],
                            tickvals=[0, 25, 50, 75, 100],
                            ticktext=["0", "25", "50", "75", "100"],
                            tickfont=dict(size=11, color="#475569"),
                            fixedrange=True
                        ),
                        yaxis2=y2_cfg,
                        xaxis=dict(
                            hoverformat="%Y-%m-%d",
                            tickangle=0,
                            tickfont=dict(size=10, color="#64748b"),
                            tickformatstops=[
                                dict(dtickrange=[None, "M1"], value="%y.%m.%d"),
                                dict(dtickrange=["M1", "M12"], value="%y.%m"),
                                dict(dtickrange=["M12", None], value="%Y"),
                            ],
                            type="date"
                        ),
                        template="plotly_white",
                        showlegend=True,
                        legend=dict(orientation="h", yanchor="top", y=-0.12, xanchor="center", x=0.5, font=dict(size=11)),
                        hovermode="x unified"
                    )

                    ci_footer_html = """
                    <div style='display:flex; flex-wrap:wrap; gap:6px; margin:2px 0 12px 0; font-size:0.78rem; font-weight:600;'>
                        <span style='background:#eff6ff; color:#1d4ed8; padding:3px 8px; border-radius:6px;'>🔵 75~100점: 초저평가 (강력 매수)</span>
                        <span style='background:#f0f9ff; color:#0369a1; padding:3px 8px; border-radius:6px;'>🩵 55~75점: 저평가 (분할 매수)</span>
                        <span style='background:#f0fdf4; color:#15803d; padding:3px 8px; border-radius:6px;'>🟢 45~55점: 적정 가치 (중앙 50점)</span>
                        <span style='background:#fff7ed; color:#c2410c; padding:3px 8px; border-radius:6px;'>🟠 25~45점: 고평가 (비중 관리)</span>
                        <span style='background:#fef2f2; color:#b91c1c; padding:3px 8px; border-radius:6px;'>🔴 0~25점: 초고위험 과열 (현금 확보)</span>
                    </div>
                    """
                else:
                    # [기존 로그 가격 밴드 차트] — 선택한 기간에 맞춰 Y축도 자동 스케일링
                    st.markdown(
                        f"""
                        <div style='display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:4px 10px; margin:4px 0 4px 2px;'>
                            <span style='font-size:0.78rem; font-weight:700; color:#334155;'>◀ 좌측: 실제 지수 (Log Scale)</span>
                            <span style='font-size:0.78rem; font-weight:700; color:{res["color"]}; background:#f8fafc; border:1px solid #e2e8f0; padding:2px 8px; border-radius:999px;'>📍 현재 {last_ci:.1f}점 ({res["status"]})</span>
                            <span style='font-size:0.78rem; font-weight:600; color:#64748b;'>우측: CI 점수 밴드 ▶</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    colors = {
                        "75_100": {"fill": "rgba(33, 150, 243, 0.35)", "line": "rgba(33, 150, 243, 0.70)"},
                        "625_75": {"fill": "rgba(33, 150, 243, 0.20)", "line": "rgba(33, 150, 243, 0.50)"},
                        "55_625": {"fill": "rgba(33, 150, 243, 0.08)", "line": "rgba(33, 150, 243, 0.30)"},
                        "45_55":  {"fill": "rgba(76, 175, 80, 0.15)",  "line": "rgba(76, 175, 80, 0.40)"},
                        "375_45": {"fill": "rgba(244, 67, 54, 0.08)", "line": "rgba(244, 67, 54, 0.30)"},
                        "25_375": {"fill": "rgba(244, 67, 54, 0.20)", "line": "rgba(244, 67, 54, 0.50)"},
                        "0_25":   {"fill": "rgba(244, 67, 54, 0.35)", "line": "rgba(244, 67, 54, 0.70)"}
                    }
                    
                    fig_ci.add_trace(go.Scatter(x=df_view["Date"], y=df_view["Band_01"], mode="lines", line=dict(width=1, color=colors["75_100"]["line"]), showlegend=False, hoverinfo="skip"))
                    fig_ci.add_trace(go.Scatter(x=df_view["Date"], y=df_view["Band_25"], mode="lines", fill="tonexty", fillcolor=colors["75_100"]["fill"], line=dict(width=1, color=colors["75_100"]["line"]), name="75~100점 (초저평가)", hoverinfo="skip"))
                    fig_ci.add_trace(go.Scatter(x=df_view["Date"], y=df_view["Band_375"], mode="lines", fill="tonexty", fillcolor=colors["625_75"]["fill"], line=dict(width=1, color=colors["625_75"]["line"]), name="62.5~75점 (저평가)", hoverinfo="skip"))
                    fig_ci.add_trace(go.Scatter(x=df_view["Date"], y=df_view["Band_45"], mode="lines", fill="tonexty", fillcolor=colors["55_625"]["fill"], line=dict(width=1, color=colors["55_625"]["line"]), name="55~62.5점 (약간 저평가)", hoverinfo="skip"))
                    fig_ci.add_trace(go.Scatter(x=df_view["Date"], y=df_view["Band_55"], mode="lines", fill="tonexty", fillcolor=colors["45_55"]["fill"], line=dict(width=1, color=colors["45_55"]["line"]), name="45~55점 (적정범위)", hoverinfo="skip"))
                    fig_ci.add_trace(go.Scatter(x=df_view["Date"], y=df_view["Band_625"], mode="lines", fill="tonexty", fillcolor=colors["375_45"]["fill"], line=dict(width=1, color=colors["375_45"]["line"]), name="37.5~45점 (약간 고평가)", hoverinfo="skip"))
                    fig_ci.add_trace(go.Scatter(x=df_view["Date"], y=df_view["Band_75"], mode="lines", fill="tonexty", fillcolor=colors["25_375"]["fill"], line=dict(width=1, color=colors["25_375"]["line"]), name="25~37.5점 (고평가)", hoverinfo="skip"))
                    fig_ci.add_trace(go.Scatter(x=df_view["Date"], y=df_view["Band_99"], mode="lines", fill="tonexty", fillcolor=colors["0_25"]["fill"], line=dict(width=1, color=colors["0_25"]["line"]), name="0~25점 (초고위험)", hoverinfo="skip"))
                    
                    fig_ci.add_trace(go.Scatter(x=df_view["Date"], y=df_view["Median"], mode="lines", line=dict(color="#059669", width=1.8, dash="dash"), name="장기 중앙 추세선", hoverinfo="skip"))
                    fig_ci.add_trace(go.Scatter(x=df_view["Date"], y=df_view["Price"], mode="lines", line=dict(color="#1e3a8a", width=2.0), name="실제 지수/주가", customdata=df_view["CI_Percentile"], hovertemplate="지수: %{y:,.2f}<br>CI 지수: %{customdata:.1f}점<extra></extra>"))
                    fig_ci.add_trace(go.Scatter(
                        x=[last_dt_disp], y=[last_price],
                        mode="markers",
                        name=f"현재 ({last_ci:.1f}점)",
                        marker=dict(size=11, color=res["color"], line=dict(width=2, color="#ffffff")),
                        hovertemplate=f"현재 지수: {last_price:,.2f}<br>CI 지수: {last_ci:.1f}점<extra></extra>"
                    ))

                    import math
                    bands = [
                        (math.log10(df_view["Band_99"].iloc[-1]), "0"),
                        (math.log10(df_view["Band_75"].iloc[-1]), "25"),
                        (math.log10(df_view["Band_55"].iloc[-1]), "45"),
                        (math.log10(df_view["Band_45"].iloc[-1]), "55"),
                        (math.log10(df_view["Band_25"].iloc[-1]), "75"),
                        (math.log10(df_view["Band_01"].iloc[-1]), "100")
                    ]
                    for y_val, text in bands:
                        fig_ci.add_annotation(
                            x=1.01, y=y_val, xref="paper", yref="y", text=text,
                            xanchor="left", yanchor="middle", showarrow=False, 
                            font=dict(size=10, color="#64748b")
                        )

                    y_log_min = max(min(float(df_view["Band_01"].min()), float(df_view["Price"].min())) * 0.92, 1e-6)
                    y_log_max = max(max(float(df_view["Band_99"].max()), float(df_view["Price"].max())) * 1.08, 1e-5)
                    yl_tv, yl_tt = _build_korean_ticks(y_log_min, y_log_max, is_log=True, n_ticks=5)
                    y_band_cfg = dict(
                        type="log",
                        range=[math.log10(y_log_min), math.log10(y_log_max)],
                        tickfont=dict(size=10, color="#475569")
                    )
                    if yl_tv and yl_tt:
                        y_band_cfg.update(tickmode="array", tickvals=yl_tv, ticktext=yl_tt)
                    fig_ci.update_layout(
                        height=460, margin=dict(l=4, r=28, t=12, b=50),
                        yaxis=y_band_cfg,
                        xaxis=dict(
                            hoverformat="%Y-%m-%d",
                            tickangle=0,
                            tickfont=dict(size=10, color="#64748b"),
                            tickformatstops=[
                                dict(dtickrange=[None, "M1"], value="%y.%m.%d"),
                                dict(dtickrange=["M1", "M12"], value="%y.%m"),
                                dict(dtickrange=["M12", None], value="%Y"),
                            ],
                            type="date"
                        ),
                        template="plotly_white",
                        showlegend=True,
                        legend=dict(
                            orientation="h",
                            yanchor="top",
                            y=-0.12,
                            xanchor="center",
                            x=0.5,
                            font=dict(size=11),
                            traceorder="reversed"
                        ),
                        hovermode="x unified"
                    )
            render_plotly_chart(fig_ci)
            if ci_footer_html:
                st.markdown(ci_footer_html, unsafe_allow_html=True)

            with st.expander("🌱 초보자를 위한 CI 지수 & 용어 쉬운 설명 보기", expanded=False):
                st.markdown("""
                <div style='line-height: 1.75; font-size: 0.92rem; color: #334155;'>
                    • <b>CI 지수란 무엇인가요? (0 ~ 100)</b><br>
                      주가지수(나스닥, S&P 500, 코스피 등)는 장기적으로 경제 성장과 물가 상승에 맞춰 우상향하는 성질이 있습니다. 이 장기 평균 성장선(<b>초록색 점선: 장기 중앙 추세선</b>)을 기준으로, 현재 지수가 얼마나 비싼지(과열) 혹은 싼지(바닥)를 0~100 사이의 확률 점수로 나타낸 것입니다.<br>
                    • <b>숫자가 낮을수록 (0 ~ 37.5, 붉은색 밴드):</b> 장기 추세선보다 너무 높이 올라간 <b>고평가·과열 구간</b>입니다. 목돈(거치식) 투입을 자제하고 현금 비중을 늘리는 것이 유리합니다.<br>
                    • <b>숫자가 50 부근일 때 (45 ~ 55, 초록색 밴드):</b> 역사적 평균 성장 속도에 딱 맞는 <b>적정 구간</b>입니다. 평소대로 정기 적립식 투자를 이어갑니다.<br>
                    • <b>숫자가 높을수록 (62.5 ~ 100, 파란색 밴드):</b> 장기 추세선보다 과도하게 떨어진 <b>저평가·바닥 구간</b>입니다. 모아둔 현금으로 주식 비중을 적극 늘리기 좋은 시기입니다.<br>
                    • <b>추세 회귀 대기 기간이란?</b> 만약 지금 고평가된 상태에서 지수가 오른 뒤 제자리걸음을 한다면, 장기 평균 추세선이 현재 지수까지 따라올라오는 데 몇 년이 걸리는지를 뜻합니다.
                </div>
                """, unsafe_allow_html=True)


# -----------------------------
# 메인 앱
# -----------------------------

def main():
    st.set_page_config(
        page_title="주식 분석 & 포트폴리오 대시보드",
        layout="wide",
    )

    if "settings_loaded" not in st.session_state:
        _settings = load_settings()
        for k, v in _settings.items():
            if k in ["cmp_end", "sim_end"]:
                continue
            elif k in ["cmp_start", "sim_start"]:
                try:
                    st.session_state[k] = dt.date.fromisoformat(v)
                except:
                    pass
            else:
                st.session_state[k] = v
        st.session_state["cmp_end"] = dt.date.today()
        st.session_state["sim_end"] = dt.date.today()
        st.session_state.settings_loaded = True

    st.markdown(TAX_BADGE_CSS, unsafe_allow_html=True)

    st.markdown(
        "<div style='font-size:clamp(1.32rem, 2.4vw, 1.75rem); font-weight:800; color:#0f172a; "
        "letter-spacing:-0.02em; margin:0 0 6px 0; line-height:1.25;'>📊 내 주식 대시보드</div>",
        unsafe_allow_html=True,
    )

    tab_mkt, tab_pf, tab_mdd, tab_sim, tab_timing, tab_ci = st.tabs([
        "📈 주요 시장 지표",
        "💰 내 포트폴리오",
        "📉 하락률(MDD) · 목표 매수가",
        "⏳ 수익률 · 투자 백테스팅",
        "🎯 매수 타이밍 포착",
        "🧭 시장 고·저평가 (CI 지수)"
    ])

    with tab_mkt:
        render_market_dashboard()

    with tab_pf:
        render_portfolio_section()

    with tab_mdd:
        render_mdd_section()

    with tab_sim:
        render_simulation_section()

    with tab_timing:
        render_timing_section()

    with tab_ci:
        render_c_indicator_section()
    
    # 숫자 입력창(st.number_input) 3자리 초과 시 천 단위 콤마(,) 실시간 표시 스크립트 (무한 루프 방지)
    st.components.v1.html(
        """
        <script>
        (function() {
            const win = window.parent;
            const doc = win.document;
            if (win.__stCommaObserver) {
                try { win.__stCommaObserver.disconnect(); } catch (e) {}
                win.__stCommaObserver = null;
            }
            function formatWithCommas(valStr) {
                if (valStr === '' || valStr === null || valStr === undefined) return '';
                const parts = String(valStr).trim().split('.');
                const intPart = parts[0];
                const decPart = parts.length > 1 ? '.' + parts[1] : '';
                const sign = intPart.startsWith('-') ? '-' : '';
                const digits = intPart.replace(/[^0-9]/g, '');
                if (!digits) return valStr;
                return sign + digits.replace(/\\B(?=(\\d{3})+(?!\\d))/g, ',') + decPart;
            }
            function syncInputOverlay(input) {
                if (!input || !input.parentElement) return;
                let overlay = input.parentElement.querySelector('.st-comma-overlay');
                if (!overlay) {
                    overlay = doc.createElement('span');
                    overlay.className = 'st-comma-overlay';
                    input.insertAdjacentElement('afterend', overlay);
                }
                const formatted = formatWithCommas(input.value);
                if (overlay.textContent !== formatted) {
                    overlay.textContent = formatted;
                }
                const isFocused = (doc.activeElement === input);
                if (formatted && formatted.includes(',') && !isFocused) {
                    if (!input.classList.contains('st-comma-active')) {
                        input.classList.add('st-comma-active');
                    }
                    if (overlay.style.display !== 'block') {
                        overlay.style.display = 'block';
                    }
                } else {
                    if (input.classList.contains('st-comma-active')) {
                        input.classList.remove('st-comma-active');
                    }
                    if (overlay.style.display !== 'none') {
                        overlay.style.display = 'none';
                    }
                }
            }
            function attachAll() {
                const inputs = doc.querySelectorAll('div[data-testid="stNumberInput"] input');
                inputs.forEach(input => {
                    if (!input.dataset.commaBound) {
                        input.dataset.commaBound = '1';
                        input.addEventListener('input', () => syncInputOverlay(input));
                        input.addEventListener('change', () => syncInputOverlay(input));
                        input.addEventListener('focus', () => syncInputOverlay(input));
                        input.addEventListener('blur', () => syncInputOverlay(input));
                    }
                    syncInputOverlay(input);
                });
            }
            attachAll();
            if (win.__stCommaInterval) {
                win.clearInterval(win.__stCommaInterval);
            }
            win.__stCommaInterval = win.setInterval(attachAll, 300);
        })();
        </script>
        """,
        height=0,
    )

    sync_settings()


if __name__ == "__main__":
    main()