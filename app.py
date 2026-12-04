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
    }

    .stApp {
        background-color: #F7F6F4;
    }

    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #ECE8E4;
    }

    .brand-header {
        background: #FFFFFF;
        border: 1px solid #ECE8E4;
        border-radius: 16px;
        padding: 16px 22px;
        margin-bottom: 18px;
        box-shadow: 0 2px 8px rgba(43, 43, 43, 0.03);
    }
    .brand-title {
        font-size: 1.32rem;
        font-weight: 700;
        color: #D95B72;
        letter-spacing: -0.02em;
        margin: 0;
    }
    .brand-sub {
        font-size: 0.88rem;
        color: #6E6A66;
        margin-top: 2px;
    }

    .soft-card {
        background: #FFFFFF;
        border: 1px solid #EAE5E0;
        border-radius: 16px;
        padding: 20px 22px;
        margin-bottom: 14px;
        box-shadow: 0 2px 10px rgba(43, 43, 43, 0.03);
    }
    .soft-card-rose {
        background: #FFF9FA;
        border: 1px solid #F3CFD6;
        border-radius: 16px;
        padding: 20px 22px;
        margin-bottom: 14px;
        box-shadow: 0 2px 10px rgba(217, 91, 114, 0.05);
    }

    .score-pair {
        display: flex;
        gap: 10px;
        align-items: center;
    }
    .score-box-neutral {
        text-align: center;
        background: #F6F5F3;
        border: 1px solid #E5E1DC;
        border-radius: 12px;
        padding: 8px 14px;
        min-width: 104px;
    }
    .score-box-rose {
        text-align: center;
        background: #FDF1F3;
        border: 1px solid #F2C8D0;
        border-radius: 12px;
        padding: 8px 14px;
        min-width: 118px;
    }

    .alert-soft {
        background: #FFF7F5;
        border: 1px solid #F3D1C8;
        border-left: 4px solid #DF6B5B;
        border-radius: 14px;
        padding: 15px 18px;
        margin-bottom: 16px;
    }

    .tag-soft {
        display: inline-block;
        background: #F4F2EF;
        color: #4A4642;
        border-radius: 999px;
        padding: 3px 10px;
        font-size: 0.8rem;
        font-weight: 500;
        margin-right: 6px;
        margin-bottom: 4px;
    }
    .tag-rose {
        display: inline-block;
        background: #FDF0F3;
        color: #B84359;
        border: 1px solid #F3CED6;
        border-radius: 999px;
        padding: 3px 10px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 6px;
        margin-bottom: 4px;
    }

    .bookmark-box {
        background: #FAF8F6;
        border: 1px solid #E6E0DA;
        border-radius: 14px;
        padding: 16px 18px;
        height: 100%;
    }

    .guide-section {
        background: #FFFFFF;
        border: 1px solid #ECE7E2;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }
    .guide-ref-box {
        background: #FBF6F7;
        border: 1px solid #F0D5DA;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }
    .guide-tip-box {
        background: #F8FAF9;
        border: 1px solid #DCE7E2;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }

    .review-card {
        background: #FFFFFF;
        border: 1px solid #ECE8E4;
        border-left: 3px solid #D5CFC9;
        border-radius: 10px;
        padding: 12px 15px;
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

    div.stButton > button[kind="primary"] {
        background-color: #DF6A80;
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.55rem 1.1rem;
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
# 2. 상수 및 데이터 로더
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

DEFAULT_HOST_PROMPT = """당신은 숙소 호스트의 여름철 폭염 대응 개선안을 따뜻하고 현실적으로 제안하는 안내자입니다.
입력 JSON에는 대상 숙소, 동일 조건 비교 숙소, 판정 요약과 실제 리뷰 원문이 있습니다.
작성 원칙:
1. 리뷰 원문에 나타난 사실만 근거로 삼으세요. review_id나 숙소 ID, 내부 변수명/컬럼명은 본문에 절대 적지 마세요.
2. 단순 에어컨 미구비와 작동/냉방력 문제를 구분하고, 기록이 없는 항목을 임의로 단정하지 마세요.
3. 숙소의 위치와 건물 특성(예: 유럽 도심·역사적 건축물 등 외부 실외기나 신규 에어컨 설치가 어려운 여건)을 고려해, 당장 실행 가능한 운영·차광·환기·안내 중심의 현실적인 방안을 우선 제안하세요.
4. 어조는 강압적 지시("~하십시오")가 아니라 "~하시면 좋을 것 같습니다", "~하면 손님들의 불편을 줄이는 데 도움이 될 것 같습니다"처럼 부드럽고 정중한 권유형으로 작성하세요.
5. 출력은 반드시 아래 세 부분으로 구성하세요.
[현재 문제와 근거]
[유사 숙소에서 참고할 점]
[우선 개선안 3개]
각 개선안에는 관련 낮/밤 기온 상황과 현실적인 실행 방법을 담아 주세요. 비용이나 효과 수치는 임의로 지어내지 마세요.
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
    # 괄호 안의 ID 표기 제거 예: (ID: 12345), (review_id: ...), (123456789)
    cleaned = re.sub(r"\s*\((?:ID|id|review_id|listing_id)?\s*:?\s*[A-Za-z0-9_-]{5,}\)", "", text)
    cleaned = re.sub(r"\b\d{7,}\b", "", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip()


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
        "stage07_llm_unified_FULL_SUMMER_134798_slim.parquet",
        "stage07_llm_unified_FULL_SUMMER_134798.parquet",
    ]
    for fname in candidate_full_names:
        if (demo_dir / fname).exists():
            full_llm_path = demo_dir / fname
            break
    if full_llm_path is None and drive_root.exists():
        for fname in candidate_full_names[1:]:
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

    return profiles, peers, evidence, DEFAULT_HOST_PROMPT, temp_bins_df


@st.cache_data(show_spinner=False)
def fetch_enriched_reviews(city: str, listing_ids: tuple, evidence_df: pd.DataFrame, full_parquet_path):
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
        if extra.empty:
            return sub_ev

        extra["listing_id"] = extra["listing_id"].astype(str).str.strip()
        extra["review_id"] = extra["review_id"].astype(str).str.strip()
        existing_rids = set(sub_ev["review_id"].tolist())
        extra = extra[~extra["review_id"].isin(existing_rids)].copy()

        if extra.empty:
            return sub_ev

        for flag_col in ["summary_review_flag", "cross_field_review_flag"]:
            if flag_col not in extra.columns:
                extra[flag_col] = False
        if "prefer_for_display" not in extra.columns:
            extra["prefer_for_display"] = True
        if "date" not in extra.columns:
            if "review_month" in extra.columns:
                extra["date"] = extra["review_month"].astype(str) + "월"
            else:
                extra["date"] = "여름"

        common_cols = [c for c in sub_ev.columns if c in extra.columns]
        merged = pd.concat([sub_ev, extra[common_cols].head(24)], ignore_index=True)
        return merged.drop_duplicates(subset=["review_id"])
    except Exception:
        return sub_ev


if not DEMO_DIR.exists():
    st.error(f"`demo` 폴더를 찾을 수 없습니다. 경로를 확인해 주세요: `{DEMO_DIR}`")
    st.stop()

profiles_df, peers_df, evidence_df, host_prompt_template, temp_bins_df = load_core_data(DEMO_DIR, TABLES_DIR)

# =========================================================
# 3. 왼쪽 사이드바 탭 메뉴
# =========================================================
if "app_mode" not in st.session_state:
    st.session_state["app_mode"] = "landing"
if "guest_searched" not in st.session_state:
    st.session_state["guest_searched"] = False
if "host_searched" not in st.session_state:
    st.session_state["host_searched"] = False

mode_labels = {
    "landing": "처음 화면",
    "guest": "게스트 모드",
    "host": "호스트 모드",
    "research": "연구 인사이트",
}
label_to_mode = {v: k for k, v in mode_labels.items()}

with st.sidebar:
    st.markdown("### 메뉴")
    chosen_nav = st.radio(
        "이동할 화면 선택",
        options=list(mode_labels.values()),
        index=list(mode_labels.keys()).index(st.session_state["app_mode"]),
        label_visibility="collapsed",
    )
    if label_to_mode[chosen_nav] != st.session_state["app_mode"]:
        st.session_state["app_mode"] = label_to_mode[chosen_nav]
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
        '<div style="text-align:center; padding: 18px 10px 12px 10px;">'
        '<h2 style="font-size:1.85rem; font-weight:700; color:#2B2B2B; margin-bottom:8px;">'
        '별점 4.8점인데 여름밤엔 <span style="color:#D95B72;">덥지 않을까?</span></h2>'
        '<p style="font-size:0.98rem; color:#5E5A56; max-width:640px; margin:0 auto 22px auto; line-height:1.6;">'
        '기존 누적 별점과 여름철 쾌적 점수를 함께 살펴보고, 여행객에게는 쾌적한 숙소를, '
        '호스트에게는 실질적인 대응 방안을 전해드립니다.</p></div>',
        unsafe_allow_html=True,
    )

    c_left, c_right = st.columns(2, gap="large")
    with c_left:
        st.markdown(
            '<div class="soft-card">'
            '<span class="tag-rose">게스트 안내</span>'
            '<h4 style="margin:6px 0 10px 0;">게스트로 입장하기</h4>'
            '<p style="color:#55514D; font-size:0.92rem; line-height:1.65; margin:0;">'
            '• 파리 구·포르투 프레게지아, 유형, 예산, 관심 영역을 고른 뒤 검색<br>'
            '• 기존 누적 별점과 여름철 쾌적 점수를 나란히 비교한 상위 5곳 확인<br>'
            '• 조건에 맞는 숙소가 없으면 인근 거리 기준 상위 5곳 안내</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("게스트 모드로 이동", type="primary", use_container_width=True, key="go_guest"):
            st.session_state["app_mode"] = "guest"
            st.rerun()

    with c_right:
        st.markdown(
            '<div class="soft-card">'
            '<span class="tag-rose">호스트 안내</span>'
            '<h4 style="margin:6px 0 10px 0;">호스트로 입장하기</h4>'
            '<p style="color:#55514D; font-size:0.92rem; line-height:1.65; margin:0;">'
            '• 내 숙소를 고르고 검색하면 기온 상승 구간 안내 확인<br>'
            '• 비슷한 조건의 우수 대응 이웃 숙소와 좌우 반반 비교<br>'
            '• 리뷰 원문을 바탕으로 한 현실적인 개선안 3가지 확인</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("호스트 모드로 이동", type="primary", use_container_width=True, key="go_host"):
            st.session_state["app_mode"] = "host"
            st.rerun()

# =========================================================
# 5. [게스트 모드] 조건 선택 -> 검색 버튼 클릭 시 결과 출력
# =========================================================
elif st.session_state["app_mode"] == "guest":
    st.markdown("### 게스트 모드 · 여름철 쾌적 숙소 찾기")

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

    if not st.session_state.get("guest_searched"):
        st.info("원하시는 도시, 구역, 숙소 유형, 예산과 항목을 고른 뒤 **숙소 검색하기** 버튼을 눌러 주세요.")
    else:
        snap = st.session_state.get(
            "guest_filter_snap",
            {
                "city": g_city,
                "district": g_district,
                "room": g_room,
                "budget": g_budget,
                "domains": list(selected_domains),
            },
        )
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
                    f'<div style="font-size:0.82rem;font-weight:700;color:#C9556B;margin-bottom:4px;">추천 {rank_idx}순위</div>'
                    f'<div style="font-size:1.15rem;font-weight:700;color:#2B2B2B;margin-bottom:8px;">{clean_name}</div>'
                    f'<div>{dist_tag}'
                    f'<span class="tag-soft">{row["room_type"]}</span>'
                    f'<span class="tag-soft">AC: {row["ac_status"]}</span>'
                    f'<span class="tag-soft">{price_txt}</span>'
                    f'{caution_tag}</div>'
                    '</div>'
                    '<div class="score-pair">'
                    '<div class="score-box-neutral">'
                    '<div style="font-size:0.72rem;color:#6E6A66;font-weight:600;">누적 별점</div>'
                    f'<div style="font-size:1.35rem;font-weight:700;color:#2B2B2B;">{rating_num_txt}</div>'
                    '<div style="font-size:0.72rem;color:#7D7873;">전체 리뷰 기준</div>'
                    '</div>'
                    '<div class="score-box-rose">'
                    '<div style="font-size:0.72rem;color:#B84359;font-weight:600;">(폭염) 쾌적 점수</div>'
                    f'<div style="font-size:1.35rem;font-weight:700;color:#C9556B;">{row["exp_score"]:.1f}점</div>'
                    f'<div style="font-size:0.72rem;color:#6E6A66;">{score_to_grade(row["exp_score"])}</div>'
                    '</div>'
                    '</div>'
                    '</div>'
                    '</div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)

                # 영역별 경험 점수 표 (메인 카드 아래 깔끔한 표 형식)
                score_table_rows = []
                for d_key, (d_lbl, _) in DOMAIN_META.items():
                    d_sc = row[f"score_{d_key}"]
                    score_table_rows.append(
                        {
                            "평가 영역": d_lbl,
                            "쾌적 점수": f"{d_sc:.1f}점" if pd.notna(d_sc) else "언급 부족",
                            "긍정 리뷰": int(row[f"{d_key}_positive"]),
                            "불편·혼합 리뷰": int(row[f"{d_key}_complaint"]),
                        }
                    )
                st.dataframe(
                    pd.DataFrame(score_table_rows),
                    use_container_width=True,
                    hide_index=True,
                )

                # 펼치기 영역: 위쪽 좌(평가 건수 표) / 우(숙소 북마크 카드), 아래쪽(게스트 리뷰 전체)
                with st.expander(f"추천 {rank_idx}순위 상세 정보 및 실제 게스트 리뷰 보기"):
                    top_l, top_r = st.columns([1.25, 1], gap="medium")

                    with top_l:
                        st.markdown("**영역별 리뷰 건수 요약**")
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
                        st.markdown("**숙소 바로가기 북마크**")
                        url_val = row["listing_url"] if pd.notna(row.get("listing_url")) and str(row.get("listing_url")).strip() else None
                        bookmark_html = (
                            '<div class="bookmark-box">'
                            '<div style="font-size:0.75rem;font-weight:700;color:#B84359;margin-bottom:6px;">AIRBNB LISTING BOOKMARK</div>'
                            f'<div style="font-size:1.0rem;font-weight:700;color:#2B2B2B;margin-bottom:6px;">{clean_name}</div>'
                            f'<div style="font-size:0.84rem;color:#5E5A56;margin-bottom:10px;">{row["district"]} · {row["room_type"]} · {price_txt}</div>'
                            f'<div style="font-size:0.84rem;color:#3E3A36;">기존 별점 {rating_num_txt} · 쾌적 점수 {row["exp_score"]:.1f}점</div>'
                            '</div>'
                        )
                        st.markdown(bookmark_html, unsafe_allow_html=True)
                        if url_val:
                            st.link_button("에어비앤비 숙소 페이지 열기", url_val, use_container_width=True)
                        else:
                            st.caption("연결된 숙소 링크가 없습니다.")

                    st.markdown("---")
                    st.markdown("**실제 여름철 게스트 리뷰**")
                    lid_revs = ev_sub_all[ev_sub_all["listing_id"] == lid].copy()
                    if lid_revs.empty:
                        st.caption("표시할 상세 리뷰가 없습니다.")
                    else:
                        lid_revs["is_night"] = lid_revs["heat_load_type"].eq("day_and_night")
                        lid_revs = lid_revs.sort_values(
                            by=["is_night", "prefer_for_display", "date"], ascending=[False, False, False]
                        )
                        for _, rv in lid_revs.head(6).iterrows():
                            pol = str(rv.get("cooling_equipment_llm_polarity", ""))
                            rev_cls = (
                                "review-card review-card-pos"
                                if pol == "positive"
                                else ("review-card review-card-neg" if pol in ["negative", "mixed"] else "review-card")
                            )
                            time_lbl = "낮 고온 및 야간 더위" if rv.get("heat_load_type") == "day_and_night" else "여름 고온기"
                            active_s = [lbl for col, lbl in BARRIER_LABELS.items() if str(rv.get(col, "0")) == "1"]
                            note_txt = ", ".join(active_s) if active_s else "특이 불편 언급 없음"
                            clean_comment = strip_ids_from_text(str(rv.get("comments", "")))

                            rv_html = (
                                f'<div class="{rev_cls}">'
                                f'<div style="font-size:0.78rem;color:#6E6A66;margin-bottom:5px;">'
                                f'{rv.get("date", "")} · <strong>{time_lbl}</strong></div>'
                                f'<div style="font-size:0.9rem;line-height:1.55;color:#2B2B2B;">"{clean_comment}"</div>'
                                f'<div style="font-size:0.78rem;color:#78736E;margin-top:6px;">참고 포인트: {note_txt}</div>'
                                f'</div>'
                            )
                            st.markdown(rv_html, unsafe_allow_html=True)

# =========================================================
# 6. [호스트 모드] 검색 버튼 -> 기후 경보 -> 50:50 반반 비교 -> 개선안
# =========================================================
elif st.session_state["app_mode"] == "host":
    st.markdown("### 호스트 모드 · 내 숙소 진단 및 우수 이웃 숙소 비교")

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

            h_query = st.text_input(
                "숙소명 또는 번호로 찾기",
                placeholder="숙소명을 입력하거나 아래 목록에서 선택해 주세요",
                key="h_query",
            )
            if h_query.strip():
                q_low = h_query.strip().lower()
                filtered_h = h_pool[
                    h_pool["listing_id"].str.lower().str.contains(q_low, na=False)
                    | h_pool["name"].fillna("").str.lower().str.contains(q_low, na=False)
                ]
            else:
                filtered_h = h_pool.head(300)

            if filtered_h.empty:
                st.warning("일치하는 숙소가 없습니다. 다른 검색어로 입력해 주세요.")
                st.stop()

            h_options = filtered_h["listing_id"].tolist()
            h_label_map = {}
            for _, r in filtered_h.head(300).iterrows():
                clean_n = strip_ids_from_text(str(r["name"] or "숙소명 미기재"))[:28]
                comp_txt = (
                    f"냉방불만 {r['cooling_equipment_complaint_pct']:.0f}%"
                    if pd.notna(r["cooling_equipment_complaint_pct"])
                    else "냉방언급 적음"
                )
                h_label_map[r["listing_id"]] = f"{clean_n} ({comp_txt})"

            target_lid = st.selectbox(
                "진단할 숙소 선택",
                options=h_options,
                format_func=lambda x: h_label_map.get(x, x),
                key="target_lid_sel",
            )

        st.write("")
        if st.button("숙소 진단 검색하기", type="primary", use_container_width=True, key="btn_host_search"):
            st.session_state["host_searched"] = True
            st.session_state["host_snap"] = {
                "city": h_city,
                "target_lid": target_lid,
            }

    if not st.session_state.get("host_searched"):
        st.info("도시와 내 숙소를 고른 뒤 **숙소 진단 검색하기** 버튼을 눌러 주세요.")
    else:
        h_snap = st.session_state.get("host_snap", {"city": h_city, "target_lid": target_lid})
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
            f'<div style="font-size:1.03rem;font-weight:700;color:#B83B2A;">기온 상승 주의 안내 · {clean_target_name}</div>'
            f'<span class="tag-rose">고온기 평균 체감기온 {t_mean:.1f}°C</span>'
            '</div>'
            f'<div style="margin-top:8px;font-size:0.9rem;line-height:1.58;color:#3A3632;">{tipping_msg}</div>'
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

        peer_change_key = f"peer_change_open_{s_target_lid}"
        if peer_change_key not in st.session_state:
            st.session_state[peer_change_key] = False

        col_me, col_peer = st.columns(2, gap="large")

        with col_me:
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
                        f'padding:8px 12px;background:#FAF8F6;border-radius:10px;margin-bottom:6px;">'
                        f'<span style="font-size:0.88rem;font-weight:600;">{d_lbl}</span>'
                        f'<span class="{badge_cls}">{sc:.1f}점{suffix}</span></div>'
                    )
                else:
                    me_rows_html.append(
                        f'<div style="display:flex;justify-content:space-between;align-items:center;'
                        f'padding:8px 12px;background:#FAF8F6;border-radius:10px;margin-bottom:6px;">'
                        f'<span style="font-size:0.88rem;color:#78736E;">{d_lbl}</span>'
                        f'<span class="tag-soft">언급 없음</span></div>'
                    )

            me_card_html = (
                '<div class="soft-card">'
                '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">'
                '<div>'
                '<span class="tag-soft">내 숙소</span>'
                f'<div style="font-size:1.12rem;font-weight:700;margin:6px 0 8px 0;">{clean_target_name}</div>'
                f'<div><span class="tag-soft">{t_row["district"]}</span>'
                f'<span class="tag-soft">{t_row["room_type"]}</span>'
                f'<span class="tag-soft">AC: {t_row["ac_status"]}</span>'
                f'<span class="tag-soft">{my_price_txt}</span></div>'
                '</div>'
                '<div class="score-pair">'
                '<div class="score-box-neutral">'
                '<div style="font-size:0.72rem;color:#6E6A66;font-weight:600;">누적 별점</div>'
                f'<div style="font-size:1.25rem;font-weight:700;">{my_star}</div>'
                '</div>'
                '<div class="score-box-rose">'
                '<div style="font-size:0.72rem;color:#B84359;font-weight:600;">여름 쾌적점수</div>'
                f'<div style="font-size:1.25rem;font-weight:700;color:#C9556B;">{my_overall:.1f}점</div>'
                '</div>'
                '</div>'
                '</div>'
                '<div style="font-size:0.84rem;font-weight:600;color:#4A4642;margin:12px 0 8px 0;">영역별 쾌적 점수</div>'
                f'{"".join(me_rows_html)}'
                '</div>'
            )
            st.markdown(me_card_html, unsafe_allow_html=True)

        with col_peer:
            if peer_profiles.empty:
                st.markdown(
                    '<div class="soft-card">'
                    '<span class="tag-soft">비교 숙소</span>'
                    '<div style="font-size:1.08rem;font-weight:700;margin:6px 0 8px 0;">비슷한 조건의 비교 숙소가 없습니다</div>'
                    '<p style="color:#6E6A66;font-size:0.9rem;line-height:1.6;margin:0;">'
                    '거리·가격·기온 조건이 비슷한 이웃 숙소가 적어 내 숙소 리뷰 기준으로 개선안을 안내해 드립니다.</p>'
                    '</div>',
                    unsafe_allow_html=True,
                )
            else:
                peer_opts = peer_profiles["peer_listing_id"].tolist()
                peer_state_key = f"chosen_peer_{s_target_lid}"
                if st.session_state.get(peer_state_key) not in peer_opts:
                    st.session_state[peer_state_key] = peer_opts[0]

                selected_peer_row = peer_profiles[
                    peer_profiles["peer_listing_id"] == st.session_state[peer_state_key]
                ].iloc[0]
                clean_peer_name = strip_ids_from_text(str(selected_peer_row["name"] or "비교 숙소"))

                p_star = (
                    f"★ {selected_peer_row['review_scores_rating']:.2f}"
                    if pd.notna(selected_peer_row["review_scores_rating"])
                    else "미기재"
                )
                p_overall = selected_peer_row["overall_heat_score"]
                p_price_txt = (
                    f"€{selected_peer_row['price_num']:,.0f}"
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
                            f'padding:8px 12px;background:#FFFFFF;border-radius:10px;margin-bottom:6px;">'
                            f'<span style="font-size:0.88rem;font-weight:600;">{d_lbl}</span>'
                            f'<span class="{p_cls}">{psc:.1f}점</span></div>'
                        )
                    else:
                        peer_rows_html.append(
                            f'<div style="display:flex;justify-content:space-between;align-items:center;'
                            f'padding:8px 12px;background:#FFFFFF;border-radius:10px;margin-bottom:6px;">'
                            f'<span style="font-size:0.88rem;color:#78736E;">{d_lbl}</span>'
                            f'<span class="tag-soft">언급 없음</span></div>'
                        )

                role_tag = (
                    '<span class="tag-rose">동일 조건 우수 대응 숙소</span>'
                    if selected_peer_row["better_observed_profile"]
                    else '<span class="tag-soft">동일 조건 유사 참고 숙소</span>'
                )

                peer_card_html = (
                    '<div class="soft-card-rose">'
                    '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">'
                    '<div>'
                    f'{role_tag}'
                    f'<div style="font-size:1.12rem;font-weight:700;margin:6px 0 8px 0;">{clean_peer_name}</div>'
                    f'<div><span class="tag-rose">거리 {selected_peer_row["distance_km"]:.2f}km</span>'
                    f'<span class="tag-soft">{p_price_txt}</span>'
                    f'<span class="tag-soft">기온차 {selected_peer_row["temperature_gap_c"]:.1f}°C</span>'
                    f'<span class="tag-soft">AC: {selected_peer_row["ac_status"]}</span></div>'
                    '</div>'
                    '<div class="score-pair">'
                    '<div class="score-box-neutral">'
                    '<div style="font-size:0.72rem;color:#6E6A66;font-weight:600;">누적 별점</div>'
                    f'<div style="font-size:1.25rem;font-weight:700;">{p_star}</div>'
                    '</div>'
                    '<div class="score-box-rose">'
                    '<div style="font-size:0.72rem;color:#B84359;font-weight:600;">여름 쾌적점수</div>'
                    f'<div style="font-size:1.25rem;font-weight:700;color:#C9556B;">{p_overall:.1f}점</div>'
                    '</div>'
                    '</div>'
                    '</div>'
                    '<div style="font-size:0.84rem;font-weight:600;color:#B84359;margin:12px 0 8px 0;">비교 숙소 영역별 점수</div>'
                    f'{"".join(peer_rows_html)}'
                    '</div>'
                )
                st.markdown(peer_card_html, unsafe_allow_html=True)

                # 비교 숙소 카드 아래에서 숙소 선택/변경 가능
                if st.button("다른 비교 숙소 선택하기", key=f"btn_chg_peer_{s_target_lid}"):
                    st.session_state[peer_change_key] = not st.session_state[peer_change_key]

                if st.session_state[peer_change_key]:
                    peer_lbls = {}
                    for _, pr in peer_profiles.iterrows():
                        p_nm = strip_ids_from_text(str(pr["name"] or "비교 숙소"))[:24]
                        p_st = f"★{pr['review_scores_rating']:.2f}" if pd.notna(pr["review_scores_rating"]) else ""
                        peer_lbls[pr["peer_listing_id"]] = f"{p_nm} ({p_st} · {pr['distance_km']:.2f}km)"

                    new_peer = st.selectbox(
                        "비교할 이웃 숙소 고르기",
                        options=peer_opts,
                        index=peer_opts.index(st.session_state[peer_state_key]),
                        format_func=lambda x: peer_lbls.get(x, x),
                        key=f"sel_peer_box_{s_target_lid}",
                    )
                    if new_peer != st.session_state[peer_state_key]:
                        st.session_state[peer_state_key] = new_peer
                        st.rerun()

        st.write("")
        gen_clicked = st.button(
            "맞춤형 개선안 3가지 생성하기",
            type="primary",
            use_container_width=True,
            key="btn_gen_advice",
        )

        peer_id_for_key = str(selected_peer_row["peer_listing_id"]) if selected_peer_row is not None else "none"
        advice_cache_key = f"advice_{s_h_city}_{s_target_lid}_{peer_id_for_key}"
        source_flag_key = advice_cache_key + "_source"

        if gen_clicked:
            api_key = get_openrouter_key()
            involved_ids = [s_target_lid]
            if selected_peer_row is not None:
                involved_ids.append(peer_id_for_key)

            enriched_revs = fetch_enriched_reviews(s_h_city, tuple(involved_ids), evidence_df, FULL_LLM_PARQUET)

            if not api_key:
                my_neg = enriched_revs[
                    (enriched_revs["listing_id"] == s_target_lid)
                    & (enriched_revs["cooling_equipment_llm_polarity"].isin(["negative", "mixed"]))
                ]
                peer_pos = (
                    enriched_revs[
                        (enriched_revs["listing_id"] == peer_id_for_key)
                        & (
                            (enriched_revs.get("cooling_equipment_llm_polarity") == "positive")
                            | (enriched_revs.get("ventilation_shading_llm_polarity") == "positive")
                            | (enriched_revs.get("host_heat_response_llm_polarity") == "positive")
                        )
                    ]
                    if selected_peer_row is not None
                    else pd.DataFrame()
                )

                ev_table = []
                for _, r in my_neg.head(2).iterrows():
                    ev_table.append(
                        {
                            "구분": "내 숙소 리뷰",
                            "시기": str(r.get("date", "여름")),
                            "주요 내용": strip_ids_from_text(str(r.get("comments", "")))[:110] + "...",
                        }
                    )
                for _, r in peer_pos.head(2).iterrows():
                    ev_table.append(
                        {
                            "구분": "참고 숙소 리뷰",
                            "시기": str(r.get("date", "여름")),
                            "주요 내용": strip_ids_from_text(str(r.get("comments", "")))[:110] + "...",
                        }
                    )

                st.session_state[source_flag_key] = "fallback"
                st.session_state[advice_cache_key] = {
                    "evidence_rows": ev_table,
                    "problem": (
                        f"고온기 평균 체감기온이 약 {t_mean:.1f}°C인 환경에서 더위나 냉방과 관련된 손님 후기가 일부 확인되었습니다. "
                        "건물 여건이나 설비 구조에 따라 한여름 낮과 밤의 체감이 달라질 수 있습니다."
                    ),
                    "peer_note": (
                        f"인근({selected_peer_row['distance_km']:.2f}km)의 비교 숙소는 여름철 쾌적 관련 긍정 언급이 비교적 안정적으로 나타납니다. "
                        "실내 온도 관리와 안내 방식에서 참고할 만한 점이 있습니다."
                        if selected_peer_row is not None
                        else "비교할 이웃 숙소 자료가 적어 내 숙소 중심으로 안내해 드립니다."
                    ),
                    "actions": [
                        "체크인 전 실내 환기와 차광을 미리 챙겨 두시면 좋을 것 같습니다. 낮에는 직사광선을 줄이고 입실 전 바람길을 만들어 두면 처음 들어오시는 손님의 체감 온도를 낮추는 데 도움이 됩니다.",
                        "건물 특성상 에어컨 추가 설치가 어려운 경우라면 저소음 선풍기·서큘레이터와 암막 커튼을 갖추어 두시면 좋을 것 같습니다. 밤에 창문을 열기 어려운 환경일수록 바람 순환과 침구 통기성이 손님 만족에 큰 차이를 만들 수 있습니다.",
                        "숙소 안내에 냉방 설비의 위치와 작동 범위를 미리 알기 쉽게 적어 두시면 좋을 것 같습니다. 실제 이용 가능한 기기와 예상 체감을 사전에 공유하면 기대 차이로 인한 부정적인 리뷰를 줄이는 데 도움이 될 것 같습니다.",
                    ],
                }
            else:
                with st.spinner("LLM 모델이 양쪽 숙소 리뷰 원문을 대조해 실시간 개선안 작성 중입니다."):
                    ev_cols = [
                        c
                        for c in [
                            "listing_id", "date", "heat_load_type", "comments",
                            "evidence_summary_ko", "summary_review_flag", "cross_field_review_flag",
                            "cooling_equipment_llm_polarity", "ventilation_shading_llm_polarity",
                            "information_consistency_llm_polarity", "host_heat_response_llm_polarity",
                            "host_action_stage", "host_outcome",
                        ]
                        if c in enriched_revs.columns
                    ]
                    safe_target = t_row.drop(labels=["listing_id"], errors="ignore").dropna().to_dict()
                    safe_peer = (
                        selected_peer_row.drop(labels=["listing_id", "target_listing_id", "peer_listing_id"], errors="ignore")
                        .dropna()
                        .to_dict()
                        if selected_peer_row is not None
                        else None
                    )
                    safe_revs = []
                    for _, r in enriched_revs[ev_cols].head(20).iterrows():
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
                    prompt_filled = host_prompt_template.replace(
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
                        raw_out = resp.json()["choices"][0]["message"]["content"]
                        clean_out = strip_ids_from_text(raw_out)

                        ev_table = []
                        for _, r in enriched_revs.head(4).iterrows():
                            who = "참고 숙소" if (selected_peer_row is not None and r["listing_id"] == peer_id_for_key) else "내 숙소"
                            ev_table.append(
                                {
                                    "구분": who,
                                    "시기": str(r.get("date", "여름")),
                                    "리뷰 요약·발췌": strip_ids_from_text(str(r.get("comments", "")))[:115] + "...",
                                }
                            )

                        st.session_state[source_flag_key] = "llm"
                        st.session_state[advice_cache_key] = {
                            "evidence_rows": ev_table,
                            "llm_text": clean_out,
                        }
                    except Exception as e:
                        st.error(f"개선안 생성 중 문제가 발생했습니다: {e}")

        if advice_cache_key in st.session_state:
            st.markdown("---")
            st.markdown("### 호스트 폭염 대응 안내서")

            rep_main, rep_side = st.columns([2.2, 1], gap="large")

            with rep_side:
                st.markdown("**영역별 점수 비교**")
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
                        height=250,
                    )
                    fig_mini.update_layout(
                        margin=dict(l=6, r=6, t=12, b=6),
                        yaxis_range=[0, 108],
                        legend_title_text="",
                        plot_bgcolor="#FFFFFF",
                        paper_bgcolor="#FFFFFF",
                    )
                    st.plotly_chart(fig_mini, use_container_width=True)

            with rep_main:
                adv = st.session_state[advice_cache_key]
                if st.session_state.get(source_flag_key) == "llm":
                    st.markdown(
                        f'<div class="guide-section">'
                        f'<div style="font-size:0.95rem;font-weight:700;color:#2B2B2B;margin-bottom:8px;">맞춤형 개선 안내</div>'
                        f'<div style="font-size:0.92rem;line-height:1.7;color:#3A3632;white-space:pre-line;">{adv["llm_text"]}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="guide-section">'
                        f'<div style="font-size:0.95rem;font-weight:700;color:#2B2B2B;margin-bottom:6px;">현재 상황 살펴보기</div>'
                        f'<div style="font-size:0.92rem;line-height:1.68;color:#3A3632;">{adv["problem"]}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        f'<div class="guide-ref-box">'
                        f'<div style="font-size:0.95rem;font-weight:700;color:#B84359;margin-bottom:6px;">유사 숙소에서 참고할 점</div>'
                        f'<div style="font-size:0.92rem;line-height:1.68;color:#3A3632;">{adv["peer_note"]}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    act_items = "".join(
                        [f'<li style="margin-bottom:8px;">{item}</li>' for item in adv["actions"]]
                    )
                    st.markdown(
                        f'<div class="guide-tip-box">'
                        f'<div style="font-size:0.95rem;font-weight:700;color:#3A6B5C;margin-bottom:8px;">현실적인 개선 제안 3가지</div>'
                        f'<ul style="margin:0;padding-left:18px;font-size:0.92rem;line-height:1.68;color:#3A3632;">{act_items}</ul>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

                if adv.get("evidence_rows"):
                    st.markdown("**참고한 리뷰 요약 표**")
                    st.dataframe(pd.DataFrame(adv["evidence_rows"]), use_container_width=True, hide_index=True)

# =========================================================
# 7. [연구 인사이트] RQ1 ~ RQ3 요약
# =========================================================
elif st.session_state["app_mode"] == "research":
    st.markdown("### 연구 인사이트 · 여름철 쾌적 분석 요약")
    k1, k2, k3 = st.columns(3)
    k1.metric("여름철 분석 리뷰", "1,110,581건", "파리·포르투 여름 시즌")
    k2.metric("세부 판정 리뷰", "134,798건", "4개 영역·5개 요인")
    k3.metric("비교 매칭 숙소", "2,058곳", "파리 1,562곳 · 포르투 496곳")

    rq_tab = st.radio(
        "주제 선택",
        ["기온 상승과 불편 추이", "주요 불편 요인 및 별점 차이", "동일 조건 숙소 비교"],
        horizontal=True,
    )
    if rq_tab == "기온 상승과 불편 추이":
        c1, c2 = st.columns(2)
        if (FIGURES_DIR / "02_rq1_all_summer.png").exists():
            c1.image(str(FIGURES_DIR / "02_rq1_all_summer.png"), use_container_width=True)
        if (FIGURES_DIR / "04_rq1_temperature_curves.png").exists():
            c2.image(str(FIGURES_DIR / "04_rq1_temperature_curves.png"), use_container_width=True)
        if (TABLES_DIR / "rq1_adjusted_contrasts.csv").exists():
            st.dataframe(pd.read_csv(TABLES_DIR / "rq1_adjusted_contrasts.csv"), use_container_width=True, hide_index=True)
    elif rq_tab == "주요 불편 요인 및 별점 차이":
        c1, c2 = st.columns(2)
        if (FIGURES_DIR / "06_rq2_barriers_by_weather.png").exists():
            c1.image(str(FIGURES_DIR / "06_rq2_barriers_by_weather.png"), use_container_width=True)
        if (FIGURES_DIR / "08_rq2_rating_ac_comparison.png").exists():
            c2.image(str(FIGURES_DIR / "08_rq2_rating_ac_comparison.png"), use_container_width=True)
        if (TABLES_DIR / "rq2_barriers_by_heat_load_type.csv").exists():
            st.dataframe(pd.read_csv(TABLES_DIR / "rq2_barriers_by_heat_load_type.csv"), use_container_width=True, hide_index=True)
    else:
        c1, c2 = st.columns([1.2, 1])
        if (FIGURES_DIR / "09_rq3_evidence_and_positive_experience.png").exists():
            c1.image(str(FIGURES_DIR / "09_rq3_evidence_and_positive_experience.png"), use_container_width=True)
        if (TABLES_DIR / "rq3_evidence_support.csv").exists():
            st.dataframe(pd.read_csv(TABLES_DIR / "rq3_evidence_support.csv"), use_container_width=True, hide_index=True)
