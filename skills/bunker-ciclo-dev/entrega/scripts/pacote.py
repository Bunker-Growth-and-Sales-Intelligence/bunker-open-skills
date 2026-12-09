#!/usr/bin/env python3
"""O pacote de entrega técnica: o retrato (relatório técnico, A4, sem print) e o paisagem (as telas, 16:9, com print),
sempre juntos, com o mesmo código nas duas capas e só em PDF.

    python3 scripts/pacote.py --retrato relatorio.json --paisagem roteiro.json --repo CAMINHO_DO_REPO
    python3 scripts/pacote.py --retrato relatorio.json --paisagem roteiro.json --saida PASTA --codigo RTE-CLIENTE-AAAA-NNN

A ordem é fixa:
  1. o código: --codigo, ou o `meta.codigo` do relatório, ou o próximo livre em docs/entrega/ do repositório;
  2. as travas dos dois arquivos, antes de gerar qualquer um: se uma falha, nenhum dos dois sai;
  3. o retrato, pelo gerador de retrato/, com «Acompanha» na capa e na folha de rosto;
  4. o paisagem, pelo gerador de paisagem/, com o código no rótulo da capa, na mesma pasta do retrato.

Os dois arquivos ficam lado a lado: «<código> <nome>.pdf» e «<código> <nome> (telas).pdf». Depois de gerar, falta a
conferência slide a slide do paisagem (ver o entrega/GUIA.md): as travas medem tamanho e margem, não o que o print mostra.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RETRATO = RAIZ / 'retrato' / 'scripts'
PAISAGEM = RAIZ / 'paisagem' / 'scripts'
sys.path.insert(0, str(RETRATO))

import gerar_relatorio as gr  # noqa: E402

SUFIXO_PAISAGEM = ' (telas)'
ACOMPANHA = 'Telas da entrega, em arquivo paisagem de mesmo código'


def codigo_do_pacote(rel, codigo, repo):
    m = rel.setdefault('meta', {})
    if codigo:
        return codigo
    if m.get('codigo') and m['codigo'] != 'auto':
        return m['codigo']
    if not repo:
        sys.exit('Sem --repo não dá para numerar o código. Passe --repo, --codigo ou defina meta.codigo no relatório.')
    return gr.proximo_codigo(repo, m.get('sigla_cliente') or gr.slug_cliente(m.get('cliente', '')), gr.ano(m['data']))


def marcar_capa_do_paisagem(spec, codigo):
    """O rótulo da capa leva o código, e o pé diz que o relatório técnico de mesmo código acompanha."""
    capas = [s for s in spec.get('slides', []) if s.get('tipo') == 'capa']
    if not capas:
        sys.exit('O roteiro do paisagem não tem slide de capa: o código do pacote vai nela.')
    c = capas[0]
    c['rotulo'] = f'Telas da entrega · {codigo}'
    pe = c.get('pe', '').strip()
    junto = 'acompanha o relatório técnico de mesmo código'
    if junto not in pe:
        c['pe'] = f'{pe} · {junto}' if pe else junto[0].upper() + junto[1:]
    return spec


def titulos_diferentes(rel, spec):
    """Aviso, não trava: o par chega ao cliente com dois nomes para a mesma entrega (caso de 04/11/2026: «Chat de carga»
    no deck e «Assistente de carga» no relatório)."""
    nome = gr.nome_do_arquivo(dict(rel['meta'], codigo='')).strip()
    capa = next((s.get('titulo', '') for s in spec.get('slides', []) if s.get('tipo') == 'capa'), '')
    if nome and capa and nome.casefold() != capa.strip().casefold():
        return f'aviso: a entrega tem dois nomes, «{nome}» no retrato e «{capa}» na capa do paisagem; use um só'
    return None


NOMES_PADRAO = RAIZ.parent / 'nomes-proibidos.txt'


def ler_nomes_proibidos(caminho):
    """Um nome por linha; linha vazia e linha que começa com # não contam. Sem arquivo, lista vazia."""
    try:
        linhas = Path(caminho).read_text(encoding='utf-8').splitlines()
    except FileNotFoundError:
        return []
    return [n.strip() for n in linhas if n.strip() and not n.strip().startswith('#')]


def _plano(texto):
    sem_acento = unicodedata.normalize('NFD', texto)
    return ''.join(c for c in sem_acento if unicodedata.category(c) != 'Mn').casefold()


def _textos(dados):
    if isinstance(dados, str):
        yield dados
    elif isinstance(dados, dict):
        for v in dados.values():
            yield from _textos(v)
    elif isinstance(dados, list):
        for v in dados:
            yield from _textos(v)


def nomes_proibidos_em(dados, nomes):
    """Os nomes da lista que aparecem em algum texto do JSON, como palavra inteira, sem caixa nem acento."""
    tudo = _plano('\n'.join(_textos(dados)))
    return [n for n in nomes if re.search(r'(?<!\w)' + re.escape(_plano(n)) + r'(?!\w)', tudo)]


def ao_lado(original, dados, prefixo):
    """Grava a versão marcada do JSON na mesma pasta do original, porque imagens e diagramas são lidos de lá."""
    p = Path(original).resolve().parent / f'.{prefixo}-{os.getpid()}.json'
    p.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding='utf-8')
    return p


def rodar(cmd, cwd):
    r = subprocess.run([sys.executable, *cmd], cwd=cwd, capture_output=True, text=True)
    saida = (r.stdout + r.stderr).strip()
    return r.returncode, saida


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--retrato', required=True, help='relatorio.json do relatório técnico (ver retrato/GUIA.md)')
    ap.add_argument('--paisagem', required=True, help='roteiro.json das telas (ver paisagem/GUIA.md)')
    ap.add_argument('--repo', help='raiz do repositório da entrega: o pacote vai para docs/entrega/<código>/')
    ap.add_argument('--saida', help='pasta do pacote quando não houver --repo')
    ap.add_argument('--codigo', help='o código, quando já existe (RTE-CLIENTE-AAAA-NNN)')
    ap.add_argument('--nomes', help='lista de nomes proibidos (padrão: nomes-proibidos.txt na raiz da skill)')
    a = ap.parse_args()
    if not a.repo and not a.saida:
        sys.exit('Diga onde o pacote vai: --repo ou --saida.')

    rel = json.loads(Path(a.retrato).read_text(encoding='utf-8'))
    spec = json.loads(Path(a.paisagem).read_text(encoding='utf-8'))
    codigo = codigo_do_pacote(rel, a.codigo, a.repo)
    rel['meta']['codigo'] = codigo
    rel['meta']['acompanha'] = ACOMPANHA
    marcar_capa_do_paisagem(spec, codigo)
    base = gr.nome_do_arquivo(rel['meta'])
    aviso = titulos_diferentes(rel, spec)
    if aviso:
        print(aviso)
    pasta = Path(a.repo) / 'docs' / 'entrega' / codigo if a.repo else Path(a.saida)

    trel = ao_lado(a.retrato, rel, 'pacote-retrato')
    tpai = ao_lado(a.paisagem, spec, 'pacote-paisagem')
    try:
        print(f'pacote {codigo}: travas dos dois arquivos')
        falhou = False
        nomes = ler_nomes_proibidos(a.nomes or NOMES_PADRAO)
        for qual, dados in (('retrato', rel), ('paisagem', spec)):
            achados = nomes_proibidos_em(dados, nomes)
            if achados:
                falhou = True
                print(f'{qual}: nome da lista de nomes proibidos no texto: {", ".join(achados)}')
        cmd = [str(RETRATO / 'conferir.py'), str(trel)] + (['--repo', a.repo] if a.repo else [])
        rc, out = rodar(cmd, RETRATO)
        if rc:
            falhou = True
            print(f'retrato:\n{out}')
        rc, out = rodar([str(PAISAGEM / 'travas.py'), str(tpai)], PAISAGEM)
        if rc:
            falhou = True
            print(f'paisagem:\n{out}')
        if falhou:
            sys.exit('travas: nenhum dos dois arquivos foi gerado')

        cmd = [str(RETRATO / 'gerar_relatorio.py'), str(trel)] + (['--repo', a.repo] if a.repo else ['--saida', str(pasta)])
        rc, out = rodar(cmd, RETRATO)
        print(out)
        if rc:
            sys.exit('retrato: não foi gerado; o paisagem também não')
        if a.repo:  # o gerador guarda o relatorio.json na pasta do pacote: sem o nome temporário
            for p in pasta.glob('.pacote-retrato-*.json'):
                p.unlink()

        rc, out = rodar([str(PAISAGEM / 'montar.py'), str(tpai), '--saida', str(pasta), '--nome', base + SUFIXO_PAISAGEM],
                        PAISAGEM)
        print(out)
        if rc:
            sys.exit('paisagem: não foi gerado; o retrato está na pasta, sem o par')
    finally:
        trel.unlink(missing_ok=True)
        tpai.unlink(missing_ok=True)

    print(f'\npacote {codigo} em {pasta}:\n  retrato:  {base}.pdf\n  paisagem: {base}{SUFIXO_PAISAGEM}.pdf')
    print('falta a conferência slide a slide do paisagem, antes de qualquer envio:\n'
          f'  python3 {PAISAGEM / "folhas.py"} slides "{pasta / (base + SUFIXO_PAISAGEM + ".pdf")}"')


if __name__ == '__main__':
    main()
