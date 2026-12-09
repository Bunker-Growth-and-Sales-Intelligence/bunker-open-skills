# Mutação na mão

Quando a pilha não tem ferramenta de mutação (Clojure, Swift) ou ela é lenta
demais, o script `scripts/mutar.py` faz o mesmo: copia o projeto inteiro (sem
`.git`, `node_modules` e caches) para uma pasta temporária, aplica um defeito de
propósito por vez no arquivo, roda o comando de teste na raiz da cópia e conta
quem sobreviveu. Apex não roda teste local: ver o fim desta página.

## Escolher os mutantes

Mutar só o que a mudança tocou. Um mutante por decisão:

- condição invertida ou trocada por `False`/`True`;
- limite deslocado (`<` vira `<=`, `> 0` vira `>= 0`);
- retorno trocado por vazio, nulo ou constante;
- linha de efeito apagada (a gravação, o envio, o `add`);
- operador trocado (`+` por `-`, `and` por `or`).

## Rodar

```bash
python3 <skill>/scripts/mutar.py \
  --raiz . \
  --arquivo src/pkg/placar.py \
  --mutantes mutantes.json \
  --teste "python3 -m pytest -q" \
  --tempo 600
```

- `mutantes.json` é uma lista de pares `["trecho original", "trecho mutado"]`.
  O trecho original tem que aparecer **uma vez só** no arquivo; se aparece
  mais, o script para e pede mais contexto.
- O comando de teste usa caminho **relativo** à raiz. Caminho absoluto para o
  projeto original testaria o original, e o script recusa.
- Antes de mutar, roda o original. Vermelho ali, para.
- Mutante que estoura `--tempo` conta como morto, e aparece à parte.
- O projeto original **nunca** é alterado.

## Apex

No Salesforce, a "cópia" é a sandbox: um deploy por mutante, teste da classe, e
o deploy do original no fim, conferido com `git diff` limpo. Anotar cada mutante
no diário de prova.

## Ler o resultado

- **Morto**: algum teste ficou vermelho. Bom.
- **Vivo**: nenhum teste percebeu. Ou falta teste (escrever, ver vermelho no
  mutante, verde no original) ou o mutante é equivalente (não muda o
  comportamento), e aí se explica em `vivos_explicados`.
