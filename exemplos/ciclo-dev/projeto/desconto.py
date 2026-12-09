"""Desconto progressivo do carrinho da Loja Exemplo."""

MINIMO_PARA_DESCONTO = 500
DESCONTO = 0.05


def valor_com_desconto(total):
    """A partir de R$ 500 o carrinho ganha 5%."""
    if total >= MINIMO_PARA_DESCONTO:
        return round(total * (1 - DESCONTO), 2)
    return total


def valor_do_carrinho(itens):
    total = 0
    for preco, quantidade in itens:
        total = total + preco * quantidade
    return valor_com_desconto(round(total, 2))
