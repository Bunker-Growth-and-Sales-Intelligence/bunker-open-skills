"""Conferência do deck: acha texto que passa da borda do slide ou invade o rodapé.

Abre o HTML no Chrome sem cabeça, mede cada elemento contra o palco 1920x1080 e devolve a
lista de problemas. Lista vazia quer dizer que nada estoura. Rode antes de mostrar o deck.

    python3 conferir_deck.py deck.html
"""
import json
import os
import re
import subprocess
import sys
import tempfile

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

MEDIDOR = '''<script>
document.fonts.ready.then(function(){
  var out=[], palcos=document.querySelectorAll('deck-stage');
  palcos.forEach(function(p,i){
    var r=p.getBoundingClientRect(), k=r.width/1920;
    var rod=p.querySelector('.rodape'), limite=rod?(rod.getBoundingClientRect().top-r.top)/k:1080;
    p.querySelectorAll('*').forEach(function(e){
      if(e.closest('svg')||e.closest('.rodape')||e.closest('.cab')||e.classList.contains('fundo')||e.classList.contains('veu')) return;
      if(e.closest('.adesivo')) return;
      var b=e.getBoundingClientRect(); if(!b.width||!b.height) return;
      var dir=(b.right-r.left)/k, base=(b.bottom-r.top)/k, esq=(b.left-r.left)/k;
      var txt=(e.childNodes.length&&e.childNodes[0].nodeType===3)?e.textContent.trim().slice(0,40):'';
      if(!txt) return;
      if(dir>1800||esq<100) out.push({slide:i+1,problema:'passa da margem lateral',texto:txt});
      else if(base>limite+4) out.push({slide:i+1,problema:'invade o rodapé ou passa da base',texto:txt});
    });
  });
  document.body.setAttribute('data-problemas', JSON.stringify(out));
});
</script>'''


def conferir(html, medidores=()):
    """Lista de {slide, problema, texto}; vazia quer dizer que nada estoura. Um item com nivel "aviso" não reprova.

    `medidores` são scripts de outra skill que rodam depois do MEDIDOR, leem o `data-problemas` dele e
    acrescentam o que é dos tipos dela (a deck-entrega mede o print).
    """
    medido = html.replace('</body>', MEDIDOR + ''.join(medidores) + '</body>')
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(medido)
        caminho = f.name
    try:
        out = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--virtual-time-budget=10000',
                              '--dump-dom', f'file://{caminho}'],
                             capture_output=True, text=True, timeout=180).stdout
    finally:
        os.unlink(caminho)
    m = re.search(r'data-problemas="([^"]*)"', out)
    if not m:
        raise RuntimeError('o Chrome não devolveu a medição')
    bruto = m.group(1).replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    vistos, lista = set(), []
    for p in json.loads(bruto):
        chave = (p['slide'], p['problema'])
        if chave not in vistos:
            vistos.add(chave)
            lista.append(p)
    return lista


if __name__ == '__main__':
    arq = sys.argv[1]
    achados = conferir(open(arq, encoding='utf-8').read())
    problemas = [a for a in achados if a.get('nivel') != 'aviso']
    for a in achados:
        print(f'slide {a["slide"]}: {a.get("nivel", "problema")}: {a["problema"]} ("{a["texto"]}")')
    print('ok: nada estoura' if not problemas else f'{len(problemas)} problema(s)')
    sys.exit(1 if problemas else 0)
