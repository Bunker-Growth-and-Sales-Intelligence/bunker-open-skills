#!/usr/bin/env python3
"""Confere se a máquina tem o que o deck de entrega precisa.

    preparar_maquina.py            lista o que está pronto e o que falta, com o comando de cada sistema
    preparar_maquina.py --json     a mesma coisa em JSON

Nada é instalado por este script. Quem instala é a pessoa, com o comando que ele mostra;
instalar programa é decisão de quem usa a máquina. A fonte da marca não precisa de instalação:
ela vai embutida no deck.
"""
import json
import os
import platform
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))

CHROMES = {
    'Darwin': ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'],
    'Windows': [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'],
    'Linux': ['google-chrome', 'chromium', 'chromium-browser'],
}
COMANDOS = {
    'python': {'Darwin': 'brew install python', 'Windows': 'winget install Python.Python.3.12',
               'Linux': 'sudo apt install python3'},
    'pillow': {'Darwin': 'python3 -m pip install Pillow', 'Windows': 'py -m pip install Pillow',
               'Linux': 'python3 -m pip install Pillow'},
    'chrome': {'Darwin': 'brew install --cask google-chrome', 'Windows': 'winget install Google.Chrome',
               'Linux': 'sudo apt install chromium   (ou o pacote do Google Chrome da distribuição)'},
    'pdftoppm': {'Darwin': 'brew install poppler', 'Windows': 'winget install oschwartz10612.Poppler',
                 'Linux': 'sudo apt install poppler-utils'},
}


def _chrome():
    if os.environ.get('BUNKER_CHROME'):
        return os.path.exists(os.environ['BUNKER_CHROME'])
    return any(os.path.exists(c) or shutil.which(c) for c in CHROMES.get(platform.system(), []))


def _modulo(nome):
    try:
        __import__(nome)
        return True
    except ImportError:
        return False


def itens():
    sistema = platform.system()
    lista = [
        ('python', sys.version_info >= (3, 9), 'Python 3.9 ou mais novo', True),
        ('pillow', _modulo('PIL'), 'recorta e embute o print', True),
        ('chrome', _chrome(), 'gera o PDF e faz a conferência (a variável BUNKER_CHROME aponta outro caminho)', True),
        ('pdftoppm', bool(shutil.which('pdftoppm')), 'só para a folha de contato', False),
    ]
    return [{'nome': n, 'ok': ok, 'para que': uso, 'obrigatorio': obrig,
             'comando': None if ok else COMANDOS[n].get(sistema, COMANDOS[n]['Linux'])}
            for n, ok, uso, obrig in lista]


def main():
    lista = itens()
    if '--json' in sys.argv:
        print(json.dumps(lista, ensure_ascii=False, indent=1))
        return 0
    for i in lista:
        marca = 'ok   ' if i['ok'] else ('FALTA' if i['obrigatorio'] else 'opcional')
        print(f'{marca} {i["nome"]}: {i["para que"]}')
        if not i['ok']:
            print(f'      instale com: {i["comando"]}')
    faltam = [i['nome'] for i in lista if i['obrigatorio'] and not i['ok']]
    print('máquina pronta' if not faltam else f'falta: {", ".join(faltam)}. Peça licença antes de instalar.')
    return 1 if faltam else 0


if __name__ == '__main__':
    sys.exit(main())
