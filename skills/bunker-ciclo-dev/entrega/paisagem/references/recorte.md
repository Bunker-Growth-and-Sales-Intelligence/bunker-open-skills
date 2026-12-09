# O método do print: capturar, decidir, recortar e conferir

Este é o padrão dos decks de entrega desde 15/10/2026. Ele saiu de três reprovações de um cliente nos decks de um portal
(cards cortados, pedaço de outro componente, fundo escurecido de janela, recorte onde a frase
pedia a tela inteira) e do deck refeito que o cliente aprovou. Quem decide o recorte é quem monta o deck, olhando o
print; os scripts só gravam a decisão e acertam o pixel.

## O caso que criou a regra

Os recortes reprovados tinham quatro causas, medidas com o cliente:

1. coordenadas lidas numa folha de contato a 25% com grade, às vezes no quadro errado da folha;
2. conferência também em miniatura;
3. recorte como padrão, e tela inteira como exceção;
4. a trava só media a letra, e um recorte errado com letra grande passava nela.

No chat, a caixa da conversa rola sozinha até o fim, e o print pegou a resposta sem a pergunta.

## 1. Capturar

- **Densidade 2, janela de 1440 x 900.** Um print por clique que muda a tela: aviso, janela aberta, recusa do
  formulário, registro gravado. O clique que não muda nada sai depois, pelo `repetidos.py`.
- **Uma história por vez, com dado fictício**, como um usuário testando: cliente pessoa física, empresa com sócios,
  o ciclo da proposta, o perfil que só consulta.
- **Chat: rolar até a pergunta ficar no topo** antes do print, para pergunta e resposta saírem juntas. Resposta longa
  ganha um segundo print, rolado até o fim.

## 2. Decidir, print a print

| O print mostra | Vai como |
|---|---|
| página, lista, ficha, painel de avisos, conversa do chat | tela inteira |
| janela (modal), etapa de assistente, card específico | recorte do elemento, com a miniatura da tela inteira |
| a frase do título fala da página ("a tela inicial", "a ficha") | tela inteira, mesmo com letra pequena |
| clique que não mudou a tela | fora do deck |

Para decidir, olhe os prints de quatro em quatro, cada um com 1440 px de largura (`folhas.py prints`). Folha com
quadro menor que isso, ou com grade, está proibida.

## 3. Recortar

```bash
python3 scripts/anotar.py decisoes.json PRINTS/ arquivo.png 222 172 1777 640          # card: respiro de 14 px
python3 scripts/anotar.py decisoes.json PRINTS/ arquivo.png 300 356 1700 855 --justo  # janela: corta na borda
python3 scripts/anotar.py decisoes.json PRINTS/ arquivo.png inteira
python3 scripts/anotar.py decisoes.json PRINTS/ arquivo.png fora
```

- A coordenada é a da imagem como ela aparece a quem olha (2000 px de largura; no quadro da folha, vezes 2).
- O ajuste encosta cada lado na linha de maior contraste a até 40 px da marca. Quem marca escolhe o elemento.
- **Janela sobre fundo escurecido: `--justo`**, sem respiro. Qualquer margem traz pedaço da tela de trás.
- **Lista que passa da tela: `--sem-ajuste`**, terminando na borda de uma linha, nunca no meio do texto.
- **Etapa de assistente vazia** começa abaixo do menu: o aviso verde da etapa anterior deixa um pedaço do menu à vista.

## 3a. Conversa longa: um print por troca, nunca uma fatia por altura

O caso que criou a regra: num deck de chat de 01/11/2026, o print alto da conversa inteira (o cartão do chat com as 61
conversas do caderno) foi fatiado em pedaços de 540 px. Cada fatia cortava no meio de uma linha, mostrava as colunas vazias dos
lados e levava um título («… · 7 de 12») que não dizia o que o pedaço mostrava. As travas passaram (mediam só tamanho e
margem) e o cliente reprovou o material inteiro.

- **A imagem alta da conversa inteira não é fonte de recorte.** O slide mostra uma troca: a mensagem da pessoa e a resposta do
  chat, inteiras, rolada até a mensagem ficar no topo (como em [captura.md](captura.md)). Resposta mais alta que a caixa ganha um
  segundo slide, rolado até o fim, com o título dizendo que é a continuação («… · parte 2 de 3»).
- **O corte termina na borda real de uma mensagem** (uma faixa de fundo), nunca no meio de uma linha. A conferência mede isso
  em todo recorte e em todo print de densidade 1 (uma fatia, nunca a tela de verdade): a primeira e a última linha de pixels
  têm de ser de uma cor só; letra na borda reprova o slide. A tela inteira capturada em densidade 2 termina onde a janela
  termina, como o usuário a vê, e não é medida.
- **O slide é o `foco` com `recorte`: a troca em grande e a tela inteira em miniatura** com a marca de onde está o zoom (o
  desenho que o cliente chamou de «padrão FIFA» em 03/11/2026). A tira da conversa sozinha, sem a tela, e a tela inteira em
  grande com a troca pequena foram as duas reprovadas. Numa conversa capturada inteira num print alto, a tela da miniatura é
  composta como o usuário a veria rolada até a troca (cabeçalho, painéis dos lados como estão no topo, a troca no meio, a caixa
  de mensagem embaixo): é o que a tela mostra naquela posição, não uma fatia.
- **Caderno de conversas no deck:** entram as trocas que provam o critério de cada conversa (as falas que as regras conferem),
  com o título dizendo o que a troca mostra; a conversa inteira fica no caderno do repositório, com o print por SHA.

## 3b. O título afirma o que o print mostra

Antes de montar, confira título e print par a par: o que o título afirma tem de estar visível no print, de preferência no
centro dele. Um slide de continuação diz isso no título. Um gerador de roteiro que repete o título da conversa em todos os
pedaços dela está errado: cada slide tem o seu.

## 3c. Deck gerado por script é conferido como qualquer outro

A trava mede tamanho e borda; ela não sabe se o print mostra o que o título diz. A conferência slide a slide do passo 6
(`folhas.py slides deck.pdf`) é obrigatória também quando o roteiro sai de um script e tem centenas de slides: nenhum slide
vai ao cliente sem ter sido olhado. Com muitos slides, divida as folhas entre revisores, cada um com a lista do que reprova.

## 4. Borrar nome de pessoa real

Quem opera o sistema aparece em aviso ("Modificado por"), em lista de vendedor e em histórico. Rode o
`achar_nomes.swift` (OCR do macOS) em todos os prints, ponha as caixas em `borrar` e confira no slide: nome
partido em duas linhas escapa do OCR.

## 5. Montar

O slide é o `foco`: só um título curto e o print (ver [slides.md](slides.md)). O recorte vai grande, com a
miniatura da tela inteira no canto superior direito e o recorte marcado em laranja. O de-para usa `lados`, um print
de cada lado. A medida reprova recorte com letra abaixo de 11 px; nesse caso, mostre a tela inteira.

Deck grande: as imagens entram com 256 cores, e `FOCO_DENS=1.4` reduz a densidade. Acima de 25 MB, o deck vai
por link no OneDrive com acesso só para quem recebe o e-mail, e o PDF original não é mexido.

## 6. Conferir

Renderize e olhe cada slide de quatro em quatro, cada um com 1280 x 720 (`folhas.py slides deck.pdf`), conferindo
os quatro lados de cada recorte: nada cortado, nada de outro componente, nada da tela de trás. O que falhar volta
ao passo 3 e o deck é gerado de novo.
