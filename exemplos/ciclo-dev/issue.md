# Carrinho de exatamente R$ 500 não ganha o desconto de 5%

**Regra de negócio:** a partir de R$ 500 o carrinho ganha 5% de desconto.

**O que acontece:** um carrinho de R$ 500,00 sai por R$ 500,00. Um de R$ 500,01 sai com desconto.

**Comportamentos esperados (cada um vira teste):**

1. Carrinho de exatamente R$ 500,00 paga R$ 475,00.
2. Carrinho de R$ 499,99 continua pagando cheio.
3. Carrinho acima de R$ 500 continua com 5%.

Tipo: defeito. Pilha: python. Ambiente: local.

**Achado da revisão independente (09/12/2026):** um carrinho de 7 x R$ 32,05 + R$ 275,65 soma
R$ 500,00, mas a soma em ponto flutuante dá 499,99999999999994 e o desconto não entrava.

4. O carrinho que soma exatamente R$ 500,00 ganha 5%, mesmo com centavos.
5. Um carrinho de R$ 499,60 continua pagando cheio.
