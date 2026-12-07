import streamlit as st
import streamlit.components.v1 as components
from html import escape
from functions import WEEKDAYS as DAYS
from functions import format_room_id as format_room
from ui_helpers import load_css, show_sidebar, show_integration_notice
from functions import (
    get_schedule,
    delete_course,
    delete_schedule,
    get_course_list,
    add_course
)

# 1. 기본 설정
COLORS = [
    "#9276D0",
    "#6DAEA0",
    "#7296CC",
    "#D99B68",
    "#CB8195",
    "#A4B96C",
    "#C6A35D"
]

PAGE_SIZE = 10
START_MINUTE = 9 * 60
END_MINUTE = 18 * 60
TABLE_HEIGHT = END_MINUTE - START_MINUTE

# 2. 공통 함수
def time_to_minutes(value):
    hour, minute = map(int, value.split(":"))
    return hour * 60 + minute

def move_course_page(page):
    st.session_state["course_page_number"] = page

# 3. 주간 시간표 HTML 생성
def create_timetable(schedule_data):

    is_light = st.session_state.get("theme_mode", "light") == "light"

    background = "#FFFFFF" if is_light else "#191822"
    border = "#DCE5F3" if is_light else "#44414E"
    text_color = "#1E304A" if is_light else "white"
    time_color = "#68788F" if is_light else "#AAAAAA"

    # 과목별 색상 지정
    subject_colors = {}

    for item in schedule_data:
        subject = item["subject"]

        if subject not in subject_colors:
            subject_colors[subject] = COLORS[
                len(subject_colors) % len(COLORS)
            ]

    html = f"""
    <div style="
        display:grid;
        grid-template-columns:45px repeat(5, 1fr);
        background:{background};
        color:{text_color};
        font-family:sans-serif;
        border:1px solid {border};
        border-radius:10px;
        overflow:hidden;
    ">
        <div></div>
    """

    # 요일 표시
    for day in DAYS:
        html += f"""
        <div style="
            text-align:center;
            padding:12px;
            border-left:1px solid {border};
        ">{day}</div>
        """

    # 왼쪽 시간 표시
    html += f'<div style="position:relative;height:{TABLE_HEIGHT}px;">'

    for hour in range(9, 18):
        html += f"""
        <div style="
            position:absolute;
            top:{(hour - 9) * 60}px;
            width:100%;
            text-align:center;
            font-size:12px;
            color:{time_color};
        ">{hour}:00</div>
        """

    html += "</div>"

    # 요일별 강의 표시
    for day in DAYS:

        html += f"""
        <div style="
            position:relative;
            height:{TABLE_HEIGHT}px;
            border-left:1px solid {border};
            background:repeating-linear-gradient(
                to bottom,
                {border} 0px,
                {border} 1px,
                transparent 1px,
                transparent 60px
            );
        ">
        """

        for item in schedule_data:

            if item["day"] != day:
                continue

            start = time_to_minutes(item["start_time"])
            end = time_to_minutes(item["end_time"])

            top = max(start, START_MINUTE) - START_MINUTE
            height = min(end, END_MINUTE) - max(start, START_MINUTE)

            if height <= 0:
                continue

            color = subject_colors[item["subject"]]
            subject = escape(item["subject"])
            room = escape(format_room(item["room"]))

            html += f"""
            <div style="
                position:absolute;
                top:{top}px;
                height:{height}px;
                left:2px;
                right:2px;
                background:{color};
                border-radius:4px;
                padding:6px;
                box-sizing:border-box;
                overflow:hidden;
                font-size:13px;
                color:white;
            ">
                <b>{subject}</b><br>
                {room}<br>
                {item["start_time"]} ~ {item["end_time"]}
            </div>
            """

        html += "</div>"

    return html + "</div>"

# 4. 모바일 시간표 스타일
MOBILE_TABLE_STYLE = """
<style>
    @media screen and (max-width: 768px) {

        .weekly-table {
            zoom: 0.7;
            width: 100%;
        }

        .weekly-table > div {
            grid-template-columns:
                32px repeat(5, minmax(0, 1fr)) !important;
        }

        .weekly-table div {
            overflow-wrap: anywhere;
        }

        .weekly-table b {
            font-size: 12px;
        }

        .weekly-table > div > div {
            min-width: 0;
        }

        .weekly-table > div > div:nth-child(7) {
            white-space: nowrap;
            font-size: 11px;
        }

        .weekly-table > div > div:nth-child(7) div {
            font-size: 11px !important;
        }
    }
</style>
"""

# 5. 페이지 설정
st.set_page_config(
    page_title="내 시간표 | CJU CAMPUS ON",
    page_icon="🗓️",
    layout="wide"
)

load_css()
show_sidebar()

st.markdown(
    '<div class="eyebrow">MY CAMPUS</div>',
    unsafe_allow_html=True
)

st.title("내 시간표")
st.write("수업을 등록하고 주간 시간표와 공강 정보를 확인하세요.")

show_integration_notice()

if st.button(
    "🔎 내 공강 시간으로 빈 강의실 찾기",
    use_container_width=True,
    type="primary"
):
    st.switch_page("pages/2_Empty_Rooms.py")

# 6. 주간 시간표 출력
st.subheader("📅 주간 시간표")

schedule_data = get_schedule()
timetable_html = create_timetable(schedule_data)

with st.container(key="desktop_timetable"):
    components.html(
        timetable_html,
        height=600,
        scrolling=False
    )

with st.container(key="weekly_timetable"):
    st.html(
        MOBILE_TABLE_STYLE
        + '<div class="weekly-table">'
        + timetable_html
        + '</div>'
    )

# 7. 등록된 강의
st.subheader("📚 등록된 강의")

if not schedule_data:
    st.info("등록된 강의가 없습니다.")

else:
    grouped_courses = {}

    for item in schedule_data:
        course_id = item.get("course_id")

        group_key = (
            f"course_{course_id}"
            if course_id
            else f"single_{item['schedule_id']}"
        )

        grouped_courses.setdefault(group_key, []).append(item)

    for group_key, items in grouped_courses.items():

        first = items[0]
        course_id = first.get("course_id")

        with st.container(
            border=True,
            key=f"registered_card_{group_key}"
        ):
            left, right = st.columns([4, 1])

            with left:
                st.markdown(f"**{first['subject']}**")

                if course_id:
                    st.caption(f"과목코드: {course_id}")

                for item in items:
                    st.write(
                        f"{item['day']}요일 "
                        f"{item['start_time']} ~ "
                        f"{item['end_time']} | "
                        f"{format_room(item['room'])}"
                    )

            with right:
                if st.button(
                    "삭제",
                    key=f"delete_{group_key}",
                    use_container_width=True
                ):
                    success = (
                        delete_course(course_id)
                        if course_id
                        else delete_schedule(first["schedule_id"])
                    )

                    if success:
                        st.rerun()
                    else:
                        st.error("삭제에 실패했습니다.")

# 8. 강의 검색 및 필터
st.subheader("🔎 강의 검색")

courses = get_course_list()

course_keyword = st.text_input(
    "과목명 또는 교수명 검색",
    placeholder=""
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    course_building = st.selectbox(
        "건물",
        ["전체", "06동", "14동"]
    )

with col2:
    course_category = st.selectbox(
        "이수구분",
        ["전체", "전공필수", "전공선택",
         "교양필수", "교양선택"]
    )

with col3:
    course_grade = st.selectbox(
        "학년",
        ["전체", "1학년", "2학년", "3학년",
         "4학년", "5학년", "공통"]
    )

with col4:
    course_credits = st.selectbox(
        "학점",
        ["전체", "1", "2", "3", "4", "5"]
    )

keyword = course_keyword.strip().lower()
building = course_building.replace("동", "").lstrip("0")

filtered_courses = []

for course in courses:

    if (
        keyword not in course["subject"].lower()
        and keyword not in course["professor"].lower()
        and keyword not in str(course["course_id"]).lower()
    ):
        continue

    if course_building != "전체" and building not in course["buildings"]:
        continue

    if course_category != "전체" and course["category"] != course_category:
        continue

    if course_grade != "전체" and course["grade"] != course_grade:
        continue

    if course_credits != "전체" and course["credits"] != course_credits:
        continue

    filtered_courses.append(course)

course_count = len(filtered_courses)

st.caption(f"검색 결과: {course_count}개 강의")

if not filtered_courses:
    st.info("검색 조건에 맞는 강의가 없습니다.")
    st.stop()

# 9. 페이지 번호 계산
total_pages = (course_count + PAGE_SIZE - 1) // PAGE_SIZE

search_conditions = (
    course_keyword,
    course_building,
    course_category,
    course_grade,
    course_credits
)

if st.session_state.get("course_search_conditions") != search_conditions:
    st.session_state["course_search_conditions"] = search_conditions
    st.session_state["course_page_number"] = 1

course_page = min(
    st.session_state.get("course_page_number", 1),
    total_pages
)

st.session_state["course_page_number"] = course_page

page_start = (course_page - 1) * PAGE_SIZE
page_end = page_start + PAGE_SIZE

# 10. 강의 목록 출력 및 등록
for course in filtered_courses[page_start:page_end]:

    course_id = course["course_id"]

    with st.container(
        border=True,
        key=f"course_card_{course_id}"
    ):
        st.markdown(f"### {course['subject']}")

        professor = course["professor"] or "미등록"
        st.write(f"담당 교수: {professor}")

        st.caption(
            f"{course['category']} · "
            f"{course['grade']} · "
            f"{course['credits']}학점"
        )

        st.caption(f"과목코드: {course_id}")

        for schedule in course["schedules"]:
            st.write(
                f"📍 {format_room(schedule['room'])} "
                f"{schedule['room_name']}"
            )

            st.write(
                f"{schedule['day']}요일 "
                f"{schedule['start_time']} ~ "
                f"{schedule['end_time']}"
            )

            if schedule["time_check"]:
                st.caption("※ 교시 시간 확인 필요")

        st.caption(course["remarks"])

        if st.button(
            "＋ 시간표에 추가",
            key=f"add_course_{course_id}",
            use_container_width=True,
            type="primary"
        ):
            success, message = add_course(course_id)

            if success:
                st.rerun()
            else:
                st.warning(message)

# 11. 페이지네이션
st.divider()

st.caption(
    f"총 {course_count}개 강의 · "
    f"{course_page} / {total_pages} 페이지"
)

first_page = ((course_page - 1) // 3) * 3 + 1

page_buttons = [
    ("≪", 1),
    ("❮", max(1, course_page - 1)),
    (str(first_page), first_page),
    (str(first_page + 1), first_page + 1),
    (str(first_page + 2), first_page + 2),
    ("❯", min(total_pages, course_page + 1)),
    ("≫", total_pages)
]

with st.container(key="course_pagination"):

    cols = st.columns(7)

    for i, (label, target) in enumerate(page_buttons):

        is_number = i in (2, 3, 4)

        if is_number and target > total_pages:
            continue

        is_current = is_number and target == course_page

        is_disabled = (
            (i in (0, 1) and course_page == 1)
            or (i in (5, 6) and course_page == total_pages)
        )

        with cols[i]:
            st.button(
                label,
                key=f"course_nav_{i}",
                type="primary" if is_current else "secondary",
                use_container_width=True,
                disabled=is_disabled,
                on_click=move_course_page,
                args=(target,)
            )