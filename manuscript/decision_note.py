"""The decision audit, generated from public outcomes and geometric checks."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.check_reach import verify as reach,verify_geometry
from tools.check_reference import verify as clocks
from tools.check_roster import verify as roster
from tools.check_lineup import certificates
from tolerance_note import method as combined_timing, new_channel, hindsight
from layout import L,R,SPAN,ALT,INK,BOLD,MUTED,ACCENT,WARN,LINE,fmt,per,HEIGHT
from reportlab.lib.colors import HexColor

SITE='https://nazeeh111.github.io/Skyharmonic/'
DOC='https://github.com/nazeeh111/Skyharmonic/blob/main/docs/'


def lineup(d,report):
    q=report['specificity']
    study=certificates(q)
    links=study['new'][1]
    d.page('Recognition   /   Competing assignments','Every pair can win and the set can lose',
           'A simultaneous assignment must give each sound to a different forecast. A local exchange cannot detect a longer cycle of errors.')
    d.para('Consider three rows of scores, one per forecast. Larger is better. Giving each forecast its own sound scores zero. Exchanging any two sounds scores minus one. Yet moving every sound around the cycle scores six. The original assignment wins every two-way test and loses every link in the best complete assignment.')
    y=d.y
    d.rectangle(L,y,SPAN,139,ALT)
    for i,mark in enumerate('ABC'):
        d.text(L+49,y+29+30*i,mark,10,BOLD,INK,'center')
        d.text(L+86+38*i,y+8,mark,10,BOLD,MUTED,'center')
        for j,value in enumerate(((0,2,-3),(-3,0,2),(2,-3,0))[i]):
            x=L+86+38*j
            d.rectangle(x-17,y+23+30*i,34,26,ACCENT if value==2 else LINE if value==0 else '#FFFFFF')
            d.text(x,y+31+30*i,str(value),11,BOLD,'#FFFFFF' if value==2 else INK,'center')
    d.text(L+113,y+119,'Example scores',9,BOLD,MUTED,'center')
    x0=L+226
    width=(R-20-x0)/len(links)
    for i in range(len(links)):
        x=x0+(i+.5)*width
        d.rule(x,y+33,x,y+96,LINE,.5)
    for permanent in (False,True):
        for i,(j,gap,kept) in enumerate(links):
            if permanent!=(kept==(len(links)-1)**2):continue
            x=x0+(i+.5)*width
            v=x0+(j+.5)*width
            colour=WARN if permanent else ACCENT if i==j else MUTED
            d.rule(x,y+32,v,y+96,colour,2.1 if permanent or i==j else .7)
            d.rectangle(x-1.8,y+29,3.6,3.6,colour)
            d.rectangle(v-1.8,y+96,3.6,3.6,colour)
    d.text(x0,y+11,'18 simulated forecasts',9.8,BOLD,INK)
    d.text(x0,y+107,'18 simulated sounds in the same order',9.8,BOLD,INK)
    d.y=y+146
    d.md+=['| Forecast | A | B | C |','| --- | ---: | ---: | ---: |','| A | 0 | 2 | -3 |','| B | -3 | 0 | 2 |','| C | 2 | -3 | 0 |','']
    d.note('Figure 17. The three-forecast example is separate from the simulation on the right. With whole-curve gain one link is vertical and correct. All four thick, sloped links survive every permitted deletion. All four are wrong.')
    d.sub('Forbid a link, then remove two other items')
    d.para('Number the sounds by their assigned forecast. An edge from i to j costs the score lost when i takes the sound assigned to j. An optimal solution has no negative cycle. The cheapest cycle through i measures the cost of excluding its link. Deleting forecast r and the sound assigned to s instead requires a shortest path from s to r. An originally required link can change if a shortest path runs through it.')
    def counts(row):
        stable=[i for i,(_,gap,kept) in enumerate(row) if kept==(len(row)-1)**2]
        return [sum(i==r[0] for i,r in enumerate(row)),len(stable),sum(row[i][0]!=i for i in stable)]
    names=('Interval gain','Curve gain','Direct interval','Direct curve')
    d.table(['Score','Hits / 23','Stable','Wrong','Hits / 18','Stable','Wrong'],
            [[name,*counts(study['discovery'][i]),*counts(study['new'][i])] for i,name in enumerate(names)],
            [113,72,57,60,72,57,60],highlight=(1,))
    d.note('The first three counts use the earlier group. The last three use the newer group. Wrong counts errors among stable links. A random complete permutation has one correct link in expectation. A second solver checked 58,838 assignments including exclusions.')
    d.link('Force a different assignment and follow the changes',SITE+'explorer.html#lineup')


def catalogue(d):
    q=roster()
    d.page('Archive   /   One-to-one association','What happens when the right flight disappears?',
           'A deterministic answer can be essential to an optimization problem and still identify the wrong signal.')
    d.para('Rotate 61 clock shifts across 40 published recordings at fixed references. Independently permute paths and sounds. Use each path at most once. The first row per score assigns as many sounds as possible. The second requests 20 links.')
    d.sub('Compare independent ranking on exactly the same rows')
    names=[('support','Time support'),('pitch','Pitch'),('direction','Spectrum direction')]
    rows=[]
    for k,label in names:
        for which in ('maximum','limited'):
            v=q['main'][k][which]
            rows.append([label,*map(fmt,[v[0],v[1],v[2],v[7],v[3]])])
    d.table(['Score','Links','Flight','Joint','Independent','Required'],rows,
            [142,65,63,62,87,75],highlight=(4,5))
    d.note('Totals reuse the same 40 signals across 61 rounds. Flight means the correct path. Joint also requires time within two seconds. Independent gives joint hits by ranking each chosen row separately. Required counts links in every optimum after rounding scores to millionths.')
    d.para('For each of 2,440 deletions per method, remove one candidate and solve again with the same limited answer count. Test whether the affected sound gets a false link, and whether the link is required in every optimum. For each original link also inspect the 39 deletions preserving it.')
    def line(k,label):
        v=q['main'][k]
        a,b,_=v['stable']
        return [label,*map(fmt,[v['removed'][6],v['removed'][8],a,a-b])]
    d.table(['Score','False links','Required false','Stable','Wrong stable'],[line(*p) for p in names],
            [147,90,98,78,98],highlight=(2,))
    d.note('False links count assignments of the sound whose own path was removed. Stable counts original links required before and after deleting any other path. Affected sounds and original links have different denominators.')
    d.callout('Do not use stability as a substitute for verification',
        'Of 885 stable spectrum-direction links, 393 had the wrong flight. With its true flight absent, the affected recording received a required wrong link in 1,187 tests. Selecting 20 of 40 recordings randomly would include the affected one 1,220 times in expectation.',warn=True)
    d.note('Both acoustic rules gave zero joint hits with reversed motion or paths two hours late. A second run checked 169,275 link exclusions on these familiar recordings.')
    d.link('Design, controls and every aggregate outcome',DOC+'roster-check.md')


def footprints(d):
    y=d.y
    d.rectangle(L,y,SPAN,139,ALT)
    masks=verify_geometry()
    for k,(m,name) in enumerate([(masks[0],'Centred'),(masks[1],'Shifted'),(masks[2],'Reflected')]):
        x=L+SPAN*(k+.5)/3
        z=y+59
        size=18
        for a in range(-2,3):
            for b in range(-2,3):
                inside=[a,b] in m['points']
                t=4.5 if inside else 2.9
                d.rectangle(x+a*size-t/2,z-b*size-t/2,t,t,ACCENT if inside else MUTED)
        cx,cy=x+size*m['u']/25,z-size*m['v']/25
        d.pdf.setStrokeColor(HexColor(WARN))
        d.pdf.setLineWidth(1.3)
        d.pdf.circle(cx,HEIGHT-cy,2.4*size,stroke=1,fill=0)
        d.rule(cx-3,cy,cx+3,cy,WARN,1.2)
        d.rule(cx,cy-3,cx,cy+3,WARN,1.2)
        d.text(x,y+118,name+'   /   '+str(len(m['points']))+' positions',9.4,BOLD,INK,'center')
    d.y=y+146


def geometry(d):
    q=reach()
    d.page('Decisions   /   Position and time','Nine disk shapes suffice on the sample grid',
           'A proposed centre can lie between the samples it covers.')
    d.para('For each proposed answer, count the original grid weight within 250 m and two seconds of that same answer. Divide by the total weight. Then repeat after leaving out each pass. Choose one centre to maximize the lowest of these fractions, including the complete comparison. Declined fits stay declined.')
    footprints(d)
    d.note('Figure 18. Three of the nine maximal footprints. The square lattice has 192 positions on a side, spaced 104.17 m apart. The radius is exactly 12/5 lattice units. An off-centre disk can include samples a centred one misses.')
    d.para('For two or more sites, slide a covering disk until two reach its boundary. The 68 oriented separations give 41 patterns up to translation. Exact integer tests remove those included in larger copies. A centred disk and eight signed permutations of the offset (9/25, 7/25) suffice, along with 57 five-second windows.')
    d.sub('Twenty-four new simulated triples')
    rows=[]
    for k,label in [('one','One pass'),('b2','Two passes'),('b3','Three passes')]:
        v=q['arms'][k]
        rows.append([label,v['answers'],24-v['answers'],v['hits'][0],v['hits'][1],v['hits'][2] if k!='one' else '—'])
    d.table(['Cases','Answered','Declined','Grid hits','Full hits','Omission hits'],rows,
            [112,80,80,72,72,96],highlight=(2,))
    d.note('Hits require both 250 m and two seconds. Full maximizes the original weight. Omission maximizes the weakest share across all fits. The match decision is unchanged. A third generated flight was translated to the same stationary recorder and clock.')
    d.callout('A third pass can help and can cost an answer',
        'The weakest share rose in all seven common answers. Only four of 24 retained half the weight after every omission. One false three-pass match from a swap still covered at least 90% of the full weight.',warn=True)
    d.link('Test an answer in the browser',SITE+'#reach')
    d.link('Derivation, exact geometric checks and 216 comparisons',DOC+'reach-check.md')


def shared(d):
    d.page('Identifiability   /   A common time reference','The clocks can agree and still be wrong',
           'An error shared by every flight is invisible to a comparison between flights.')
    d.para('Translate the true start of a recording and all true flight times by the same amount. Every relative time in the propagation equation stays fixed. Under an opposite shift in the reported time reference, the input tables, recorded waveform and nominal start remain identical. This symmetry holds for curved trajectories and any number of passes.')
    y=d.y
    d.rectangle(L,y,SPAN,147,ALT)
    mid=L+305
    step=27
    for i,(t,label) in enumerate([(-3,'Earlier world'),(0,'Nominal reference'),(3,'Later world')]):
        v=y+20+i*34
        d.text(L+14,v-4,label,10,BOLD,INK)
        d.rule(mid-step*6,v,mid+step*6,v,LINE,1)
        col=ACCENT if i==1 else WARN
        x=mid+step*t
        d.rule(x-2*step,v,x+2*step,v,col,5)
        d.rectangle(x-2.3,v-6,4.6,12,INK)
    for k in range(-6,7,2):
        x=mid+step*k
        d.rule(x,y+105,x,y+109,MUTED)
        d.text(x,y+114,str(k),8.7,BOLD,MUTED,'center')
    d.text(mid,y+131,'Seconds relative to the nominal start',9,BOLD,INK,'center')
    d.y+=154
    d.note('Figure 19. Each tick in a horizontal band marks one possible true start. The band extends two seconds to either side. The extreme bands are disjoint. This thought experiment supplies no estimate of a real provider clock error.')
    d.sub('Which answer withstands a shared bias?')
    d.para('Keep the weights and move the reference over every bias between minus b and plus b seconds. For a given start, compute the lowest share inside its two-second tolerance. Then choose the start that makes this minimum largest. Do this once within the selected disk and again without any spatial restriction. The second calculation bounds the result at every possible location.')
    d.para('An integer start covers five integer clock samples. Between consecutive integers the sample window covers only four. A positive bias interval has its minimum in an open cell. It intersects at least the rounded-up value of 2b consecutive cells. Testing each such block at its midpoint suffices. At a boundary, moving an external block inward cannot lower the optimum because the external samples have zero weight.')
    d.callout('A ceiling that more flights cannot remove',
        'When b exceeds two seconds the worst share cannot exceed half the model weight. Otherwise two disjoint timing windows would together contain more than the available total. When b exceeds four seconds, three disjoint windows reduce the ceiling to one third.')
    d.note('A delayed message with a valid timestamp poses a different problem. Delays change which samples are available to a live decision. A common time error changes what every timestamp means.')
    d.link('Move the shared reference and inspect the bound',SITE+'#clock-bias')


def channels(d):
    q=clocks()
    g=q['groups']
    d.page('Generalization   /   Altered sound','A new set of recordings and clock labels',
           'Forty-eight synthetic sessions provide a paired comparison under a fixed change to the recording channel.')
    d.para('Use another 48 generated triples. Add two echoes, a filter, mild saturation and twelve-bit quantization to a copy. Compare two and three passes in each channel. Freeze all 192 decisions before grading any of their centres. Both channels share their flight paths and true place. The channel change models no particular device.')
    names=[('plain2','Original, two'),('plain3','Original, three'),('echo2','Altered, two'),('echo3','Altered, three')]
    def line(k,label):
        v=g[k]
        return [label,v['answers'],48-v['answers'],v['grid'][1],v['full'][1],v['safe'][1],v['selected'],v['subset'][1]]
    d.table(['Condition','Answers','Declines','Grid','Full','Omit','Kept','Kept hits'],
            [line(*r) for r in names],[118,70,67,45,45,48,48,69],step=19,highlight=(3,))
    d.note('Grid, Full and Omit count joint hits within 250 m and two seconds at the nominal clock. Kept requires at least half the weight under every one-pass omission and the full fit. A failed check does not qualify. Kept hits uses the omission centre.')
    v=g['echo3']
    d.callout('What the half-weight test retained',
        f"On the altered three-pass sessions it kept {v['selected']} of 48 attempts. {v['subset'][1]} were joint hits. The grid already hit on all 12 answers. The omission centre hit 11, so the comparison gives no reason to replace the grid. All 36 declines remain in the denominator.",warn=True)
    d.sub('Three possible clocks for the same inputs')
    d.table(['Condition','Earlier','Nominal','Later','Both extremes'],
            [[name,*g[k]['full'],0] for k,name in names],[142,80,82,70,112],step=17,highlight=(3,))
    d.note('Hits for the full centre. True clocks differ from the original by minus three, zero or plus three seconds. No answer can hit both extremes. Repeated measurements on a session do not increase the number of independent trials.')
    shared=q['common']['3']
    d.para(f"Both three-pass channels answered in {shared['n']} cases. On those common cases the original full centre hit {shared['original'][1]} times. The altered version hit {shared['altered'][1]} times. Different selection rates can hide that distinction.")
    d.note('The clock experiment conditions on fixed grid weights. The calculations cannot show whether any physical clock is wrong, identify an actual device or validate location accuracy in the field.')
    d.link('All scheduled outcomes, channel changes and error bounds',DOC+'reference-check.md')


def decisions(d,report):
    lineup(d,report)
    catalogue(d)
    geometry(d)
    shared(d)
    channels(d)
    combined_timing(d)
    new_channel(d)
    hindsight(d)
