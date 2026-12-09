"""O slide `tela`: um print de sistema recortado no que importa, com notas numeradas e marcadores.

Para apresentar software a quem decide: o título conclui, até três notas dizem onde olhar, e o
número da nota aparece em cima do print, no ponto ou na caixa que ela comenta. O print entra
embutido no HTML (data URI), nunca por caminho de arquivo, para o deck abrir em qualquer máquina.

Três desenhos:
  - `lado` (padrão): texto à esquerda, print à direita; para recortes entre 0,8:1 e 2:1;
  - `largo`: título em uma linha, print na largura toda, notas numa faixa embaixo; para faixas largas;
  - `par`: dois prints lado a lado, com rótulo (Antes e Depois por padrão); o segundo vem invertido em preto.

Por que recortar: o texto de uma tela do Salesforce tem 13 px; no slide ele sai com 13 x k x dpr. A
conferência reprova abaixo de 16 px. Capture com deviceScaleFactor 2 e recorte no componente.

O tipo é registrado no motor de slides (`entrega/motor`) por `entrega.py`; o motor dá a moldura, a
marca e a saída, e este módulo só desenha o miolo e mede o print.
"""
import base64
import io
import os

import deck_texto as dt

# caixas (largura, altura) em px do palco, por desenho; a área útil (.tx) tem 1680 x 752
CAIXA = {
    'lado': (1096, 752),
    'largo': (1680, 657),     # título de uma linha (67) e margem (28)
    'par': (812, 595),        # título (95) e o rótulo Antes/Depois (62)
}
DESCONTO = {'legenda': 53, 'notas_largo': 144}
MAX_NOTAS = 3

CSS_TELA = """
.tl{display:grid;grid-template-columns:520px 1fr;gap:64px;flex:1;min-height:0;align-items:center}
.tl-txt .pn{font-size:96px;font-weight:900;color:#969696;letter-spacing:-.04em;line-height:1;margin-bottom:22px}
.tl-txt h2{font-size:54px;line-height:1.06;font-weight:900;letter-spacing:-.025em}
.tl-nts{margin-top:44px}
.tl-nt{display:grid;grid-template-columns:44px 1fr;gap:20px;align-items:start;padding:20px 0;border-top:1px solid #dddddd}
.tl-nt .x{font-size:27px;line-height:1.4;color:#555}
.tl-nt .x b{color:#0a0a0a}
.tl-n{width:44px;height:44px;border-radius:50%;background:#0a0a0a;color:#fff;font-size:22px;font-weight:900;
 display:flex;align-items:center;justify-content:center;font-variant-numeric:tabular-nums;flex:none}
.tl-quadro{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:0;min-height:0}
.tl-fig{position:relative;flex:none;border:1px solid #cfcfcf;background:#fff}
.tl-fig img{display:block;width:100%;height:100%;object-fit:contain}
.tl-mk{position:absolute;transform:translate(-50%,-50%);box-shadow:0 0 0 4px #fff}
.tl-bx{position:absolute;border:4px solid #0a0a0a;border-radius:6px;box-shadow:0 0 0 3px #fff}
.tl-bx .tl-n{position:absolute;left:-25px;top:-25px;box-shadow:0 0 0 4px #fff}
.tl-leg{font-size:21px;line-height:1.4;color:#969696;margin-top:16px;align-self:stretch}
.tl-larga{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;margin-top:24px}
.tl-faixa{display:grid;gap:48px;margin-top:28px}
.tl-faixa.c1{grid-template-columns:1fr}.tl-faixa.c2{grid-template-columns:1fr 1fr}.tl-faixa.c3{grid-template-columns:repeat(3,1fr)}
.tl-faixa .tl-nt{border-top:3px solid #0a0a0a;padding:18px 0 0}
.tl-faixa .tl-nt .x{font-size:25px}
.tl-par{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:56px;margin-top:24px}
.tl-lado{display:flex;flex-direction:column;min-width:0}
.tl-tag{font-size:21px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#969696;
 border-top:3px solid #bdbdbd;padding:12px 0;margin-bottom:14px;align-self:stretch}
.tl-lado.viva .tl-tag{background:#0a0a0a;color:#fff;border-top-color:#0a0a0a;padding:12px 18px}
.tl-lado .tl-quadro{flex:1;justify-content:flex-start}
.tl-grade{position:absolute;inset:0;background-size:10% 10%;
 background-image:linear-gradient(to right,rgba(0,0,0,.35) 1px,transparent 1px),linear-gradient(to bottom,rgba(0,0,0,.35) 1px,transparent 1px)}
.tl-grade i{position:absolute;font:700 14px/1 ui-monospace,Menlo,monospace;background:#0a0a0a;color:#fff;padding:2px 4px}
"""

# A conferência do motor mede só texto: uma imagem que invade o rodapé passaria. Este medidor roda depois
# do dela, lê o que ela achou e acrescenta o que é da imagem. "aviso" não reprova: só diz que o print foi ampliado.
MEDIDOR = '''<script>
document.fonts.ready.then(function(){
  var out=JSON.parse(document.body.getAttribute('data-problemas')||'[]');
  document.querySelectorAll('deck-stage').forEach(function(p,i){
    var r=p.getBoundingClientRect(), k=r.width/1920;
    var rod=p.querySelector('.rodape'), limite=rod?(rod.getBoundingClientRect().top-r.top)/k:1080;
    p.querySelectorAll('.tl-fig').forEach(function(f){
      var b=f.getBoundingClientRect(), nome=f.getAttribute('data-nome')||'imagem';
      var dir=(b.right-r.left)/k, esq=(b.left-r.left)/k, base=(b.bottom-r.top)/k, larg=b.width/k;
      if(dir>1801||esq<119) out.push({slide:i+1,problema:'a imagem passa da margem lateral',texto:nome});
      else if(base>limite+4) out.push({slide:i+1,problema:'a imagem invade o rodapé',texto:nome});
      var img=f.querySelector('img');
      if(!img||!img.complete||!img.naturalWidth) out.push({slide:i+1,problema:'a imagem não carregou',texto:nome});
      var css=parseFloat(f.getAttribute('data-css')), px=parseFloat(f.getAttribute('data-px'));
      var letra=13*larg/css;
      if(letra<16) out.push({slide:i+1,problema:'a tela encolheu: o texto dela sai com '+letra.toFixed(0)+'px no slide; recorte mais justo',texto:nome});
      if(larg/px>1.25) out.push({slide:i+1,nivel:'aviso',problema:'imagem ampliada '+(larg/px).toFixed(1)+'x: vai sair borrada; capture com deviceScaleFactor 2',texto:nome});
    });
  });
  document.body.setAttribute('data-problemas', JSON.stringify(out));
});
</script>'''


def _dpr(im, pedido):
    """Densidade da captura: o campo `dpr` do slide, senão o DPI gravado no PNG (144 = 2x), senão 1."""
    if pedido:
        return float(pedido)
    dpi = im.info.get('dpi')
    return round(float(dpi[0]) / 72, 2) if dpi and dpi[0] > 100 else 1.0


def _imagem(spec, base, caixa, nome):
    """Recorta, ajusta à caixa (contain), embute e desenha os marcadores. Devolve o <div class="tl-fig">."""
    from PIL import Image, ImageOps
    caminho = os.path.expanduser(spec['imagem'])
    if not os.path.isabs(caminho):
        caminho = os.path.join(base, caminho)
    if not os.path.isfile(caminho):
        raise ValueError(f'{nome}: a imagem "{spec["imagem"]}" não foi encontrada')
    im = Image.open(caminho)
    dpr = _dpr(im, spec.get('dpr'))
    im = ImageOps.exif_transpose(im).convert('RGB')
    if spec.get('recorte'):
        x, y, w, h = spec['recorte']
        if x < 0 or y < 0 or x + w > im.width or y + h > im.height:
            raise ValueError(f'{nome}: o recorte {spec["recorte"]} sai da imagem ({im.width}x{im.height})')
        im = im.crop((x, y, x + w, y + h))
    if spec.get('cinza'):
        im = ImageOps.grayscale(im).convert('RGB')
    largura, altura = caixa
    k = min(largura / im.width, altura / im.height)
    dw, dh = round(im.width * k), round(im.height * k)
    px_fonte, css_fonte = im.width, im.width / dpr
    if im.width > 2 * dw:  # no máximo 2 px de imagem por px de palco: mais que isso só pesa
        im = im.resize((2 * dw, round(2 * dw * im.height / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)  # interface é cor chapada: PNG fica menor que JPEG e a letra não borra
    uri = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    marcas = ''
    for i, m in enumerate(spec.get('marcadores') or [], 1):
        if m is None:
            continue
        if len(m) not in (2, 4):
            raise ValueError(f'{nome}: o marcador {i} é [x, y] ou [x, y, largura, altura], em %')
        if not all(0 <= v <= 100 for v in m):
            raise ValueError(f'{nome}: o marcador {i} sai de 0 a 100%: {m}')
        if len(m) == 2:
            marcas += f'<span class="tl-n tl-mk" style="left:{m[0]}%;top:{m[1]}%">{i}</span>'
        else:
            marcas += (f'<div class="tl-bx" style="left:{m[0]}%;top:{m[1]}%;width:{m[2]}%;height:{m[3]}%">'
                       f'<span class="tl-n">{i}</span></div>')
    if os.environ.get('DECK_GRADE'):  # grade de 10% para achar as coordenadas dos marcadores; nunca no deck entregue
        marcas += '<div class="tl-grade">' + ''.join(
            f'<i style="left:{p}%;top:0">{p}</i><i style="left:0;top:{p}%">{p}</i>' for p in range(10, 100, 10)) + '</div>'
    return (f'<div class="tl-fig" style="width:{dw}px;height:{dh}px" data-nome="{dt._html.escape(os.path.basename(caminho))}" '
            f'data-px="{px_fonte}" data-css="{css_fonte:.0f}"><img src="{uri}" alt="">{marcas}</div>')


def _notas(notas):
    return ''.join(f'<div class="tl-nt"><span class="tl-n">{i}</span><div class="x">{dt.t(x)}</div></div>'
                   for i, x in enumerate(notas, 1))


def exigir(i, s):
    """O que se confere antes de abrir qualquer imagem."""
    layout = s.get('layout', 'lado')
    nome = f'slide {i} (tela)'
    if layout not in CAIXA:
        raise ValueError(f'{nome}: o layout "{layout}" não existe (lado, largo, par)')
    if len(s.get('notas', [])) > MAX_NOTAS:
        raise ValueError(f'{nome}: até 3 notas, e vieram {len(s["notas"])}')
    if len(s.get('marcadores') or []) > len(s.get('notas', [])):
        raise ValueError(f'{nome}: há mais marcadores que notas; cada marcador leva o número da nota que ele comenta')
    if layout == 'par':
        if len(s.get('imagens', [])) != 2:
            raise ValueError(f'{nome}: o par tem duas imagens, e vieram {len(s.get("imagens", []))}')
    elif 'imagem' not in s:
        raise ValueError(f'{nome}: falta imagem')


def slide_tela(n, s, meta):
    t = dt.t
    nome = f'slide {n} (tela)'
    base = meta.get('_base', os.getcwd())
    layout = s.get('layout', 'lado')
    leg = f'<p class="tl-leg">{t(s["legenda"])}</p>' if s.get('legenda') else ''
    notas = s.get('notas', [])
    if layout == 'lado':
        largura, altura = CAIXA['lado']
        altura -= DESCONTO['legenda'] if leg else 0
        fig = _imagem(s, base, (largura, altura), nome)
        pn = f'<div class="pn">{t(s["passo"])}</div>' if s.get('passo') else ''
        nts = f'<div class="tl-nts">{_notas(notas)}</div>' if notas else ''
        m = (f'<div class="tl"><div class="tl-txt">{pn}<h2>{t(s["titulo"])}</h2>{nts}</div>'
             f'<div class="tl-quadro">{fig}{leg}</div></div>')
    elif layout == 'largo':
        largura, altura = CAIXA['largo']
        altura -= (DESCONTO['legenda'] if leg else 0) + (DESCONTO['notas_largo'] if notas else 0)
        fig = _imagem(s, base, (largura, altura), nome)
        fx = f'<div class="tl-faixa c{len(notas)}">{_notas(notas)}</div>' if notas else ''
        m = (f'<h2 class="tx-h m">{t(s["titulo"])}</h2>'
             f'<div class="tl-larga"><div class="tl-quadro">{fig}{leg}</div>{fx}</div>')
    else:  # par
        largura, altura = CAIXA['par']
        lados = s['imagens']
        altura -= DESCONTO['legenda'] if any(x.get('legenda') for x in lados) else 0
        cols = ''
        for j, lado in enumerate(lados):
            fig = _imagem(lado, base, (largura, altura), f'{nome}, imagem {j + 1}')
            lg = f'<p class="tl-leg">{t(lado["legenda"])}</p>' if lado.get('legenda') else ''
            cols += (f'<div class="tl-lado{" viva" if j == 1 else ""}"><div class="tl-tag">'
                     f'{t(lado.get("rotulo", ("Antes", "Depois")[j]))}</div><div class="tl-quadro">{fig}{lg}</div></div>')
        m = f'<h2 class="tx-h m">{t(s["titulo"])}</h2><div class="tl-par">{cols}</div>'
    fonte = s.get('fonte', meta.get('fonte', ''))
    return dt._moldura(n, s.get('rotulo', ''), m, fonte, meta.get('classificacao', dt.deck.CLASSIFICACAO))
