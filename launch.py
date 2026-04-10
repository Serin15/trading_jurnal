import os
import shutil
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path


PORT = 8501


def base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def resolve_project_dir() -> Path:
    root = base_dir()
    candidates = [root, root.parent]
    for candidate in candidates:
        if (candidate / "app.py").exists():
            return candidate
    return root


def port_is_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def wait_for_server(port: int, timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if port_is_open(port):
            return True
        time.sleep(0.5)
    return False


def has_streamlit(python_exe: Path) -> bool:
    try:
        result = subprocess.run(
            [str(python_exe), "-m", "streamlit", "--version"],
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        return result.returncode == 0
    except Exception:
        return False


def resolve_python(project_dir: Path) -> Path:
    candidates = [
        project_dir / ".venv" / "Scripts" / "pythonw.exe",
        project_dir / ".venv" / "Scripts" / "python.exe",
    ]

    local_appdata = os.environ.get("LOCALAPPDATA")
    if local_appdata:
        python_root = Path(local_appdata) / "Programs" / "Python"
        if python_root.exists():
            candidates.extend(sorted(python_root.glob("Python*/python.exe"), reverse=True))

    python_on_path = shutil.which("python")
    if python_on_path:
        candidates.append(Path(python_on_path))

    for candidate in candidates:
        if candidate.exists() and has_streamlit(candidate):
            return candidate

    raise FileNotFoundError(
        "Nu am gasit un Python functional cu Streamlit instalat."
    )


def open_browser() -> None:
    webbrowser.open(f"http://127.0.0.1:{PORT}")


def launch_streamlit(project_dir: Path) -> None:
    python_exe = resolve_python(project_dir)
    app_path = project_dir / "app.py"

    creationflags = 0
    if os.name == "nt":
        creationflags = subprocess.CREATE_NO_WINDOW

    subprocess.Popen(
        [
            str(python_exe),
            "-m",
            "streamlit",
            "run",
            str(app_path),
            "--server.headless=true",
            f"--server.port={PORT}",
            "--server.address=127.0.0.1",
            "--browser.gatherUsageStats=false",
            "--server.runOnSave=false",
            "--global.developmentMode=false",
        ],
        cwd=str(project_dir),
        creationflags=creationflags,
    )


def main() -> None:
    project_dir = resolve_project_dir()

    if port_is_open(PORT):
        open_browser()
        return

    launch_streamlit(project_dir)

    if wait_for_server(PORT):
        open_browser()
    else:
        raise RuntimeError(
            "Serverul Streamlit nu a pornit. Ruleaza launch.py din terminal ca sa vezi eroarea."
        )


if __name__ == "__main__":
    main()
