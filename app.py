import streamlit as st
from ui_helpers import load_css, show_sidebar, get_logo_base64

# 1. 기본 설정
DESKTOP_CARDS = [
    ("🏢", "캠퍼스 시설 검색",
     "도서관, 식당 등 교내 시설 정보를 찾아보세요.",
     "pages/1_Facilities.py", "시설 찾아보기"),

    ("🔎", "빈 강의실 검색",
     "원하는 요일과 시간에 비어 있는 강의실을 확인하세요.",
     "pages/2_Empty_Rooms.py", "강의실 찾아보기"),

    ("🗓️", "내 시간표",
     "수업을 등록하고 공강 시간을 관리하세요.",
     "pages/3_My_Schedule.py", "시간표 관리하기")
]

MOBILE_CARDS = [
    ("🏢", "시설 안내",
     "건물별 시설 정보를 확인하세요.",
     "pages/1_Facilities.py", "시설 찾아보기"),

    ("🔎", "빈 강의실",
     "공강 시간에 비어 있는 강의실을 찾아보세요.",
     "pages/2_Empty_Rooms.py", "강의실 찾아보기"),

    ("🗓️", "내 시간표",
     "수업을 등록하고 시간표를 관리하세요.",
     "pages/3_My_Schedule.py", "시간표 관리하기"),

    ("🗺️", "캠퍼스 지도",
     "캠퍼스 건물 위치를 확인하세요.",
     "pages/4_Campus_Map.py", "지도 보기")
]

# 2. 모바일 학교 로고
def show_mobile_brand():

    logo_base64 = get_logo_base64()

    if not logo_base64:
        return

    is_light = st.session_state.get("theme_mode", "light") == "light"
    brand_class = "mobile-light-brand" if is_light else "mobile-dark-brand"

    with st.container(key="mobile_brand"):
        st.html(f"""
        <div class="mobile-home-brand {brand_class}">
            <img src="data:image/png;base64,{logo_base64}"
                 alt="청주대학교">
            <div>
                <div class="university-name">청주대학교</div>
                <div class="university-english">CHEONGJU UNIVERSITY</div>
            </div>
        </div>
        """)

# 3. 기능 카드 출력
def show_feature_cards(cards, key):

    with st.container(key=key):
        cols = st.columns(len(cards))

        for col, (emoji, title, desc, page, button) in zip(cols, cards):

            with col:
                st.markdown(
                    f'<div class="feature-card">'
                    f'<div class="feature-icon">{emoji}</div>'
                    f'<div class="feature-title">{title}</div>'
                    f'<div class="feature-desc">{desc}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

                st.page_link(
                    page,
                    label=button,
                    icon=":material/arrow_forward:"
                )

# 4. 페이지 설정
st.set_page_config(
    page_title="CJU CAMPUS ON",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_css()
show_sidebar()
show_mobile_brand()

# 5. 홈 화면 제목
st.markdown(
    '<div class="eyebrow">SMART CAMPUS PLATFORM</div>',
    unsafe_allow_html=True
)

st.title("캠퍼스 생활을 더 스마트하게")

st.markdown(
    '<p class="hero-copy">시설을 찾고, 빈 강의실을 확인하고, 나만의 시간표를 관리해 보세요.</p>',
    unsafe_allow_html=True
)

st.markdown("")

# 6. PC 및 모바일 기능 카드
show_feature_cards(DESKTOP_CARDS, "desktop_home_cards")
show_feature_cards(MOBILE_CARDS, "home_cards")

# 7. 서비스 안내
st.markdown("")

st.markdown(
    """
    <div class="notice-card">
      <div class="notice-title">CJU CAMPUS ON</div>
      <div class="notice-text">청주대학교 학생을 위한 캠퍼스 통합 서비스입니다.</div>
      <div class="notice-sub">빈 강의실 정보는 등록된 강의 시간표를 기준으로 제공되며,
      실제 공간 사용 가능 여부와 다를 수 있습니다.</div>
    </div>
    """,
    unsafe_allow_html=True
)