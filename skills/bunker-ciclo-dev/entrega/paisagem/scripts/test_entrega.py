#!/usr/bin/env python3
"""Testes do paisagem do pacote de entrega. Rodar: python3 -m unittest test_entrega -v (na pasta scripts).

Os testes de PDF e de conferência precisam do Google Chrome e pulam sem ele. As telas dos testes
são geradas aqui, nunca um print real.
"""
import json
import os
import shutil
import subprocess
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
EXEMPLO = os.path.join(AQUI, '..', 'exemplos', 'exemplo.json')

try:
    import PIL.Image as _PIL
except ImportError:
    _PIL = None


def _tela_png(pasta, nome='tela.png', tamanho=(800, 500), dpi=None):
    """Uma 'tela' sintética: blocos cinzas, como uma interface."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', tamanho, 'white')
    d = ImageDraw.Draw(im)
    for y in range(20, tamanho[1] - 40, 60):
        d.rectangle([20, y, tamanho[0] - 20, y + 36], outline='#c9c9c9', fill='#f3f3f3')
    caminho = os.path.join(pasta, nome)
    im.save(caminho, dpi=dpi) if dpi else im.save(caminho)
    return caminho


def spec_exemplo():
    with open(EXEMPLO, encoding='utf-8') as f:
        return json.load(f)


class _ComPasta(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.pasta)

    def _deck(self, *slides, meta=None):
        import entrega
        return entrega.montar_html({'meta': dict(meta or {}), 'slides': list(slides)}, base=self.pasta)


@unittest.skipUnless(_PIL, 'sem Pillow')
class TestTela(_ComPasta):
    """O slide `tela`: um print recortado, com notas numeradas e marcadores, embutido no próprio HTML."""

    def test_imagem_vai_embutida_e_nunca_por_caminho_de_arquivo(self):
        _tela_png(self.pasta)
        html = self._deck({'tipo': 'tela', 'titulo': 'T', 'imagem': 'tela.png', 'notas': ['a', 'b']})
        self.assertIn('data:image/png;base64,', html)
        self.assertNotIn('file://', html)
        self.assertNotIn(self.pasta, html, 'o HTML abre em qualquer máquina: o caminho local não pode ir junto')

    def test_imagem_inexistente_diz_o_caminho(self):
        with self.assertRaises(ValueError) as e:
            self._deck({'tipo': 'tela', 'titulo': 'T', 'imagem': 'nao-existe.png'})
        self.assertIn('nao-existe.png', str(e.exception))

    def test_recorte_fora_da_imagem_diz_o_tamanho_dela(self):
        _tela_png(self.pasta, tamanho=(400, 300))
        with self.assertRaises(ValueError) as e:
            self._deck({'tipo': 'tela', 'titulo': 'T', 'imagem': 'tela.png', 'recorte': [300, 0, 200, 100]})
        self.assertIn('400x300', str(e.exception))

    def test_marcador_fora_de_0_a_100_e_recusado(self):
        _tela_png(self.pasta)
        with self.assertRaises(ValueError) as e:
            self._deck({'tipo': 'tela', 'titulo': 'T', 'imagem': 'tela.png', 'notas': ['a'], 'marcadores': [[120, 50]]})
        self.assertIn('marcador 1', str(e.exception))

    def test_mais_de_tres_notas_e_recusado(self):
        _tela_png(self.pasta)
        with self.assertRaises(ValueError) as e:
            self._deck({'tipo': 'tela', 'titulo': 'T', 'imagem': 'tela.png', 'notas': ['a', 'b', 'c', 'd']})
        self.assertIn('até 3 notas', str(e.exception))

    def test_par_exige_duas_imagens(self):
        _tela_png(self.pasta)
        with self.assertRaises(ValueError) as e:
            self._deck({'tipo': 'tela', 'layout': 'par', 'titulo': 'T', 'imagens': [{'imagem': 'tela.png'}]})
        self.assertIn('duas imagens', str(e.exception))

    def test_marcador_vira_numero_sobre_a_imagem_com_a_nota_do_mesmo_numero(self):
        _tela_png(self.pasta)
        html = self._deck({'tipo': 'tela', 'titulo': 'T', 'imagem': 'tela.png', 'notas': ['ponto', 'caixa'],
                           'marcadores': [[50, 50], [10, 10, 30, 20]]})
        self.assertIn('class="tl-n tl-mk" style="left:50%;top:50%">1</span>', html)
        self.assertIn('class="tl-bx" style="left:10%;top:10%;width:30%;height:20%"><span class="tl-n">2</span>', html)

    def test_layouts_largo_e_par_montam(self):
        _tela_png(self.pasta)
        largo = self._deck({'tipo': 'tela', 'layout': 'largo', 'titulo': 'T', 'imagem': 'tela.png', 'notas': ['a']})
        self.assertIn('tl-faixa c1', largo)
        par = self._deck({'tipo': 'tela', 'layout': 'par', 'titulo': 'T',
                          'imagens': [{'imagem': 'tela.png'}, {'imagem': 'tela.png', 'rotulo': 'Corrigido'}]})
        self.assertEqual(par.count('class="tl-fig"'), 2)
        self.assertIn('Corrigido', par)

    def test_print_ganha_espaco_no_desenho_lado(self):
        import deck_tela
        self.assertGreaterEqual(deck_tela.CAIXA['lado'][0], 1096, 'pedido de 13/10: o espaço do print um pouco maior')

    @unittest.skipUnless(os.path.exists(CHROME), 'sem Chrome')
    def test_conferencia_reprova_tela_inteira_sem_recorte(self):
        import entrega
        _tela_png(self.pasta, tamanho=(3000, 2400))
        problemas = entrega.conferir_html(self._deck({'tipo': 'tela', 'titulo': 'T', 'imagem': 'tela.png'}))
        self.assertTrue(any('encolheu' in p['problema'] and p.get('nivel') != 'aviso' for p in problemas), problemas)

    @unittest.skipUnless(os.path.exists(CHROME), 'sem Chrome')
    def test_conferencia_aprova_tela_recortada_em_densidade_2(self):
        import entrega
        _tela_png(self.pasta, tamanho=(1600, 1000), dpi=(144, 144))
        problemas = entrega.conferir_html(self._deck({'tipo': 'tela', 'titulo': 'T', 'imagem': 'tela.png', 'notas': ['a']}))
        self.assertEqual([p for p in problemas if p.get('nivel') != 'aviso'], [])

@unittest.skipUnless(_PIL, 'sem Pillow')
class TestFoco(_ComPasta):
    """O slide `foco`, o padrão: título curto e print inteiro, recorte com miniatura, ou dois prints lado a lado."""

    def test_sem_recorte_vai_a_tela_inteira_sem_miniatura(self):
        _tela_png(self.pasta, tamanho=(2880, 1800))
        html = self._deck({'tipo': 'foco', 'titulo': 'A ficha', 'imagem': 'tela.png'})
        self.assertIn('data-papel="inteira"', html, 'sem recorte, o print deveria ir inteiro')
        self.assertNotIn('Tela inteira', html, 'sem recorte não há miniatura para rotular')

    def test_recorte_vai_grande_com_a_miniatura_da_tela_inteira(self):
        _tela_png(self.pasta, tamanho=(2880, 1800))
        html = self._deck({'tipo': 'foco', 'titulo': 'A janela', 'imagem': 'tela.png', 'recorte': [400, 300, 1600, 900]})
        self.assertIn('data-papel="recorte"', html, 'o recorte deveria entrar como recorte')
        self.assertIn('data-papel="mini"', html, 'o recorte deveria vir com a miniatura da tela inteira')
        self.assertIn('Tela inteira', html, 'a miniatura deveria ter o rótulo')

    def test_recorte_que_pega_a_tela_toda_vai_como_tela_inteira_sem_miniatura(self):
        """Briefing de 06/11/2026: a miniatura aparece sempre que o print é um recorte, e só então."""
        _tela_png(self.pasta, tamanho=(2880, 1800))
        html = self._deck({'tipo': 'foco', 'titulo': 'A ficha', 'imagem': 'tela.png', 'recorte': [10, 0, 2860, 1790]})
        self.assertIn('data-papel="inteira"', html, 'PROVA: recorte do tamanho da tela é a tela inteira')
        self.assertNotIn('data-papel="mini"', html, 'PROVA: a miniatura repetiria o próprio print')

    def test_recorte_fora_do_print_diz_o_tamanho_dele(self):
        _tela_png(self.pasta, tamanho=(800, 500))
        with self.assertRaises(ValueError, msg='recorte fora do print deveria ser recusado') as c:
            self._deck({'tipo': 'foco', 'titulo': 'T', 'imagem': 'tela.png', 'recorte': [600, 0, 400, 400]})
        self.assertIn('800x500', str(c.exception), 'o erro deveria dizer o tamanho do print')

    def test_lados_exige_dois_prints(self):
        _tela_png(self.pasta)
        with self.assertRaises(ValueError, msg='lado a lado com um print só deveria ser recusado'):
            self._deck({'tipo': 'foco', 'titulo': 'T', 'lados': [{'imagem': 'tela.png'}]})

    def test_lados_monta_um_print_de_cada_lado_com_o_rotulo(self):
        _tela_png(self.pasta, 'br.png')
        _tela_png(self.pasta, 'ar.png')
        html = self._deck({'tipo': 'foco', 'titulo': 'O endereço', 'lados': [
            {'imagem': 'br.png', 'rotulo': 'Brasil'}, {'imagem': 'ar.png', 'rotulo': 'Argentina'}]})
        self.assertEqual(html.count('data-papel="lado"'), 2, 'cada lado deveria ter o seu print')
        self.assertIn('Brasil', html, 'o rótulo do primeiro lado deveria aparecer')
        self.assertIn('Argentina', html, 'o rótulo do segundo lado deveria aparecer')

    def test_borrar_muda_os_pixels_da_caixa_e_so_dela(self):
        from PIL import Image, ImageDraw
        import deck_foco
        im = Image.new('RGB', (400, 200), 'white')
        ImageDraw.Draw(im).text((20, 20), 'NOME REAL', fill='black')
        im.save(os.path.join(self.pasta, 'n.png'))
        borrada, _ = deck_foco._abrir({'imagem': 'n.png', 'borrar': [[10, 10, 120, 30]]}, self.pasta, 't')
        self.assertNotEqual(list(borrada.crop((10, 10, 130, 40)).getdata()), list(im.crop((10, 10, 130, 40)).getdata()),
                            'a caixa deveria sair borrada')
        self.assertEqual(borrada.getpixel((300, 150)), (255, 255, 255), 'fora da caixa nada muda')


@unittest.skipUnless(_PIL, 'sem Pillow')
class TestAnotar(_ComPasta):
    """O anotar.py grava a decisão de quem olhou o print e encosta o lado na borda real do elemento."""

    def _print(self):
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (2880, 1800), (200, 200, 200))
        ImageDraw.Draw(im).rectangle([500, 400, 2000, 1200], fill='white', outline='black', width=3)
        im.save(os.path.join(self.pasta, 'p.png'))

    def test_janela_justa_encosta_na_borda_sem_respiro(self):
        import anotar
        self._print()
        dec = os.path.join(self.pasta, 'd.json')
        anotar.main([dec, self.pasta, 'p.png', str(510 / 1.44), str(410 / 1.44), str(1990 / 1.44), str(1190 / 1.44), '--justo'])
        x, y, w, h = json.load(open(dec))['p.png']['recorte']
        self.assertLessEqual(abs(x - 500), 3, f'o lado esquerdo deveria encostar na borda real, veio {x}')
        self.assertLessEqual(abs(y - 400), 3, f'o topo deveria encostar na borda real, veio {y}')

    def test_fora_fica_gravado(self):
        import anotar
        self._print()
        dec = os.path.join(self.pasta, 'd.json')
        anotar.main([dec, self.pasta, 'p.png', 'fora'])
        self.assertTrue(json.load(open(dec))['p.png']['fora'], 'o print deveria ficar fora do deck')



class TestDePara(_ComPasta):
    """A tabela do que era para o que ficou."""

    def test_monta_com_codigo_entre_crases(self):
        html = self._deck({'tipo': 'de_para', 'titulo': 'T',
                           'linhas': [['`Campo_Antigo__c`', '`Campo_Novo__c`', 'Muda o nome.']]})
        self.assertIn('<table class="dp">', html)
        self.assertIn('<code>Campo_Antigo__c</code>', html)
        self.assertIn('Muda o nome.', html)

    def test_colunas_trocam_o_cabecalho(self):
        html = self._deck({'tipo': 'de_para', 'titulo': 'T', 'colunas': ['Era', 'Ficou', 'Por quê'],
                           'linhas': [['a', 'b', 'c']]})
        self.assertIn('<th>Era</th><th>Ficou</th><th>Por quê</th>', html)

    def test_mais_de_oito_linhas_e_recusado(self):
        with self.assertRaises(ValueError) as e:
            self._deck({'tipo': 'de_para', 'titulo': 'T', 'linhas': [['a', 'b', 'c']] * 9})
        self.assertIn('de 1 a 8 linhas', str(e.exception))

    def test_html_digitado_aparece_como_texto(self):
        html = self._deck({'tipo': 'de_para', 'titulo': 'T', 'linhas': [['<b>x</b>', 'y', 'z']]})
        self.assertIn('&lt;b&gt;x&lt;/b&gt;', html)


class TestTravas(unittest.TestCase):
    """O deck de entrega só mostra o que foi entregue. Se a trava falha, nada sai."""

    def _erros(self, texto, campo='titulo'):
        import travas
        return travas.conferir({'slides': [{'tipo': 'divisor', campo: texto}]})

    def test_texto_limpo_passa(self):
        self.assertEqual(self._erros('O cadastro de produto agora mostra o desconto na linha.'), [])

    def test_prazo_preco_status_e_placar_reprovam(self):
        for texto in ['A próxima fase sai em novembro.', 'Custou R$ 12 mil.', 'Status da entrega: verde.',
                      'Os 40 testes passaram, nenhum falhou.', 'Ficou pendente o relatório.']:
            with self.subTest(texto=texto):
                self.assertTrue(self._erros(texto), texto)

    def test_login_senha_e_chave_reprovam(self):
        for texto in ['Entre com maria@cliente.com.br.', 'senha: Abc12345', 'token=sk-abcdefghijklmnopqrstu']:
            with self.subTest(texto=texto):
                self.assertTrue(self._erros(texto, campo='sub'), texto)

    def test_travessao_reprova(self):
        self.assertTrue(self._erros('O campo novo — o de desconto.'))

    def test_nome_tecnico_entre_crases_nao_dispara_a_trava(self):
        self.assertEqual(self._erros('O campo `Status__c` virou lista.'), [])

    def test_texto_com_cara_de_ia_reprova(self):
        erros = self._erros('Isso não é um bug, é uma escolha.')
        self.assertTrue(any('cara de IA' in e for e in erros), erros)

    def test_texto_de_nota_e_de_tabela_tambem_e_lido(self):
        import travas
        erros = travas.conferir({'slides': [
            {'tipo': 'tela', 'titulo': 'T', 'imagem': 'x.png', 'notas': ['Prazo de entrega em maio.']},
            {'tipo': 'de_para', 'titulo': 'T', 'linhas': [['a', 'b', 'O preço muda.']]}]})
        self.assertEqual(len(erros), 2, erros)
        self.assertIn('slide 1', erros[0])
        self.assertIn('slide 2', erros[1])

    def test_caminho_da_imagem_nao_e_lido_como_texto(self):
        import travas
        self.assertEqual(travas.conferir({'slides': [
            {'tipo': 'tela', 'titulo': 'T', 'imagem': 'prints/status-pendente.png'}]}), [])


class TestCapa(_ComPasta):
    def test_capa_padrao_e_a_do_relatorio_tecnico(self):
        import entrega
        self.assertTrue(os.path.isfile(entrega.CAPA))
        spec = {'slides': [{'tipo': 'capa', 'titulo': 'Projeto'}]}
        entrega.preparar(spec, self.pasta)
        self.assertEqual(spec['slides'][0]['foto'], entrega.CAPA)

    def test_foto_dada_no_roteiro_e_respeitada(self):
        import entrega
        spec = {'slides': [{'tipo': 'capa', 'titulo': 'Projeto', 'foto': None}]}
        entrega.preparar(spec, self.pasta)
        self.assertIsNone(spec['slides'][0]['foto'])


class TestSeparacao(unittest.TestCase):
    def test_deck_copilot_sozinha_nao_conhece_tela(self):
        """Os tipos de tela são desta skill: a deck-copilot só os aceita depois que esta os registra."""
        r = subprocess.run([sys.executable, '-c',
                            'import sys; sys.path.insert(0, "../../motor"); import deck_texto; '
                            'print("tela" in deck_texto.TIPOS or "tela" in deck_texto.EXTRAS)'],
                           cwd=AQUI, capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), 'False', r.stderr)


class TestMontar(_ComPasta):
    def _rodar(self, spec, *extra):
        roteiro = os.path.join(self.pasta, 'roteiro.json')
        with open(roteiro, 'w', encoding='utf-8') as f:
            json.dump(spec, f, ensure_ascii=False)
        saida = os.path.join(self.pasta, 'saida')
        r = subprocess.run([sys.executable, os.path.join(AQUI, 'montar.py'), roteiro, '--saida', saida, *extra],
                           capture_output=True, text=True, timeout=300)
        return r, saida

    def test_saida_e_obrigatoria(self):
        r = subprocess.run([sys.executable, os.path.join(AQUI, 'montar.py'), EXEMPLO], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('--saida', r.stderr)

    def test_trava_que_falha_nao_deixa_sair_nada(self):
        r, saida = self._rodar({'slides': [{'tipo': 'divisor', 'titulo': 'Prazo em maio.'}]})
        self.assertEqual(r.returncode, 1)
        self.assertIn('prazo', r.stdout.lower())
        self.assertFalse(os.path.exists(saida), 'trava falhou: nenhum arquivo pode sair')

    @unittest.skipUnless(os.path.exists(CHROME) and _PIL, 'sem Chrome ou Pillow')
    def test_conferencia_que_falha_nao_deixa_sair_nada(self):
        _tela_png(self.pasta, tamanho=(3000, 2400))
        r, saida = self._rodar({'slides': [{'tipo': 'tela', 'titulo': 'Uma tela.', 'imagem': 'tela.png'}]})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('encolheu', r.stdout)
        self.assertFalse(os.path.exists(saida))


class TestExemplo(unittest.TestCase):
    def test_exemplo_passa_nas_travas(self):
        import travas
        self.assertEqual(travas.conferir(spec_exemplo()), [])

    def test_exemplo_usa_os_dois_tipos_e_os_tres_desenhos(self):
        slides = spec_exemplo()['slides']
        self.assertTrue({'tela', 'de_para'} <= {s['tipo'] for s in slides})
        self.assertEqual({s.get('layout', 'lado') for s in slides if s['tipo'] == 'tela'}, {'lado', 'largo', 'par'})

    @unittest.skipUnless(os.path.exists(CHROME) and _PIL, 'sem Chrome ou Pillow')
    def test_exemplo_sai_em_pdf_sem_nada_estourar(self):
        pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, pasta)
        r = subprocess.run([sys.executable, os.path.join(AQUI, 'montar.py'), EXEMPLO, '--saida', pasta],
                           capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(pasta, 'deck-entrega.pdf')))


class TestMaquina(unittest.TestCase):
    def test_preparar_maquina_lista_o_que_falta_sem_instalar(self):
        r = subprocess.run([sys.executable, os.path.join(AQUI, 'preparar_maquina.py'), '--json'],
                           capture_output=True, text=True)
        itens = {i['nome']: i for i in json.loads(r.stdout)}
        self.assertTrue({'python', 'pillow', 'chrome'} <= set(itens), itens)
        for i in itens.values():
            self.assertIn('ok', i)
            if not i['ok']:
                self.assertTrue(i.get('comando'), f'{i["nome"]}: falta o comando de instalação')


if __name__ == '__main__':
    unittest.main()


@unittest.skipUnless(_PIL, 'sem Pillow')
class TestBordaDoRecorte(_ComPasta):
    """A borda do print não pode cair no meio de uma linha de texto (deck de chat de 01/11/2026: fatias por altura)."""

    def _print_com_texto(self, nome, corte_no_texto):
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (600, 300), 'white')
        d = ImageDraw.Draw(im)
        for y in range(30, 280, 40):
            d.text((20, y), 'Anotado: la carga queda pendiente hasta tener los datos', fill='black')
        if corte_no_texto:
            im = im.crop((0, 34, 600, 236))   # começa e termina atravessando uma linha de letra
        caminho = os.path.join(self.pasta, nome)
        im.save(caminho)
        return caminho

    def test_recorte_que_atravessa_a_letra_e_reprovado(self):
        import entrega  # noqa: F401  (põe o caminho da deck-copilot no sys.path)
        import deck_foco
        from PIL import Image
        self._print_com_texto('fatia.png', True)
        self.assertEqual(deck_foco.bordas_no_meio_do_texto(Image.open(os.path.join(self.pasta, 'fatia.png'))), ['cima', 'baixo'])
        with self.assertRaisesRegex(ValueError, 'meio do texto'):
            self._deck({'tipo': 'foco', 'titulo': 'Fatia', 'imagem': 'fatia.png', 'dpr': 1})

    def test_print_que_termina_no_fundo_passa(self):
        import entrega  # noqa: F401
        import deck_foco
        from PIL import Image
        self._print_com_texto('inteiro.png', False)
        self.assertEqual(deck_foco.bordas_no_meio_do_texto(Image.open(os.path.join(self.pasta, 'inteiro.png'))), [])
        self._deck({'tipo': 'foco', 'titulo': 'Inteiro', 'imagem': 'inteiro.png', 'dpr': 1})

    def test_tela_inteira_em_densidade_2_termina_onde_a_janela_termina(self):
        # a captura da tela de verdade (densidade 2, sem recorte) pode terminar com a página continuando embaixo: não é fatia
        self._print_com_texto('janela.png', True)
        self._deck({'tipo': 'foco', 'titulo': 'Janela', 'imagem': 'janela.png'})

    def test_recorte_em_densidade_2_que_atravessa_a_letra_e_reprovado(self):
        self._print_com_texto('inteiro.png', False)
        with self.assertRaisesRegex(ValueError, 'meio do texto'):
            self._deck({'tipo': 'foco', 'titulo': 'Recorte', 'imagem': 'inteiro.png', 'recorte': [0, 34, 600, 202]})

    # Pedido de 25/11/2026 (pacote de 25/11/2026): o recorte ficava colado no canto de cima, pequeno, com metade da página
    # vazia. A sonda abaixo é do teste, não da skill: mede a geometria no Chrome sem depender do medidor que a skill traz.
    SONDA = '''<script>document.fonts.ready.then(function(){
      var out=JSON.parse(document.body.getAttribute('data-problemas')||'[]');
      document.querySelectorAll('deck-stage').forEach(function(p,i){
        var r=p.getBoundingClientRect(),k=r.width/1920,fo=p.querySelector('.fo'),f=p.querySelector('.fo-fig[data-papel="recorte"]');
        if(!fo||!f) return; var a=fo.getBoundingClientRect(), b=f.getBoundingClientRect(), m=p.querySelector('.fo-mini');
        var mini=m?m.getBoundingClientRect().width+40*k:0;
        out.push({slide:i+1,problema:'sonda',texto:JSON.stringify({dy:((b.top+b.bottom)/2-(a.top+a.bottom)/2)/k,
          dx:((b.left+b.right+mini)/2-(a.left+a.right)/2)/k, larg:b.width/(a.width-mini), alt:b.height/a.height})});
      });
      document.body.setAttribute('data-problemas',JSON.stringify(out));});</script>'''

    def _sonda(self, slide):
        import conferir_deck, deck_foco, deck_tela  # noqa: F401
        import entrega  # noqa: F401
        html = self._deck(slide)
        achados = conferir_deck.conferir(html, medidores=[self.SONDA])
        return json.loads([p for p in achados if p['problema'] == 'sonda'][0]['texto'])

    @unittest.skipUnless(os.path.exists(CHROME), 'sem Chrome')
    def test_recorte_largo_e_baixo_fica_no_centro_da_area_util(self):
        _tela_png(self.pasta, tamanho=(2880, 1800))
        g = self._sonda({'tipo': 'foco', 'titulo': 'A faixa', 'imagem': 'tela.png', 'recorte': [0, 560, 2880, 300]})
        self.assertLessEqual(abs(g['dy']), 3, f'PROVA: o recorte deveria ficar no meio da altura da área útil, não colado em cima: {g}')
        self.assertLessEqual(abs(g['dx']), 3, f'PROVA: o recorte e a miniatura deveriam ficar no meio da largura: {g}')
        self.assertGreaterEqual(g['larg'], 0.97, f'PROVA: o recorte largo deveria ocupar a largura útil ao lado da miniatura: {g}')

    @unittest.skipUnless(os.path.exists(CHROME), 'sem Chrome')
    def test_recorte_alto_ocupa_a_altura_util(self):
        _tela_png(self.pasta, tamanho=(2880, 1800))
        g = self._sonda({'tipo': 'foco', 'titulo': 'O card', 'imagem': 'tela.png', 'recorte': [400, 200, 900, 1400]})
        self.assertLessEqual(abs(g['dy']), 3, f'PROVA: centralizado na altura: {g}')
        self.assertGreaterEqual(g['alt'], 0.97, f'PROVA: o recorte alto deveria ocupar a altura útil: {g}')

    @unittest.skipUnless(os.path.exists(CHROME), 'sem Chrome')
    def test_conferencia_reprova_recorte_fora_do_centro(self):
        import entrega
        _tela_png(self.pasta, tamanho=(2880, 1800))
        html = self._deck({'tipo': 'foco', 'titulo': 'A faixa', 'imagem': 'tela.png', 'recorte': [0, 560, 2880, 300]})
        torto = html.replace('<div class="fo">', '<div class="fo" style="align-items:flex-start;justify-content:flex-start">')
        problemas = entrega.conferir_html(torto)
        self.assertTrue(any('centro' in p['problema'] for p in problemas), f'PROVA: a conferência deveria pegar o recorte fora do centro: {problemas}')

    def test_tela_sintetica_do_exemplo_passa(self):
        _tela_png(self.pasta)
        self._deck({'tipo': 'foco', 'titulo': 'Tela', 'imagem': 'tela.png'})

