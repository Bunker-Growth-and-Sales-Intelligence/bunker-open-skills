# Os tipos de slide do deck de entrega

Além dos três tipos daqui (`foco`, `tela` e `de_para`), o roteiro usa os do motor de slides em `../../motor` (capa, divisor, lista,
fecho e os demais), com os mesmos campos de lá. A capa sem `foto` recebe a capa da casa.

```json
{
  "meta": {"titulo": "...", "fonte": "linha do rodapé", "classificacao": "Confidencial · uso do cliente"},
  "slides": [ {"tipo": "capa", "titulo": "Nome do projeto"}, {"tipo": "tela", ...}, ... ]
}
```

O título da capa é o nome do projeto ou da demanda. O subtítulo diz a natureza do documento:
deck de entrega de quê, para quem. O fecho é o agradecimento.

## `tela`

| campo | o que é |
|---|---|
| `titulo` | a frase que conclui o que a tela prova (obrigatório) |
| `imagem` | caminho do PNG ou JPEG, relativo à pasta do roteiro (obrigatório, menos no `par`) |
| `layout` | `lado` (padrão), `largo` ou `par` |
| `passo` | número grande acima do título, no `lado` ("03") |
| `notas` | até 3 frases; o número de cada uma aparece sobre o print |
| `marcadores` | um por nota, na mesma ordem: `[x, y]` vira número sobre o ponto, `[x, y, largura, altura]` vira caixa; tudo em % da imagem já recortada; `null` pula um número |
| `recorte` | `[x, y, largura, altura]` em px da imagem original |
| `legenda` | uma linha sob o print |
| `cinza` | `true` tira a cor do print |
| `dpr` | densidade da captura; o PNG com 144 dpi já é lido como 2 |

Os desenhos:

- `lado`: texto à esquerda, print à direita. Para recortes entre 0,8:1 e 2:1.
- `largo`: título numa linha, print na largura toda, notas numa faixa embaixo. Para faixas
  largas, como uma lista ou um cabeçalho de registro.
- `par`: `imagens` com dois objetos (`imagem`, `rotulo`, `recorte`, `cinza`, `marcadores`,
  `legenda`), lado a lado. Rótulos Antes e Depois por padrão; o segundo sai em preto.

## `foco` (o padrão desde 15/10/2026)

Só um título curto e o print, sem notas. É o desenho que um cliente aprovou depois de reprovar três versões com notas e moldura.

| campo | o que é |
|---|---|
| `titulo` | frase curta do que a tela mostra (obrigatório) |
| `imagem` | o print (obrigatório, menos com `lados`) |
| `recorte` | `[x, y, largura, altura]` em px do print; sem ele, vai a tela inteira |
| `borrar` | lista de `[x, y, largura, altura]` em px do print: nome de pessoa real |
| `lados` | dois objetos com `imagem`, `rotulo` e, se quiser, `recorte` e `borrar`: o de-para lado a lado |
| `dpr` | densidade da captura, padrão 2 |

- Sem `recorte`: a tela inteira na largura toda.
- Com `recorte`: o recorte grande e a miniatura da tela inteira no canto superior direito, com o recorte marcado.
- Com `lados`: um print de cada lado, com o rótulo em cima (o segundo em preto).

Como decidir e marcar o recorte: [recorte.md](recorte.md).

## `de_para`

| campo | o que é |
|---|---|
| `titulo` | o que a tabela prova (obrigatório) |
| `linhas` | de 1 a 8 linhas `[de, para, o que muda]`; o terceiro é opcional (obrigatório) |
| `colunas` | troca o cabeçalho "De, Para, O que muda" |
| `legenda` | uma frase sob o título |

Texto entre crases vira código, para nome de campo ou componente. Mais de 8 linhas, dois slides.

## Tamanhos de referência

| tipo | título | corpo | erro comum |
|---|---|---|---|
| `tela` | uma frase que conclui | o print recortado e até 3 notas de uma frase | tela inteira sem recorte; marcador que não bate com a nota |
| `tela` `par` | o que mudou, numa frase | a mesma cena dos dois lados, legenda curta | antes e depois de registros ou perfis diferentes |
| `de_para` | o que a tabela prova | até 8 linhas | tabela com 15 linhas num slide |

Quando a tela tem mais de três pontos a comentar, são dois slides do mesmo print com recortes
diferentes.
