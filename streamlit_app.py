"""Streamlit Community Cloud entrypoint.

Community Cloud runs from the repository root. This wrapper keeps the real app
in qpo/app/streamlit_app.py while exposing a simple root-level entrypoint.
"""

from pathlib import Path
import runpy


APP_PATH = Path(__file__).parent / "qpo" / "app" / "streamlit_app.py"
runpy.run_path(str(APP_PATH), run_name="__main__")
