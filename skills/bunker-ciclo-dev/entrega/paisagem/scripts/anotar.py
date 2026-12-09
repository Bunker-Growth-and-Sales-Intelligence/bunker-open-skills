#!/usr/bin/env python3
"""Grava, print a print, a decisão que quem monta o deck tomou olhando o print. Nunca decide sozinho.

    python3 anotar.py DECISOES.json PRINTS/ ARQUIVO x1 y1 x2 y2 [--justo] [--sem-ajuste] [--escala 1.44]
    python3 anotar.py DECISOES.json PRINTS/ ARQUIVO inteira        # vai como tela inteira
    python3 anotar.py DECISOES.json PRINTS/ ARQUIVO fora           # fica fora do deck (clique sem mudança na tela)
    python3 anotar.py DECISOES.json PRINTS/ ARQUIVO titulo "Texto" # troca o título do slide
    python3 anotar.py DECISOES.json PRINTS/ ARQUIVO borrar x1 y1 x2 y2

As coordenadas são as da imagem como ela aparece na tela de quem olha: o print de densidade 2 (2880 px) aparece
com 2000 px, daí a escala padrão 1,44. Quem marca escolhe o elemento e o lado; o ajuste só acerta o pixel,
encostando cada lado na linha de maior contraste a até 40 px da marca (a borda real do card ou da janela).
Respiro: 14 px por fora num card sobre fundo claro; `--justo` corta na borda, sem respiro, para janela sobre
fundo escurecido (qualquer margem traz pedaço da tela de trás). `--sem-ajuste` usa a marca como está: lista que
termina na borda de uma linha, faixa de cabeçalho.
"""
import json
import os
import sys

from PIL import Image, ImageFilter

RAIO, RESPIRO = 40, 14


def borda(g, eixo, pos, a, b):
    """Linha (eixo 'h') ou coluna (eixo 'v') de maior contraste perto de pos, medida só no trecho a..b."""
    W, H = g.size
    px = g.load()
    melhor, mpos = -1, pos
    for p in range(max(1, pos - RAIO), min((H if eixo == 'h' else W) - 1, pos + RAIO)):
        s = 0
        for q in range(max(0, a), min(b, W if eixo == 'h' else H), 3):
            s += abs(px[q, p] - px[q, p - 1]) if eixo == 'h' else abs(px[p, q] - px[p - 1, q])
        if s > melhor:
            melhor, mpos = s, p
    return mpos


def main(argv):
    escala = 1.44
    if '--escala' in argv:
        i = argv.index('--escala')
        escala = float(argv[i + 1])
        del argv[i:i + 2]
    dec_arq, pasta, arq, *resto = argv
    dec = json.load(open(dec_arq)) if os.path.exists(dec_arq) else {}
    d = dec.setdefault(arq, {})
    if resto[0] == 'inteira':
        d.pop('recorte', None)
    elif resto[0] == 'fora':
        d['fora'] = True
    elif resto[0] == 'titulo':
        d['titulo'] = resto[1]
    elif resto[0] == 'borrar':
        x1, y1, x2, y2 = [round(float(v) * escala) for v in resto[1:5]]
        d.setdefault('borrar', []).append([x1, y1, x2 - x1, y2 - y1])
    else:
        im = Image.open(os.path.join(pasta, arq)).convert('L')
        x1, y1, x2, y2 = [round(float(v) * escala) for v in resto[:4]]
        if '--sem-ajuste' not in resto:
            g = im.filter(ImageFilter.SMOOTH)
            y1 = borda(g, 'h', y1, x1 + 20, x2 - 20)
            y2 = borda(g, 'h', y2, x1 + 20, x2 - 20)
            x1 = borda(g, 'v', x1, y1 + 20, y2 - 20)
            x2 = borda(g, 'v', x2, y1 + 20, y2 - 20)
        r = 0 if '--justo' in resto else RESPIRO
        x1, y1, x2, y2 = max(0, x1 - r), max(0, y1 - r), min(im.width, x2 + r), min(im.height, y2 + r)
        d['recorte'] = [x1, y1, x2 - x1, y2 - y1]
    json.dump(dec, open(dec_arq, 'w'), ensure_ascii=False, indent=1)
    print(arq, d)


if __name__ == '__main__':
    main(sys.argv[1:])
