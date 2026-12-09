#!/usr/bin/env python3
"""Testes do motor de slides do pacote de entrega. Rodar: python3 -m unittest test_deck -v (na pasta scripts).

Os testes de PDF e de conferência precisam do Google Chrome e pulam sem ele.
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

def _achar_chrome():
    """BUNKER_CHROME, senão o Chrome do Mac, senão o primeiro Chrome ou Chromium do PATH."""
    import shutil
    if os.environ.get('BUNKER_CHROME'):
        return os.environ['BUNKER_CHROME']
    mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    if os.path.exists(mac):
        return mac
    for nome in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome'):
        achado = shutil.which(nome)
        if achado:
            return achado
    return mac


CHROME = _achar_chrome()
EXEMPLO = os.path.join(AQUI, 'exemplo-deck.json')


def spec_exemplo():
    return json.load(open(EXEMPLO, encoding='utf-8'))


class TestMontagem(unittest.TestCase):
    def test_cada_slide_do_exemplo_vira_um_deck_stage(self):
        import deck_texto
        spec = spec_exemplo()
        html = deck_texto.montar_html(spec)
        self.assertEqual(html.count('<deck-stage'), len(spec['slides']))

    def test_exemplo_cobre_todos_os_tipos(self):
        import deck_texto
        usados = {s['tipo'] for s in spec_exemplo()['slides']}
        self.assertEqual(usados, set(deck_texto.TIPOS))

    def test_tipo_desconhecido_lista_os_validos(self):
        import deck_texto
        with self.assertRaises(ValueError) as e:
            deck_texto.montar_html({'meta': {}, 'slides': [{'tipo': 'inexistente'}]})
        self.assertIn('definicao', str(e.exception))

    def test_campo_obrigatorio_ausente_diz_qual(self):
        import deck_texto
        with self.assertRaises(ValueError) as e:
            deck_texto.montar_html({'meta': {}, 'slides': [{'tipo': 'formula'}]})
        self.assertIn('formula', str(e.exception))

    def test_texto_do_usuario_e_escapado(self):
        import deck_texto
        spec = {'meta': {}, 'slides': [{'tipo': 'citacao', 'frase': '<script>x()</script>', 'autor': 'a'}]}
        html = deck_texto.montar_html(spec)
        self.assertNotIn('<script>x()</script>', html)
        self.assertIn('&lt;script&gt;', html)

    def test_negrito_com_asteriscos(self):
        import deck_texto
        self.assertEqual(deck_texto.t('a **b** c'), 'a <b>b</b> c')

    def test_classificacao_da_meta_chega_ao_rodape(self):
        import deck_texto
        spec = spec_exemplo()
        spec['meta']['classificacao'] = 'Material de aula'
        html = deck_texto.montar_html(spec)
        self.assertIn('Material de aula', html)
        self.assertNotIn('Confidencial · uso do cliente', html)


@unittest.skipUnless(os.path.exists(CHROME), 'sem Chrome')
class TestSaida(unittest.TestCase):
    def test_pdf_tem_uma_pagina_por_slide(self):
        import deck_texto, montar
        spec = spec_exemplo()
        with tempfile.TemporaryDirectory() as d:
            html = montar.gravar(spec, d, pdf=True, pptx=False)['pdf']
            out = os.popen(f'pdfinfo "{html}" 2>/dev/null | grep Pages').read()
            self.assertEqual(int(out.split()[-1]), len(spec['slides']))

    def test_conferencia_aprova_o_exemplo(self):
        import conferir_deck, deck_texto
        problemas = conferir_deck.conferir(deck_texto.montar_html(spec_exemplo()))
        self.assertEqual(problemas, [])

    def test_conferencia_reprova_texto_que_estoura_o_slide(self):
        import conferir_deck, deck_texto
        spec = {'meta': {}, 'slides': [{'tipo': 'definicao', 'termo': 'X' * 400,
                                        'sub': 'lorem ' * 300,
                                        'cartoes': [['a', 'b'], ['c', 'd'], ['e', 'f']]}]}
        problemas = conferir_deck.conferir(deck_texto.montar_html(spec))
        self.assertTrue(problemas, 'texto gigante precisa ser reprovado')


class TestAcento(unittest.TestCase):
    """O brandbook da Bunker é monocromático: preto, branco e cinzas. Sem cor vibrante."""

    def _html_sem_matriz(self, meta=None):
        import deck_texto
        spec = {'meta': meta or {}, 'slides': [
            {'tipo': 'definicao', 'termo': 'X', 'cartoes': [['a', 'b'], ['c', 'd']]},
            {'tipo': 'formula', 'numerador': 'A + B', 'denominador': 'C', 'resultado': 'X'},
            {'tipo': 'citacao', 'frase': 'frase'},
            {'tipo': 'passos', 'titulo': 'T', 'passos': [['a', 'b'], ['c', 'd']]},
            {'tipo': 'comparacao', 'esquerda': {'numero': '1'}, 'direita': {'numero': '2'}},
            {'tipo': 'lista', 'titulo': 'T', 'itens': [['a', 'b']]},
            QUADRANTES_OK]}
        return deck_texto.montar_html(spec)

    def test_paleta_padrao_nao_tem_vermelho_nem_cor_vibrante(self):
        html = self._html_sem_matriz()
        self.assertNotIn('#b03a2e', html)
        import re
        # só preto, branco e cinzas (r = g = b) fora do que a pulse desenha
        cores = set(re.findall(r'#[0-9a-fA-F]{6}\b', html.split('<body>')[0]))
        vivas = [c for c in cores if len({c[1:3].lower(), c[3:5].lower(), c[5:7].lower()}) > 1]
        self.assertEqual(vivas, [], vivas)

    def test_matriz_de_dispersao_tambem_sai_monocromatica(self):
        import deck_texto
        spec = {'meta': {}, 'slides': [{'tipo': 'matriz', 'pergunta': 'P?', 'manchete': 'M', 'eixo_x': 'Valor',
                                        'eixo_y': 'Urgência', 'nomes': ['a', 'b', 'c', 'd'], 'alvo': 0,
                                        'pontos': [[1, 2], [3, 5], [8, 13], [13, 8], [2, 2], [5, 5]]}]}
        html = deck_texto.montar_html(spec)
        self.assertNotIn('#b03a2e', html)

    def test_cor_do_cliente_vira_o_acento(self):
        html = self._html_sem_matriz({'cor': '#1d6fa5', 'cor_secundaria': '#333333'})
        self.assertIn('#1d6fa5', html)
        import deck_texto
        deck_texto.paleta.definir_marca('#0a0a0a', '#b03a2e', '#555555')  # devolve o padrão


QUADRANTES_OK = {'tipo': 'quadrantes', 'titulo': 'O que sai agora?', 'eixo_x': 'Valor', 'eixo_y': 'Urgência',
                 'destaque': 0,
                 'quadrantes': [{'nome': 'Fazer agora', 'leitura': 'Valor alto e urgente', 'itens': ['Contrato do cliente']},
                                {'nome': 'Armadilha', 'leitura': 'Urgente e de pouco valor', 'itens': ['Logo do site']},
                                {'nome': 'Agendar', 'leitura': 'Valor alto, pode esperar', 'itens': ['Adequar à LGPD']},
                                {'nome': 'Estacionar', 'leitura': 'Nem valor nem urgência', 'itens': []}]}


class TestQuadrantes(unittest.TestCase):
    def test_a_lista_de_cada_quadrante_aparece_no_slide(self):
        import deck_texto
        html = deck_texto.montar_html({'meta': {}, 'slides': [QUADRANTES_OK]})
        for texto in ('Contrato do cliente', 'Logo do site', 'Adequar à LGPD', 'Fazer agora', 'Estacionar'):
            self.assertIn(texto, html)

    def test_so_o_destaque_leva_a_cor(self):
        import deck_texto
        html = deck_texto.montar_html({'meta': {}, 'slides': [QUADRANTES_OK]})
        self.assertEqual(html.count('class="q viva"'), 1)
        self.assertEqual(html.count('class="q"'), 3)

    def test_precisa_de_exatamente_quatro_quadrantes(self):
        import deck_texto
        ruim = dict(QUADRANTES_OK, quadrantes=QUADRANTES_OK['quadrantes'][:3])
        with self.assertRaises(ValueError) as e:
            deck_texto.montar_html({'meta': {}, 'slides': [ruim]})
        self.assertIn('quatro', str(e.exception))

    def test_quadrante_sem_nome_diz_qual(self):
        import deck_texto
        q = [dict(x) for x in QUADRANTES_OK['quadrantes']]
        del q[2]['nome']
        with self.assertRaises(ValueError) as e:
            deck_texto.montar_html({'meta': {}, 'slides': [dict(QUADRANTES_OK, quadrantes=q)]})
        self.assertIn('nome', str(e.exception))

    def test_item_do_quadrante_e_escapado(self):
        import deck_texto
        q = [dict(x) for x in QUADRANTES_OK['quadrantes']]
        q[0]['itens'] = ['<img src=x onerror=y()>']
        html = deck_texto.montar_html({'meta': {}, 'slides': [dict(QUADRANTES_OK, quadrantes=q)]})
        self.assertNotIn('<img src=x', html)

    def test_legenda_propria_substitui_a_automatica(self):
        import deck_texto
        spec = dict(QUADRANTES_OK, legenda='Para a direita, menos esforço. Para cima, mais WSJF.')
        html = deck_texto.montar_html({'meta': {}, 'slides': [spec]})
        self.assertIn('Para a direita, menos esforço. Para cima, mais WSJF.', html)
        self.assertNotIn('Para a direita, mais valor', html)

    def test_legenda_vazia_esconde_a_legenda(self):
        import deck_texto
        html = deck_texto.montar_html({'meta': {}, 'slides': [dict(QUADRANTES_OK, legenda='')]})
        self.assertNotIn('class="qleg"', html)

    def test_os_dois_eixos_aparecem_nomeados_como_numa_matriz(self):
        import deck_texto
        html = deck_texto.montar_html({'meta': {}, 'slides': [QUADRANTES_OK]})
        self.assertIn('class="eixo-y"', html)
        self.assertIn('class="eixo-x"', html)
        self.assertRegex(html, r'class="eixo-y"[^>]*>\s*<span>Urgência')
        self.assertRegex(html, r'class="eixo-x"[^>]*>\s*<span>Valor')

    def test_sigla_no_eixo_continua_em_maiuscula(self):
        import deck_texto
        html = deck_texto.montar_html({'meta': {}, 'slides': [dict(QUADRANTES_OK, eixo_y='WSJF')]})
        self.assertRegex(html, r'class="eixo-y"[^>]*>\s*<span>WSJF')

    def test_destaque_e_o_bloco_preto_com_texto_branco(self):
        import deck_texto
        html = deck_texto.montar_html({'meta': {}, 'slides': [QUADRANTES_OK]})
        self.assertRegex(html, r'\.q\.viva\{[^}]*background:#0a0a0a')

    def test_sem_legenda_propria_nao_ha_legenda(self):
        import deck_texto
        html = deck_texto.montar_html({'meta': {}, 'slides': [QUADRANTES_OK]})
        self.assertNotIn('class="qleg"', html)

    @unittest.skipUnless(os.path.exists(CHROME), 'sem Chrome')
    def test_conferencia_aprova_quadrantes_com_quatro_itens(self):
        import conferir_deck, deck_texto
        q = [dict(x, itens=['Item de exemplo número %d' % i for i in range(4)]) for x in QUADRANTES_OK['quadrantes']]
        problemas = conferir_deck.conferir(deck_texto.montar_html(
            {'meta': {}, 'slides': [dict(QUADRANTES_OK, quadrantes=q)]}))
        self.assertEqual(problemas, [])

    @unittest.skipUnless(os.path.exists(CHROME), 'sem Chrome')
    def test_conferencia_reprova_quadrantes_lotados(self):
        import conferir_deck, deck_texto
        q = [dict(x, itens=['Item de exemplo comprido número %d' % i for i in range(14)]) for x in QUADRANTES_OK['quadrantes']]
        problemas = conferir_deck.conferir(deck_texto.montar_html(
            {'meta': {}, 'slides': [dict(QUADRANTES_OK, quadrantes=q)]}))
        self.assertTrue(problemas)


try:
    import PIL.Image as _PIL
except ImportError:  # sem Pillow, a foto própria entra como veio
    _PIL = None


@unittest.skipUnless(_PIL, 'sem Pillow')
class TestFotoDaCapa(unittest.TestCase):
    def _foto(self, d):
        caminho = os.path.join(d, 'minha.jpg')
        _PIL.new('RGB', (800, 600), (200, 30, 30)).save(caminho)
        return caminho

    def _jpegs(self, html):
        import base64, io, re
        out = []
        for b in re.findall(r'data:image/jpeg;base64,([A-Za-z0-9+/=]+)', html):
            out.append(_PIL.open(io.BytesIO(base64.b64decode(b))))
        return out

    def test_foto_propria_entra_em_preto_e_branco_no_tamanho_do_palco(self):
        import deck_texto
        with tempfile.TemporaryDirectory() as d:
            spec = {'meta': {}, 'slides': [{'tipo': 'capa', 'titulo': 'X', 'foto': self._foto(d)}]}
            imagens = self._jpegs(deck_texto.montar_html(spec))
        self.assertTrue(any(i.size == (1920, 1080) and i.mode == 'L' for i in imagens),
                        [(i.size, i.mode) for i in imagens])

    def test_foto_inexistente_diz_o_caminho(self):
        import deck_texto
        spec = {'meta': {}, 'slides': [{'tipo': 'capa', 'titulo': 'X', 'foto': '/nao/existe/foto.jpg'}]}
        with self.assertRaises(ValueError) as e:
            deck_texto.montar_html(spec)
        self.assertIn('/nao/existe/foto.jpg', str(e.exception))

    def test_foto_padrao_continua_funcionando(self):
        import deck_texto
        html = deck_texto.montar_html({'meta': {}, 'slides': [{'tipo': 'capa', 'titulo': 'X'}]})
        self.assertIn('class="fundo"', html)

    def test_foto_null_tira_a_foto(self):
        import deck_texto
        html = deck_texto.montar_html({'meta': {}, 'slides': [{'tipo': 'capa', 'titulo': 'X', 'foto': None}]})
        self.assertNotIn('class="fundo"', html)


class TestCitacaoEscura(unittest.TestCase):
    def _html(self, **extra):
        import deck_texto
        sl = dict({'tipo': 'citacao', 'frase': 'Uma frase.', 'autor': 'Alguém'}, **extra)
        return deck_texto.montar_html({'meta': {}, 'slides': [sl]})

    def test_citacao_clara_continua_igual(self):
        self.assertNotIn('deck-stage class="escuro"', self._html())

    def test_citacao_escura_usa_o_palco_preto(self):
        html = self._html(escuro=True)
        self.assertIn('deck-stage class="escuro"', html)
        self.assertRegex(html, r'deck-stage\.escuro\{[^}]*background:#0a0a0a')

    def test_citacao_escura_troca_o_logo_do_cabecalho_para_o_branco(self):
        from pulso.marca import logo_branco, logo_preto
        escuro, claro = self._html(escuro=True), self._html()
        self.assertIn(logo_branco(), escuro)
        self.assertNotIn(logo_preto(), escuro)
        self.assertIn(logo_preto(), claro)
        self.assertNotIn(logo_branco(), claro)

    def test_rodape_da_citacao_escura_tem_a_linha_escura(self):
        self.assertRegex(self._html(escuro=True), r'\.escuro \.rodape\{[^}]*border-top-color')

    @unittest.skipUnless(os.path.exists(CHROME), 'sem Chrome')
    def test_conferencia_aprova_a_citacao_escura(self):
        import conferir_deck
        frase = 'O erro mais comum de um engenheiro inteligente é otimizar uma coisa que nem deveria existir.'
        self.assertEqual(conferir_deck.conferir(self._html(escuro=True, frase=frase)), [])



class TestExtras(unittest.TestCase):
    """Tipo de slide de outra skill entra pelo registro, com a moldura e a saída deste motor."""

    def tearDown(self):
        import deck_texto
        deck_texto.EXTRAS.pop('teste_extra', None)

    def test_tela_aqui_aponta_a_skill_de_entrega(self):
        import deck_texto
        deck_texto.EXTRAS.pop('tela', None)
        with self.assertRaises(ValueError) as e:
            deck_texto.montar_html({'slides': [{'tipo': 'tela', 'titulo': 'T', 'imagem': 'x.png'}]})
        self.assertIn('paisagem/scripts/entrega.py', str(e.exception))

    def test_tipo_registrado_monta_com_campos_css_e_conferencia_propria(self):
        import deck_texto
        vistos = []
        deck_texto.registrar('teste_extra', ('titulo',),
                             lambda n, s, meta: f'<deck-stage><p class="zz">{s["titulo"]}</p></deck-stage>',
                             exigir=lambda i, s: vistos.append(i), css='.zz{color:#123456}')
        html = deck_texto.montar_html({'slides': [{'tipo': 'teste_extra', 'titulo': 'Oi'}]})
        self.assertIn('<p class="zz">Oi</p>', html)
        self.assertIn('.zz{color:#123456}', html)
        self.assertEqual(vistos, [1])
        with self.assertRaises(ValueError) as e:
            deck_texto.montar_html({'slides': [{'tipo': 'teste_extra'}]})
        self.assertIn('falta titulo', str(e.exception))

    def test_exemplo_nao_tem_tipo_de_outra_skill(self):
        tipos = {s['tipo'] for s in spec_exemplo()['slides']}
        self.assertFalse(tipos & {'tela', 'de_para'})


if __name__ == '__main__':
    unittest.main()
