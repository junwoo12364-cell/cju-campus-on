from campus_data import BUILDING_NAMES
import streamlit as st
from database import fetch_rows
from ui_helpers import load_css, show_sidebar

# 1. 페이지 설정
st.set_page_config(
    page_title="캠퍼스 시설 안내 | CJU CAMPUS ON",
    page_icon="🏢",
    layout="wide"
)

load_css()
show_sidebar()

# 3. 캠퍼스 건물 정보
buildings = BUILDING_NAMES

# 4. 페이지 상단
st.markdown(
    '<div class="eyebrow">CAMPUS FACILITIES</div>',
    unsafe_allow_html=True
)

st.title("캠퍼스 시설 안내")
st.write("건물을 선택하고 층별 시설 정보를 확인하세요.")

if st.button("🗺️ 캠퍼스 지도 보기", use_container_width=True):
    st.switch_page("pages/4_Campus_Map.py")

# 5. 건물 선택 및 시설 검색
selected = st.session_state.pop("selected_campus_building", None)

if selected in buildings:
    st.session_state["facility_building"] = selected

building_numbers = list(buildings)

number = st.selectbox(
    "건물 선택",
    building_numbers,
    index=building_numbers.index("6"),
    format_func=lambda n: f"{n}동 {buildings[n]}",
    key="facility_building"
)

keyword = st.text_input(
    "시설명 검색",
    placeholder="예: 실습실, 411"
)

st.divider()
st.subheader(f"🏢 {number}동 {buildings[number]}")

# 6. 시설 정보 조회
rows = fetch_rows("""
    SELECT floor, name
    FROM facilities
    WHERE building = ?
      AND name LIKE ?
    ORDER BY floor IS NULL, floor, name
""", (number, f"%{keyword.strip()}%"))

if not rows:
    st.info("등록된 시설 또는 검색 결과가 없습니다.")
    st.stop()

# 7. 층별 시설 정보 출력
st.caption(f"시설 정보 {len(rows)}개")

floors = {}

for row in rows:
    floors.setdefault(row["floor"], []).append(row["name"])

for floor, names in floors.items():
    if floor is None:
        floor_name = "층수 미확인"
    elif floor < 0:
        floor_name = f"지하 {abs(floor)}층"
    else:
        floor_name = f"{floor}층"

    with st.container(border=True):
        st.subheader(floor_name)

        for name in names:
            st.write(f"📍 {name}")

def format_room_id(room):
    room = str(room)
    return "0" + room if room.startswith("6-") else room