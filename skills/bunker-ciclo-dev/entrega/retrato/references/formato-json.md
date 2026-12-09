# Contrato do conteúdo (`relatorio.json`)

O conteúdo inteiro vive num JSON. O gerador faz a forma, e quem escreve não toca
em HTML. Em qualquer texto, `crases` viram código e `**negrito**` vira negrito.
`exemplo/relatorio-exemplo.json` passa em todas as travas e serve de molde.

```json
{
  "meta": {
    "titulo": "Nome da entrega",
    "cliente": "Nome do cliente",
    "sigla_cliente": "CLIENTE",
    "caso_ou_projeto": "00001234 ou nome do projeto",
    "autor": "Quem responde pela entrega",
    "data": "AAAA-MM-DD",
    "versao": "1",
    "codigo": "auto",
    "local": "São Paulo",
    "repositorio": "org/repo",
    "manifesto": "manifest/package.xml"
  },
  "resumo": ["parágrafo", "parágrafo"],
  "palavras_chave": ["termo", "termo"],
  "siglas": {"API": "Interface de programação de aplicações"},
  "glossario": {"termo": "definição"},
  "introducao": [ blocos ],
  "desenvolvimento": [ seções ],
  "consideracoes_finais": [ blocos ],
  "referencias": ["texto da referência"],
  "caderno": [ casos ]
}
```

`codigo: "auto"` numera pelo repositório. `manifesto` é opcional: quando existe, o
inventário precisa bater com ele item a item.

## Seção

```json
{"id": "instalacao", "titulo": "Instalação", "tipo": "procedimento",
 "blocos": [ ... ], "subsecoes": [ seções ]}
```

`tipo` é `explicacao`, `referencia` ou `procedimento`. Os ids obrigatórios estão em
[estrutura-nbr10719.md](estrutura-nbr10719.md).

## Blocos

| Bloco | Forma | Uso |
|---|---|---|
| parágrafo | `{"p": "texto"}` | prosa |
| título interno | `{"subtitulo": "texto"}` | rótulo em negrito, sem número, preso ao bloco seguinte |
| nota | `{"nota": "texto"}` | observação curta, com filete |
| lista | `{"lista": ["a", "b"]}` | itens sem ordem |
| comando | `{"cmd": "sf ..."}` | só em procedimento |
| tabela | `{"tabela": {"colunas": [], "larguras": [30, 70], "linhas": [[]]}}` | larguras em porcentagem; a tabela longa quebra repetindo o cabeçalho |
| o que foi construído | `{"construido": [{"id": "F1", "item": "", "descricao": ""}]}` | na introdução; é o que a rastreabilidade cobra |
| inventário | `{"inventario": {"repositorio": "", "itens": [{"nome": "", "tipo": "", "descricao": "", "situacao": "novo"}]}}` | `situacao` é `novo` ou `alterado` |
| qualidade | `{"cobertura": {"data": "AAAA-MM-DD", "total": 0, "aprovados": 0, "classes": [{"classe": "", "percentual": 0, "linhas": "x de y"}]}}` | uma execução só, com data |
| passo a passo | `{"pre": ["..."], "passos": [{"faca": "", "cmd": "", "esperado": ""}]}` | só em procedimento; `pre` e `esperado` obrigatórios |
| decisões de desenho | `{"decisoes": [{"decisao": "", "motivo": "", "alternativa": ""}]}` | nas considerações finais |
| figura | `{"figura": {"svg": "diagramas/contexto.svg", "legenda": ""}}` | só SVG do motor de diagramas; a numeração é automática |

## Caso de teste (Apêndice A)

```json
{"id": "CT-CAD-01", "objetivo": "", "pre": "", "dados": "",
 "passos": ["passo", "passo"], "esperado": "", "cobre": ["F1"]}
```
