"""Do HTML ao arquivo que sai da casa: PDF por Chrome headless e PPTX de imagens.

O PDF sai por Chrome headless, e nunca pelo "Salvar como PDF" do navegador: o diálogo de
impressão ignora o `@page`, força A4, mete margem e entrega um arquivo diferente do HTML.

Dependências na máquina: Google Chrome, `pdfunite`, `pdfinfo` e `pdftoppm` (poppler), e
`python-pptx` para o PPTX. O caminho do Chrome pode vir de BUNKER_CHROME.
"""
import os
import re
import subprocess

def _achar_chrome():
    """BUNKER_CHROME, senão o Chrome do Mac, senão o primeiro Chrome ou Chromium do PATH."""
    import shutil
    if os.environ.get('BUNKER_CHROME'):
        return os.environ['BUNKER_CHROME']
    mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    if os.path.exists(mac):
        return mac
    for nome in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome'):
        achado = shutil.which(nome)
        if achado:
            return achado
    return mac


CHROME = _achar_chrome()


def chrome(*args, capture=True):
    """Chama o Chrome headless com as opções que todo uso aqui precisa."""
    return subprocess.run([CHROME, '--headless=new', '--disable-gpu'] + list(args),
                          check=True, capture_output=capture)


def paginas(pdf):
    saiu = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    return int(re.search(r'Pages:\s+(\d+)', saiu).group(1))


def para_pdf(html, pdf, por_lote=10, palco='deck-stage'):
    """Um deck em PDF, uma página por palco, com a contagem conferida.

    Cada `<deck-stage>` vira UMA página do tamanho do `@page` (1920x1080 no deck), que é o
    que faz o PDF abrir como slide em tela cheia, no Chrome ou em qualquer leitor.

    O documento sai em lotes porque o Chrome PARA de imprimir por volta da décima primeira
    página deste tamanho: um deck de 22 slides virava um PDF de 11, sem erro nenhum. Cada
    lote vira um PDF, o `pdfunite` costura, e a contagem final é conferida: se não bate com
    o número de palcos, a função falha alto.
    """
    fonte = open(html, encoding='utf-8').read()
    palcos = re.findall(rf'<{palco}.*?</{palco}>', fonte, re.S)
    cabeca = fonte[:fonte.index(f'<{palco}')]
    base = os.path.splitext(pdf)[0]
    lotes = []
    for k in range(0, len(palcos), por_lote):
        parte = f'{base}-lote{k // por_lote}'
        open(parte + '.html', 'w', encoding='utf-8').write(
            cabeca + '\n'.join(palcos[k:k + por_lote]) + '\n</body></html>')
        chrome('--no-pdf-header-footer', f'--print-to-pdf={parte}.pdf',
               '--virtual-time-budget=20000', '--run-all-compositor-stages-before-draw',
               f'file://{os.path.abspath(parte)}.html')
        lotes.append(parte)
    if len(lotes) == 1:
        os.replace(lotes[0] + '.pdf', pdf)
    else:
        subprocess.run(['pdfunite'] + [x + '.pdf' for x in lotes] + [pdf], check=True)
        for x in lotes:
            os.remove(x + '.pdf')
    for x in lotes:
        os.remove(x + '.html')

    pags = paginas(pdf)
    if pags != len(palcos):
        raise SystemExit(f'{pdf}: {pags} páginas para {len(palcos)} slides; o PDF saiu cortado')
    return pdf


def pagina_para_pdf(html, pdf):
    """Uma página qualquer (relatório A4, painel) em PDF, respeitando o `@page` dela.

    O tamanho é o que o CSS da página declara em `@page`; sem ele, o Chrome usa Carta.
    Por isso o relatório declara `@page{size:A4;margin:0}` e desenha a própria margem.
    """
    chrome('--no-pdf-header-footer', f'--print-to-pdf={pdf}', '--virtual-time-budget=20000',
           '--run-all-compositor-stages-before-draw', f'file://{os.path.abspath(html)}')
    return pdf


def para_pptx(pdf, pptx_saida, dpi=110):
    """O PPTX, com cada página do PDF como imagem de slide inteiro, em 16:9.

    Redesenhar os gráficos em formas do PowerPoint daria um arquivo editável e um desenho
    DIFERENTE do que foi conferido. Entre editável e fiel, aqui vale fiel: o que o cliente
    vê na apresentação é pixel a pixel o que passou pelas conferências.
    """
    from pptx import Presentation
    from pptx.util import Inches
    base = os.path.splitext(pptx_saida)[0] + '-pag'
    subprocess.run(['pdftoppm', '-png', '-r', str(dpi), pdf, base], check=True)
    pags = sorted(f for f in os.listdir(os.path.dirname(base) or '.')
                  if f.startswith(os.path.basename(base)) and f.endswith('.png'))
    pasta = os.path.dirname(base) or '.'
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    for p in pags:
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.shapes.add_picture(os.path.join(pasta, p), 0, 0,
                             width=prs.slide_width, height=prs.slide_height)
    prs.save(pptx_saida)
    for p in pags:
        os.remove(os.path.join(pasta, p))
    return pptx_saida, len(pags)
