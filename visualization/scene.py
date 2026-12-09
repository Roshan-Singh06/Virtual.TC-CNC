import numpy as np
import plotly.graph_objects as go


def cylinder_mesh(radius, length, center_z=0, resolution=64):
    """Return vertices and triangle indices for a watertight solid cylinder.

    The cylinder axis is the machine Z axis. Both circular ends are capped,
    so the stock is rendered as a solid billet rather than an open tube.
    """
    if radius <= 0 or length <= 0:
        raise ValueError("Cylinder radius and length must be positive")

    theta = np.linspace(0.0, 2.0 * np.pi, resolution, endpoint=False)
    z_bottom = center_z - length / 2.0
    z_top = center_z + length / 2.0

    ring_x = radius * np.cos(theta)
    ring_y = radius * np.sin(theta)

    x = np.concatenate((ring_x, ring_x, [0.0, 0.0]))
    y = np.concatenate((ring_y, ring_y, [0.0, 0.0]))
    z = np.concatenate((
        np.full(resolution, z_bottom),
        np.full(resolution, z_top),
        [z_bottom, z_top]
    ))

    bottom_center = 2 * resolution
    top_center = bottom_center + 1
    faces_i, faces_j, faces_k = [], [], []

    for idx in range(resolution):
        nxt = (idx + 1) % resolution
        bottom_a, bottom_b = idx, nxt
        top_a, top_b = resolution + idx, resolution + nxt

        # Curved outer wall.
        faces_i.extend((bottom_a, bottom_a))
        faces_j.extend((bottom_b, top_b))
        faces_k.extend((top_b, top_a))

        # End caps, with outward-facing triangle winding.
        faces_i.append(bottom_center)
        faces_j.append(bottom_b)
        faces_k.append(bottom_a)

        faces_i.append(top_center)
        faces_j.append(top_a)
        faces_k.append(top_b)

    return x, y, z, faces_i, faces_j, faces_k


def create_cylinder(
    fig,
    radius,
    length,
    center_z=0,
    color="#A6ABB2",
    name="Workpiece",
    opacity=1.0
):
    x, y, z, face_i, face_j, face_k = cylinder_mesh(
        radius, length, center_z
    )

    fig.add_trace(
        go.Mesh3d(
            x=x,
            y=y,
            z=z,
            i=face_i,
            j=face_j,
            k=face_k,
            color=color,
            opacity=opacity,
            flatshading=False,
            lighting=dict(
                ambient=0.38,
                diffuse=0.78,
                specular=0.35,
                roughness=0.55,
                fresnel=0.08
            ),
            lightposition=dict(x=120, y=160, z=240),
            name=name,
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
            line=dict(color=color, width=8),
            marker=dict(size=3, color=color),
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
            line=dict(color="white", width=2, dash="dash"),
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
    radius = stock_diameter / 2.0

    # Chuck and solid stock are aligned along the machine Z axis.
    create_chuck(
        fig,
        radius=max(radius + 8, 25),
        length=20
    )

    create_cylinder(
        fig,
        radius=radius,
        length=stock_length,
        center_z=-stock_length / 2.0,
        color="#A6ABB2",
        name="Solid Raw Stock"
    )

    create_axis(fig, stock_length + 40)

    if toolpath:
        px = [p["x"] for p in toolpath]
        pz = [p["z"] for p in toolpath]
        fig.add_trace(
            go.Scatter3d(
                x=px,
                y=[-radius - 2] * len(px),
                z=pz,
                mode="lines",
                line=dict(color="#00C8FF", width=5),
                name="Toolpath"
            )
        )

    if show_tool:
        create_tool(fig, tool_x, tool_z)

    fig.update_layout(
        title="BATLIBOI CNC TURNING CENTRE",
        height=580,
        margin=dict(l=0, r=0, t=45, b=0),
        paper_bgcolor="#101820",
        font=dict(color="white"),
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
            camera=dict(eye=dict(x=1.6, y=1.7, z=1.2))
        ),
        legend=dict(
            bgcolor="#18232D",
            font=dict(color="white")
        )
    )

    return fig
