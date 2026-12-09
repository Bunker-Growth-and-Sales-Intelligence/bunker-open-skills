#!/usr/bin/env python3
"""Gera o Relatório Técnico de Entrega (ABNT NBR 10719) em HTML A4 e PDF.

Uso:
    gerar_relatorio.py relatorio.json --repo CAMINHO_DO_REPO
    gerar_relatorio.py relatorio.json --saida PASTA [--sem-pdf]

Com --repo, o relatório vai para <repo>/docs/entrega/<código>/ e o código
RTE-<CLIENTE>-<ANO>-<SEQ> é numerado pelos relatórios que já estão lá.

Ordem: travas do conteúdo, medição de cada bloco no Chrome, paginação A4 com as
margens da NBR, sumário com a página real, travas do HTML, PDF e conferência
da contagem de páginas. Qualquer trava que falha interrompe e nada é gravado
como final.
"""
import argparse
import base64
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir  # noqa: E402
from comum import ASSETS, MARCA, achar_chrome, ano, data_extenso, falhar  # noqa: E402

PAGE_W, PAGE_H = 794, 1123
M_TOP, M_LEFT, M_BOTTOM, M_RIGHT = 113, 113, 76, 76     # 3 cm e 2 cm, NBR
CONTENT_W = PAGE_W - M_LEFT - M_RIGHT
UTIL_BASE = PAGE_H - M_TOP - M_BOTTOM
SUMARIO_POR_PAGINA = 24
SUBTITULO = ("Relatório técnico de entrega. Registra o que foi construído e orienta a validação, "
             "a instalação e a reversão, para que a equipe do cliente reproduza a entrega por conta própria.")
NATUREZA = (f"Relatório técnico de entrega elaborado pela {MARCA['entidade']}, "
            "para registrar o que foi construído e orientar a validação, a instalação, a reversão e a "
            "operação da entrega. Documento de instância única: mudanças posteriores geram novo relatório.")


# ---------------------------------------------------------------- utilidades
def esc(t):
    return html.escape(str(t), quote=True)


def inline(t):
    t = esc(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    return t


def b64(p):
    return base64.b64encode(Path(p).read_bytes()).decode()


def slug_cliente(nome):
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]", "", s.split()[0]).upper() or "CLIENTE"


def proximo_codigo(repo, sigla, a):
    pasta = Path(repo) / "docs" / "entrega"
    maior = 0
    if pasta.exists():
        for d in pasta.iterdir():
            m = re.match(rf"RTE-{sigla}-{a}-(\d{{3}})$", d.name)
            if m:
                maior = max(maior, int(m.group(1)))
    return f"RTE-{sigla}-{a}-{maior + 1:03d}"


def svg_inline(caminho):
    t = Path(caminho).read_text(encoding="utf-8")
    t = re.sub(r"<\?xml[^>]*\?>", "", t)
    t = re.sub(r"<!DOCTYPE[^>]*>", "", t)
    t = re.sub(r'(<svg\b[^>]*?)\swidth="[^"]*"', r"\1", t, count=1)
    t = re.sub(r'(<svg\b[^>]*?)\sheight="[^"]*"', r"\1", t, count=1)
    return t.replace("<svg", '<svg class="fig-svg" preserveAspectRatio="xMidYMid meet"', 1)


# ---------------------------------------------------------------- blocos
class Bloco:
    """Unidade de paginação. kind: simples, tabela ou passos."""

    def __init__(self, kind, html_=None, **kw):
        self.kind = kind
        self.html = html_
        self.nova_pagina = kw.get("nova_pagina", False)
        self.junto_do_proximo = kw.get("junto_do_proximo", False)
        self.titulo = kw.get("titulo")          # (nível, número, texto) para o sumário
        self.tabela = kw.get("tabela")          # dict: cls, colgroup, thead, linhas
        self.passos = kw.get("passos")          # dict: pre, itens


def tabela_bloco(colunas, larguras, linhas, cls="grade"):
    col = "".join(f'<col style="width:{w}%">' for w in larguras) if larguras else ""
    thead = ("<thead><tr>" + "".join(f"<th>{esc(c)}</th>" for c in colunas) + "</tr></thead>") if colunas else ""
    trs = ["<tr>" + "".join(f"<td>{c}</td>" for c in linha) + "</tr>" for linha in linhas]
    return Bloco("tabela", tabela={"cls": cls, "colgroup": f"<colgroup>{col}</colgroup>", "thead": thead, "linhas": trs})


def blocos_de(lista, base):
    out = []
    for b in lista:
        if "p" in b:
            out.append(Bloco("simples", f"<p>{inline(b['p'])}</p>"))
        elif "subtitulo" in b:
            out.append(Bloco("simples", f'<p class="runin">{inline(b["subtitulo"])}</p>', junto_do_proximo=True))
        elif "nota" in b:
            out.append(Bloco("simples", f'<p class="nota">{inline(b["nota"])}</p>'))
        elif "lista" in b:
            out.append(Bloco("simples", "<ul>" + "".join(f"<li>{inline(x)}</li>" for x in b["lista"]) + "</ul>"))
        elif "cmd" in b:
            out.append(Bloco("simples", f'<pre class="cmd">{esc(b["cmd"])}</pre>'))
        elif "tabela" in b:
            t = b["tabela"]
            out.append(tabela_bloco(t.get("colunas", []), t.get("larguras"),
                                    [[inline(c) for c in l] for l in t.get("linhas", [])]))
        elif "construido" in b:
            out.append(tabela_bloco(["Item", "O que foi construído"], [28, 72],
                                    [[f"<b>{esc(x['id'])}</b> {inline(x['item'])}", inline(x["descricao"])]
                                     for x in b["construido"]]))
        elif "inventario" in b:
            inv = b["inventario"]
            if inv.get("repositorio"):
                out.append(Bloco("simples", f'<p class="repo">Repositório: <code>{esc(inv["repositorio"])}</code></p>',
                                 junto_do_proximo=True))
            # Inventário compacto: o nome técnico é a coluna larga, para caber numa linha na maioria dos casos.
            out.append(tabela_bloco(["Componente", "Tipo", "O que é", "Situação"], [48, 16, 26, 10],
                                    [[f"<code>{esc(x['nome'])}</code>", esc(x.get("tipo", "")), inline(x.get("descricao", "")),
                                      "Novo" if x.get("situacao") == "novo" else "Alterado"] for x in inv["itens"]],
                                    cls="grade inv"))
        elif "cobertura" in b:
            c = b["cobertura"]
            out.append(Bloco("simples", f"<p>Execução de {esc(data_extenso(c['data']))}: {esc(c.get('aprovados', ''))} de "
                                        f"{esc(c.get('total', ''))} testes aprovados.</p>", junto_do_proximo=True))
            out.append(tabela_bloco(["Classe", "Cobertura", "Linhas"], [52, 20, 28],
                                    [[f"<code>{esc(x['classe'])}</code>", f"{esc(x['percentual'])} por cento",
                                      esc(x.get("linhas", ""))] for x in c.get("classes", [])]))
        elif "decisoes" in b:
            out.append(tabela_bloco(["Decisão", "Motivo", "Alternativa descartada"], [32, 38, 30],
                                    [[inline(x["decisao"]), inline(x["motivo"]), inline(x["alternativa"])]
                                     for x in b["decisoes"]]))
        elif "passos" in b:
            pre = b.get("pre", [])
            pre_html = ('<p class="runin">Pré-requisitos</p><ul class="pre">' +
                        "".join(f"<li>{inline(x)}</li>" for x in pre) + "</ul>") if pre else ""
            itens = []
            for s in b["passos"]:
                h = f'<div class="faca">{inline(s["faca"])}</div>'
                if s.get("cmd"):
                    h += f'<pre class="cmd">{esc(s["cmd"])}</pre>'
                h += f'<div class="esperado"><span>Resultado esperado</span> {inline(s["esperado"])}</div>'
                itens.append(h)
            out.append(Bloco("passos", passos={"pre": pre_html, "itens": itens}))
        elif "figura" in b:
            f = b["figura"]
            out.append(Bloco("simples", f'<figure class="fig">{svg_inline(base / f["svg"])}'
                                        f'<figcaption>{inline(f["legenda"])}</figcaption></figure>'))
    return out


def numerar_figuras(blocos):
    n = 0
    for b in blocos:
        if b.kind == "simples" and b.html and "<figcaption>" in b.html:
            n += 1
            b.html = b.html.replace("<figcaption>", f"<figcaption>Figura {n}. ", 1)


def titulo_bloco(nivel, numero, texto, nova_pagina=False):
    rot = texto.upper() if nivel == 1 else texto
    num = f'<span class="num">{esc(numero)}</span> ' if numero else ""
    return Bloco("simples", f'<h{nivel} class="t{nivel}">{num}{esc(rot)}</h{nivel}>',
                 nova_pagina=nova_pagina, junto_do_proximo=True, titulo=(nivel, numero, texto))


def corpo(rel, base):
    bl = []
    bl.append(titulo_bloco(1, "1", "Introdução", True))
    bl += blocos_de(rel["introducao"], base)
    bl.append(titulo_bloco(1, "2", "Desenvolvimento", True))

    def secao(s, num, nivel):
        bl.append(titulo_bloco(nivel, num, s["titulo"]))
        bl.extend(blocos_de(s.get("blocos", []), base))
        for i, sub in enumerate(s.get("subsecoes", []), 1):
            secao(sub, f"{num}.{i}", min(nivel + 1, 3))

    for i, s in enumerate(rel["desenvolvimento"], 1):
        secao(s, f"2.{i}", 2)
    bl.append(titulo_bloco(1, "3", "Considerações finais", True))
    bl += blocos_de(rel["consideracoes_finais"], base)

    bl.append(titulo_bloco(1, "", "Referências", True))
    bl += [Bloco("simples", f'<p class="ref">{inline(r)}</p>') for r in rel["referencias"]]
    glos = usados_no_glossario(rel)
    if glos:
        bl.append(titulo_bloco(1, "", "Glossário", True))
        bl += [Bloco("simples", f'<p class="glos"><b>{esc(t)}</b>: {inline(d)}</p>') for t, d in glos]
    bl.append(titulo_bloco(1, "", "Apêndice A: Caderno de testes", True))
    bl.append(Bloco("simples", '<p>Casos no formato da ISO/IEC/IEEE 29119-3. Cada caso diz o objetivo, o que precisa '
                               'existir antes, os dados, os passos e o resultado esperado. Os itens cobertos remetem à '
                               'tabela da seção 1.</p>'))
    for c in rel["caderno"]:
        passos = "<ol>" + "".join(f"<li>{inline(p)}</li>" for p in c["passos"]) + "</ol>"
        linhas = [["Objetivo", inline(c["objetivo"])], ["Pré-condições", inline(c["pre"])]]
        if c.get("dados"):
            linhas.append(["Dados", inline(c["dados"])])
        linhas += [["Passos", passos], ["Resultado esperado", inline(c["esperado"])],
                   ["Cobre", esc(", ".join(c["cobre"]))]]
        t = tabela_bloco([], [24, 76], linhas, cls="caso")
        t.tabela["thead"] = f'<thead><tr><th colspan="2">{esc(c["id"])}</th></tr></thead>'
        bl.append(t)
    bl.append(titulo_bloco(1, "", "Apêndice B: Rastreabilidade", True))
    construido = [x for b in rel["introducao"] for x in b.get("construido", [])]
    bl.append(tabela_bloco(["Item construído", "Casos que o provam"], [62, 38],
                           [[f"<b>{esc(x['id'])}</b> {inline(x['item'])}",
                             esc(", ".join(c["id"] for c in rel["caderno"] if x["id"] in c["cobre"]))]
                            for x in construido]))
    numerar_figuras(bl)
    return bl


def usados_no_glossario(rel):
    tudo = json.dumps({k: v for k, v in rel.items() if k not in ("glossario", "siglas", "meta")}, ensure_ascii=False).lower()
    return [(t, d) for t, d in sorted(rel.get("glossario", {}).items(), key=lambda x: x[0].lower()) if t.lower() in tudo]


# ---------------------------------------------------------------- HTML
CSS = """
@font-face{font-family:"Schibsted Grotesk";font-weight:100 900;font-style:normal;src:local("Schibsted Grotesk"),local("SchibstedGrotesk-Regular")}
@font-face{font-family:"Schibsted Grotesk";font-weight:100 900;font-style:italic;src:local("Schibsted Grotesk Italic"),local("SchibstedGrotesk-Italic")}
@page{size:A4;margin:0}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:#d4d4d2;font-family:"Schibsted Grotesk",Helvetica,Arial,sans-serif;color:#0a0a0a;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{position:relative;width:794px;height:1123px;margin:24px auto;background:#fff;overflow:hidden;break-after:page;page-break-after:always}
@media print{body{background:#fff}.page{margin:0;box-shadow:none}}
.rh{position:absolute;top:40px;left:113px;right:76px;display:flex;justify-content:space-between;align-items:center;font-size:9.5px;letter-spacing:.16em;text-transform:uppercase;color:#8f8f8f;font-weight:600;border-bottom:1px solid rgba(0,0,0,.12);padding-bottom:8px}
.rh-l{display:flex;align-items:center;gap:10px}
.rh-logo{display:inline-block;width:39px;height:12px;background:var(--logo-preto) no-repeat left center/contain}
.rh-n{font-size:12px;letter-spacing:0;color:#0a0a0a;font-weight:600}
.corpo{position:absolute;top:113px;left:113px;width:605px}
.prose,.corpo{font-size:15px;line-height:1.5}
.corpo p,.medir p{margin:0 0 12px;text-align:justify;hyphens:auto}
h1.t1,h2.t2,h3.t3{margin:0 0 14px;line-height:1.25;text-wrap:balance}
h1.t1{font-size:17px;font-weight:800;letter-spacing:.02em}
h2.t2{font-size:15.5px;font-weight:700;margin-top:22px}
h3.t3{font-size:15px;font-weight:600;font-style:italic;margin-top:18px}
.num{display:inline-block;min-width:34px}
p.runin{font-weight:700;margin:10px 0 6px;text-align:left}
p.nota{font-size:13px;color:#4d4d4d;border-left:3px solid #0a0a0a;padding-left:12px}
p.repo{font-size:13px;margin-bottom:6px}
p.ref{text-align:left;padding-left:24px;text-indent:-24px}
code{font-family:"IBM Plex Mono",Menlo,Consolas,monospace;font-size:12px;background:#f3f3f2;padding:0 4px;word-break:break-all}
ul{margin:0 0 12px;padding-left:20px}ul li{margin:0 0 4px}
pre.cmd{background:#111;color:#eaeaea;font-family:"IBM Plex Mono",Menlo,Consolas,monospace;font-size:11px;line-height:1.55;padding:10px 12px;margin:6px 0 8px;white-space:pre-wrap;word-break:break-word;border-radius:2px}
.tw{margin:6px 0 16px}
table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:12.5px;line-height:1.4}
th{text-align:left;font-size:9.5px;letter-spacing:.12em;text-transform:uppercase;color:#6b6b6b;font-weight:700;padding:7px 8px;border-bottom:1.5px solid #0a0a0a}
td{padding:7px 8px;border-bottom:1px solid rgba(0,0,0,.12);vertical-align:top;word-wrap:break-word}
table.caso th{font-family:"IBM Plex Mono",Menlo,monospace;font-size:11.5px;letter-spacing:0;color:#0a0a0a;text-transform:none;background:#f3f3f2;border-bottom:1.5px solid #0a0a0a}
table.caso td:first-child{color:#6b6b6b;font-weight:600}
table.caso ol{margin:0;padding-left:18px}
table.inv{font-size:11px;line-height:1.3}
table.inv th{padding:5px 6px;letter-spacing:.06em}
table.inv td{padding:3px 6px}
table.inv code{font-size:10.5px;background:none;padding:0}
table.inv td:nth-child(3) code{word-break:normal;overflow-wrap:anywhere}
.passos ol{list-style:none;counter-reset:passo;margin:4px 0 14px;padding:0}
.passos ol>li{counter-increment:passo;position:relative;padding:0 0 10px 34px}
.passos ol>li::before{content:counter(passo,decimal-leading-zero);position:absolute;left:0;top:0;font-weight:700;color:#8f8f8f}
.passos .esperado{font-size:13px;color:#333;margin-top:4px}
.passos .esperado span{font-size:9.5px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:#6b6b6b;margin-right:4px}
figure.fig{margin:8px 0 16px;text-align:center}
.fig-svg{max-width:100%;height:auto;max-height:560px}
figcaption{font-size:12px;color:#4d4d4d;margin-top:6px;text-align:center}
.medir{width:605px}
/* capa */
.capa{background:#000;color:#fff}
.capa .foto{position:absolute;inset:0;background:var(--capa) center/cover no-repeat;filter:grayscale(1)}
.capa .veu{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.72) 0%,rgba(0,0,0,.35) 38%,rgba(0,0,0,.55) 62%,rgba(0,0,0,.92) 100%)}
.capa .topo{position:absolute;top:64px;left:68px}
.capa .logo{width:220px;height:68px;background:var(--logo-branco) no-repeat left center/contain}
.capa .marca{margin-top:12px;font-size:11px;letter-spacing:.22em;text-transform:uppercase;font-weight:600;color:rgba(255,255,255,.85)}
.capa .base{position:absolute;left:68px;right:68px;bottom:64px}
.capa .tipo{font-size:11px;letter-spacing:.24em;text-transform:uppercase;font-weight:700;color:rgba(255,255,255,.75);display:flex;align-items:center;gap:12px}
.capa .tipo::before{content:"";width:40px;height:2px;background:#fff}
.capa h1{font-size:50px;line-height:1.04;font-weight:900;letter-spacing:-.02em;margin:18px 0 14px;text-wrap:balance}
.capa .sub{font-size:15.5px;line-height:1.5;color:rgba(255,255,255,.82);max-width:560px;margin:0 0 30px}
.capa .grade{display:grid;grid-template-columns:repeat(3,1fr);gap:18px 28px;border-top:1px solid rgba(255,255,255,.3);padding-top:20px}
.capa .grade small{display:block;font-size:9.5px;letter-spacing:.2em;text-transform:uppercase;color:rgba(255,255,255,.6);font-weight:600;margin-bottom:5px}
.capa .grade div{font-size:14px;font-weight:600}
/* folha de rosto */
.rosto{text-align:center}
.rosto .ent{font-size:13px;letter-spacing:.14em;text-transform:uppercase;font-weight:700}
.rosto .cod{margin-top:10px;font-family:"IBM Plex Mono",Menlo,monospace;font-size:12.5px}
.rosto .cls{display:inline-block;margin-top:14px;font-size:10.5px;letter-spacing:.22em;text-transform:uppercase;font-weight:800;border:1.5px solid #0a0a0a;padding:4px 10px}
.rosto h1{font-size:24px;font-weight:800;margin:150px 0 10px;text-wrap:balance}
.rosto .stt{font-size:15px;color:#4d4d4d;margin:0 0 70px;text-align:center}
.rosto .natureza{margin-left:50%;text-align:justify;font-size:12.5px;line-height:1.45}
.rosto .ficha{margin:60px auto 0;font-size:13.5px;line-height:1.8}
.rosto .local{position:absolute;left:0;right:0;bottom:0;font-size:13.5px}
.resumo p{text-align:justify}
.chaves{margin-top:14px}
.siglas td:first-child{font-weight:700;font-family:"IBM Plex Mono",Menlo,monospace;font-size:12px}
.sumario .lin{display:flex;align-items:baseline;gap:6px;font-size:14px;line-height:1.6;margin:0 0 4px}
.sumario .lin .n{min-width:44px}
.sumario .lin .dots{flex:1;border-bottom:1px dotted #8f8f8f;transform:translateY(-4px)}
.sumario .l1{font-weight:800;text-transform:uppercase}
.sumario .l2{padding-left:0}.sumario .l3{padding-left:0;font-style:italic}
"""


def html_doc(rel, paginas_html, assets_css):
    return ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
            f'<title>{esc(rel["meta"]["codigo"])} {esc(rel["meta"]["titulo"])}</title>'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:ital,wght@0,400;'
            '0,500;0,600;0,700;0,800;0,900;1,400;1,600&family=IBM+Plex+Mono:wght@400;500&display=swap">'
            f"<style>{assets_css}{CSS}</style></head><body>" + "".join(paginas_html) + "</body></html>")


def assets_css():
    return (f":root{{--logo-preto:url(data:image/png;base64,{b64(ASSETS / 'logo-preto.png')});"
            f"--logo-branco:url(data:image/png;base64,{b64(ASSETS / 'logo-branco.png')});"
            f"--capa:url(data:image/jpeg;base64,{b64(ASSETS / 'capa.jpg')})}}")


def rh(numero=""):
    return ('<div class="rh"><span class="rh-l"><i class="rh-logo"></i>Relatório técnico de entrega, confidencial</span>'
            f'<span class="rh-n">{numero}</span></div>')


def capa(m):
    campos = [("Cliente", m["cliente"]), ("Caso ou projeto", m["caso_ou_projeto"]), ("Autor", m["autor"]),
              ("Data", data_extenso(m["data"])), ("Versão", m["versao"])]
    if m.get("acompanha"):  # o pacote de entrega técnica: o arquivo paisagem, com as telas, leva o mesmo código
        campos.append(("Acompanha", m["acompanha"]))
    grade = "".join(f"<div><small>{esc(k)}</small>{esc(v)}</div>" for k, v in campos)
    return ('<section class="page capa"><div class="foto"></div><div class="veu"></div>'
            f'<div class="topo"><div class="logo"></div><div class="marca">{esc(MARCA["entidade"])}</div></div>'
            f'<div class="base"><div class="tipo">Relatório técnico de entrega</div><h1>{esc(m["titulo"])}</h1>'
            f'<p class="sub">{esc(SUBTITULO)}</p><div class="grade">{grade}</div></div></section>')


LOCAL_PADRAO = MARCA.get("local", "")


def nome_do_arquivo(m):
    """Nome dos arquivos gerados: o código e o nome da entrega, sem os dois-pontos do título.
    "RTE-CLIENTE-2026-001 Leitor de documentos" para o título "Leitor de documentos: leitura de notas..."."""
    nome = re.split(r"[:–—]", m.get("titulo") or "", maxsplit=1)[0].strip()
    nome = re.sub(r"\s+", " ", re.sub(r'[\\/*?"<>|]', " ", nome)).strip()
    return f'{m["codigo"]} {nome}'.strip()


def folha_rosto(m):
    return ('<section class="page"><div class="corpo rosto" style="height:934px">'
            f'<div class="ent">{esc(MARCA["entidade"])}</div>'
            f'<div class="cod">{esc(m["codigo"])}</div><div class="cls">Confidencial</div>'
            f'<h1>{esc(m["titulo"])}</h1><p class="stt">Relatório técnico de entrega</p>'
            f'<p class="natureza">{esc(NATUREZA)}</p>'
            f'<div class="ficha">Cliente: {esc(m["cliente"])}<br>Caso ou projeto: {esc(m["caso_ou_projeto"])}<br>'
            f'Autor: {esc(m["autor"])}<br>Versão {esc(m["versao"])}'
            + (f'<br>Acompanha: {esc(m["acompanha"])}' if m.get("acompanha") else "") + '</div>'
            f'<div class="local">{esc(m.get("local") or LOCAL_PADRAO)}<br>{esc(ano(m["data"]))}</div>'
            "</div></section>")


def pagina_resumo(rel):
    ps = "".join(f"<p>{inline(p)}</p>" for p in rel["resumo"])
    ch = rel.get("palavras_chave")
    ch = f'<p class="chaves"><b>Palavras-chave:</b> {esc("; ".join(ch))}.</p>' if ch else ""
    return f'<section class="page">{rh()}<div class="corpo resumo"><h1 class="t1">RESUMO</h1>{ps}{ch}</div></section>'


def pagina_siglas(rel):
    s = rel.get("siglas", {})
    if not s:
        return None
    linhas = "".join(f"<tr><td>{esc(k)}</td><td>{inline(v)}</td></tr>" for k, v in sorted(s.items()))
    return (f'<section class="page">{rh()}<div class="corpo"><h1 class="t1">LISTA DE SIGLAS</h1>'
            f'<div class="tw"><table class="siglas"><colgroup><col style="width:22%"><col style="width:78%"></colgroup>'
            f"<tbody>{linhas}</tbody></table></div></div></section>")


def paginas_sumario(entradas):
    out = []
    for i in range(0, max(len(entradas), 1), SUMARIO_POR_PAGINA):
        lin = "".join(f'<div class="lin l{n}"><span class="n">{esc(num)}</span><span>{esc(t.upper() if n == 1 else t)}</span>'
                      f'<span class="dots"></span><span>{pg}</span></div>' for n, num, t, pg in entradas[i:i + SUMARIO_POR_PAGINA])
        tit = '<h1 class="t1">SUMÁRIO</h1>' if i == 0 else ""
        out.append(f'<section class="page">{rh()}<div class="corpo sumario">{tit}{lin}</div></section>')
    return out


# ---------------------------------------------------------------- medição e paginação
def html_bloco(b, parte=None):
    if b.kind == "simples":
        return b.html
    if b.kind == "tabela":
        t = b.tabela
        ini, fim = parte if parte else (0, len(t["linhas"]))
        return (f'<div class="tw"><table class="{t["cls"]}">{t["colgroup"]}{t["thead"]}'
                f'<tbody>{"".join(t["linhas"][ini:fim])}</tbody></table></div>')
    p = b.passos
    ini, fim = parte if parte else (0, len(p["itens"]))
    pre = p["pre"] if ini == 0 else ""
    estilo = f' style="counter-reset:passo {ini}"' if ini else ""
    return (f'<div class="passos">{pre}<ol{estilo}>' +
            "".join(f"<li>{x}</li>" for x in p["itens"][ini:fim]) + "</ol></div>")


MEDIR_JS = """
document.fonts.ready.then(()=>{const out=[];document.querySelectorAll('[data-b]').forEach(el=>{
const cs=getComputedStyle(el.firstElementChild||el);const r={b:+el.dataset.b};const box=el.getBoundingClientRect();
const f=el.firstElementChild;const fcs=getComputedStyle(f);r.h=f.getBoundingClientRect().height;r.mt=parseFloat(fcs.marginTop);r.mb=parseFloat(fcs.marginBottom);
if(el.dataset.k==='tabela'){const t=f.querySelector('table');r.th=t.tHead?t.tHead.getBoundingClientRect().height:0;r.rows=[...t.tBodies[0].rows].map(x=>x.getBoundingClientRect().height);}
if(el.dataset.k==='passos'){const ol=f.querySelector('ol');const lis=[...ol.children];r.pre=ol.getBoundingClientRect().top-f.getBoundingClientRect().top;
r.olmb=parseFloat(getComputedStyle(ol).marginBottom);r.li=lis.map(li=>li.getBoundingClientRect().height);}
out.push(r)});document.body.setAttribute('data-medidas',JSON.stringify(out));});
"""


def rodar_chrome(chrome, args):
    r = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", *args],
                       capture_output=True, text=True, timeout=180)
    return r.stdout


def medir(blocos, chrome, tmp, acss):
    partes = "".join(f'<div data-b="{i}" data-k="{b.kind}" style="display:flow-root">{html_bloco(b)}</div>'
                     for i, b in enumerate(blocos))
    doc = (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><link rel="stylesheet" '
           f'href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:ital,wght@0,400;0,600;0,700;0,800;1,600'
           f'&family=IBM+Plex+Mono:wght@400&display=swap"><style>{acss}{CSS}</style></head><body>'
           f'<div class="medir corpo" style="position:static">{partes}</div><script>{MEDIR_JS}</script></body></html>')
    arq = Path(tmp) / "medir.html"
    arq.write_text(doc, encoding="utf-8")
    dom = rodar_chrome(chrome, ["--virtual-time-budget=15000", "--dump-dom", arq.as_uri()])
    m = re.search(r'data-medidas="([^"]*)"', dom)
    if not m:
        falhar("Não consegui medir os blocos no Chrome. Rode scripts/preparar_maquina.py.")
    return {d["b"]: d for d in json.loads(html.unescape(m.group(1)))}


def paginar(blocos, med, util):
    paginas, cur, usado, mb_ant = [], [], 0.0, 0.0

    def fecha():
        nonlocal cur, usado, mb_ant
        if cur:
            paginas.append(cur)
        cur, usado, mb_ant = [], 0.0, 0.0

    def gap(mt):
        return max(mb_ant, mt) if cur else 0.0

    def primeira_unidade(i):
        b, d = blocos[i], med[i]
        if b.kind == "tabela":
            return d["th"] + (d["rows"][0] if d["rows"] else 0)
        if b.kind == "passos":
            return d["pre"] + (d["li"][0] if d["li"] else 0)
        return d["h"]

    def necessario(i):
        """Altura que precisa caber junto: o bloco, a margem que o separa do anterior e,
        se ele não pode ficar sozinho no pé da folha, o seguinte."""
        if i >= len(blocos):
            return 0
        g = max(med[i - 1]["mb"], med[i]["mt"]) if i > 0 else med[i]["mt"]
        if blocos[i].kind == "simples" and blocos[i].junto_do_proximo:
            return g + med[i]["h"] + necessario(i + 1)
        return g + primeira_unidade(i)

    for i, b in enumerate(blocos):
        d = med[i]
        if b.nova_pagina:
            fecha()
        if b.kind == "simples":
            h = gap(d["mt"]) + d["h"]
            seguinte = necessario(i + 1) if b.junto_do_proximo else 0
            if cur and usado + h + seguinte > util:
                fecha()
                h = d["h"]
            cur.append((i, None))
            usado += h
            mb_ant = d["mb"]
            continue
        if b.kind == "tabela":
            linhas, ini = d["rows"], 0
            usado += gap(d["mt"]) + d["th"]
            for j, rh_ in enumerate(linhas):
                if usado + rh_ > util and j > ini:
                    cur.append((i, (ini, j)))
                    fecha()
                    usado, ini = d["th"], j
                elif usado + rh_ > util and j == ini and len(cur) > 0:
                    fecha()
                    usado = d["th"]
                usado += rh_
            cur.append((i, (ini, len(linhas))))
            mb_ant = d["mb"]
            continue
        if b.kind == "passos":
            itens, ini = d["li"], 0
            usado += gap(d["mt"]) + d["pre"]
            for j, lh in enumerate(itens):
                if usado + lh > util and j > ini:
                    cur.append((i, (ini, j)))
                    fecha()
                    usado, ini = 0.0, j
                elif usado + lh > util and j == ini and len(cur) > 0:
                    fecha()
                    usado = d["pre"]
                usado += lh
            cur.append((i, (ini, len(itens))))
            mb_ant = d["mb"]
    fecha()
    return paginas


def conferir_paginas(chrome, arq):
    js = ("document.fonts.ready.then(()=>{const r=[...document.querySelectorAll('.page .corpo')].map(c=>c.scrollHeight);"
          "document.body.setAttribute('data-alturas',JSON.stringify(r));});")
    t = arq.read_text(encoding="utf-8").replace("</body>", f"<script>{js}</script></body>")
    tmp = arq.with_name("conferir-alturas.html")
    tmp.write_text(t, encoding="utf-8")
    dom = rodar_chrome(chrome, ["--virtual-time-budget=15000", "--dump-dom", tmp.as_uri()])
    tmp.unlink()
    m = re.search(r'data-alturas="([^"]*)"', dom)
    return json.loads(html.unescape(m.group(1))) if m else []


def contar_paginas_pdf(pdf):
    return len(re.findall(rb"/Type\s*/Page(?![s\w])", Path(pdf).read_bytes()))


# ---------------------------------------------------------------- principal
def gerar(rel, base, saida, chrome, com_pdf=True):
    acss = assets_css()
    blocos = corpo(rel, base)
    with tempfile.TemporaryDirectory() as tmp:
        med = medir(blocos, chrome, tmp, acss)
    util = UTIL_BASE
    for tentativa in range(5):
        paginas = paginar(blocos, med, util)
        m = rel["meta"]
        frente = [capa(m), folha_rosto(m), pagina_resumo(rel)]
        sig = pagina_siglas(rel)
        if sig:
            frente.append(sig)
        n_titulos = sum(1 for b in blocos if b.titulo)
        n_sum = max(1, -(-n_titulos // SUMARIO_POR_PAGINA))
        contadas = len(frente) - 1 + n_sum        # contadas a partir da folha de rosto
        entradas, html_corpo = [], []
        for k, pg in enumerate(paginas):
            numero = contadas + k + 1
            pedacos = []
            for i, parte in pg:
                b = blocos[i]
                if b.titulo:
                    entradas.append((*b.titulo, numero))
                pedacos.append(html_bloco(b, parte))
            html_corpo.append(f'<section class="page">{rh(numero)}<div class="corpo">{"".join(pedacos)}</div></section>')
        doc = html_doc(rel, frente + paginas_sumario(entradas) + html_corpo, acss)
        saida.mkdir(parents=True, exist_ok=True)
        arq = saida / f"{nome_do_arquivo(rel['meta'])}.html"
        arq.write_text(doc, encoding="utf-8")
        alturas = conferir_paginas(chrome, arq)
        limite = PAGE_H - M_TOP - M_BOTTOM + 2
        estouro = [i for i, h in enumerate(alturas) if h > limite]
        if not estouro:
            break
        util -= 24
    else:
        falhar(f"Paginação não convergiu: folhas {estouro} passam da área útil.")
    erros = conferir.conferir_html(arq)
    if erros:
        print("Travas do HTML falharam:")
        for e in erros:
            print(f"  - {e}")
        sys.exit(1)
    total = len(re.findall(r'<section class="page', doc))
    if com_pdf:
        pdf = saida / f"{nome_do_arquivo(rel['meta'])}.pdf"
        rodar_chrome(chrome, ["--no-pdf-header-footer", "--virtual-time-budget=15000",
                              f"--print-to-pdf={pdf}", arq.as_uri()])
        n = contar_paginas_pdf(pdf)
        if n != total:
            falhar(f"O PDF saiu com {n} páginas e o HTML tem {total}. Algo quebrou a folha; confira o HTML.")
        print(f"PDF: {pdf} ({n} páginas)")
    print(f"HTML: {arq} ({total} folhas)")
    return arq


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json")
    ap.add_argument("--repo", help="raiz do repositório da entrega; o relatório vai para docs/entrega/<código>/")
    ap.add_argument("--saida", help="pasta de saída quando não houver --repo")
    ap.add_argument("--sem-pdf", action="store_true")
    a = ap.parse_args()
    fonte = Path(a.json).resolve()
    rel = json.loads(fonte.read_text(encoding="utf-8"))
    m = rel.setdefault("meta", {})
    if not m.get("codigo") or m["codigo"] == "auto":
        if not a.repo:
            falhar("Sem --repo não dá para numerar o código. Passe --repo ou defina meta.codigo.")
        m["codigo"] = proximo_codigo(a.repo, m.get("sigla_cliente") or slug_cliente(m.get("cliente", "")), ano(m["data"]))
    erros = conferir.conferir_json(rel, fonte.parent, a.repo)
    if erros:
        print(f"{len(erros)} trava(s) do conteúdo falharam:")
        for e in erros:
            print(f"  - {e}")
        sys.exit(1)
    chrome = achar_chrome()
    if not chrome:
        falhar("Chrome não encontrado. Rode scripts/preparar_maquina.py.")
    saida = Path(a.repo) / "docs" / "entrega" / m["codigo"] if a.repo else Path(a.saida or fonte.parent)
    gerar(rel, fonte.parent, saida, chrome, not a.sem_pdf)
    if a.repo:
        alvo = saida / "relatorio.json"
        if alvo.resolve() != fonte:
            alvo.write_text(json.dumps(rel, ensure_ascii=False, indent=2), encoding="utf-8")
        figs = fonte.parent / "diagramas"
        if figs.exists() and figs.resolve() != (saida / "diagramas").resolve():
            shutil.copytree(figs, saida / "diagramas", dirs_exist_ok=True)


if __name__ == "__main__":
    main()
