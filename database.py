
import pandas as pd
import sqlite3
from pathlib import Path
from contextlib import closing

# 1. 기본 경로
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "database" / "campus.db"

# 2. 데이터베이스 및 테이블 생성
def create_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(DB_PATH)) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS classrooms (
                room_id TEXT PRIMARY KEY,
                building TEXT,
                room_name TEXT,
                floor INTEGER
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS timetable (
                class_id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_id TEXT,
                subject TEXT,
                day TEXT,
                start_time TEXT,
                end_time TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS facilities (
                facility_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                building TEXT,
                floor INTEGER,
                category TEXT,
                operating_hours TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS personal_schedule (
                schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT,
                day TEXT,
                start_time TEXT,
                end_time TEXT,
                room TEXT
            )
        """)

        conn.commit()

    print("데이터베이스 생성 완료!")

# 3. 데이터 조회
# 데이터 조회 공통 함수
def fetch_rows(query, params=()):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        return [
            dict(row)
            for row in conn.execute(query, params)
        ]

# 강의실 조회
def get_classrooms():
    return fetch_rows("SELECT * FROM classrooms")

# 시간표 조회
def get_timetable():
    return fetch_rows("SELECT * FROM timetable")

# 4. 엑셀 데이터 전처리
def clean_value(value):
    if pd.isna(value):
        return ""

    if isinstance(value, float) and value.is_integer():
        return str(int(value))

    return str(value).strip()

def split_values(value):
    text = clean_value(value)
    return [item.strip() for item in text.split("/")] if text else []

def convert_time(value):
    text = clean_value(value).replace(" ", "")

    if text.endswith("시"):
        return f"{int(text.replace('시', '')):02d}:00"

    if text.isdigit():
        return f"{int(text):02d}:00"

    if ":" in text:
        parts = text.split(":")
        return f"{int(parts[0]):02d}:{int(parts[1]):02d}"

    raise ValueError(f"시간 형식을 확인해 주세요: {value}")

# 5. 강의시간표 엑셀 저장
def import_timetable_excel():
    df = pd.read_excel(
        DATA_DIR / "timetable.xlsx",
        dtype=object
    )

    if len(df.columns) != 6:
        raise ValueError("엑셀 열은 총 6개여야 합니다.")

    df.columns = [
        "강의명", "건물번호", "강의실 호수",
        "요일", "시작시간", "종료시간"
    ]

    timetable_rows = []
    classroom_rows = set()

    for index, row in df.iterrows():
        subject = clean_value(row["강의명"])
        building = clean_value(row["건물번호"])
        room_name = clean_value(row["강의실 호수"])

        days = split_values(row["요일"])
        starts = split_values(row["시작시간"])
        ends = split_values(row["종료시간"])

        if not subject or not building or not room_name:
            continue

        if not (len(days) == len(starts) == len(ends)):
            raise ValueError(
                f"{index + 2}번째 행의 요일과 시간 개수가 맞지 않습니다."
            )

        room_id = f"{building}-{room_name}"
        classroom_rows.add((room_id, building, room_name))

        for day, start, end in zip(days, starts, ends):
            day = day.replace("요일", "").strip()

            if day not in ["월", "화", "수", "목", "금", "토", "일"]:
                raise ValueError(f"요일을 확인해 주세요: {day}")

            timetable_rows.append((
                room_id,
                subject,
                day,
                convert_time(start),
                convert_time(end)
            ))

    with closing(sqlite3.connect(DB_PATH)) as conn, conn:

        conn.execute("DELETE FROM timetable")
        conn.execute("DELETE FROM classrooms")

        conn.executemany("""
            INSERT INTO classrooms
            (room_id, building, room_name)
            VALUES (?, ?, ?)
        """, sorted(classroom_rows))

        conn.executemany("""
            INSERT INTO timetable
            (room_id, subject, day, start_time, end_time)
            VALUES (?, ?, ?, ?, ?)
        """, timetable_rows)

    print(f"강의실 {len(classroom_rows)}개 저장 완료!")
    print(f"강의시간표 {len(timetable_rows)}개 저장 완료!")

# 6. 시설 정보 엑셀 저장
def import_facilities_excel():
    df = pd.read_excel(
        DATA_DIR / "facilities.xlsx",
        sheet_name="facilities",
        dtype={"building": str}
    )

    columns = [
        "name", "building", "floor",
        "category", "operating_hours"
    ]

    df = df[columns]

    if df.empty:
        raise ValueError("시설 데이터가 없습니다.")

    df = df.astype(object).where(pd.notna(df), None)

    with closing(sqlite3.connect(DB_PATH)) as conn, conn:

        conn.execute("DELETE FROM facilities")

        conn.executemany("""
            INSERT INTO facilities
            (name, building, floor, category, operating_hours)
            VALUES (?, ?, ?, ?, ?)
        """, df.itertuples(index=False, name=None))

    print(f"시설 정보 {len(df)}개 저장 완료!")

# 7. 데이터베이스 초기화
if __name__ == "__main__":
    create_database()
    import_timetable_excel()

    print("강의실:", len(get_classrooms()))
    print("시간표:", len(get_timetable()))