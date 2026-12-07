import sqlite3
import pandas as pd
from database import DB_PATH, DATA_DIR, fetch_rows
from contextlib import closing

COURSE_PATH = DATA_DIR / "courses.xlsx"

# 강의실 번호 형식 통일
def format_room_id(room_id):
    room_id = str(room_id or "")

    if "-" not in room_id:
        return room_id

    building, number = room_id.split("-", 1)

    return f"{building.zfill(2)}-{number}"

WEEKDAYS = ["월", "화", "수", "목", "금"]
DAY_START = "09:00"
DAY_END = "18:00"

# 2. 데이터베이스 공통 함수
def execute_write(query, params=()):
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        return conn.execute(query, params).rowcount

# 4. 빈 강의실 검색
def find_empty_rooms(day, start_time, end_time, building=None):
    query = """
        SELECT *
        FROM classrooms
        WHERE room_id NOT IN (
            SELECT room_id
            FROM timetable
            WHERE day = ?
              AND start_time < ?
              AND end_time > ?
        )
    """

    params = [day, end_time, start_time]

    if building is not None:
        query += " AND building = ?"
        params.append(str(building))

    return fetch_rows(query, params)

# 6. 개인 시간표 조회
def get_schedule():
    return fetch_rows("""
        SELECT *
        FROM personal_schedule
        ORDER BY
            CASE day
                WHEN '월' THEN 1
                WHEN '화' THEN 2
                WHEN '수' THEN 3
                WHEN '목' THEN 4
                WHEN '금' THEN 5
                WHEN '토' THEN 6
                WHEN '일' THEN 7
            END,
            start_time
    """)

# 7. 개인 시간표 삭제
def delete_schedule(schedule_id):
    try:
        count = execute_write("""
            DELETE FROM personal_schedule
            WHERE schedule_id = ?
        """, (schedule_id,))

        return count > 0

    except Exception:
        return False

# 8. 공강 시간 자동 계산
def calculate_free_time():
    schedule = get_schedule()
    free_time = {}

    for day in WEEKDAYS:
        day_schedule = sorted(
            [item for item in schedule if item["day"] == day],
            key=lambda item: item["start_time"]
        )

        free_periods = []
        current_time = DAY_START

        for item in day_schedule:
            start = item["start_time"]
            end = item["end_time"]

            # 수업 시작 전 공강
            if current_time < start:
                free_periods.append({
                    "start_time": current_time,
                    "end_time": start
                })

            current_time = max(current_time, end)

        # 마지막 수업 이후 공강
        if current_time < DAY_END:
            free_periods.append({
                "start_time": current_time,
                "end_time": DAY_END
            })

        free_time[day] = free_periods

    return free_time

# 10. 전체 강의 목록 조회
def get_course_list():
    course_df = pd.read_excel(
        COURSE_PATH,
        sheet_name="courses",
        dtype=str
    ).fillna("")

    schedule_df = pd.read_excel(
        COURSE_PATH,
        sheet_name="schedules",
        dtype=str
    ).fillna("")

    courses = []

    for _, row in course_df.iterrows():
        course_id = row["course_id"]

        matched = schedule_df[
            schedule_df["course_id"] == course_id
        ]

        schedules = []

        for _, s in matched.iterrows():
            building = s["building"].lstrip("0")

            schedules.append({
                "subject": row["subject"],
                "building": building,
                "day": s["day"],
                "start_time": s["start_time"],
                "end_time": s["end_time"],
                "room": f"{building}-{s['room']}",
                "room_name": s["room_name"],
                "time_check": s["time_check"]
            })

        if not schedules:
            continue

        buildings = sorted({
            s["building"] for s in schedules
        })

        main_schedule = next(
            s for s in schedules
            if s["building"] in ["6", "14"]
        )

        courses.append({
            "course_id": course_id,
            "subject": row["subject"],
            "professor": row["professor"],
            "category": row["category"],
            "grade": row["grade"],
            "credits": row["credits"],
            "saved_count": row["saved_count"],
            "capacity": row["capacity"],
            "remarks": row["remarks"],
            "building": main_schedule["building"],
            "buildings": buildings,
            "room": main_schedule["room"],
            "schedules": schedules
        })

    return courses

# 11. 개인 시간표 과목코드 열 확인
def ensure_schedule_course_id():
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")

        columns = [
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(personal_schedule)"
            )
        ]

        if "course_id" not in columns:
            conn.execute("""
                ALTER TABLE personal_schedule
                ADD COLUMN course_id TEXT
            """)

# 12. 강의 등록 및 시간 충돌 검사
def add_course(course_id):
    course = next(
        (c for c in get_course_list()
         if c["course_id"] == course_id),
        None
    )

    if course is None:
        return False, "강의를 찾을 수 없습니다."

    try:
        ensure_schedule_course_id()

        with closing(sqlite3.connect(DB_PATH)) as conn, conn:
            conn.execute("BEGIN IMMEDIATE")

            # 중복 등록 검사
            existing = conn.execute("""
                SELECT course_id
                FROM personal_schedule
                WHERE course_id = ?
            """, (course_id,)).fetchone()

            if existing:
                return False, "이미 등록된 강의입니다."

            for schedule in course["schedules"]:

                # 수업 시간 충돌 검사
                overlap = conn.execute("""
                    SELECT subject
                    FROM personal_schedule
                    WHERE day = ?
                      AND start_time < ?
                      AND end_time > ?
                """, (
                    schedule["day"],
                    schedule["end_time"],
                    schedule["start_time"]
                )).fetchone()

                if overlap:
                    conn.rollback()
                    return False, f"'{overlap[0]}' 수업과 시간이 겹칩니다."

                # 강의 정보 저장
                conn.execute("""
                    INSERT INTO personal_schedule
                    (subject, day, start_time, end_time, room, course_id)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    schedule["subject"],
                    schedule["day"],
                    schedule["start_time"],
                    schedule["end_time"],
                    schedule["room"],
                    course_id
                ))

        return True, "시간표에 추가되었습니다."

    except Exception as e:
        return False, str(e)

# 13. 등록된 강의 일괄 삭제
def delete_course(course_id):
    try:
        ensure_schedule_course_id()

        count = execute_write("""
            DELETE FROM personal_schedule
            WHERE course_id = ?
        """, (course_id,))

        return count > 0

    except Exception:
        return False