#!/usr/bin/env python3
"""Do roteiro em JSON para o arquivo paisagem do pacote de entrega técnica, só em PDF.

    python3 montar.py roteiro.json --saida PASTA [--nome deck-entrega]

O pacote inteiro (paisagem e retrato com o mesmo código) sai pelo `scripts/pacote.py` da raiz da skill.

A ordem é fixa: travas do texto, montagem, conferência do slide e do print, e só então os
arquivos. Se uma etapa falha, nada é gravado e a lista do que corrigir sai na tela. A pasta de
saída é obrigatória: o deck vai para onde quem gera mandar. As imagens com caminho relativo são
lidas da pasta do roteiro.
"""
import argparse
import json
import os
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import entrega  # noqa: E402
import travas  # noqa: E402
from pulso import saida  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('json')
    ap.add_argument('--saida', required=True, help='pasta onde o deck é gravado')
    ap.add_argument('--nome', default='deck-entrega')
    a = ap.parse_args()
    with open(a.json, encoding='utf-8') as f:
        spec = json.load(f)

    erros = travas.conferir(spec)
    if erros:
        for e in erros:
            print(e)
        print(f'travas: {len(erros)} erro(s); nada foi gravado')
        sys.exit(1)

    try:
        html = entrega.montar_html(spec, base=os.path.dirname(os.path.abspath(a.json)))
    except ValueError as e:
        print(e)
        print('roteiro: nada foi gravado')
        sys.exit(1)

    achados = entrega.conferir_html(html)
    problemas = [x for x in achados if x.get('nivel') != 'aviso']
    for x in achados:
        print(f'slide {x["slide"]}: {x.get("nivel", "problema")}: {x["problema"]} ("{x["texto"]}")')
    if problemas:
        print(f'conferência: {len(problemas)} problema(s); nada foi gravado')
        sys.exit(1)

    os.makedirs(a.saida, exist_ok=True)
    caminho = os.path.join(a.saida, f'{a.nome}.html')
    with open(caminho, 'w', encoding='utf-8') as f:
        f.write(html)
    pdf = saida.para_pdf(caminho, os.path.join(a.saida, f'{a.nome}.pdf'))
    print(f'html: {caminho}\npdf: {pdf}')
    print('travas e conferência: nada a corrigir')


if __name__ == '__main__':
    main()
