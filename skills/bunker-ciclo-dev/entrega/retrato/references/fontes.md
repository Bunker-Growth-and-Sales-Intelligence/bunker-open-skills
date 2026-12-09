# De onde sai o conteúdo

Tudo o que o relatório afirma sai de uma fonte, nunca de memória.

| Fonte | O que dá | Como ler |
|---|---|---|
| Repositório | o que foi feito: PRs, diff, manifesto, testes | `gh pr list --state merged`, `git log`, `git diff <base>..<entrega>` |
| Histórico de configuração | o que mudou na configuração e quem mudou, inclusive o que não está no repositório | `sf data query -q "SELECT CreatedDate, CreatedBy.Name, Section, Display FROM SetupAuditTrail ORDER BY CreatedDate DESC" -o <org>` |
| Sistema | o estado real: componentes, permissões, cobertura de testes | `sf project retrieve start`, `sf apex run test --code-coverage`, consultas por Tooling API |
| Documentos | levantamento, ata, especificação do cliente | a pasta compartilhada do projeto, pelo conector que você tiver |
| Chamado ou issue | o pedido original e os anexos dele | a ferramenta de chamados do projeto |

## Regras

- **Número sai de uma execução só, com data.** Contagem de testes, cobertura e
  quantidade de componentes vêm do mesmo levantamento e aparecem num lugar só.
- **Componente na org e fora do repositório** entra no inventário e é apontado a quem
  entregou antes de gerar. A divergência não vai para o texto.
- **Valor de lista restrita** é conferido na org antes de aparecer em caso de teste.
- Depois de gerado, o relatório fica em `docs/entrega/<código>/` do repositório e, se
  a demanda veio por caso, também anexado ao caso.
