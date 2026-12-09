# Instalação, rollback, acesso e operação

Todas são seções de procedimento, no formato de runbook: pré-requisitos no topo,
um passo por item e o resultado esperado depois de cada passo. O porquê de cada
passo fica em "Como funciona", nunca dentro do procedimento.

## Instalação: depende do contrato

Pergunte antes de escrever quem instala no ambiente final.

- **O cliente instala sozinho.** A seção precisa bastar: pacote ou manifesto, comando,
  testes exigidos, as peças que não viajam no pacote e onde cadastrar cada uma.
- **Quem entregou instala.** A seção registra como foi instalado, com os mesmos passos, para
  o cliente repetir num ambiente novo.

Inclua sempre o ponto de restauração antes de implantar. Sem ele, o nível 2 do
rollback não tem para onde voltar.

```bash
# Salesforce: guardar o estado atual dos componentes do manifesto
sf project retrieve start -o <org> -x manifest/package.xml --target-metadata-dir restauracao
# Salesforce: implantar
sf project deploy start -o <org> -x manifest/package.xml
# produção: testes por classe (75 por cento por classe)
sf project deploy start -o <org> -x manifest/package.xml -l RunSpecifiedTests -t <ClasseTest>
```

Liste as peças que não vão por implantação, como segredo de credencial, menu de site
ou configuração por ambiente, com onde cadastrar e o que acontece se faltar.

## Rollback: três níveis, sempre que houver instalação

| Nível | Quando usar | O que faz | O que se perde |
|---|---|---|---|
| 1. Desligar sem desinstalar | a entrega atrapalha e precisa sumir agora | tira o acesso ou o ponto de entrada; tudo continua instalado | nada |
| 2. Voltar à versão anterior | a versão nova saiu com defeito | implanta de novo o ponto de restauração | o que a versão nova acrescentou |
| 3. Remover a entrega | o cliente decidiu não usar | remove os componentes marcados como novos no inventário | os dados dos objetos removidos, se não forem exportados antes |

A plataforma não desfaz uma implantação: voltar é implantar de novo o que estava lá.
No nível 3, a ordem importa, porque a plataforma recusa apagar componente em uso:
primeiro o nível 1, depois retirar o componente das telas, depois a remoção e por
fim as peças cadastradas à mão.

```bash
# Salesforce: remoção pelo inventário (manifesto vazio e lista de remoção)
sf project deploy start -o <org> -x manifest/vazio.xml --post-destructive-changes manifest/remocao.xml
```

Componente marcado como alterado no inventário não sai no nível 3: ele volta pelo
nível 2. Feche cada nível com uma conferência que diga em que estado a org ficou.

## Acesso: só papéis

Descreva o papel ("usuário do portal com o grupo X"), nunca a pessoa nem o login.
Dar, conferir e retirar, cada um como passo com resultado esperado. Em Salesforce,
atribua sempre o grupo de permissões, nunca o conjunto solto. Permissão nova vem
sempre por permission set, nunca por perfil.

## Operação: sempre

O que a equipe do cliente olha no dia a dia: onde aparece o erro (log, caso aberto,
fila de falhas), o que monitorar (rotina agendada, integração, limite de uso) e como
abrir chamado com quem entregou. Escreva como passos com resultado esperado.
