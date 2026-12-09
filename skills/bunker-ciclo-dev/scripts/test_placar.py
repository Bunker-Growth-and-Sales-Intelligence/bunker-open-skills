#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O placar de prova so diz "pronto" quando cada portao tem evidencia.

Rodar:  python3 -m unittest skills/bunker-ciclo-dev/scripts/test_placar.py
"""
import copy
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import placar  # noqa: E402


def prova_completa():
    """Uma entrega de funcionalidade que passou por todos os portoes."""
    return {
        "alvo": "Pedido com quilo decimal entra pelo EDI",
        "tipo": "funcionalidade",
        "repo": "pedidos-salesforce",
        "branch": "feat/edi-quilo-decimal",
        "ambiente": "preprod",
        "portoes": {
            "linha_de_base": {
                "comando": "sf apex run test --test-level RunLocalTests",
                "total": 120,
                "falhas": ["LegadoTest.quebraAntiga"],
                "quando": "2026-12-08T10:00:00",
            },
            "vermelho": [{
                "teste": "EdiPedidoTest.aceitaQuiloDecimal",
                "comando": "sf apex run test --tests EdiPedidoTest",
                "saida": "Expected: 1.5, Actual: 1 -- quilo decimal virou inteiro",
                "motivo_certo": True,
            }],
            "verde": [{
                "teste": "EdiPedidoTest.aceitaQuiloDecimal",
                "comando": "sf apex run test --tests EdiPedidoTest",
                "saida": "Pass",
            }],
            "ataque": {
                "desfeito_fica_vermelho": True,
                "mutantes": {"mortos": 9, "vivos": 1,
                             "vivos_explicados": ["log de depuracao, sem efeito"]},
            },
            "limpeza": {"lint_antes": 14, "lint_depois": 3,
                        "itens": ["metodo morto removido", "numero magico virou constante"]},
            "suite_inteira": {
                "comando": "sf apex run test --test-level RunLocalTests",
                "total": 121,
                "falhas": ["LegadoTest.quebraAntiga"],
                "quando": "2026-12-08T11:30:00",
            },
            "revisao": {"quem": "subagente sem o meu raciocinio", "achados": 2, "abertos": []},
            "documentacao": {
                "issue": "https://github.com/org/repo/issues/1833",
                "commits": ["feat(edi): aceita quilo decimal"],
                "pacote_entrega": "nao_se_aplica: entrega interna, sem cliente",
            },
        },
    }


class PlacarTest(unittest.TestCase):

    def avaliar(self, prova):
        return placar.avaliar(prova, raiz=os.getcwd())

    def portao(self, resultado, nome):
        return next(p for p in resultado["portoes"] if p["nome"] == nome)

    def test_prova_completa_esta_pronta(self):
        r = self.avaliar(prova_completa())
        self.assertTrue(r["pronto"], f"prova completa deveria fechar: {r}")

    def test_sem_vermelho_funcionalidade_nao_fecha(self):
        p = prova_completa()
        del p["portoes"]["vermelho"]
        r = self.avaliar(p)
        self.assertFalse(r["pronto"], "teste que nunca falhou nao prova nada")
        self.assertFalse(self.portao(r, "vermelho")["ok"])

    def test_vermelho_pelo_motivo_errado_nao_vale(self):
        p = prova_completa()
        p["portoes"]["vermelho"][0]["motivo_certo"] = False
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "vermelho")["ok"],
                         "falha de compilacao ou de ambiente nao e o vermelho do comportamento")

    def test_vermelho_sem_saida_copiada_nao_vale(self):
        p = prova_completa()
        p["portoes"]["vermelho"][0]["saida"] = ""
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "vermelho")["ok"],
                         "sem a saida real do terminal o vermelho e so palavra")

    def test_sem_linha_de_base_nao_fecha(self):
        p = prova_completa()
        del p["portoes"]["linha_de_base"]
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "linha_de_base")["ok"])

    def test_documentacao_sem_commits_nao_fecha(self):
        p = prova_completa()
        p["portoes"]["documentacao"]["commits"] = []
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "documentacao")["ok"])

    def test_teste_vermelho_precisa_ficar_verde(self):
        p = prova_completa()
        p["portoes"]["verde"][0]["teste"] = "OutroTest.qualquer"
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "verde")["ok"],
                         "todo teste que ficou vermelho tem que aparecer verde")

    def test_falha_nova_na_suite_inteira_nao_fecha(self):
        p = prova_completa()
        p["portoes"]["suite_inteira"]["falhas"].append("FreteTest.calcula")
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "suite_inteira")["ok"])
        self.assertIn("FreteTest.calcula", " ".join(self.portao(r, "suite_inteira")["motivos"]))

    def test_falha_antiga_ja_na_linha_de_base_nao_e_culpa_da_mudanca(self):
        r = self.avaliar(prova_completa())
        self.assertTrue(self.portao(r, "suite_inteira")["ok"])

    def test_teste_sumido_nao_fecha(self):
        p = prova_completa()
        p["portoes"]["suite_inteira"]["total"] = 100
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "suite_inteira")["ok"],
                         "suite menor que a linha de base: alguem apagou teste")

    def test_suite_inteira_antes_da_linha_de_base_nao_vale(self):
        p = prova_completa()
        p["portoes"]["suite_inteira"]["quando"] = "2026-12-08T09:00:00"
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "suite_inteira")["ok"])

    def test_defeito_exige_desfazer_e_ver_vermelho(self):
        p = prova_completa()
        p["tipo"] = "defeito"
        p["portoes"]["ataque"]["desfeito_fica_vermelho"] = False
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "ataque")["ok"])

    def test_mutante_vivo_sem_explicacao_nao_fecha(self):
        p = prova_completa()
        p["portoes"]["ataque"]["mutantes"]["vivos"] = 3
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "ataque")["ok"])

    def test_limpeza_que_piora_o_lint_nao_fecha(self):
        p = prova_completa()
        p["portoes"]["limpeza"]["lint_depois"] = 20
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "limpeza")["ok"])

    def test_revisao_com_achado_aberto_nao_fecha(self):
        p = prova_completa()
        p["portoes"]["revisao"]["abertos"] = ["condicao de corrida no lote"]
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "revisao")["ok"])

    def test_documentacao_sem_issue_nao_fecha(self):
        p = prova_completa()
        del p["portoes"]["documentacao"]["issue"]
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "documentacao")["ok"])

    def test_pacote_de_entrega_precisa_existir_ou_ter_motivo(self):
        p = prova_completa()
        p["portoes"]["documentacao"]["pacote_entrega"] = "/caminho/que/nao/existe.pdf"
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "documentacao")["ok"])

    def test_nao_se_aplica_sem_motivo_nao_vale(self):
        p = prova_completa()
        p["portoes"]["documentacao"]["pacote_entrega"] = "nao_se_aplica"
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "documentacao")["ok"])

    def test_limpeza_pura_dispensa_vermelho_mas_nao_a_suite(self):
        p = prova_completa()
        p["tipo"] = "limpeza"
        del p["portoes"]["vermelho"]
        del p["portoes"]["verde"]
        p["portoes"]["caracterizacao"] = [{"teste": "EdiTest.hoje", "saida": "Pass"}]
        r = self.avaliar(p)
        self.assertTrue(r["pronto"], f"limpeza com suite verde e a mesma: {r}")
        del p["portoes"]["suite_inteira"]
        self.assertFalse(self.avaliar(p)["pronto"])

    def test_producao_nunca_e_ambiente_de_trabalho(self):
        p = prova_completa()
        p["ambiente"] = "producao"
        r = self.avaliar(p)
        self.assertFalse(r["pronto"], "trabalho se faz em sandbox, preprod ou local")

    def test_tipo_desconhecido_nao_fecha(self):
        p = prova_completa()
        p["tipo"] = "melhoria"
        self.assertFalse(self.avaliar(p)["pronto"])

    # --- achados da revisao independente de 08/12/2026 ---

    def test_suite_inteira_so_com_data_nao_fecha(self):
        p = prova_completa()
        p["portoes"]["suite_inteira"] = {"quando": "2026-12-09T10:00:00"}
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "suite_inteira")["ok"],
                         "sem falhas e total nao ha como ver falha nova nem teste sumido")

    def test_ataque_com_zero_mutantes_mortos_nao_vale(self):
        p = prova_completa()
        p["portoes"]["ataque"] = {"mutantes": {"mortos": 0, "vivos": 0}}
        self.assertFalse(self.portao(self.avaliar(p), "ataque")["ok"])

    def test_explicacao_vazia_de_mutante_vivo_nao_vale(self):
        p = prova_completa()
        p["portoes"]["ataque"]["mutantes"]["vivos_explicados"] = [""]
        self.assertFalse(self.portao(self.avaliar(p), "ataque")["ok"])

    def test_funcionalidade_exige_mutantes_nao_so_desfazer(self):
        p = prova_completa()
        p["portoes"]["ataque"] = {"desfeito_fica_vermelho": True}
        self.assertFalse(self.portao(self.avaliar(p), "ataque")["ok"])

    def test_defeito_com_desfazer_sem_mutantes_fecha(self):
        p = prova_completa()
        p["tipo"] = "defeito"
        p["portoes"]["ataque"] = {"desfeito_fica_vermelho": True}
        self.assertTrue(self.portao(self.avaliar(p), "ataque")["ok"])

    def test_limpeza_sem_teste_de_caracterizacao_nao_fecha(self):
        p = prova_completa()
        p["tipo"] = "limpeza"
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "vermelho")["ok"],
                         "limpeza fixa o comportamento de hoje antes de mexer")
        p["portoes"]["caracterizacao"] = [{"teste": "EdiTest.hoje", "saida": "Pass"}]
        self.assertTrue(self.avaliar(p)["pronto"])

    def test_portao_obrigatorio_nao_aceita_nao_se_aplica(self):
        p = prova_completa()
        p["portoes"]["revisao"] = "nao_se_aplica: pressa"
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "revisao")["ok"])

    def test_pacote_e_dois_pdfs_que_existem(self):
        pasta = tempfile.mkdtemp()
        for n in ("RTE-1-retrato.pdf", "RTE-1-paisagem.pdf"):
            open(os.path.join(pasta, n), "w").close()
        p = prova_completa()
        p["portoes"]["documentacao"]["pacote_entrega"] = [
            os.path.join(pasta, "RTE-1-retrato.pdf"), os.path.join(pasta, "RTE-1-paisagem.pdf")]
        self.assertTrue(self.portao(self.avaliar(p), "documentacao")["ok"])
        p["portoes"]["documentacao"]["pacote_entrega"] = os.path.join(pasta, "RTE-1-retrato.pdf")
        self.assertFalse(self.portao(self.avaliar(p), "documentacao")["ok"], "um PDF so nao e o pacote")
        p["portoes"]["documentacao"]["pacote_entrega"] = [pasta, pasta]
        self.assertFalse(self.portao(self.avaliar(p), "documentacao")["ok"], "pasta nao e PDF")

    def test_ambiente_so_da_lista_permitida(self):
        for amb in ("produção do cliente", "prod-cliente", "qualquer"):
            p = prova_completa()
            p["ambiente"] = amb
            self.assertFalse(self.avaliar(p)["pronto"], amb)
        for amb in ("sandbox", "preprod", "local", "copia", "Sandbox"):
            p = prova_completa()
            p["ambiente"] = amb
            self.assertTrue(self.portao(self.avaliar(p), "ambiente")["ok"], amb)

    def test_entrada_malformada_recusa_sem_quebrar(self):
        casos = [
            ("linha_de_base", "quando", "2026-12-08T10:00:00Z"),
            ("suite_inteira", "total", "121"),
            ("limpeza", "lint_antes", "14"),
            ("revisao", "abertos", [1]),
            ("revisao", "abertos", "achado X"),
            ("ataque", "mutantes", {"mortos": 1, "vivos": "um"}),
        ]
        for portao, campo, valor in casos:
            p = prova_completa()
            p["portoes"][portao][campo] = valor
            r = self.avaliar(p)
            self.assertIn("pronto", r, f"{portao}.{campo}={valor!r} quebrou")
        for ruim in (None, [], {"portoes": 5}, {"portoes": [1]}):
            self.assertFalse(self.avaliar(ruim)["pronto"], repr(ruim))

    def test_revisao_com_abertos_em_texto_nao_fecha(self):
        p = prova_completa()
        p["portoes"]["revisao"]["abertos"] = "achado X"
        self.assertFalse(self.portao(self.avaliar(p), "revisao")["ok"])

    def test_nao_se_aplicavel_nao_e_nao_se_aplica(self):
        p = prova_completa()
        p["portoes"]["documentacao"]["pacote_entrega"] = "nao_se_aplicavel"
        self.assertFalse(self.portao(self.avaliar(p), "documentacao")["ok"])

    def test_teste_sem_nome_nao_casa(self):
        p = prova_completa()
        del p["portoes"]["vermelho"][0]["teste"]
        del p["portoes"]["verde"][0]["teste"]
        self.assertFalse(self.avaliar(p)["pronto"])

    def test_salesforce_exige_cobertura_e_validate(self):
        p = prova_completa()
        p["pilha"] = "salesforce"
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "suite_inteira")["ok"])
        p["portoes"]["suite_inteira"]["cobertura"] = {"EdiPedido": 91, "EdiLote": 70}
        p["portoes"]["suite_inteira"]["validate_id"] = "0Af000000000001"
        r = self.avaliar(p)
        self.assertFalse(self.portao(r, "suite_inteira")["ok"], "70% abaixo do piso de 75%")
        p["portoes"]["suite_inteira"]["cobertura"]["EdiLote"] = 80
        self.assertTrue(self.portao(self.avaliar(p), "suite_inteira")["ok"])

    # --- mutantes que sobreviveram ao primeiro ataque ---

    def test_caracterizacao_sem_saida_nao_vale(self):
        p = prova_completa()
        p["tipo"] = "limpeza"
        p["portoes"]["caracterizacao"] = [{"teste": "EdiTest.hoje", "saida": ""}]
        self.assertFalse(self.portao(self.avaliar(p), "vermelho")["ok"])

    def test_salesforce_sem_validate_nao_fecha(self):
        p = prova_completa()
        p["pilha"] = "salesforce"
        p["portoes"]["suite_inteira"]["cobertura"] = {"EdiPedido": 91}
        self.assertFalse(self.portao(self.avaliar(p), "suite_inteira")["ok"])

    def test_dois_arquivos_que_nao_sao_pdf_nao_sao_pacote(self):
        pasta = tempfile.mkdtemp()
        for n in ("a.txt", "b.txt"):
            open(os.path.join(pasta, n), "w").close()
        p = prova_completa()
        p["portoes"]["documentacao"]["pacote_entrega"] = [
            os.path.join(pasta, "a.txt"), os.path.join(pasta, "b.txt")]
        self.assertFalse(self.portao(self.avaliar(p), "documentacao")["ok"])
        p["portoes"]["documentacao"]["pacote_entrega"] = [
            os.path.join(pasta, "x.pdf"), os.path.join(pasta, "y.pdf")]
        self.assertFalse(self.portao(self.avaliar(p), "documentacao")["ok"], "PDF que nao existe")

    # --- vale para tudo; so o dono abre mao de um portao (08/12/2026) ---

    def dispensa(self, portao, palavras="pode pular a revisao dessa", quando="2026-12-08T15:00:00"):
        return {"portao": portao, "palavras": palavras, "quando": quando}

    def test_dono_dispensa_portao_com_as_palavras_dele(self):
        p = prova_completa()
        del p["portoes"]["revisao"]
        p["dispensas"] = [self.dispensa("revisao")]
        r = self.avaliar(p)
        self.assertTrue(r["pronto"], r)
        self.assertIn("pode pular a revisao dessa", " ".join(self.portao(r, "revisao")["motivos"]),
                      "o placar mostra as palavras de quem dispensou")

    def test_dispensa_sem_palavras_ou_sem_data_nao_vale(self):
        for d in (self.dispensa("revisao", palavras=""), self.dispensa("revisao", quando="ontem"),
                  {"portao": "revisao"}):
            p = prova_completa()
            del p["portoes"]["revisao"]
            p["dispensas"] = [d]
            self.assertFalse(self.portao(self.avaliar(p), "revisao")["ok"], d)

    def test_dispensa_de_portao_que_nao_existe_nao_fecha(self):
        p = prova_completa()
        p["dispensas"] = [self.dispensa("teste_de_carga")]
        self.assertFalse(self.avaliar(p)["pronto"], "dispensa com nome errado tem que aparecer")

    def test_agente_nao_pula_limpeza_por_conta_propria(self):
        p = prova_completa()
        p["portoes"]["limpeza"] = "nao_se_aplica: repo sem lint"
        r = self.portao(self.avaliar(p), "limpeza")
        self.assertFalse(r["ok"], "sem lint conta-se pelo catalogo; pular so com a palavra do dono")
        self.assertIn("so o dono dispensa", " ".join(r["motivos"]),
                      "o agente precisa ler por que nao pode pular")

    def test_dono_dispensa_ambiente_de_producao(self):
        p = prova_completa()
        p["ambiente"] = "producao"
        self.assertFalse(self.avaliar(p)["pronto"])
        p["dispensas"] = [self.dispensa("ambiente", palavras="Forecasting so existe na producao, pode")]
        self.assertTrue(self.portao(self.avaliar(p), "ambiente")["ok"])
        p["tipo"] = "melhoria"
        self.assertFalse(self.portao(self.avaliar(p), "ambiente")["ok"],
                         "dispensa de ambiente nao libera tipo errado")

    def test_dispensa_e_portao_ao_mesmo_tempo_vale_a_prova(self):
        p = prova_completa()
        p["dispensas"] = [self.dispensa("revisao")]
        p["portoes"]["revisao"]["abertos"] = ["achado serio"]
        self.assertFalse(self.portao(self.avaliar(p), "revisao")["ok"],
                         "dispensa nao apaga achado registrado")

    def test_configuracao_sem_codigo_segue_o_ciclo(self):
        p = prova_completa()
        p["tipo"] = "configuracao"
        p["pilha"] = "zoho"
        p["portoes"]["ataque"] = {"desfeito_fica_vermelho": True}
        self.assertTrue(self.avaliar(p)["pronto"])
        p["portoes"]["ataque"] = {"desfeito_fica_vermelho": False}
        self.assertFalse(self.portao(self.avaliar(p), "ataque")["ok"],
                         "configuracao desfeita tem que fazer o cenario voltar a falhar")
        del p["portoes"]["vermelho"]
        self.assertFalse(self.portao(self.avaliar(p), "vermelho")["ok"],
                         "o cenario e visto falhando antes de configurar")

    def test_ambientes_de_stage_e_desenvolvimento(self):
        for amb in ("stage", "desenvolvimento"):
            p = prova_completa()
            p["ambiente"] = amb
            self.assertTrue(self.portao(self.avaliar(p), "ambiente")["ok"], amb)

    def test_resultado_nao_altera_a_prova(self):
        p = prova_completa()
        antes = copy.deepcopy(p)
        self.avaliar(p)
        self.assertEqual(antes, p)


if __name__ == "__main__":
    unittest.main()
