
import numpy as np
import plotly.graph_objects as go


def cylinder_mesh(radius, length, center_z=0, resolution=48):

    theta = np.linspace(
        0, 2 * np.pi, resolution
    )

    z = np.linspace(
        center_z - length / 2,
        center_z + length / 2,
        12
    )

    theta_grid, z_grid = np.meshgrid(theta, z)

    x = radius * np.cos(theta_grid)

    y = radius * np.sin(theta_grid)

    return x, y, z_grid


def create_cylinder(
    fig,
    radius,
    length,
    center_z=0,
    color="#A6ABB2",
    name="Workpiece",
    opacity=1.0
):

    x, y, z = cylinder_mesh(
        radius,
        length,
        center_z
    )

    fig.add_trace(
        go.Surface(
            x=x,
            y=y,
            z=z,
            colorscale=[[0, color], [1, color]],
            showscale=False,
            name=name,
            opacity=opacity,
            hovertemplate=name + "<extra></extra>"
        )
    )


def create_chuck(fig, radius=30, length=20):

    create_cylinder(
        fig,
        radius,
        length,
        center_z=10,
        color="#606A78",
        name="Chuck"
    )


def create_tool(
    fig,
    x,
    z,
    tool_width=8,
    color="#F0A500"
):

    # Tool is represented by a rectangular holder and
    # a cutting insert at its working end.

    holder_x = [x, x + tool_width, x + tool_width, x]

    holder_y = [-8, -8, 8, 8]

    holder_z = [z, z, z, z]

    fig.add_trace(
        go.Scatter3d(
            x=holder_x,
            y=holder_y,
            z=holder_z,
            mode="lines+markers",
            line=dict(
                color=color,
                width=8
            ),
            marker=dict(
                size=3,
                color=color
            ),
            name="Cutting Tool"
        )
    )


def create_axis(fig, length=100):

    fig.add_trace(
        go.Scatter3d(
            x=[0, 0],
            y=[0, 0],
            z=[-length, length],
            mode="lines",
            line=dict(
                color="white",
                width=2,
                dash="dash"
            ),
            name="Spindle Axis"
        )
    )


def create_machine_scene(
    stock_diameter=52,
    stock_length=80,
    tool_x=60,
    tool_z=0,
    toolpath=None,
    show_tool=True
):

    fig = go.Figure()

    radius = stock_diameter / 2

    # Chuck and stock are shown along the Z axis.
    create_chuck(
        fig,
        radius=max(radius + 8, 25),
        length=20
    )

    create_cylinder(
        fig,
        radius=radius,
        length=stock_length,
        center_z=-stock_length / 2,
        color="#A6ABB2",
        name="Raw Stock"
    )

    create_axis(
        fig,
        stock_length + 40
    )

    if toolpath:

        px = [p["x"] for p in toolpath]

        pz = [p["z"] for p in toolpath]

        fig.add_trace(
            go.Scatter3d(
                x=px,
                y=[-radius - 2] * len(px),
                z=pz,
                mode="lines",
                line=dict(
                    color="#00C8FF",
                    width=5
                ),
                name="Toolpath"
            )
        )

    if show_tool:

        create_tool(
            fig,
            tool_x,
            tool_z
        )

    fig.update_layout(

        title="BATLIBOI CNC TURNING CENTRE",

        height=580,

        margin=dict(
            l=0,
            r=0,
            t=45,
            b=0
        ),

        paper_bgcolor="#101820",

        font=dict(
            color="white"
        ),

        scene=dict(

            bgcolor="#101820",

            xaxis=dict(
                title="X (mm)",
                backgroundcolor="#101820",
                gridcolor="#34495E"
            ),

            yaxis=dict(
                title="Y (mm)",
                backgroundcolor="#101820",
                gridcolor="#34495E"
            ),

            zaxis=dict(
                title="Z (mm)",
                backgroundcolor="#101820",
                gridcolor="#34495E"
            ),

            aspectmode="data",

            camera=dict(
                eye=dict(
                    x=1.6,
                    y=1.7,
                    z=1.2
                )
            )
        ),

        legend=dict(
            bgcolor="#18232D",
            font=dict(color="white")
        )
    )

    return fig

