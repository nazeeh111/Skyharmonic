"""Build the zero-network recording matcher solely from tracked UI sources."""
from base64 import b64encode
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'web'


def build():
    html=(WEB/'match.html').read_text()
    style='\n'.join((WEB/file).read_text() for file in ('match.css','studio.css','unheard.css','reach.css'))
    html=html.replace('<link rel="stylesheet" href="/match.css">','<style>'+style+'</style>')
    for path,mime in [('PublicSans.ttf','font/ttf'),('mark.svg','image/svg+xml')]:
        raw=(WEB/'assets'/path).read_bytes()
        html=html.replace('/assets/'+path,'data:'+mime+';base64,'+b64encode(raw).decode())
    # The exact same source runs in a short-lived worker or in the page
    # when the browser does not support blob workers. Never add a remote URL.
    for group,names in (('compute',['map','library','inference','scan','forecast','transport','compute','channels','transfer','signature','tolerance','time-options','fixed-answer','limits','envelope','continuous','cover']),
                        ('ui',['jobs','examples','simulation','evidence','recording','listening','region','readout','pairs','results','lab','twins','turn','phase','refine','turning','adjustment','interval','unheard','reference','clock-view','time-cases','reach-view','mesh-cache','studio-draw','disc','space-time','moments','studio','match'])):
        script='\n;\n'.join((WEB/(name+'.js')).read_text() for name in names)
        if group=='ui':
            seeds=json.loads((WEB/'assets/examples.json').read_bytes())
            for field,name in [('model','inference'),('forecast','forecast')]:
                if seeds[field]!=hashlib.sha256((WEB/(name+'.js')).read_bytes()).hexdigest():
                    raise ValueError('Run node tools/examples.cjs --write to refresh the simulations')
            script=script.replace('/* simulated grids */[]',json.dumps(seeds['examples'],separators=(',',':')))
            if script.count('/* checked clock shares */{}')!=1:raise ValueError('Missing clock references')
            if script.count('/* checked time cases */{}')!=1:raise ValueError('Missing clock cases')
            cases=(ROOT/'results/time-witness.json').read_bytes()
            if hashlib.sha256(cases).hexdigest()!='f236355ef4232707203913ee64e3e2c15381891227bb867433c298dc1a7a565f':
                raise ValueError('Check the synthetic clock cases')
            script=script.replace('/* checked time cases */{}',cases.decode().strip())
            exact=json.loads((WEB/'assets/tolerance.json').read_bytes())
            script=script.replace('/* checked clock shares */{}',json.dumps(exact,separators=(',',':')))
            pitch=json.loads((WEB/'assets/limits.json').read_bytes())
            twins=json.loads((WEB/'assets/twins.json').read_bytes())
            files=('inference','limits','phase','twins')
            hashes={key:hashlib.sha256((WEB/(key+'.js')).read_bytes()).hexdigest() for key in files}
            if pitch['model']!=hashes['inference'] or pitch['limits']!=hashes['limits']:
                raise ValueError('Regenerate the three synthetic pitch grids')
            if twins['files']!=hashes:
                raise ValueError('Regenerate the four generated waveform checks')
            for marker,blob in (('/* synthetic turns */{}',twins['grids']),
                                ('/* example tolerances */[]',pitch['examples'])):
                if script.count(marker)!=1:raise ValueError('Missing simulation slot')
                script=script.replace(marker,json.dumps(blob,separators=(',',':')))
            fine=json.loads((WEB/'assets/enclosures.json').read_bytes())
            for name in ('envelope','mesh-cache'):
                hashes[name]=hashlib.sha256((WEB/(name+'.js')).read_bytes()).hexdigest()
            if fine['files']!=hashes or script.count('/* synthetic enclosures */{}')!=1:
                raise ValueError('Rebuild the synthetic enclosure examples')
            script=script.replace('/* synthetic enclosures */{}',json.dumps(fine['examples'],separators=(',',':')))
            precision=json.loads((WEB/'assets/precision.json').read_bytes())
            deps=('inference','limits','continuous','cover','simulation')
            checksums={name:hashlib.sha256((WEB/(name+'.js')).read_bytes()).hexdigest() for name in deps}
            if precision['inputs']!=checksums or script.count('/* synthetic precision */{}')!=1:
                raise ValueError('Recompute synthetic recording case 111')
            script=script.replace('/* synthetic precision */{}',json.dumps(
                {k:precision[k] for k in ('swapped','both')},separators=(',',':')))
            turns=json.loads((WEB/'assets/turning.json').read_bytes())
            bindings=(
                ('tools/turning-scenes.cjs','const fsHz=4096','module.exports={generate,kinematics,sample}','/* generated arcs */'),
                ('tools/turning-fit.cjs','function smooth(points)','module.exports={smooth,valid,proposal}','/* smoother comparison */'))
            # Use the exact pure functions from the experiment. Node-specific
            # imports and exports have no role in the self-contained HTML.
            if set(turns['inputs'])!={row[0] for row in bindings}|{
                    'web/refine.js','web/inference.js','web/phase.js','results/turning.json'}:
                raise ValueError('Unexpected turning-flight provenance')
            for key,wanted in turns['inputs'].items():
                if hashlib.sha256((ROOT/key).read_bytes()).hexdigest()!=wanted:
                    raise ValueError('Check generated turning flights')
            for key,first,last,marker in bindings:
                source=(ROOT/key).read_text()
                if source.count(first)!=1 or source.count(last)!=1 or script.count(marker)!=1:
                    raise ValueError('Unexpected simulation wrapper')
                script=script.replace(marker,source[source.index(first):source.index(last)])
            script=script.replace('/* simulated turns */[]',json.dumps(turns['cases'],separators=(',',':')))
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
