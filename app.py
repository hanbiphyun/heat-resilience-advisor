import json
import math
import os
from pathlib import Path
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

# =========================================================
# 1. 페이지 설정 및 에어비앤비 핑크 테마 CSS
# =========================================================
st.set_page_config(
    page_title="HeatResilience Advisor · 여름철 숙소 폭염 대응 가이드",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    /* System font fallback for fast cloud rendering */

    html, body, [class*="css"] {
        font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, system-ui, Roboto, sans-serif;
        color: #222222;
    }

    .stApp {
        background-color: #FAFAFA;
    }

    .brand-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 14px 22px;
        background: #FFFFFF;
        border-bottom: 1px solid #EBEBEB;
        border-radius: 16px;
        margin-bottom: 18px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.03);
    }
    .brand-title {
        font-size: 1.35rem;
        font-weight: 800;
        color: #FF385C;
        letter-spacing: -0.02em;
    }
    .brand-sub {
        font-size: 0.88rem;
        color: #717171;
    }

    .role-card {
        background: #FFFFFF;
        border: 1.5px solid #EBEBEB;
        border-radius: 18px;
        padding: 26px 24px;
        transition: all 0.22s ease;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
        height: 100%;
    }
    .role-card:hover {
        border-color: #FF385C;
        transform: translateY(-3px);
        box-shadow: 0 10px 24px rgba(255, 56, 92, 0.12);
    }
    .role-tag {
        display: inline-block;
        background: #FFF0F3;
        color: #E31C5F;
        font-weight: 700;
        font-size: 0.78rem;
        padding: 4px 10px;
        border-radius: 999px;
        margin-bottom: 10px;
    }

    .ab-card {
        background: #FFFFFF;
        border: 1px solid #E8E8E8;
        border-radius: 16px;
        padding: 20px 22px;
        margin-bottom: 14px;
        transition: all 0.2s ease;
        box-shadow: 0 3px 12px rgba(0, 0, 0, 0.035);
    }
    .ab-card:hover {
        border-color: #FFB3C1;
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(255, 56, 92, 0.09);
    }
    .ab-card-highlight {
        background: linear-gradient(180deg, #FFF8F9 0%, #FFFFFF 35%);
        border: 1.5px solid #FF385C;
        border-radius: 16px;
        padding: 20px 22px;
        margin-bottom: 14px;
        box-shadow: 0 6px 18px rgba(255, 56, 92, 0.08);
    }

    .dual-score-wrap {
        display: flex;
        gap: 10px;
        align-items: stretch;
    }
    .star-box {
        text-align: center;
        background: #F8F9FA;
        padding: 9px 14px;
        border-radius: 12px;
        border: 1px solid #E4E4E7;
        min-width: 112px;
    }
    .heat-box {
        text-align: center;
        background: #FFF0F3;
        padding: 9px 15px;
        border-radius: 12px;
        border: 1px solid #FFCCD5;
        min-width: 132px;
    }

    .tipping-banner {
        background: linear-gradient(90deg, #FFF0F3 0%, #FFF8F9 100%);
        border-left: 5px solid #FF385C;
        border-top: 1px solid #FFCCD5;
        border-right: 1px solid #FFCCD5;
        border-bottom: 1px solid #FFCCD5;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 18px;
    }

    .pink-pill {
        display: inline-block;
        background: #FFF0F3;
        color: #D90429;
        border: 1px solid #FFCCD5;
        border-radius: 999px;
        padding: 3px 10px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 6px;
        margin-bottom: 4px;
    }
    .gray-pill {
        display: inline-block;
        background: #F4F4F5;
        color: #52525B;
        border-radius: 999px;
        padding: 3px 10px;
        font-size: 0.8rem;
        font-weight: 500;
        margin-right: 6px;
        margin-bottom: 4px;
    }
    .green-pill {
        display: inline-block;
        background: #ECFDF5;
        color: #047857;
        border: 1px solid #A7F3D0;
        border-radius: 999px;
        padding: 3px 10px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 6px;
        margin-bottom: 4px;
    }

    .rev-item {
        background: #FFFFFF;
        border: 1px solid #EFEFEF;
        border-left: 4px solid #D4D4D8;
        border-radius: 10px;
        padding: 12px 15px;
        margin-bottom: 10px;
    }
    .rev-neg { border-left-color: #FF385C; background: #FFFDFD; }
    .rev-pos { border-left-color: #10B981; background: #FAFFFD; }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #FF385C 0%, #E31C5F 100%);
        color: #FFFFFF;
        border: none;
        border-radius: 12px;
        font-weight: 700;
        padding: 0.65rem 1.2rem;
        transition: all 0.2s ease;
        box-shadow: 0 4px 12px rgba(255, 56, 92, 0.25);
    }
    div.stButton > button[kind="primary"]:hover {
        background: linear-gradient(90deg, #E31C5F 0%, #C81E51 100%);
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(255, 56, 92, 0.35);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# 2. 경로 탐색 및 API 키 로드
# =========================================================
DOMAIN_META = {
    "cooling_equipment": ("❄️ 냉방기기 성능·이용", "냉방기기"),
    "ventilation_shading": ("🌬️ 환기·창문·차광", "환기·차광"),
    "information_consistency": ("📋 사전 안내 일치", "안내일치"),
    "host_heat_response": ("💬 호스트 더위 대응", "호스트대응"),
}

BARRIER_LABELS = {
    "S1_hardware_lack_or_weak": "S1 설비 부재·성능약함",
    "S2_control_or_temp_limit": "S2 제어·온도제한",
    "S3_window_noise_security_tradeoff": "S3 창문 소음·보안",
    "S4_listing_spec_mismatch": "S4 사전 안내 불일치",
    "S5_host_delay_or_inaction": "S5 호스트 지연·미대응",
}

DEFAULT_HOST_PROMPT = """당신은 숙소 호스트의 폭염 대응 개선안을 제안합니다.
입력 JSON에는 대상 숙소, 코드로 선정한 유사 숙소, LLM 판정과 실제 리뷰 원문이 있습니다.
1. 원문에 있는 사실만 관찰 근거로 사용하고 review_id를 인용하세요. 한국어 요약은 보조 정보입니다.
2. summary_review_flag/cross_field_review_flag가 있으면 그 판정을 확인된 사실로 단정하지 마세요.
3. 단순 AC 부재와 작동불량을 구분하고, 미기록을 AC 없음으로 바꾸지 마세요.
4. 호스트 제안/실행/명시적 개선을 구분하세요. 비슷한 숙소의 결과 차이는 인과효과가 아닙니다.
5. [현재 문제와 근거], [유사 숙소에서 참고할 점], [우선 개선안 3개]를 제시하세요.
6. 제안에는 관련 낮/밤 온도 조건, 현실적으로 바로 실행 가능한 시설·운영·안내 조치, 근거 review_id를 포함하세요. 비용·효과 수치는 추측하지 마세요.
7. 근거가 부족하면 무엇이 부족한지 적고, 비교할 유사 숙소가 없으면 새 사례를 만들지 마세요.
입력: {benchmark_payload}"""


def get_default_openrouter_key() -> str:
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
        return "S등급 · 최우수"
    if score >= 70:
        return "A등급 · 우수"
    if score >= 56:
        return "B등급 · 양호"
    return "C등급 · 주의"


def haversine_km(lat1, lon1, lat2_series, lon2_series):
    r = 6371.0
    phi1 = math.radians(lat1)
    phi2 = lat2_series.astype(float).apply(math.radians)
    dphi = (lat2_series.astype(float) - lat1).apply(math.radians)
    dlambda = (lon2_series.astype(float) - lon1).apply(math.radians)
    a = (dphi / 2).apply(math.sin) ** 2 + math.cos(phi1) * phi2.apply(math.cos) * ((dlambda / 2).apply(math.sin) ** 2)
    return 2 * r * a.apply(lambda x: math.asin(min(1.0, math.sqrt(max(0.0, x)))))


@st.cache_data(show_spinner="숙소 폭염 프로필 및 행정구 데이터를 불러오는 중...")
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

    prompt_file = demo_dir / "host_recommendation_prompt.txt"
    prompt_text = prompt_file.read_text(encoding="utf-8") if prompt_file.exists() else DEFAULT_HOST_PROMPT

    temp_bins_df = pd.DataFrame()
    tbin_path = tab_dir / "rq1_temperature_bins.csv"
    if tbin_path.exists():
        temp_bins_df = pd.read_csv(tbin_path)

    return profiles, peers, evidence, prompt_text, temp_bins_df


@st.cache_data(show_spinner=False)
def fetch_enriched_reviews(city: str, listing_ids: tuple, evidence_df: pd.DataFrame, full_parquet_path):
    target_set = set(str(x).strip() for x in listing_ids)
    sub_ev = evidence_df[
        (evidence_df["city"] == city) & (evidence_df["listing_id"].isin(target_set))
    ].copy()

    counts = sub_ev["listing_id"].value_counts().to_dict()
    lacking_ids = [lid for lid in target_set if counts.get(lid, 0) < 5]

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
                extra["date"] = extra["review_month"].astype(str) + "월(여름)"
            else:
                extra["date"] = "여름"

        is_helpful = (
            (extra.get("cooling_equipment_llm_polarity") == "positive")
            | (extra.get("ventilation_shading_llm_polarity") == "positive")
            | (extra.get("host_heat_response_llm_polarity") == "positive")
            | (extra.get("host_action_stage", "none") != "none")
        )
        extra_sorted = pd.concat([extra[is_helpful], extra[~is_helpful]], ignore_index=True)
        common_cols = [c for c in sub_ev.columns if c in extra_sorted.columns]
        merged = pd.concat([sub_ev, extra_sorted[common_cols].head(20)], ignore_index=True)
        return merged.drop_duplicates(subset=["review_id"])
    except Exception:
        return sub_ev


if not DEMO_DIR.exists():
    st.error(f"`demo` 폴더를 찾을 수 없습니다. Google Drive 마운트 상태와 경로를 확인해 주세요: `{DEMO_DIR}`")
    st.stop()

profiles_df, peers_df, evidence_df, host_prompt_template, temp_bins_df = load_core_data(DEMO_DIR, TABLES_DIR)

# =========================================================
# 3. 상단 브랜드 헤더 & 모드 전환
# =========================================================
if "app_mode" not in st.session_state:
    st.session_state["app_mode"] = "landing"

st.markdown(
    """
    <div class="brand-bar">
        <div>
            <span class="brand-title">🌸 HeatResilience Advisor</span>
            <span class="brand-sub">&nbsp;·&nbsp; 파리(Paris) · 포르투(Porto) 여름철 숙소 실체감 냉방 진단 & 호스트 코치</span>
        </div>
        <div style="font-size:0.82rem; color:#717171;">
            여름 대표리뷰 1,110,581건 · LLM 정밀 추출 134,798건 기반
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

nav1, nav2, nav3, nav4 = st.columns([1.2, 1.4, 1.4, 1.4])
with nav1:
    if st.button("🏠 처음 화면", use_container_width=True):
        st.session_state["app_mode"] = "landing"
        st.rerun()
with nav2:
    if st.button(
        "🧳 게스트: 폭염 검증 숙소 Top 5",
        type="primary" if st.session_state["app_mode"] == "guest" else "secondary",
        use_container_width=True,
    ):
        st.session_state["app_mode"] = "guest"
        st.rerun()
with nav3:
    if st.button(
        "🛠️ 호스트: 반반 비교 & AI 개선안",
        type="primary" if st.session_state["app_mode"] == "host" else "secondary",
        use_container_width=True,
    ):
        st.session_state["app_mode"] = "host"
        st.rerun()
with nav4:
    if st.button(
        "📊 연구 인사이트 (RQ1~RQ3)",
        type="primary" if st.session_state["app_mode"] == "research" else "secondary",
        use_container_width=True,
    ):
        st.session_state["app_mode"] = "research"
        st.rerun()

st.write("")

# =========================================================
# 4. [랜딩 화면] 게스트 / 호스트 역할 선택
# =========================================================
if st.session_state["app_mode"] == "landing":
    st.markdown(
        """
        <div style="text-align:center; padding: 22px 12px 10px 12px;">
            <h1 style="font-size:2.05rem; font-weight:800; margin-bottom:8px; color:#222222;">
                별점 4.8점인데 여름밤엔 <span style="color:#FF385C;">찜통</span>일까?
            </h1>
            <p style="font-size:1.05rem; color:#555555; max-width:680px; margin:0 auto 24px auto; line-height:1.6;">
                기존 Airbnb 누적 별점과 실제 (폭염) 쾌적 점수를 나란히 비교해,<br>
                봄·가을 리뷰 착시 없는 검증된 숙소와 맞춤형 폭염 개선안을 확인하세요.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_left, c_right = st.columns(2, gap="large")
    with c_left:
        st.markdown(
            """
            <div class="role-card">
                <span class="role-tag">FOR GUESTS · 여행자용</span>
                <h3 style="margin-top:4px; margin-bottom:10px;">🧳 게스트로 입장하기</h3>
                <p style="color:#555555; font-size:0.95rem; line-height:1.6;">
                    • <b>파리 20개 구 · 포르투 프레게지아</b> 및 예산·숙소 유형 맞춤 검색<br>
                    • <b>기존 Airbnb 별점(★) vs (폭염) 쾌적 점수</b>를 나란히 비교한 Top 5 추천<br>
                    • 조건 일치 숙소가 0개일 때 <b>반경 2~4km 내 가장 가까운 Top 5</b> 자동 안내
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🧳 게스트 모드로 숙소 찾기 →", type="primary", use_container_width=True, key="enter_guest"):
            st.session_state["app_mode"] = "guest"
            st.rerun()

    with c_right:
        st.markdown(
            """
            <div class="role-card">
                <span class="role-tag">FOR HOSTS · 호스트용</span>
                <h3 style="margin-top:4px; margin-bottom:10px;">🛠️ 호스트로 입장하기</h3>
                <p style="color:#555555; font-size:0.95rem; line-height:1.6;">
                    • 내 숙소 ID 검색 즉시 <b>상단 기후 임계 경보(Tipping Zone)</b> 확인<br>
                    • 가까운 거리·비슷한 가격·동일 입지의 <b>우수 대응 이웃 숙소와 50:50 반반 비교</b><br>
                    • 실제 리뷰 원문 근거 기반 <b>현실적 폭염 개선안 3가지</b> LLM 실시간 생성
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🛠️ 호스트 모드로 내 숙소 진단 →", type="primary", use_container_width=True, key="enter_host"):
            st.session_state["app_mode"] = "host"
            st.rerun()

# =========================================================
# 5. [게스트 모드] 행정구 검색 -> 실체감 점수 Top 5 (0건 시 근접 반경 Top 5)
# =========================================================
elif st.session_state["app_mode"] == "guest":
    st.markdown("### 🧳 게스트 모드 · (폭염) 쾌적 검증 숙소 Top 5 추천")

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
                "행정구 선택 (파리 구 / 포르투 프레게지아)",
                options=["전체 구역"] + dist_list,
                key="g_district",
            )
        with g3:
            room_types = sorted(city_sub["room_type"].dropna().unique().tolist())
            g_room = st.selectbox("숙소 유형", options=["전체 유형"] + room_types, key="g_room")
        with g4:
            q95 = city_sub["price_num"].quantile(0.95)
            max_price_limit = int(min(1000, max(200, q95 if pd.notna(q95) else 400)))
            g_budget = st.slider("1박 최대 예산 (€)", min_value=30, max_value=max_price_limit, value=max_price_limit, step=10)

        st.markdown("**중요하게 생각하는 폭염 대응 영역 선택 (복수 선택 가능)**")
        chk_cols = st.columns(4)
        selected_domains = []
        for idx, (d_key, (d_label, _)) in enumerate(DOMAIN_META.items()):
            with chk_cols[idx]:
                if st.checkbox(d_label, value=(d_key == "cooling_equipment"), key=f"chk_{d_key}"):
                    selected_domains.append(d_key)

        if not selected_domains:
            st.info("최소 1개 영역이 필요하여 기본 영역인 **냉방기기 성능·이용** 기준으로 계산합니다.")
            selected_domains = ["cooling_equipment"]

    base_pool = profiles_df[profiles_df["city"] == g_city].copy()
    if g_room != "전체 유형":
        base_pool = base_pool[base_pool["room_type"] == g_room]
    base_pool = base_pool[base_pool["price_num"].isna() | (base_pool["price_num"] <= g_budget)]

    scores_and_cnts = base_pool.apply(lambda r: compute_weighted_experience_score(r, selected_domains), axis=1)
    base_pool["exp_score"] = [x[0] for x in scores_and_cnts]
    base_pool["sel_mentions"] = [x[1] for x in scores_and_cnts]

    valid_pool = base_pool[(base_pool["n_hot_all"] >= 10) & (base_pool["sel_mentions"] >= 3)].copy()

    if g_district == "전체 구역":
        exact_candidates = valid_pool.copy()
    else:
        exact_candidates = valid_pool[valid_pool["district"] == g_district].copy()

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
            f"✨ **{g_district}** 조건을 충족한 검증 숙소 중 (폭염) 쾌적 점수 상위 **{len(display_top5)}개**를 추천합니다. "
            f"*(총 충족 후보 {len(exact_candidates):,}개 · 자동 지역 확대 없음)*"
        )
    else:
        st.warning(
            f"⚠️ **검색하신 행정구역({g_district}) 및 조건에 해당하는 추천 후보가 없습니다.** "
            "대신 해당 행정구역 중심에서 **가장 가까운 거리 기준 Top 5 숙소**를 함께 안내해 드립니다."
        )
        dist_coords = profiles_df[(profiles_df["city"] == g_city) & (profiles_df["district"] == g_district)]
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
                f"📍 **{g_district} 중심 반경 {fallback_radius:.0f}km 이내**로 범위를 넓혀 "
                f"**가장 가까운 거리 순 Top {len(display_top5)}** 숙소를 선정했습니다."
            )
        elif display_top5.empty:
            st.info("선택하신 예산 및 숙소 유형 조건을 조금 넓혀서 다시 조회해 보세요.")

    if not display_top5.empty:
        ev_sub_all = fetch_enriched_reviews(
            g_city, tuple(display_top5["listing_id"].tolist()), evidence_df, FULL_LLM_PARQUET
        )

        for rank_idx, (_, row) in enumerate(display_top5.iterrows(), start=1):
            lid = row["listing_id"]
            r_val = row["review_scores_rating"]
            rating_num_txt = f"★ {r_val:.2f}" if pd.notna(r_val) else "미기재"
            rating_sub_txt = "Airbnb 전체 평균" if pd.notna(r_val) else "평점 정보 없음"
            price_txt = f"€{row['price_num']:,.0f} / 1박" if pd.notna(row["price_num"]) else "가격 미기재"
            night_pct = row["hot_night_share"] * 100 if pd.notna(row["hot_night_share"]) else 0.0

            dist_badge = (
                f"<span class='pink-pill'>📍 {g_district} 중심에서 {row['dist_from_center_km']:.2f}km</span>"
                if is_fallback and pd.notna(row.get("dist_from_center_km"))
                else f"<span class='gray-pill'>📍 {row['district']}</span>"
            )
            illusion_badge = (
                "<span class='pink-pill'>⚠️ 높은 별점 대비 여름 냉방 주의</span>"
                if pd.notna(r_val) and r_val >= 4.8 and row["exp_score"] < 62
                else ""
            )

            domain_pills = []
            for d_key, (_, short_lbl) in DOMAIN_META.items():
                d_sc = row[f"score_{d_key}"]
                if pd.notna(d_sc):
                    pill_cls = "green-pill" if d_sc >= 70 else ("pink-pill" if d_sc < 55 else "gray-pill")
                    domain_pills.append(f"<span class='{pill_cls}'>{short_lbl}: {d_sc:.1f}점</span>")
                else:
                    domain_pills.append(f"<span class='gray-pill'>{short_lbl}: 미언급</span>")

            st.markdown(
                f"""
                <div class="ab-card">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:12px;">
                        <div style="flex:1; min-width:260px;">
                            <span style="font-size:0.85rem; font-weight:700; color:#FF385C;">TOP {rank_idx}</span>
                            <span style="font-size:1.15rem; font-weight:800; margin-left:8px;">{row['name'] or '숙소명 미기재'}</span>
                            <span style="font-size:0.85rem; color:#717171; margin-left:6px;">(ID: {lid})</span>
                            <div style="margin-top:8px;">
                                {dist_badge}
                                <span class="gray-pill">{row['room_type']}</span>
                                <span class="gray-pill">AC: {row['ac_status']}</span>
                                <span class="gray-pill">{price_txt}</span>
                                <span class="green-pill">🌙 열대야 비중 {night_pct:.0f}% 검증</span>
                                {illusion_badge}
                            </div>
                        </div>
                        <div class="dual-score-wrap">
                            <div class="star-box">
                                <div style="font-size:0.75rem; color:#52525B; font-weight:700;">기존 누적 별점</div>
                                <div style="font-size:1.45rem; font-weight:800; color:#222222; line-height:1.18;">{rating_num_txt}</div>
                                <div style="font-size:0.74rem; color:#717171;">{rating_sub_txt}</div>
                            </div>
                            <div class="heat-box">
                                <div style="font-size:0.75rem; color:#E31C5F; font-weight:700;">(폭염) 쾌적 점수</div>
                                <div style="font-size:1.45rem; font-weight:800; color:#FF385C; line-height:1.18;">{row['exp_score']:.1f}<span style="font-size:0.88rem;">점</span></div>
                                <div style="font-size:0.74rem; color:#555555;">{score_to_grade(row['exp_score'])}</div>
                            </div>
                        </div>
                    </div>
                    <div style="margin-top:12px; padding-top:10px; border-top:1px dashed #EBEBEB;">
                        <span style="font-size:0.82rem; font-weight:700; color:#444444; margin-right:8px;">라벨별 경험 점수:</span>
                        {''.join(domain_pills)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.expander(f"🔍 [TOP {rank_idx}] 상세 진단 및 실제 게스트 리뷰 원문 펼치기"):
                d_left, d_right = st.columns([1, 1.35])
                with d_left:
                    st.markdown("**4대 영역별 평가 건수 (고온기 리뷰)**")
                    stat_rows = []
                    for d_key, (d_lbl, _) in DOMAIN_META.items():
                        stat_rows.append(
                            {
                                "영역": d_lbl,
                                "점수": f"{row[f'score_{d_key}']:.1f}점" if pd.notna(row[f"score_{d_key}"]) else "미언급",
                                "긍정(P)": int(row[f"{d_key}_positive"]),
                                "불만·혼합(N)": int(row[f"{d_key}_complaint"]),
                                "중립(Z)": int(row[f"{d_key}_neutral"]),
                            }
                        )
                    st.dataframe(pd.DataFrame(stat_rows), use_container_width=True, hide_index=True)

                    if pd.notna(row["listing_url"]):
                        st.link_button("🔗 에어비앤비 숙소 페이지 열기", row["listing_url"], use_container_width=True)

                with d_right:
                    st.markdown("**실제 고온기·열대야 게스트 리뷰 원문**")
                    lid_revs = ev_sub_all[ev_sub_all["listing_id"] == lid].copy()
                    if lid_revs.empty:
                        st.caption("수집된 상세 리뷰 원문이 없습니다.")
                    else:
                        lid_revs["is_night"] = lid_revs["heat_load_type"].eq("day_and_night")
                        lid_revs = lid_revs.sort_values(
                            by=["is_night", "prefer_for_display", "date"], ascending=[False, False, False]
                        )
                        for _, rv in lid_revs.head(4).iterrows():
                            pol = str(rv.get("cooling_equipment_llm_polarity", ""))
                            cls = "rev-item rev-pos" if pol == "positive" else ("rev-item rev-neg" if pol in ["negative", "mixed"] else "rev-item")
                            h_tag = "🔥 낮 고온+열대야" if rv.get("heat_load_type") == "day_and_night" else "☀️ 고온기"
                            active_s = [lbl for col, lbl in BARRIER_LABELS.items() if str(rv.get(col, "0")) == "1"]
                            st.markdown(
                                f"""
                                <div class="{cls}">
                                    <div style="font-size:0.78rem; color:#666666; margin-bottom:4px;">
                                        <code>{rv['review_id']}</code> · {rv.get('date', '')} · <b>{h_tag}</b> · 냉방판정: <code>{pol}</code>
                                    </div>
                                    <div style="font-size:0.9rem; line-height:1.5; color:#222222;">"{rv['comments']}"</div>
                                    <div style="font-size:0.76rem; color:#717171; margin-top:4px;">
                                        주의 포인트: {', '.join(active_s) if active_s else '특이 장벽 없음'}
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

# =========================================================
# 6. [호스트 모드] 상단 기후 경보 -> 50:50 반반 비교 -> 대형 AI 개선안 버튼
# =========================================================
elif st.session_state["app_mode"] == "host":
    st.markdown("### 🛠️ 호스트 모드 · 내 숙소 기후 진단 & 동일 조건 우수 숙소 1:1 비교")

    with st.container(border=True):
        h1, h2, h3 = st.columns([1.0, 2.2, 1.4])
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
                "내 숙소 ID 또는 숙소명 검색",
                placeholder="예: 9904109 또는 비워두면 진단 가능 숙소 목록에서 선택",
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
                st.warning("일치하는 숙소가 없습니다. 다른 ID나 키워드로 검색해 주세요.")
                st.stop()

            h_options = filtered_h["listing_id"].tolist()
            h_label_map = {}
            for _, r in filtered_h.head(300).iterrows():
                tag_txt = "비교군 있음" if r["has_peer"] else "단독진단"
                star_txt = f"★{r['review_scores_rating']:.2f}" if pd.notna(r["review_scores_rating"]) else "평점없음"
                comp_txt = (
                    f"냉방불만 {r['cooling_equipment_complaint_pct']:.0f}%"
                    if pd.notna(r["cooling_equipment_complaint_pct"])
                    else "냉방언급없음"
                )
                h_label_map[r["listing_id"]] = (
                    f"[{r['listing_id']}] {str(r['name'] or '숙소명없음')[:22]} ({star_txt} · {tag_txt} · {comp_txt})"
                )

            target_lid = st.selectbox(
                "진단할 내 숙소 선택",
                options=h_options,
                format_func=lambda x: h_label_map.get(x, x),
                key="target_lid_sel",
            )
        with h3:
            auto_key = get_default_openrouter_key()
            h_api_key = st.text_input(
                "OpenRouter Key (코랩 비밀키 자동연동됨)" if auto_key else "OpenRouter Key 입력",
                value=auto_key,
                type="password",
                help="코랩 보안 비밀(OPENROUTER_API_KEY)에 저장된 경우 자동 연결됩니다.",
            )
            h_model = st.selectbox(
                "개선안 생성 LLM",
                options=["deepseek/deepseek-v4-flash", "openai/gpt-4o-mini", "google/gemini-2.5-flash"],
                index=0,
            )

    t_row = profiles_df[(profiles_df["city"] == h_city) & (profiles_df["listing_id"] == target_lid)].iloc[0]

    # (1) 상단 고정 기후 임계 경보 카드
    t_mean = t_row["hot_temperature_mean"] if pd.notna(t_row["hot_temperature_mean"]) else 29.0
    t_night_pct = t_row["hot_night_share"] * 100 if pd.notna(t_row["hot_night_share"]) else 0.0

    if h_city == "Paris":
        tipping_msg = (
            "파리 동일 기상 구간 분석 결과, 직전 7일 체감최고기온이 <b>28°C → 32°C</b>로 올라갈 때 "
            "전체 여름 리뷰 대비 냉방 불만 검출률이 <b>4.01% → 7.13%</b>로 급증하며, 열대야 동반 시 <b>8.02%</b>까지 상승합니다."
        )
    else:
        tipping_msg = (
            "포르투 동일 기상 구간 분석 결과, 직전 7일 체감최고기온이 <b>28°C → 30°C → 32°C</b>를 넘기면서 "
            "냉방 불만 검출률이 <b>2.39% → 3.63% → 5.07%</b>로 가파르게 증가합니다."
        )

    st.markdown(
        f"""
        <div class="tipping-banner">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                <span style="font-size:1.02rem; font-weight:800; color:#D90429;">
                    🚨 기후 임계 경보 (Climate Tipping Zone) · {t_row['name'] or target_lid}
                </span>
                <span class="pink-pill">내 숙소 고온기 평균 체감기온 {t_mean:.1f}°C · 열대야 비중 {t_night_pct:.1f}%</span>
            </div>
            <p style="margin:8px 0 0 0; font-size:0.92rem; color:#333333; line-height:1.55;">
                {tipping_msg}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # (2) 50 : 50 반반 비교 뷰
    eval_scores = {d: t_row[f"score_{d}"] for d in DOMAIN_META if pd.notna(t_row[f"score_{d}"])}
    weak_domains = sorted(eval_scores.keys(), key=lambda d: eval_scores[d])[:2] if eval_scores else ["cooling_equipment"]

    raw_peers = peers_df[(peers_df["city"] == h_city) & (peers_df["target_listing_id"] == target_lid)].copy()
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

    # 왼쪽: 내 숙소 카드
    with col_me:
        my_star = f"★ {t_row['review_scores_rating']:.2f}" if pd.notna(t_row["review_scores_rating"]) else "미기재"
        my_overall = t_row["overall_heat_score"]
        my_price_txt = f"€{t_row['price_num']:,.0f}" if pd.notna(t_row["price_num"]) else "가격 미기재"

        me_pills = []
        for d_key, (d_lbl, _) in DOMAIN_META.items():
            sc = t_row[f"score_{d_key}"]
            is_weak = d_key in weak_domains and pd.notna(sc) and sc < 65
            if pd.notna(sc):
                badge_style = "pink-pill" if is_weak else "gray-pill"
                weak_mark = " (취약 영역)" if is_weak else ""
                me_pills.append(
                    f"<div style='display:flex; justify-content:space-between; padding:8px 12px; background:#FAFAFA; border-radius:10px; margin-bottom:6px;'>"
                    f"<span style='font-weight:600;'>{d_lbl}</span>"
                    f"<span class='{badge_style}'>{sc:.1f}점{weak_mark}</span></div>"
                )
            else:
                me_pills.append(
                    f"<div style='display:flex; justify-content:space-between; padding:8px 12px; background:#FAFAFA; border-radius:10px; margin-bottom:6px;'>"
                    f"<span style='color:#717171;'>{d_lbl}</span>"
                    f"<span class='gray-pill'>미언급 (데이터 없음)</span></div>"
                )

        st.markdown(
            f"""
            <div class="ab-card">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px; flex-wrap:wrap;">
                    <div>
                        <span class="gray-pill">내 숙소 · TARGET</span>
                        <h4 style="margin:6px 0 6px 0;">🏠 {t_row['name'] or target_lid}</h4>
                        <div style="margin-bottom:10px;">
                            <span class="gray-pill">{t_row['district']}</span>
                            <span class="gray-pill">{t_row['room_type']}</span>
                            <span class="gray-pill">AC: {t_row['ac_status']}</span>
                            <span class="gray-pill">{my_price_txt}</span>
                        </div>
                    </div>
                    <div class="dual-score-wrap">
                        <div class="star-box">
                            <div style="font-size:0.72rem; color:#52525B; font-weight:700;">누적 별점</div>
                            <div style="font-size:1.25rem; font-weight:800; color:#222222;">{my_star}</div>
                        </div>
                        <div class="heat-box">
                            <div style="font-size:0.72rem; color:#E31C5F; font-weight:700;">여름 쾌적점수</div>
                            <div style="font-size:1.25rem; font-weight:800; color:#FF385C;">{my_overall:.1f}점</div>
                        </div>
                    </div>
                </div>
                <div style="font-size:0.85rem; font-weight:700; color:#444444; margin:8px 0;">
                    4대 폭염 대응 영역 점수 (평가된 라벨 기준)
                </div>
                {''.join(me_pills)}
            </div>
            """,
            unsafe_allow_html=True,
        )

    # 오른쪽: 동일 조건 우수 대응 숙소 카드
    with col_peer:
        if peer_profiles.empty:
            st.markdown(
                """
                <div class="ab-card">
                    <span class="gray-pill">비교 이웃 숙소 · PEER</span>
                    <h4 style="margin:6px 0 10px 0;">동일 조건 비교 후보 없음</h4>
                    <p style="color:#666666; font-size:0.92rem; line-height:1.6;">
                        반경 2.0km 이내 · 가격 ±30% · 동일 AC 표기 · 동일 미기후 입지 · 유사 기온 조건을
                        동시에 만족하는 비교 후보가 부족합니다. 아래 버튼을 누르시면 내 숙소 리뷰 원문만으로
                        개선안을 진단해 드립니다.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            peer_opts = peer_profiles["peer_listing_id"].tolist()
            peer_lbls = {}
            for _, pr in peer_profiles.iterrows():
                role_kor = "⭐ 우수 대응 후보" if pr["better_observed_profile"] else "📎 유사 참고 숙소"
                p_star_s = f"★{pr['review_scores_rating']:.2f}" if pd.notna(pr["review_scores_rating"]) else ""
                peer_lbls[pr["peer_listing_id"]] = (
                    f"{role_kor} | [{pr['peer_listing_id']}] {str(pr['name'] or '')[:20]} ({p_star_s} · 거리 {pr['distance_km']:.2f}km)"
                )

            chosen_peer_id = st.selectbox(
                "동일 조건 비교 이웃 숙소 선택 (취약 라벨 점수 우수 순)",
                options=peer_opts,
                format_func=lambda x: peer_lbls.get(x, x),
                key=f"peer_sel_{target_lid}",
            )
            selected_peer_row = peer_profiles[peer_profiles["peer_listing_id"] == chosen_peer_id].iloc[0]

            p_star = (
                f"★ {selected_peer_row['review_scores_rating']:.2f}"
                if pd.notna(selected_peer_row["review_scores_rating"])
                else "미기재"
            )
            p_overall = selected_peer_row["overall_heat_score"]
            p_price_txt = f"€{selected_peer_row['price_num']:,.0f}" if pd.notna(selected_peer_row["price_num"]) else "가격 미기재"
            p_ratio_txt = f"{selected_peer_row['price_ratio']:.2f}x" if pd.notna(selected_peer_row["price_ratio"]) else "-"

            peer_pills = []
            for d_key, (d_lbl, _) in DOMAIN_META.items():
                psc = selected_peer_row[f"score_{d_key}"]
                if pd.notna(psc):
                    p_cls = "green-pill" if psc >= 70 else "gray-pill"
                    peer_pills.append(
                        f"<div style='display:flex; justify-content:space-between; padding:8px 12px; background:#FFF8F9; border-radius:10px; margin-bottom:6px;'>"
                        f"<span style='font-weight:600;'>{d_lbl}</span>"
                        f"<span class='{p_cls}'>{psc:.1f}점</span></div>"
                    )
                else:
                    peer_pills.append(
                        f"<div style='display:flex; justify-content:space-between; padding:8px 12px; background:#FAFAFA; border-radius:10px; margin-bottom:6px;'>"
                        f"<span style='color:#717171;'>{d_lbl}</span>"
                        f"<span class='gray-pill'>미언급 (데이터 없음)</span></div>"
                    )

            role_badge = (
                "<span class='pink-pill'>⭐ 동일 조건 우수 대응 숙소 (Benchmark)</span>"
                if selected_peer_row["better_observed_profile"]
                else "<span class='gray-pill'>📎 동일 조건 유사 참고 숙소</span>"
            )
            st.markdown(
                f"""
                <div class="ab-card-highlight">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px; flex-wrap:wrap;">
                        <div>
                            {role_badge}
                            <h4 style="margin:6px 0 6px 0;">✨ {selected_peer_row['name'] or chosen_peer_id}</h4>
                            <div style="margin-bottom:10px;">
                                <span class="pink-pill">거리 {selected_peer_row['distance_km']:.2f}km</span>
                                <span class="gray-pill">가격비 {p_ratio_txt} ({p_price_txt})</span>
                                <span class="gray-pill">기온차 {selected_peer_row['temperature_gap_c']:.1f}°C</span>
                                <span class="gray-pill">AC: {selected_peer_row['ac_status']}</span>
                            </div>
                        </div>
                        <div class="dual-score-wrap">
                            <div class="star-box">
                                <div style="font-size:0.72rem; color:#52525B; font-weight:700;">누적 별점</div>
                                <div style="font-size:1.25rem; font-weight:800; color:#222222;">{p_star}</div>
                            </div>
                            <div class="heat-box">
                                <div style="font-size:0.72rem; color:#E31C5F; font-weight:700;">여름 쾌적점수</div>
                                <div style="font-size:1.25rem; font-weight:800; color:#FF385C;">{p_overall:.1f}점</div>
                            </div>
                        </div>
                    </div>
                    <div style="font-size:0.85rem; font-weight:700; color:#E31C5F; margin:8px 0;">
                        우수 이웃 숙소의 4대 영역 점수
                    </div>
                    {''.join(peer_pills)}
                </div>
                """,
                unsafe_allow_html=True,
            )

    # (3) 반반 뷰 아래 대형 [맞춤형 개선안 생성] 버튼 & 실제 LLM 리포트
    st.write("")
    gen_clicked = st.button(
        "✨ 내 숙소 vs 우수 대응 숙소 비교 기반 · 맞춤형 개선안 3가지 생성하기",
        type="primary",
        use_container_width=True,
    )

    advice_cache_key = f"advice_{h_city}_{target_lid}_{selected_peer_row['peer_listing_id'] if selected_peer_row is not None else 'none'}_{h_model}"
    source_flag_key = advice_cache_key + "_source"

    if gen_clicked:
        involved_ids = [target_lid]
        if selected_peer_row is not None:
            involved_ids.append(str(selected_peer_row["peer_listing_id"]))

        enriched_revs = fetch_enriched_reviews(h_city, tuple(involved_ids), evidence_df, FULL_LLM_PARQUET)

        if not h_api_key.strip():
            my_neg = enriched_revs[
                (enriched_revs["listing_id"] == target_lid)
                & (enriched_revs["cooling_equipment_llm_polarity"].isin(["negative", "mixed"]))
            ]
            peer_pos = (
                enriched_revs[
                    (enriched_revs["listing_id"] == str(selected_peer_row["peer_listing_id"]))
                    & (
                        (enriched_revs.get("cooling_equipment_llm_polarity") == "positive")
                        | (enriched_revs.get("ventilation_shading_llm_polarity") == "positive")
                        | (enriched_revs.get("host_heat_response_llm_polarity") == "positive")
                    )
                ]
                if selected_peer_row is not None
                else pd.DataFrame()
            )

            my_quotes = "\n".join(
                [f"- `{r['review_id']}`: \"{str(r['comments'])[:180]}...\"" for _, r in my_neg.head(2).iterrows()]
            ) or "- 검출된 냉방 불만 리뷰 원문이 적습니다."

            peer_quotes = "\n".join(
                [f"- `{r['review_id']}`: \"{str(r['comments'])[:180]}...\"" for _, r in peer_pos.head(3).iterrows()]
            ) or "- 비교 숙소의 긍정 리뷰 원문이 부족합니다."

            st.session_state[source_flag_key] = "fallback"
            st.session_state[advice_cache_key] = (
                f"#### 1) [현재 문제와 근거]\n"
                f"대상 숙소(`{target_lid}`)는 고온기 평균 체감기온 **{t_mean:.1f}°C**(열대야 비중 **{t_night_pct:.1f}%**) 환경에 노출되어 있습니다.\n"
                f"{my_quotes}\n\n"
                f"#### 2) [우수 유사 숙소에서 참고할 점]\n"
                + (
                    f"동일 상권·가격대의 우수 숙소(`{selected_peer_row['peer_listing_id']}`, 거리 {selected_peer_row['distance_km']:.2f}km)는 "
                    f"게스트 리뷰에서 구체적인 냉방·환기·호스트 배려가 확인되었습니다.\n{peer_quotes}\n\n"
                    if selected_peer_row is not None
                    else "동일 조건 매칭 숙소가 없어 내 숙소 리뷰 기준으로만 도출했습니다.\n\n"
                )
                + "#### 3) [현실적인 우선 개선안 3개]\n"
                "1. **입실 전 선제 냉방 및 기기 작동 점검 (고온기 28°C 이상 대응):** 게스트 체크인 1~2시간 전 에어컨·선풍기 정상 작동과 리모컨 배터리를 점검하고, 폭염 예보일에는 미리 실내 온도를 낮춰 두세요.\n"
                "2. **열대야 수면용 보조 냉방·차광 세트 비치 (에어컨 증설 불가 건물 대안):** 침실용 저소음 서큘레이터·스탠드 선풍기와 암막 커튼을 비치하고, 야간 교차 환기 및 블라인드 활용 팁을 웰컴 가이드에 안내하세요.\n"
                "3. **숙소 상세페이지 냉방 스펙 및 구역 명시 (사전 기대 불일치 예방):** 에어컨 설치 위치(거실/침실 구분)와 성능 범위를 설명란에 정확히 기재해 게스트의 오해를 줄이고, 폭염 주간에는 먼저 안부 메시지를 보내세요."
            )
        else:
            with st.spinner(f"{h_model} 모델이 양쪽 숙소의 실제 리뷰 원문(원본 Parquet 보강 포함)을 분석해 개선안을 작성 중입니다..."):
                ev_cols = [
                    c
                    for c in [
                        "listing_id", "review_id", "date", "heat_load_type", "comments",
                        "evidence_summary_ko", "summary_review_flag", "cross_field_review_flag",
                        "cooling_equipment_llm_polarity", "ventilation_shading_llm_polarity",
                        "information_consistency_llm_polarity", "host_heat_response_llm_polarity",
                        "host_action_stage", "host_outcome",
                        "S1_hardware_lack_or_weak", "S2_control_or_temp_limit",
                        "S3_window_noise_security_tradeoff", "S4_listing_spec_mismatch",
                        "S5_host_delay_or_inaction",
                    ]
                    if c in enriched_revs.columns
                ]
                payload = {
                    "city": h_city,
                    "target_listing_id": target_lid,
                    "target_profile": t_row.dropna().to_dict(),
                    "benchmark_peer": selected_peer_row.dropna().to_dict() if selected_peer_row is not None else None,
                    "evidence_reviews": enriched_revs[ev_cols].head(24).to_dict(orient="records"),
                }
                prompt_filled = host_prompt_template.replace(
                    "{benchmark_payload}", json.dumps(payload, ensure_ascii=False, default=str)
                )
                try:
                    resp = requests.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {h_api_key.strip()}",
                            "Content-Type": "application/json",
                        },
                        json={
                            "model": h_model,
                            "messages": [{"role": "user", "content": prompt_filled}],
                            "temperature": 0.2,
                        },
                        timeout=60,
                    )
                    resp.raise_for_status()
                    st.session_state[source_flag_key] = "llm"
                    st.session_state[advice_cache_key] = resp.json()["choices"][0]["message"]["content"]
                except Exception as e:
                    st.error(f"OpenRouter API 호출 오류: {e}")

    if advice_cache_key in st.session_state:
        st.markdown("---")
        if st.session_state.get(source_flag_key) == "llm":
            st.success(f"🤖 **{h_model}**가 양쪽 숙소의 실제 리뷰 원문(`review_id`)을 대조해 실시간 생성한 맞춤형 개선안입니다.")
        else:
            st.info("ℹ️ OpenRouter API 키가 연결되지 않아 리뷰 원문 기반 기본 요약 모드로 표시되었습니다.")

        rep_left, rep_right = st.columns([1, 1.8], gap="large")
        with rep_left:
            st.markdown("#### 📊 라벨별 점수 한눈에 비교")
            comp_rows = []
            for d_key, (_, short_lbl) in DOMAIN_META.items():
                if pd.notna(t_row[f"score_{d_key}"]):
                    comp_rows.append({"라벨": short_lbl, "구분": "내 숙소", "점수": float(t_row[f"score_{d_key}"])})
                if selected_peer_row is not None and pd.notna(selected_peer_row[f"score_{d_key}"]):
                    comp_rows.append({"라벨": short_lbl, "구분": "우수 이웃 숙소", "점수": float(selected_peer_row[f"score_{d_key}"])})
            if comp_rows:
                fig_mini = px.bar(
                    pd.DataFrame(comp_rows),
                    x="라벨",
                    y="점수",
                    color="구분",
                    barmode="group",
                    text_auto=".0f",
                    color_discrete_map={"내 숙소": "#A1A1AA", "우수 이웃 숙소": "#FF385C"},
                    height=300,
                )
                fig_mini.update_layout(
                    margin=dict(l=10, r=10, t=20, b=10),
                    yaxis_range=[0, 108],
                    legend_title_text="",
                    plot_bgcolor="#FFFFFF",
                )
                st.plotly_chart(fig_mini, use_container_width=True)

        with rep_right:
            st.markdown("#### 💡 실제 리뷰 원문 근거 · 맞춤형 개선안 리포트")
            st.markdown(st.session_state[advice_cache_key])

# =========================================================
# 7. [연구 인사이트 탭] RQ1 ~ RQ3 핵심 결과
# =========================================================
elif st.session_state["app_mode"] == "research":
    st.markdown("### 📊 연구 분석 인사이트 (RQ1 ~ RQ3 요약)")
    k1, k2, k3 = st.columns(3)
    k1.metric("전체 여름 유효 대표리뷰", "1,110,581건", "파리·포르투 2022~2026 여름")
    k2.metric("LLM 정밀 추출 리뷰", "134,798건", "4대 영역 + 5대 세부 장벽(S1~S5)")
    k3.metric("RQ3 벤치마킹 매칭 숙소", "2,058개", "Paris 1,562개 · Porto 496개")

    rq_tab = st.radio(
        "분석 결과 선택",
        ["RQ1: 기온 상승과 불만 검출률", "RQ2: 5대 장벽 & 별점·AC 착시", "RQ3: 동일 조건 유사 숙소 매칭"],
        horizontal=True,
    )
    if rq_tab.startswith("RQ1"):
        c1, c2 = st.columns(2)
        if (FIGURES_DIR / "02_rq1_all_summer.png").exists():
            c1.image(str(FIGURES_DIR / "02_rq1_all_summer.png"), use_container_width=True)
        if (FIGURES_DIR / "04_rq1_temperature_curves.png").exists():
            c2.image(str(FIGURES_DIR / "04_rq1_temperature_curves.png"), use_container_width=True)
        if (TABLES_DIR / "rq1_adjusted_contrasts.csv").exists():
            st.dataframe(pd.read_csv(TABLES_DIR / "rq1_adjusted_contrasts.csv"), use_container_width=True, hide_index=True)
    elif rq_tab.startswith("RQ2"):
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
