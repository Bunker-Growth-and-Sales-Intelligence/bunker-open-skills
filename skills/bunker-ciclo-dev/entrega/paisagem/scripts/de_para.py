"""O slide `de_para`: a tabela do que era para o que ficou, uma linha por item.

Serve para o que mudou de nome ou de lugar numa entrega e não precisa de print: campo antigo e
campo novo, componente substituído, regra que trocou. Texto entre crases vira código, para o nome
técnico aparecer como o desenvolvedor escreve. Até 8 linhas por slide; mais que isso, dois slides.
"""
import re

import deck_texto as dt

MAX_LINHAS = 8
COLUNAS = ['De', 'Para', 'O que muda']

CSS = """
.dp{width:100%;border-collapse:collapse;margin-top:40px}
.dp th{font-size:20px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#969696;text-align:left;
 padding:0 24px 14px 0;border-bottom:3px solid #0a0a0a}
.dp td{font-size:26px;line-height:1.3;padding:16px 24px 16px 0;border-bottom:1px solid #dddddd;vertical-align:top}
.dp td.de{color:#969696;width:30%}
.dp td.para{font-weight:800;width:30%}
.dp td.x{color:#555}
.dp code{font-family:ui-monospace,Menlo,monospace;font-size:.86em}
.dp-leg{font-size:26px;line-height:1.4;color:#555;margin-top:14px}
"""


def _codigo(texto):
    """Texto com `crase` vira código; o resto é escapado como todo texto do deck."""
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', dt.t(texto))


def exigir(i, s):
    linhas = s['linhas']
    if not 1 <= len(linhas) <= MAX_LINHAS:
        raise ValueError(f'slide {i} (de_para): são de 1 a {MAX_LINHAS} linhas por slide, e vieram {len(linhas)}')
    for k, linha in enumerate(linhas, 1):
        if not 2 <= len(linha) <= 3:
            raise ValueError(f'slide {i} (de_para): a linha {k} é [de, para] ou [de, para, o que muda]')


def slide(n, s, meta):
    cab = (s.get('colunas') or COLUNAS)[:3]
    linhas = ''.join(
        f'<tr><td class="de">{_codigo(l[0])}</td><td class="para">{_codigo(l[1])}</td>'
        f'<td class="x">{_codigo(l[2]) if len(l) > 2 else ""}</td></tr>' for l in s['linhas'])
    leg = f'<p class="dp-leg">{dt.t(s["legenda"])}</p>' if s.get('legenda') else ''
    m = (f'<h2 class="tx-h m">{dt.t(s["titulo"])}</h2>{leg}<table class="dp"><thead><tr>'
         + ''.join(f'<th>{dt.t(c)}</th>' for c in cab) + f'</tr></thead><tbody>{linhas}</tbody></table>')
    fonte = s.get('fonte', meta.get('fonte', ''))
    return dt._moldura(n, s.get('rotulo', ''), m, fonte, meta.get('classificacao', dt.deck.CLASSIFICACAO))
