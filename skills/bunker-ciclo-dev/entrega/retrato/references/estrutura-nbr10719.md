# Esqueleto do relatório (ABNT NBR 10719)

O relatório segue a NBR 10719 inteira, com os nomes da norma. As normas de apoio
são a NBR 6027 (sumário), a NBR 6024 (numeração progressiva), a NBR 6028 (resumo) e
a NBR 6023 (referências). Onde a norma pede travessão, por exemplo em
"APÊNDICE A – Título", vale a regra de pontuação da casa e entram dois-pontos.

## Ordem

| Parte | Elemento | Obrigatório | O que leva |
|---|---|---|---|
| Pré-textual | Capa | sim | Foto fixa da marca, logo, o nome da entidade (`entidade` em `marca/marca.json`) logo abaixo, "Relatório técnico de entrega", título da entrega, subtítulo fixo, cliente, caso ou projeto, autor, data e versão |
| Pré-textual | Folha de rosto | sim | Entidade, código RTE, CONFIDENCIAL, título, natureza do documento, cliente, caso ou projeto, autor, versão, local e ano (o `local` de `marca/marca.json`, quando `meta.local` não diz outro) |
| Pré-textual | Resumo | sim | Parágrafos que sintetizam o relatório e as palavras-chave (NBR 6028) |
| Pré-textual | Lista de siglas | se houver sigla | Montada a partir de `siglas`; toda sigla usada precisa estar lá |
| Pré-textual | Sumário | sim | Seções com a página real, calculada na paginação |
| Textual | 1 Introdução | sim | Objetivo da entrega e a tabela "O que foi construído" (itens F1, F2...) |
| Textual | 2 Desenvolvimento | sim | As seções abaixo |
| Textual | 3 Considerações finais | sim | Decisões de desenho (decisão, motivo, alternativa descartada) e a remissão ao playbook de adoção |
| Pós-textual | Referências | sim | Repositório, PRs, caso, documentos de origem e o relatório anterior, se houver |
| Pós-textual | Glossário | automático | Só os termos de `glossario` que aparecem no texto |
| Pós-textual | Apêndice A: Caderno de testes | sim | Casos no formato da ISO/IEC/IEEE 29119-3 |
| Pós-textual | Apêndice B: Rastreabilidade | sim | Item construído e os casos que o provam |

## As seções do desenvolvimento

O `id` é o que as travas procuram. O tipo segue o Diátaxis: cada seção é só
explicação, só referência ou só procedimento.

| id | Título | Tipo | Quando entra |
|---|---|---|---|
| `como-funciona` | Como funciona | explicação | sempre. Regras de comportamento e diagramas; o porquê dos passos fica aqui |
| `onde-esta` | Onde está | referência | sempre. Repositório, branch ou tag, e a org quando a entrega for Salesforce |
| `inventario` | Inventário | referência | sempre. Componentes por repositório, cada um marcado como novo ou alterado |
| `qualidade` | Qualidade automatizada | referência | quando houver testes automatizados. Resultado e cobertura de uma execução com data |
| `instalacao` | Instalação | procedimento | quando houver o que instalar. Escrita no modo do contrato: o cliente instala sozinho, ou quem entregou registra como instalou |
| `rollback` | Rollback | procedimento | sempre que houver instalação, com as subseções `nivel-1`, `nivel-2` e `nivel-3` |
| `acesso` | Acesso | procedimento | quando houver permissão a dar. Só papéis, nunca pessoas |
| `operacao` | Operação | procedimento | sempre. Onde ver erro, o que monitorar, como abrir chamado com quem entregou |
| `validacao` | Validação | referência | sempre. Papéis, dados e ambiente para testar, e remissão ao Apêndice A |

## Forma (o gerador já aplica)

- Folha A4, margens de 3 cm em cima e à esquerda e de 2 cm embaixo e à direita.
- Seção primária em caixa alta e negrito, começando em folha nova. Secundária em
  negrito, terciária em itálico, todas numeradas pela NBR 6024.
- As folhas são contadas a partir da folha de rosto, e o número só aparece a partir
  da introdução, no canto superior direito.
- Cabeçalho corrido: logo, "Relatório técnico de entrega, confidencial" e o número.
- Figura com legenda numerada embaixo. Tabela longa quebra repetindo o cabeçalho.
