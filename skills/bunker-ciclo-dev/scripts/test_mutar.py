#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mutar.py: um defeito por vez numa copia do projeto, conta quem o teste nao pegou."""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import mutar  # noqa: E402

CODIGO = "def dobro(x):\n    return x * 2\n\ndef positivo(x):\n    return x > 0\n"
TESTE = ("import unittest, alvo\n"
         "class T(unittest.TestCase):\n"
         "    def test_dobro(self):\n"
         "        self.assertEqual(alvo.dobro(3), 6)\n")
PY = sys.executable


def escrever(caminho, texto):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w") as f:
        f.write(texto)


class MutarTest(unittest.TestCase):

    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.arquivo = os.path.join(self.pasta, "alvo.py")
        escrever(self.arquivo, CODIGO)
        escrever(os.path.join(self.pasta, "test_alvo.py"), TESTE)

    def rodar(self, mutantes, **k):
        return mutar.rodar(self.arquivo, mutantes, f"{PY} -m unittest test_alvo", **k)

    def test_mutante_que_o_teste_pega_morre(self):
        r = self.rodar([["x * 2", "x * 3"]])
        self.assertEqual((r["mortos"], r["vivos"]), (1, 0))

    def test_mutante_sem_teste_sobrevive_e_e_nomeado(self):
        r = self.rodar([["x > 0", "x >= 0"]])
        self.assertEqual(r["vivos"], 1)
        self.assertEqual(r["sobreviventes"], [["x > 0", "x >= 0"]])

    def test_original_nunca_e_alterado(self):
        self.rodar([["x * 2", "x * 3"], ["x > 0", "x >= 0"]])
        with open(self.arquivo) as f:
            self.assertEqual(f.read(), CODIGO)

    def test_trecho_que_nao_existe_para_com_o_nome_dele(self):
        with self.assertRaises(ValueError) as e:
            self.rodar([["x / 2", "x * 2"]])
        self.assertIn("x / 2", str(e.exception))

    def test_original_vermelho_para_antes_de_mutar(self):
        escrever(self.arquivo, CODIGO.replace("x * 2", "x * 5"))
        with self.assertRaises(mutar.OriginalVermelho):
            self.rodar([["x * 5", "x * 3"]])

    def test_projeto_com_subpastas(self):
        raiz = tempfile.mkdtemp()
        arq = os.path.join(raiz, "src", "pkg", "alvo.py")
        escrever(arq, CODIGO)
        escrever(os.path.join(raiz, "src", "pkg", "__init__.py"), "")
        escrever(os.path.join(raiz, "tests", "test_alvo.py"),
                 TESTE.replace("import unittest, alvo", "import unittest\nfrom pkg import alvo"))
        r = mutar.rodar(arq, [["x * 2", "x * 3"]],
                        f"PYTHONPATH=src {PY} -m unittest discover -s tests", raiz=raiz)
        self.assertEqual(r["mortos"], 1)

    def test_bytecode_em_cache_nao_esconde_o_mutante(self):
        """O Python guarda o .pyc pela data e pelo tamanho do .py. Mutante do mesmo tamanho,
        gravado no mesmo segundo da rodada do original, reaproveitava o .pyc do original e
        saía vivo sem ninguém ter testado ele."""
        sem_trava = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
        with mock.patch.dict(os.environ, sem_trava, clear=True):
            r = self.rodar([["x * 2", "x * 3"]])
        self.assertEqual((r["mortos"], r["vivos"]), (1, 0),
                         "o mutante x * 3 muda o dobro de 3 e o teste tem que pegar")

    def test_mutante_que_trava_morre_por_tempo(self):
        r = self.rodar([["return x * 2", "while True: pass"]], tempo=3)
        self.assertEqual(r["mortos"], 1)
        self.assertEqual(r["por_tempo"], 1)

    def test_trecho_repetido_pede_mais_contexto(self):
        escrever(self.arquivo, CODIGO + "\ndef triplo(x):\n    return x * 2 + x\n")
        with self.assertRaises(ValueError) as e:
            self.rodar([["x * 2", "x * 3"]])
        self.assertIn("2 vezes", str(e.exception))

    def test_lista_vazia_nao_e_ataque(self):
        with self.assertRaises(ValueError):
            self.rodar([])

    def test_comando_apontando_para_o_original_e_recusado(self):
        with self.assertRaises(ValueError) as e:
            mutar.rodar(self.arquivo, [["x * 2", "x * 3"]],
                        f"PYTHONPATH={self.pasta} {PY} -m unittest test_alvo")
        self.assertIn("caminho", str(e.exception))


if __name__ == "__main__":
    unittest.main()
