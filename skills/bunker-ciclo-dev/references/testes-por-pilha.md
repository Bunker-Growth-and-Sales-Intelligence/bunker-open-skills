# Testes, cobertura, lint e mutação por pilha

Antes de usar o comando daqui, procurar o do próprio repo (README, `package.json`,
`Makefile`, `deps.edn`, CI em `.github/workflows`). **O do repo prevalece**: é ele
que o CI roda.

## Salesforce (Apex, LWC, Flow)

| Para quê | Comando |
|---|---|
| Suíte inteira da org | `sf apex run test --test-level RunLocalTests --code-coverage --result-format human --wait 60 -o <alias>` |
| Uma classe | `sf apex run test --tests MinhaClasseTest --result-format human --wait 20 -o <alias>` |
| Cobertura por classe | a saída do `--code-coverage` acima; piso 75%; mire 85% na classe tocada |
| Validar a subida | `sf project deploy validate --test-level RunSpecifiedTests --tests ... -o <alias>` (produção recusa `NoTestRun`) |
| Lint | `sf code-analyzer run --workspace force-app --view table` (PMD, ESLint e regras de segurança) |
| LWC | `npm run test:unit` (Jest do `sfdx-lwc-jest`) |
| Mutação | sem ferramenta madura: mutação na mão (ver `mutacao-na-mao.md`), deploy na sandbox por mutante |

Lembretes: em shell com sandbox, `SF_DISABLE_LOG_FILE=true` na frente do `sf`.
Drift antes de editar: `sf project retrieve start -m ApexClass:X -o prod --output-dir <pasta-fora-do-projeto>`
e `diff` contra o main. **Sem `--output-dir` o retrieve grava por cima do
código da branch.**

## Zoho (CRM, Desk, Marketing Automation, Creator, Deluge)

O Zoho não tem framework de teste nem lint. Nenhum portão cai por isso: cada um
se cumpre por cenário observável, pela API primeiro (com o token OAuth da sua
conta, guardado fora do código). Navegador só quando a API não der, dizendo por quê.

| Para quê | Como |
|---|---|
| Estado de antes (o "git") | exportar pela API a definição tocada: `GET /crm/<versão>/settings/fields?module=X`, `/settings/layouts`, `/settings/automation/workflow_rules`, o código da função Deluge; guardar no diário |
| Cenário (vermelho e verde) | disparar o evento num registro interno marcado como teste (criar ou atualizar pela API, enviar o formulário, executar a função: `POST /crm/<versão>/functions/<nome>/actions/execute?auth_type=oauth`) e ler o resultado gravado (`GET` do registro, das tarefas, do histórico) |
| E-mail chegou? | o rastreio de entrega (`smtplogs`) pelo perfil admin, nunca a caixa de alguém |
| Campo de mesclagem | "Visualizar como" com um contato interno; o envio de teste de modelo chega cru e não prova nada |
| Suíte inteira | o caderno de cenários inteiro da área tocada (cada fluxo, regra e formulário que lê ou grava os mesmos campos), rodado antes (linha de base) e depois |
| Limpeza | contagem pelo catálogo de `limpeza.md`, seção de configuração |
| Mutação | desativar a regra ou voltar o estado exportado e ver o cenário falhar; numa função Deluge, um mutante por condição, salvo na sandbox e rodado pela API |
| Desfazer | aplicar de volta o estado exportado, pela API |

## Configuração sem código em qualquer sistema

Fluxo, regra, layout, permissão, DNS, formulário: o mesmo molde do Zoho. Estado
de antes exportado, cenário observável vermelho antes e verde depois, caderno de
cenários inteiro, desfazer e ver o cenário falhar, estado de depois exportado.

## Python

| Para quê | Comando |
|---|---|
| Suíte inteira | `python3 -m pytest -q` (ou `python3 -m unittest discover`) |
| Cobertura | `python3 -m pytest --cov=<pacote> --cov-report=term-missing` |
| Lint | `ruff check .` (contar: `ruff check . --statistics`) |
| Mutação | `mutmut run` e `mutmut results`, ou `mutacao-na-mao.md` |

## JavaScript e TypeScript

| Para quê | Comando |
|---|---|
| Suíte inteira | `npm test` |
| Cobertura | `npx jest --coverage` ou `npx vitest run --coverage` |
| Lint | `npx eslint . -f json` (contar os `messages`) e `npx tsc --noEmit` |
| Mutação | `npx stryker run` |

## Clojure

| Para quê | Comando |
|---|---|
| Suíte inteira | o alias do `deps.edn` (`clojure -M:test` ou `clojure -X:test`) |
| Lint | `clj-kondo --lint src test` |
| Mutação | `scripts/mutar.py --raiz <projeto>` (já roda numa cópia, nunca na pasta de onde o serviço sobe) |

## Swift

| Para quê | Comando |
|---|---|
| Suíte inteira | `xcodebuild test -scheme <Scheme> -destination 'platform=iOS Simulator,name=iPhone 17'` ou `swift test` |
| Cobertura | `-enableCodeCoverage YES` e `xcrun xccov view --report <.xcresult>` |
| Lint | `swiftlint lint --reporter json` |
| Mutação | mutação na mão |

## Site estático

| Para quê | Comando |
|---|---|
| Suíte | os testes do motor do repo; depois, `curl -sI` nas páginas tocadas |
| Lint | `npx html-validate` e o Lighthouse da página tocada |
