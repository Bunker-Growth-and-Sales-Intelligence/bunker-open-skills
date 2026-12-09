"""Slides de TEXTO no visual da marca: o vocabulário que o pulso (gráficos) não tem.

A pulse faz um gráfico por slide. Aula, proposta, resumo de encontro e apresentação
precisam também de definição, fórmula, citação, passos, prompt, comparação e lista. Aqui
ficam esses tipos, desenhados com a mesma moldura (palco 1920x1080, cabeçalho com asterisco
e régua, rodapé, capa e fecho em preto) para que um deck misture texto e gráfico sem emenda.

Entrada: um dicionário (ou JSON) `{"meta": {...}, "slides": [{"tipo": ..., ...}]}`.
Saída: o HTML do deck. PDF e PPTX saem por `montar.py`.

Os módulos de marca, capa, fecho, formas e saída vêm do pacote `pulso`, ao lado, pelo caminho
relativo do plugin, porque as duas skills são instaladas juntas.
"""
import html as _html
import os
import re
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from pulso import deck, formas, paleta  # noqa: E402
from pulso.marca import logo_branco, logo_preto  # noqa: E402

CSS_BASE = deck.CSS  # o CSS original da pulse, guardado para não somar o nosso duas vezes

# tipo -> campos obrigatórios
TIPOS = {
    'capa': ('titulo',),
    'divisor': ('titulo',),
    'definicao': ('termo', 'cartoes'),
    'formula': ('numerador', 'denominador'),
    'citacao': ('frase',),
    'passos': ('titulo', 'passos'),
    'prompt': ('titulo', 'prompt'),
    'comparacao': ('esquerda', 'direita'),
    'lista': ('titulo', 'itens'),
    'matriz': ('pergunta', 'manchete', 'pontos', 'eixo_x', 'eixo_y', 'nomes'),
    'quadrantes': ('titulo', 'eixo_x', 'eixo_y', 'quadrantes'),
    'fecho': (),
}


# Tipos que outra skill acrescenta ao motor. O paisagem (paisagem/scripts/entrega.py) põe aqui `tela`, `foco` e
# `de_para`: o deck de entrega usa a mesma moldura, marca e saída, mas os tipos são dela.
# tipo -> {'campos': (...), 'montar': fn(n, s, meta), 'exigir': fn(i, s) ou None, 'css': str}
EXTRAS = {}
DONO_DOS_EXTRAS = {'tela': 'paisagem/scripts/entrega.py', 'foco': 'paisagem/scripts/entrega.py',
                   'de_para': 'paisagem/scripts/entrega.py'}


def registrar(tipo, campos, montar, exigir=None, css=''):
    """Acrescenta um tipo de slide vindo de outra skill, com a mesma moldura e saída deste motor."""
    EXTRAS[tipo] = {'campos': tuple(campos), 'montar': montar, 'exigir': exigir, 'css': css}


def t(texto):
    """Escapa o texto do usuário e converte **negrito** em <b>."""
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', _html.escape(str(texto), quote=False))


def acento():
    """A cor viva do deck, ou None.

    O brandbook da Bunker é monocromático: preto, branco e cinzas, sem cor vibrante. Por isso
    o padrão é None, e o destaque se faz por inversão (bloco preto com texto branco) e por
    peso. Só `meta.cor` (a cor de um cliente) troca o padrão por uma cor viva.
    """
    return None if paleta.PRIMARIA.lower() == '#0a0a0a' else paleta.PRIMARIA


def css_extra(cor):
    """O CSS dos slides de texto. `cor` None = monocromático (padrão da marca)."""
    mono = cor is None
    num = '#969696' if mono else cor      # numerais, operadores e aspas
    viva_card = ('background:#0a0a0a;color:#fff;padding:26px 28px 28px;border-top-color:#0a0a0a'
                 if mono else f'border-top-color:{cor}')
    viva_k = '#fff' if mono else cor
    viva_d = '#cecece' if mono else '#555'
    big_viva = '#0a0a0a' if mono else cor
    big_outro = '#bdbdbd' if mono else '#0a0a0a'
    q_viva = ('background:#0a0a0a;color:#fff' if mono else f'background:#f4f4f4;box-shadow:inset 0 5px 0 {cor}')
    q_nome_viva = '#fff' if mono else cor
    q_leit_viva = '#bdbdbd' if mono else '#969696'
    q_li_viva = '#fff' if mono else '#0a0a0a'
    q_dot_viva = '#fff' if mono else cor
    return f"""
.tx{{position:absolute;left:120px;right:120px;top:200px;bottom:128px;display:flex;flex-direction:column}}
.tx-h{{font-size:84px;line-height:1.04;font-weight:900;letter-spacing:-.03em;max-width:20ch}}
.tx-h.grande{{font-size:150px;line-height:.98;letter-spacing:-.04em;max-width:14ch}}
.tx-h.m{{font-size:64px;max-width:none}}
.tx-s{{font-size:34px;line-height:1.45;color:#555;margin-top:26px;max-width:46ch}}
.tx-corpo{{margin-top:auto}}
.cards{{display:grid;gap:36px}}
.cards.c2{{grid-template-columns:repeat(2,1fr)}}.cards.c3{{grid-template-columns:repeat(3,1fr)}}
.cards.c4{{grid-template-columns:repeat(4,1fr)}}
.card{{border-top:3px solid #0a0a0a;padding-top:26px}}
.card .k{{font-size:58px;font-weight:900;letter-spacing:-.025em;line-height:1.05}}
.card .d{{font-size:27px;line-height:1.45;color:#555;margin-top:14px}}
.card.viva{{{viva_card}}}.card.viva .k{{color:{viva_k}}}.card.viva .d{{color:{viva_d}}}
.formula{{margin:auto 0;text-align:center;font-size:150px;font-weight:900;letter-spacing:-.03em;line-height:1.1}}
.formula .op{{color:{num}}}
.formula .fr{{display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle}}
.formula .fr .num{{padding:0 30px 14px;border-bottom:8px solid #0a0a0a}}
.formula .fr .den{{padding-top:14px}}
.leg{{display:flex;justify-content:center;gap:90px;font-size:30px;color:#555;margin-bottom:30px;flex-wrap:wrap}}
.leg b{{color:#0a0a0a}}
.cit{{margin:auto 0;max-width:22ch;font-size:84px;line-height:1.12;font-weight:800;letter-spacing:-.025em}}
.cit-m{{font-size:220px;line-height:.7;color:{'#0a0a0a' if mono else cor};font-weight:900;height:110px}}
.cit-a{{font-size:30px;color:#969696;letter-spacing:.06em;margin-top:44px;text-transform:uppercase}}
.passos{{display:grid;gap:56px}}
.passos.c2{{grid-template-columns:repeat(2,1fr)}}.passos.c3{{grid-template-columns:repeat(3,1fr)}}
.passos.c4{{grid-template-columns:repeat(4,1fr)}}
.passo .n{{font-size:120px;font-weight:900;color:{num};letter-spacing:-.04em;line-height:1}}
.passo .tt{{font-size:38px;font-weight:800;margin-top:22px;letter-spacing:-.015em;line-height:1.1}}
.passo .x{{font-size:27px;line-height:1.45;color:#555;margin-top:12px}}
.prompt{{background:#0a0a0a;color:#fff;padding:54px 64px;font-family:ui-monospace,Menlo,monospace;
 font-size:36px;line-height:1.5}}
.prompt .tag{{font-family:"Schibsted Grotesk",sans-serif;font-size:19px;font-weight:600;letter-spacing:.17em;
 text-transform:uppercase;color:#bdbdbd;margin-bottom:22px}}
.dica{{font-size:28px;color:#555;margin-top:34px}}
.vs{{display:grid;grid-template-columns:1fr 1fr;gap:80px}}
.vs .lado{{border-top:3px solid #0a0a0a;padding-top:36px}}
.vs .big{{font-size:200px;font-weight:900;letter-spacing:-.04em;line-height:1;color:{big_outro}}}
.vs .lado.viva .big{{color:{big_viva}}}
.vs .lab{{font-size:24px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:#969696;margin-top:10px}}
.vs .txt{{font-size:30px;line-height:1.45;color:#555;margin-top:20px;max-width:24ch}}
.lista .li{{display:flex;gap:34px;align-items:baseline;padding:26px 0;border-bottom:1px solid #dddddd}}
.lista .li .n{{font-size:46px;font-weight:900;color:{num};width:100px;flex:none}}
.lista .li .tt{{font-size:42px;font-weight:800;letter-spacing:-.02em;width:560px;flex:none;line-height:1.1}}
.lista .li .x{{font-size:30px;color:#555;flex:1;line-height:1.35}}
.escuro{{background:#0a0a0a;color:#fff}}
deck-stage.escuro{{background:#0a0a0a;color:#fff}}
.escuro .cit{{color:#fff;font-size:92px;max-width:21ch}}
.escuro .cit-m{{color:#4a4a4a;font-size:300px;height:150px}}
.escuro .cit-a{{color:#969696;border-top:1px solid #333;padding-top:26px;display:inline-block;margin-top:56px}}
.escuro .rodape{{color:#969696;border-top-color:#333}}
.escuro .rodape>span:last-child{{color:#969696}}
.qleg{{font-size:22px;color:#969696;margin-top:12px}}
.qwrap{{display:grid;grid-template-columns:44px 1fr;grid-template-rows:1fr 44px;gap:0 18px;flex:1;margin-top:22px;min-height:0}}
.qgrid{{grid-column:2;grid-row:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:10px;min-height:0}}
.eixo-y{{grid-column:1;grid-row:1;writing-mode:vertical-rl;transform:rotate(180deg);display:flex;align-items:center;
 justify-content:center;font-size:22px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#555}}
.eixo-x{{grid-column:2;grid-row:2;display:flex;align-items:center;justify-content:center;font-size:22px;
 font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#555}}
.q{{background:#f4f4f4;padding:24px 32px;overflow:hidden}}
.q.viva{{{q_viva}}}
.q .qn{{font-size:42px;font-weight:900;letter-spacing:-.02em;line-height:1.05}}
.q.viva .qn{{color:{q_nome_viva}}}
.q .ql{{font-size:21px;color:#969696;margin-top:5px}}.q.viva .ql{{color:{q_leit_viva}}}
.q ul{{list-style:none;margin-top:14px}}
.q li{{font-size:26px;line-height:1.3;padding:3px 0 3px 26px;position:relative;color:#0a0a0a}}
.q.viva li{{color:{q_li_viva}}}
.q li::before{{content:"";position:absolute;left:0;top:.66em;width:9px;height:9px;background:#0a0a0a}}
.q.viva li::before{{background:{q_dot_viva}}}
.q .vazio{{font-size:24px;color:#969696;margin-top:14px}}
"""


def _exigir(i, s):
    tipo = s.get('tipo')
    if tipo not in TIPOS and tipo not in EXTRAS:
        if tipo in DONO_DOS_EXTRAS:
            raise ValueError(f'slide {i}: o tipo "{tipo}" é da {DONO_DOS_EXTRAS[tipo]}; monte o deck por ela')
        raise ValueError(f'slide {i}: tipo "{tipo}" não existe. Tipos válidos: {", ".join(list(TIPOS) + list(EXTRAS))}')
    campos = TIPOS[tipo] if tipo in TIPOS else EXTRAS[tipo]['campos']
    faltam = [c for c in campos if c not in s]
    if faltam:
        raise ValueError(f'slide {i} ({tipo}): falta {", ".join(faltam)}')
    if tipo in EXTRAS and EXTRAS[tipo]['exigir']:
        EXTRAS[tipo]['exigir'](i, s)
    if tipo == 'quadrantes':
        qs = s['quadrantes']
        if len(qs) != 4:
            raise ValueError(f'slide {i} (quadrantes): são quatro quadrantes, e vieram {len(qs)}')
        for k, q in enumerate(qs, 1):
            if 'nome' not in q:
                raise ValueError(f'slide {i} (quadrantes): o quadrante {k} está sem nome')


def _moldura(n, rotulo, miolo, fonte, classificacao, escuro=False):
    if escuro:  # palco preto: cabeçalho e logo em branco
        cab = deck.cabecalho(n, rotulo, cor='#ffffff', suave='#bdbdbd').replace(logo_preto(), logo_branco())
        abre = '<deck-stage class="escuro">'
    else:
        cab, abre = deck.cabecalho(n, rotulo), '<deck-stage>'
    return (f'{abre}\n  {cab}\n  <div class="tx">{miolo}</div>\n'
            f'  {deck.rodape(t(fonte), n, classificacao=classificacao)}\n</deck-stage>')


def _cabeca(titulo, grande=False, sub=''):
    s = f'<p class="tx-s">{t(sub)}</p>' if sub else ''
    return f'<h2 class="tx-h{" grande" if grande else ""}">{t(titulo)}</h2>{s}'


def _cartoes(cartoes, destaque_ultimo=True):
    n = max(2, min(4, len(cartoes)))
    cs = ''.join(f'<div class="card{" viva" if destaque_ultimo and i == len(cartoes) - 1 else ""}">'
                 f'<div class="k">{t(k)}</div><div class="d">{t(d)}</div></div>'
                 for i, (k, d) in enumerate(cartoes))
    return f'<div class="cards c{n}">{cs}</div>'


def slide_texto(n, s, meta):
    tipo, rot = s['tipo'], s.get('rotulo', '')
    fonte, cl = meta.get('fonte', ''), meta.get('classificacao', deck.CLASSIFICACAO)
    if tipo == 'definicao':
        m = _cabeca(s['termo'], grande=True, sub=s.get('sub', '')) + \
            f'<div class="tx-corpo">{_cartoes(s["cartoes"])}</div>'
    elif tipo == 'formula':
        leg = ''.join(f'<span><b>{t(a)}</b> {t(b)}</span>' for a, b in s.get('legenda', []))
        res = f'<span class="op"> = </span>{t(s["resultado"])}' if s.get('resultado') else ''
        m = (f'<div class="formula"><span class="fr"><span class="num">{_op(s["numerador"])}</span>'
             f'<span class="den">{t(s["denominador"])}</span></span>{res}</div>'
             f'<div class="leg">{leg}</div>')
    elif tipo == 'citacao':
        a = f'<p class="cit-a">{t(s["autor"])}</p>' if s.get('autor') else ''
        m = f'<div class="cit-m">&ldquo;</div><p class="cit">{t(s["frase"])}</p>{a}'
        m = f'<div style="margin:auto 0">{m}</div>'
        return _moldura(n, rot, m, fonte, cl, escuro=bool(s.get('escuro')))
    elif tipo == 'passos':
        ps = ''.join(f'<div class="passo"><div class="n">{i:02d}</div><div class="tt">{t(a)}</div>'
                     f'<div class="x">{t(b)}</div></div>' for i, (a, b) in enumerate(s['passos'], 1))
        m = _cabeca(s['titulo']) + \
            f'<div class="tx-corpo"><div class="passos c{max(2, min(4, len(s["passos"])))}">{ps}</div></div>'
    elif tipo == 'prompt':
        dica = f'<p class="dica">{t(s["dica"])}</p>' if s.get('dica') else ''
        m = _cabeca(s['titulo']) + (f'<div class="tx-corpo"><div class="prompt"><div class="tag">'
                                     f'{t(s.get("rotulo_prompt", "Copie e cole na conversa"))}</div>'
                                     f'{t(s["prompt"])}</div>{dica}</div>')
    elif tipo == 'comparacao':
        def lado(d, viva):
            return (f'<div class="lado{" viva" if viva else ""}"><div class="big">{t(d["numero"])}</div>'
                    f'<div class="lab">{t(d.get("rotulo", ""))}</div><div class="txt">{t(d.get("texto", ""))}</div></div>')
        cab = _cabeca(s['titulo']) if s.get('titulo') else ''
        m = cab + f'<div class="tx-corpo"><div class="vs">{lado(s["esquerda"], False)}{lado(s["direita"], True)}</div></div>'
    elif tipo == 'lista':
        li = ''.join(f'<div class="li"><span class="n">{i:02d}</span><span class="tt">{t(a)}</span>'
                     f'<span class="x">{t(b)}</span></div>' for i, (a, b) in enumerate(s['itens'], 1))
        m = _cabeca(s['titulo']) + f'<div class="tx-corpo lista">{li}</div>'
    elif tipo == 'quadrantes':
        m = _quadrantes(s)
    return _moldura(n, rot, m, fonte, cl)


def _quadrantes(s):
    """Quatro quadrantes de uma matriz, com os eixos nomeados, a leitura e a lista de cada um.

    A ordem é a do plano cartesiano que a pulse usa: alto-x alto-y, baixo-x alto-y, alto-x
    baixo-y, baixo-x baixo-y. Na tela: canto superior direito, superior esquerdo, inferior
    direito e inferior esquerdo. `destaque` é o índice do quadrante invertido em preto.
    Os eixos crescem para a direita e para cima: se o bom é o contrário (esforço), nomeie o
    eixo pelo lado bom ("Facilidade").
    """
    ordem = (1, 0, 3, 2)
    alvo = s.get('destaque', 0)
    caixas = []
    for k in ordem:
        q = s['quadrantes'][k]
        itens = ''.join(f'<li>{t(x)}</li>' for x in q.get('itens', []))
        corpo = f'<ul>{itens}</ul>' if itens else '<p class="vazio">Nada neste quadrante.</p>'
        ler = f'<div class="ql">{t(q["leitura"])}</div>' if q.get('leitura') else ''
        caixas.append(f'<div class="q{" viva" if k == alvo else ""}"><div class="qn">{t(q["nome"])}</div>{ler}{corpo}</div>')
    leg = f'<p class="qleg">{t(s["legenda"])}</p>' if s.get('legenda') else ''
    return (f'<h2 class="tx-h m">{t(s["titulo"])}</h2>{leg}'
            f'<div class="qwrap"><div class="eixo-y"><span>{t(s["eixo_y"])} &rarr;</span></div>'
            f'<div class="qgrid">{"".join(caixas)}</div>'
            f'<div class="eixo-x"><span>{t(s["eixo_x"])} &rarr;</span></div></div>')


def _op(expr):
    """Pinta os operadores + - × ÷ da fórmula com a cor viva."""
    return re.sub(r'([+×÷−])', r'<span class="op">\1</span>', t(expr))


def slide_matriz(n, s, meta):
    pts = [tuple(p) for p in s['pontos']]
    svg = formas.matriz_quadrantes(pts, s['eixo_x'], s['eixo_y'], s['nomes'], alvo=s.get('alvo', 0))
    return deck.slide(s.get('bloco', ''), s['pergunta'], s['manchete'], svg,
                      s.get('fonte', meta.get('fonte', '')), n)


def _foto_da_capa(foto):
    """Resolve o campo `foto`: None tira a foto; nome de asset da pulse segue como está;
    caminho de imagem do usuário vira JPEG em preto e branco no tamanho do palco.

    O preto e branco e o recorte saem prontos no arquivo, como na pulse: fazer isso no CSS
    obriga o Chrome a rasterizar a foto inteira e engorda o PDF. Sem Pillow, a imagem entra
    como veio.
    """
    if foto is None:
        return None
    caminho = os.path.expanduser(foto)
    # nome solto (sem pasta) que não existe aqui é arquivo de marca/, como capa.jpg
    if os.sep not in caminho and not os.path.isfile(caminho):
        return foto
    if not os.path.isfile(caminho):
        raise ValueError(f'capa: a foto "{foto}" não foi encontrada')
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return caminho
    img = ImageOps.exif_transpose(Image.open(caminho)).convert('L')
    img = ImageOps.fit(img, (deck.LARG, deck.ALT), Image.LANCZOS)
    pasta = tempfile.mkdtemp(prefix='capa-')
    saida = os.path.join(pasta, 'capa.jpg')
    img.save(saida, 'JPEG', quality=84)
    return saida


def montar_html(spec):
    """O HTML do deck inteiro a partir do dicionário."""
    meta = dict(spec.get('meta', {}))
    slides = spec.get('slides', [])
    if not slides:
        raise ValueError('o deck não tem slides')
    for i, s in enumerate(slides, 1):
        _exigir(i, s)
    if meta.get('cor'):
        paleta.definir_marca(meta['cor'], meta.get('cor_secundaria', meta['cor']))
    else:  # brandbook monocromático: o destaque dos gráficos da pulse também sai em cinza escuro
        paleta.definir_marca('#0a0a0a', '#262626', '#969696')
    classificacao = meta.get('classificacao', deck.CLASSIFICACAO)
    deck.rodape.__defaults__ = (False, classificacao)
    deck.CSS = CSS_BASE + css_extra(acento()) + ''.join(x['css'] for x in EXTRAS.values())
    deck.JA_EXPLICADO.clear()
    out = []
    for i, s in enumerate(slides, 1):
        tipo = s['tipo']
        if tipo == 'capa':
            out.append(deck.capa(t(s.get('rotulo', '')), t(s['titulo']), t(s.get('sub', '')),
                                 t(s.get('pe', '')), direita=classificacao,
                                 foto=_foto_da_capa(s.get('foto', 'capa.jpg'))))
        elif tipo == 'divisor':
            out.append(deck.divisor(s['titulo'], s.get('sub', ''), i))   # o número do divisor é o do próprio slide
        elif tipo == 'fecho':
            out.append(deck.fecho(t(s.get('pe', '')), titulo=t(s.get('titulo', 'Obrigado.')),
                                  sub=t(s.get('sub', '')), link=s.get('link', deck.SITE),
                                  rotulo=classificacao.upper()))
        elif tipo == 'matriz':
            out.append(slide_matriz(i, s, meta))
        elif tipo in EXTRAS:
            out.append(EXTRAS[tipo]['montar'](i, s, meta))
        else:
            out.append(slide_texto(i, s, meta))
    return deck.render(meta.get('titulo', 'Apresentação'), out)
