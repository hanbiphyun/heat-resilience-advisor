import json
import math
import os
import re
from pathlib import Path
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

# =========================================================
# 1. 페이지 설정 및 부드러운 에어비앤비 톤 CSS
# =========================================================
st.set_page_config(
    page_title="HeatResilience Advisor · 여름철 숙소 폭염 대응 가이드",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Segoe UI", Roboto, sans-serif;
        color: #2B2B2B;
        font-size: 16px;
    }

    .stApp {
        background-color: #F7F6F4;
    }

    .block-container,
    div[data-testid="stMainBlockContainer"] {
        max-width: 1120px !important;
        padding-left: 2.2rem !important;
        padding-right: 2.2rem !important;
        padding-top: 2rem !important;
        margin: 0 auto !important;
    }

    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #EAE5E0;
    }
    section[data-testid="stSidebar"] div.stButton > button {
        width: 100%;
        text-align: left !important;
        justify-content: flex-start !important;
        font-size: 1.06rem !important;
        font-weight: 600 !important;
        padding: 0.82rem 1rem !important;
        border-radius: 12px !important;
        margin-bottom: 8px !important;
        border: 1px solid #E8E3DD !important;
        background-color: #FAF9F7 !important;
        color: #3A3632 !important;
        transition: all 0.18s ease;
    }
    section[data-testid="stSidebar"] div.stButton > button:hover {
        border-color: #DF6A80 !important;
        background-color: #FFF5F7 !important;
        color: #B84359 !important;
    }
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {
        background-color: #FDF0F3 !important;
        border: 1.5px solid #DF6A80 !important;
        color: #B84359 !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 6px rgba(223, 106, 128, 0.12) !important;
    }

    .brand-header {
        background: #FFFFFF;
        border: 1px solid #EAE5E0;
        border-radius: 16px;
        padding: 18px 24px;
        margin-bottom: 18px;
        box-shadow: 0 2px 8px rgba(43, 43, 43, 0.03);
    }
    .brand-title {
        font-size: 1.38rem;
        font-weight: 700;
        color: #D95B72;
        letter-spacing: -0.02em;
        margin: 0;
    }
    .brand-sub {
        font-size: 0.93rem;
        color: #6E6A66;
        margin-top: 3px;
    }

    .soft-card {
        background: #FFFFFF;
        border: 1px solid #EAE5E0;
        border-radius: 16px;
        padding: 22px 24px;
        margin-bottom: 14px;
        box-shadow: 0 2px 10px rgba(43, 43, 43, 0.03);
    }

    /* 호스트 모드 좌우 50:50 카드 높이·끝선 통일 */
    div[data-testid="stHorizontalBlock"]:has(.host-card-marker-left) {
        align-items: stretch !important;
    }
    div[data-testid="stColumn"]:has(.host-card-marker-left),
    div[data-testid="column"]:has(.host-card-marker-left),
    div[data-testid="stColumn"]:has(.host-card-marker-right),
    div[data-testid="column"]:has(.host-card-marker-right) {
        display: flex !important;
        flex-direction: column !important;
    }
    div[data-testid="stColumn"]:has(.host-card-marker-left) div:has(.host-card-marker-left):not([data-testid="stElementContainer"]):not([data-testid="stMarkdown"]):not([data-testid="stMarkdownContainer"]):not(.element-container),
    div[data-testid="column"]:has(.host-card-marker-left) div:has(.host-card-marker-left):not([data-testid="stElementContainer"]):not([data-testid="stMarkdown"]):not([data-testid="stMarkdownContainer"]):not(.element-container),
    div[data-testid="stColumn"]:has(.host-card-marker-right) div:has(.host-card-marker-right):not([data-testid="stElementContainer"]):not([data-testid="stMarkdown"]):not([data-testid="stMarkdownContainer"]):not(.element-container),
    div[data-testid="column"]:has(.host-card-marker-right) div:has(.host-card-marker-right):not([data-testid="stElementContainer"]):not([data-testid="stMarkdown"]):not([data-testid="stMarkdownContainer"]):not(.element-container) {
        display: flex !important;
        flex-direction: column !important;
        flex: 1 1 auto !important;
        height: 100% !important;
    }
    div[data-testid="stColumn"]:has(.host-card-marker-left) [data-testid="stVerticalBlockBorderWrapper"]:has(.host-card-marker-left),
    div[data-testid="stColumn"]:has(.host-card-marker-left) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .host-card-marker-left) {
        background-color: #F7F5F2 !important;
        border: 1.5px solid #E2DCD5 !important;
        border-radius: 16px !important;
        padding: 18px 20px !important;
        box-shadow: 0 2px 10px rgba(43, 43, 43, 0.03) !important;
        flex: 1 1 auto !important;
        height: 100% !important;
        justify-content: space-between !important;
    }
    div[data-testid="stColumn"]:has(.host-card-marker-right) [data-testid="stVerticalBlockBorderWrapper"]:has(.host-card-marker-right),
    div[data-testid="stColumn"]:has(.host-card-marker-right) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .host-card-marker-right) {
        background-color: #FFF8F9 !important;
        border: 1.5px solid #F0C6CF !important;
        border-radius: 16px !important;
        padding: 18px 20px !important;
        box-shadow: 0 2px 10px rgba(217, 91, 114, 0.05) !important;
        flex: 1 1 auto !important;
        height: 100% !important;
        justify-content: space-between !important;
    }

    .tag-row-single {
        display: flex;
        flex-wrap: nowrap;
        align-items: center;
        gap: 6px;
        overflow-x: auto;
        scrollbar-width: none;
        margin: 8px 0 4px 0;
        padding-bottom: 2px;
    }
    .tag-row-single::-webkit-scrollbar {
        display: none;
    }
    .tag-pill-white {
        display: inline-flex;
        align-items: center;
        white-space: nowrap;
        flex-shrink: 0;
        background: #FFFFFF;
        color: #3E3A36;
        border: 1px solid #E4DED7;
        border-radius: 999px;
        padding: 4px 10px;
        font-size: 0.80rem;
        font-weight: 500;
    }
    .tag-pill-rose {
        display: inline-flex;
        align-items: center;
        white-space: nowrap;
        flex-shrink: 0;
        background: #FDF0F3;
        color: #B84359;
        border: 1px solid #F3CED6;
        border-radius: 999px;
        padding: 4px 10px;
        font-size: 0.80rem;
        font-weight: 600;
    }

    .score-pair {
        display: flex;
        gap: 8px;
        align-items: center;
        flex-shrink: 0;
    }
    .score-box-neutral {
        text-align: center;
        background: #FFFFFF;
        border: 1px solid #E2DCD5;
        border-radius: 12px;
        padding: 8px 12px;
        min-width: 92px;
    }
    .score-box-rose {
        text-align: center;
        background: #FDF1F3;
        border: 1px solid #F2C8D0;
        border-radius: 12px;
        padding: 8px 12px;
        min-width: 106px;
    }

    .alert-soft {
        background: #FFF7F5;
        border: 1px solid #F3D1C8;
        border-left: 4px solid #DF6B5B;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 18px;
    }

    .tag-soft {
        display: inline-block;
        background: #F4F2EF;
        color: #4A4642;
        border-radius: 999px;
        padding: 4px 10px;
        font-size: 0.83rem;
        font-weight: 500;
        margin-right: 5px;
        margin-bottom: 4px;
    }
    .tag-rose {
        display: inline-block;
        background: #FDF0F3;
        color: #B84359;
        border: 1px solid #F3CED6;
        border-radius: 999px;
        padding: 4px 10px;
        font-size: 0.83rem;
        font-weight: 600;
        margin-right: 5px;
        margin-bottom: 4px;
    }

    .sub-header-tint {
        background-color: #FDF0F3;
        border: 1px solid #F3CED6;
        color: #9E3348;
        font-size: 0.95rem;
        font-weight: 700;
        padding: 8px 14px;
        border-radius: 10px;
        margin-bottom: 10px;
    }

    .bookmark-box {
        background: linear-gradient(135deg, #FFF7F8 0%, #FDF0F3 100%);
        border: 1.5px solid #E89AA8;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 3px 10px rgba(217, 91, 114, 0.08);
    }
    .bookmark-inner-btn {
        display: block;
        width: 100%;
        text-align: center;
        background-color: #DF6A80;
        color: #FFFFFF !important;
        text-decoration: none !important;
        font-weight: 700;
        font-size: 0.94rem;
        padding: 10px 14px;
        border-radius: 10px;
        margin-top: 14px;
        box-shadow: 0 2px 6px rgba(223, 106, 128, 0.25);
        transition: background-color 0.18s ease;
    }
    .bookmark-inner-btn:hover {
        background-color: #C9556B;
        color: #FFFFFF !important;
    }

    .gift-box-wrap {
        background: linear-gradient(180deg, #FFF8F9 0%, #FFFFFF 100%);
        border: 1.5px dashed #E598A6;
        border-radius: 18px;
        padding: 18px 20px 14px 20px;
        text-align: center;
        margin: 10px 0 8px 0;
    }

    .review-card {
        background: #FFFFFF;
        border: 1px solid #ECE8E4;
        border-left: 3px solid #D5CFC9;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .review-card-pos {
        border-left-color: #68A691;
        background: #FCFDFC;
    }
    .review-card-neg {
        border-left-color: #DF6B5B;
        background: #FFFCFB;
    }
    .review-ko-box {
        background: #F6F3F0;
        border-radius: 8px;
        padding: 10px 13px;
        margin-top: 9px;
        font-size: 0.93rem;
        color: #2F2C29;
        line-height: 1.6;
    }

    .action-item-box {
        background: #FAF9F7;
        border: 1px solid #E8E3DD;
        border-left: 4px solid #DF6A80;
        border-radius: 12px;
        padding: 15px 18px;
        margin-bottom: 12px;
        line-height: 1.68;
        font-size: 0.97rem;
    }

    .full-review-table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 8px;
        background: #FFFFFF;
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #E6E0DA;
        font-size: 0.94rem;
    }
    .full-review-table th {
        background-color: #FDF0F3;
        color: #9E3348;
        font-weight: 700;
        text-align: left;
        padding: 11px 14px;
        border-bottom: 1px solid #EED5DC;
    }
    .full-review-table td {
        padding: 12px 14px;
        border-bottom: 1px solid #EFECE8;
        vertical-align: top;
        line-height: 1.6;
        color: #2B2B2B;
    }
    .full-review-table tr:last-child td {
        border-bottom: none;
    }
    .ko-sub-line {
        margin-top: 8px;
        padding: 8px 12px;
        background-color: #F7F5F2;
        border-radius: 8px;
        color: #3A3632;
        font-size: 0.92rem;
    }

    div[data-testid="stTabs"] button[data-baseweb="tab"] {
        font-size: 1.02rem !important;
        font-weight: 700 !important;
        padding: 12px 20px !important;
        border-radius: 10px 10px 0 0 !important;
        background-color: #F2EFEA !important;
        border: 1px solid #E5E0D8 !important;
        margin-right: 6px !important;
        color: #4A4642 !important;
    }
    div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #FFFFFF !important;
        border-top: 3px solid #DF6A80 !important;
        color: #B84359 !important;
    }

    .rq-summary-box {
        background: #FFFFFF;
        border: 1px solid #E8E3DD;
        border-left: 4px solid #DF6A80;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 14px;
    }

    div.stButton > button[kind="primary"] {
        background-color: #DF6A80;
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        font-size: 1rem;
        padding: 0.6rem 1.2rem;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #C9556B;
        color: #FFFFFF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# 2. 상수 및 유틸리티 함수
# =========================================================
FIXED_HOST_MODEL = "deepseek/deepseek-v4-flash"

DOMAIN_META = {
    "cooling_equipment": ("냉방기기 성능·이용", "냉방기기"),
    "ventilation_shading": ("환기·창문·차광", "환기·차광"),
    "information_consistency": ("사전 안내 일치", "안내일치"),
    "host_heat_response": ("호스트 더위 대응", "호스트대응"),
}

BARRIER_LABELS = {
    "S1_hardware_lack_or_weak": "설비·성능 한계",
    "S2_control_or_temp_limit": "제어·온도 제한",
    "S3_window_noise_security_tradeoff": "창문 소음·보안",
    "S4_listing_spec_mismatch": "사전 안내 차이",
    "S5_host_delay_or_inaction": "호스트 응대 지연",
}

HOST_JSON_PROMPT = """당신은 숙소 호스트의 여름철 폭염 대응 개선안을 따뜻하고 현실적으로 제안하는 안내자입니다.
입력 JSON에는 대상 숙소, 동일 조건 비교 숙소, 그리고 실제 게스트 리뷰 목록이 있습니다.

작성 규칙:
1. 리뷰 원문에 있는 사실만 근거로 삼으세요. 숙소 ID, review_id, 내부 변수명이나 영문 컬럼명은 절대 적지 마세요.
2. cross_field_review_flag나 summary_review_flag가 true인 리뷰는 판정을 단정하지 말고 원문 문맥만 보수적으로 참고하세요.
3. 단순 에어컨 미구비와 작동·냉방력 한계를 구분하고, 기록이 없는 항목을 임의로 단정하지 마세요.
4. 유럽 도심이나 오래된 건물 등 에어컨·실외기 추가 설치가 어려운 현실적 여건을 반영해, 당장 실천 가능한 운영·차광·환기·안내 위주로 제안하세요.
5. 어조는 "~하십시오" 대신 "~하시면 좋을 것 같습니다", "~하면 손님들의 불편을 줄이는 데 도움이 될 것 같습니다"처럼 부드럽고 정중한 권유형으로 작성하세요.
6. 반드시 아래 키를 가진 순수 JSON 객체만 출력하세요.

출력 JSON 형식:
{
  "intro": "호스트님께 전하는 따뜻한 2문장 인사 및 요약",
  "current_issues": [
    {"title": "문제 핵심 제목 1", "detail": "리뷰 근거 기반 상세 설명"},
    {"title": "문제 핵심 제목 2", "detail": "리뷰 근거 기반 상세 설명"}
  ],
  "peer_insights": [
    {"title": "참고 포인트 제목 1", "detail": "유사 숙소의 긍정적 대응 사례 설명"}
  ],
  "action_plans": [
    {
      "title": "개선안 1 제목",
      "situation": "적용이 필요한 낮/밤 기온 및 숙소 상황",
      "method": "호스트가 바로 실천할 수 있는 구체적이고 현실적인 실행 방법"
    },
    {
      "title": "개선안 2 제목",
      "situation": "적용이 필요한 낮/밤 기온 및 숙소 상황",
      "method": "호스트가 바로 실천할 수 있는 구체적이고 현실적인 실행 방법"
    },
    {
      "title": "개선안 3 제목",
      "situation": "적용이 필요한 낮/밤 기온 및 숙소 상황",
      "method": "호스트가 바로 실천할 수 있는 구체적이고 현실적인 실행 방법"
    }
  ]
}

입력: {benchmark_payload}"""


def get_openrouter_key() -> str:
    env_val = os.getenv("OPENROUTER_API_KEY", "").strip()
    if env_val:
        return env_val
    try:
        val = st.secrets.get("OPENROUTER_API_KEY", "")
        if val:
            return str(val).strip()
    except Exception:
        pass
    return ""


def strip_ids_from_text(text: str) -> str:
    if not text:
        return ""
    cleaned = re.sub(r"\s*\((?:ID|id|review_id|listing_id)?\s*:?\s*[A-Za-z0-9_-]{5,}\)", "", text)
    cleaned = re.sub(r"\b\d{7,}\b", "", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip()


def fmt_ymd(val) -> str:
    if pd.isna(val):
        return "여름 시즌"
    s = str(val).strip()
    m = re.search(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})", s)
    if m:
        return f"{int(m.group(1))}년 {int(m.group(2))}월 {int(m.group(3))}일"
    m_ym = re.search(r"(\d{4})[-/.](\d{1,2})", s)
    if m_ym:
        return f"{int(m_ym.group(1))}년 {int(m_ym.group(2))}월"
    return s.replace("00:00:00", "").strip() or "여름 시즌"


def fmt_ym(val) -> str:
    if pd.isna(val):
        return "여름 시즌"
    s = str(val).strip()
    m = re.search(r"(\d{4})[-/.](\d{1,2})", s)
    if m:
        return f"{int(m.group(1))}년 {int(m.group(2))}월"
    return s.replace("00:00:00", "").strip() or "여름 시즌"


def get_review_card_class(rv_row, selected_domains: list) -> str:
    """선택한 관심 영역 전체의 극성을 확인해 리뷰 카드 테두리 색상을 결정"""
    check_domains = selected_domains if selected_domains else list(DOMAIN_META.keys())
    pols = [str(rv_row.get(f"{d}_llm_polarity", "")).lower() for d in check_domains]
    if any(p in ("negative", "mixed") for p in pols):
        return "review-card review-card-neg"
    if any(p == "positive" for p in pols):
        return "review-card review-card-pos"
    return "review-card"


def translate_reviews_batch(texts: list, api_key: str) -> list:
    if not texts or not api_key:
        return []
    prompt = (
        "다음 숙소 게스트 리뷰 원문(영어·프랑스어 등)을 발표 자료에서 읽기 좋도록 자연스럽고 정확한 한국어로 번역해 주세요. "
        "반드시 입력과 동일한 길이의 JSON 문자열 배열([\"번역1\", \"번역2\", ...])만 출력하세요.\n\n"
        f"원문 목록: {json.dumps(texts, ensure_ascii=False)}"
    )
    try:
        resp = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": FIXED_HOST_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1,
            },
            timeout=45,
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"].strip()
        m = re.search(r"\[.*\]", content, re.DOTALL)
        if m:
            arr = json.loads(m.group(0))
            if isinstance(arr, list):
                return [str(x) for x in arr]
    except Exception:
        pass
    return []


@st.cache_resource
def resolve_paths():
    cwd = Path.cwd()
    demo_dir = cwd / "demo"
    fig_dir = cwd / "figures"
    tab_dir = cwd / "tables"
    full_llm_path = None

    drive_root = Path("/content/drive/MyDrive")
    if not demo_dir.exists() and drive_root.exists():
        matches = sorted(drive_root.rglob("run_20261204T083809_161072Z/demo"))
        if not matches:
            matches = sorted(drive_root.rglob("*/demo"))
        if matches:
            run_dir = matches[-1].parent
            demo_dir = run_dir / "demo"
            fig_dir = run_dir / "figures"
            tab_dir = run_dir / "tables"

    candidate_full_names = [
        "peer_extra_evidence.parquet",
        "extra_review_evidence.parquet",
        "stage07_llm_unified_FULL_SUMMER_134798.parquet",
        "stage07_llm_unified_FULL_SUMMER_134798_slim.parquet",
    ]
    for fname in candidate_full_names:
        if (demo_dir / fname).exists():
            full_llm_path = demo_dir / fname
            break
    if full_llm_path is None and drive_root.exists():
        for fname in candidate_full_names:
            found = sorted(drive_root.rglob(fname))
            if found:
                full_llm_path = found[0]
                break

    return demo_dir, fig_dir, tab_dir, full_llm_path


DEMO_DIR, FIGURES_DIR, TABLES_DIR, FULL_LLM_PARQUET = resolve_paths()


def compute_domain_score(row, prefix: str):
    p = float(row.get(f"{prefix}_positive", 0) or 0)
    n = float(row.get(f"{prefix}_complaint", 0) or 0)
    total_eval = float(row.get(f"{prefix}_mention_known", 0) or 0)
    if total_eval <= 0:
        return None
    denom = max(total_eval, p + n) + 5.0
    score = 50.0 + 50.0 * ((p - n) / denom)
    return round(float(max(0.0, min(100.0, score))), 1)


def compute_weighted_experience_score(row, selected_domains: list):
    if not selected_domains:
        selected_domains = ["cooling_equipment"]
    w = 1.0 / len(selected_domains)
    weighted_delta = 0.0
    total_selected_mentions = 0
    for d in selected_domains:
        p = float(row.get(f"{d}_positive", 0) or 0)
        n = float(row.get(f"{d}_complaint", 0) or 0)
        mk = float(row.get(f"{d}_mention_known", 0) or 0)
        total_selected_mentions += int(mk)
        denom = max(mk, p + n) + 5.0
        weighted_delta += w * ((p - n) / denom)
    score = 50.0 + 50.0 * weighted_delta
    return round(float(max(0.0, min(100.0, score))), 1), total_selected_mentions


def score_to_grade(score: float) -> str:
    if score >= 82:
        return "최우수"
    if score >= 70:
        return "우수"
    if score >= 56:
        return "양호"
    return "주의"


def haversine_km(lat1, lon1, lat2_series, lon2_series):
    r = 6371.0
    phi1 = math.radians(lat1)
    phi2 = lat2_series.astype(float).apply(math.radians)
    dphi = (lat2_series.astype(float) - lat1).apply(math.radians)
    dlambda = (lon2_series.astype(float) - lon1).apply(math.radians)
    a = (dphi / 2).apply(math.sin) ** 2 + math.cos(phi1) * phi2.apply(math.cos) * ((dlambda / 2).apply(math.sin) ** 2)
    return 2 * r * a.apply(lambda x: math.asin(min(1.0, math.sqrt(max(0.0, x)))))


@st.cache_data(show_spinner="숙소 데이터를 불러오는 중입니다...")
def load_core_data(demo_dir: Path, tab_dir: Path):
    dist_file = demo_dir / "listing_heat_profiles_with_district.parquet"
    base_file = demo_dir / "listing_heat_profiles.parquet"
    profiles = pd.read_parquet(dist_file if dist_file.exists() else base_file)
    if "district" not in profiles.columns:
        profiles["district"] = profiles["microclimate_type"].fillna("전체 권역")

    peers = pd.read_parquet(demo_dir / "peer_matches.parquet")
    evidence = pd.read_parquet(demo_dir / "review_evidence.parquet")

    profiles["listing_id"] = profiles["listing_id"].astype(str).str.strip()
    peers["target_listing_id"] = peers["target_listing_id"].astype(str).str.strip()
    peers["peer_listing_id"] = peers["peer_listing_id"].astype(str).str.strip()
    evidence["listing_id"] = evidence["listing_id"].astype(str).str.strip()
    evidence["review_id"] = evidence["review_id"].astype(str).str.strip()

    for col in ["is_superhost", "benchmark_eligible"]:
        if col in profiles.columns:
            profiles[col] = profiles[col].fillna(False).astype(bool)
    if "better_observed_profile" in peers.columns:
        peers["better_observed_profile"] = peers["better_observed_profile"].fillna(False).astype(bool)
    for col in ["summary_review_flag", "cross_field_review_flag", "prefer_for_display"]:
        if col in evidence.columns:
            evidence[col] = evidence[col].fillna(False).astype(bool)

    for d in DOMAIN_META:
        profiles[f"score_{d}"] = profiles.apply(lambda r: compute_domain_score(r, d), axis=1)

    profiles["overall_heat_score"] = profiles.apply(
        lambda r: compute_weighted_experience_score(r, list(DOMAIN_META.keys()))[0], axis=1
    )

    temp_bins_df = pd.DataFrame()
    tbin_path = tab_dir / "rq1_temperature_bins.csv"
    if tbin_path.exists():
        temp_bins_df = pd.read_csv(tbin_path)

    return profiles, peers, evidence, temp_bins_df


@st.cache_data(show_spinner=False)
def fetch_enriched_reviews(city: str, listing_ids: tuple, evidence_df: pd.DataFrame, full_parquet_path):
    """리뷰가 6건 미만인 숙소에 대해 추가 증빙 파일에서 숙소별로 균등하게 보충"""
    target_set = set(str(x).strip() for x in listing_ids)
    sub_ev = evidence_df[
        (evidence_df["city"] == city) & (evidence_df["listing_id"].isin(target_set))
    ].copy()

    counts = sub_ev["listing_id"].value_counts().to_dict()
    lacking_ids = [lid for lid in target_set if counts.get(lid, 0) < 6]

    if not lacking_ids or full_parquet_path is None or not Path(full_parquet_path).exists():
        return sub_ev

    try:
        extra = pd.read_parquet(
            full_parquet_path,
            filters=[("city", "==", city), ("listing_id", "in", lacking_ids)],
        )
        if extra.empty or "comments" not in extra.columns:
            return sub_ev

        extra["listing_id"] = extra["listing_id"].astype(str).str.strip()
        extra["review_id"] = extra["review_id"].astype(str).str.strip()
        extra = extra[extra["comments"].notna() & (extra["comments"].astype(str).str.strip().str.len() > 5)].copy()

        existing_rids = set(sub_ev["review_id"].tolist())
        extra = extra[~extra["review_id"].isin(existing_rids)].copy()
        if extra.empty:
            return sub_ev

        for flag_col in ["summary_review_flag", "cross_field_review_flag"]:
            if flag_col not in extra.columns:
                extra[flag_col] = False
            else:
                extra[flag_col] = extra[flag_col].fillna(False).astype(bool)

        # 검수 충돌 플래그가 없는 리뷰를 우선 배치
        extra = extra.sort_values(by=["cross_field_review_flag", "summary_review_flag"], ascending=[True, True])

        if "prefer_for_display" not in extra.columns:
            extra["prefer_for_display"] = True
        if "date" not in extra.columns:
            extra["date"] = extra["review_month"].astype(str) + "월" if "review_month" in extra.columns else "여름"

        # 숙소별로 최대 6건씩 균등 보충
        extra_per_listing = extra.groupby("listing_id", as_index=False).head(6)
        common_cols = [c for c in sub_ev.columns if c in extra_per_listing.columns]
        merged = pd.concat([sub_ev, extra_per_listing[common_cols]], ignore_index=True)
        return merged.drop_duplicates(subset=["review_id"])
    except Exception:
        return sub_ev


if not DEMO_DIR.exists():
    st.error(f"`demo` 폴더를 찾을 수 없습니다. 경로를 확인해 주세요: `{DEMO_DIR}`")
    st.stop()

profiles_df, peers_df, evidence_df, temp_bins_df = load_core_data(DEMO_DIR, TABLES_DIR)

# =========================================================
# 3. 왼쪽 사이드바 네모형 탭 메뉴
# =========================================================
if "app_mode" not in st.session_state:
    st.session_state["app_mode"] = "landing"
if "guest_searched" not in st.session_state:
    st.session_state["guest_searched"] = False
if "host_searched" not in st.session_state:
    st.session_state["host_searched"] = False

NAV_ITEMS = [
    ("landing", "🏠 처음 화면"),
    ("guest", "🧳 게스트 모드"),
    ("host", "🛠️ 호스트 모드"),
    ("research", "📊 연구 인사이트"),
]

with st.sidebar:
    st.markdown("### 메뉴 선택")
    for mode_key, mode_text in NAV_ITEMS:
        is_active = st.session_state["app_mode"] == mode_key
        if st.button(
            mode_text,
            key=f"nav_btn_{mode_key}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            st.session_state["app_mode"] = mode_key
            st.session_state["guest_searched"] = False
            st.session_state["host_searched"] = False
            st.rerun()

    st.divider()
    st.caption("파리 · 포르투 여름철 숙소 쾌적 진단 및 호스트 안내")

st.markdown(
    '<div class="brand-header"><div class="brand-title">HeatResilience Advisor</div>'
    '<div class="brand-sub">파리(Paris) · 포르투(Porto) 여름철 숙소 쾌적 점수 및 호스트 개선 가이드</div></div>',
    unsafe_allow_html=True,
)

# =========================================================
# 4. [처음 화면] 역할 선택
# =========================================================
if st.session_state["app_mode"] == "landing":
    st.markdown(
        '<div style="text-align:center; padding: 18px 10px 14px 10px;">'
        '<h2 style="font-size:1.95rem; font-weight:700; color:#2B2B2B; margin-bottom:10px;">'
        '별점 4.8점인데 여름밤엔 <span style="color:#D95B72;">덥지 않을까?</span></h2>'
        '<p style="font-size:1.02rem; color:#5E5A56; max-width:650px; margin:0 auto 24px auto; line-height:1.65;">'
        '실제 Airbnb 평점과 여름철 쾌적 점수를 함께 살펴보고, 여행객에게는 쾌적한 숙소를, '
        '호스트에게는 실질적인 대응 방안을 전해드립니다.</p></div>',
        unsafe_allow_html=True,
    )

    c_left, c_right = st.columns(2, gap="large")
    with c_left:
        st.markdown(
            '<div class="soft-card">'
            '<span class="tag-rose">게스트 안내</span>'
            '<h4 style="margin:8px 0 10px 0;font-size:1.22rem;">🧳 게스트로 입장하기</h4>'
            '<p style="color:#55514D; font-size:0.96rem; line-height:1.7; margin:0;">'
            '• 파리 구·포르투 프레게지아, 유형, 예산, 관심 영역을 고른 뒤 검색<br>'
            '• 실제 Airbnb 평점과 여름철 쾌적 점수를 나란히 비교한 상위 5곳 확인<br>'
            '• 조건에 맞는 숙소가 없으면 인근 거리 기준 상위 5곳 안내</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("게스트 모드로 이동", type="primary", use_container_width=True, key="go_guest"):
            st.session_state["app_mode"] = "guest"
            st.session_state["guest_searched"] = False
            st.rerun()

    with c_right:
        st.markdown(
            '<div class="soft-card">'
            '<span class="tag-rose">호스트 안내</span>'
            '<h4 style="margin:8px 0 10px 0;font-size:1.22rem;">🛠️ 호스트로 입장하기</h4>'
            '<p style="color:#55514D; font-size:0.96rem; line-height:1.7; margin:0;">'
            '• 내 숙소를 고르고 검색하면 기온 상승 구간 안내 확인<br>'
            '• 내 숙소와 비슷한 조건의 우수 대응 이웃 숙소 비교<br>'
            '• 리뷰 원문을 바탕으로 한 현실적인 개선안 3가지 확인</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("호스트 모드로 이동", type="primary", use_container_width=True, key="go_host"):
            st.session_state["app_mode"] = "host"
            st.session_state["host_searched"] = False
            st.rerun()

# =========================================================
# 5. [게스트 모드]
# =========================================================
elif st.session_state["app_mode"] == "guest":
    st.markdown("### 🧳 게스트 모드 · 여름철 쾌적 숙소 찾기")

    with st.container(border=True):
        g1, g2, g3, g4 = st.columns([1.1, 1.7, 1.3, 1.3])
        with g1:
            g_city = st.selectbox("도시 선택", ["Paris", "Porto"], key="g_city")
        with g2:
            city_sub = profiles_df[profiles_df["city"] == g_city]
            dist_counts = city_sub["district"].value_counts()
            if g_city == "Paris":
                dist_list = sorted(
                    dist_counts.index.tolist(),
                    key=lambda x: int(x.split("구")[0]) if "구" in x and x.split("구")[0].isdigit() else 999,
                )
            else:
                dist_list = dist_counts.index.tolist()
            g_district = st.selectbox(
                "행정구역 선택",
                options=["전체 구역"] + dist_list,
                key="g_district",
            )
        with g3:
            room_types = sorted(city_sub["room_type"].dropna().unique().tolist())
            g_room = st.selectbox("숙소 유형", options=["전체 유형"] + room_types, key="g_room")
        with g4:
            q95 = city_sub["price_num"].quantile(0.95)
            max_price_limit = int(min(1000, max(200, q95 if pd.notna(q95) else 400)))
            g_budget = st.slider(
                "1박 최대 예산 (€)",
                min_value=30,
                max_value=max_price_limit,
                value=max_price_limit,
                step=10,
                key="g_budget",
            )

        st.markdown("**중요하게 보는 항목 선택 (복수 선택 가능)**")
        chk_cols = st.columns(4)
        selected_domains = []
        for idx, (d_key, (d_label, _)) in enumerate(DOMAIN_META.items()):
            with chk_cols[idx]:
                if st.checkbox(d_label, value=(d_key == "cooling_equipment"), key=f"chk_{d_key}"):
                    selected_domains.append(d_key)

        if not selected_domains:
            selected_domains = ["cooling_equipment"]

        st.write("")
        if st.button("숙소 검색하기", type="primary", use_container_width=True, key="btn_guest_search"):
            st.session_state["guest_searched"] = True
            st.session_state["guest_filter_snap"] = {
                "city": g_city,
                "district": g_district,
                "room": g_room,
                "budget": g_budget,
                "domains": list(selected_domains),
            }

    if st.session_state.get("guest_searched") is True:
        snap = st.session_state["guest_filter_snap"]
        s_city = snap["city"]
        s_district = snap["district"]
        s_room = snap["room"]
        s_budget = snap["budget"]
        s_domains = snap["domains"]

        base_pool = profiles_df[profiles_df["city"] == s_city].copy()
        if s_room != "전체 유형":
            base_pool = base_pool[base_pool["room_type"] == s_room]
        base_pool = base_pool[base_pool["price_num"].isna() | (base_pool["price_num"] <= s_budget)]

        scores_and_cnts = base_pool.apply(lambda r: compute_weighted_experience_score(r, s_domains), axis=1)
        base_pool["exp_score"] = [x[0] for x in scores_and_cnts]
        base_pool["sel_mentions"] = [x[1] for x in scores_and_cnts]

        valid_pool = base_pool[(base_pool["n_hot_all"] >= 10) & (base_pool["sel_mentions"] >= 3)].copy()

        if s_district == "전체 구역":
            exact_candidates = valid_pool.copy()
        else:
            exact_candidates = valid_pool[valid_pool["district"] == s_district].copy()

        exact_candidates = exact_candidates.sort_values(
            by=["exp_score", "sel_mentions", "review_scores_rating"],
            ascending=[False, False, False],
        )

        is_fallback = False
        fallback_radius = None
        display_top5 = pd.DataFrame()

        if len(exact_candidates) > 0:
            display_top5 = exact_candidates.head(5).copy()
            st.success(
                f"**{s_district}** 조건에 맞는 숙소 중 여름철 쾌적 점수 상위 **{len(display_top5)}곳**입니다. "
                f"(조건 충족 숙소 {len(exact_candidates):,}곳)"
            )
        else:
            if s_district == "전체 구역":
                st.warning("선택하신 예산·숙소 유형 조건을 충족하는 숙소가 없습니다. 예산을 조금 넓혀 다시 검색해 주세요.")
            else:
                st.warning(
                    f"**{s_district}** 및 선택하신 조건에 바로 맞는 숙소가 없어, "
                    "해당 구역 중심에서 가까운 거리 순 상위 5곳을 안내해 드립니다."
                )
                dist_coords = profiles_df[(profiles_df["city"] == s_city) & (profiles_df["district"] == s_district)]
                if not dist_coords.empty and not valid_pool.empty:
                    c_lat = float(dist_coords["latitude"].median())
                    c_lon = float(dist_coords["longitude"].median())
                    valid_pool["dist_from_center_km"] = haversine_km(
                        c_lat, c_lon, valid_pool["latitude"], valid_pool["longitude"]
                    )
                    near_2km = valid_pool[valid_pool["dist_from_center_km"] <= 2.0].sort_values(
                        by=["dist_from_center_km", "exp_score"], ascending=[True, False]
                    )
                    if len(near_2km) > 0:
                        is_fallback = True
                        fallback_radius = 2.0
                        display_top5 = near_2km.head(5).copy()
                    else:
                        near_4km = valid_pool[valid_pool["dist_from_center_km"] <= 4.0].sort_values(
                            by=["dist_from_center_km", "exp_score"], ascending=[True, False]
                        )
                        if len(near_4km) > 0:
                            is_fallback = True
                            fallback_radius = 4.0
                            display_top5 = near_4km.head(5).copy()

                if is_fallback and not display_top5.empty:
                    st.info(
                        f"**{s_district}** 중심 반경 **{fallback_radius:.0f}km** 이내에서 가까운 순 **상위 {len(display_top5)}곳**을 보여드립니다."
                    )
                elif display_top5.empty:
                    st.info("예산이나 숙소 유형 범위를 조금 넓혀 다시 검색해 보시면 좋습니다.")

        if not display_top5.empty:
            ev_sub_all = fetch_enriched_reviews(
                s_city, tuple(display_top5["listing_id"].tolist()), evidence_df, FULL_LLM_PARQUET
            )

            for rank_idx, (_, row) in enumerate(display_top5.iterrows(), start=1):
                lid = row["listing_id"]
                clean_name = strip_ids_from_text(str(row["name"] or "숙소명 미기재"))
                r_val = row["review_scores_rating"]
                rating_num_txt = f"★ {r_val:.2f}" if pd.notna(r_val) else "미기재"
                price_txt = f"€{row['price_num']:,.0f} / 1박" if pd.notna(row["price_num"]) else "가격 미기재"

                dist_tag = (
                    f'<span class="tag-rose">{s_district} 중심 {row["dist_from_center_km"]:.2f}km</span>'
                    if is_fallback and pd.notna(row.get("dist_from_center_km"))
                    else f'<span class="tag-soft">{row["district"]}</span>'
                )
                caution_tag = (
                    '<span class="tag-rose">여름 냉방 체감 확인 권장</span>'
                    if pd.notna(r_val) and r_val >= 4.8 and row["exp_score"] < 62
                    else ""
                )

                card_html = (
                    '<div class="soft-card">'
                    '<div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:14px;">'
                    '<div style="flex:1;min-width:250px;">'
                    f'<div style="font-size:0.88rem;font-weight:700;color:#C9556B;margin-bottom:4px;">추천 {rank_idx}순위</div>'
                    f'<div style="font-size:1.22rem;font-weight:700;color:#2B2B2B;margin-bottom:8px;">{clean_name}</div>'
                    f'<div>{dist_tag}'
                    f'<span class="tag-soft">{row["room_type"]}</span>'
                    f'<span class="tag-soft">AC: {row["ac_status"]}</span>'
                    f'<span class="tag-soft">{price_txt}</span>'
                    f'{caution_tag}</div>'
                    '</div>'
                    '<div class="score-pair">'
                    '<div class="score-box-neutral">'
                    '<div style="font-size:0.78rem;color:#6E6A66;font-weight:600;">실제 Airbnb 평점</div>'
                    f'<div style="font-size:1.4rem;font-weight:700;color:#2B2B2B;">{rating_num_txt}</div>'
                    '<div style="font-size:0.75rem;color:#7D7873;">전체 리뷰 기준</div>'
                    '</div>'
                    '<div class="score-box-rose">'
                    '<div style="font-size:0.78rem;color:#B84359;font-weight:600;">(폭염) 쾌적 점수</div>'
                    f'<div style="font-size:1.4rem;font-weight:700;color:#C9556B;">{row["exp_score"]:.1f}점</div>'
                    f'<div style="font-size:0.75rem;color:#6E6A66;">{score_to_grade(row["exp_score"])}</div>'
                    '</div>'
                    '</div>'
                    '</div>'
                    '</div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)

                score_table_rows = []
                for d_key, (d_lbl, _) in DOMAIN_META.items():
                    d_sc = row[f"score_{d_key}"]
                    score_table_rows.append(
                        {
                            "평가 영역": d_lbl,
                            "쾌적 점수": f"{d_sc:.1f}점" if pd.notna(d_sc) else "알수없음",
                            "긍정 리뷰": int(row[f"{d_key}_positive"]),
                            "불편·혼합 리뷰": int(row[f"{d_key}_complaint"]),
                        }
                    )
                st.dataframe(
                    pd.DataFrame(score_table_rows),
                    use_container_width=True,
                    hide_index=True,
                )

                with st.expander(f"추천 {rank_idx}순위 상세 정보 및 실제 게스트 리뷰 보기"):
                    top_l, top_r = st.columns([1.2, 1], gap="medium")

                    with top_l:
                        st.markdown('<div class="sub-header-tint">📊 영역별 리뷰 건수 요약</div>', unsafe_allow_html=True)
                        cnt_rows = []
                        for d_key, (d_lbl, _) in DOMAIN_META.items():
                            cnt_rows.append(
                                {
                                    "영역": d_lbl,
                                    "긍정": int(row[f"{d_key}_positive"]),
                                    "불편·혼합": int(row[f"{d_key}_complaint"]),
                                    "중립": int(row[f"{d_key}_neutral"]),
                                }
                            )
                        st.dataframe(pd.DataFrame(cnt_rows), use_container_width=True, hide_index=True)

                    with top_r:
                        st.markdown('<div class="sub-header-tint">🏡 숙소 바로가기 북마크</div>', unsafe_allow_html=True)
                        url_val = (
                            str(row.get("listing_url")).strip()
                            if pd.notna(row.get("listing_url")) and str(row.get("listing_url")).strip()
                            else None
                        )
                        inner_link_html = (
                            f'<a href="{url_val}" target="_blank" class="bookmark-inner-btn">🔗 에어비앤비 숙소 페이지 열기</a>'
                            if url_val
                            else '<div style="margin-top:12px;font-size:0.85rem;color:#78736E;">연결된 숙소 링크가 없습니다.</div>'
                        )
                        bookmark_html = (
                            '<div class="bookmark-box">'
                            '<div style="font-size:0.78rem;font-weight:700;color:#C9556B;margin-bottom:6px;">AIRBNB LISTING BOOKMARK</div>'
                            f'<div style="font-size:1.08rem;font-weight:700;color:#2B2B2B;margin-bottom:6px;">{clean_name}</div>'
                            f'<div style="font-size:0.88rem;color:#5E5A56;margin-bottom:8px;">{row["district"]} · {row["room_type"]} · {price_txt}</div>'
                            f'<div style="font-size:0.88rem;font-weight:600;color:#B84359;">기존 별점 {rating_num_txt} · 쾌적 점수 {row["exp_score"]:.1f}점</div>'
                            f'{inner_link_html}'
                            '</div>'
                        )
                        st.markdown(bookmark_html, unsafe_allow_html=True)

                    st.markdown("---")
                    st.markdown('<div class="sub-header-tint">💬 실제 여름철 게스트 리뷰</div>', unsafe_allow_html=True)

                    lid_revs = ev_sub_all[ev_sub_all["listing_id"] == lid].copy()
                    if lid_revs.empty:
                        st.caption("표시할 상세 리뷰가 없습니다.")
                    else:
                        lid_revs["is_night"] = lid_revs["heat_load_type"].eq("day_and_night")
                        lid_revs = lid_revs.sort_values(
                            by=["is_night", "prefer_for_display", "date"], ascending=[False, False, False]
                        )
                        top_revs = lid_revs.head(6).reset_index(drop=True)
                        tr_key = f"guest_rev_tr_{lid}"
                        translations = st.session_state.get(tr_key, [])

                        for r_i, rv in top_revs.iterrows():
                            rev_cls = get_review_card_class(rv, s_domains)
                            time_lbl = "낮 고온 및 야간 더위" if rv.get("heat_load_type") == "day_and_night" else "여름 고온기"
                            active_s = [lbl for col, lbl in BARRIER_LABELS.items() if str(rv.get(col, "0")) == "1"]
                            note_txt = ", ".join(active_s) if active_s else "특이 불편 언급 없음"
                            clean_comment = strip_ids_from_text(str(rv.get("comments", "")))
                            date_ymd = fmt_ymd(rv.get("date"))

                            ko_block = ""
                            if r_i < len(translations) and translations[r_i]:
                                ko_block = f'<div class="review-ko-box">🇰🇷 <strong>한글 번역:</strong> {translations[r_i]}</div>'

                            rv_html = (
                                f'<div class="{rev_cls}">'
                                f'<div style="font-size:0.84rem;color:#6E6A66;margin-bottom:5px;">'
                                f'{date_ymd} · <strong>{time_lbl}</strong></div>'
                                f'<div style="font-size:0.96rem;line-height:1.6;color:#2B2B2B;">"{clean_comment}"</div>'
                                f'{ko_block}'
                                f'<div style="font-size:0.82rem;color:#78736E;margin-top:6px;">참고 포인트: {note_txt}</div>'
                                f'</div>'
                            )
                            st.markdown(rv_html, unsafe_allow_html=True)

                        _, btn_tr_col = st.columns([3.0, 1.3])
                        with btn_tr_col:
                            if st.button("🌐 리뷰 한글로 번역하기", key=f"btn_tr_{lid}", use_container_width=True):
                                api_k = get_openrouter_key()
                                raw_list = [strip_ids_from_text(str(x)) for x in top_revs["comments"].tolist()]
                                with st.spinner("리뷰를 한국어로 번역하는 중입니다..."):
                                    tr_res = translate_reviews_batch(raw_list, api_k)
                                    if tr_res:
                                        st.session_state[tr_key] = tr_res
                                        st.rerun()
                                    else:
                                        fallback_ko = [
                                            str(x) if pd.notna(x) and str(x).strip() else "번역 키가 연결되지 않았습니다."
                                            for x in top_revs.get("evidence_summary_ko", pd.Series([""] * len(top_revs)))
                                        ]
                                        st.session_state[tr_key] = fallback_ko
                                        st.rerun()

# =========================================================
# 6. [호스트 모드]
# =========================================================
elif st.session_state["app_mode"] == "host":
    st.markdown("### 🛠️ 호스트 모드 · 내 숙소 진단 및 우수 이웃 숙소 비교")

    has_valid_host_target = False
    with st.container(border=True):
        h1, h2 = st.columns([1.1, 2.4])
        with h1:
            h_city = st.selectbox("도시 선택", ["Paris", "Porto"], key="h_city")
        with h2:
            matched_target_ids = set(peers_df[peers_df["city"] == h_city]["target_listing_id"].unique())
            h_pool = profiles_df[profiles_df["city"] == h_city].copy()
            h_pool["has_peer"] = h_pool["listing_id"].isin(matched_target_ids)
            h_pool = h_pool.sort_values(
                by=["has_peer", "cooling_equipment_complaint_pct", "n_hot_all"],
                ascending=[False, False, False],
            )

            h_id_query = st.text_input(
                "숙소 번호로 찾기",
                placeholder="숙소 번호(ID)를 입력하면 해당 숙소를 바로 찾습니다",
                key="h_id_query",
            )
            if h_id_query.strip():
                q_id = h_id_query.strip().lower()
                filtered_h = h_pool[h_pool["listing_id"].str.lower().str.contains(q_id, na=False)]
            else:
                filtered_h = h_pool

            if filtered_h.empty:
                st.warning("일치하는 숙소 번호가 없습니다. 번호를 다시 확인하거나 비워두고 아래에서 숙소명으로 검색해 주세요.")
                target_lid = None
            else:
                has_valid_host_target = True
                h_options = filtered_h["listing_id"].tolist()
                h_label_map = {}
                for _, r in filtered_h.iterrows():
                    clean_n = strip_ids_from_text(str(r["name"] or "숙소명 미기재"))[:36]
                    dist_txt = str(r.get("district") or "").strip()
                    h_label_map[r["listing_id"]] = f"{clean_n} ({dist_txt})" if dist_txt else clean_n

                target_lid = st.selectbox(
                    "진단할 숙소 선택 (목록 선택 또는 숙소명 타이핑 검색)",
                    options=h_options,
                    format_func=lambda x: h_label_map.get(x, x),
                    key="target_lid_sel",
                )

        if has_valid_host_target and target_lid is not None:
            st.write("")
            if st.button("숙소 진단 검색하기", type="primary", use_container_width=True, key="btn_host_search"):
                st.session_state["host_searched"] = True
                st.session_state["host_snap"] = {
                    "city": h_city,
                    "target_lid": target_lid,
                }

    if st.session_state.get("host_searched") is True:
        h_snap = st.session_state["host_snap"]
        s_h_city = h_snap["city"]
        s_target_lid = h_snap["target_lid"]

        matched_rows = profiles_df[(profiles_df["city"] == s_h_city) & (profiles_df["listing_id"] == s_target_lid)]
        if matched_rows.empty:
            matched_rows = profiles_df[profiles_df["city"] == s_h_city].head(1)
        t_row = matched_rows.iloc[0]
        clean_target_name = strip_ids_from_text(str(t_row["name"] or "내 숙소"))

        t_mean = t_row["hot_temperature_mean"] if pd.notna(t_row["hot_temperature_mean"]) else 29.0

        if s_h_city == "Paris":
            tipping_msg = (
                "파리 기온 구간 분석에 따르면, 직전 7일 체감최고기온이 <b>28°C에서 32°C</b>로 높아질 때 "
                "냉방 관련 불편 언급 비율이 <b>4.01%에서 7.13%</b>로 오르고, 열대야가 겹치면 <b>8.02%</b>까지 높아집니다."
            )
        else:
            tipping_msg = (
                "포르투 기온 구간 분석에 따르면, 직전 7일 체감최고기온이 <b>28°C → 30°C → 32°C</b>로 올라갈 때 "
                "냉방 관련 불편 언급 비율이 <b>2.39% → 3.63% → 5.07%</b>로 높아집니다."
            )

        alert_html = (
            '<div class="alert-soft">'
            '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">'
            f'<div style="font-size:1.08rem;font-weight:700;color:#B83B2A;">기온 상승 주의 안내 · {clean_target_name}</div>'
            f'<span class="tag-rose">고온기 평균 체감기온 {t_mean:.1f}°C</span>'
            '</div>'
            f'<div style="margin-top:8px;font-size:0.95rem;line-height:1.62;color:#3A3632;">{tipping_msg}</div>'
            '</div>'
        )
        st.markdown(alert_html, unsafe_allow_html=True)

        eval_scores = {d: t_row[f"score_{d}"] for d in DOMAIN_META if pd.notna(t_row[f"score_{d}"])}
        weak_domains = sorted(eval_scores.keys(), key=lambda d: eval_scores[d])[:2] if eval_scores else ["cooling_equipment"]

        raw_peers = peers_df[(peers_df["city"] == s_h_city) & (peers_df["target_listing_id"] == s_target_lid)].copy()
        peer_profiles = pd.DataFrame()
        selected_peer_row = None

        if not raw_peers.empty:
            peer_profiles = raw_peers.merge(
                profiles_df,
                left_on=["city", "peer_listing_id"],
                right_on=["city", "listing_id"],
                how="inner",
            )

            def peer_weak_domain_avg(r):
                vals = [r[f"score_{d}"] for d in weak_domains if pd.notna(r[f"score_{d}"])]
                return sum(vals) / len(vals) if vals else 0.0

            peer_profiles["weak_target_score"] = peer_profiles.apply(peer_weak_domain_avg, axis=1)
            peer_profiles = peer_profiles.sort_values(
                by=["better_observed_profile", "weak_target_score", "peer_positive_pct"],
                ascending=[False, False, False],
            )

        col_me, col_peer = st.columns(2, gap="large")

        with col_me:
            with st.container(border=True):
                st.markdown(
                    '<span class="host-card-marker-left" style="display:none;"></span>'
                    '<div style="height:44px;display:flex;align-items:center;margin-bottom:4px;">'
                    '<span class="tag-pill-white" style="font-weight:600;color:#4A4642;">내 숙소 · 진단 대상</span>'
                    '</div>',
                    unsafe_allow_html=True,
                )

                my_star = f"★ {t_row['review_scores_rating']:.2f}" if pd.notna(t_row["review_scores_rating"]) else "미기재"
                my_overall = t_row["overall_heat_score"]
                my_price_txt = f"€{t_row['price_num']:,.0f} / 1박" if pd.notna(t_row["price_num"]) else "가격 미기재"

                me_rows_html = []
                for d_key, (d_lbl, _) in DOMAIN_META.items():
                    sc = t_row[f"score_{d_key}"]
                    if pd.notna(sc):
                        is_weak = d_key in weak_domains and sc < 65
                        badge_cls = "tag-rose" if is_weak else "tag-soft"
                        suffix = " · 점검 권장" if is_weak else ""
                        me_rows_html.append(
                            f'<div style="display:flex;justify-content:space-between;align-items:center;'
                            f'padding:10px 14px;background:#FFFFFF;border:1px solid #E5DFD9;border-radius:10px;margin-bottom:7px;">'
                            f'<span style="font-size:0.93rem;font-weight:600;color:#2B2B2B;">{d_lbl}</span>'
                            f'<span class="{badge_cls}" style="margin:0;">{sc:.1f}점{suffix}</span></div>'
                        )
                    else:
                        me_rows_html.append(
                            f'<div style="display:flex;justify-content:space-between;align-items:center;'
                            f'padding:10px 14px;background:#FFFFFF;border:1px solid #E5DFD9;border-radius:10px;margin-bottom:7px;">'
                            f'<span style="font-size:0.93rem;font-weight:500;color:#5C5752;">{d_lbl}</span>'
                            f'<span class="tag-soft" style="margin:0;">언급 없음</span></div>'
                        )

                me_body_html = (
                    '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;min-height:66px;">'
                    '<div style="flex:1;min-width:0;">'
                    f'<div style="font-size:1.12rem;font-weight:700;line-height:1.35;color:#2B2B2B;">{clean_target_name}</div>'
                    '</div>'
                    '<div class="score-pair">'
                    '<div class="score-box-neutral">'
                    '<div style="font-size:0.74rem;color:#6E6A66;font-weight:600;">실제 Airbnb 평점</div>'
                    f'<div style="font-size:1.24rem;font-weight:700;color:#2B2B2B;">{my_star}</div>'
                    '</div>'
                    '<div class="score-box-rose">'
                    '<div style="font-size:0.74rem;color:#B84359;font-weight:600;">여름 쾌적점수</div>'
                    f'<div style="font-size:1.24rem;font-weight:700;color:#C9556B;">{my_overall:.1f}점</div>'
                    '</div>'
                    '</div>'
                    '</div>'
                    '<div class="tag-row-single">'
                    f'<span class="tag-pill-white">{t_row["district"]}</span>'
                    f'<span class="tag-pill-white">{t_row["room_type"]}</span>'
                    f'<span class="tag-pill-white">AC: {t_row["ac_status"]}</span>'
                    f'<span class="tag-pill-white">{my_price_txt}</span>'
                    '</div>'
                    '<div style="font-size:0.91rem;font-weight:700;color:#3E3A36;margin:14px 0 8px 0;">영역별 쾌적 점수</div>'
                    f'{"".join(me_rows_html)}'
                )
                st.markdown(me_body_html, unsafe_allow_html=True)

        with col_peer:
            with st.container(border=True):
                if peer_profiles.empty:
                    st.markdown(
                        '<span class="host-card-marker-right" style="display:none;"></span>'
                        '<div style="height:44px;display:flex;align-items:center;margin-bottom:4px;">'
                        '<span class="tag-pill-white" style="font-weight:600;">비교 숙소</span>'
                        '</div>'
                        '<div style="font-size:1.15rem;font-weight:700;margin:10px 0 8px 0;">비슷한 조건의 비교 숙소가 없습니다</div>'
                        '<p style="color:#6E6A66;font-size:0.95rem;line-height:1.65;margin:0;">'
                        '거리·가격·기온 조건이 비슷한 이웃 숙소가 적어 내 숙소 리뷰 기준으로 개선안을 안내해 드립니다.</p>',
                        unsafe_allow_html=True,
                    )
                else:
                    peer_opts = peer_profiles["peer_listing_id"].tolist()
                    peer_state_key = f"chosen_peer_{s_target_lid}"
                    if st.session_state.get(peer_state_key) not in peer_opts:
                        st.session_state[peer_state_key] = peer_opts[0]

                    peer_lbls = {}
                    for _, pr in peer_profiles.iterrows():
                        p_nm = strip_ids_from_text(str(pr["name"] or "비교 숙소"))[:12]
                        p_st = f"★{pr['review_scores_rating']:.2f}" if pd.notna(pr["review_scores_rating"]) else ""
                        peer_lbls[pr["peer_listing_id"]] = f"🔄 {p_nm} ({p_st} · {pr['distance_km']:.2f}km)"

                    selected_peer_row_tmp = peer_profiles[
                        peer_profiles["peer_listing_id"] == st.session_state[peer_state_key]
                    ].iloc[0]
                    role_text = (
                        "동일 조건 우수 대응 숙소"
                        if selected_peer_row_tmp["better_observed_profile"]
                        else "동일 조건 유사 참고 숙소"
                    )

                    top_lbl_c, top_sel_c = st.columns([0.98, 1.62])
                    with top_lbl_c:
                        st.markdown(
                            f'<div style="height:44px;display:flex;align-items:center;">'
                            f'<span class="tag-pill-rose">{role_text}</span>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                    with top_sel_c:
                        chosen_peer_id = st.selectbox(
                            "비교 숙소 변경",
                            options=peer_opts,
                            index=peer_opts.index(st.session_state[peer_state_key]),
                            format_func=lambda x: peer_lbls.get(x, x),
                            label_visibility="collapsed",
                            key=f"oneclick_peer_{s_target_lid}",
                        )
                        st.session_state[peer_state_key] = chosen_peer_id

                    selected_peer_row = peer_profiles[peer_profiles["peer_listing_id"] == chosen_peer_id].iloc[0]
                    clean_peer_name = strip_ids_from_text(str(selected_peer_row["name"] or "비교 숙소"))

                    p_star = (
                        f"★ {selected_peer_row['review_scores_rating']:.2f}"
                        if pd.notna(selected_peer_row["review_scores_rating"])
                        else "미기재"
                    )
                    p_overall = selected_peer_row["overall_heat_score"]
                    p_price_txt = (
                        f"€{selected_peer_row['price_num']:,.0f} / 1박"
                        if pd.notna(selected_peer_row["price_num"])
                        else "가격 미기재"
                    )

                    peer_rows_html = []
                    for d_key, (d_lbl, _) in DOMAIN_META.items():
                        psc = selected_peer_row[f"score_{d_key}"]
                        if pd.notna(psc):
                            p_cls = "tag-rose" if psc >= 70 else "tag-soft"
                            peer_rows_html.append(
                                f'<div style="display:flex;justify-content:space-between;align-items:center;'
                                f'padding:10px 14px;background:#FFFFFF;border:1px solid #F2DCE1;border-radius:10px;margin-bottom:7px;">'
                                f'<span style="font-size:0.93rem;font-weight:600;color:#2B2B2B;">{d_lbl}</span>'
                                f'<span class="{p_cls}" style="margin:0;">{psc:.1f}점</span></div>'
                            )
                        else:
                            peer_rows_html.append(
                                f'<div style="display:flex;justify-content:space-between;align-items:center;'
                                f'padding:10px 14px;background:#FFFFFF;border:1px solid #F2DCE1;border-radius:10px;margin-bottom:7px;">'
                                f'<span style="font-size:0.93rem;font-weight:500;color:#5C5752;">{d_lbl}</span>'
                                f'<span class="tag-soft" style="margin:0;">언급 없음</span></div>'
                            )

                    peer_body_html = (
                        '<span class="host-card-marker-right" style="display:none;"></span>'
                        '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;min-height:66px;">'
                        '<div style="flex:1;min-width:0;">'
                        f'<div style="font-size:1.12rem;font-weight:700;line-height:1.35;color:#2B2B2B;">{clean_peer_name}</div>'
                        '</div>'
                        '<div class="score-pair">'
                        '<div class="score-box-neutral">'
                        '<div style="font-size:0.74rem;color:#6E6A66;font-weight:600;">실제 Airbnb 평점</div>'
                        f'<div style="font-size:1.24rem;font-weight:700;color:#2B2B2B;">{p_star}</div>'
                        '</div>'
                        '<div class="score-box-rose">'
                        '<div style="font-size:0.74rem;color:#B84359;font-weight:600;">여름 쾌적점수</div>'
                        f'<div style="font-size:1.24rem;font-weight:700;color:#C9556B;">{p_overall:.1f}점</div>'
                        '</div>'
                        '</div>'
                        '</div>'
                        '<div class="tag-row-single">'
                        f'<span class="tag-pill-rose">거리 {selected_peer_row["distance_km"]:.2f}km</span>'
                        f'<span class="tag-pill-white">{p_price_txt}</span>'
                        f'<span class="tag-pill-white">기온차 {selected_peer_row["temperature_gap_c"]:.1f}°C</span>'
                        f'<span class="tag-pill-white">AC: {selected_peer_row["ac_status"]}</span>'
                        '</div>'
                        '<div style="font-size:0.91rem;font-weight:700;color:#B84359;margin:14px 0 8px 0;">비교 숙소 영역별 점수</div>'
                        f'{"".join(peer_rows_html)}'
                    )
                    st.markdown(peer_body_html, unsafe_allow_html=True)

        st.write("")
        _, gift_col, _ = st.columns([1.0, 1.7, 1.0])
        with gift_col:
            st.markdown(
                '<div class="gift-box-wrap">'
                '<div style="font-size:2.2rem;line-height:1.1;margin-bottom:6px;">🎁</div>'
                '<div style="font-size:1.02rem;font-weight:700;color:#2B2B2B;margin-bottom:4px;">'
                '우리 숙소만을 위한 여름철 개선 제안서</div>'
                '<div style="font-size:0.88rem;color:#6E6A66;">'
                '실제 리뷰와 우수 이웃 숙소 사례를 바탕으로 3가지 실행 방안을 전해드립니다</div>'
                '</div>',
                unsafe_allow_html=True,
            )
            gen_clicked = st.button(
                "🎁 맞춤형 개선안 3가지 생성하기",
                type="primary",
                use_container_width=True,
                key="btn_gen_advice",
            )

        peer_id_for_key = str(selected_peer_row["peer_listing_id"]) if selected_peer_row is not None else "none"
        advice_cache_key = f"advice_v4_{s_h_city}_{s_target_lid}_{peer_id_for_key}"
        host_tr_key = f"host_rev_tr_{s_h_city}_{s_target_lid}_{peer_id_for_key}"

        if gen_clicked:
            st.session_state.pop(host_tr_key, None)
            api_key = get_openrouter_key()
            involved_ids = [s_target_lid]
            if selected_peer_row is not None:
                involved_ids.append(peer_id_for_key)

            enriched_revs = fetch_enriched_reviews(s_h_city, tuple(involved_ids), evidence_df, FULL_LLM_PARQUET)

            sample_revs = []
            my_revs_sub = enriched_revs[enriched_revs["listing_id"] == s_target_lid].head(3)
            for _, r in my_revs_sub.iterrows():
                sample_revs.append(
                    {
                        "who": "내 숙소",
                        "ym": fmt_ym(r.get("date")),
                        "text": strip_ids_from_text(str(r.get("comments", ""))),
                    }
                )
            if selected_peer_row is not None:
                peer_revs_sub = enriched_revs[enriched_revs["listing_id"] == peer_id_for_key].head(2)
                for _, r in peer_revs_sub.iterrows():
                    sample_revs.append(
                        {
                            "who": "비교 숙소",
                            "ym": fmt_ym(r.get("date")),
                            "text": strip_ids_from_text(str(r.get("comments", ""))),
                        }
                    )

            if not api_key:
                st.session_state[advice_cache_key] = {
                    "intro": f"안녕하세요, 호스트님. **{clean_target_name}**의 여름철 리뷰와 주변 숙소 사례를 바탕으로 바로 적용해 보실 수 있는 개선 방안을 정리해 보았습니다.",
                    "current_issues": [
                        {
                            "title": "고온기 체감 더위 관리",
                            "detail": f"평균 체감기온이 약 {t_mean:.1f}°C인 여름철에 실내 냉방이나 공기 순환과 관련된 손님 의견이 일부 확인되었습니다.",
                        },
                        {
                            "title": "낮과 밤의 온도 변화",
                            "detail": "한낮의 열기가 저녁까지 남을 경우 야간 수면 쾌적도에 영향을 줄 수 있습니다.",
                        },
                    ],
                    "peer_insights": [
                        {
                            "title": "쾌적한 실내 순환과 안내",
                            "detail": (
                                f"인근({selected_peer_row['distance_km']:.2f}km) 비교 숙소는 여름철 쾌적함에서 긍정적인 평가를 받고 있어, 입실 전 환기와 냉방 안내 방식을 참고하시면 좋을 것 같습니다."
                                if selected_peer_row is not None
                                else "현재 숙소 여건에 맞춰 실제 냉방 환경과 활용 팁을 미리 안내하시면 손님 만족도를 높일 수 있습니다."
                            ),
                        }
                    ],
                    "action_plans": [
                        {
                            "title": "체크인 전 실내 차광과 환기 미리 챙기기",
                            "situation": "낮 최고기온이 높아지는 한여름 오후 입실 시간대",
                            "method": "손님 도착 1~2시간 전 커튼이나 블라인드로 직사광선을 막고 실내 공기를 환기해 두시면 처음 들어오실 때의 답답함을 줄이는 데 도움이 될 것 같습니다.",
                        },
                        {
                            "title": "에어컨 증설 없이 가능한 저소음 서큘레이터·침구 보완",
                            "situation": "밤에도 열기가 식지 않거나 창문을 열기 어려운 야간 수면 시간",
                            "method": "건물 구조상 에어컨 추가 설치가 어렵다면 침실용 저소음 서큘레이터와 통기성 좋은 여름 침구를 비치해 두시면 쾌적한 수면을 돕는 데 좋을 것 같습니다.",
                        },
                        {
                            "title": "숙소 안내 문구에 냉방 설비와 이용 팁 명확히 적기",
                            "situation": "예약 전 숙소 정보를 확인하는 단계",
                            "method": "냉방 기기의 위치와 작동 범위를 숙소 설명에 솔직하고 알기 쉽게 안내해 두시면 기대 차이로 인한 아쉬운 후기를 줄이는 데 도움이 될 것 같습니다.",
                        },
                    ],
                    "sample_revs": sample_revs,
                }
            else:
                with st.spinner("LLM 모델이 양쪽 숙소 리뷰 원문을 대조해 실시간 개선안 작성 중입니다."):
                    ev_cols = [
                        c
                        for c in [
                            "listing_id", "date", "heat_load_type", "comments",
                            "cooling_equipment_llm_polarity", "ventilation_shading_llm_polarity",
                            "information_consistency_llm_polarity", "host_heat_response_llm_polarity",
                            "summary_review_flag", "cross_field_review_flag",
                        ]
                        if c in enriched_revs.columns
                    ]
                    safe_target = t_row.drop(labels=["listing_id"], errors="ignore").dropna().to_dict()
                    safe_peer = (
                        selected_peer_row.drop(
                            labels=["listing_id", "target_listing_id", "peer_listing_id"], errors="ignore"
                        )
                        .dropna()
                        .to_dict()
                        if selected_peer_row is not None
                        else None
                    )
                    safe_revs = []
                    for _, r in enriched_revs[ev_cols].head(18).iterrows():
                        d_item = r.dropna().to_dict()
                        d_item.pop("listing_id", None)
                        if "comments" in d_item:
                            d_item["comments"] = strip_ids_from_text(str(d_item["comments"]))
                        safe_revs.append(d_item)

                    payload = {
                        "city": s_h_city,
                        "target_profile": safe_target,
                        "benchmark_peer": safe_peer,
                        "evidence_reviews": safe_revs,
                    }
                    prompt_filled = HOST_JSON_PROMPT.replace(
                        "{benchmark_payload}", json.dumps(payload, ensure_ascii=False, default=str)
                    )
                    try:
                        resp = requests.post(
                            "https://openrouter.ai/api/v1/chat/completions",
                            headers={
                                "Authorization": f"Bearer {api_key}",
                                "Content-Type": "application/json",
                            },
                            json={
                                "model": FIXED_HOST_MODEL,
                                "messages": [{"role": "user", "content": prompt_filled}],
                                "temperature": 0.25,
                            },
                            timeout=60,
                        )
                        resp.raise_for_status()
                        raw_out = resp.json()["choices"][0]["message"]["content"].strip()

                        parsed = None
                        m_json = re.search(r"\{.*\}", raw_out, re.DOTALL)
                        if m_json:
                            try:
                                parsed = json.loads(m_json.group(0))
                            except Exception:
                                parsed = None

                        if isinstance(parsed, dict) and isinstance(parsed.get("action_plans"), list):
                            st.session_state[advice_cache_key] = {
                                "intro": strip_ids_from_text(str(parsed.get("intro", ""))),
                                "current_issues": parsed.get("current_issues", []),
                                "peer_insights": parsed.get("peer_insights", []),
                                "action_plans": parsed.get("action_plans", []),
                                "sample_revs": sample_revs,
                            }
                        else:
                            clean_plain = strip_ids_from_text(raw_out)
                            st.session_state[advice_cache_key] = {
                                "intro": "",
                                "current_issues": [{"title": "진단 요약", "detail": clean_plain}],
                                "peer_insights": [],
                                "action_plans": [],
                                "sample_revs": sample_revs,
                            }
                    except Exception as e:
                        st.error(f"개선안 생성 중 문제가 발생했습니다: {e}")

        if advice_cache_key in st.session_state:
            st.markdown("---")
            adv = st.session_state[advice_cache_key]

            with st.container(border=True):
                st.markdown("## 📋 호스트 폭염 대응 안내서")
                if adv.get("intro"):
                    st.markdown(
                        f"<p style='font-size:1.04rem; line-height:1.72; color:#3A3632; margin-bottom:14px;'>{adv['intro']}</p>",
                        unsafe_allow_html=True,
                    )

                line1_left, line1_right = st.columns([1.45, 1.15], gap="large")

                with line1_left:
                    st.markdown("#### 🔍 1. 현재 문제와 근거")
                    issues_data = adv.get("current_issues", [])
                    if isinstance(issues_data, list):
                        for iss in issues_data:
                            t_txt = strip_ids_from_text(str(iss.get("title", "")))
                            d_txt = strip_ids_from_text(str(iss.get("detail", "")))
                            st.markdown(
                                f"<div style='margin-bottom:12px; font-size:0.97rem; line-height:1.68;'>"
                                f"• <strong>{t_txt}:</strong> {d_txt}</div>",
                                unsafe_allow_html=True,
                            )
                    elif issues_data:
                        st.markdown(str(issues_data))

                with line1_right:
                    with st.container(border=True):
                        st.markdown("**📊 영역별 점수 비교**")
                        comp_rows = []
                        for d_key, (_, short_lbl) in DOMAIN_META.items():
                            if pd.notna(t_row[f"score_{d_key}"]):
                                comp_rows.append({"영역": short_lbl, "구분": "내 숙소", "점수": float(t_row[f"score_{d_key}"])})
                            if selected_peer_row is not None and pd.notna(selected_peer_row[f"score_{d_key}"]):
                                comp_rows.append({"영역": short_lbl, "구분": "비교 숙소", "점수": float(selected_peer_row[f"score_{d_key}"])})
                        if comp_rows:
                            fig_mini = px.bar(
                                pd.DataFrame(comp_rows),
                                x="영역",
                                y="점수",
                                color="구분",
                                barmode="group",
                                text_auto=".0f",
                                color_discrete_map={"내 숙소": "#B8B2AC", "비교 숙소": "#DF6A80"},
                                height=255,
                            )
                            fig_mini.update_layout(
                                margin=dict(l=6, r=6, t=10, b=6),
                                yaxis_range=[0, 110],
                                legend_title_text="",
                                plot_bgcolor="#FFFFFF",
                                paper_bgcolor="#FFFFFF",
                            )
                            st.plotly_chart(fig_mini, use_container_width=True)

                st.markdown("---")
                st.markdown("#### ✨ 2. 유사 숙소에서 참고할 점")
                peer_ins_data = adv.get("peer_insights", [])
                if isinstance(peer_ins_data, list) and peer_ins_data:
                    for pi in peer_ins_data:
                        pt_txt = strip_ids_from_text(str(pi.get("title", "")))
                        pd_txt = strip_ids_from_text(str(pi.get("detail", "")))
                        st.markdown(
                            f"<div style='margin-bottom:10px; font-size:0.97rem; line-height:1.7;'>"
                            f"• <strong>{pt_txt}:</strong> {pd_txt}</div>",
                            unsafe_allow_html=True,
                        )
                elif peer_ins_data:
                    st.markdown(str(peer_ins_data))

                plans_data = adv.get("action_plans", [])
                if isinstance(plans_data, list) and plans_data:
                    st.markdown("---")
                    st.markdown("#### 💡 3. 현실적인 우선 개선안 3가지")
                    for idx_p, plan in enumerate(plans_data, start=1):
                        p_title = strip_ids_from_text(str(plan.get("title", "")))
                        p_sit = strip_ids_from_text(str(plan.get("situation", "")))
                        p_met = strip_ids_from_text(str(plan.get("method", "")))
                        plan_html = (
                            f'<div class="action-item-box">'
                            f'<div style="font-size:1.03rem;font-weight:700;color:#2B2B2B;margin-bottom:8px;">'
                            f'{idx_p}. {p_title}</div>'
                            f'<div style="margin-bottom:6px;color:#4A4642;">'
                            f'<strong>• 관련 상황:</strong> {p_sit}</div>'
                            f'<div style="color:#2B2B2B;">'
                            f'<strong>• 실행 방법:</strong> {p_met}</div>'
                            f'</div>'
                        )
                        st.markdown(plan_html, unsafe_allow_html=True)

                sample_revs = adv.get("sample_revs", [])
                if sample_revs:
                    st.markdown("---")
                    st.markdown("#### 📝 4. 참고한 게스트 리뷰 원문")
                    host_translations = st.session_state.get(host_tr_key, [])

                    rows_html = []
                    for r_idx, item in enumerate(sample_revs):
                        who_badge = (
                            '<span class="tag-soft">내 숙소</span>'
                            if item["who"] == "내 숙소"
                            else '<span class="tag-rose">비교 숙소</span>'
                        )
                        ko_part = ""
                        if r_idx < len(host_translations) and host_translations[r_idx]:
                            ko_part = f'<div class="ko-sub-line">🇰🇷 <strong>한글 번역:</strong> {host_translations[r_idx]}</div>'

                        rows_html.append(
                            f'<tr>'
                            f'<td style="width:110px;">{who_badge}</td>'
                            f'<td style="width:120px;color:#5E5A56;font-weight:600;">{item["ym"]}</td>'
                            f'<td><div>"{item["text"]}"</div>{ko_part}</td>'
                            f'</tr>'
                        )

                    table_html = (
                        '<table class="full-review-table">'
                        '<thead><tr><th>구분</th><th>시기</th><th>리뷰 내용</th></tr></thead>'
                        f'<tbody>{"".join(rows_html)}</tbody>'
                        '</table>'
                    )
                    st.markdown(table_html, unsafe_allow_html=True)

                    st.write("")
                    _, h_tr_col = st.columns([3.0, 1.3])
                    with h_tr_col:
                        if st.button("🌐 리뷰 한글로 번역하기", key=f"btn_host_tr_{s_target_lid}", use_container_width=True):
                            api_k = get_openrouter_key()
                            orig_list = [x["text"] for x in sample_revs]
                            with st.spinner("참고 리뷰를 한국어로 번역하는 중입니다..."):
                                tr_out = translate_reviews_batch(orig_list, api_k)
                                if tr_out:
                                    st.session_state[host_tr_key] = tr_out
                                    st.rerun()
                                else:
                                    st.session_state[host_tr_key] = ["OpenRouter API 키가 연결되지 않았습니다."] * len(orig_list)
                                    st.rerun()

# =========================================================
# 7. [연구 인사이트]
# =========================================================
elif st.session_state["app_mode"] == "research":
    st.markdown("### 📊 연구 인사이트 · 여름철 쾌적 분석 요약")
    k1, k2, k3 = st.columns(3)
    k1.metric("여름철 분석 리뷰", "1,110,581건", "파리·포르투 여름 시즌")
    k2.metric("세부 판정 리뷰", "134,798건", "4개 영역·5개 요인")
    k3.metric("비교 매칭 숙소", "2,058곳", "파리 1,562곳 · 포르투 496곳")

    st.write("")
    tab1, tab2, tab3 = st.tabs(
        [
            "📌 RQ1 · 기온 상승과 불편 추이",
            "📌 RQ2 · 주요 불편 요인 및 별점·AC 착시",
            "📌 RQ3 · 동일 조건 우수 숙소 벤치마킹",
        ]
    )

    with tab1:
        st.markdown(
            '<div class="rq-summary-box">'
            '<div style="font-size:1.02rem;font-weight:700;color:#B84359;margin-bottom:6px;">'
            '연구 질문 (RQ1): 여름철 체감기온 상승과 열대야는 게스트의 냉방·더위 불편을 얼마나 급격히 높일까?</div>'
            '<div style="font-size:0.96rem;line-height:1.68;color:#3A3632;">'
            '• <strong>분석 결과:</strong> 파리·포르투 1,110,581건의 여름 리뷰를 기상 데이터와 결합한 결과, 직전 7일 체감최고기온이 <strong>28°C에서 32°C</strong>를 넘어설 때 '
            '불만 검출률이 가파르게 상승했으며, 특히 밤 최저기온이 식지 않는 <strong>열대야가 동반될 때</strong> 불편 비율이 가장 높게 나타났습니다.</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        if (FIGURES_DIR / "02_rq1_all_summer.png").exists():
            c1.image(str(FIGURES_DIR / "02_rq1_all_summer.png"), use_container_width=True)
        if (FIGURES_DIR / "04_rq1_temperature_curves.png").exists():
            c2.image(str(FIGURES_DIR / "04_rq1_temperature_curves.png"), use_container_width=True)
        if (TABLES_DIR / "rq1_adjusted_contrasts.csv").exists():
            st.dataframe(pd.read_csv(TABLES_DIR / "rq1_adjusted_contrasts.csv"), use_container_width=True, hide_index=True)

    with tab2:
        st.markdown(
            '<div class="rq-summary-box">'
            '<div style="font-size:1.02rem;font-weight:700;color:#B84359;margin-bottom:6px;">'
            '연구 질문 (RQ2): 여름철 더위 불편은 어떤 구체적 요인에서 발생하며, 기존 별점·AC 표기와 얼마나 다를까?</div>'
            '<div style="font-size:0.96rem;line-height:1.68;color:#3A3632;">'
            '• <strong>분석 결과:</strong> 134,798건 정밀 판정 결과, 단순 설비 부족뿐 아니라 <strong>창문 개방 시 야간 소음·보안 문제(S3)</strong>와 '
            '<strong>사전 안내 불일치(S4)</strong>가 주요 원인으로 확인되었습니다. 또한 Airbnb 평점 4.8점 이상이거나 AC가 표기된 숙소에서도 한여름 체감 불편이 다수 발생해 '
            '기존 별점만으로는 여름 쾌적도를 판별하기 어렵다는 점을 입증했습니다.</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        if (FIGURES_DIR / "06_rq2_barriers_by_weather.png").exists():
            c1.image(str(FIGURES_DIR / "06_rq2_barriers_by_weather.png"), use_container_width=True)
        if (FIGURES_DIR / "08_rq2_rating_ac_comparison.png").exists():
            c2.image(str(FIGURES_DIR / "08_rq2_rating_ac_comparison.png"), use_container_width=True)
        if (TABLES_DIR / "rq2_barriers_by_heat_load_type.csv").exists():
            st.dataframe(pd.read_csv(TABLES_DIR / "rq2_barriers_by_heat_load_type.csv"), use_container_width=True, hide_index=True)

    with tab3:
        st.markdown(
            '<div class="rq-summary-box">'
            '<div style="font-size:1.02rem;font-weight:700;color:#B84359;margin-bottom:6px;">'
            '연구 질문 (RQ3): 동일한 입지·가격·기상 조건에서도 더위에 잘 대응하는 숙소는 무엇이 다르며, 실질적 개선안을 도출할 수 있을까?</div>'
            '<div style="font-size:0.96rem;line-height:1.68;color:#3A3632;">'
            '• <strong>분석 결과:</strong> 반경 2km 이내·유사 가격대·동일 기온 조건을 맞춘 2,058개 매칭 숙소를 비교한 결과, 우수 대응 숙소는 '
            '<strong>선제적 환기·차광 관리, 보조 냉방 비치, 투명한 사전 안내</strong>에서 뚜렷한 긍정 리뷰 근거를 보유하고 있었으며, 이를 통해 호스트별 맞춤형 실행안을 도출했습니다.</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns([1.2, 1])
        if (FIGURES_DIR / "09_rq3_evidence_and_positive_experience.png").exists():
            c1.image(str(FIGURES_DIR / "09_rq3_evidence_and_positive_experience.png"), use_container_width=True)
        if (TABLES_DIR / "rq3_evidence_support.csv").exists():
            st.dataframe(pd.read_csv(TABLES_DIR / "rq3_evidence_support.csv"), use_container_width=True, hide_index=True)
