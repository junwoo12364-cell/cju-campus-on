import base64
import streamlit as st
from pathlib import Path

# 1. 기본 설정
ASSETS_DIR = Path(__file__).parent / "assets"
LOGO_PATH = ASSETS_DIR / "cju_logo_transparent.png"

# 페이지 경로, PC 메뉴명, 모바일 메뉴명, 아이콘
MENUS = [
    ("app.py", "홈", "홈", "🏠"),
    ("pages/1_Facilities.py", "캠퍼스 시설 안내", "시설", "🏢"),
    ("pages/2_Empty_Rooms.py", "빈 강의실 검색", "검색", "🔎"),
    ("pages/3_My_Schedule.py", "내 시간표", "시간표", "🗓️"),
    ("pages/4_Campus_Map.py", "캠퍼스 지도", "지도", "🗺️")
]

# 2. 테마 전환 및 CSS 적용
def load_css():
    theme = st.session_state.setdefault("theme_mode", "light")

    button_label = (
        "🌙 다크모드" if theme == "light"
        else "☀️ 라이트모드"
    )

    if st.button(button_label, key="theme_switch"):
        st.session_state["theme_mode"] = (
            "dark" if theme == "light" else "light"
        )

        st.rerun()

    for filename in [f"{theme}.css", "mobile.css"]:
        css_path = ASSETS_DIR / filename

        if css_path.exists():
            css_text = css_path.read_text(encoding="utf-8")

            if filename == f"{theme}.css":
                css_text = (ASSETS_DIR / "common.css").read_text(
                    encoding="utf-8"
                ) + "\n" + css_text

            st.markdown(
                f"<style>{css_text}</style>",
                unsafe_allow_html=True
            )

    show_mobile_nav()

# 3. 모바일 하단 메뉴
def show_mobile_nav():
    with st.container(key="mobile_nav"):
        cols = st.columns(len(MENUS))

        for col, (page, _, label, icon) in zip(cols, MENUS):
            with col:
                st.page_link(
                    page,
                    label=label,
                    icon=icon,
                    use_container_width=True
                )

# 4. PC 사이드바
def show_sidebar():
    with st.sidebar:

        logo_base64 = get_logo_base64()

        if logo_base64:

            st.html(f"""
            <div class="sidebar-school-brand">
                <img class="sidebar-school-logo"
                    src="data:image/png;base64,{logo_base64}"
                    alt="청주대학교">

                <div>
                    <div class="sidebar-school-name">청주대학교</div>
                    <div class="sidebar-school-eng">CHEONGJU UNIVERSITY</div>
                </div>
            </div>
            """)

        st.markdown("# 🎓 CJU CAMPUS ON")
        st.divider()
        st.markdown("### 메뉴")

        for page, label, _, icon in MENUS:
            st.page_link(page, label=label, icon=icon)

# 5. 서비스 연결 상태 확인
def integration_status():
    try:
        import functions  # noqa: F401
        return True

    except Exception:
        return False

def show_integration_notice():
    if not integration_status():
        st.error("서비스 연결에 문제가 발생했습니다.")

# 6. 기능 호출 및 오류 처리
def call_function(name, *args, **kwargs):
    try:
        import functions

        fn = getattr(functions, name)
        return fn(*args, **kwargs), None

    except ModuleNotFoundError:
        return None, "서비스를 불러올 수 없습니다."

    except AttributeError:
        return None, "현재 해당 기능을 이용할 수 없습니다."

    except Exception as exc:
        print(f"[ERROR] {name}: {exc}")
        return None, "오류가 발생했습니다. 다시 시도해 주세요."

# 학교 로고 불러오기
def get_logo_base64():
    if not LOGO_PATH.exists():
        return None

    return base64.b64encode(
        LOGO_PATH.read_bytes()
    ).decode("utf-8")