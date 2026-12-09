#!/usr/bin/env python3
"""O cabeçalho do SKILL.md precisa ser YAML válido: sem isso o `npx skills add` e o Claude
pulam a skill sem avisar quem instalou."""
import os
import unittest

SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'SKILL.md')

try:
    import yaml
except ImportError:  # o CI do repositório não instala o PyYAML
    yaml = None


def cabecalho():
    texto = open(SKILL, encoding='utf-8').read()
    assert texto.startswith('---\n'), 'o SKILL.md começa com ---'
    return texto.split('---\n', 2)[1]


class TestCabecalho(unittest.TestCase):
    @unittest.skipIf(yaml is None, 'sem PyYAML')
    def test_cabecalho_e_yaml_com_nome_e_descricao(self):
        dados = yaml.safe_load(cabecalho())
        self.assertEqual(dados.get('name'), 'bunker-ciclo-dev')
        self.assertTrue(dados.get('description'), 'a descrição é o que faz a skill ser chamada')

    def test_valor_que_comeca_com_colchete_vai_entre_aspas(self):
        for linha in cabecalho().splitlines():
            chave, _, valor = linha.partition(':')
            self.assertFalse(valor.strip().startswith('['),
                             f'{chave}: valor começando com [ vira lista no YAML; ponha entre aspas')


if __name__ == '__main__':
    unittest.main()
