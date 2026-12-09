"""Gera a tela do carrinho com o valor que a função devolve de verdade."""
import importlib.util, sys
def carregar(caminho):
    spec = importlib.util.spec_from_file_location("m", caminho); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def brl(v): return ("R$ " + f"{v:,.2f}").replace(",", "X").replace(".", ",").replace("X", ".")
mod = carregar(sys.argv[1]); saida = sys.argv[2]
itens = [("Cadeira de escritório", 350.00, 1), ("Apoio para os pés", 75.00, 2)]
subtotal = sum(p * q for _, p, q in itens)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    total = mod.valor_do_carrinho([(p, q) for _, p, q in itens])
desconto = round(subtotal - total, 2)
linhas = "".join(f'<tr><td>{n}</td><td class="q">{q}</td><td class="v">{brl(p*q)}</td></tr>' for n, p, q in itens)
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;background:#f3f3f3;font-family:Helvetica,Arial,sans-serif;color:#1a1a1a}}
.janela{{margin:40px;background:#fff;border:1px solid #d9d9d9;border-radius:6px;padding:36px 44px;width:1432px;box-sizing:border-box}}
h1{{font-size:30px;font-weight:600;margin:0 0 6px}} .sub{{color:#666;font-size:19px;margin:0 0 28px}}
table{{width:100%;border-collapse:collapse;font-size:22px}} td{{padding:16px 0;border-bottom:1px solid #eee}}
td.q{{text-align:center;width:120px;color:#555}} td.v{{text-align:right;width:220px}}
.resumo{{margin-top:26px;margin-left:auto;width:560px;font-size:22px}}
.resumo div{{display:flex;justify-content:space-between;padding:10px 0}}
.desc{{color:{'#1b7a3a' if desconto else '#999'}}}
.total{{border-top:2px solid #1a1a1a;margin-top:8px;font-size:28px;font-weight:700}}
.botao{{margin-top:30px;background:#111;color:#fff;font-size:22px;padding:18px 34px;border-radius:6px;display:inline-block}}
</style></head><body><div class="janela"><h1>Seu carrinho</h1><p class="sub">Loja Exemplo · desconto de 5% a partir de R$ 500,00</p>
<table>{linhas}</table>
<div class="resumo"><div><span>Subtotal</span><span>{brl(subtotal)}</span></div>
<div class="desc"><span>Desconto de 5%</span><span>{('- ' + brl(desconto)) if desconto else 'não aplicado'}</span></div>
<div class="total"><span>Total</span><span>{brl(total)}</span></div></div>
<div class="botao">Finalizar compra</div></div></body></html>'''
open(saida, "w", encoding="utf-8").write(html)
print(subtotal, total, desconto)
