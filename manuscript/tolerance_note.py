"""Joint robustness under shared timing error and an omitted flyover."""
from reportlab.lib.colors import HexColor
from layout import ACCENT, ALT, BOLD, HEIGHT, INK, L, MUTED, R, SPAN, WARN
from tools.check_tolerance import verify
from tools.tolerance_report import teaching, NAMES, METHODS
from tools.decision_report import share

SITE='https://nazeeh111.github.io/Skyharmonic/'
DOC='https://github.com/nazeeh111/Skyharmonic/blob/main/docs/'


def profile(d,curves):
    top=d.y
    d.rectangle(L,top,SPAN,158,ALT)
    left=L+40
    right=R-154
    x=lambda j:left+(right-left)*j/8
    y=lambda v:top+124-92*v/10**9
    for p in (0,25,50,75,100):
        line=y(p*10**7)
        d.text(left-6,line-3,str(p)+'%',8,BOLD,MUTED,'right')
        d.rule(left,line,right,line)
    for i in range(0,9,2):
        d.text(x(i),top+133,'Exact' if not i else f'±{i//2} s',8.5,BOLD,MUTED,'center')
    for r,(curve,col,name) in enumerate(zip(curves,(MUTED,ACCENT),('All three passes','Allow one missing'),strict=True)):
        label=left+130*r
        if not r:d.pdf.setDash([3,2])
        d.rule(label,top+15,label+21,top+15,col,1.75)
        d.text(label+27,top+11,name,8.5,BOLD,col)
        for j in range(1,9):
            d.rule(x(j-1),y(curve[j-1]),x(j-1),y(curve[j]),col,1.35)
            d.rule(x(j-1),y(curve[j]),x(j),y(curve[j]),col,1.8)
        d.pdf.setDash()
        for j in range(9):
            d.pdf.setFillColor(HexColor(WARN if r and j in (4,5) else col))
            d.pdf.circle(x(j),HEIGHT-y(curve[j]),2.8 if r and j in (4,5) else 1.9,stroke=0,fill=1)
    d.rule(right+22,top+14,right+22,top+145)
    d.text(right+36,top+12,'One pass missing',9,BOLD,INK)
    for r,j in enumerate([4,5]):
        yy=top+39+r*53
        d.text(right+36,yy,'Up to ±'+str(j/2)+' seconds',8.75,BOLD,MUTED)
        d.text(right+36,yy+14,share(curves[1][j]),19,BOLD,WARN)
    d.y=top+166
    d.md+=['| Shared error | All three | Allow one missing |','| --- | --- | --- |']
    for j in range(13):
        name='Exact' if not j else f'±{j/2:g} s'
        d.md+=['| '+name+' | '+share(curves[0][j])+' | '+share(curves[1][j])+' |']
    d.md+=['']


def method(d):
    example=teaching()['3']
    d.page('Decisions   /   Two simultaneous errors','How accurate must the clock be?',
           'Choose one location and one start before learning which pass is unreliable or how far the clock is off.')
    d.para('At each candidate answer, count the weight within 250 m and two seconds. Shift every time by the same amount, then repeat for every possible single omission. Each comparison has its own denominator. Find the answer with the best minimum over the original fit, the deletions and every allowed shift.')
    profile(d,example)
    d.note('Figure 20. Three simulated flyovers. Dots give the value at the boundary itself. With one missing pass the best share drops from '+share(example[1][4])+' at ±2 s to '+share(example[1][5])+' just beyond it. These jumps reflect the sampled one-second grid. They do not measure physical clock stability.')
    d.sub('Every shift in the interval matters')
    d.para('For an error bound d above zero, the effective time centre moves through an interval of length 2d. Between consecutive integers j and j + 1 the same four seconds qualify, from j − 1 through j + 2. At an integer the included set contains both adjacent sets. Thus a minimum occurs in an open interval. Checking only the two extreme errors could miss a gap in the middle.')
    d.para('Round 2d up to a whole number L. Any allowed interval crosses at least L such cells. Conversely the midpoint of a run of L cells realizes that run. Keep only midpoints in the original ±30 s domain. For each disk take the weakest grid share in each cell, then find the length-L run with the highest minimum. The same nine disk shapes suffice because including more samples cannot reduce any share.')
    d.sub('Checking the answer')
    d.para('An increasing stack tracks spans above each level, covering all twelve positive bounds in one scan. The zero-error case keeps five consecutive seconds. The app directly checks each winning answer against the dense grids. A second calculation using integer sums and all 41 disk patterns reproduced 52 teaching values to one part in a billion.')
    d.link('Try the clock check',SITE+'#clock-test')
    d.link('Derivation, edge cases and independent calculations',DOC+'tolerance-math.md')


def new_channel(d):
    report=verify()
    a=report['arms']
    main=a['three']
    d.page('Generalization   /   Joint checks','Two errors in 64 new simulations',
           'The generated signals include two reflections, varying gain, interference, dropouts and quantization.')
    d.para('The controls omit a flight, swap a waveform or shift the second flight clock by four seconds. We froze all 320 decisions locally before grading. No field data entered this experiment.')
    rows=[[label,v['answers'],64-v['answers'],v['tests'],v['both'][0],v['both'][3],v['both'][4]]
          for k,label in NAMES.items() for v in [a[k]]]
    d.table(['Condition','Fits','Declines','Tested','Exact','±1.5 s','±2 s'],rows,
            [119,58,76,63,65,65,68],step=19,highlight=(1,))
    d.note('Each row starts with 64 cases. Tested requires all deletion fits. The last columns count cases retaining half the weight under both errors. A returned control match is false.')
    d.sub('Compare answers at the same response rate')
    d.para(f"The same {main['common']} three-pass fits had positive minima at ±1.5 s. Full and Omission choose centres at the nominal clock. Both errors accounts for timing and deletions together.")
    d.table(['Answer','Median retained','Nominal hits','Hits across ±1.5 s'],
            [[label,share(main['medians'][i]),*main['hits'][i]] for i,label in enumerate(METHODS)],
            [129,114,106,139],step=19,highlight=(3,))
    d.note('Each fraction is the weakest modeled share. Nominal hits need errors within 250 m and two seconds. Hits across all shifts require nominal time error within half a second.')
    pairs=main['pairs']
    d.callout('Model concentration and actual hits',
              f"Optimizing both errors raised the weakest share in all {main['better'][0]} cases. Against the simulated key it gained {pairs.get('miss-hit',0)} whole-interval hit and lost {pairs.get('hit-miss',0)} relative to the grid. We retain the original answer.",warn=True)
    d.para(f"Among the {main['both'][3]} three-pass cases retaining half the weight at ±1.5 s, the joint centre hit {main['subset'][0]} times at nominal timing and {main['subset'][1]} across the interval. Conditioning on that subset changes the answer rate. These counts cannot establish calibration in the field.")
    d.link('All decisions, missing data, negative controls and error magnitudes',DOC+'tolerance-check.md')


def hindsight(d):
    from tools.check_time_options import verify as audit, exhibit
    a=audit()['arms']
    rows=exhibit()['rows']
    losses=[r for r in rows if r['hits']==[True,False]]
    tie=next(r for r in losses if r['other'])
    d.page('Exploratory audit   /   Equal scores','Can a different tie-break recover the hits?',
           'After seeing the six lost hits, we checked every start time that could attain the same score. This follow-up reuses the original fits.')
    d.para('At ±1.5 s, the allowed error interval spans three seconds. At a half-integer start it visits three open cells. Between two half integers it visits four. Moving to either neighbouring half integer never reduces the retained weight at the same place. At least one of those neighbours lies inside any one-second target interval containing the proposed start.')
    d.table(['Passes','Fits','Spatial hits','Time hits','Any best hit','Losses','Forced'],
            [[name,q['answers'],q['spatial'][3],q['timing'][3],q['possible'],q['lost'],q['loss_forced']]
             for name,q in [('Two',a['two']),('Three',a['three'])]],[72,52,89,72,89,68,72],highlight=(1,))
    d.note('Spatial and time hits describe the chosen maximum. Any best hit permits a different tie choice for each case after seeing the key. Forced counts lost grid hits that no tie can restore.')
    d.sub('Where the six original hits went')
    def times(r):
        return [r['seed'],share(r['weights'][1]),f"{r['errors'][0][1]/1000:.3f} s",
                f"{r['errors'][1][1]/1000:.3f} s",'A tied hit' if r['other'] else 'Time excluded']
    d.table(['Simulation','Best share','Grid error','Best error','All best times'],
            [times(r) for r in losses],[89,83,95,95,133],highlight=(losses.index(tie),),step=17)
    d.note('Nominal time errors round up to a millisecond. Only half a second remains for nominal error when two seconds must cover the full ±1.5 s range. All six selected centres were within 250 m.')
    d.para('For every possible half-integer start we summed integer weights over the nine disk patterns. A time exclusion allows any place. For every remaining case a concrete maximizing disk also met the spatial target. We retained every denominator. A positive disk cannot include points more than two radii from every full-fit sample, which keeps the certificate small.')
    d.callout('One rescue is the most that hindsight allows',
              f"Case {tie['seed']} has an equally scoring solution within {tie['other'][0]/100:.2f} m and {tie['other'][1]/1000:.3f} s. Even perfect selection among ties could therefore give only {a['three']['possible']} hits, compared with 11 for the original point. This limit applies to this objective and these simulated cases.",warn=True)
    d.link('Choose an answer before revealing the simulated errors',SITE+'#clock-cases')
    d.link('Integer certificate, all fitted cases and verification commands',DOC+'time-options-check.md')
