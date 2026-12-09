# Lições de campo

Cada item já saiu em documento enviado a cliente ou quase saiu. Ao lado, a trava
ou a regra que hoje impede o erro.

| O que aconteceu | O que impede hoje |
|---|---|
| Um caderno mandou testar uma tela que só dois administradores de quem entregou abriam. Nenhum usuário do cliente tinha acesso | A seção de validação descreve os papéis, e quem entrega confere que um usuário do cliente com aquele papel alcança cada caso |
| O resultado esperado de vários casos foi escrito de memória. Uma auditoria achou cinco defeitos, e três estavam descritos como comportamento correto | O resultado esperado sai da leitura do código |
| A suíte automatizada passava inteira e o componente de tela não abria para ninguém | Antes de passar ao cliente, quem entrega abre a tela e roda o caderno uma vez |
| Um valor foi gravado em lista restrita sem conferir os valores válidos, duas vezes | Valor de lista restrita é conferido na org antes de entrar em caso de teste |
| O documento listava 36 componentes e anexava o pacote antigo, com 27 | O inventário é conferido contra o manifesto |
| O mesmo documento dizia 134 testes numa seção e 112 em outra | Número sai de uma execução só, com data, e aparece num lugar |
| A tabela de cobertura media cinco classes, e o inventário tinha nove | Toda classe do inventário precisa ter linha de cobertura |
| O critério de aceitação falava em "cinco áreas", e o caderno tinha oito | O caderno não tem critério de contagem, e a rastreabilidade é montada sozinha |
| A regra de estrutura do caderno pedia frases que a revisão de texto reprovava | A revisão de texto manda na prosa |
