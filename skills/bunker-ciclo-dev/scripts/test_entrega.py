#!/usr/bin/env python3
"""Roda os testes do pacote de entrega (entrega/) a partir daqui, um subprocesso por pasta.

As pastas do pacote têm módulos com o mesmo nome (cada uma tem o seu preparar_maquina.py),
então cada uma roda no próprio processo. Assim o `unittest discover` desta pasta, que é o
que o CI roda, cobre a skill inteira.

Rodar: python3 -m unittest test_entrega -v (nesta pasta).
"""
import os
import subprocess
import sys
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
ENTREGA = os.path.normpath(os.path.join(AQUI, '..', 'entrega'))
PASTAS = ['scripts', 'retrato/scripts', 'paisagem/scripts', 'motor']


def _tem_pillow():
    try:
        import PIL  # noqa: F401
        return True
    except ImportError:
        return False


@unittest.skipUnless(_tem_pillow(), 'o pacote de entrega precisa do Pillow (python3 -m pip install Pillow)')
class TestPacoteDeEntrega(unittest.TestCase):
    def _rodar(self, pasta):
        r = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-p', 'test_*.py'],
                           cwd=os.path.join(ENTREGA, pasta), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, f'testes de entrega/{pasta} falharam:\n{r.stderr[-4000:]}')


for _p in PASTAS:
    setattr(TestPacoteDeEntrega, 'test_' + _p.replace('/', '_'),
            lambda self, p=_p: self._rodar(p))
