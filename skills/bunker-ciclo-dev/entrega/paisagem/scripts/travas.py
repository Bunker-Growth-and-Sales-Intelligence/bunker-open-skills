#!/usr/bin/env python3
"""Travas do deck de entrega. Sem passar aqui, nada sai: nem HTML, nem PDF.

O deck de entrega mostra só o que foi entregue, como o usuário vê. A lista do que nunca entra
é a mesma do retrato (o relatório técnico, em ../retrato), menos a
proibição de print, que aqui é o assunto. Texto com cara de IA de peso 3 também reprova, pelo
detector de texto em retrato/revisao-texto.

    python3 travas.py roteiro.json

Sai com código 1 e a lista de erros quando alguma trava falha.
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
COPY = os.path.join(AQUI, '..', '..', 'retrato', 'revisao-texto', 'scripts')

# (padrão, motivo). Vale para o texto com os trechos em `código` removidos.
PROIBIDOS = [
    (r'\bescopo\b', 'o deck mostra o que foi entregue; escopo, dentro ou fora, não entra'),
    (r'\bpend[eê]nci|\bpendente', 'deck de entrega não tem pendência'),
    (r'\bbloquei|\bbloqueado', 'deck de entrega não tem bloqueio'),
    (r'\bprazo\b|\baté o dia\b|\bpróxima fase\b|\bpróximos passos\b', 'nenhuma data ou etapa futura'),
    (r'R\$|\bpre[cç]o\b|\bcota[cç][aã]o\b|\bor[cç]amento\b', 'preço e cotação ficam no comercial'),
    (r'\bstatus\b|\bpassou\b|\bpassaram\b|\bfalhou\b|\bfalharam\b|\bplacar\b|\bassinatura\b',
     'sem placar de teste, status ou assinatura'),
    (r'\bestado da entrega\b|\bem constru[cç][aã]o\b|\bquase pronto\b|\bem andamento\b',
     'o deck não acompanha andamento'),
    (r'\bcorrigimos\b|\bajustamos\b|\bretrabalho\b|\btivemos que\b|\bnesta rodada\b',
     'o deck não conta a história do trabalho, mostra o resultado'),
    (r'\ba gente\b', 'use nós'),
]
SEGREDOS = [
    (r'[\w.+-]+@[\w-]+\.[\w.-]+', 'login ou e-mail real; descreva o papel, nunca a pessoa'),
    (r'(?i)\b(senha|password|token|secret|api[_ -]?key)\s*[:=]\s*\S+', 'segredo no texto'),
    (r'\b(sk|pk|rk)-[A-Za-z0-9_-]{16,}', 'chave de API no texto'),
    (r'\b00D[A-Za-z0-9]{12,15}\b', 'ID de org no texto'),
]
PONTUACAO = [('—', 'travessão'), ('–', 'meia-risca')]

# campos que não são texto do slide: caminho, desenho, coordenada
NAO_TEXTO = {'tipo', 'imagem', 'layout', 'link', 'foto', 'recorte', 'marcadores', 'pontos', 'dpr', 'cinza',
             'destaque', 'alvo', 'escuro', 'cor', 'cor_secundaria', '_base'}


def _textos(valor, saida):
    if isinstance(valor, str):
        saida.append(valor)
    elif isinstance(valor, list):
        for v in valor:
            _textos(v, saida)
    elif isinstance(valor, dict):
        for k, v in valor.items():
            if k not in NAO_TEXTO:
                _textos(v, saida)
    return saida


def _sem_codigo(texto):
    return re.sub(r'`[^`]*`', ' ', texto)


def _detector():
    """O `achados_de` do detector de texto, ou None quando ele não está na pasta."""
    if not os.path.isfile(os.path.join(COPY, 'revisar_textos.py')):
        return None
    if COPY not in sys.path:
        sys.path.insert(0, COPY)
    import revisar_textos
    return revisar_textos.achados_de


def conferir(spec):
    """Lista de erros, cada um com o slide e o trecho. Vazia quer dizer que o roteiro pode sair."""
    erros = []
    achados_de = _detector()
    if achados_de is None:
        erros.append('a revisão de texto não está disponível: falta retrato/revisao-texto/scripts/revisar_textos.py')
    blocos = [('meta', _textos(spec.get('meta', {}), []))]
    blocos += [(f'slide {i}', _textos(s, [])) for i, s in enumerate(spec.get('slides', []), 1)]
    for onde, textos in blocos:
        for texto in textos:
            for pad, motivo in SEGREDOS:
                m = re.search(pad, texto)
                if m:
                    erros.append(f'{onde}: {motivo}: "{m.group(0)}"')
            limpo = _sem_codigo(texto)
            for pad, motivo in PROIBIDOS:
                m = re.search(pad, limpo, re.I)
                if m:
                    erros.append(f'{onde}: "{m.group(0)}": {motivo}')
            for ch, nome in PONTUACAO:
                if ch in limpo:
                    erros.append(f'{onde}: {nome} no texto')
        if achados_de and textos:
            corrido = '\n'.join(_sem_codigo(x).strip() for x in textos)
            for a in achados_de(corrido):
                if a['peso'] >= 3:
                    erros.append(f'{onde}: texto com cara de IA ({a["padrao"]}): "{a["trecho"][:90]}". {a["saida"]}')
    return erros


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        lista = conferir(json.load(f))
    for e in lista:
        print(e)
    print('travas: nada a corrigir' if not lista else f'travas: {len(lista)} erro(s)')
    sys.exit(1 if lista else 0)
