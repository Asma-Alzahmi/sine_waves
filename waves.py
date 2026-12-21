# waves.py — Streamlit animated 3D waves with spatial motion

# -----------------------------
# Imports
# -----------------------------
import time
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

# -----------------------------
# Streamlit page setup
# -----------------------------
st.set_page_config(page_title="Waves Generation", layout="wide")
st.title("Waves Generation — Dynamic 3D Sea Wave Simulation ")

# -----------------------------
# Sidebar controls
# -----------------------------
st.sidebar.header("Controls")

# Wave amplitude, frequency, and temporal speed scaling
A = st.sidebar.slider("Amplitude ", 0.1, 0.6, 0.3, 0.01)
freq_factor = st.sidebar.slider("Frequency Scale", 0.5, 2.0, 1.0, 0.01)     # scales spatial frequency (k)
time_speed = st.sidebar.slider("Time Speed (ω scale)", 0.2, 3.0, 1.0, 0.05)  # scales temporal frequencies

# Spatial drift controls (for visible propagation across X/Y plane)
drift_speed = st.sidebar.slider("Drift Speed (units/sec)", 0.0, 5.0, 1.5, 0.1)
drift_dir_deg = st.sidebar.slider("Drift Direction (deg)", 0, 359, 30, 1)

# Rendering and animation settings
grid_n = st.sidebar.slider("Grid Resolution (N×N)", 80, 220, 160, 20)
fps = st.sidebar.slider("FPS", 5, 30, 15, 1)
duration = st.sidebar.slider("Duration (seconds)", 2, 30, 10, 1)
auto_rotate = st.sidebar.checkbox("Auto-rotate camera", False)  # off by default so the motion is obvious
zlim = st.sidebar.slider("Z limits", -2.0, 2.0, (-1.0, 1.0), 0.1)
noise_sigma = st.sidebar.slider("Noise (σ)", 0.0, 0.08, 0.03, 0.01)

# Buttons for animation control
c1, c2 = st.sidebar.columns(2)
start = c1.button("Start")
stop = c2.button("Stop")

# -----------------------------
# Session state for running flag
# -----------------------------
if "running" not in st.session_state:
    st.session_state.running = False

if start:
    st.session_state.running = True
if stop:
    st.session_state.running = False

# -----------------------------
# Wave constants (from original)
# -----------------------------
# Spatial wavenumbers (k) and angular temporal frequencies (omega)
k1, k2, k3 = 2 * np.pi / 3,  2 * np.pi / 4,  2 * np.pi / 5
omega1, omega2, omega3 = 2 * np.pi / 8, 2 * np.pi / 6, 2 * np.pi / 10

# -----------------------------
# Grid for X, Y
# -----------------------------
X = np.linspace(0, 10, grid_n)
Y = np.linspace(0, 10, grid_n)
X, Y = np.meshgrid(X, Y)

# -----------------------------
# Precompute drift direction unit vector
# -----------------------------
theta = np.deg2rad(drift_dir_deg)
ux = np.cos(theta)   # x-component of drift direction
uy = np.sin(theta)   # y-component of drift direction

# -----------------------------
# Placeholder for dynamic plot
# -----------------------------
plot_spot = st.empty()

# -----------------------------
# Function to draw one frame
# -----------------------------
def draw_frame(frame_idx: int) -> None:
    """
    Compute and draw a single frame of the wave simulation.
    Waves move spatially via drift (X - Vx*t, Y - Vy*t) and evolve temporally via ω*t.
    """
    # Time in seconds scaled to match the user's FPS and duration settings.
    # The factor 0.5 mimics your original "t = frame * 0.5" pacing but tied to real time per frame.
    t = frame_idx * (1.0 / max(fps, 1)) * 0.5

    # Apply spatial drift to coordinates: shift the sampling point opposite to motion
    # so the pattern appears to move in the +ux/+uy direction at 'drift_speed'.
    Xs = X - drift_speed * ux * t
    Ys = Y - drift_speed * uy * t

    # Compose three wave components with spatial and temporal parts.
    # freq_factor scales spatial frequency; time_speed scales temporal frequency.
    Z = (
        A * np.sin(k1 * freq_factor * Xs - omega1 * time_speed * t)
        + (A - 0.05) * np.sin(k2 * freq_factor * Ys - omega2 * time_speed * t)
        + (A - 0.10) * np.sin(k3 * freq_factor * (Xs + Ys) / 2.0 - omega3 * time_speed * t)
    )

    # Optional Gaussian noise for slight surface irregularity
    if noise_sigma > 0:
        Z += noise_sigma * np.random.normal(0, 0.4, X.shape)

    # Build Matplotlib 3D figure
    fig = plt.figure(figsize=(9, 6))
    ax = fig.add_subplot(111, projection="3d")

    # Plot the surface using a colormap 
    ax.plot_surface(X, Y, Z, cmap="ocean", linewidth=0, antialiased=True)

    # Configure axes
    ax.set_zlim(zlim)
    ax.set_box_aspect((1, 1, 0.5))
    ax.set_title("Dynamic 3D Sea Wave Simulation (Moving Waves)", fontsize=12)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Height")

    # Camera rotation (optional)
    if auto_rotate:
        ax.view_init(elev=30, azim=(frame_idx * (180 / max(fps, 1))) % 360)
    else:
        ax.view_init(elev=30, azim=45)

    # Render in Streamlit and close figure
    plot_spot.pyplot(fig, clear_figure=True)
    plt.close(fig)

# -----------------------------
# Initial still frame (before Start)
# -----------------------------
if not st.session_state.running:
    draw_frame(0)

# -----------------------------
# Animation loop (runs on Start)
# -----------------------------
if st.session_state.running:
    frames = int(fps * duration)
    start_time = time.time()

    for i in range(frames):
        # Allow stopping mid-run
        if not st.session_state.running:
            break

        draw_frame(i)

        # Maintain target FPS timing
        elapsed = time.time() - start_time
        target = (i + 1) / max(fps, 1)
        time.sleep(max(0.0, target - elapsed))

    # Automatically stop after the last frame
    st.session_state.running = False