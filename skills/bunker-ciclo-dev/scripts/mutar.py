#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mutacao na mao: um defeito de proposito por vez, numa copia do projeto.

O projeto original nunca e alterado. A raiz (por padrao, a pasta do arquivo) e
copiada inteira para uma pasta temporaria, sem .git, node_modules e caches; o
mutante e aplicado no arquivo dentro da copia e o comando de teste roda na
raiz da copia. Antes de mutar, roda o original: se ele ja esta vermelho, para,
porque mutante sobre vermelho nao mede nada. Mutante que estoura o tempo conta
como morto (o teste nao passou) e e contado a parte.

Uso:
    python3 mutar.py --arquivo src/pkg/x.py --raiz . --mutantes mutantes.json \
        --teste "python3 -m pytest -q" [--tempo 600]

mutantes.json: lista de pares ["trecho original", "trecho mutado"]; o trecho
original tem que aparecer uma vez so no arquivo.
Sai com 1 se algum mutante sobreviver.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

IGNORAR = shutil.ignore_patterns(".git", "node_modules", ".cpcache", ".sfdx", ".sf",
                                 "__pycache__", ".venv", "DerivedData", ".build")


# Sem .pyc: o Python reaproveita o bytecode pela data e pelo tamanho do .py, e o mutante
# do mesmo tamanho, gravado no mesmo segundo, rodaria o código do original.
_AMBIENTE = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")


class OriginalVermelho(RuntimeError):
    """O codigo sem mutante ja falha: deixar verde antes de mutar."""


def _passa(pasta, teste, tempo):
    """True se o teste passou; False se falhou; None se estourou o tempo."""
    try:
        r = subprocess.run(teste, shell=True, cwd=pasta, capture_output=True,
                           text=True, timeout=tempo, env=_AMBIENTE)
    except subprocess.TimeoutExpired:
        return None
    return r.returncode == 0


def rodar(arquivo, mutantes, teste, raiz=None, tempo=600):
    """Devolve {'mortos', 'vivos', 'por_tempo', 'sobreviventes'}."""
    nomes_da_raiz = {os.path.abspath(raiz or os.path.dirname(arquivo))}
    arquivo = os.path.realpath(arquivo)
    raiz = os.path.realpath(raiz or os.path.dirname(arquivo))
    nomes_da_raiz.add(raiz)
    if not arquivo.startswith(raiz + os.sep):
        raise ValueError(f"o arquivo {arquivo} nao esta dentro da raiz {raiz}")
    if not mutantes:
        raise ValueError("nenhum mutante: lista vazia nao e ataque")
    if any(n in teste for n in nomes_da_raiz):
        raise ValueError(f"o comando de teste cita o caminho da raiz original ({raiz}): "
                         "ele testaria o original e todo mutante sairia vivo. Use caminho relativo.")
    with open(arquivo, encoding="utf-8") as f:
        original = f.read()
    for antes, _ in mutantes:
        n = original.count(antes)
        if n == 0:
            raise ValueError(f"trecho nao encontrado em {arquivo}: {antes!r}")
        if n > 1:
            raise ValueError(f"trecho aparece {n} vezes em {arquivo}: {antes!r}; "
                             "inclua mais contexto para apontar um so")

    relativo = os.path.relpath(arquivo, raiz)
    tmp = tempfile.mkdtemp(prefix="mutantes-")
    try:
        copia = os.path.join(tmp, "projeto")
        shutil.copytree(raiz, copia, ignore=IGNORAR, symlinks=True)
        alvo = os.path.join(copia, relativo)
        if not _passa(copia, teste, tempo):
            raise OriginalVermelho("o original ja esta vermelho (ou estourou o tempo): "
                                   "deixar verde antes de mutar")

        sobreviventes, por_tempo = [], 0
        for antes, depois in mutantes:
            with open(alvo, "w", encoding="utf-8") as f:
                f.write(original.replace(antes, depois, 1))
            resultado = _passa(copia, teste, tempo)
            if resultado is None:
                por_tempo += 1
            elif resultado:
                sobreviventes.append([antes, depois])
        with open(alvo, "w", encoding="utf-8") as f:
            f.write(original)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    return {"mortos": len(mutantes) - len(sobreviventes), "vivos": len(sobreviventes),
            "por_tempo": por_tempo, "sobreviventes": sobreviventes}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--arquivo", required=True)
    ap.add_argument("--raiz", help="raiz do projeto a copiar (padrao: pasta do arquivo)")
    ap.add_argument("--mutantes", required=True)
    ap.add_argument("--teste", required=True)
    ap.add_argument("--tempo", type=int, default=600, help="segundos por rodada de teste")
    a = ap.parse_args()
    with open(a.mutantes, encoding="utf-8") as f:
        mutantes = json.load(f)
    r = rodar(a.arquivo, mutantes, a.teste, raiz=a.raiz, tempo=a.tempo)
    for antes, depois in r["sobreviventes"]:
        print(f"VIVO  {antes!r} -> {depois!r}")
    print(f"{r['mortos']} mortos ({r['por_tempo']} por tempo), {r['vivos']} vivos")
    sys.exit(1 if r["vivos"] else 0)


if __name__ == "__main__":
    main()
