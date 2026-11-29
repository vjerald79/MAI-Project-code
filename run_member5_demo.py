"""
Member 5 – One-command demo for class presentation.

What it does:
  1) Runs the Python calculations (Members 1–4 maths verified)
  2) Rebuilds the moving path animation
  3) Opens the HTML demo in your browser

How to run (in Terminal, from this folder):
  source .venv/bin/activate
  python run_member5_demo.py
"""

from __future__ import annotations

import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PY = ROOT / ".venv" / "bin" / "python"
PY = str(VENV_PY if VENV_PY.exists() else Path(sys.executable))


def run(script: str) -> None:
    print("\n" + "=" * 72)
    print(f"Running {script} ...")
    print("=" * 72)
    env = {
        **dict(**{k: v for k, v in __import__("os").environ.items()}),
        "MPLBACKEND": "Agg",
        "MPLCONFIGDIR": str(ROOT / ".mplconfig"),
    }
    (ROOT / ".mplconfig").mkdir(exist_ok=True)
    subprocess.check_call([PY, str(ROOT / script)], cwd=str(ROOT), env=env)


def main() -> None:
    print("MEMBER 5 LIVE DEMO")
    print("1) Python calculation verification")
    print("2) Rebuild path animation")
    print("3) Open browser demo (Pause / Resume / Restart)")

    run("member5_verification.py")
    run("member5_path_animation.py")

    html = ROOT / "outputs" / "robot_path_animation.html"
    print("\n" + "=" * 72)
    print("Opening graphical demo:")
    print(f"  {html}")
    print("=" * 72)
    print("In the browser:")
    print("  • Choose N1→N6 / N1→N8 / N1→N10 / N1→N12")
    print("  • Use Pause, Resume, Restart")
    print("  • Say: 'These distances come from the Python NetworkX calculation'")
    webbrowser.open(html.as_uri())

    print("\nDemo ready. Keep Terminal visible so the class can see the 10.5 / 9.3 / 5.5 results.")


if __name__ == "__main__":
    main()
