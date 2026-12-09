#!/usr/bin/env python3
"""Lista os prints que repetem o anterior do mesmo capítulo: o clique que não mudou a tela não vira slide.

    python3 repetidos.py PASTA_DOS_PRINTS > repetidos.txt

Os prints são nomeados <capitulo>-NN-<passo>.png. Dois prints seguidos do mesmo capítulo contam como repetidos
quando, reduzidos a 360x225 em cinza, diferem em menos de 40 pixels.
"""
import glob
import os
import re
import sys

from PIL import Image, ImageChops


def capitulo(nome):
    return re.sub(r'-\d\d-.*', '', nome)


def main(pasta):
    ant = ant_im = None
    for f in sorted(glob.glob(os.path.join(pasta, '*.png'))):
        nome = os.path.basename(f)
        im = Image.open(f).convert('L').resize((360, 225))
        if ant and capitulo(ant) == capitulo(nome):
            dif = ImageChops.difference(im, ant_im).point(lambda x: 255 if x > 12 else 0)
            if dif.histogram()[255] < 40:
                print(nome)
        ant, ant_im = nome, im


if __name__ == '__main__':
    main(sys.argv[1])
