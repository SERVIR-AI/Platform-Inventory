# ---------- helpers for the pages ----------
def cpt(c):
    """The middle of a country's largest piece on the map."""
    best=None
    for s in re.split(r'(?=M)',G['c'][c]):
        n=[float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',s)]
        if len(n)<6: continue
        xs,ys=n[0::2],n[1::2];a=(max(xs)-min(xs))*(max(ys)-min(ys))
        if not best or a>best[0]: best=(a,(max(xs)+min(xs))/2,(max(ys)+min(ys))/2)
    return best[1],best[2]
def numap(pts,label,vb='100 95 775 330'):
    """Numbered dots in hub colors. pts: number, country, hub key, title, x shift, y shift."""
    d=''
    for i,c,h,t,dx,dy in pts:
        x,y=cpt(c);x+=dx;y+=dy
        d+=f'<g class="nd"><circle cx="{x:.1f}" cy="{y:.1f}" r="9.5" fill="{V.HUB[h][1]}"/><text x="{x:.1f}" y="{y+4.4:.1f}" text-anchor="middle">{i}</text><title>{e(t)}</title></g>'
    return worldmap(d,label,vb)
SMALL={'fit':'Fit'}
def opener(img,h1,lead,more='',cr='',nums='',cap='',pic=False,low=True):
    return f'<section class="win open {"pic" if pic else "mo"}{" low" if low else ""}" style="background-image:url(assets/{img})"><div class="open-in">{cr}<h1>{h1}</h1><p class="open-lead">{lead}</p>{f"<p class=open-p>{more}</p>" if more else ""}{f"<dl class=onum>{nums}</dl>" if nums else ""}</div>{f"<p class=pic-cap>{cap}</p>" if cap else ""}</section>'
def onum(L): return ''.join(f'<div><dt>{t}</dt><dd>{n}</dd></div>' for n,t in L)
def heronums(P): return onum([(d.dt.get_text(strip=True),txt(d.dd.get_text(' ',strip=True))) for d in P.select('.g4-hero .g4-nums > div')])
def view(i,body,keepcls='plan-section g4',op='',jm='',endb=''): return f'<main id="{i}" class="view" hidden>{op}{jm}<div class="keep"><div class="{keepcls}">{body}</div></div>{endb}</main>'
def long_tables(s):
    for w in s.select('.table-scroll'):
        n=len(w.select('tbody tr'))
        if n>16: w['class']=w.get('class',[])+['tall'];w['tabindex']='0';w['role']='region';w['aria-label']=f'Table with {n} rows, scroll to read'
def plain(k,vid,img,lead,order=None,labels=None,ins=None,parent=None,h1=None,cut=1,pic=False,cap='',nums='',end_=None,chaps=None):
    """A page of headings, tables and notes, set in bands. Every part is kept. order: which headings, in which order. ins: new pictures placed before or after a heading."""
    P=load(k);w=P.select_one('.plan-section > .wrap');ins=ins or {};kids=[c for c in w.find_all(True,recursive=False)]
    title=h1 or txt(w.select_one('.section-head h2').get_text(' ',strip=True));dek=w.select_one('.section-dek');pre=[];parts=[]
    for c in kids:
        cl=c.get('class') or []
        if 'section-head' in cl or c is dek or c.name in('style','script'): continue
        if c.name=='h3': parts.append([c]);continue
        (parts[-1] if parts else pre).append(c)
    order=order or list(range(len(parts)));assert sorted(order)==list(range(len(parts))),(k,len(parts))
    out='';alt=[False];J=[]
    def band(h,rest,i=''):
        alt[0]=not alt[0];ps=[]
        rest=list(rest)
        while h and rest and rest[0].name=='p' and len(ps)<1 and len(rest[0].get_text().split())<95: ps.append(rest.pop(0))
        b=BeautifulSoup(''.join(str(r) for r in rest),'html.parser');long_tables(b)
        for t in b.select('p[style]'): t['class']=(t.get('class') or [])+['g4-after'];del t['style']
        hd=f'<header class="g4-head{"" if ps else " solo"}"><h3>{re.sub(r"^Fig. ?\w+(?: —|:) ","",h.decode_contents())}</h3><div>{"".join(str(p) for p in ps)}</div></header>' if h else ''
        return f'<div class="g4-band{" alt" if alt[0] else ""}" id="{i}"><div class="wrap">{fix(hd)}{fix(str(b))}</div></div>'
    if pre: out+=band(None,pre,f'{vid}-start')
    out+=ins.get('start','')
    cn=0
    for q in order:
        h=parts[q][0];i=h.get('id') or f'{vid}-{q+1}'
        if chaps and q in chaps:
            cn+=1;t,p,l=chaps[q];out+=chap(f'{vid}-c{cn}',cn,t,p);J.append((f'{vid}-c{cn}',cn,l))
        elif labels and q in labels: J.append((i,len(J)+1,labels[q]))
        out+=ins.get(('before',q),'')+band(h,parts[q][1:],i)+ins.get(('after',q),'')
    dk=fix(dek.decode_contents()) if dek else ''
    cr=crumb(*([('Overview','#overview')]+(parent or [])+[(title,None)]))
    op=opener(img,title,lead,dk,cr,nums,cap,pic)
    return view(vid,out,op=op,jm=jump(J) if J else '',endb=end_ or '')
E_=lambda h,p,*b:V.end(h,p,''.join(V.btn(t,u,'light' if i==0 else 'line') for i,(t,u) in enumerate(b)))
NEW={}
def grid(P,sel,cols,cap):
    """Every row and every question as one square, in the colors of the page."""
    m=P.select_one(sel);g='';W={}
    for c in m.find_all(True,recursive=False):
        if c.name=='h4': g+=f'<li class="gg">{txt(c.get_text(" ",strip=True))}</li>'
        if c.name=='details':
            n=c.select_one('.g4-name');nm=BeautifulSoup(str(n),'html.parser');[s.extract() for s in nm.select('small')]
            cells=''
            for x in c.select('.g4-chip')[:len(cols)]:
                k=next((CHIP.get(z) for z in x['class'] if z in CHIP),'c-na');lab=x.i.get_text();wd=(x.b.get_text() if x.b else x.get_text().replace(lab,'',1)).strip()
                if wd=='Existing tool, SERVIR':k='c-tool'
                if wd in('Out of scope','Not planned'):k='c-na'
                W[k]=wd;cells+=f'<i class="{k}" title="{e(txt(nm.get_text(strip=True)))}, {txt(lab).lower()}: {txt(wd)}"></i>'
            g+=f'<li><span>{txt(nm.get_text(" ",strip=True))}</span>{cells}</li>'
    od=['c-live','c-pass','c-test','c-built','c-has','c-tool','c-fail','c-wait','c-none','c-na']
    head=f'<li class="hh"><span></span>{"".join(f"<b>{c}</b>" for c in cols)}</li>'
    gs=re.split(r'(?=<li class="gg">)',g);gs=[x for x in gs if x];tot_=g.count('<li>');n=0;l=r=''
    for x in gs:
        if n<tot_/2-1: l+=x
        else: r+=x
        n+=x.count('<li>')
    return f'<figure class="hg" style="--c:{len(cols)}"><div class="hgw"><ul class="hgl">{head}{l}</ul><ul class="hgl">{head}{r}</ul></div><figcaption>{skey([(k,txt(W[k])) for k in od if k in W])}<span>{cap}</span></figcaption></figure>'
# ---------- GLOBAL RISK: same order as today, with chapters ----------
GR=load('04-global-risk');Bg=lambda i:GR.find(id=i);hp=GR.select('.g4-hero .g4-intro p');fg=GR.select_one('.g4-hero figure');
cases=GR.select('#gr-decisions .g4-ucs')[0].select('.g4-uc')
WH=['Bangladesh','Nepal','Malawi','Myanmar','Colombia','Peru','Philippines','Laos','Thailand','El Salvador','Bangladesh','Nepal'];SH=[(-7,2),(-10,3),(0,0),(-3,2),(0,0),(0,0),(0,0),(8,-3),(0,6),(0,0),(11,6),(9,-8)]
assert len(cases)==12
hk=[next(k for a,k in HUBN if a in c.select_one('.g4-hub').get_text()) for c in cases]
need_=[next(d.dd.get_text(' ',strip=True) for d in c.select('dl > div') if d.dt.get_text()=='Needs') for c in cases]
grl=''.join(f'<li style="--hub:{V.HUB[h][1]}"><b>{i}</b><span>{txt(c.h4.get_text(" ",strip=True))}<small>{txt(n)}</small></span></li>' for i,(c,h,n) in enumerate(zip(cases,hk,need_),1))
grmap=numap([(i,WH[i-1],hk[i-1],txt(c.h4.get_text()),*SH[i-1]) for i,c in enumerate(cases,1)],'World map of the twelve hazard services in the SERVIR archive')
grwhere=graf('gr-where','Where the twelve services are','Each number is a documented service, with the hazard it needs and when. Colors show the SERVIR hub.',f'<div class="mapfig wide">{grmap}<ol class="nl">{grl}</ol></div><p class="g4-after">One mark for each service, on a country it covers. Service 7 covers all of Southeast Asia, 6 covers three countries and 9 covers a region. Land outline from Natural Earth.</p>','alt')
grgrid=graf('gr-glance','23 hazards on three clocks, at a glance','The average-year column is nearly full. The next work is on what is happening now, and on the future climate. Chapter 3 gives the detail for each hazard.',grid(GR,'#gr-matrix .g4-matrix',['Now','Average year','Future climate'],'Drawn from the table of hazards in chapter 3.'))
sv=GR.select_one('.g4-status')
JG=spine('gr','Who is at risk');GN=hero_nums(GR)
gcell=C3(c['class'][1] for c in GR.select('#gr-matrix details .g4-chip'));GT=sum(n for k,n in gcell.items() if k!='s-na');GRAN=gcell['s-live']+gcell['fs-test'];assert (GT,gcell['s-live'],GRAN)==(66,21,23)
# The choices are those of the SERVIR-GRP readme and of this page.
grstrat=graf('gr-strategy','The strategy in five choices','Open data on hazards exists, but today an analyst has to join it by hand. SERVIR-GRP turns it into one comparable set of maps and losses that any country can read and check.','<ol class="fs-five"><li><b>Work anywhere first</b>Every model runs for any place on Earth, so no country has to wait for its own model.</li><li><b>Use the finest data a place has</b>Global data is the floor. Where a region has better data, the model swaps to it.</li><li><b>Start from published science</b>Each hazard begins with a review of the literature, and every method cites its source.</li><li><b>Put all hazards on shared years</b>Each model writes to the same table of simulated years, so losses can be added up and counted once.</li><li><b>Test on the record, and show the misses</b>Models are compared with what really happened. Results that miss are shown beside those that pass.</li></ol><h4 class="fs-sub">From open data to a yearly loss</h4><p class="fs-lead">All 23 hazards follow the same five steps, so their results can be set side by side.</p><ol class="mf-flow five"><li><b>Open data</b> weather, earthquakes, rivers, land</li><li><b>Hazard map</b> how strong, how often, where</li><li><b>What is in the way</b> people, buildings, crops and land</li><li><b>Damage</b> what that strength does to each of them</li><li><b>Yearly loss</b> an average year, and a rare bad one</li></ol>','alt')
grchecks='<div class="g4-band new" id="gr-checks"><div class="wrap">'+four_checks('These are the same four checks that the other two platforms use. A part is one hazard on one clock.',[(GRAN,GT,'It runs on real data','Every hazard has run for the average year. The future-climate code is built but not tested, and the other parts are not ready.'),(0,GT,'It runs inside SERVIR','The live server answers risk questions from maps it already holds. None of these models has sent it a result yet, so those answers are not counted here.'),(gcell['s-live'],GT,'It passes its own test','All of these pass only in part, meaning in some places and for some measures. Many pass marks were set after the first scores.'),(0,GT,'It goes live','Outside reviewers have to see the results first. None has reviewed one yet.')])+'</div></div>'
grb=caution(fix(sv),'Tested, not yet approved for decisions.','It is tested, and not yet approved. ')+chap('gr-1',1,'The picture, from open data to a yearly loss','How we chose to build it, and the state of every part.')+own_nums(GN[:3])+grstrat+grgrid+grchecks+chap('gr-2',2,'Who needs it, and for which decision','Twelve documented services, each with a named agency.')+fix(Bg('gr-decisions'))+grwhere+chap('gr-3',3,'What we have built','Every hazard model, its status, and the services that other software can call.')+fix(Bg('gr-matrix'))+fix(Bg('risk-services'))+'<p class="wrap mcplink"><a class="go" href="#mcp">See what the SERVIR MCP holds, and what each platform adds</a></p>'+chap('gr-4',4,'Who and what is at risk','People first, then the services and the nature they depend on. Then choose a hazard and a country to see which model is used there.')+fix(Bg('gr-counted'))+graf('gr-covered','What each hazard model counts today',f'{RCN["people"]["yes"]} of the 23 models count people. None counts vulnerable groups in full yet, and infrastructure and environment are only started.',risk_grid(),'alt')+fix(Bg('gr-lifelines'))+fix(Bg('gr-at-risk-plan'))+chap('gr-5',5,'The evidence: maps, and how good they are','What a planner can read today, and how close it comes to the record.')+fix(Bg('gr-maps'))+fix(Bg('gr-tests'))+fix(Bg('gr-country'))+chap('gr-6',6,'How it compares, and how it fits','Next to the industry, and inside the shared SERVIR platform.')+fix(Bg('gr-compare'))+fix(Bg('gr-architecture'))+chap('gr-7',7,'What comes next','The next steps, in order, and where to read more.')+fix(Bg('gr-next-steps'))
NEW['global-risk']=view('global-risk',grb,op=opener('hero-bengal-delta.jpg','Global Risk',txt(hp[0].get_text()),txt(hp[1].get_text()),crumb(('Overview','#overview'),('Platforms',''),('Global Risk',None)),nums4(GT,GRAN,'risk'),txt(fg.figcaption.get_text(' ',strip=True)),True,False),jm=jump(JG),endb=deeper('One page for each hazard, with equations, data, test results, limits and papers.','#global-risk-methods','#global-risk-engineering'))
# ---------- METHODS: one front page and one page per model, for each section in MSEC ----------
MWORD={'methods':('Global Risk','#global-risk','hero-bengal-delta.jpg','How each of the 23 hazards is modeled, tested and mapped.','23 hazards, one page each.'),
'methods-food':('Food Security','#food-security','hero-africa-soil-moisture.jpg','How each part is modeled, tested and mapped, from the field to the people.','One page for each part, from the field to the people.'),
'methods-nrm':('Natural Resource Management','#nrm','hero-mekong-tree-cover.jpg','How each theme is measured, tested and mapped.','One page for each theme.')}
MTH={}
for fd,px,front,mv in MSEC:
    nm_,u,img,ld,each=MWORD[fd];w=load(front).select_one('.plan-section > .wrap')
    lead=fix(w.select_one('.mf-lead').decode_contents());body=''.join(fix(c) for c in w.find_all(True,recursive=False) if not {'section-head','mf-lead'}&set(c.get('class') or []))
    NEW[mv]=view(mv,f'<div class="wrap hubw">{body}</div>','plan-section mf-hub',opener(img,nm_+': methods',ld,lead,crumb(('Overview','#overview'),(nm_,u),('Methods',None)),pic=True),endb=E_('See what the models show','The main page has the status, the use cases, the maps and the tests in one place.',(nm_,u)))
    MTH[mv]={}
    for f in sorted(glob.glob(R+fd+'/*.html')):
        M=BeautifulSoup(open(f,encoding='utf-8').read(),'html.parser').main;v=px+f.split('/')[-1][:-5]
        same_words(M)
        if fd=='methods': risk_line(M,v[len(px):])
        NEW[v]=f'<main id="{v}" class="view" hidden><div class="keep"><div class="mf">'+risk_fill(''.join(fix(c,v+'-') for c in M.find_all(True,recursive=False)))+'</div></div>'+E_('Read the other methods',each,('All methods','#'+mv),(nm_,u))+'</main>';MTH[mv][v]=txt(M.h1.get_text(' ',strip=True))
PG=[('Overview','#overview'),('Global Risk','#global-risk')]
mbtn=lambda v:((('Methods','#'+v),) if v in MTH else ())
# ---------- ENGINEERING PAGES ----------
NEW['global-risk-engineering']=plain('04-global-risk-engineering','global-risk-engineering','hero-bengal-delta.jpg','How the models run, connect and share data.',parent=PG[1:],pic=True,labels={0:'Use case notes',2:'How the models work',3:'How it connects',4:'The calls',5:'Exposure',6:'Build detail',7:'Standards',8:'Already built',9:'Partners',10:'Agents'},end_=E_('Back to the results','Status, use cases, maps and tests.',('Global Risk','#global-risk'),('Methods','#global-risk-methods')))
NEW['food-security-engineering']=plain('05-food-security-engineering','food-security-engineering','hero-africa-soil-moisture.jpg','How the models run, connect and share data.',parent=[('Food Security','#food-security')],pic=True,labels={0:'Use case notes',2:'How the models work',3:'The 34 elements',4:'How it connects',5:'Exposure',6:'Build detail',7:'Already built',8:'Partners',9:'Agents'},end_=E_('Back to the results','Status, crops, use cases, maps and tests.',('Food Security','#food-security'),*mbtn('food-security-methods')))
NEW['nrm-engineering']=plain('06-nrm-engineering','nrm-engineering','hero-mekong-tree-cover.jpg','How the parts were designed to connect.',parent=[('Natural Resource Management','#nrm')],pic=True,order=[7,0,1,2,3,4,5,6],labels={0:'Build matrix',1:'How it connects',2:'Rights and accounting',3:'Build detail',4:'Already built',5:'Partners',6:'Agents',7:'Use cases'},end_=E_('Back to the results','Status, themes, use cases, maps and tests.',('Natural Resource Management','#nrm'),*mbtn('nrm-methods'),('Themes in detail','#nrm-themes')))
# ---------- NRM ----------
NP=load('06-nrm');Bn=lambda i:NP.find(id=i);hp=NP.select('.g4-hero .g4-intro p');fg=NP.select_one('.g4-hero figure');
nc=NP.select('#nrm-users .g4-uc');assert len(nc)==12
NW=['Nepal','Cambodia','Peru','Colombia','Ghana','Ecuador','Guyana','Laos','Rwanda','Ecuador','Brazil','Vietnam'];NS=[(0,0),(-6,6),(0,8),(0,0),(0,0),(-14,-5),(0,0),(-9,-6),(0,0),(-9,11),(-34,3),(14,2)]
nk=[next(k for a,k in HUBN if a in c.select_one('.g4-hub').get_text()) for c in nc]
nrl=''.join(f'<li style="--hub:{V.HUB[h][1]}"><b>{i}</b><span>{txt(c.h4.get_text(" ",strip=True))}</span></li>' for i,(c,h) in enumerate(zip(nc,nk),1))
nwhere=graf('nrm-where','Where the twelve services are','Six of the twelve are in the Amazon and its neighbors. Colors show the SERVIR hub.',f'<div class="mapfig wide">{numap([(i,NW[i-1],nk[i-1],txt(c.h4.get_text()),*NS[i-1]) for i,c in enumerate(nc,1)],"World map of the twelve land and nature services in the SERVIR archive")}<ol class="nl">{nrl}</ol></div><p class="g4-after">One mark for each service, on a country it covers. Service 8 covers the Lower Mekong, and 11 covers parts of Brazil and Peru. Land outline from Natural Earth.</p>','alt')
ngrid=graf('nrm-glance','Twelve themes and three questions, at a glance','Looking ahead is the thinnest column. Chapter 4 gives the detail for each theme.',grid(NP,'#nrm-themes .g4-matrix',['Alerts','Each year','Looking ahead'],'Drawn from the table of themes in chapter 4.'))
JN=spine('nrm','Themes and climate');NN=hero_nums(NP)
def nb(i): return fix(Bn(i))
NRAN=NP.select('.fs-checks strong')[0].get_text().split()[0];nst=NP.select_one('.g4-status');nth,ntwo=themes_band(Bn('nrm-themes'))
nbody=caution(fix(nst),'A plan with a first live piece, not ready for decisions.','This is a plan with a first live piece. ')+chap('nrm-1',1,'The picture, from first alert to recovery','How we chose to build it, and the state of every part.')+own_nums([NN[0],NN[2]])+nb('nrm-strategy')+nb('nrm-dashboard')+chap('nrm-2',2,'Who needs it, and for which decision','Twelve services with a named institution, and the gaps between them.')+nwhere+nb('nrm-users')+chap('nrm-3',3,'What we have built','What exists for each theme, and the services that other software can call.')+ngrid+nb('nrm-services')+'<p class="wrap mcplink"><a class="go" href="#mcp">See what the SERVIR MCP holds, and what each platform adds</a></p>'+chap('nrm-4',4,'Theme by theme, and a warmer climate','What we know about each theme today, and what changes next.')+nt_part('nrm-fit',cls=' alt')+when(nth)+nt_part('nrm-rights',ntwo)+nt_part('nrm-traps',cls=' alt')+nb('nrm-climate')+nt_part('nrm-scenarios',next_line(),' alt')+chap('nrm-5',5,'The evidence so far','Maps from the starting data, the first test results, and the places that go first.')+nb('nrm-maps')+nb('nrm-tests')+nb('nrm-verdicts')+nb('nrm-actions')+nb('nrm-places')+chap('nrm-6',6,'How it fits with others, and with SERVIR','What others do better, what runs on the shared platform, and what is on its way to the MCP.')+nb('nrm-compare')+nt_fold('nrm-partners')+nt_fold('nrm-wider')+nb('nrm-architecture')+chap('nrm-7',7,'What comes next','The next steps, the risks, and where to read more.')+nb('nrm-next')
NEW['nrm']=view('nrm',nbody,op=opener('hero-mekong-tree-cover.jpg','Natural Resource Management',txt(hp[0].get_text()),txt(hp[1].get_text()),crumb(('Overview','#overview'),('Platforms',''),('Natural Resource Management',None)),nums4(NN[1][0],NRAN,'nrm'),txt(fg.figcaption.get_text(' ',strip=True)),True,False),jm=jump(JN),endb=deeper('Every theme, every ecosystem service and every test, in full.','#nrm-methods','#nrm-engineering'))
# ---------- SERVICES ----------
SV9=load('09-services');T9=SV9.select('table');HB=[('sa',2),('eap',3),('wa',4),('esa',5),('tsa',6),('mac',7)]
SK=[('Operational','c-pass'),('Active','c-has'),('In development','c-built'),('Dormant','c-wait'),('No longer active','c-fail'),('Status unclear','c-none')]
cnt9={};named={}
CT={c:c for c in G['c']};CT.update({'Laos':'Laos','NE India':'India','Tanzania':'Tanzania'})
for h,i in HB:
    rs=[[td.get_text(' ',strip=True) for td in r.find_all('td')] for r in T9[i].select('tbody tr')];cnt9[h]=C3(r[4] for r in rs);assert not set(cnt9[h])-{a for a,_ in SK},set(cnt9[h]);named[h]={c:1 for c in G['c'] for r in rs if re.search(r'\b'+re.escape(c)+r'\b',r[2])}
tot9=sum(cnt9.values(),C3());assert sum(tot9.values())==123 and tot9['Operational']==24 and tot9['Active']==50 and tot9['Status unclear']==30,tot9
bars9=''.join(f'<li><span>{V.hub(h)}<b>{sum(cnt9[h].values())}</b></span><div style="width:{sum(cnt9[h].values())/42*100:.1f}%">{sbar([(k,cnt9[h][s],s.lower()) for s,k in SK])}</div></li>' for h,_ in sorted(HB,key=lambda x:-sum(cnt9[x[0]].values())))
seen={};
for h,_ in HB:
    for c in named[h]: seen.setdefault(c,h)
skip={'United States of America','France'}
wm=worldmap(''.join(f'<path style="fill:{V.HUB[h][1]}" class="hc" d="{G["c"][c]}"><title>{c}, {V.HUB[h][0]}</title></path>' for c,h in seen.items() if c not in skip),'World map of the countries named in each hub\'s list of services')
s1=graf('services-map','123 services in six hubs','Each hub runs its own services. South Asia lists the most, and Mesoamerica and the Caribbean the fewest, partly because some hubs publish more than others.',f'<div class="mapfig">{wm}<ul class="hubl big">{"".join(f"<li>{V.hub(h)}<b>{sum(cnt9[h].values())}</b></li>" for h,_ in HB)}</ul></div><p class="g4-after">Colored where a hub names the country for at least one service. A country named by two hubs takes the color of the first in the list. A hub can cover more countries than its services name. Land outline from Natural Earth.</p>')
s2=graf('services-bars','What each hub\'s own pages say','74 of the 123 are operational or active. 30 could not be classified, mostly because their pages did not open.',f'<ul class="cbl">{bars9}</ul>{skey([(k,s) for s,k in SK])}<p class="g4-after">Counted from the tables below. The bars share one scale, so a longer bar means more services.</p>','alt')
_L=load
def load(k):
    P=_L(k)
    if k=='09-services':
        for h in P.select('h3.subhead'):
            t=h.find(string=True,recursive=False)
            for o,n in (('Hindu Kush Himalaya','South Asia: Hindu Kush Himalaya'),('Southeast Asia','East Asia and the Pacific: Southeast Asia'),('Eastern & Southern Africa','Eastern and Southern Africa'),('Central America','Mesoamerica and the Caribbean: Central America')):
                if t and t.strip()==o: t.replace_with(n+' ')
    return P
NEW['services']=plain('09-services','services','globe-africa.webp','Every service the hubs have completed, started or retired.',order=[2,1,3,4,5,6,7,8,0,9],labels={2:'Status',1:'The six hubs',3:'South Asia',4:'East Asia and the Pacific',5:'West Africa',6:'Eastern and Southern Africa',7:'Tropical South America',8:'Mesoamerica and the Caribbean',0:'Worth restarting',9:'What it changes'},ins={'start':s1+s2},nums=onum([(123,'services in six hubs'),(24,'operational'),(50,'active'),(6,'retired or dormant, and worth a second look')]),end_=E_('See what NASA already offers','34 assets that the platforms can use instead of building their own.',('NASA assets','#nasa'),('SERVIR MCP','#mcp')))
# ---------- NASA ----------
N10=load('10-nasa');t0,t1=N10.select('table')[:2]
def rows_(t): return [[td for td in r.find_all('td')] for r in t.select('tbody tr')]
def nm(td):
    b=td.find('b');return txt((b or td).get_text(' ',strip=True))
def dm(rows,cols,f): return '<table class="dm"><thead><tr><th scope="col">Asset</th>'+''.join(f'<th scope="col">{c}</th>' for c in cols)+'</tr></thead><tbody>'+''.join(f'<tr><th scope="row">{nm(r[0])}</th>'+''.join(f'<td>{"<i></i><span class=sr>yes</span>" if x else ""}</td>' for x in f(r[3].get_text(" ",strip=True)))+'</tr>' for r in rows)+'</tbody></table>'
def clk(t):
    if 'All three' in t: return [1,1,1]
    m=re.search(r'Clocks? (\d)(?:\D(\d))?',t)
    if not m: return [1,0,0]
    a=int(m[1]);b=int(m[2] or a);return [int(a<=i<=b) for i in(1,2,3)]
srv=lambda t:[int('Both' in t or 'Food' in t),int('Both' in t or 'NRM' in t)]
r0,r1=rows_(t0),rows_(t1);assert (len(r0),len(r1))==(12,11)
n1=graf('nasa-map','Which gap each asset fills','Left, the clock that each Global Risk asset serves. Right, the platform that each land and food asset serves. Shared parts, such as data access and training, are listed further down.',f'<div class="g4-two">{dm(r0,["Now","Average year","Future climate"],clk)}{dm(r1,["Food Security","Natural Resource Management"],srv)}</div><p class="g4-after">Drawn from the tables below. FIRMS is already in use for fires happening now.</p>')
NEW['nasa']=plain('10-nasa','nasa','globe-horizon.webp','What NASA already runs, so SERVIR does not have to build it.',labels={0:'Global Risk',1:'Food and land',2:'Shared parts',3:'What it changes'},ins={'start':n1},parent=[('Services','#services')],h1='NASA assets beyond SERVIR',nums=onum([(34,'assets in this register'),(12,'for Global Risk'),(11,'for food and land')]),end_=E_('See the services in the hubs','123 services, with their users and status.',('Hub services','#services')))
# ---------- ARCHITECTURE ----------
A1=load('02-gateway');pt=A1.select('table')[2];
def lad(rows): return '<ol class="lad">'+''.join(f'<li class="{c}"><b>{a}</b><span>{s}</span></li>' for a,s,c in rows)+'</ol>'
PR=[]
for r in pt.select('tbody tr'):
    td=r.find_all('td');p=td[1].select_one('.pill').get_text(strip=True);PR.append((txt(td[0].get_text(' ',strip=True)),p,{'Live':'c-pass','Partly built':'c-built','Design only':'c-wait','Not built':'c-none'}[p]))
a1=graf('architecture-now','How much of it exists today','The MCP server is live. The job layer and the data catalog are partly built. The front door is not built yet.',lad(PR)+'<p class="g4-after">Status on December 21, 2026. The <a href="#gateway">Gateway page</a> explains each part.</p>')
NEW['architecture']=plain('01-architecture','architecture','globe-network.webp','One shared system, three platforms on top.',labels={0:'The shared system'},ins={('after',0):a1},end_=E_('See each part up close','The gateway and the code, the GeoAI strategy, and the parts that all three platforms share.',('Gateway','#gateway'),('GeoAI strategy','#geoai'),('Shared parts','#shared-infra')))
TR=[('Wrap as MCP','c-pass'),('Migrate','c-has'),('In place','c-live'),('Review','c-built'),('Capacity material','c-test'),('Archive','c-none')]
orgs=[];rt=[t for t in A1.select('table') if t.th.get_text()=='Repository' and 'Triage' in t.get_text()[:120]]
hs=[h.get_text(' ',strip=True) for h in A1.select('.plan-section > .wrap > h4')];rh=[h for h in hs if 'repos' in h];assert len(rt)==len(rh)==7,(len(rt),rh)
for h,t in zip(rh,rt): orgs.append((re.search(r'github\.com/([\w-]+)',h)[1],C3(r.find_all('td')[4].get_text(' ',strip=True) for r in t.select('tbody tr'))))
to=sum((c for _,c in orgs),C3());print('triage',dict(to));assert sum(to.values())==263
orgs.sort(key=lambda x:-sum(x[1].values()))
g1=graf('gateway-triage','263 repositories, and what to do with each','Only 52 hold something worth connecting to the platform. Most of the rest is old code to archive or check.',f'<figure class="cbig">{sbar([(k,to[s],s) for s,k in TR])}{skey([(k,f"<b>{to[s]}</b> {txt(s)}") for s,k in TR])}</figure><h4 class="fs-sub">By GitHub organization</h4><ul class="cbl">'+''.join(f'<li><span>{o}<b>{sum(c.values())}</b></span><div style="width:{sum(c.values())/132*100:.1f}%">{sbar([(k,c[s],s) for s,k in TR])}</div></li>' for o,c in orgs)+'</ul><p class="g4-after">Counted from the tables below.</p>')
arch_=[('Architecture','#architecture')]
NEW['gateway']=plain('02-gateway','gateway','globe-network.webp','One way in for every model, alert and map.',labels={0:'Wrap once',1:'Gateway parts',2:'What runs today',5:'Being built now',6:'The live server',3:'Moving the code',4:'Any AI model',7:'All 263 repositories'},order=[0,1,2,5,6,4,3,7],ins={('before',7):g1},parent=arch_,h1='Gateway and integration',end_=E_('See what the live server holds','What is in the SERVIR MCP today, and what each platform adds.',('SERVIR MCP','#mcp'),('Shared parts','#shared-infra')))
G3=load('03-geoai');tt=G3.select('table')[2]
st_='<ol class="stair">'+''.join(f'<li><b>{txt(r.find_all("td")[0].get_text(strip=True))}</b><p>{fix(r.find_all("td")[1].decode_contents())}</p></li>' for r in tt.select('tbody tr'))+'</ol>'
g=plain('03-geoai','geoai','globe-horizon.webp','The principles that every platform is built against.',labels={0:'Six principles',1:'Six pillars',2:'Technology',3:'Safeguards',4:'Building skills'},parent=arch_,h1='GeoAI strategy',end_=E_('See the roadmap','Four phases, 2026 to 2030, and 23 tracked decisions.',('Roadmap to 2030','#decisions')))
gx=BeautifulSoup(g,'html.parser');tx=next(t for t in gx.select('table') if t.th and t.th.get_text()=='Tier');tx.find_parent(class_='table-scroll').replace_with(BeautifulSoup(st_,'html.parser'));NEW['geoai']=str(gx)
g=plain('07-shared-infra','shared-infra','globe-network.webp','Built once, and used by all three platforms.',labels={0:'Five shared signals',1:'Shared parts',2:'Who it is for',3:'Hubs'},parent=arch_,h1='Shared parts',end_=E_('See how it all fits','The shared system from top to bottom.',('Architecture','#architecture'),('Gateway','#gateway')))
gx=BeautifulSoup(g,'html.parser');tx=gx.select('table')[0];tx['class']=['sig']
for r in tx.select('tbody tr'):
    for c in r.find_all('td')[1:]:
        z=c.get_text(strip=True)
        if z in('Not given','—'): c.string='Not used';c['class']=['no']
        else: c['class']=['yes']
NEW['shared-infra']=str(gx)
