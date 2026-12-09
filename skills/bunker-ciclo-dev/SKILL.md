---
name: bunker-ciclo-dev
description: O ciclo de desenvolvimento por portões com prova, do problema descrito ao pacote de entrega para o cliente, em qualquer pilha (Python, JavaScript, Salesforce, Zoho, Clojure, Swift, site) e também em configuração sem código. Você conta o problema e a skill conduz - abre pela issue, trabalha fora da produção, roda a suíte inteira antes de mexer, escreve o teste que falha pelo motivo certo, faz o mínimo para passar, ataca o próprio teste (desfazer e mutantes numa cópia), limpa o código que a mudança toca, roda tudo de novo, pede revisão independente e documenta. Um placar lê o diário de prova e só diz "pronto" com evidência em todos os portões. No fim sai o pacote de entrega - dois PDFs com o mesmo código RTE, o relatório técnico em A4 (instalação, rollback, operação e caderno de testes) e as telas em 16:9, com travas que barram prazo, preço, senha, nome proibido e texto com cara de IA. Use em "TDD", "implementa", "corrige esse bug", "refatora", "roda todos os testes", "está pronto para subir?", "ciclo de dev", "pacote de entrega", "relatório técnico", "deck com os prints", "caderno de testes" ou "plano de rollback".
argument-hint: "[issue-ou-alvo] [repositorio]"
---

# O ciclo de desenvolvimento, do problema à entrega

Uma skill para começar qualquer trabalho de sistema e saber, no fim, se ele está
pronto de verdade, com o material de entrega para o cliente já feito. Ela conduz a
ordem, cobra a prova de cada portão e gera os dois PDFs da entrega.

Você só precisa contar o problema. A skill pergunta o que é de negócio e decide o
técnico pelo jeito que a própria ferramenta recomenda.

## Vale para tudo, e por inteiro

Vale para **qualquer** mudança em sistema: código, configuração sem código (fluxo,
regra, layout, formulário, permissão, DNS), script, integração, site. Não existe
"isso é pequeno demais" nem "isso não tem teste".

Nenhum portão é pulado por decisão do agente. **Só o dono do trabalho abre mão** de
um pedaço, e a dispensa vai para o diário com as palavras dele e a data, no campo
`dispensas`. O placar mostra essas palavras no lugar da prova.

Quando a pilha não tem a ferramenta (um CRM sem framework de teste nem lint), o
portão se cumpre do outro jeito, e continua obrigatório: o teste vira **cenário
observável** (dispara pela API ou pela tela e confere o resultado gravado), o lint
vira a **contagem pelo catálogo** de `references/limpeza.md`, a suíte inteira vira o
**caderno de cenários** inteiro. Como fazer em cada pilha está em
`references/testes-por-pilha.md`.

A régua só cresce. Nunca relaxar teste, cenário ou lint para fechar entrega. Falha
de ambiente nunca vira defeito, e defeito nunca é chamado de falha de ambiente sem
prova (a mesma falha na linha de base).

## Skills irmãs, se você tiver

Estas moram no mesmo repositório público (`bunker-open-skills`). A skill funciona
sem elas; com elas, cada momento fica mais fundo.

| Momento | Skill | Para quê |
|---|---|---|
| Escolher o que fazer primeiro | `bunker-wsjf` | a fila em ordem de valor, urgência, risco e tamanho |
| O alvo é um **defeito** em Salesforce | `bunker-fix-bug` | o rito de defeito, do passo 0 ao deploy; esta skill cobra a prova de cada portão por cima |
| Gráfico de dado real no relatório | `bunker-pulse` | a forma certa para cada pergunta |
| Terminar o turno | `bunker-confetes-ou-perguntas` | confete se fechou, caixinha se falta decisão |

## O diário de prova

Toda mudança tem um `prova.json` na pasta de trabalho, fora do commit (no
`.git/info/exclude` ou numa pasta temporária). Caminho relativo dentro dele vale a
partir da pasta do próprio `prova.json`. Cada portão grava ali **na hora** o comando
rodado e a saída real copiada do terminal, nunca de memória e nunca resumida. O
formato está em `references/prova.md`.

```bash
python3 <skill>/scripts/placar.py prova.json
```

O placar sai com 1 enquanto faltar prova. "Pronto", "subir", "entregar" só depois de
ele sair com 0. Mostre o placar a quem pediu, antes de subir.

## Os portões, na ordem

### 0. Abrir: o alvo, a issue e a pergunta de negócio

1. Achar a issue (ou o chamado) e ler corpo, comentários e PRs. Sem issue, abrir uma
   com o problema, o comportamento esperado e como reproduzir.
2. Classificar o tipo: `defeito`, `funcionalidade`, `configuracao` (mudança sem
   código) ou `limpeza`.
3. Perguntar **só o que é de negócio**: a regra, o caso de borda que muda dinheiro,
   quem usa. Escolha técnica segue o padrão da ferramenta (o jeito que ela mesma
   recomenda).
4. Escrever na issue, antes do código, os comportamentos esperados em frases de
   negócio. Cada frase vira um teste.

### 1. Ambiente: nunca produção

- Branch nova a partir de `origin/main`, em worktree separado se houver outra frente
  na mesma pasta. Configuração sem repositório: exportar pela API o estado de antes
  (definição do fluxo, do campo, da função) para o diário; é o "git" dessa mudança e
  o caminho de volta.
- Salesforce: sandbox. Antes de editar componente existente, retrieve da produção e
  diff contra o main (drift). Produção do cliente só depois da homologação dele.
- Outros sistemas: ambiente de desenvolvimento, ou um registro e um contato internos
  marcados como teste. Nunca disparar para cliente de verdade para "ver se funciona".
- Serviço que roda da própria pasta: mutante e experimento numa cópia, nunca na pasta
  de onde o serviço sobe.
- Registrar `ambiente` no diário: `sandbox`, `preprod`, `homologacao`, `stage`,
  `desenvolvimento`, `local`, `copia` ou `scratch`. O placar recusa qualquer outro.
- Registrar `pilha` (`salesforce`, `zoho`, `python`, `javascript`, `clojure`,
  `swift`, `site`). Em `salesforce` o placar cobra cobertura e validate.

### 2. Linha de base: a suíte inteira antes de mexer

Rodar **todos** os testes do projeto (no Salesforce, todos os testes locais da org;
sem framework, o caderno de cenários inteiro da área) e gravar total e falhas. Sem a
linha de base não há como provar depois que uma falha já existia.

### 3. Vermelho: o teste antes do código

- Um teste por comportamento da issue, com nome e mensagem de assert que dizem a
  regra de negócio.
- Rodar no código de hoje e ver falhar **pelo motivo certo**: o assert do
  comportamento, não erro de compilação, import, permissão ou ambiente. Para função
  nova, um esqueleto vazio que devolve o valor neutro faz o teste falhar pela regra.
- Gravar a saída da falha. Teste que nunca falhou não prova nada.
- Configuração sem código: o "teste" é um **cenário observável**. Dispara o evento e
  confere o resultado gravado. Antes de configurar, o cenário falha; a saída da
  consulta vai no diário.
- Limpeza pura não tem vermelho: antes de mexer, testes de caracterização que fixam o
  comportamento de hoje, e eles passam. Vão no diário em `caracterizacao`.

### 4. Verde: o mínimo que passa

O menor código que deixa o vermelho verde. Nada além do que algum teste pede. Gravar
a saída.

### 5. Atacar o próprio teste

- Defeito e configuração: desfazer a mudança e ver o teste ou o cenário ficar
  vermelho de novo.
- Funcionalidade: mutantes numa cópia, um defeito de propósito por vez nas
  condições, limites e retornos da mudança. Mutante vivo é teste faltando: escrever o
  teste e repetir. Mutante equivalente (não muda o comportamento) se explica no
  diário, um por um.
- Sem ferramenta de mutação na pilha, use `scripts/mutar.py` (ver
  `references/mutacao-na-mao.md`).

### 6. Limpar o código sujo, com o verde segurando

- Rodar o lint da pilha e contar os achados **antes** de limpar. Sem lint, contar
  pelo catálogo de `references/limpeza.md`.
- Limpar o que a mudança toca: código morto, duplicado, nome que não diz o que é,
  função longa, número mágico, id fixo, comentário que mente, código comentado, print
  de depuração, TODO sem issue, segredo no código.
- Depois de cada limpeza, rodar os testes da área. Fica verde ou volta atrás.
- Limpeza fora do escopo vai em commit separado, `refactor(...)`, ou vira issue.
- Contar o lint **depois**. Nunca pode piorar.

### 7. A suíte inteira de novo

Rodar tudo outra vez, depois da última linha de código. O placar compara com a linha
de base: nenhuma falha nova e nenhum teste a menos. No Salesforce, também a cobertura
por classe tocada (75% é o piso da plataforma; mire 85%) e o `sf project deploy
validate` com os testes, com o id no diário. Havendo arquivo real do cliente (planilha,
payload), passe o código de verdade por ele.

### 8. Revisão independente

Pedir revisão do diff a um revisor que **não recebe a sua conclusão**: um subagente
com o diff e a issue, ou o `/code-review` do Claude Code. Cada achado vira correção
(volta ao portão 3) ou resposta com prova de que não procede. Achado aberto bloqueia
o placar.

### 9. Documentar e entregar

- **Commits** pequenos, cada um verde, mensagem `tipo(escopo): o que muda para quem
  usa`. Teste e código no mesmo commit quando nascem juntos.
- **Issue**: o vermelho, o verde, o placar e o que ficou de fora. É o diário que o
  relatório do cliente lê.
- **PR**: o porquê, como provar (os comandos), o placar. Fecha a issue.
- **README** quando a mudança altera como se usa, se instala ou se opera.
- **Pacote de entrega ao cliente**: os dois PDFs, gerados como em
  [entrega/GUIA.md](entrega/GUIA.md), com os caminhos no diário. Toda mudança que
  chega a um cliente é entrega. O que fica dentro de casa (ferramenta interna) registra
  `nao_se_aplica: motivo`, e a documentação continua obrigatória.

### 10. Subir: só com ordem

Merge, deploy e envio ao cliente só com ordem explícita de quem é dono do trabalho. A
pergunta de subida traz, sem ele precisar pedir: o ambiente usado, a linha de base e a
suíte inteira (e se as falhas já existiam), o teste com arquivo real e o placar.

## O pacote de entrega, em uma linha

```bash
python3 <skill>/entrega/scripts/pacote.py --retrato relatorio.json --paisagem telas.json --saida PASTA
```

Sai o par `RTE-<CLIENTE>-<ANO>-<SEQ> <nome>.pdf` (relatório técnico, A4) e
`... (telas).pdf` (16:9), com o mesmo código nas duas capas. As travas rodam antes: se
uma falha, nenhum dos dois sai. O método inteiro está em
[entrega/GUIA.md](entrega/GUIA.md). Um exemplo pronto, gerado com esta skill, está em
`exemplos/ciclo-dev/` do repositório.

## A marca e os nomes

- A marca mora em `marca/`: `marca.json` (nome, entidade, site, cores, fonte), os
  logos, a capa e a fonte. Trocar ali troca nos dois PDFs.
- Nome de cliente ou pessoa que não pode sair no material vai em
  `nomes-proibidos.txt`, um por linha. O pacote reprova os dois arquivos quando acha um.

## Regras que valem o ciclo inteiro

- Teste por comportamento, com mensagem de assert que explica a regra. Cobertura é
  consequência, nunca meta.
- Nada de dado fictício para **provar** ao cliente: teste usa fixture; a prova ao
  cliente usa a tela e o dado real do ambiente de homologação.
- Comando longo (suíte inteira, validate) roda em segundo plano, e o resultado entra
  no diário quando chega.
- Portão só se pula com a dispensa do dono, em `dispensas`, com as palavras dele e a
  data. O agente não escreve "não se aplica" em portão: o placar recusa.

## O que esta skill não faz

- Não sobe nada sozinha e não decide regra de negócio.
- Não roda teste por conta do placar: o placar só confere o que foi registrado.
- Não envia o pacote: quem entrega olha os dois PDFs e envia.

## Partes

```
SKILL.md                  este arquivo: o ciclo e os portões
references/               prova.md, limpeza.md, testes-por-pilha.md, mutacao-na-mao.md
scripts/placar.py         lê o prova.json e diz o que falta
scripts/mutar.py          mutação numa cópia, para qualquer pilha com teste local
scripts/test_*.py         testes; test_entrega.py roda os do pacote também
entrega/GUIA.md           o método do pacote de entrega
entrega/scripts/pacote.py gera os dois PDFs juntos
entrega/retrato/          o relatório técnico em A4
entrega/paisagem/         as telas em 16:9
entrega/motor/            o motor de slides e de gráficos que o paisagem usa
marca/                    logos, capa, fonte e marca.json
nomes-proibidos.txt       nomes que não podem sair no material
```
