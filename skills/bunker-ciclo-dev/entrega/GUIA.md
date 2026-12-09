# O pacote de entrega técnica

Toda entrega termina com dois arquivos, que saem sempre juntos:

| Arquivo | Formato | O que leva | Nunca leva |
|---|---|---|---|
| **retrato** | A4, PDF | o relatório técnico: o que foi construído, instalação, rollback, operação, decisões, o caderno de testes **inteiro** com o resultado de cada caso, e a rastreabilidade | print de tela (as figuras são só diagramas) |
| **paisagem** | 16:9, PDF | as telas do que foi entregue, como o usuário vê: os casos completos e **uma conversa por cenário principal**, um print por troca | o caderno inteiro em print |

Os dois levam **o mesmo código** (`RTE-<CLIENTE>-<ANO>-<SEQ>`) na capa, e cada um diz
que o outro existe:
- o retrato tem a linha «Acompanha» na capa e na folha de rosto;
- o paisagem traz o código no rótulo da capa e «acompanha o relatório técnico de mesmo
  código» no pé.

Tudo sai só em PDF.

## Antes de tudo: a máquina

```bash
python3 retrato/scripts/preparar_maquina.py
python3 paisagem/scripts/preparar_maquina.py
```

Os dois conferem Python, Pillow, Chrome e a fonte, e mostram o comando do que faltar.
Eles não instalam nada: instalar programa é decisão de quem usa a máquina. Para
conferir uma máquina nova, gere o exemplo:

```bash
python3 scripts/pacote.py --retrato retrato/exemplo/relatorio-exemplo.json --paisagem exemplo/telas.json --saida /tmp/pacote
```

## O método, na ordem

1. **Levantar a entrega nas fontes:** o repositório, o histórico de configuração do
   sistema e os documentos do pedido. Nada vem de memória. Ver
   [retrato/references/fontes.md](retrato/references/fontes.md).
2. **Escrever o retrato** em `relatorio.json`, seguindo o
   [retrato/GUIA.md](retrato/GUIA.md). Ele cobre o esqueleto NBR 10719, o caderno de
   testes no molde da ISO 29119, instalação e rollback, e os diagramas em SVG. O
   caderno vai inteiro, cada caso com o seu resultado, sem print.
3. **Tirar os prints no sistema real, como o usuário vê, e escrever o paisagem** em
   `telas.json`, seguindo o [paisagem/GUIA.md](paisagem/GUIA.md):
   - Escolher o que entra: os casos completos e uma conversa por cenário que o
     cliente reportou. Conversa parecida repetida só deixa o arquivo gigante.
   - Usar o slide `foco`.
   - Recortar na borda real do elemento, e nunca fatiar print alto por altura.
   - O título de cada slide diz o que aquele print mostra. Ver
     [paisagem/references/recorte.md](paisagem/references/recorte.md).
4. **Gerar o pacote.**

   ```bash
   python3 scripts/pacote.py --retrato relatorio.json --paisagem telas.json --repo CAMINHO_DO_REPO
   ```

   - O código sai do `meta.codigo` do relatório, ou de `--codigo`, ou é o próximo
     livre em `docs/entrega/` do repositório.
   - As travas dos dois arquivos rodam antes. Se uma falha, **nenhum dos dois** sai.
   - O pacote vai para `docs/entrega/<código>/` do repositório, ou para `--saida`.
   - Quando o retrato e a capa do paisagem dão nomes diferentes à entrega, sai um
     aviso: use um nome só.
5. **Conferir o paisagem slide a slide, antes de qualquer envio.** As travas medem
   tamanho, margem e letra, mas não sabem se o print mostra o que o título diz.
   - Gere as folhas de leitura com
     `python3 paisagem/scripts/folhas.py slides "<código> <nome> (telas).pdf"`.
   - Divida as folhas entre revisores (subagentes). Cada um recebe a lista do que
     reprova: borda no meio do texto; título sem relação com o print; letra ilegível;
     miniatura que não marca o pedaço certo; nome real de pessoa no print; id técnico
     à vista do cliente.
   - Corrija o que voltar e gere de novo.
   - **Depois disso, quem entrega olha e aprova o envio.** A skill não envia nada.

## Recorte no centro, miniatura ao lado

Quando o print do slide é um recorte, ele cresce até ocupar a área útil abaixo do
título e fica no centro dela. Ao lado fica a tela inteira em miniatura, com o pedaço
recortado marcado em laranja e a legenda «Tela inteira». Recorte largo e baixo
estreita a miniatura para ganhar largura.

Tela inteira com letra pequena não entra quando o título fala de um número ou de uma
mensagem: vai o recorte ampliado do ponto. Quando o print já é a tela toda, a
miniatura não aparece.

## As travas, nos dois arquivos

Reprovam o pacote inteiro, sem gerar nenhum dos dois:
- prazo, data futura, próxima fase, preço, cotação ou orçamento;
- status, pendência, bloqueio, andamento, placar de teste («passou», «falhou») ou
  assinatura;
- escopo, dentro ou fora, e a história do trabalho («corrigimos», «nesta rodada»);
- login, e-mail, senha, chave, token ou ID de org: descreva o papel, nunca a pessoa;
- nome da lista `nomes-proibidos.txt`, na raiz da skill (ou de `--nomes`);
- travessão e meia-risca;
- texto com cara de IA de peso 3, pelo detector de `retrato/revisao-texto`.

No paisagem, também reprovam: print que passa da margem ou invade o rodapé; recorte
com letra abaixo de 11 px no slide; recorte que corta uma linha de texto na borda.

No retrato, também reprovam: estrutura NBR incompleta; procedimento sem pré-requisito
ou passo sem resultado esperado; item construído sem caso de teste; sigla sem
definição; paginação que não converge.

O detalhe de cada trava está nos dois GUIA.md.

## Como escrever

Português do Brasil, com acentos. A primeira pessoa é «nós», nunca «a gente». Nome
técnico vai entre crases, e o trecho em código não dispara a trava. O título do slide
conclui o que a tela prova, como «A linha abaixo da meta aparece em vermelho». Sem
emoji.

## Depois de gerar: o envio

Quem entrega envia, e o envio só sai com a ordem dessa pessoa.

- **Um e-mail por entrega**, curto: assunto `<Entrega> | documentação de entrega |
  DD/MM/AAAA`; corpo com o que é e os dois arquivos.
- **Anexos:** os dois PDFs. Arquivo acima de 25 MB vai por link, com acesso de leitura
  só para quem recebe o e-mail.

## Partes

```
scripts/pacote.py        o pacote: código, travas dos dois, retrato e paisagem na mesma pasta
scripts/test_pacote.py   testes do pacote (precisa do Chrome para gerar)
exemplo/telas.json       o paisagem do exemplo, par do retrato/exemplo/relatorio-exemplo.json
retrato/                 o relatório técnico em A4: gerador, travas, revisão de texto
paisagem/                as telas em 16:9: slide foco, recorte, miniatura, de-para, travas, folhas
motor/                   o motor de slides (deck_texto) e de gráficos (pulso) do paisagem
```

Os testes de cada parte rodam na pasta dela (`python3 -m unittest discover`), e todos
juntos pelo `scripts/test_entrega.py` da raiz da skill.
