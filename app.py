
import streamlit as st
import json
from pathlib import Path

from core.interpreter import FANUCInterpreter
from machine.batliboi import BatliboiMachine

from visualization.scene import create_machine_scene
from visualization.toolpath import generate_toolpath
from visualization.controller_ui import render_controller_display


ROOT = Path(__file__).parent


def load_json(filename):

    path = ROOT / "database" / filename

    with open(path, "r", encoding="utf-8") as file:

        return json.load(file)


SETTINGS = load_json("machine_settings.json")


st.set_page_config(
    page_title="Virtual CNC | Batliboi",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# -------------------------------------------------
# THEME
# -------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background-color: #111820;
        color: #E8EDF2;
    }

    h1, h2, h3 {
        color: #E8EDF2;
    }

    div[data-testid="stMetric"] {
        background: #1C2935;
        border: 1px solid #34495E;
        padding: 12px;
        border-radius: 8px;
    }

    div.stButton > button {
        background-color: #263746;
        color: white;
        border: 1px solid #536575;
        border-radius: 5px;
    }

    div.stButton > button:hover {
        background-color: #3D566D;
        color: white;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# -------------------------------------------------
# SESSION INITIALIZATION
# -------------------------------------------------

def initialize_session():

    if "interpreter" not in st.session_state:

        st.session_state.interpreter = FANUCInterpreter(
            SETTINGS
        )

    if "machine" not in st.session_state:

        st.session_state.machine = BatliboiMachine()

    if "program" not in st.session_state:

        st.session_state.program = ""

    if "loaded" not in st.session_state:

        st.session_state.loaded = False

    if "simulation_step" not in st.session_state:

        st.session_state.simulation_step = 0

    if "speed" not in st.session_state:

        st.session_state.speed = 1.0

    if "stock_diameter" not in st.session_state:

        st.session_state.stock_diameter = float(
            SETTINGS["stock"]["default_diameter"]
        )

    if "stock_length" not in st.session_state:

        st.session_state.stock_length = float(
            SETTINGS["stock"]["default_length"]
        )


initialize_session()


interpreter = st.session_state.interpreter

machine = st.session_state.machine

controller = machine.controller


# -------------------------------------------------
# HEADER
# -------------------------------------------------

st.markdown(
    """
    <div style="
        background:linear-gradient(90deg,#172C3D,#263F50);
        padding:20px;
        border-radius:10px;
        border-left:5px solid #00BFA5;
    ">
        <h1 style="margin:0;color:white;">
        ⚙ VIRTUAL CNC
        </h1>
        <h4 style="margin:5px;color:#B8CCD8;">
        BATLIBOI CNC TURNING CENTRE
        </h4>
        <p style="margin:0;color:#91A9B9;">
        FANUC SERIES 0i MATE-TD | DIGITAL MACHINING SIMULATOR
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.write("")


# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------

with st.sidebar:

    st.title("MACHINE CONTROL")

    st.caption("BATLIBOI | FANUC 0i Mate-TD")

    st.divider()

    st.subheader("Machine Mode")

    selected_mode = st.selectbox(
        "Mode Selector",
        controller.MODES,
        index=controller.MODES.index(controller.mode)
    )

    if selected_mode != controller.mode:

        controller.select_mode(selected_mode)

    st.divider()

    st.subheader("Machine Parameters")

    stock_diameter = st.number_input(
        "Stock Diameter (mm)",
        min_value=1.0,
        max_value=300.0,
        value=st.session_state.stock_diameter,
        step=1.0
    )

    stock_length = st.number_input(
        "Stock Length (mm)",
        min_value=1.0,
        max_value=500.0,
        value=st.session_state.stock_length,
        step=1.0
    )

    if st.button(
        "APPLY STOCK DIMENSIONS",
        use_container_width=True
    ):

        st.session_state.stock_diameter = stock_diameter

        st.session_state.stock_length = stock_length

        machine.set_stock(
            stock_diameter,
            stock_length
        )

        st.success("Stock parameters updated")

    st.divider()

    st.subheader("Overrides")

    feed_override = st.slider(
        "Feed Override (%)",
        0,
        150,
        controller.feed_override
    )

    spindle_override = st.slider(
        "Spindle Override (%)",
        50,
        150,
        controller.spindle_override
    )

    controller.set_feed_override(feed_override)

    controller.set_spindle_override(spindle_override)

    st.divider()

    st.subheader("Simulation Speed")

    st.session_state.speed = st.select_slider(
        "Playback Speed",
        options=[0.25, 0.5, 1.0, 2.0, 4.0],
        value=st.session_state.speed
    )

    st.caption(
        "Simulation runs independently of any physical CNC machine."
    )


# -------------------------------------------------
# TOP STATUS
# -------------------------------------------------

status = interpreter.get_status()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "MACHINE MODE",
    controller.mode
)

col2.metric(
    "SPINDLE RPM",
    f'{status["rpm"]:.0f}'
)

col3.metric(
    "TOOL NUMBER",
    f'T{status["tool"]:02d}'
)

col4.metric(
    "PROGRAM BLOCK",
    f'{status["block"]}/{status["total_blocks"]}'
)


st.divider()


# -------------------------------------------------
# MAIN LAYOUT
# -------------------------------------------------

left, right = st.columns(
    [1.65, 1],
    gap="large"
)


# -------------------------------------------------
# 3D VIEWPORT
# -------------------------------------------------

with left:

    st.subheader("3D MACHINING VIEW")

    motions = interpreter.motions

    path = generate_toolpath(motions)

    fig = create_machine_scene(

        stock_diameter=st.session_state.stock_diameter,

        stock_length=st.session_state.stock_length,

        tool_x=status["x"],

        tool_z=status["z"],

        toolpath=path

    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="cnc_3d_scene"
    )

    st.caption(
        "Browser-based 3D machine visualization. "
        "The workpiece is displayed as a solid billet with closed end faces. "
        "Progressive stock geometry removal is not implemented yet."
    )


# -------------------------------------------------
# CONTROLLER DISPLAY
# -------------------------------------------------

with right:

    st.subheader("FANUC CONTROLLER DISPLAY")

    render_controller_display(
        status,
        controller,
        st.session_state.program
    )

    st.divider()

    st.subheader("MACHINE COORDINATES")

    x_col, z_col = st.columns(2)

    x_col.metric(
        "X AXIS",
        f'{status["x"]:.3f} mm'
    )

    z_col.metric(
        "Z AXIS",
        f'{status["z"]:.3f} mm'
    )

    st.write(
        f'FEED RATE: {status["feed"]:.3f}'
    )

    st.write(
        f'SPINDLE: {status["spindle_direction"]}'
    )

    st.write(
        f'COOLANT: {"ON" if status["coolant"] else "OFF"}'
    )

    st.write(
        f'UNITS: {status["units"]}'
    )


st.divider()


# -------------------------------------------------
# PROGRAM EDITOR
# -------------------------------------------------

st.subheader("NC PROGRAM EDITOR")

uploaded_file = st.file_uploader(
    "Upload CNC program",
    type=["nc", "txt", "tap", "cnc"]
)

default_program = """O0001
G21 G99
G28 U0 W0
T0101
G50 S2000
G96 S180 M03
G00 X52.0 Z2.0 M08
G71 U1.5 R0.5
G71 P10 Q20 U0.4 W0.1 F0.25
N10 G00 X30.0
G01 Z-25.0 F0.15
X50.0
N20 Z-40.0
G70 P10 Q20
G00 X100.0 Z100.0 M09
G28 U0 W0
M05
M30
"""

if uploaded_file is not None:

    st.session_state.program = (
        uploaded_file.getvalue().decode(
            "utf-8",
            errors="replace"
        )
    )

elif not st.session_state.program:

    st.session_state.program = default_program


edited_program = st.text_area(
    "FANUC NC PROGRAM",
    value=st.session_state.program,
    height=320,
    key="nc_editor"
)

st.session_state.program = edited_program


# -------------------------------------------------
# PROGRAM OPERATIONS
# -------------------------------------------------

a, b, c, d = st.columns(4)


with a:

    if st.button(
        "LOAD PROGRAM",
        use_container_width=True
    ):

        success = interpreter.load_program(
            st.session_state.program
        )

        st.session_state.loaded = success

        st.session_state.simulation_step = 0

        if success:

            st.success("Program loaded")

        else:

            st.error("Program loading failed")


with b:

    if st.button(
        "NEXT BLOCK",
        use_container_width=True
    ):

        if not st.session_state.loaded:

            st.warning("Load the program first")

        elif controller.emergency_stop:

            st.error("Emergency stop active")

        else:

            interpreter.execute_next()

            st.session_state.simulation_step += 1


with c:

    if st.button(
        "RUN PROGRAM",
        use_container_width=True
    ):

        if not st.session_state.loaded:

            st.warning("Load the program first")

        elif controller.emergency_stop:

            st.error("Emergency stop active")

        else:

            interpreter.execute_all()


with d:

    if st.button(
        "RESET SIMULATION",
        use_container_width=True
    ):

        interpreter.reset()

        machine.reset()

        st.session_state.loaded = False

        st.session_state.simulation_step = 0

        st.rerun()


# -------------------------------------------------
# VIRTUAL OPERATOR BUTTONS
# -------------------------------------------------

st.divider()

st.subheader("OPERATOR PANEL")

button_names = [

    "CYCLE START",
    "CYCLE STOP",
    "FEED HOLD",
    "SINGLE BLOCK",
    "OPTIONAL STOP",
    "BLOCK SKIP",
    "DRY RUN",
    "RESET"

]

operator_columns = st.columns(4)

for index, button_name in enumerate(button_names):

    with operator_columns[index % 4]:

        if st.button(
            button_name,
            use_container_width=True,
            key=f"operator_{button_name}"
        ):

            controller.press_button(button_name)


st.divider()

st.subheader("SCREEN SELECT KEYS")

screen_columns = st.columns(6)

for index, screen_name in enumerate(
    ["POS", "PROG", "OFFSET", "SYSTEM", "MESSAGE", "ALARM"]
):

    with screen_columns[index]:

        if st.button(
            screen_name,
            use_container_width=True,
            key=f"screen_{screen_name}"
        ):

            controller.press_button(screen_name)


# -------------------------------------------------
# WARNINGS AND ERRORS
# -------------------------------------------------

st.divider()

st.subheader("SIMULATION DIAGNOSTICS")

for warning in status["warnings"]:

    st.warning(warning)

for error in status["errors"]:

    st.error(error)


if status["complete"]:

    st.success("PROGRAM EXECUTION COMPLETED")

elif status["running"]:

    st.info("PROGRAM READY / EXECUTION ACTIVE")


st.divider()

st.caption(
    "VIRTUAL CNC | BATLIBOI | FANUC SERIES 0i MATE-TD | "
    "Educational simulation only. Not connected to an industrial CNC."
)

