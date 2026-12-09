# O diário de prova (`prova.json`)

Um arquivo por mudança, na pasta de trabalho e fora do commit. Cada portão grava
o comando e a **saída real** copiada do terminal, no momento em que roda. Datas
em ISO (`2026-12-08T11:30:00`).

```json
{
  "alvo": "Pedido com quilo decimal entra pelo EDI",
  "tipo": "defeito | funcionalidade | configuracao | limpeza",
  "repo": "pedidos-salesforce",
  "branch": "feat/edi-quilo-decimal",
  "ambiente": "sandbox | preprod | homologacao | stage | desenvolvimento | local | copia | scratch",
  "pilha": "salesforce | zoho | python | javascript | clojure | swift | site",
  "dispensas": [{"portao": "revisao", "palavras": "as palavras do dono, sem resumir", "quando": "2026-12-08T15:00:00"}],
  "portoes": {
    "linha_de_base": {"comando": "...", "total": 120, "falhas": ["LegadoTest.x"], "quando": "..."},
    "caracterizacao": [{"teste": "...", "saida": "Pass"}],
    "vermelho": [{"teste": "EdiPedidoTest.aceitaQuiloDecimal", "comando": "...",
                  "saida": "Expected: 1.5, Actual: 1", "motivo_certo": true}],
    "verde":    [{"teste": "EdiPedidoTest.aceitaQuiloDecimal", "comando": "...", "saida": "Pass"}],
    "ataque": {"desfeito_fica_vermelho": true,
               "mutantes": {"mortos": 9, "vivos": 1, "vivos_explicados": ["por que nao muda nada"]}},
    "limpeza": {"lint_antes": 14, "lint_depois": 3, "itens": ["o que foi limpo"]},
    "suite_inteira": {"comando": "...", "total": 121, "falhas": ["LegadoTest.x"], "quando": "...",
                      "cobertura": {"EdiPedido": 91}, "validate_id": "0Af..."},
    "revisao": {"quem": "subagente sem a minha conclusao", "achados": 2, "abertos": []},
    "documentacao": {"issue": "https://github.com/...", "commits": ["feat(edi): ..."],
                     "pacote_entrega": ["/abs/RTE-...-retrato.pdf", "/abs/RTE-...-paisagem.pdf"]}
  }
}
```

## O que o placar recusa

| Portão | Recusa quando |
|---|---|
| ambiente | fora da lista (`sandbox`, `preprod`, `homologacao`, `stage`, `desenvolvimento`, `local`, `copia`, `scratch`), ou tipo fora de `defeito`, `funcionalidade`, `configuracao`, `limpeza` |
| linha_de_base | ausente, sem comando, total, data ou lista de falhas |
| vermelho | nenhum, teste sem nome, sem a saída, ou falhou pelo motivo errado. Em `limpeza`, cobra `caracterizacao` no lugar |
| verde | algum teste que ficou vermelho não aparece verde |
| ataque | defeito ou configuração sem desfazer e ver vermelho; funcionalidade sem mutantes; nenhum mutante morto; vivo sem explicação |
| limpeza | sem contagem de lint (ou do catálogo, sem lint) antes e depois, ou piorou |
| suite_inteira | ausente, sem os quatro campos, falha que não estava na linha de base, menos testes, ou data anterior à linha de base. Em `pilha: salesforce`, classe abaixo de 75% ou sem `validate_id` |
| revisao | ausente, sem dizer quem, ou achado em aberto |
| documentacao | sem issue, sem commits, pacote que não são dois PDFs que existem, ou `nao_se_aplica` sem motivo |

| dispensas | dispensa de portão que não existe, sem as palavras do dono ou sem data ISO |

## Dispensa: só o dono abre mão

Um portão ausente do diário passa só se houver dispensa válida para ele: as
palavras do dono copiadas da conversa, sem resumir, e a data. O placar mostra
essas palavras no lugar da prova. A dispensa cobre a **falta** do portão; se o
portão foi registrado, ele é conferido normalmente, e um achado registrado não
some por causa de dispensa. O agente nunca escreve `nao_se_aplica` em portão: o
placar recusa.

Qualquer campo no tipo errado (texto onde vai número, data fora do ISO) reprova
o portão com "formato invalido", sem quebrar o placar.

`pacote_entrega` é a lista dos dois PDFs (retrato e paisagem), absolutos ou
relativos à pasta do `prova.json`, ou `nao_se_aplica: motivo` para o que não
chega a cliente nenhum.
