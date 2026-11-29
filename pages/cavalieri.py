import numpy as np
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(page_title="카발리에리 도구", page_icon="📐", layout="wide")

st.markdown(
    """
    <style>
    .stApp { background: #f5f8fc; }
    .block-container { max-width: 1440px; padding-top: 2rem; }
    h1, h2, h3 { color: #17324d; }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e1e9f2;
        padding: 0.8rem 1rem;
        border-radius: 0.7rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def add_cylinder(fig, radius, height, shift=0.0, color="#5b9bd5", opacity=0.28):
    theta = np.linspace(0, 2 * np.pi, 48)
    z = np.linspace(0, height, 24)
    theta_grid, z_grid = np.meshgrid(theta, z)
    x = radius * np.cos(theta_grid) + shift * z_grid / height
    y = radius * np.sin(theta_grid)
    fig.add_trace(
        go.Surface(
            x=x,
            y=y,
            z=z_grid,
            colorscale=[[0, color], [1, color]],
            opacity=opacity,
            showscale=False,
            hoverinfo="skip",
            name="원기둥",
        )
    )
    for cap_z in (0, height):
        fig.add_trace(
            go.Surface(
                x=np.array([radius * np.cos(theta) + shift * cap_z / height]),
                y=np.array([radius * np.sin(theta)]),
                z=np.full((1, len(theta)), cap_z),
                colorscale=[[0, color], [1, color]],
                opacity=opacity,
                showscale=False,
                hoverinfo="skip",
                name="",
            )
        )


def add_cone(fig, radius, height, color="#6586c4", opacity=0.3):
    theta = np.linspace(0, 2 * np.pi, 48)
    z = np.linspace(0, height, 24)
    theta_grid, z_grid = np.meshgrid(theta, z)
    section_radius = radius * z_grid / height
    fig.add_trace(
        go.Surface(
            x=section_radius * np.cos(theta_grid),
            y=section_radius * np.sin(theta_grid),
            z=z_grid,
            colorscale=[[0, color], [1, color]],
            opacity=opacity,
            showscale=False,
            hoverinfo="skip",
            name="원뿔",
        )
    )
    add_disk(fig, radius, height, color=color, opacity=opacity)


def add_hemisphere(fig, radius, color="#55a6a0", opacity=0.3):
    theta = np.linspace(0, 2 * np.pi, 48)
    z = np.linspace(0, radius, 28)
    theta_grid, z_grid = np.meshgrid(theta, z)
    section_radius = np.sqrt(np.maximum(0, radius**2 - z_grid**2))
    fig.add_trace(
        go.Surface(
            x=section_radius * np.cos(theta_grid),
            y=section_radius * np.sin(theta_grid),
            z=z_grid,
            colorscale=[[0, color], [1, color]],
            opacity=opacity,
            showscale=False,
            hoverinfo="skip",
            name="반구",
        )
    )
    cap_theta = np.linspace(0, 2 * np.pi, 48)
    fig.add_trace(
        go.Surface(
            x=np.array([radius * np.cos(cap_theta)]),
            y=np.array([radius * np.sin(cap_theta)]),
            z=np.zeros((1, len(cap_theta))),
            colorscale=[[0, color], [1, color]],
            opacity=opacity,
            showscale=False,
            hoverinfo="skip",
            name="",
        )
    )


def add_disk(
    fig,
    radius,
    height,
    color="#ef6685",
    opacity=0.82,
    inner_radius=0.0,
    center_x=0.0,
):
    theta = np.linspace(0, 2 * np.pi, 72)
    radial = np.linspace(inner_radius, radius, 12)
    theta_grid, radial_grid = np.meshgrid(theta, radial)
    fig.add_trace(
        go.Surface(
            x=radial_grid * np.cos(theta_grid) + center_x,
            y=radial_grid * np.sin(theta_grid),
            z=np.full_like(radial_grid, height),
            colorscale=[[0, color], [1, color]],
            opacity=opacity,
            showscale=False,
            hoverinfo="skip",
            name="수평 단면",
        )
    )


def style_3d(fig, radius, height, title, scene_aspect=(1, 1, 1), x_shift=0.0):
    limit = radius * 1.65
    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=17)),
        height=390,
        margin=dict(l=0, r=0, t=48, b=0),
        showlegend=False,
        scene=dict(
            xaxis=dict(visible=False, range=[-limit, limit + x_shift]),
            yaxis=dict(visible=False, range=[-limit, limit]),
            zaxis=dict(
                title="높이",
                range=[-0.08 * height, 1.12 * height],
                backgroundcolor="rgba(245,248,252,0.5)",
                gridcolor="#dce5ef",
            ),
            aspectmode="manual",
            aspectratio=dict(x=scene_aspect[0], y=scene_aspect[1], z=scene_aspect[2]),
            camera=dict(eye=dict(x=1.6, y=1.7, z=1.25)),
        ),
    )


def add_cut_plane(fig, z, radius):
    span = radius * 1.65
    fig.add_trace(
        go.Surface(
            x=np.array([[-span, span], [-span, span]]),
            y=np.array([[-span, -span], [span, span]]),
            z=np.full((2, 2), z),
            colorscale=[[0, "#f2a0b0"], [1, "#f2a0b0"]],
            opacity=0.16,
            showscale=False,
            hoverinfo="skip",
            name="절단 평면",
        )
    )


def base_figure():
    return go.Figure()


st.title("카발리에리의 원리와 구의 부피")
st.caption("높이에 따른 수평 단면을 직접 움직이며 입체도형의 부피 관계를 탐구해 봅시다.")

activity_one, activity_two = st.tabs(
    ["활동 1 · 카발리에리의 원리", "활동 2 · 구의 부피 유도"]
)

with activity_one:
    st.subheader("모양은 달라도, 같은 높이의 단면 넓이는 같을까?")
    radius_one = st.slider("밑면 반지름", 0.8, 2.0, 1.2, 0.1, key="activity1_radius")
    height_one = st.slider(
        "밑면으로부터의 높이",
        0.0,
        3.0,
        1.5,
        0.05,
        key="activity1_height",
    )
    tilt_degrees = st.slider(
        "기울어진 원기둥의 기울기 (도)",
        0,
        35,
        20,
        1,
        key="activity1_tilt",
    )
    tilt_shift = 3.0 * np.tan(np.deg2rad(tilt_degrees))
    col_a, col_b = st.columns(2)
    with col_a:
        fig_a = base_figure()
        add_cylinder(fig_a, radius_one, 3.0, color="#5b9bd5")
        add_cut_plane(fig_a, height_one, radius_one)
        add_disk(fig_a, radius_one, height_one)
        style_3d(fig_a, radius_one, 3.0, "입체도형 A · 원기둥", (1, 1, 1.5))
        st.plotly_chart(fig_a, use_container_width=True, key="activity1_cylinder")
    with col_b:
        fig_b = base_figure()
        add_cylinder(fig_b, radius_one, 3.0, shift=tilt_shift, color="#7896c7")
        add_cut_plane(fig_b, height_one, radius_one)
        add_disk(
            fig_b,
            radius_one,
            height_one,
            center_x=tilt_shift * height_one / 3.0,
        )
        style_3d(
            fig_b,
            radius_one,
            3.0,
            "입체도형 B · 기울어진 원기둥",
            (1, 1, 1.5),
            x_shift=tilt_shift,
        )
        st.plotly_chart(fig_b, use_container_width=True, key="activity1_oblique")
    st.markdown(r"### 단면 넓이 비교:  $\ S_1 = S_2 = \pi r^2$")
    st.info(
        "두 입체도형은 높이와 밑면의 넓이가 같습니다. 기울어진 원기둥도 어느 높이에서 "
        "수평으로 잘라도 단면은 반지름이 같은 원이므로, 모든 높이에서 단면 넓이가 같습니다. "
        "카발리에리의 원리에 따라 두 입체도형의 부피도 같습니다."
    )

with activity_two:
    st.subheader("원기둥에서 원뿔을 뺀 입체와 반구의 단면 비교")
    radius = st.slider("반지름 r", 0.8, 2.0, 1.2, 0.1, key="activity2_radius")
    h = st.slider(
        "밑면에서 높이 h",
        0.0,
        float(radius),
        float(radius / 2),
        0.01,
        key="activity2_height",
    )

    column_radius = radius
    cone_radius = h
    hemisphere_radius = float(np.sqrt(max(0.0, radius**2 - h**2)))
    annulus_area = float(np.pi * (column_radius**2 - cone_radius**2))
    hemisphere_area = float(np.pi * hemisphere_radius**2)

    col_cylinder, col_cone, col_hemisphere = st.columns(3)
    with col_cylinder:
        fig_cylinder = base_figure()
        add_cylinder(fig_cylinder, radius, radius, color="#5598ca")
        add_cone(fig_cylinder, radius, radius, color="#7896c7")
        add_disk(fig_cylinder, radius, h, color="#f4a0b2", inner_radius=cone_radius)
        style_3d(fig_cylinder, radius, radius, "① 원기둥 − 원뿔")
        st.plotly_chart(fig_cylinder, use_container_width=True, key="derivation_annulus")
        st.caption("분홍색 고리: 원기둥 단면에서 원뿔 단면을 뺀 부분")
    with col_cone:
        fig_cone = base_figure()
        add_cone(fig_cone, radius, radius, color="#7896c7")
        add_disk(fig_cone, cone_radius, h, color="#91a9d2")
        style_3d(fig_cone, radius, radius, "② 원뿔")
        st.plotly_chart(fig_cone, use_container_width=True, key="derivation_cone")
        st.caption(f"높이 h에서 원뿔 단면 반지름: h = {cone_radius:.3f}")
    with col_hemisphere:
        fig_hemisphere = base_figure()
        add_hemisphere(fig_hemisphere, radius)
        add_disk(fig_hemisphere, hemisphere_radius, h, color="#e97993")
        style_3d(fig_hemisphere, radius, radius, "③ 반구")
        st.plotly_chart(fig_hemisphere, use_container_width=True, key="derivation_hemisphere")
        st.caption("분홍색 원판: 높이 h에서 반구를 자른 단면")

    st.caption(
        "돔형 반구는 평평한 면을 h=0, 꼭짓점을 h=r에 둡니다. 같은 높이에서 단면 넓이가 "
        "같아지도록 원뿔은 꼭짓점을 h=0, 밑면을 h=r에 반대로 배치했습니다. 원기둥의 아래쪽 "
        "밑면은 반구의 밑면과, 위쪽 밑면은 원뿔의 밑면과 같은 높이에 있습니다."
    )

    st.markdown("#### 현재 높이의 단면 넓이")
    metric_a, metric_b, metric_diff = st.columns(3)
    metric_a.metric("원기둥 − 원뿔 단면  S₁", f"{annulus_area:.4f}")
    metric_b.metric("반구 단면  S₂", f"{hemisphere_area:.4f}")
    metric_diff.metric("넓이 차이  |S₁ − S₂|", f"{abs(annulus_area - hemisphere_area):.8f}")

    st.latex(
        r"\begin{aligned}"
        r"S_1 &= \pi r^2-\pi h^2\\"
        r"S_2 &= \pi(r^2-h^2)\\"
        r"\therefore\quad S_1 &= S_2"
        r"\end{aligned}"
    )
    st.success(
        f"현재 h = {h:.2f}일 때 두 단면의 넓이는 모두 "
        f"{annulus_area:.4f}이며, 차이는 {abs(annulus_area - hemisphere_area):.8f}입니다."
    )

    st.markdown("---")
    st.subheader("구의 부피 공식 유도")
    step_one, step_two = st.columns(2)
    with step_one:
        st.markdown("**1단계 · 원기둥과 원뿔의 부피**")
        st.latex(r"V_{\text{원기둥}}=\pi r^2\cdot r=\pi r^3")
        st.latex(r"V_{\text{원뿔}}=\frac{1}{3}\pi r^2\cdot r=\frac{1}{3}\pi r^3")
        st.markdown("**2단계 · 원기둥에서 원뿔을 뺀 부피**")
        st.latex(r"\pi r^3-\frac{1}{3}\pi r^3=\frac{2}{3}\pi r^3")
    with step_two:
        st.markdown("**3단계 · 카발리에리의 원리 적용**")
        st.write(
            "모든 높이에서 두 단면의 넓이가 같으므로, 원기둥에서 원뿔을 뺀 입체와 "
            "반구의 부피가 같습니다."
        )
        st.latex(r"V_{\text{반구}}=\frac{2}{3}\pi r^3")
        st.markdown("**4단계 · 구 전체의 부피**")
        st.latex(r"V_{\text{구}}=2V_{\text{반구}}=\boxed{\frac{4}{3}\pi r^3}")
    st.info(
        f"현재 r = {radius:.2f}일 때 구의 부피는 "
        f"{(4 / 3) * np.pi * radius**3:.4f} 입니다."
    )
