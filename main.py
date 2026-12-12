
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent

APP_PATH = ROOT_DIR / "app" / "streamlit_app.py"

if __name__ == "__main__":

    subprocess.run(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(APP_PATH),
            "--server.port",
            "8501"
        ],
        cwd=str(ROOT_DIR),
        check=True
    )
