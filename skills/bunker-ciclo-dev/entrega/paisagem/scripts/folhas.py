#!/usr/bin/env python3
"""Folhas de 2x2 para olhar print e slide em tamanho de leitura, de quatro em quatro.

    python3 folhas.py prints SAIDA/ PRINT1.png PRINT2.png ...   # os prints de origem, para decidir o recorte
    python3 folhas.py slides SAIDA/ deck.pdf [n1 n2 ...]        # os slides prontos, para conferir os quatro lados

Cada quadro de print tem 1440 px (metade do print de densidade 2) e leva o nome do arquivo no canto: na tela de quem
olha, a coordenada no quadro vezes 2 é a coordenada do print inteiro exibido a 2000 px, que o `anotar.py` usa.
Cada quadro de slide tem 1280 x 720. Folha a 25% com grade não serve: foi ela que gerou os recortes reprovados.
"""
import glob
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont


def _fonte():
    for f in ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, 36)
    return ImageFont.load_default()


def folhas(imagens, saida, quadro, rotular):
    os.makedirs(saida, exist_ok=True)
    for f in glob.glob(os.path.join(saida, 'folha-*.png')):
        os.remove(f)
    w, h = quadro
    fonte = _fonte()
    for k in range(0, len(imagens), 4):
        m = Image.new('RGB', (2 * w, 2 * h), 'black')
        for i, arq in enumerate(imagens[k:k + 4]):
            x, y = (i % 2) * w, (i // 2) * h
            m.paste(Image.open(arq).convert('RGB').resize((w - 2, h - 2), Image.LANCZOS), (x + 1, y + 1))
            if rotular:
                d = ImageDraw.Draw(m)
                t = os.path.basename(arq)[:-4][-28:]
                d.rectangle((x + w - 20 - 22 * len(t), y + h - 56, x + w - 4, y + h - 4), fill='black')
                d.text((x + w - 12 - 22 * len(t), y + h - 52), t, fill='yellow', font=fonte)
        nome = os.path.join(saida, f'folha-{k // 4:02d}.png')
        m.save(nome)
        print(nome, ' '.join(os.path.basename(a) for a in imagens[k:k + 4]))


def main(argv):
    modo, saida, *resto = argv
    if modo == 'prints':
        folhas(resto, saida, (1440, 900), True)
        return
    pdf, *numeros = resto
    tmp = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', '96', '-png', pdf, os.path.join(tmp, 's')], check=True)
    todos = sorted(glob.glob(os.path.join(tmp, 's-*.png')))
    sel = [todos[int(n) - 1] for n in numeros] if numeros else todos
    folhas(sel, saida, (1280, 720), False)


if __name__ == '__main__':
    main(sys.argv[1:])
