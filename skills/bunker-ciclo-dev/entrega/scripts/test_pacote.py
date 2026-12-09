"""Testes do pacote de entrega técnica. Rodar: python3 -m unittest test_pacote -v (na pasta scripts).

Gera o exemplo de verdade (precisa do Chrome) e confere o que o briefing de 06/11/2026 pede: os dois arquivos juntos,
o mesmo código nas duas capas, cada um citando o outro, só PDF, e nenhum dos dois quando uma trava falha.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
RETRATO = RAIZ / 'retrato' / 'exemplo' / 'relatorio-exemplo.json'
PAISAGEM = RAIZ / 'exemplo' / 'telas.json'
sys.path.insert(0, str(AQUI))

import pacote  # noqa: E402


def gerar(retrato, paisagem, saida, *extra):
    return subprocess.run([sys.executable, str(AQUI / 'pacote.py'), '--retrato', str(retrato), '--paisagem', str(paisagem),
                           '--saida', str(saida), *extra], capture_output=True, text=True)


class TestCapa(unittest.TestCase):
    def test_rotulo_leva_o_codigo_e_o_pe_cita_o_relatorio(self):
        spec = {'slides': [{'tipo': 'capa', 'titulo': 'X', 'pe': 'Cliente'}]}
        pacote.marcar_capa_do_paisagem(spec, 'RTE-X-2026-001')
        c = spec['slides'][0]
        self.assertIn('RTE-X-2026-001', c['rotulo'])
        self.assertIn('relatório técnico de mesmo código', c['pe'])
        pacote.marcar_capa_do_paisagem(spec, 'RTE-X-2026-001')
        self.assertEqual(c['pe'].count('relatório técnico'), 1, 'marcar de novo não repete o pé')

    def test_sem_capa_nao_gera(self):
        with self.assertRaises(SystemExit):
            pacote.marcar_capa_do_paisagem({'slides': [{'tipo': 'foco', 'titulo': 'T'}]}, 'RTE-X-2026-001')

    def test_dois_nomes_para_a_mesma_entrega_avisam(self):
        rel = {'meta': {'titulo': 'Assistente de carga da Argentina', 'codigo': 'RTE-CLIENTE-2026-007'}}
        self.assertIsNotNone(pacote.titulos_diferentes(rel, {'slides': [{'tipo': 'capa', 'titulo': 'Chat de carga da Argentina'}]}))
        self.assertIsNone(pacote.titulos_diferentes(rel, {'slides': [{'tipo': 'capa', 'titulo': 'Assistente de carga da Argentina'}]}))


class TestNomesProibidos(unittest.TestCase):
    """Nome da lista `nomes-proibidos.txt` não sai em nenhum dos dois arquivos."""

    def test_acha_o_nome_sem_ligar_para_caixa_nem_acento(self):
        dados = {'meta': {'titulo': 'Painel'}, 'slides': [{'titulo': 'A tela da ACME Alimentos'}],
                 'resumo': ['Feito para o João da Silva.']}
        achados = pacote.nomes_proibidos_em(dados, ['acme alimentos', 'Joao da Silva', 'Outro'])
        self.assertEqual(sorted(achados), ['Joao da Silva', 'acme alimentos'])

    def test_palavra_dentro_de_outra_nao_conta(self):
        self.assertEqual(pacote.nomes_proibidos_em({'p': 'O caderno de testes'}, ['Cade']), [])
        self.assertEqual(pacote.nomes_proibidos_em({'p': 'O arcade da loja'}, ['Cade']), [],
                         'nome no fim de outra palavra também não conta')

    def test_lista_ignora_linha_vazia_e_comentario(self):
        arq = Path(tempfile.mkdtemp()) / 'nomes.txt'
        self.addCleanup(shutil.rmtree, arq.parent)
        arq.write_text('# um nome por linha\n\nACME Alimentos\n  Joao da Silva  \n', encoding='utf-8')
        self.assertEqual(pacote.ler_nomes_proibidos(arq), ['ACME Alimentos', 'Joao da Silva'])

    def test_sem_arquivo_a_lista_e_vazia(self):
        self.assertEqual(pacote.ler_nomes_proibidos(Path('/nao/existe.txt')), [])

    def test_nome_proibido_impede_os_dois_arquivos(self):
        pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, pasta)
        nomes = pasta / 'nomes.txt'
        nomes.write_text('Cliente Exemplo\n', encoding='utf-8')
        r = gerar(RETRATO, PAISAGEM, pasta / 'saida', '--nomes', str(nomes))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('Cliente Exemplo', r.stdout + r.stderr)
        self.assertFalse((pasta / 'saida').exists() and any((pasta / 'saida').iterdir()),
                         'PROVA: com nome proibido, nenhum dos dois sai')


@unittest.skipUnless(shutil.which('google-chrome') or os.path.exists('/Applications/Google Chrome.app') or os.environ.get('BUNKER_CHROME'),
                     'sem Chrome')
class TestPacote(unittest.TestCase):
    def setUp(self):
        self.pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.pasta)

    def test_os_dois_saem_juntos_so_em_pdf_com_o_mesmo_codigo(self):
        r = gerar(RETRATO, PAISAGEM, self.pasta / 'saida')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        arquivos = sorted(p.name for p in (self.pasta / 'saida').iterdir())
        base = 'RTE-EXEMPLO-2026-001 Painel de metas comerciais'
        self.assertIn(f'{base}.pdf', arquivos)
        self.assertIn(f'{base} (telas).pdf', arquivos)
        self.assertFalse([a for a in arquivos if a.endswith(('.pptx', '.docx'))], 'PROVA: o pacote é só PDF')
        ret = (self.pasta / 'saida' / f'{base}.html').read_text(encoding='utf-8')
        pai = (self.pasta / 'saida' / f'{base} (telas).html').read_text(encoding='utf-8')
        self.assertIn('Acompanha', ret, 'PROVA: o retrato cita o paisagem')
        self.assertIn('RTE-EXEMPLO-2026-001', pai, 'PROVA: o paisagem leva o código na capa')
        self.assertFalse(list(RETRATO.parent.glob('.pacote-*.json')) + list(PAISAGEM.parent.glob('.pacote-*.json')),
                         'os JSON temporários são apagados')

    def test_trava_de_um_impede_os_dois(self):
        spec = json.loads(PAISAGEM.read_text(encoding='utf-8'))
        spec['slides'][2]['titulo'] = 'O painel passou em todos os testes, login vendedor@cliente.com'
        ruim = PAISAGEM.parent / '.teste-trava.json'
        ruim.write_text(json.dumps(spec, ensure_ascii=False), encoding='utf-8')
        self.addCleanup(ruim.unlink)
        r = gerar(RETRATO, ruim, self.pasta / 'saida')
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.pasta / 'saida').exists() and any((self.pasta / 'saida').iterdir()),
                         'PROVA: com trava no paisagem, nem o retrato sai')


if __name__ == '__main__':
    unittest.main()
