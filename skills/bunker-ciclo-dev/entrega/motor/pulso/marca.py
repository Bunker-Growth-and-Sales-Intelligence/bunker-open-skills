"""A marca dentro do material: logo, B em contorno, asterisco, capa e a fonte embutida.

Tudo vai embutido em base64, nada por URL: o PDF do cliente não pode depender de internet
na hora de imprimir.

A marca mora num lugar só, a pasta `marca/` da skill, e se troca ali:

    marca.json        nome, entidade, linha da casa, site, cores e fonte
    logo-branco.png   logo sobre fundo escuro (capa, fecho, cabeçalho preto)
    logo-preto.png    logo sobre fundo claro
    b-outline.png     marca d'água de capa e de fundo
    asterisco.svg     o sinal que abre o cabeçalho do deck
    fonte.css         a fonte em base64 (@font-face)
    capa.jpg          a foto da capa, em preto e branco
"""
import base64
import os

ASSETS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                       '..', '..', '..', 'marca'))


def _ler_marca():
    import json
    with open(os.path.join(ASSETS, 'marca.json'), encoding='utf-8') as f:
        return json.load(f)


MARCA = _ler_marca()
CASA = MARCA.get('casa', '').replace('&', '&amp;')
SITE = MARCA.get('site', '')
NOME = MARCA.get('nome', '')

_MIME = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
         '.svg': 'image/svg+xml', '.webp': 'image/webp'}


def caminho(nome):
    return os.path.join(ASSETS, nome)


def embutir(nome, mime=None):
    """A imagem de `assets/` como data URI, pronta para `src`."""
    mime = mime or _MIME.get(os.path.splitext(nome)[1].lower(), 'application/octet-stream')
    dados = base64.b64encode(open(caminho(nome), 'rb').read()).decode()
    return f'data:{mime};base64,{dados}'


_CACHE = {}


def logo_preto(altura=60):
    """O logo em preto, para o canto do slide ou da página clara.

    Sai do logo branco, trocado para preto NO ARQUIVO, e não por filtro de CSS: filtro
    obriga o Chrome a rasterizar a imagem na impressão. A altura padrão (60px) é o dobro
    dos 30px em que ele aparece, o que basta para imprimir; o arquivo cheio pesava vinte
    vezes mais no PDF.
    """
    if altura in _CACHE:
        return _CACHE[altura]
    from io import BytesIO
    from PIL import Image
    im = Image.open(caminho('logo-branco.png')).convert('RGBA')
    im = im.resize((round(im.width * altura / im.height), altura), Image.LANCZOS)
    preto = Image.new('RGBA', im.size, (10, 10, 10, 255))
    preto.putalpha(im.getchannel('A'))
    buf = BytesIO()
    preto.save(buf, 'PNG')
    _CACHE[altura] = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    return _CACHE[altura]


def logo_branco():
    return embutir('logo-branco.png', 'image/png')


def b_outline(altura=None, cor=None):
    """O B em contorno. Sem argumentos, o arquivo original; com `altura` ou `cor`, uma
    versão reduzida e tingida, para marca d'água que não engorda o PDF."""
    if altura is None and cor is None:
        return embutir('b-outline.png', 'image/png')
    chave = ('b', altura, cor)
    if chave in _CACHE:
        return _CACHE[chave]
    from io import BytesIO
    from PIL import Image
    im = Image.open(caminho('b-outline.png')).convert('RGBA')
    if altura:
        im = im.resize((round(im.width * altura / im.height), altura), Image.LANCZOS)
    if cor:
        c = cor.lstrip('#')
        tinta = Image.new('RGBA', im.size, tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,))
        tinta.putalpha(im.getchannel('A'))
        im = tinta
    buf = BytesIO()
    im.save(buf, 'PNG')
    _CACHE[chave] = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    return _CACHE[chave]


def asterisco(cor='#0a0a0a', tam=18):
    """O asterisco da Bunker, a mesma marca que abre o cabeçalho do deck institucional."""
    svg = open(caminho('asterisco.svg'), encoding='utf-8').read()
    svg = svg.replace('#0a0a0a', cor).replace('<svg ', f'<svg width="{tam}" height="{tam}" ')
    return svg.replace('\n', '')


def fontes():
    """Schibsted Grotesk embutida, em `@font-face` com base64.

    O `<link>` do Google Fonts nem sempre chega a tempo no Chrome headless, e quando não
    chega o PDF sai em Helvetica sem avisar ninguém. Página de tela pode usar o link; o
    que vira PDF usa isto.
    """
    return open(caminho('fonte.css'), encoding='utf-8').read()
