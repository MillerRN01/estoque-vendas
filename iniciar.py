import os
import sys
import subprocess
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / "Scripts" / "python.exe"
PORT = 8001
FRONTEND = ROOT / "docs" / "index.html"


def ensure_venv():
    if not PYTHON.exists():
        print("Criando ambiente virtual...")
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
        print("Instalando dependencias (pode levar alguns minutos)...")
        subprocess.run([str(PYTHON), "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")], check=True)
    else:
        print("Ambiente virtual ja existe, pulando instalacao.")


def main():
    ensure_venv()
    print(f"Iniciando API na porta {PORT}...")
    api = subprocess.Popen([str(PYTHON), "-m", "uvicorn", "src.api.main:app", "--port", str(PORT)], cwd=str(ROOT))
    time.sleep(3)
    webbrowser.open(FRONTEND.as_uri())
    print("Sistema iniciado. Pressione Ctrl+C para encerrar.")
    try:
        api.wait()
    except KeyboardInterrupt:
        api.terminate()
        print("Encerrado.")


if __name__ == "__main__":
    main()

