"""O slide `foco`: só um título curto e o print, do jeito que o cliente aprovou em 15/10/2026 (um portal de cliente).

Três modos, escolhidos print a print por quem monta o deck, olhando o print (ver references/recorte.md):
  - tela inteira (sem `recorte`): página, lista, ficha, aviso, chat; o print ocupa a largura toda;
  - recorte (`recorte` = [x, y, w, h] em px do print): janela, etapa de assistente ou card; o recorte cresce até a
    área útil abaixo do título e fica no centro dela, nos dois eixos, com a miniatura da tela inteira ao lado e o
    recorte marcado em laranja; recorte largo e baixo estreita a miniatura para ganhar largura (pedido de 25/11/2026). Recorte com 97% ou
    mais da largura e da altura é a tela inteira e vai sem miniatura (briefing de 06/11/2026);
  - lado a lado (`lados` = dois objetos com `imagem`, `rotulo` e, se quiser, `recorte` e `borrar`): o de-para de
    duas telas, um print de cada lado (Aura do Brasil x LWC da Argentina, antes e depois).
`borrar` = lista de [x, y, w, h] em px do print original: nome de pessoa real, borrado antes de recortar.

A medida: tela inteira e lado a lado não reprovam por letra pequena (são contexto e comparação, conferidos no olho);
o recorte reprova abaixo de 11 px. Os prints entram com 256 cores (tela de sistema é cor chapada; a letra não muda
e o PDF fica com um quarto do peso) e no máximo `FOCO_DENS` px de imagem por px de palco (padrão 2).
"""
import base64
import io
import os

import deck_texto as dt

AREA = (1680, 675)  # a área útil abaixo do título, medida no palco de 1920x1080 (do fim do título ao rodapé)
CAIXA_INTEIRA = AREA
CAIXA_LADO = (812, 640)
MINI = 350           # miniatura da tela inteira, ao lado do recorte
MINI_ESTREITA = 240  # recorte largo e baixo: a miniatura estreita e o recorte ganha a largura (pedido de 25/11/2026)
VAO = 40
QUASE_TUDO = 0.97  # recorte com 97% ou mais da largura e da altura é a tela inteira: sem miniatura
LARANJA = (242, 101, 34)

CSS = """
.fo-h{font-size:46px;line-height:1.1;font-weight:900;letter-spacing:-.02em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.fo{flex:1;min-height:0;display:flex;gap:40px;margin-top:26px;align-items:center;justify-content:center}
.fo-fig{position:relative;flex:none;border:1px solid #cfcfcf;background:#fff;box-shadow:0 6px 24px rgba(0,0,0,.08)}
.fo-fig img{display:block;width:100%;height:100%}
.fo-mini{flex:none;display:flex;flex-direction:column;gap:12px}
.fo-mini .fo-fig{box-shadow:none}
.fo-mini p{font-size:20px;letter-spacing:.14em;text-transform:uppercase;color:#969696;font-weight:700}
.fo-dp{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:56px;margin-top:26px}
.fo-lado{display:flex;flex-direction:column;min-width:0}
.fo-tag{font-size:21px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#969696;
 border-top:3px solid #bdbdbd;padding:12px 0;margin-bottom:16px}
.fo-lado.viva .fo-tag{background:#0a0a0a;color:#fff;border-top-color:#0a0a0a;padding:12px 18px}
.fo-lado .fo-fig{align-self:flex-start}
"""

MEDIDOR = '''<script>
document.fonts.ready.then(function(){
  var out=JSON.parse(document.body.getAttribute('data-problemas')||'[]');
  document.querySelectorAll('deck-stage').forEach(function(p,i){
    var r=p.getBoundingClientRect(), k=r.width/1920;
    var rod=p.querySelector('.rodape'), limite=rod?(rod.getBoundingClientRect().top-r.top)/k:1080;
    p.querySelectorAll('.fo-fig').forEach(function(f){
      var b=f.getBoundingClientRect(), nome=f.getAttribute('data-nome')||'imagem';
      var dir=(b.right-r.left)/k, esq=(b.left-r.left)/k, base=(b.bottom-r.top)/k, larg=b.width/k;
      if(dir>1801||esq<119) out.push({slide:i+1,problema:'a imagem passa da margem lateral',texto:nome});
      else if(base>limite+4) out.push({slide:i+1,problema:'a imagem invade o rodapé',texto:nome});
      var img=f.querySelector('img');
      if(!img||!img.complete||!img.naturalWidth) out.push({slide:i+1,problema:'a imagem não carregou',texto:nome});
      if(f.getAttribute('data-papel')==='recorte'||f.getAttribute('data-papel')==='inteira'){
        var fo=f.closest('.fo'), a=fo.getBoundingClientRect(), mi=fo.querySelector('.fo-mini');
        var lm=mi?mi.getBoundingClientRect().width+40*k:0;
        var dy=Math.abs((b.top+b.bottom)/2-(a.top+a.bottom)/2)/k, dx=Math.abs((b.left+b.right+lm)/2-(a.left+a.right)/2)/k;
        if(dy>4||dx>4) out.push({slide:i+1,problema:'o print não está no centro da área útil (deslocado '+Math.round(Math.max(dx,dy))+'px)',texto:nome});
      }
      if(f.getAttribute('data-papel')==='recorte'){
        var letra=13*larg/parseFloat(f.getAttribute('data-css'));
        if(letra<11) out.push({slide:i+1,problema:'o recorte encolheu: letra de '+letra.toFixed(0)+'px no slide; mostre a tela inteira ou recorte menos',texto:nome});
      }
    });
  });
  document.body.setAttribute('data-problemas', JSON.stringify(out));
});
</script>'''


def _uri(im):
    buf = io.BytesIO()
    im.quantize(colors=256, method=2, dither=0).save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def _fig(im, caixa, nome, papel, dpr):
    from PIL import Image
    k = min(caixa[0] / im.width, caixa[1] / im.height)
    dw, dh = round(im.width * k), round(im.height * k)
    css = im.width / dpr
    dens = float(os.environ.get('FOCO_DENS', '2'))
    if im.width > dens * dw:
        im = im.resize((round(dens * dw), round(dens * dw * im.height / im.width)), Image.LANCZOS)
    return (f'<div class="fo-fig" style="width:{dw}px;height:{dh}px" data-nome="{dt._html.escape(nome)}" '
            f'data-papel="{papel}" data-css="{css:.0f}"><img src="{_uri(im)}" alt=""></div>')


def _abrir(spec, base, nome):
    """Abre o print, borra o que `borrar` manda e devolve (imagem inteira, recorte ou None)."""
    from PIL import Image, ImageFilter
    caminho = os.path.expanduser(spec['imagem'])
    if not os.path.isabs(caminho):
        caminho = os.path.join(base, caminho)
    if not os.path.isfile(caminho):
        raise ValueError(f'{nome}: a imagem "{spec["imagem"]}" não foi encontrada')
    im = Image.open(caminho).convert('RGB')
    for x, y, w, h in spec.get('borrar') or []:
        caixa = (x, y, x + w, y + h)
        im.paste(im.crop(caixa).filter(ImageFilter.GaussianBlur(14)), caixa)
    r = spec.get('recorte')
    if not r:
        return im, None
    x, y, w, h = r
    if x < 0 or y < 0 or x + w > im.width or y + h > im.height:
        raise ValueError(f'{nome}: o recorte {r} sai da imagem ({im.width}x{im.height})')
    if w >= QUASE_TUDO * im.width and h >= QUASE_TUDO * im.height:
        return im, None  # o recorte é a tela toda: vai inteira, e a miniatura repetiria o próprio print
    return im, im.crop((x, y, x + w, y + h))


def bordas_no_meio_do_texto(im, faixa=2, tolerancia=10, minimo=0.995, tinta=230, pixels_de_tinta=2):
    """Diz quais bordas (cima, baixo) do print caem no meio de uma linha de texto. A primeira e a última linha de pixels de um print
    ou de um recorte bem feito são linha de fundo: sem tinta de texto no miolo (até 2 px abaixo de 230; as pontas, onde fica a borda vertical do elemento, não contam: a ponta serrilhada de uma letra conta como tinta) ou de uma cor só (99,5 %
    dos pixels dentro da tolerância: o balão de letra branca cortado na largura dele). Uma linha curta de texto tem tinta e não
    passa; a linha entre dois parágrafos de um balão cinza, com a margem branca ao lado, passa. Letra na borda quer dizer corte
    por altura, não pela borda real da mensagem (deck de chat de 01/11/2026; regra apertada em 03/11, quando 3 % de
    tinta deixava passar uma linha curta)."""
    im = im.convert('RGB')
    w, h = im.size
    ruins = []
    borda = max(12, w // 50)   # a borda vertical do elemento (linha divisória) fica nas pontas: a tinta é contada no miolo
    for lado, linhas in (('cima', range(0, min(faixa, h))), ('baixo', range(max(0, h - faixa), h))):
        for y in linhas:
            px = list(im.crop((0, y, w, y + 1)).getdata())
            miolo = px[borda:w - borda] if w > 2 * borda + 10 else px
            fundo = max(set(miolo), key=miolo.count)
            # tinta = pixel que destoa da cor de fundo da linha (pega o acento cinza claro, que um limiar fixo deixava passar)
            escuros = sum(1 for p in miolo if max(abs(p[0] - fundo[0]), abs(p[1] - fundo[1]), abs(p[2] - fundo[2])) > 14)
            if escuros <= pixels_de_tinta:
                continue
            cor = max(set(px), key=px.count)
            iguais = sum(1 for p in px if max(abs(p[0] - cor[0]), abs(p[1] - cor[1]), abs(p[2] - cor[2])) <= tolerancia)
            if iguais / w < minimo:
                ruins.append(lado)
                break
    return ruins


def _conferir_bordas(im, nome, recorte, dpr):
    """Vale para todo recorte (a pessoa escolheu a caixa) e para todo print de densidade 1 (fatia de uma captura, nunca a tela de
    verdade). A tela inteira capturada em densidade 2 termina onde a janela termina, como o usuário a vê, e não é medida."""
    if recorte is None and dpr >= 2:
        return
    ruins = bordas_no_meio_do_texto(im)
    if ruins:
        raise ValueError(f'{nome}: o print corta uma linha de texto na borda de {" e de ".join(ruins)}: termine o corte numa faixa de fundo '
                         f'ou na borda real da mensagem, nunca no meio do texto')


def exigir(i, s):
    nome = f'slide {i} (foco)'
    if 'lados' in s:
        if len(s['lados']) != 2 or not all('imagem' in x for x in s['lados']):
            raise ValueError(f'{nome}: `lados` tem dois objetos, cada um com `imagem`')
    elif 'imagem' not in s:
        raise ValueError(f'{nome}: falta imagem (ou `lados`)')
    for x in s.get('lados') or [s]:
        r = x.get('recorte')
        if r is not None and (len(r) != 4 or r[2] < 50 or r[3] < 50):
            raise ValueError(f'{nome}: recorte é [x, y, largura, altura] em px do print: {r}')


def slide_foco(n, s, meta):
    from PIL import ImageDraw
    base = meta.get('_base', os.getcwd())
    nome = f'slide {n} (foco)'
    dpr = float(s.get('dpr', 2))
    if 'lados' in s:
        cols = ''
        for j, lado in enumerate(s['lados']):
            im, corte = _abrir(lado, base, nome)
            _conferir_bordas(corte or im, nome, lado.get('recorte') if corte is not None else None, dpr)
            fig = _fig(corte or im, CAIXA_LADO, os.path.basename(lado['imagem']), 'lado', dpr)
            rot = lado.get('rotulo', ('Antes', 'Depois')[j])
            cols += f'<div class="fo-lado{" viva" if j == 1 else ""}"><div class="fo-tag">{dt.t(rot)}</div>{fig}</div>'
        miolo = f'<div class="fo-dp">{cols}</div>'
    else:
        im, corte = _abrir(s, base, nome)
        _conferir_bordas(corte or im, nome, s.get('recorte') if corte is not None else None, dpr)
        arq = os.path.basename(s['imagem'])
        if corte is None:
            miolo = f'<div class="fo">{_fig(im, CAIXA_INTEIRA, arq, "inteira", dpr)}</div>'
        else:
            from PIL import Image
            x, y, w, h = s['recorte']
            # a miniatura estreita quando o recorte, na caixa larga, bate na largura antes da altura: ele cresce até a área útil
            largura = MINI_ESTREITA if w / h > (AREA[0] - VAO - MINI) / AREA[1] else MINI
            caixa = (AREA[0] - VAO - largura, AREA[1])
            mini = im.resize((largura * 2, round(largura * 2 * im.height / im.width)), Image.LANCZOS)
            k = mini.width / im.width
            ImageDraw.Draw(mini).rectangle((x * k, y * k, (x + w) * k, (y + h) * k), outline=LARANJA, width=6)
            mfig = (f'<div class="fo-fig" style="width:{largura}px;height:{round(largura * im.height / im.width)}px" '
                    f'data-nome="{dt._html.escape(arq)} (miniatura)" data-papel="mini" data-css="1">'
                    f'<img src="{_uri(mini)}" alt=""></div>')
            miolo = (f'<div class="fo">{_fig(corte, caixa, arq, "recorte", dpr)}'
                     f'<div class="fo-mini" style="width:{largura}px">{mfig}<p>Tela inteira</p></div></div>')
    m = f'<h2 class="fo-h">{dt.t(s["titulo"])}</h2>{miolo}'
    return dt._moldura(n, s.get('rotulo', ''), m, s.get('fonte', meta.get('fonte', '')),
                       meta.get('classificacao', dt.deck.CLASSIFICACAO))
