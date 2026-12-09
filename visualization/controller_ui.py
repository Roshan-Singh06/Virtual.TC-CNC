
import streamlit as st


def render_controller_display(
    status,
    controller,
    current_program=""
):

    screen = controller.screen

    st.markdown(
        """
        <div style="
            background:#101820;
            color:#8CFF83;
            border:3px solid #59636E;
            border-radius:8px;
            padding:18px;
            font-family:monospace;
        ">
        <h3 style="color:#8CFF83;margin:0;">
        FANUC 0i MATE-TD
        </h3>
        <p style="color:#A8B7C5;">
        BATLIBOI CNC TURNING CENTRE
        </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if screen == "POS":

        st.subheader("POSITION DISPLAY")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "X AXIS",
            f'{status["x"]:.3f} mm'
        )

        c2.metric(
            "Z AXIS",
            f'{status["z"]:.3f} mm'
        )

        c3.metric(
            "FEED",
            f'{status["feed"]:.3f}'
        )

        st.metric(
            "SPINDLE RPM",
            f'{status["rpm"]:.0f}'
        )

    elif screen == "PROG":

        st.subheader("PROGRAM DISPLAY")

        st.code(
            current_program or "NO PROGRAM LOADED",
            language="text"
        )

        st.write(
            f'Executing block: {status["block"]}'
        )

    elif screen == "OFFSET":

        st.subheader("TOOL OFFSET DISPLAY")

        st.write(
            f'TOOL NUMBER: T{status["tool"]:02d}'
        )

        st.write(
            f'OFFSET NUMBER: {status["offset"]:02d}'
        )

    elif screen == "SYSTEM":

        st.subheader("SYSTEM INFORMATION")

        st.write("Controller: FANUC Series 0i Mate-TD")

        st.write("Machine: BATLIBOI")

        st.write(f'Units: {status["units"]}')

        st.write(f'Motion: G{int(status["motion"]):02d}')

    elif screen == "MESSAGE":

        st.subheader("MESSAGE DISPLAY")

        for message in status["messages"][-10:]:

            st.info(message)

    elif screen == "ALARM":

        st.subheader("ALARM DISPLAY")

        if status["errors"]:

            for error in status["errors"]:

                st.error(error)

        else:

            st.success("NO SIMULATION ERRORS")

    if status["warnings"]:

        with st.expander("SIMULATION WARNINGS"):

            for warning in status["warnings"]:

                st.warning(warning)

