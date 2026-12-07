from functions import format_room_id
import streamlit as st
from datetime import time
from ui_helpers import (
    load_css,
    show_sidebar,
    call_function,
    show_integration_notice
)

# 1. 페이지 설정
st.set_page_config(
    page_title="빈 강의실 검색 | CJU CAMPUS ON",
    page_icon="🔎",
    layout="wide"
)

load_css()
show_sidebar()

st.markdown(
    '<div class="eyebrow">SMART EMPTY ROOM</div>',
    unsafe_allow_html=True
)

st.title("빈 강의실 검색")
st.write("선택한 시간 전체에 등록된 수업이 없는 강의실을 검색합니다.")
st.caption("현재 검색 가능 건물: 06동, 14동")

show_integration_notice()

# 2. 검색 기본 설정
weekdays = ["월", "화", "수", "목", "금"]

building_map = {
    "전체 건물": None,
    "06동": "6",
    "14동": "14"
}

building_options = list(building_map)

search_mode = st.radio(
    "검색 방식",
    ["내 공강 시간으로 검색", "직접 검색"],
    horizontal=True
)

# 3. 내 공강 시간으로 검색
if search_mode == "내 공강 시간으로 검색":

    st.subheader("내 공강 시간")

    schedule, error = call_function("get_schedule")

    if error:
        st.error(error)
        st.stop()

    if not schedule:
        st.info("먼저 내 시간표에 강의를 등록해 주세요.")

        st.page_link(
            "pages/3_My_Schedule.py",
            label="내 시간표 등록하러 가기",
            icon="🗓️"
        )

        st.stop()

    free_times, error = call_function("calculate_free_time")

    if error:
        st.error(error)
        st.stop()

    st.caption("등록된 개인 시간표를 기준으로 공강을 계산합니다.")

    with st.container(border=True, key="free_room_search_box"):

        day = st.selectbox(
            "요일 선택",
            weekdays,
            format_func=lambda d: d + "요일",
            key="free_day"
        )

        periods = free_times.get(day, [])

        if not periods:
            st.info("해당 요일에는 공강 시간이 없습니다.")
            st.stop()

        selected_period = st.selectbox(
            "공강 시간 선택",
            range(len(periods)),
            format_func=lambda i: (
                f"{periods[i]['start_time']} ~ "
                f"{periods[i]['end_time']}"
            ),
            key=f"free_period_{day}"
        )

        period = periods[selected_period]
        start_text = period["start_time"]
        end_text = period["end_time"]

        building = st.selectbox(
            "건물 선택",
            building_options,
            key="free_building"
        )

        search = st.button(
            "빈 강의실 검색",
            type="primary",
            use_container_width=True,
            key="free_search"
        )

# 4. 직접 검색
else:

    with st.container(border=True, key="manual_room_search_box"):

        left, right = st.columns(2)

        with left:
            day = st.selectbox(
                "요일",
                weekdays + ["토", "일"],
                key="manual_day"
            )

            start = st.time_input(
                "시작 시간",
                value=time(10, 0),
                step=900
            )

        with right:
            building = st.selectbox(
                "건물 선택",
                building_options,
                key="manual_building"
            )

            end = st.time_input(
                "종료 시간",
                value=time(11, 0),
                step=900
            )

        start_text = start.strftime("%H:%M")
        end_text = end.strftime("%H:%M")

        search = st.button(
            "빈 강의실 검색",
            type="primary",
            use_container_width=True,
            key="manual_search"
        )

# 5. 검색 조건 검사
if not search:
    st.stop()

if start_text >= end_text:
    st.error("종료 시간은 시작 시간보다 늦어야 합니다.")
    st.stop()

# 6. 빈 강의실 조회
results, error = call_function(
    "find_empty_rooms",
    day=day,
    start_time=start_text,
    end_time=end_text,
    building=building_map[building]
)

if error:
    st.error(error)
    st.stop()

if not results:
    st.warning("해당 조건에 맞는 빈 강의실이 없습니다.")
    st.stop()

# 7. 검색 결과 출력
room_count = len(results)

st.subheader(f"검색 결과 · {room_count}개 강의실")

st.success(
    f"{day}요일 {start_text}~{end_text} "
    f"빈 강의실 {room_count}개를 찾았습니다."
)

cols = st.columns(3)

for i, room in enumerate(results):

    building_name = str(room["building"]).zfill(2)
    room_id = format_room_id(room["room_id"])

    with cols[i % 3]:
        with st.container(border=True):

            st.markdown(f"### 🚪 {room_id}")
            st.write(f"건물: {building_name}동")
            st.caption(f"🕒 {start_text} ~ {end_text}")

            st.markdown(
                '<span class="empty-room-status">● 등록된 수업 없음</span>',
                unsafe_allow_html=True
            )

st.caption(
    "※ 등록된 강의시간표 기준 결과이며, "
    "실제 공간 사용 가능 여부를 보장하지 않습니다."
)