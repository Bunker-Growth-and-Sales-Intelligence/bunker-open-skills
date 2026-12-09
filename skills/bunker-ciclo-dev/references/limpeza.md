# Catálogo de código sujo

Limpar o que a mudança toca. O resto vira commit `refactor(...)` separado ou
issue. Cada item: como achar e o que fazer. Depois de cada limpeza, os testes da
área rodam; se algum ficar vermelho, volta atrás.

| Sujeira | Como achar | O que fazer |
|---|---|---|
| Código morto | lint (não usado), `grep` sem chamada, cobertura zero | apagar; o git guarda |
| Código comentado | `grep -nE '^\s*(//|#|;)\s*\w+\(.*\)'` | apagar |
| Duplicado | mesmo bloco em dois lugares | extrair função com nome de negócio |
| Nome que não diz o que é | `x`, `tmp`, `data2`, `aux`, sigla interna | renomear para o que é e para que serve |
| Função longa | mais de uma tela, mais de um nível de abstração | extrair passos com nome |
| Número mágico | literal com significado de negócio no meio do código | constante nomeada ou Custom Metadata |
| Id fixo | `'001...'`, `'005...'`, e-mail ou URL de ambiente no código | consultar por nome de API, Custom Metadata ou Named Credential |
| Segredo no código | chave, token, senha | tirar já; Named Credential, cofre ou variável de ambiente; avisar o operador (segredo que vazou se troca) |
| Comentário que mente | comentário que descreve outro comportamento | corrigir ou apagar; comentário diz o porquê, nunca o quê |
| Print de depuração | `System.debug`, `print(`, `console.log`, `prn` sobrando | apagar ou trocar pelo log do projeto |
| TODO sem issue | `grep -rn 'TODO\|FIXME\|XXX'` | virar issue com link no comentário, ou fazer |
| Exceção engolida | `catch` vazio ou que só loga | tratar, propagar ou registrar o motivo |
| SOQL ou DML em laço | consulta dentro de `for` | consulta única fora do laço, mapa por id |
| Teste sem assert | teste que só executa | assert do comportamento com mensagem de negócio |
| Teste que depende de ordem ou de dado da org | `SeeAllData=true`, data fixa, ordem de execução | dado criado no próprio teste, `@TestSetup` |

## Configuração sem código (Zoho, Salesforce declarativo, jornadas)

Sem lint, conta-se pelo catálogo abaixo, antes e depois, no `lint_antes` e
`lint_depois` do diário.

| Sujeira | Como achar | O que fazer |
|---|---|---|
| Regra ou fluxo inativo esquecido | lista de regras pela API, filtro por inativo | desativado fica até o ok do dono para apagar; registrar por que existe |
| Duas regras fazendo a mesma coisa | regras do mesmo módulo e gatilho | juntar numa só |
| Campo sem uso | campo sem valor nos registros e fora de layout, regra e relatório | aposentar com o ok do dono |
| Nome de pessoa em agente, remetente, dono de regra ou organizador | listar remetentes, agentes, donos | trocar por nome de equipe |
| Nome que não diz o que é | "Workflow 3", "Teste", "Cópia de ..." | renomear para o que faz |
| Valor fixo de ambiente | e-mail, URL ou id de outra org escrito na regra ou na função | variável da org, conexão ou configuração |
| Função Deluge com `info` de depuração, código comentado ou bloco duplicado | ler o código exportado | o mesmo do catálogo de código acima |
| Recurso construído onde há nativo | comparar com o modelo nativo do módulo | trocar pelo nativo |

## Regras

- Limpeza não muda comportamento. Se mudar, é funcionalidade: volta ao portão 3.
- Renomear API de Salesforce já em produção quebra integração: não renomear,
  documentar a descrição.
- Lint contado antes e depois no diário de prova. Nunca piora.
