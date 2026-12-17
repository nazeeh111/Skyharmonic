"""Build the zero-network recording matcher solely from tracked UI sources."""
from base64 import b64encode
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'web'


def build():
    html=(WEB/'match.html').read_text()
    style=(WEB/'match.css').read_text()
    html=html.replace('<link rel="stylesheet" href="/match.css">','<style>'+style+'</style>')
    for path,mime in [('PublicSans.ttf','font/ttf'),('mark.svg','image/svg+xml')]:
        raw=(WEB/'assets'/path).read_bytes()
        html=html.replace('/assets/'+path,'data:'+mime+';base64,'+b64encode(raw).decode())
    for name in ['map','library','inference','match']:
        script=(WEB/(name+'.js')).read_text()
        html=html.replace(f'<script src="/{name}.js"></script>','<script>'+script+'</script>')
    license=(ROOT/'docs/attribution/PublicSans-OFL.txt').read_text()
    return html.replace('</html>','<!--\n'+license+'\n-->\n</html>')


if __name__=='__main__':
    (ROOT/'Skyharmonic-Match.html').write_text(build())
