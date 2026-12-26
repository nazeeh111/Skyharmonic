"""Build the zero-network recording matcher solely from tracked UI sources."""
from base64 import b64encode
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'web'


def build():
    html=(WEB/'match.html').read_text()
    style=(WEB/'match.css').read_text()
    html=html.replace('<link rel="stylesheet" href="/match.css">','<style>'+style+'</style>')
    for path,mime in [('PublicSans.ttf','font/ttf'),('mark.svg','image/svg+xml')]:
        raw=(WEB/'assets'/path).read_bytes()
        html=html.replace('/assets/'+path,'data:'+mime+';base64,'+b64encode(raw).decode())
    # The exact same source runs in a short-lived worker or in the page
    # when the browser does not support blob workers. Never add a remote URL.
    for group,names in (('compute',['map','library','inference','scan','forecast','transport','compute']),
                        ('ui',['jobs','examples','simulation','evidence','recording','listening','region','readout','pairs','results','lab','match'])):
        script='\n;\n'.join((WEB/(name+'.js')).read_text() for name in names)
        if group=='ui':
            seeds=json.loads((WEB/'assets/examples.json').read_bytes())
            for field,name in [('model','inference'),('forecast','forecast')]:
                if seeds[field]!=hashlib.sha256((WEB/(name+'.js')).read_bytes()).hexdigest():
                    raise ValueError('Run node tools/examples.cjs --write to refresh the simulations')
            script=script.replace('/* simulated grids */[]',json.dumps(seeds['examples'],separators=(',',':')))
            airports=json.loads((WEB/'assets/airports.json').read_bytes())
            script=script.replace('/* airport table */[]',json.dumps(airports,separators=(',',':')))
        if '</script' in script.lower():raise ValueError("Unexpected script terminator")
        marker=f'<script id="{group}"></script>'
        if html.count(marker)!=1:raise ValueError("Missing script marker")
        html=html.replace(marker,f'<script id="{group}">'+script+'</script>')
    license=(ROOT/'docs/attribution/PublicSans-OFL.txt').read_text()
    return html.replace('</html>','<!--\n'+license+'\n-->\n</html>')


if __name__=='__main__':
    (ROOT/'Skyharmonic-Match.html').write_text(build())
