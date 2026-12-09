"""O deck de entrega: os tipos `tela`, `foco` e `de_para` sobre o motor de slides em `entrega/motor`.

O motor monta slide de texto. O deck que acompanha uma entrega tem foco no print: este módulo
registra os tipos dele no motor (moldura, marca, capa, fecho e saída são os mesmos) e acrescenta
as travas e a medida do print.
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, '..', '..', 'motor'))

import deck_texto as dt  # noqa: E402
import de_para  # noqa: E402
import deck_tela  # noqa: E402
import deck_foco  # noqa: E402

CAPA = os.path.normpath(os.path.join(AQUI, '..', '..', '..', 'marca', 'capa.jpg'))  # a mesma do relatório técnico

dt.registrar('tela', ('titulo',), deck_tela.slide_tela, exigir=deck_tela.exigir, css=deck_tela.CSS_TELA)
dt.registrar('de_para', ('titulo', 'linhas'), de_para.slide, exigir=de_para.exigir, css=de_para.CSS)
dt.registrar('foco', ('titulo',), deck_foco.slide_foco, exigir=deck_foco.exigir, css=deck_foco.CSS)


def preparar(spec, base):
    """Diz de que pasta ler as imagens e põe a capa da casa onde o roteiro não escolheu outra."""
    spec.setdefault('meta', {})['_base'] = base
    for s in spec.get('slides', []):
        if s.get('tipo') == 'capa' and 'foto' not in s:
            s['foto'] = CAPA
    return spec


def montar_html(spec, base='.'):
    """O HTML do deck de entrega. Não roda as travas: quem gera arquivo é o `montar.py`, que roda."""
    return dt.montar_html(preparar(spec, os.path.abspath(base)))


def conferir_html(html):
    """A conferência do motor (texto que estoura) mais a medida do print (margem, rodapé, letra pequena)."""
    import conferir_deck
    return conferir_deck.conferir(html, medidores=[deck_tela.MEDIDOR, deck_foco.MEDIDOR])
