# Retrato: o relatório técnico de entrega

Guia da parte retrato do pacote de entrega técnica (ver o [GUIA.md](../GUIA.md)). O pacote sai pelo
`scripts/pacote.py` da raiz, que gera este relatório junto com as telas em paisagem e com o mesmo código; o
`gerar_relatorio.py` daqui gera só o retrato, para ensaio.

Toda entrega termina com este relatório. Ele é gerado por quem fez a
entrega, no momento em que ela passa ao cliente para validar, e fica guardado no
repositório da entrega. Quando a demanda veio por caso, ele também vai anexado
ao caso. A skill só gera o documento: quem entrega é que envia ao cliente.

O relatório descreve a entrega como ela foi feita, numa instância única. Se a
entrega mudar depois, sai um relatório novo, que cita o anterior nas referências.

## Antes de tudo: a máquina

```bash
python3 scripts/preparar_maquina.py
```

O script confere Python, Chrome, draw.io, Graphviz e a fonte Schibsted Grotesk e
mostra o comando de instalação do que faltar, para Mac, Windows e Linux. Ele não
instala nada sozinho. Instalar é decisão de quem usa a máquina, então peça
licença antes de rodar qualquer comando de instalação.

## O que o relatório nunca traz

As travas reprovam o conteúdo que trouxer qualquer um destes itens:

- estado da entrega, andamento, pendência ou bloqueio;
- escopo, nem dentro nem fora: o texto fala só do que foi entregue;
- prazo, data futura, preço, cotação ou orçamento;
- placar, coluna de status, Passou/Falhou ou assinatura;
- a história do trabalho, como correções da rodada ou retrabalho;
- metáfora (é documento técnico);
- evidência de tela (as figuras são só diagramas em SVG);
- login, e-mail ou nome de pessoa real nos acessos (descreva o papel);
- senha, chave ou token, nem em comando;
- LGPD e plano de rollout. A adoção pelos usuários é o playbook de adoção, que
  é outro serviço, e as considerações finais apenas apontam para ele.

## O método, na ordem

1. **Levantar a entrega nas fontes.** São elas o repositório (PRs e diff), o histórico
   de configuração do sistema, o próprio sistema e os documentos do pedido (ata,
   especificação, chamado). Ver
   [references/fontes.md](references/fontes.md). Nada vem de memória.
2. **Perguntar quem instala.** Depende do contrato. Se for o cliente, a seção de
   instalação precisa bastar sozinha. Se for quem entrega, a seção registra como foi
   instalado, para o cliente repetir.
3. **Ler o código antes de escrever cada resultado esperado.** Onde a leitura não
   concluir, pergunte.
4. **Desenhar os diagramas** em SVG, com a ferramenta que você tiver (draw.io,
   Graphviz, Mermaid). A skill escolhe quais entram. Ver [references/diagramas.md](references/diagramas.md).
5. **Escrever o conteúdo** em `relatorio.json`, no contrato de
   [references/formato-json.md](references/formato-json.md), seguindo o esqueleto
   de [references/estrutura-nbr10719.md](references/estrutura-nbr10719.md). O
   caderno de testes segue [references/caderno-29119.md](references/caderno-29119.md),
   e instalação, rollback e operação seguem
   [references/instalacao-rollback-operacao.md](references/instalacao-rollback-operacao.md).
6. **Revisar o texto** com `revisao-texto/`: o detector de estruturas de IA, a
   lista de nomes proibidos e a segunda passada, que julga cada parágrafo sozinho.
7. **Gerar.** As travas rodam antes e depois do HTML. Se alguma falha, nada sai.

```bash
python3 scripts/gerar_relatorio.py relatorio.json --repo CAMINHO_DO_REPO
```

O relatório vai para `docs/entrega/RTE-<CLIENTE>-<ANO>-<SEQ>/` do repositório,
com `relatorio.json`, o PDF e o HTML com o nome `RTE-<CLIENTE>-<ANO>-<SEQ> <nome da entrega>`
(o título até os dois-pontos, por exemplo `RTE-CLIENTE-2026-001 Leitor de documentos.pdf`) e a pasta `diagramas/`.
O código é numerado sozinho a partir dos relatórios que já estão lá.

## As travas

`scripts/conferir.py` roda dentro do gerador e também pode rodar sozinho:

- estrutura NBR 10719 completa, com as seções obrigatórias do desenvolvimento;
- um tipo de texto por seção (explicação, referência ou procedimento, à maneira
  do Diátaxis): passo a passo e comando só aparecem em procedimento;
- todo procedimento abre com os pré-requisitos, e todo passo tem o resultado esperado;
- se houver instalação, o rollback existe e tem os três níveis;
- todo item de "O que foi construído" tem ao menos um caso de teste, e todo caso
  cobre um item que existe;
- o inventário bate com o manifesto do pacote (`meta.manifesto`), quando há manifesto;
- toda classe do inventário tem linha de cobertura, quando há resultado de testes,
  e o resultado traz a data da execução;
- toda sigla usada tem definição;
- a lista do "nunca", segredo, travessão, meia-risca e ponto médio;
- no HTML, texto com cara de IA de peso 3, conferido pela revisão de texto; se a revisão
  não rodar ou não for encontrada, a trava reprova. O trecho em código (o nome técnico
  entre crases e o comando) fica fora dessa conferência, como no Markdown;
- a paginação converge (nenhuma folha passa da área útil) e o PDF tem o mesmo
  número de páginas que o HTML.

## Como escrever

Português do Brasil, sempre. Nome técnico (classe, campo, comando) vai entre crases e
fica em tabela. A prosa fala a língua de quem opera. A primeira pessoa é "nós", nunca
"a gente". Sem emoji, sem travessão com espaços. A revisão de texto manda na prosa: quando
uma regra de estrutura pedir uma frase que ela reprova, reescreva até as duas passarem.

## Depois de gerar: o envio e o registro

Está no [GUIA.md](../GUIA.md): o envio leva os dois arquivos do pacote.

## Partes do retrato

- `scripts/`: o gerador, as travas, a checagem da máquina e os testes das travas
  (`python3 -m unittest test_conferir -v`, na pasta scripts).
- `revisao-texto/`: detector de estruturas de IA, lista de nomes proibidos e segunda
  passada por parágrafo. O modo de uso está em `revisao-texto/GUIA.md`.
- A capa e os logos ficam em `marca/`, na raiz da skill.
- `exemplo/relatorio-exemplo.json`: um relatório fictício que passa em todas as travas,
  para conferir a instalação da skill numa máquina nova.
- [references/licoes-de-campo.md](references/licoes-de-campo.md): os erros que já
  saíram em documento enviado a cliente e a trava que hoje impede cada um.
