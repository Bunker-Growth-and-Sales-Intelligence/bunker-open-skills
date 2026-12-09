#!/usr/bin/env python3
"""Testes das travas do relatório técnico de entrega. Rodar: python3 -m unittest test_conferir -v (na pasta scripts)."""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import conferir  # noqa: E402


class TestRevisaoDeTextoNoHtml(unittest.TestCase):
    """A trava de texto com cara de IA roda sobre o HTML gerado e reprova o achado de peso 3."""

    def setUp(self):
        self.pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.pasta)

    def _html(self, texto):
        arq = self.pasta / "relatorio.html"
        arq.write_text(f"<html><body><section class=\"page\"><p>{texto}</p></section></body></html>",
                       encoding="utf-8")
        return arq

    def test_antitese_negada_reprova(self):
        erros = conferir.conferir_html(self._html("Isso não é um bug, é uma escolha."))
        self.assertTrue(any("cara de IA" in e for e in erros), erros)

    def test_texto_limpo_passa(self):
        erros = conferir.conferir_html(self._html("O pacote instala três classes e um conjunto de permissões."))
        self.assertEqual(erros, [])

    def test_nome_tecnico_em_code_passa(self):
        """Nome de API vai entre crases e sai como <code>; ali ele não é prosa, como no Markdown."""
        erros = conferir.conferir_html(self._html(
            "O tipo de registro <code>PrcDsgnFatorPrecificacao__c.Padrao</code> é lido pelo cálculo do preço."))
        self.assertEqual(erros, [])

    def test_nome_tecnico_em_pre_passa(self):
        erros = conferir.conferir_html(self._html(
            # prosa com acento de sobra: o detector só cobra acento de texto que já acentua
            "O comando abaixo instala o tipo de registro usado no cálculo do preço da régua.</p>"
            "<pre class=\"cmd\">sf project deploy start --metadata RecordType:PrcDsgnFatorPrecificacao__c.Padrao</pre><p>"))
        self.assertEqual(erros, [])

    def test_mesma_palavra_fora_do_codigo_reprova(self):
        """A isenção é só do código: a palavra sem acento na prosa continua reprovando."""
        erros = conferir.conferir_html(self._html(
            "O tipo de registro padrao é lido pelo cálculo do preço."))
        self.assertTrue(any("sem acento" in e for e in erros), erros)

    def test_revisao_que_nao_roda_reprova(self):
        """Se o detector quebra, a trava falha em voz alta: nunca passa calada."""
        falso = self.pasta / "revisao-quebrada"
        (falso / "scripts").mkdir(parents=True)
        (falso / "scripts" / "revisar_textos.py").write_text(
            "import sys\nprint('isto nao e json')\nsys.exit(2)\n", encoding="utf-8")
        original = conferir.REVISAO
        conferir.REVISAO = falso
        self.addCleanup(setattr, conferir, "REVISAO", original)
        erros = conferir.conferir_html(self._html("Texto qualquer."))
        self.assertTrue(any("revisão de texto não rodou" in e for e in erros), erros)

    def test_revisao_ausente_reprova(self):
        original = conferir.REVISAO
        conferir.REVISAO = self.pasta / "nao-existe"
        self.addCleanup(setattr, conferir, "REVISAO", original)
        erros = conferir.conferir_html(self._html("Texto qualquer."))
        self.assertTrue(any("revisão de texto não foi encontrada" in e for e in erros), erros)


class TestInventarioCompacto(unittest.TestCase):
    """Inventário de pacote grande: o nome técnico ganha a coluna larga e a descrição quebra entre palavras."""

    def setUp(self):
        import gerar_relatorio
        self.g = gerar_relatorio

    def test_inventario_usa_a_tabela_compacta(self):
        item = {"nome": "PrcDsgnEngineSetting__mdt.PrcDsgnAssignCatalogOrder__c", "tipo": "CustomField",
                "descricao": "Campo `Atribuir catálogo no pedido?`", "situacao": "novo"}
        tabela = [b for b in self.g.blocos_de([{"inventario": {"itens": [item]}}], AQUI) if b.tabela][0].tabela
        self.assertEqual(tabela["cls"], "grade inv")
        larguras = [int(w) for w in re.findall(r"width:(\d+)%", tabela["colgroup"])]
        self.assertEqual(larguras, [48, 16, 26, 10])
        self.assertEqual(larguras[0], max(larguras), "o nome técnico precisa da coluna mais larga")

    def test_descricao_do_inventario_nao_quebra_no_meio_da_palavra(self):
        css = self.g.CSS.replace(" ", "")
        self.assertIn("table.invtd:nth-child(3)code{word-break:normal", css)


if __name__ == "__main__":
    unittest.main()
