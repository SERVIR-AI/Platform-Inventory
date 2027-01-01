"""What the three platforms share: chapter order, opening numbers, the caution line, the four checks, and the words of the methods pages."""
# ---------- CHAPTERS: the same seven on every platform page. Only the fourth is the platform's own. ----------
SPINE=['The picture','Who needs it','What we have built',None,'Evidence','How it fits','What comes next']
def spine(v,own): return [(f'{v}-{i}',str(i),t or own) for i,t in enumerate(SPINE,1)]
CAUTION='<b>Work in progress, not ready for decisions.</b> '
def caution(s,was,now):
    """Every page opens its status line with the same sentence. What was said there before follows it."""
    a=f'<b>{was}</b>';assert a in s,was
    return s.replace(a,CAUTION+now)
def tested(pid):
    """Services of one platform: how many pass a test in part, and how many there are."""
    p=next(p for p in S['platforms'] if p['id']==pid);r=[s for g in p['groups'] for s in g['services']]
    return sum(s['test']=='passed' for s in r),len(r)
def nums4(parts,ran,pid):
    a,b=tested(pid)
    return ''.join(f'<div><dt>{t}</dt><dd>{n}</dd></div>' for n,t in ((parts,'parts in the plan'),(ran,'have run on real data'),(a,f'of {b} services pass a test in part'),(0,'confirmed by an outside reviewer so far')))
def own_nums(L):
    """The platform's own numbers, kept in full under the shared ones."""
    return '<div class="wrap"><dl class="own-n">'+''.join(f'<div><dd>{n}</dd><dt>{t}</dt></div>' for n,t in L)+'</dl></div>'
def hero_nums(P): return [(re.match(r'\d+',d.get_text(strip=True))[0],txt(d.dd.get_text(' ',strip=True))) for d in P.select('.g4-hero .g4-nums > div')]
def four_checks(intro,rows):
    return '<div class="fs-checkbox"><h4>Four checks before anyone relies on a result</h4><p>'+intro+'</p><ol class="fs-checks">'+''.join(f'<li><strong>{a} <small>of {n}</small></strong><span class="fs-meter"><i style="width:{100*a/n:.1f}%"></i></span><h5>{h}</h5><p>{p}</p></li>' for a,n,h,p in rows)+'</ol></div>'
def deeper(p,m,eng): return V.end('Go deeper into the methods',p+' The SERVIR MCP page shows what an AI assistant can ask SERVIR today, and what the three platforms add.',V.btn('Methods',m)+V.btn('SERVIR MCP','#mcp','line')+V.btn('Engineering detail',eng,'line'))
WHEN={'Alerts':'Now','Each year':'Each year','Looking ahead':'Future','Where it grows':'Each year','How it is doing':'Now','What it will give':'This season','As it warms':'Future'}
def when(s):
    """A small shared tag over the questions of a table: now, each year or the future."""
    b=BeautifulSoup(s,'html.parser')
    for x in b.select('.g4-cols span'):
        k=x.get_text(strip=True)
        if k in WHEN and WHEN[k]!=k: x.append(BeautifulSoup(f'<small class="when">{WHEN[k]}</small>','html.parser'))
    return str(b)
# ---------- METHODS PAGES: the same names for the same parts ----------
HEADS={'Example map':'Example results','Example maps':'Example results','Maps and charts':'Example results','Charts':'Example results',
 'Equations':'Key equations','The method, step by step':'How to do it, step by step','Every method in full':'How to do it, method by method',
 'The maps it makes':'What it makes','What it writes':'What it makes','What comes out':'What it makes','Data':'Data and versions','Data that goes in':'Data and versions',
 'By region and climate zone':'By region','Where it runs':'By region','By country and region':'By region','Best method by region':'By region','Place by place':'By region',
 'What it cannot do':'What it cannot do yet','What none of them can do':'What they cannot do yet',
 'Live conditions and future climate':'Now and in the future','Now, and in a warmer climate':'Now and in the future','Now, every year, and the future':'Now and in the future'}
STATE={'Checked':('Passes in part','s-live'),'First real runs':('In testing','fs-test'),'Started':('In testing','fs-test'),'Passes in part':('Passes in part','s-live'),'In testing':('In testing','fs-test'),
 'Built, not tested':('Built, not tested','s-build'),'Failed its test':('Failed its test','s-gap'),'No model, on purpose':('No model, on purpose','s-na')}
MARK={'Passed':'Met','Passed in part':'Met in part','Passed in the places named':'Met in the places named','No limit set':'No mark set','Can’t tell':'Too close to call','No verdict':'Too close to call','Met its limit':'Met','Missed its mark':'Missed','Did not pass':'Missed'}
FOODC={'#5f7f1f':'#2380b0','#b3372c':'#c2521c'}  # met and missed, in the colors of the other methods pages
def same_words(M):
    """One set of section names, status words and verdicts for all methods pages. Only these labels change."""
    for h in M.select('section.mf-sec > h2'):
        t=h.get_text(strip=True)
        if t in HEADS:
            h.string=HEADS[t];a=M.select_one(f'.mf-toc a[href="#{h.parent["id"]}"]')
            if a: a.string=HEADS[t]
    for c in M.select('.mf-status .g4-chip'):
        w,k=STATE[c.get_text(strip=True)];c.string=w;c['class']=['g4-chip',k]
    for v in M.select('.mf-v,.mf-key span'):
        n=next((x for x in reversed(v.contents) if type(x) is NavigableString and x.strip()),None)
        if n is None: continue
        t=n.strip()
        if t in MARK: n.replace_with(MARK[t])
        elif re.fullmatch(r'(All \d+|\d+ of \d+) passed',t): n.replace_with(t.replace('passed','met'))
    for g in M.select('#tests figure'):
        h=str(g)
        if '#1b6a94' in h: continue  # blue already means something else in this chart
        for a,b in FOODC.items(): h=h.replace(a,b)
        if 'Can’t tell' in h: h=h.replace('#a5b3c0','#dba520').replace('Can’t tell','Too close to call')
        g.replace_with(BeautifulSoup(h,'html.parser'))
