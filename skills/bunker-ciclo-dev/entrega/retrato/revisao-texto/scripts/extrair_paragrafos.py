#!/usr/bin/env python3
"""
extrair_paragrafos.py

Tira do texto cada paragrafo isolado, para ser julgado SEM o contexto de quem escreveu.

Por que isso existe: o detector de padroes acha ESTRUTURA sintatica e passa limpo em
frase que esta bem construida e nao diz nada. O caso que motivou este script:

    "Lista restrita recusa valor de fora. Tres vezes um valor foi gravado sem conferir
     a lista e quebrou."

Sintaxe correta, zero achados no detector, e ilegivel para quem le. O "tres vezes" so
faz sentido para quem viveu a construcao. O leitor nao viveu.

A regra: um paragrafo precisa se sustentar sozinho. Quem le pode ter pulado direto para
ele, ou estar relendo semanas depois. Se depender de algo dito antes, ou de algo que so
o autor sabe, ele falhou.

Uso:
    python3 extrair_paragrafos.py caminho.html
    python3 extrair_paragrafos.py caminho.md --min 90

Saida: um bloco por paragrafo, numerado, pronto para ser avaliado um a um. Cada bloco
deve ser julgado por uma leitura independente, sem os outros na frente.
"""
import sys
import re
import html as _html

BASE64 = re.compile(r"data:[a-zA-Z0-9/+.-]+;base64,[A-Za-z0-9+/=\s]+")
TAG_P = re.compile(r"<p[^>]*>(.*?)</p>", re.S | re.I)
TAG = re.compile(r"<[^>]+>")


def paragrafos_html(conteudo: str):
    limpo = BASE64.sub("", conteudo)
    for m in TAG_P.finditer(limpo):
        yield _html.unescape(TAG.sub(" ", m.group(1)))


def paragrafos_texto(conteudo: str):
    for bloco in re.split(r"\n\s*\n", conteudo):
        if not bloco.lstrip().startswith(("#", "-", "*", "|", ">", "```")):
            yield bloco


def normalizar(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    minimo = 80
    if "--min" in sys.argv:
        try:
            minimo = int(sys.argv[sys.argv.index("--min") + 1])
        except (IndexError, ValueError):
            pass

    caminho = args[0]
    with open(caminho, encoding="utf-8", errors="ignore") as f:
        conteudo = f.read()

    fonte = paragrafos_html if caminho.lower().endswith((".html", ".htm")) else paragrafos_texto
    vistos, saida = set(), []
    for bruto in fonte(conteudo):
        p = normalizar(bruto)
        # paragrafo curto costuma ser rotulo, legenda ou celula solta
        if len(p) < minimo or p in vistos:
            continue
        vistos.add(p)
        saida.append(p)

    print(f"# {len(saida)} paragrafo(s) para julgar isolados: {caminho}\n")
    print("Julgue CADA um sozinho, sem ler os outros. Para cada um responda:")
    print("  1. Da para entender sem nada antes?")
    print("  2. Algum numero, quantidade ou referencia depende de algo que o leitor nao tem?")
    print("  3. Sobra alguma palavra que nao muda o sentido?\n")
    for i, p in enumerate(saida, 1):
        print(f"--- [{i}] ---")
        print(p)
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
