
# 🎓 CJU CAMPUS ON

청주대학교 학생들을 위한 스마트 캠퍼스 통합 웹 애플리케이션

## 1. 프로젝트 소개

청주대학교 학생들이 캠퍼스 시설과 빈 강의실을 편리하게 찾고,
개인 시간표와 공강 시간을 효율적으로 관리할 수 있도록 개발한 웹 서비스입니다.

## 2. 주요 기능

- 건물별 및 층별 시설 정보 검색
- 요일 및 시간에 따른 빈 강의실 검색
- 개인 공강 시간 기반 빈 강의실 검색
- 강의 검색 및 개인 시간표 등록·삭제
- 주간 시간표 시각화
- 인터랙티브 캠퍼스 지도
- 지도와 시설 안내 연동
- 라이트모드 및 다크모드 전환
- PC 및 모바일 반응형 화면

## 3. 개발 환경

- Language: Python 3.14
- IDE: Visual Studio Code
- Framework: Streamlit
- Database: SQLite
- Data Processing: Pandas, Openpyxl
- Map: Folium, Streamlit-Folium
- Design: HTML, CSS

## 4. 실행 방법

### 라이브러리 설치

    py -3.14 -m pip install -r requirements.txt

### 프로그램 실행

    py -3.14 -m streamlit run app.py --server.address=0.0.0.0

Windows에서는 라이브러리 설치 후 start.bat 파일을
실행하여 프로그램을 시작할 수도 있습니다.

### PC 접속

http://localhost:8501

### 모바일 접속

1. PC와 스마트폰을 동일한 Wi-Fi에 연결합니다.
2. PC 터미널에서 ipconfig를 실행합니다.
3. Wi-Fi의 IPv4 주소를 확인합니다.
4. 스마트폰 브라우저에서 http://IPv4주소:8501로 접속합니다.

## 5. 프로젝트 폴더 구조

    CJU_CAMPUS_ON_FINAL/
    ├── .streamlit/
    │   └── config.toml
    ├── assets/
    │   ├── campus_map.png
    │   ├── cju_logo_transparent.png
    │   ├── common.css
    │   ├── dark.css
    │   ├── light.css
    │   └── mobile.css
    ├── data/
    │   ├── courses.xlsx
    │   ├── facilities.xlsx
    │   └── timetable.xlsx
    ├── database/
    │   └── campus.db
    ├── pages/
    │   ├── 1_Facilities.py
    │   ├── 2_Empty_Rooms.py
    │   ├── 3_My_Schedule.py
    │   └── 4_Campus_Map.py
    ├── app.py
    ├── campus_data.py
    ├── database.py
    ├── functions.py
    ├── ui_helpers.py
    ├── README.md
    ├── requirements.txt
    └── start.bat

## 6. 주요 파일 설명

| 파일 | 역할 |
|---|---|
| app.py | 메인 화면 및 서비스 소개 |
| campus_data.py | 공통 캠퍼스 건물 정보 관리 |
| database.py | 데이터베이스 생성 및 데이터 조회 |
| functions.py | 주요 기능 및 데이터 처리 |
| ui_helpers.py | 공통 UI, 테마 및 메뉴 관리 |
| common.css | 공통 디자인 관리 |
| light.css | 라이트모드 디자인 |
| dark.css | 다크모드 디자인 |
| mobile.css | 모바일 반응형 디자인 |
| requirements.txt | 필수 라이브러리 관리 |
| start.bat | Windows 프로그램 실행 |

## 7. 데이터 및 이용 안내

- 현재 빈 강의실 검색은 06동과 14동을 지원합니다.
- 등록된 강의 시간표를 기준으로 빈 강의실을 검색합니다.
- 실제 강의실 사용 가능 여부와 차이가 있을 수 있습니다.
- 개인 시간표는 SQLite 데이터베이스에 저장됩니다.
- 현재 사용자별 계정 분리 기능은 제공하지 않습니다.
- 모바일 접속 시 PC에서 프로그램이 실행 중이어야 합니다.

## 8. 기대 효과

- 캠퍼스 시설 정보 접근성 향상
- 빈 강의실 탐색 시간 단축
- 효율적인 개인 시간표 및 공강 시간 관리
- 캠퍼스 내 건물 위치 확인 편의성 향상

## 9. 향후 발전 방향

- 전체 캠퍼스 강의실 데이터 확대
- 강의 시간표 데이터 자동 업데이트
- 사용자별 계정 및 시간표 관리
- 실시간 강의실 사용 정보 제공
- 캠퍼스 시설 정보 지속적인 업데이트
