# Como tirar o print

O print é a prova da entrega. Ele sai da org real, do jeito que o usuário final vê.

## Regras

- **Perfil e idioma do usuário final.** Entre com um usuário do papel que vai usar a tela, nunca
  como administrador, e nunca tire print do Setup ou do console de desenvolvedor.
- **Mesma cena no antes e no depois.** Mesmo registro, mesmo usuário, mesmo recorte. Duas telas
  de lugares diferentes não provam nada.
- **Sem dado pessoal.** Nome de pessoa, e-mail, CPF ou telefone de cliente real ficam fora do
  recorte ou borrados antes da captura. Em exemplo e aula, a tela é sintética.
- **Recorte só quando o slide fala de um elemento.** Janela, etapa e card vão recortados na borda
  real; página, lista, ficha e chat vão inteiros. A decisão e o corte são feitos olhando o print
  em tamanho real: ver [recorte.md](recorte.md).
- **Chat: pergunta e resposta no mesmo print.** A caixa da conversa rola sozinha até o fim; role
  até a pergunta ficar no topo antes de capturar.

## Alta definição

Capture com densidade 2 (`deviceScaleFactor: 2`). No Chrome: Ferramentas do desenvolvedor,
modo dispositivo com DPR 2 e, no painel Elementos, o comando de captura do nó (Capture node screenshot) sobre o componente. Por script:

```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    pagina = p.chromium.launch().new_page(device_scale_factor=2, viewport={'width': 1440, 'height': 900})
    pagina.goto(URL)  # sessão do usuário do papel certo
    pagina.locator('SELETOR_DO_COMPONENTE').screenshot(path='tela.png')
```

O print de densidade 2 sai com o dobro de pixels. Se o PNG não tiver 144 dpi gravado, diga
`"dpr": 2` no slide para a conferência medir a letra certo.

## Achar as coordenadas dos marcadores

```bash
DECK_GRADE=1 python3 scripts/montar.py roteiro.json --saida /tmp/grade
```

Cada print sai com uma grade de 10% e os números nas bordas. Leia a posição do ponto ou da
caixa, ponha em `marcadores` e gere de novo sem a variável.
