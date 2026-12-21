# Dynamic 3D Sine-Wave Simulation

An interactive Streamlit application that visualizes moving 3D sea waves generated from multiple sine-wave components. The interface lets you experiment with wave shape, motion, noise, animation speed, and camera rotation.

## Features

- Interactive amplitude and frequency controls
- Spatial drift direction and speed
- Adjustable animation FPS and duration
- Optional Gaussian surface noise
- Optional automatic 3D camera rotation
- Start/stop animation controls

## Technologies

- Python 3.10+
- Streamlit
- NumPy
- Matplotlib 3D plotting

![Preview](./Screenshot%202025-11-12%20133610.png)

## Run locally

1. Create a virtual environment:

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Launch the app:

   ```powershell
   streamlit run waves.py
   ```

4. Open the local URL shown by Streamlit, usually `http://localhost:8501`.
