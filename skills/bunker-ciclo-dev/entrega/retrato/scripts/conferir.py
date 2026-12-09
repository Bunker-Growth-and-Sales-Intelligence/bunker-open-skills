#!/usr/bin/env python3
"""Travas do relatório técnico de entrega. Sem passar aqui, o PDF não sai.

Uso:
    conferir.py relatorio.json [--repo CAMINHO]       confere o conteúdo
    conferir.py --html relatorio.html                  confere o HTML gerado

Sai com código 1 e a lista de erros quando alguma trava falha.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import REVISAO  # noqa: E402

OBRIGATORIAS = ["como-funciona", "onde-esta", "inventario", "operacao", "validacao"]
TIPOS = {"explicacao", "referencia", "procedimento"}

# (padrão, motivo). Vale para a prosa, com trechos em `código` removidos.
PROIBIDOS = [
    (r"\bescopo\b", "o relatório fala do que foi entregue; escopo, dentro ou fora, não entra"),
    (r"\bpend[eê]nci|\bpendente", "relatório de entrega final não tem pendência"),
    (r"\bbloquei|\bbloqueado", "relatório de entrega final não tem bloqueio"),
    (r"\bprazo\b|\baté o dia\b|\bpróxima fase\b|\bpróximos passos\b", "nenhuma data ou etapa futura"),
    (r"R\$|\bpre[cç]o\b|\bcota[cç][aã]o\b|\bor[cç]amento\b", "preço e cotação ficam no comercial"),
    (r"\bstatus\b|\bpassou\b|\bfalhou\b|\bplacar\b|\bassinatura\b", "sem placar, status ou assinatura"),
    (r"\bestado da entrega\b|\bem constru[cç][aã]o\b|\bquase pronto\b", "o relatório não acompanha andamento"),
    (r"\bmet[aá]fora\b|\bimagine\b|\bcomo se fosse\b|\bfunciona como um\b", "documento técnico, sem metáfora"),
    (r"\bcorrigimos\b|\bajustamos\b|\bretrabalho\b|\btivemos que\b|\bnesta rodada\b", "não conta a história do trabalho"),
    (r"\bprint de tela\b|\bcaptura de tela\b|\bscreenshot\b|\bevid[eê]ncia de tela\b", "relatório não leva evidência de tela"),
    (r"\ba gente\b", "use nós"),
]
SEGREDOS = [
    (r"[\w.+-]+@[\w-]+\.[\w.-]+", "login ou e-mail real; descreva o papel, nunca a pessoa"),
    (r"(?i)\b(senha|password|token|secret|api[_ -]?key)\s*[:=]\s*\S+", "segredo no texto"),
    (r"\b(sk|pk|rk)-[A-Za-z0-9_-]{16,}", "chave de API no texto"),
    (r"\b00D[A-Za-z0-9]{12,15}\b", "ID de org no texto"),
]
PONTUACAO = [("—", "travessão"), ("–", "meia-risca"), ("·", "ponto médio")]
SIGLA = re.compile(r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}[0-9]*\b")


def sem_codigo(t):
    return re.sub(r"`[^`]*`", " ", t)


def sem_codigo_html(txt):
    """O HTML sem o conteúdo de <code> e <pre>: o trecho entre crases e o comando não são prosa."""
    return re.sub(r"<(code|pre)\b[^>]*>.*?</\1>", " ", txt, flags=re.S | re.I)


def textos(blocos, onde, saida, prosa=True):
    """Achata blocos em (onde, texto, é_prosa)."""
    for b in blocos:
        for k, v in b.items():
            if k in ("p", "subtitulo", "nota"):
                saida.append((onde, v, True))
            elif k == "lista":
                saida += [(onde, x, True) for x in v]
            elif k == "passos":
                for x in b.get("pre", []):
                    saida.append((onde, x, True))
                for s in v:
                    saida.append((onde, s.get("faca", ""), True))
                    saida.append((onde, s.get("esperado", ""), True))
                    if s.get("cmd"):
                        saida.append((onde, s["cmd"], False))
            elif k == "cmd":
                saida.append((onde, v, False))
            elif k == "tabela":
                for linha in v.get("linhas", []):
                    saida += [(onde, str(c), True) for c in linha]
            elif k == "construido":
                for x in v:
                    saida += [(onde, x.get("item", ""), True), (onde, x.get("descricao", ""), True)]
            elif k == "inventario":
                for x in v.get("itens", []):
                    saida.append((onde, x.get("descricao", ""), True))
            elif k == "decisoes":
                for x in v:
                    saida += [(onde, x.get(c, ""), True) for c in ("decisao", "motivo", "alternativa")]
            elif k == "figura":
                saida.append((onde, v.get("legenda", ""), True))
    return saida


def secoes(rel):
    def anda(lista, pai):
        for s in lista:
            yield s, pai
            yield from anda(s.get("subsecoes", []), s)
    yield from anda(rel.get("desenvolvimento", []), None)


def conferir_json(rel, base, repo=None):
    erros = []
    meta = rel.get("meta", {})
    for c in ("titulo", "cliente", "caso_ou_projeto", "autor", "data", "versao", "repositorio"):
        if not meta.get(c):
            erros.append(f"meta: falta '{c}'")
    if not rel.get("resumo"):
        erros.append("resumo: obrigatório pela NBR 10719 (NBR 6028)")
    if not rel.get("introducao"):
        erros.append("introdução: obrigatória")
    if not rel.get("consideracoes_finais"):
        erros.append("considerações finais: obrigatórias")
    if not rel.get("referencias"):
        erros.append("referências: obrigatórias pela NBR 10719 (repositório, PRs, caso, documentos de origem)")

    ids = {}
    for s, pai in secoes(rel):
        ids[s.get("id")] = s
        tipo = s.get("tipo")
        nome = f"seção '{s.get('titulo', s.get('id'))}'"
        if tipo not in TIPOS:
            erros.append(f"{nome}: tipo '{tipo}' inválido; use explicacao, referencia ou procedimento")
            continue
        chaves = [k for b in s.get("blocos", []) for k in b]
        if tipo != "procedimento" and ("passos" in chaves or "cmd" in chaves):
            erros.append(f"{nome}: passo a passo e comando só em seção de procedimento (um tipo por seção)")
        if tipo == "procedimento" and s.get("blocos"):
            if "passos" not in chaves and not s.get("subsecoes"):
                erros.append(f"{nome}: seção de procedimento precisa de bloco 'passos'")
            if chaves.count("p") > 1:
                erros.append(f"{nome}: procedimento admite um parágrafo de abertura; a explicação vai para 'Como funciona'")
        for b in s.get("blocos", []):
            if "passos" in b:
                if not b.get("pre"):
                    erros.append(f"{nome}: todo passo a passo começa pelos pré-requisitos ('pre')")
                for i, p in enumerate(b["passos"], 1):
                    if not p.get("faca") or not p.get("esperado"):
                        erros.append(f"{nome}: passo {i} sem 'faca' ou sem 'esperado'")
            if "figura" in b:
                arq = (base / b["figura"].get("svg", "")).resolve()
                if arq.suffix.lower() != ".svg":
                    erros.append(f"{nome}: figura '{arq.name}' não é SVG; só diagrama entra, nunca imagem de tela")
                elif not arq.exists():
                    erros.append(f"{nome}: figura '{arq}' não existe")
                if not b["figura"].get("legenda"):
                    erros.append(f"{nome}: figura sem legenda")
    for obrig in OBRIGATORIAS:
        if obrig not in ids:
            erros.append(f"desenvolvimento: falta a seção obrigatória '{obrig}'")
    if "instalacao" in ids and "rollback" not in ids:
        erros.append("instalação sem rollback: toda entrega instalável leva os três níveis de rollback")
    if "rollback" in ids:
        subs = {x.get("id") for x in ids["rollback"].get("subsecoes", [])}
        for n in ("nivel-1", "nivel-2", "nivel-3"):
            if n not in subs:
                erros.append(f"rollback: falta a subseção '{n}' (desligar, voltar à versão anterior, remover)")

    # o que foi construído x caderno
    construido = [x for b in rel.get("introducao", []) for x in b.get("construido", [])]
    if not construido:
        erros.append("introdução: falta o bloco 'construido' (o que foi construído)")
    itens = {x.get("id") for x in construido}
    caderno = rel.get("caderno", [])
    if not caderno:
        erros.append("apêndice A: o caderno de testes é obrigatório")
    cobertos = set()
    for c in caderno:
        cid = c.get("id", "?")
        for campo in ("id", "objetivo", "pre", "passos", "esperado", "cobre"):
            if not c.get(campo):
                erros.append(f"caso {cid}: falta '{campo}' (formato ISO/IEC/IEEE 29119-3)")
        for f in c.get("cobre", []):
            if f not in itens:
                erros.append(f"caso {cid}: cobre '{f}', que não está em 'construido'")
            cobertos.add(f)
    for f in sorted(itens - cobertos):
        erros.append(f"rastreabilidade: o item '{f}' não tem nenhum caso de teste")

    # inventário x manifesto e x cobertura
    inv = [x for s, _ in secoes(rel) for b in s.get("blocos", []) for x in b.get("inventario", {}).get("itens", [])]
    if not inv:
        erros.append("inventário: falta o bloco 'inventario'")
    for x in inv:
        if x.get("situacao") not in ("novo", "alterado"):
            erros.append(f"inventário: '{x.get('nome')}' sem situacao 'novo' ou 'alterado'")
    manif = meta.get("manifesto")
    if manif and repo:
        p = Path(repo) / manif
        if not p.exists():
            erros.append(f"manifesto '{p}' não existe")
        else:
            ns = {"m": "http://soap.sforce.com/2006/04/metadata"}
            membros = {m.text for m in ET.parse(p).getroot().iterfind(".//m:members", ns)}
            nomes = {x.get("nome") for x in inv}
            for m in sorted(membros - nomes):
                erros.append(f"inventário: '{m}' está no manifesto e falta na tabela")
            for m in sorted(nomes - membros):
                erros.append(f"inventário: '{m}' está na tabela e não está no manifesto")
    cob = [b["cobertura"] for s, _ in secoes(rel) for b in s.get("blocos", []) if "cobertura" in b]
    if cob:
        medidas = {c.get("classe") for c in cob[0].get("classes", [])}
        for x in inv:
            if x.get("tipo") == "ApexClass" and not x.get("nome", "").endswith("Test") and x.get("nome") not in medidas:
                erros.append(f"qualidade: a classe '{x.get('nome')}' está no inventário e não tem linha de cobertura")
        if not cob[0].get("data"):
            erros.append("qualidade: o resultado precisa da data da execução")

    # prosa: proibidos, segredos, siglas
    corpo = []
    textos(rel.get("introducao", []), "introdução", corpo)
    for s, _ in secoes(rel):
        textos(s.get("blocos", []), f"seção '{s.get('titulo')}'", corpo)
    textos(rel.get("consideracoes_finais", []), "considerações finais", corpo)
    corpo += [("resumo", t, True) for t in rel.get("resumo", [])]
    for c in caderno:
        for campo in ("objetivo", "pre", "dados", "esperado"):
            if c.get(campo):
                corpo.append((f"caso {c.get('id')}", str(c[campo]), True))
        corpo += [(f"caso {c.get('id')}", p, True) for p in c.get("passos", [])]
    siglas = set(rel.get("siglas", {}))
    usadas = set()
    for onde, t, prosa in corpo:
        for pad, motivo in SEGREDOS:
            if re.search(pad, t):
                erros.append(f"{onde}: {motivo}: '{re.search(pad, t).group(0)}'")
        if not prosa:
            continue
        limpo = sem_codigo(t)
        for pad, motivo in PROIBIDOS:
            m = re.search(pad, limpo, re.I)
            if m:
                erros.append(f"{onde}: '{m.group(0)}': {motivo}")
        for ch, nome in PONTUACAO:
            if ch in limpo:
                erros.append(f"{onde}: {nome} no texto")
        usadas |= set(SIGLA.findall(limpo))
    for s in sorted(usadas - siglas):
        erros.append(f"sigla '{s}' usada sem definição em 'siglas'")
    return erros


def conferir_html(caminho):
    erros = []
    txt = Path(caminho).read_text(encoding="utf-8")
    visivel = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", txt, flags=re.S)
    visivel = re.sub(r"<[^>]+>", " ", visivel)
    visivel = re.sub(r"data:[^\s\"')]+", " ", visivel)
    for ch, nome in PONTUACAO:
        if ch in visivel:
            erros.append(f"HTML: {nome} no texto visível")
    # Sem a revisão de texto a trava não pode passar calada: detector ausente ou quebrado reprova.
    rev = REVISAO / "scripts" / "revisar_textos.py"
    if not rev.exists():
        erros.append(f"a revisão de texto não foi encontrada em {rev}; reinstale a skill")
        return erros
    # O detector tira o código do Markdown, mas não o do HTML: a cópia sem <code> e <pre> faz o mesmo aqui.
    with tempfile.TemporaryDirectory() as pasta:
        prosa = Path(pasta) / Path(caminho).name
        prosa.write_text(sem_codigo_html(txt), encoding="utf-8")
        r = subprocess.run([sys.executable, str(rev), str(prosa), "--peso", "3", "--json"],
                           capture_output=True, text=True)
    try:
        dados = json.loads(r.stdout)
    except json.JSONDecodeError:
        dados = None
    if r.returncode not in (0, 1) or dados is None:
        erros.append(f"a revisão de texto não rodou (código {r.returncode}): "
                     f"{(r.stderr or r.stdout).strip()[-200:]}")
        return erros
    # o detector devolve {"total": N, "arquivos": [{"arquivo", "pontos", "achados": [...]}]}
    arquivos = dados.get("arquivos", []) if isinstance(dados, dict) else dados
    for arq in arquivos:
        for a in arq.get("achados", []):
            erros.append(f"texto com cara de IA (peso 3): {a.get('padrao') or a.get('nome')}: "
                         f"{(a.get('trecho') or '')[:90]}")
    return erros


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json", nargs="?")
    ap.add_argument("--repo")
    ap.add_argument("--html")
    a = ap.parse_args()
    erros = []
    if a.json:
        p = Path(a.json)
        erros += conferir_json(json.loads(p.read_text(encoding="utf-8")), p.parent, a.repo)
    if a.html:
        erros += conferir_html(a.html)
    if erros:
        print(f"{len(erros)} trava(s) falharam:")
        for e in erros:
            print(f"  - {e}")
        return 1
    print("Travas: tudo certo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
