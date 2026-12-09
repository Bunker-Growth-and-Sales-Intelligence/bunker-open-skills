#!/usr/bin/env python3
"""Do JSON do deck para HTML, PDF, PPTX e a conferência.

    python3 montar.py deck.json --saida pasta --pdf --pptx --conferir

O PPTX sai com cada slide como imagem do PDF: serve para apresentar em qualquer máquina,
mas o texto do slide não é editável. Para editar, mude o JSON e gere de novo.
"""
import argparse
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import deck_texto  # noqa: E402
from pulso import saida  # noqa: E402


def gravar(spec, pasta, pdf=False, pptx=False, nome='deck'):
    """Grava o deck na pasta e devolve {'html':..., 'pdf':..., 'pptx':...} do que foi gerado."""
    os.makedirs(pasta, exist_ok=True)
    html = deck_texto.montar_html(spec)
    caminho = os.path.join(pasta, f'{nome}.html')
    with open(caminho, 'w', encoding='utf-8') as f:
        f.write(html)
    feitos = {'html': caminho}
    if pdf or pptx:
        feitos['pdf'] = saida.para_pdf(caminho, os.path.join(pasta, f'{nome}.pdf'))
    if pptx:
        feitos['pptx'] = saida.para_pptx(feitos['pdf'], os.path.join(pasta, f'{nome}.pptx'))[0]
    return feitos


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('json')
    ap.add_argument('--saida', default='.')
    ap.add_argument('--nome', default='deck')
    ap.add_argument('--pdf', action='store_true')
    ap.add_argument('--pptx', action='store_true')
    ap.add_argument('--conferir', action='store_true', help='mede se algum texto estoura o slide')
    a = ap.parse_args()
    with open(a.json, encoding='utf-8') as f:
        spec = json.load(f)
    feitos = gravar(spec, a.saida, a.pdf, a.pptx, a.nome)
    for k, v in feitos.items():
        print(f'{k}: {v}')
    if a.conferir:
        import conferir_deck
        with open(feitos['html'], encoding='utf-8') as f:
            achados = conferir_deck.conferir(f.read())
        problemas = [x for x in achados if x.get('nivel') != 'aviso']
        for x in achados:
            print(f'slide {x["slide"]}: {x.get("nivel", "problema")}: {x["problema"]} ("{x["texto"]}")')
        print('conferência: nada estoura' if not problemas else f'conferência: {len(problemas)} problema(s)')
        sys.exit(1 if problemas else 0)


if __name__ == '__main__':
    main()
