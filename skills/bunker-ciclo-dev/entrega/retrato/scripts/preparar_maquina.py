#!/usr/bin/env python3
"""Confere se a máquina tem o que o relatório técnico de entrega precisa.

Uso:
    preparar_maquina.py            lista o que está pronto e o que falta, com o comando de cada sistema
    preparar_maquina.py --json     mesma coisa em JSON

Nada é instalado por este script. Quem instala é a pessoa, com o comando que
ele mostra; instalar programa é decisão de quem usa a máquina.
"""
import json
import platform
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import achar_chrome, achar_drawio, fonte_instalada  # noqa: E402

FONTE_URL = "https://github.com/google/fonts/raw/main/ofl/schibstedgrotesk/SchibstedGrotesk%5Bwght%5D.ttf"

COMANDOS = {
    "chrome": {
        "Darwin": "brew install --cask google-chrome",
        "Windows": "winget install Google.Chrome",
        "Linux": "sudo apt install chromium   (ou o pacote do Google Chrome da distribuição)",
    },
    "drawio": {
        "Darwin": "brew install --cask drawio",
        "Windows": "winget install JGraph.Draw",
        "Linux": "sudo snap install drawio   (ou o .deb/.AppImage oficial do draw.io)",
    },
    "graphviz": {
        "Darwin": "brew install graphviz",
        "Windows": "winget install Graphviz.Graphviz",
        "Linux": "sudo apt install graphviz",
    },
    "fonte": {
        "Darwin": f'curl -fsSL -o ~/Library/Fonts/SchibstedGrotesk.ttf "{FONTE_URL}"',
        "Windows": f'baixe {FONTE_URL} e clique em Instalar',
        "Linux": f'mkdir -p ~/.local/share/fonts && curl -fsSL -o ~/.local/share/fonts/SchibstedGrotesk.ttf "{FONTE_URL}" && fc-cache -f',
    },
}


def checar():
    so = platform.system()
    itens = {
        "python": {"ok": sys.version_info >= (3, 9), "onde": sys.executable,
                   "para": "rodar os scripts (3.9 ou mais novo)"},
        "chrome": {"ok": bool(achar_chrome()), "onde": achar_chrome(),
                   "para": "medir, paginar e imprimir o PDF A4"},
        "drawio": {"ok": bool(achar_drawio()), "onde": achar_drawio(),
                   "para": "exportar os diagramas em SVG (opcional: qualquer SVG serve)", "opcional": True},
        "graphviz": {"ok": bool(shutil.which("dot")), "onde": shutil.which("dot"),
                     "para": "desenhar diagrama com dot -Tsvg (opcional)", "opcional": True},
        "fonte": {"ok": fonte_instalada(), "onde": "Schibsted Grotesk",
                  "para": "a fonte da marca no PDF e nos diagramas"},
    }
    for k, v in itens.items():
        if not v["ok"] and k in COMANDOS:
            v["comando"] = COMANDOS[k].get(so, COMANDOS[k]["Linux"])
    return so, itens


def main():
    so, itens = checar()
    if "--json" in sys.argv:
        print(json.dumps({"sistema": so, "itens": itens}, ensure_ascii=False, indent=2))
    else:
        print(f"Sistema: {so}")
        for k, v in itens.items():
            marca = "pronto" if v["ok"] else ("opcion" if v.get("opcional") else "FALTA ")
            print(f"  [{marca}] {k:9} {v['para']}")
            if not v["ok"] and v.get("comando"):
                print(f"            instale com: {v['comando']}")
    return 0 if all(v["ok"] or v.get("opcional") for v in itens.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
