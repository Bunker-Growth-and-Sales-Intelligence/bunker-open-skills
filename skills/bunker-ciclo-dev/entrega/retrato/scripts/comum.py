"""Peças comuns aos scripts do relatório técnico de entrega."""
import os
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ.parent.parent / "marca"
REVISAO = RAIZ / "revisao-texto"

with open(ASSETS / "marca.json", encoding="utf-8") as _f:
    import json as _json
    MARCA = _json.load(_f)

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]

CHROME_CANDIDATOS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]
CHROME_NOMES = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                "chrome", "msedge"]

DRAWIO_CANDIDATOS = [
    "/Applications/draw.io.app/Contents/MacOS/draw.io",
    r"C:\Program Files\draw.io\draw.io.exe",
]
DRAWIO_NOMES = ["drawio", "draw.io"]


def achar(candidatos, nomes, env=None):
    if env and os.environ.get(env):
        return os.environ[env]
    for n in nomes:
        p = shutil.which(n)
        if p:
            return p
    for c in candidatos:
        if c and os.path.exists(c):
            return c
    return None


def achar_chrome():
    return achar(CHROME_CANDIDATOS, CHROME_NOMES, "CHROME")


def achar_drawio():
    return achar(DRAWIO_CANDIDATOS, DRAWIO_NOMES, "DRAWIO")


def fonte_instalada(nome="Schibsted"):
    pastas = [Path.home() / "Library/Fonts", Path("/Library/Fonts"), Path("/System/Library/Fonts"),
              Path.home() / ".fonts", Path.home() / ".local/share/fonts", Path("/usr/share/fonts"),
              Path("/usr/local/share/fonts"), Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",
              Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows/Fonts"]
    for pasta in pastas:
        try:
            if pasta.exists() and any(nome.lower() in f.name.lower() for f in pasta.rglob("*.ttf")):
                return True
        except (PermissionError, OSError):
            continue
    return False


def data_extenso(iso):
    a, m, d = (int(x) for x in iso.split("-"))
    return f"{d} de {MESES[m - 1]} de {a}"


def ano(iso):
    return iso.split("-")[0]


def falhar(msg):
    print(msg, file=sys.stderr)
    sys.exit(1)
