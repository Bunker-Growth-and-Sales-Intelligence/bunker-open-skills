#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Placar de prova do ciclo de desenvolvimento.

Le o diario de prova (prova.json) de uma mudanca e diz, portao por portao, se
ha evidencia para chamar de pronto. Nao roda teste nenhum: confere o que foi
registrado. Quem registra e o agente, na hora em que roda cada comando, com a
saida real. O formato esta em references/prova.md.

Uso:
    python3 placar.py prova.json          # placar legivel, sai 1 se faltar prova
    python3 placar.py prova.json --json   # o mesmo em JSON
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone

TIPOS = ("defeito", "funcionalidade", "configuracao", "limpeza")
AMBIENTES = ("sandbox", "preprod", "homologacao", "stage", "desenvolvimento",
             "local", "copia", "scratch")
PISO_COBERTURA = 75
ORDEM = ("ambiente", "linha_de_base", "vermelho", "verde", "ataque", "limpeza",
         "suite_inteira", "revisao", "documentacao")
NSA = re.compile(r"^nao_se_aplica\s*:\s*(\S.*)$", re.S)


class Formato(Exception):
    """Prova fora do formato: o portao reprova com o motivo, sem traceback."""


def _nsa(valor):
    """True: 'nao_se_aplica: motivo'. False: parece nao_se_aplica mas sem motivo. None: nao e."""
    if not isinstance(valor, str) or not valor.startswith("nao_se_aplica"):
        return None
    return bool(NSA.match(valor))


def _int(valor, onde):
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise Formato(f"{onde} tem que ser numero inteiro, veio {valor!r}")
    return valor


def _lista_de_textos(valor, onde):
    if not isinstance(valor, list) or not all(isinstance(x, str) for x in valor):
        raise Formato(f"{onde} tem que ser lista de textos, veio {valor!r}")
    return valor


def _dict(valor, onde):
    if not isinstance(valor, dict):
        raise Formato(f"{onde} tem que ser objeto, veio {valor!r}")
    return valor


def _data(texto, onde):
    try:
        d = datetime.fromisoformat(str(texto).replace("Z", "+00:00"))
    except ValueError:
        raise Formato(f"{onde} fora do formato ISO: {texto!r}")
    if d.tzinfo is not None:
        d = d.astimezone(timezone.utc).replace(tzinfo=None)
    return d


def _rodada(r, nome):
    """Linha de base e suite inteira: os mesmos quatro campos."""
    r = _dict(r, nome)
    m = [f"{nome} sem '{c}'" for c in ("comando", "total", "falhas", "quando") if c not in r]
    if m:
        return m
    _int(r["total"], f"{nome}.total")
    _lista_de_textos(r["falhas"], f"{nome}.falhas")
    _data(r["quando"], f"{nome}.quando")
    return []


def _testes(lista, onde, exige_motivo=False):
    if not isinstance(lista, list) or not lista:
        raise Formato(f"{onde} tem que ser lista com ao menos um teste")
    m = []
    for v in lista:
        v = _dict(v, onde)
        nome = v.get("teste")
        if not isinstance(nome, str) or not nome.strip():
            m.append(f"{onde}: teste sem nome")
            continue
        if not v.get("saida"):
            m.append(f"{nome}: sem a saida copiada do terminal")
        if exige_motivo and v.get("motivo_certo") is not True:
            m.append(f"{nome}: falhou pelo motivo errado (compilacao, ambiente) ou nao foi conferido")
    return m


def _ambiente(prova, _, dispensado=False):
    m = []
    amb = str(prova.get("ambiente", "")).strip().lower()
    if amb not in AMBIENTES and not dispensado:
        m.append(f"ambiente '{prova.get('ambiente', '')}' nao permitido; use {', '.join(AMBIENTES)}")
    if prova.get("tipo") not in TIPOS:
        m.append(f"tipo '{prova.get('tipo')}' desconhecido; use {', '.join(TIPOS)}")
    return m


def _linha_de_base(prova, _):
    lb = prova["portoes"].get("linha_de_base")
    if not lb:
        return ["suite inteira nao rodou antes de mexer: sem ela nao se sabe o que ja estava quebrado"]
    return _rodada(lb, "linha_de_base")


def _vermelho(prova, _):
    if prova.get("tipo") == "limpeza":
        car = prova["portoes"].get("caracterizacao")
        if not car:
            return ["limpeza sem teste de caracterizacao: fixar o comportamento de hoje antes de mexer"]
        return _testes(car, "caracterizacao")
    vs = prova["portoes"].get("vermelho")
    if not vs:
        return ["nenhum teste foi visto falhando no codigo de hoje: teste que nunca falhou nao prova nada"]
    return _testes(vs, "vermelho", exige_motivo=True)


def _verde(prova, _):
    if prova.get("tipo") == "limpeza":
        return []
    verdes = prova["portoes"].get("verde")
    if not verdes:
        return ["nenhum teste registrado passando depois da mudanca"]
    m = _testes(verdes, "verde")
    nomes_verdes = {v.get("teste") for v in verdes if v.get("saida") and v.get("teste")}
    for v in prova["portoes"].get("vermelho") or []:
        if isinstance(v, dict) and v.get("teste") and v["teste"] not in nomes_verdes:
            m.append(f"{v['teste']}: ficou vermelho e nao aparece verde")
    return m


def _ataque(prova, _):
    if prova.get("tipo") == "limpeza":
        return []
    at = prova["portoes"].get("ataque")
    if not at:
        return ["o teste nao foi atacado: desfazer a mudanca e/ou mutar o codigo"]
    at = _dict(at, "ataque")
    m = []
    if prova.get("tipo") in ("defeito", "configuracao") and at.get("desfeito_fica_vermelho") is not True:
        m.append(f"{prova.get('tipo')}: desfazer a mudanca tem que deixar o teste ou o cenario vermelho de novo")
    mut = at.get("mutantes")
    if mut is None:
        if prova.get("tipo") == "funcionalidade":
            m.append("funcionalidade sem mutantes: desfazer nao basta, mutar condicoes e limites")
        return m
    mut = _dict(mut, "ataque.mutantes")
    mortos = _int(mut.get("mortos", 0), "ataque.mutantes.mortos")
    vivos = _int(mut.get("vivos", 0), "ataque.mutantes.vivos")
    explicados = [e for e in _lista_de_textos(mut.get("vivos_explicados", []),
                                              "ataque.mutantes.vivos_explicados") if e.strip()]
    if mortos < 1:
        m.append("nenhum mutante morto: ataque sem efeito")
    if vivos > len(explicados):
        m.append(f"{vivos - len(explicados)} mutante(s) vivo(s) sem explicacao: falta teste")
    return m


def _limpeza(prova, _):
    lp = prova["portoes"].get("limpeza")
    if not lp:
        return ["limpeza nao registrada: rodar o lint antes e depois, mesmo que nada mude"]
    lp = _dict(lp, "limpeza")
    if "lint_antes" not in lp or "lint_depois" not in lp:
        return ["limpeza sem contagem de lint antes e depois"]
    antes = _int(lp["lint_antes"], "limpeza.lint_antes")
    depois = _int(lp["lint_depois"], "limpeza.lint_depois")
    return [f"lint piorou: {antes} antes, {depois} depois"] if depois > antes else []


def _suite_inteira(prova, _):
    su = prova["portoes"].get("suite_inteira")
    if not su:
        return ["a suite inteira nao rodou depois da mudanca"]
    m = _rodada(su, "suite_inteira")
    if m:
        return m
    lb = prova["portoes"].get("linha_de_base")
    if isinstance(lb, dict) and not _rodada(lb, "linha_de_base"):
        novas = sorted(set(su["falhas"]) - set(lb["falhas"]))
        if novas:
            m.append("falha nova na suite inteira: " + ", ".join(novas))
        if su["total"] < lb["total"]:
            m.append(f"suite encolheu de {lb['total']} para {su['total']} testes: teste apagado ou pulado")
        if _data(su["quando"], "") <= _data(lb["quando"], ""):
            m.append("a suite inteira registrada e anterior a linha de base: rodar de novo depois da mudanca")
    if str(prova.get("pilha", "")).lower() == "salesforce":
        cob = su.get("cobertura")
        if not cob:
            m.append("Salesforce: sem a cobertura por classe tocada")
        else:
            for classe, pct in _dict(cob, "suite_inteira.cobertura").items():
                if _int(pct, f"cobertura de {classe}") < PISO_COBERTURA:
                    m.append(f"Salesforce: {classe} com {pct}% de cobertura, piso {PISO_COBERTURA}%")
        if not su.get("validate_id"):
            m.append("Salesforce: sem o id do 'sf project deploy validate'")
    return m


def _revisao(prova, _):
    rv = prova["portoes"].get("revisao")
    if not rv:
        return ["sem revisao independente do diff"]
    rv = _dict(rv, "revisao")
    m = []
    if not rv.get("quem"):
        m.append("revisao sem dizer quem revisou")
    abertos = rv.get("abertos", [])
    if isinstance(abertos, str):
        abertos = [abertos] if abertos.strip() else []
    elif not isinstance(abertos, list):
        raise Formato(f"revisao.abertos tem que ser lista, veio {abertos!r}")
    if abertos:
        m.append("achado de revisao em aberto: " + "; ".join(str(a) for a in abertos))
    return m


def _documentacao(prova, raiz):
    dc = prova["portoes"].get("documentacao")
    if not dc:
        return ["documentacao nao registrada"]
    dc = _dict(dc, "documentacao")
    m = []
    if not dc.get("issue"):
        m.append("sem a issue (ou o assunto) onde o diario da mudanca mora")
    if not dc.get("commits"):
        m.append("sem os commits da mudanca")
    pac = dc.get("pacote_entrega")
    nsa = _nsa(pac)
    if nsa is False:
        m.append("pacote de entrega 'nao_se_aplica' sem o motivo (formato: 'nao_se_aplica: motivo')")
    elif nsa is None:
        if not pac:
            m.append("pacote de entrega nao registrado: os dois PDFs ou 'nao_se_aplica: motivo'")
        else:
            caminhos = pac if isinstance(pac, list) else [pac]
            if not all(isinstance(c, str) for c in caminhos):
                raise Formato(f"pacote_entrega tem que ser caminho ou lista de caminhos, veio {pac!r}")
            pdfs = {os.path.realpath(os.path.join(raiz, c)) for c in caminhos}
            for c in sorted(pdfs):
                if not c.lower().endswith(".pdf") or not os.path.isfile(c):
                    m.append(f"pacote de entrega: {c} nao e um PDF que existe")
            if len(pdfs) < 2:
                m.append("pacote de entrega sao dois PDFs, retrato e paisagem")
    return m


REGRAS = {
    "ambiente": _ambiente, "linha_de_base": _linha_de_base, "vermelho": _vermelho,
    "verde": _verde, "ataque": _ataque, "limpeza": _limpeza,
    "suite_inteira": _suite_inteira, "revisao": _revisao, "documentacao": _documentacao,
}


def _chave(nome, prova):
    if nome == "vermelho" and prova.get("tipo") == "limpeza":
        return "caracterizacao"
    return nome


def _dispensas(prova):
    """Devolve ({portao: texto}, [problemas]). So vale dispensa com as palavras do dono e a data."""
    validas, problemas = {}, []
    lista = prova.get("dispensas", [])
    if not isinstance(lista, list):
        return {}, ["dispensas tem que ser lista"]
    for d in lista:
        if not isinstance(d, dict):
            problemas.append(f"dispensa fora do formato: {d!r}")
            continue
        portao, palavras = d.get("portao"), d.get("palavras")
        if portao not in ORDEM:
            problemas.append(f"dispensa de portao que nao existe: {portao!r}; use {', '.join(ORDEM)}")
            continue
        if not isinstance(palavras, str) or not palavras.strip():
            problemas.append(f"dispensa de {portao} sem as palavras do dono")
            continue
        try:
            _data(d.get("quando"), f"dispensa de {portao}")
        except Formato as e:
            problemas.append(str(e))
            continue
        validas[portao] = f"dispensado pelo dono em {d['quando']}: \"{palavras.strip()}\""
    return validas, problemas


def _um_portao(nome, prova, raiz, dispensa=None):
    if dispensa:
        if nome == "ambiente":
            return _ambiente(prova, raiz, dispensado=True)
        if prova["portoes"].get(_chave(nome, prova)) in (None, "", [], {}):
            return []
    valor = prova["portoes"].get(nome)
    if isinstance(valor, str) and _nsa(valor) is not None:
        return [f"{nome}: o agente nao pula portao; so o dono dispensa (campo 'dispensas')"]
    try:
        return REGRAS[nome](prova, raiz)
    except Formato as e:
        return [f"formato invalido: {e}"]
    except (TypeError, ValueError, AttributeError, KeyError) as e:
        return [f"formato invalido em {nome}: {e}"]


def avaliar(prova, raiz="."):
    """Devolve {'pronto': bool, 'portoes': [{'nome', 'ok', 'motivos'}]} sem mexer na prova."""
    if not isinstance(prova, dict) or not isinstance(prova.get("portoes"), dict):
        return {"pronto": False, "portoes": [
            {"nome": "formato", "ok": False,
             "motivos": ["a prova tem que ser um objeto com 'portoes' como objeto"]}]}
    prova = dict(prova)
    prova["portoes"] = dict(prova["portoes"])
    validas, problemas = _dispensas(prova)
    portoes = []
    for nome in ORDEM:
        motivos = _um_portao(nome, prova, raiz, validas.get(nome))
        ok = not motivos
        if ok and nome in validas:
            motivos = [validas[nome]]
        portoes.append({"nome": nome, "ok": ok, "motivos": motivos})
    portoes.append({"nome": "dispensas", "ok": not problemas, "motivos": problemas})
    return {"pronto": all(p["ok"] for p in portoes), "portoes": portoes}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("prova")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        with open(a.prova, encoding="utf-8") as f:
            prova = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        prova = None
        print(f"nao consegui ler {a.prova}: {e}", file=sys.stderr)
    r = avaliar(prova, raiz=os.path.dirname(os.path.abspath(a.prova)))
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        alvo = prova.get("alvo", "(sem alvo)") if isinstance(prova, dict) else "(prova ilegivel)"
        print(f"Placar de prova: {alvo}")
        for p in r["portoes"]:
            print(f"  {'ok ' if p['ok'] else 'FALTA'}  {p['nome']}")
            for mot in p["motivos"]:
                print(f"         - {mot}")
        print("PRONTO" if r["pronto"] else "NAO ESTA PRONTO")
    sys.exit(0 if r["pronto"] else 1)


if __name__ == "__main__":
    main()
