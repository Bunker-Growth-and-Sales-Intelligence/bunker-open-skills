---
nome: revisão de texto do relatório técnico de entrega
uso: tirar estrutura de texto gerado por IA, barrar nomes proibidos e julgar cada parágrafo sozinho
---

# Texto humano: tirar a assinatura de maquina

Um padrao usado uma vez e retorica. O mesmo padrao cinco vezes na mesma pagina
e assinatura de maquina. Esta skill trabalha sobre **estrutura sintatica**. Trocar
palavra deixa o texto igual, e a lista de "palavras que IA usa" que circula por
ai leva a caca ao lugar errado.

A pergunta de revisao e sempre a mesma: **uma pessoa escreveria essa frase
falando com outra pessoa?** Se a resposta for "so num texto", reescreva.

## Como rodar

```bash
python3 scripts/revisar_textos.py CAMINHO
python3 scripts/revisar_textos.py . --ext md,html
python3 scripts/revisar_textos.py . --peso 3          # so o que quase sempre soa automatico
python3 scripts/revisar_textos.py . --min 3           # so arquivo com 3+ achados
python3 scripts/revisar_textos.py . --md relatorio.md
python3 scripts/revisar_textos.py . --json            # para encadear em script
```

O detector conta e pontua. **Ele nao proibe: quem decide e quem escreve.** Texto
bom pode ser sinalizado, porque as vezes o padrao e exatamente o efeito desejado
naquela frase. O relatorio e entrada para decisao humana.

## Os pesos

Peso 3 quase sempre soa automatico e costuma sair. Peso 2 e suspeito quando
repete. Peso 1 so incomoda por densidade, e uma ocorrencia isolada normalmente
fica.

## O catalogo

O detalhe de cada padrao, com exemplo real e a reescrita sugerida, esta em
[references/padroes.md](references/padroes.md). Resumo:

| Peso | Padrao | Marca |
|---|---|---|
| 3 | Antitese negada | Nega X para afirmar Y |
| 3 | Ausencia retorica | "nao e falta de X, e falta de Y" |
| 3 | Negacao tripla | Tres "sem" em sequencia |
| 3 | "nao apenas X, mas Y" | Escalada retorica |
| 3 | Aforismo de fechamento | Sentenca de efeito colada no fim |
| 2 | Transformacao ritual | "deixa de ser X e passa a ser Y" |
| 2 | Conector "E aqui que" | Emenda que aponta pra propria estrutura |
| 2 | Triplete nominal | Tres substantivos com artigo repetido |
| 2 | Paralelismo com "cada" | "cada X..., e cada Y..." |
| 2 | Titulo de palavras-frase | "Fundacao. Governanca. IA." |
| 2 | Pergunta autorrespondida | Pergunta e resposta coladas |
| 1 | Muleta "vira" | "virar" como atalho de transformacao |
| 1 | "em vez de" recorrente | Contraste por substituicao virou formula |
| 2 | Afirmacao verificavel sem fonte | Numero com %, R$, lei ou resolucao sem link nem "segundo" por perto |

Junto vao tres regras de estilo da casa, que o detector trata igual: emoji em
qualquer lugar, "a gente", e travessao cercado de espacos.

## Tom de voz: o segundo eixo

A assinatura de maquina e estrutural, e por isso o catalogo acima procura sintaxe. Tom de
voz e outra pergunta sobre o mesmo paragrafo: o texto pode ser humano e ainda assim nao
soar da Bunker. O detector responde as duas.

As regras de tom saem do brandbook da marca, e so entra o que
esta proibido la por escrito:

| Peso | Regra | De onde vem |
|---|---|---|
| 3 | Verbo de incerteza | "Na Bunker, nos afirmamos". Fora "acho que", "talvez", "pode ser que" |
| 2 | Diminutivo inseguro | "dar uma olhadinha" tira autoridade da frase |
| 2 | Metafora de decomposicao | A marca fala em construcao e seguranca: alicerce, terreno firme, estrutura |
| 2 | Superlativo de anuncio | A comunicacao busca autoridade, e nao entretenimento |

Nao entra lista de "palavra que soa mal", que e justamente o erro que esta skill combate.
O que entra e regra escrita de marca, com a secao do brandbook atras dela.

O caso que originou a regra da metafora: um painel de status
perguntava "a fila esta apodrecendo?". Estrutura impecavel, e fora da familia de analogia
da marca. Virou "a fila esta envelhecendo?".

## O que o detector nao faz

Ele acha estrutura. Sentido fica com quem le, e por isso texto vazio e bem
escrito passa limpo. Em HTML
ele ignora header, footer, nav e mega-menu, senao um achado de menu apareceria
em todas as paginas do site, e ignora blocos de FAQ, onde pergunta seguida de
resposta e o formato correto e alimenta o schema `FAQPage`. Pelo mesmo motivo
ignora qualquer bloco marcado `class="pergunta-resposta"`: e o caso do painel de
grafico, em que o metodo da casa manda escrever a pergunta e responde-la no titulo.

Falsos positivos conhecidos: lista de tres itens quando o conteudo realmente tem
tres itens, e "em vez de" em comparacao tecnica legitima.

## A armadilha mais comum

A antitese negada e viciante porque parece afiada. E de longe o achado mais
frequente em texto nosso, inclusive em texto revisado por quem conhece esta
lista de cor. Ao reescrever, o teste e simples: apague a metade negativa e leia so o
que sobrou. Se a frase continuar de pe, a metade negativa era enfeite.

## Nomes que não podem sair

Nome de cliente, de pessoa ou de projeto interno que não pode aparecer no material
vai no arquivo `nomes-proibidos.txt`, na raiz da skill, um por linha. Quem usa a skill
preenche; ele sai vazio. O pacote de entrega lê esse arquivo e reprova o retrato e o
paisagem quando algum nome aparece no texto, sem diferença de maiúscula ou acento.

Ditado e transcrição erram nome com frequência. Quando um nome tiver uma grafia certa,
confira na fonte (o cadastro do cliente, o contrato) antes de escrever.

## Fontes: conferir e linkar antes de publicar

Numero, aliquota, prazo, lei e resolucao sao o que o leitor mais confere, e o que mais
derruba a credibilidade quando esta errado. Por isso a revisao de fonte e uma etapa
propria, e nao um detalhe de estilo.

1. **Toda afirmacao verificavel tem fonte nomeada.** Numero com %, valor em R$, prazo,
   lei, resolucao, ato, decreto, portaria, estatistica de mercado.
2. **A fonte e aberta e conferida no momento da revisao.** Lembrar que "saiu na Receita"
   nao vale. Abre a pagina, acha o trecho, confere o numero.
3. **Existindo pagina oficial, o texto linka para ela na propria frase.** Receita
   Federal, Planalto, gov.br, Diario Oficial, site do fabricante. Citar sem linkar obriga
   o leitor a procurar, e ele nao procura: desconfia.
4. **Fonte que nao abre, ou que nao diz o que o texto diz, derruba a frase.** Ela sai, ou
   vira "segundo X" com o X que de fato disse.
5. **O relatorio de revisao lista cada afirmacao e o status:** conferida com link,
   conferida sem link disponivel, ou nao conferida. Texto com "nao conferida" nao sai.

O detector ajuda na etapa 1: o padrao "Afirmacao verificavel sem fonte" lista as frases
com %, R$ ou norma que nao tem link nem atribuicao na frase, na anterior ou na seguinte.
Ele nao abre a fonte; quem abre e quem revisa.

O caso que originou a regra (26/09/2026): o artigo sobre reforma tributaria e formacao de
precos citava o Ato Conjunto RFB/CGIBS nº 4, a Resolucao CGIBS 14/2026, a LC 214/2025 e a
Resolucao CGSN 186/2026, com aliquota e prazo. Todas tinham pagina oficial, e nenhuma frase
linkava para ela.

## Regras de estilo que valem para todo texto

- Sem emoji, em nenhum lugar.
- Nunca "a gente". Use "nos" ou reescreva.
- Sem travessao cercado de espacos.
- Sem apelido: nome completo.
- Nome de cliente ou pessoa que não pode sair vai em `nomes-proibidos.txt`. Grafia de nome se confere na fonte.
- Numero solto nao vale nada. Todo numero publicado precisa de fonte conferida, e de link quando a fonte e publica.

## A segunda passada: cada paragrafo sozinho

O detector acha estrutura sintatica. Ele passa limpo em frase bem construida que nao diz
nada, e por isso existe uma segunda passada, obrigatoria em texto que vai para cliente.

```bash
python3 scripts/extrair_paragrafos.py caminho.html
```

O script devolve cada paragrafo isolado, numerado. Julgue **um por vez, sem ler os
outros**, e de preferencia em leituras independentes. Tres perguntas por paragrafo:

1. Da para entender sem nada antes dele?
2. Algum numero ou referencia depende de algo que o leitor nao tem?
3. Sobra palavra que nao muda o sentido?

O caso que criou esta regra, num documento de entrega real:

> Lista restrita recusa valor de fora. Tres vezes um valor foi gravado sem conferir a
> lista e quebrou.

Sintaxe correta, zero achados no detector, e ilegivel. O "tres vezes" era a experiencia
de quem escreveu durante a construcao; o leitor nunca soube disso. Quem le pode ter
pulado direto para aquele paragrafo, ou estar relendo semanas depois.

A pergunta que resume a passada: **se alguem abrisse o documento exatamente nesse
paragrafo, entenderia?**

