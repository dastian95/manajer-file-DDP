"""Titik masuk aplikasi. Antarmuka ada di main-streamlit.py, logika di logika.py."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).with_name("main-streamlit.py")), run_name="__main__")
