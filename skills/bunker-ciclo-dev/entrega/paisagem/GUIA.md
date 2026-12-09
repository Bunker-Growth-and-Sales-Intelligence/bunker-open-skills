# Paisagem: as telas da entrega

Guia da parte paisagem do pacote de entrega técnica (ver o [GUIA.md](../GUIA.md)). O pacote sai pelo
`scripts/pacote.py` da raiz, que gera este arquivo junto com o retrato e com o mesmo código; o `montar.py` daqui
gera só o paisagem, para ensaio. Tudo sai só em PDF.

O deck que acompanha uma entrega e mostra ao cliente, tela por tela, o que foi entregue. O
foco é a imagem: o print entra grande, recortado no componente, e o texto só diz onde olhar.

## O que não é daqui

| Preciso de | Onde |
|---|---|
| o relatório técnico em A4, sem print, que sai junto com este | [../retrato/GUIA.md](../retrato/GUIA.md) |
| apresentação comercial, de marketing ou de parceria | outra ferramenta |
| gráfico de dado real | a skill `bunker-pulse`, do mesmo repositório |

O paisagem usa o motor de slides em `../motor`: registra os tipos `tela`, `foco` e `de_para` nele
(`deck_texto.registrar`), e a moldura, a marca, a capa, o fecho e a saída em PDF são os de lá. A marca vem de
`marca/`, na raiz da skill.

## Antes de tudo: a máquina

```bash
python3 scripts/preparar_maquina.py
```

Confere Python, Pillow, Chrome e as skills vizinhas, e mostra o comando de instalação do que
faltar, para Mac, Windows e Linux. Ele não instala nada: peça licença antes de rodar qualquer
comando de instalação. Para conferir uma máquina nova, gere o exemplo:

```bash
python3 scripts/montar.py exemplos/exemplo.json --saida /tmp/deck-entrega
```

## O método, na ordem

1. **Tirar os prints na org real, como o usuário vê.** Perfil e idioma do usuário final, nunca
   o Setup. Antes e depois são a mesma tela e o mesmo registro. Capture em alta definição. Ver
   [references/captura.md](references/captura.md).

   **Deck de cenário ("configurar do zero", passo a passo): todo passo é feito pela tela.** O
   registro nasce do clique de verdade na tela que o usuário usa, nunca pelo DOM, por API, por
   script ou por "Fazer login como" o cliente. Se a tela não deixa fazer o passo (campo que não
   aparece, assistente que trava, marca que só o administrador liga por fora), o passo vira
   achado: issue aberta, cenário parado ali, e o deck mostra o achado como achado. Nunca se
   contorna e se apresenta como feito. Ver o caso de 21/10/2026 em
   [references/licoes-de-campo.md](references/licoes-de-campo.md).
2. **Decidir, print a print, se vai recortado ou inteiro, olhando o print em tamanho real.**
   Página, lista, ficha e chat vão inteiros; janela, etapa de assistente e card vão recortados na
   borda real do elemento, com `scripts/anotar.py`. Nunca recortar por porcentagem lida em miniatura.
   Conversa longa vai uma troca por slide (pergunta e resposta inteiras), cortada na borda da mensagem;
   nunca fatiar o print alto por altura, e o título de cada slide diz o que aquele print mostra.
   O método completo, da captura à conferência, está em [references/recorte.md](references/recorte.md),
   e o slide padrão é o `foco` (só título curto e print).
3. **Escrever a espinha, uma frase por slide.** O título conclui o que a tela prova.
4. **Montar o roteiro** em JSON, com os tipos de [references/slides.md](references/slides.md).
   Para achar as coordenadas dos marcadores, gere com `DECK_GRADE=1`, que desenha uma grade de
   10% sobre cada print (nunca no deck entregue).
5. **Gerar.** As travas rodam antes, a conferência do slide e do print depois. Se alguma
   falha, nada é gravado e a lista do que corrigir sai na tela.

```bash
python3 scripts/montar.py roteiro.json --saida PASTA [--nome deck-entrega]
```

A pasta de saída é obrigatória: o deck vai para onde quem gera mandar. Imagem com caminho
relativo é lida da pasta do roteiro.

6. **Olhar cada slide em resolução de leitura** (`pdftoppm -r 144 -png deck-entrega.pdf p`) antes de entregar,
   e conferir os quatro lados de cada recorte. A conferência mede tamanho; recorte errado com letra
   grande passa nela, e só o olho pega. A folha de contato em miniatura não serve para isso.

## O que o deck nunca traz

`scripts/travas.py` reprova o roteiro com qualquer um destes itens, na mesma régua do retrato:

- prazo, data futura, próxima fase ou próximos passos;
- preço, cotação ou orçamento;
- status, pendência, bloqueio, andamento, placar de teste ou assinatura;
- escopo, dentro ou fora: o deck mostra o que foi entregue;
- a história do trabalho ("corrigimos", "nesta rodada");
- login, e-mail ou senha, chave ou ID de org: descreva o papel, nunca a pessoa;
- travessão e meia-risca;
- texto com cara de IA de peso 3, pelo detector de `../retrato/revisao-texto`;
- nome da lista `nomes-proibidos.txt`, na raiz da skill.

Nome técnico vai entre crases (`` `Status__c` ``): o trecho em código não dispara a trava.
Nome de pessoa real não entra no texto nem no print; borre antes de capturar. Id técnico também não entra no print:
nada de coluna de Id do registro, Id customizado ou chave externa, nem o bloco de informações do sistema. Para lista,
use ou crie uma visão de lista só com colunas de negócio; para ficha, recorte o bloco que carrega a informação.

## As travas do print

A conferência mede cada print no slide e reprova o que passa da margem, invade o rodapé,
falha ao carregar, fica com a letra da tela abaixo de 16 px ou corta uma linha de texto na borda
de cima ou de baixo (o corte feito por altura, e não na borda da mensagem). Ela não sabe se o recorte pegou o
elemento certo, nem se a frase pedia a tela inteira: essas duas decisões são de quem olha o print
(ver [references/recorte.md](references/recorte.md)). Print ampliado gera só um aviso, porque vai
sair borrado.

## Como escrever

Português do Brasil, com acentos. O título conclui, como em "A linha abaixo da regra aparece
em vermelho"; "Tela de conferência" só anuncia. Até três notas por tela, uma frase cada, com
o nome do que se olha em negrito. A primeira pessoa é "nós". Sem emoji.

## Partes do paisagem

```
scripts/montar.py            roteiro para PDF, com travas e conferência (o pacote chama este)
scripts/entrega.py           registra os tipos no motor da deck-copilot e põe a capa da casa
scripts/deck_tela.py         o slide `tela`: recorte, embutir, marcadores, três desenhos e a medida do print
scripts/deck_foco.py         o slide `foco`, o padrão: título curto, print inteiro, recorte com miniatura ou lado a lado
scripts/anotar.py            grava a decisão de recorte de cada print e acerta a borda
scripts/folhas.py            folhas de 2x2 em tamanho de leitura, dos prints e dos slides
scripts/repetidos.py         os cliques que não mudaram a tela, para ficarem fora
scripts/achar_nomes.swift    acha nome de pessoa real nos prints (OCR do macOS), para borrar
scripts/de_para.py           o slide `de_para`
scripts/travas.py            o que nunca entra no texto
scripts/preparar_maquina.py  o que falta na máquina, sem instalar nada
scripts/test_entrega.py      testes (python3 -m unittest test_entrega -v, na pasta scripts)
assets/capa.jpg              a capa da casa, a mesma do retrato
exemplos/                    um deck fictício que passa em todas as travas, com tela sintética
references/                  tipos de slide, captura, recorte do print e lições de campo
```
