# Exemplo do ciclo, do problema à entrega

Um caso pequeno e completo da skill `bunker-ciclo-dev`, rodado de verdade em 09/12/2026.

**O problema:** a Loja Exemplo dá 5% de desconto a partir de R$ 500,00, e o carrinho de
exatamente R$ 500,00 saía sem desconto ([issue.md](issue.md)).

**O que a skill fez, portão por portão:**

1. Linha de base: os 3 testes que já existiam, todos verdes.
2. Vermelho: o teste do carrinho de R$ 500,00 falhou pela regra (`500 != 475.0`).
3. Verde: `>` virou `>=`.
4. Ataque: desfazer a correção deixou o teste vermelho de novo; 8 mutantes, todos pegos.
5. Limpeza: 3 itens do catálogo (um print de depuração e dois números mágicos) viraram 0.
6. Revisão independente ([revisao.txt](revisao.txt)): o revisor achou um carrinho de
   7 x R$ 32,05 + R$ 275,65 que soma R$ 500,00, mas dá 499,99999999999994 em ponto
   flutuante e ficava sem desconto. Virou teste vermelho, depois verde (soma arredondada
   a centavos), e mais um mutante vivo virou teste.
7. Suíte inteira: 7 testes, todos verdes.
8. Placar: `python3 ../../skills/bunker-ciclo-dev/scripts/placar.py prova.json` diz PRONTO.
9. Pacote de entrega: os dois PDFs desta pasta, com o mesmo código RTE-EXEMPLO-2026-001.

| Arquivo | O que é |
|---|---|
| `projeto/` | o código e os testes, como ficaram |
| `prova.json` | o diário de prova que o placar lê |
| `mutantes.json` | os mutantes da rodada final |
| `entrega/relatorio.json`, `entrega/telas.json` | o conteúdo dos dois PDFs |
| `telas/` | as telas do carrinho, antes e depois, geradas com o valor que o código devolve |
| `RTE-EXEMPLO-2026-001 Desconto do carrinho.pdf` | o relatório técnico em A4 |
| `RTE-EXEMPLO-2026-001 Desconto do carrinho (telas).pdf` | as telas em 16:9 |

Para gerar o pacote de novo, nesta pasta:

```bash
python3 ../../skills/bunker-ciclo-dev/entrega/scripts/pacote.py --retrato entrega/relatorio.json --paisagem entrega/telas.json --saida .
```
