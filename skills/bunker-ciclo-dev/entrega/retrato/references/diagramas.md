# Diagramas

Os diagramas entram como SVG, em preto, branco e cinzas, na fonte da marca. As peças se diferenciam por
traço, preenchimento e peso, nunca por cor. O que é externo à entrega fica
tracejado, e a peça entregue leva traço grosso. Figura de tela não entra.

## Quais entram

| Diagrama | Responde | Entra quando |
|---|---|---|
| Contexto (C4, nível 1) | quem usa a entrega e com que sistemas ela conversa | sempre |
| Componentes (UML) | que peças foram construídas e como dependem umas das outras | a entrega tem código |
| Classes (UML) | que dados a entrega cria e como eles se relacionam | a entrega cria objeto ou tabela |
| Sequência (UML) | o que acontece, em ordem, numa ação do usuário | há fluxo com integração ou várias etapas |
| Implantação (UML) | onde cada peça roda e por qual canal elas se falam | há instalação ou integração externa |
| Estados (UML) | por quais situações um registro passa | há campo de situação com regra |

## Como gerar

Qualquer ferramenta que exporte SVG serve. Dois caminhos que rodam no terminal:

```bash
dot -Tsvg contexto.dot -o diagramas/contexto.svg          # Graphviz
drawio -x -f svg -o diagramas/contexto.svg contexto.drawio # draw.io instalado
```

Olhe o diagrama antes de pôr no relatório: seta passando por cima de caixa e texto
cortado não são pegos pela trava. Para destacar a peça entregue, use traço mais
grosso e rótulo em negrito.

Nomes de classes, objetos e integrações vêm do código. O encadeamento (quem chama
quem) também precisa ser conferido no código antes de entrar no relatório.
