import os
import secrets
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / "Scripts" / "python.exe"
PORT = 8001
FRONTEND_URL = f"http://127.0.0.1:{PORT}/ui/"


def ensure_venv():
    if not PYTHON.exists():
        print("Criando ambiente virtual...")
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
        print("Instalando dependencias (pode levar alguns minutos)...")
        subprocess.run([str(PYTHON), "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")], check=True)
    else:
        print("Ambiente virtual ja existe, pulando instalacao.")


def read_env(path: Path) -> dict:
    values = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def ensure_env() -> dict:
    env_path = ROOT / ".env"
    if not env_path.exists():
        example = ROOT / ".env.example"
        if not example.exists():
            raise RuntimeError("Arquivo .env.example nao encontrado")
        gerados = {
            "JWT_SECRET": secrets.token_urlsafe(48),
            "API_KEY": secrets.token_urlsafe(24),
            "ADMIN_USER": "admin",
            "ADMIN_PASS": secrets.token_urlsafe(18),
        }
        linhas = []
        for line in example.read_text(encoding="utf-8").splitlines():
            chave = line.split("=", 1)[0].strip() if "=" in line and not line.lstrip().startswith("#") else None
            if chave in gerados:
                line = f"{chave}={gerados[chave]}"
            linhas.append(line)
        env_path.write_text("\n".join(linhas) + "\n", encoding="utf-8")
        print("Arquivo .env criado com segredos aleatorios.")
    return read_env(env_path)


def wait_for_api(timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=1) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def main():
    ensure_venv()
    env = ensure_env()
    api_key = env.get("API_KEY", "")
    print(f"Iniciando API na porta {PORT}...")
    api = subprocess.Popen(
        [str(PYTHON), "-m", "uvicorn", "src.api.main:app", "--host", "127.0.0.1", "--port", str(PORT)],
        cwd=str(ROOT),
    )
    try:
        if not wait_for_api():
            print("A API nao respondeu em /health. Verifique as mensagens acima.")
        else:
            print(f"Interface: {FRONTEND_URL}")
            print(f"Swagger:   http://127.0.0.1:{PORT}/docs")
            print(f"API Key:   {api_key}")
            print(f"Login:     usuario={env.get('ADMIN_USER', '')} senha={env.get('ADMIN_PASS', '')}")
            url = FRONTEND_URL + ("?key=" + api_key if api_key else "")
            webbrowser.open(url)
        print("Sistema iniciado. Pressione Ctrl+C para encerrar.")
        api.wait()
    except KeyboardInterrupt:
        api.terminate()
        print("Encerrado.")


if __name__ == "__main__":
    main()
