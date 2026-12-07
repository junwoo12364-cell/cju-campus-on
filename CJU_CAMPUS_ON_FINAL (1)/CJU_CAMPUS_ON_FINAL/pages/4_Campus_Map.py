import streamlit as st
import folium
from campus_data import BUILDINGS
from streamlit_folium import st_folium
from pathlib import Path
from PIL import Image
from branca.element import MacroElement, Template
from ui_helpers import load_css, show_sidebar

# 1. 기본 설정
BASE_DIR = Path(__file__).resolve().parent.parent
MAP_PATH = BASE_DIR / "assets" / "campus_map.png"

REFERENCE_WIDTH = 1408
REFERENCE_HEIGHT = 1056

# 2. 건물 정보 (번호, 명칭, X좌표, Y좌표)
buildings = BUILDINGS

# 3. 건물 버튼 HTML 생성
def create_building_button(number, name):
    return f"""
    <div class="campus-building-button">
        <span class="building-number">{number}</span>
        <span class="building-name">{name}</span>
    </div>
    """

# 4. 지도 전용 CSS
MAP_STYLE = """
<style>
    .leaflet-container {
        background: #FFFFFF !important;
    }

    .leaflet-tooltip {
        opacity: 0 !important;
        pointer-events: none !important;
    }

    .campus-building-button {
        display: inline-flex;
        align-items: center;
        background: white;
        border: 1px solid #d5d5d5;
        border-radius: 15px;
        padding: 1px 5px 1px 1px;
        white-space: nowrap;
        box-shadow: 0 1px 3px #00000030;
        cursor: pointer;
        font-family: sans-serif;
        transition: transform 0.15s ease;
        transform-origin: left center;
    }

    .campus-building-button:hover,
    .campus-building-button:active {
        transform: scale(1.2);
    }

    .campus-building-button .building-number {
        background: #0755AA;
        color: white;
        border-radius: 50%;
        min-width: 16px;
        height: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 9px;
        font-weight: bold;
    }

    .campus-building-button .building-name {
        color: #111111;
        font-size: 9px;
        font-weight: bold;
        margin-left: 3px;
    }
</style>
"""

# 5. 모바일 지도 설정
def set_mobile_map(campus_map, bounds):

    mobile_map = MacroElement()
    mobile_map.bounds = bounds

    mobile_map._template = Template("""
    {% macro script(this, kwargs) %}

    (function () {
        const map = {{ this._parent.get_name() }};

        try {
            if (!window.parent.matchMedia(
                "(max-width: 768px)"
            ).matches) {
                return;
            }
        } catch (e) {
            return;
        }

        setTimeout(function () {

            map.getContainer().style.height =
                Math.round(window.parent.innerHeight * 0.55) + "px";

            map.setMinZoom(-2);
            map.invalidateSize();

            map.fitBounds(
                {{ this.bounds | tojson }},
                {
                    padding: [8, 8],
                    animate: false
                }
            );

        }, 200);
    })();

    {% endmacro %}
    """)

    campus_map.add_child(mobile_map)

# 6. 캠퍼스 지도 생성
def create_campus_map():

    with Image.open(MAP_PATH) as image:
        width, height = image.size

    bounds = [[0, 0], [height, width]]

    campus_map = folium.Map(
        location=[height / 2, width / 2],
        crs="Simple",
        tiles=None,
        zoom_start=-0.5,
        zoom_control=True,
        dragging=True,
        scrollWheelZoom=True,
        zoom_snap=0.25,
        zoom_delta=0.5
    )

    campus_map.options.update({
        "minZoom": -0.5,
        "maxZoom": 4,
        "maxBounds": bounds,
        "maxBoundsViscosity": 1.0
    })

    # 캠퍼스 지도 이미지
    folium.raster_layers.ImageOverlay(
        image=str(MAP_PATH),
        bounds=bounds,
        opacity=1,
        interactive=False
    ).add_to(campus_map)

    campus_map.fit_bounds(bounds, padding=(20, 20))

    # 건물별 버튼 배치
    for number, name, x, y in buildings:

        location = [
            height * (1 - y / REFERENCE_HEIGHT),
            width * (x / REFERENCE_WIDTH)
        ]

        folium.Marker(
            location=location,
            icon=folium.DivIcon(
                html=create_building_button(number, name),
                icon_size=(0, 0),
                icon_anchor=(9, 9)
            ),
            tooltip=folium.Tooltip(number)
        ).add_to(campus_map)

    campus_map.get_root().header.add_child(
        folium.Element(MAP_STYLE)
    )

    set_mobile_map(campus_map, bounds)

    return campus_map

# 7. 페이지 설정
st.set_page_config(
    page_title="캠퍼스 지도 | CJU CAMPUS ON",
    page_icon="🗺️",
    layout="wide"
)

load_css()
show_sidebar()

st.markdown(
    '<div class="eyebrow">INTERACTIVE CAMPUS MAP</div>',
    unsafe_allow_html=True
)

st.title("캠퍼스 지도")
st.write("지도에서 건물을 선택하면 해당 건물의 시설 정보를 확인할 수 있습니다.")

# 8. 지도 출력
campus_map = create_campus_map()

map_version = st.session_state.get("campus_map_version", 0)

with st.container(key="campus_map_view"):
    map_result = st_folium(
        campus_map,
        use_container_width=True,
        height=780,
        returned_objects=["last_object_clicked_tooltip"],
        key=f"campus_map_{map_version}"
    )

# 9. 선택한 건물의 시설 페이지로 이동
clicked = map_result.get("last_object_clicked_tooltip")

if clicked:
    selected_number = str(clicked).strip()
    valid_numbers = {number for number, _, _, _ in buildings}

    if selected_number in valid_numbers:
        st.session_state["selected_campus_building"] = selected_number
        st.session_state["campus_map_version"] = map_version + 1

        st.switch_page("pages/1_Facilities.py")

st.caption("지도 출처: 청주대학교 공식 캠퍼스 안내")