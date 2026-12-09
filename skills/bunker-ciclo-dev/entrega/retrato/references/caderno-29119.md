# Caderno de testes (Apêndice A) e rastreabilidade (Apêndice B)

O caderno segue a ISO/IEC/IEEE 29119-3, a norma de documentação de teste, sucessora
da IEEE 829. Cada caso traz identificador, objetivo, pré-condições, dados, passos e
resultado esperado. Não há coluna de status nem campo para marcar resultado: quem
testa devolve o resultado por e-mail, com o identificador do caso.

## Como escrever cada caso

- **Identificador:** prefixo da área e número, por exemplo `CT-CAD-01`.
- **Objetivo:** uma frase com o que o caso prova.
- **Pré-condições:** o que precisa existir antes. Se depende de outro caso, cite o id.
- **Dados:** os valores exatos que a pessoa digita ou escolhe.
- **Passos:** o que a pessoa faz, na ordem, pela tela e pela configuração normal.
- **Resultado esperado:** o que a pessoa vê, na língua dela. Ele sai da leitura do
  código, nunca da memória do desenho.
- **Cobre:** os itens de "O que foi construído" que o caso prova.

## O corte

Entra no caderno o que o usuário final reproduz sozinho. O caminho que só um
desenvolvedor reproduz fica com os testes automatizados, que aparecem na seção de
qualidade: forçar falha por dentro, quebrar credencial de propósito, montar dado
artificial, rodar código anônimo.

## O que costuma faltar

| Área | O que testar |
|---|---|
| Limites de identificador | documento ou código com tamanho a mais, a menos, com pontuação, com letra |
| Sessão e retomada | sessão vencida com a tela aberta, recarregar a página, duas abas |
| Acesso negado | sem a permissão a opção some e o servidor recusa; uma pessoa não vê o que é de outra |
| Entrada suja | vazio, só espaços, texto muito longo, acentuação, ordem destrutiva |
| Estado vazio | registro sem filhos, lista sem resultado, primeiro acesso |

## Rastreabilidade

O Apêndice B é montado sozinho: cada item de "O que foi construído" e os casos que
o provam. A trava reprova item sem caso e caso que cobre item inexistente.
