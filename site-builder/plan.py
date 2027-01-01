"""The roadmap page and the sources page. Words come from source/roadmap.html and source/sources.html."""
def S_(i,h,p,b,cls=''): return f'<section class="sec {cls}" id="{i}"><div class="head"><h2>{h}</h2><div class="head-text">{p}</div></div>{b}</section>'
def inner(n):
    """The words inside one part, fixed for the page. A decision that is named links to its card."""
    return re.sub(r"Decision #(\d+)",r'<a href="#decision-\1">Decision #\1</a>',fix(n.decode_contents()))
bare=lambda n:txt(n.get_text(' ',strip=True))
def page_(vid,h1,img,lead,dek,nums,J,body,end_):
    cr=crumb(('Overview','#overview'),('Plan and sources',''),(h1,None))
    return f'<main id="{vid}" class="view planp" hidden>{opener(img,h1,lead,dek,cr,nums)}{jump(J)}{body}{end_}</main>'
# ---------- ROADMAP ----------
DP=load('roadmap');dt=DP.select('table');h3=DP.select('h3.subhead');DC=[]
for t in dt[:2]:
    for r in t.select('tbody tr'):
        c=r.find_all('td');DC.append((int(c[0].get_text()),fix(c[1].decode_contents()),bare(c[1]),c[2].get_text(' ',strip=True),inner(c[3])))
assert [d[0] for d in DC]==list(range(1,24))
dk={'Resolved':'c-pass','Resolved to a process':'c-pass','Part-resolved':'c-built','Open':'c-fail','New':'c-test'}
settled=[d for d in DC if d[3].startswith('Resolved')];left=[d for d in DC if d not in settled];n_=C3(d[3] for d in left)
assert [d[0] for d in settled]==[*range(1,12),13,14] and (n_['Part-resolved'],n_['New'])==(1,1)
strip='<ol class="dq dstrip">'+''.join(f'<li class="{dk[s]}" title="{e(p)}, {txt(s).lower()}"><a href="#decision-{n}"><b>{n}</b><span class="sr">{p}</span><small class="sr">{txt(s)}</small></a></li>' for n,_,p,s,_ in DC)+'</ol>'
strip+=f'<ul class="ck dkey"><li><i class="c-pass"></i><b>{len(settled)}</b> resolved, with an agreed direction</li><li><i class="c-built"></i><b>1</b> resolved in part</li><li><i class="c-fail"></i><b>{n_["Open"]}</b> open</li><li><i class="c-test"></i><b>1</b> new</li></ul>'
def dcards(L): return '<ol class="dcs">'+''.join(f'<li id="decision-{n}"><div class="dtop"><b>{n}</b><span><i class="{dk[s]}"></i>{txt(s)}</span></div><h3>{h}</h3><p><small>What is left</small>{r}</p></li>' for n,h,_,s,r in L)+'</ol>'
nt=DP.select_one('.note');gate=[('12','Contact the global-platform maintainers','Not yet contacted','c-fail'),('14','Move the chosen repositories into SERVIR-AI','Mapped, not moved','c-built'),('9','Build the first three agents','Waiting','c-none'),('','Agents of all three platforms build on the gateway','Waiting','c-none')]
nb=nt.strong.get_text(strip=True).rstrip('.');nt.strong.extract()
gates='<ol class="gate">'+''.join(f'<li>{f"<small><a href=#decision-{n}>Decision #{n}</a></small>" if n else "<small>Then</small>"}<b>{t}</b><span><i class="{k}"></i>{s}</span></li>' for n,t,s,k in gate)+'</ol>'
YR={'I':(1,1,3),'II':(2,2,3),'III':(3,2,3),'IV':(4,2,2)};rows=''
for r in dt[2].select('tbody tr'):
    c=r.find_all('td');n,t=re.split(' — ',c[0].get_text(' ',strip=True));a,b,w=YR[n];on=c[1].select_one('.pill')
    if on: on.extract()
    rows+=f'<li><div class="gn"><b>{n}</b><h3>{txt(t)}</h3></div><div class="gb"><span class="gbar{" cur" if on else ""}" style="grid-column:{a}/span {b}">{bare(c[1])}{", underway" if on else ""}</span>{"<span class=carry>carries into 2027</span>" if on else ""}<p style="grid-column:{a}/span {w}">{inner(c[2])}</p></div></li>'
road=f'<div class="rgantt"><div class="gy" aria-hidden="true"><span></span><div>'+''.join(f'<span>{y}</span>' for y in range(2026,2031))+f'</div></div><ol>{rows}</ol></div>'
dek_=DP.select_one('.section-dek');rp=h3[2].find_next_sibling('p')
NEW['decisions']=page_('decisions','Roadmap to 2030','globe-horizon.webp','Four phases, the 23 decisions behind them, and the two that hold up the rest.',inner(dek_),onum([(4,'phases to 2030'),(23,'tracked decisions'),(len(settled),'with an agreed direction'),(n_['Open'],'still open')]),
    [('gate',1,'What comes first'),('roadmap',2,'Four phases'),('decisions-board',3,'All 23 decisions'),('decisions-open',4,'Still to settle'),('decisions-settled',5,'Settled')],
    S_('gate',nb,f'<p>{inner(nt)}</p>',gates)
    +S_('roadmap',fix(h3[2].decode_contents()),f'<p>{inner(rp)}</p>',road,'tint')
    +S_('decisions-board','23 decisions, at a glance',f'<p>{len(settled)} have an agreed direction. {n_["Open"]} are open, one is settled in part and one is new. Settled does not mean finished: most still have a next step.</p>',strip)
    +S_('decisions-open',f'{len(left)} decisions still to settle',f'<p>{fix(h3[1].decode_contents())}.</p>',dcards(left),'tint')
    +S_('decisions-settled',f'{len(settled)} decisions with an agreed direction',f'<p>{fix(h3[0].decode_contents())}.</p>',dcards(settled)),
    E_('Check where a fact comes from','Terms, documents, code and catalogs behind this plan.',('Sources and naming','#appendix')))
# ---------- SOURCES AND NAMING ----------
AP=load('sources');ah=AP.select('h3.subhead');T_={bare(r.td):inner(r.find_all('td')[1]) for r in AP.select('table tbody tr')}
TG=[('Names',['NRM platform name','Tool names','Hub naming','"Three platforms" framing']),('Scope',['Global Risk hazard list','Food Security EUDR scope','NRM carbon scope','Audiences (all three platforms)']),('Models',['Global Risk risk engine','Global Risk exposure model'])]
T_={k.replace('“','"').replace('”','"'):v for k,v in T_.items()};assert sorted(T_)==sorted(k for _,ks in TG for k in ks),list(T_)
terms=''.join(f'<div class="tgroup"><h3>{g}</h3><dl>'+''.join(f'<div><dt>{k}</dt><dd>{T_[k]}</dd></div>' for k in ks)+'</dl></div>' for g,ks in TG)
ps=[p for p in ah[1].find_next_siblings('p')];rec=ps.pop();SR=[]
def tie(h):
    """Public addresses become links. Two of them are names of folders or packages, and stay as text."""
    h=re.sub(r'<code class="mono">(github\.com/[\w./-]+)</code>',r'<a class="gh" href="https://\1">\1</a>',h)
    return h
for p in ps:
    b=p.find('b');t=txt(b.get_text(strip=True)).strip().rstrip(':');b.extract();raw=re.sub(r'\s+',' ',p.decode_contents()).strip().lstrip(':').strip();ls=''
    m=re.match(r'\(([^)]*(?:20\d\d)[^)]*)\):? ?',raw);when=''
    sep={'Internal (SERVIR shared Drive)':'; ','Hub service catalogs':' · ','Open-source landscape research':', ','Companion published documents':' · '}.get(t)
    if m: when=m[1];raw=raw[m.end():]
    if t in('GitHub organizations','Partner-tool orgs'):
        L=lambda x:'<ul class="one">'+''.join('<li>'+tie(inner(BeautifulSoup('<i>'+q.strip().rstrip('.')+'</i>','html.parser').i))+'</li>' for q in x)+'</ul>'
        if t[0]=='G':
            a,b=raw.split('Forest Data Partnership',1);h,b=b.split('): ',1)
            ls=L(re.split(r', (?=<code)',a))+f'<p class="sub">Forest Data Partnership{fix(h)})</p>'+L(b.split(' · '))
        else: x=re.split(r'(?:, | and )(?=<code class="mono">github)',raw);assert len(x)==3;ls=L(x)
    elif sep:
        tail=''
        if t.startswith('Hub'): raw,tail=raw.rsplit('. ',1)
        it=raw.rstrip('.').split(sep);ls='<ul>'+''.join('<li>'+fix(x[:1].upper()+x[1:] if t.startswith('Int') else x)+'</li>' for x in it)+'</ul>'+(f'<p>{fix(tail)}</p>' if tail else '')
    else: raw=raw[:1].upper()+raw[1:];ls=f'<p>{tie(inner(BeautifulSoup("<i>"+raw+"</i>","html.parser").i))}</p>'
    SR.append((t,fix(when),ls))
assert len(SR)==8
ic=lambda i:f'source-{i+1}'
why=['PDDs, guides and the service inventory','The live MCP server and its runbook','Hazard methods and shared parts','263 public repositories, seven organizations','Pyregence, Planscape and GEOGloWS','123 services across six hubs',f'{SR[6][2].count("<li>")} tools, models and data layers','The atlas and the action plan']
tree='<div class="stree"><ul>'+''.join(f'<li><a href="#{ic(i)}"><b>{t}</b><span>{why[i]}</span></a></li>' for i,(t,_,_) in enumerate(SR))+f'</ul><div class="srec"><small>Source of record</small><p>{inner(rec)}</p></div></div>'
srcs='<ol class="srows">'+''.join(f'<li id="{ic(i)}"><div><h3>{t}</h3>{f"<small>{w[:1].upper()+w[1:]}</small>" if w else ""}</div><div>{b}</div></li>' for i,(t,w,b) in enumerate(SR))+'</ol>'
NEW['appendix']=page_('appendix','Sources and naming','globe-africa.webp','Where each fact comes from, and which words to use.',inner(AP.select_one('.section-dek')),onum([(8,'kinds of source'),(263,'public repositories listed'),(123,'hub services checked'),(10,'naming rules')]),
    [('source-map',1,'What the plan rests on'),('source-list',2,'Every source'),('naming',3,'Which words to use')],
    S_('source-map','What the plan rests on','<p>Eight kinds of source, and the two master documents that settle every claim.</p>',tree)
    +S_('source-list','Source documents','<p>What was read, when, and what it was used for.</p>',srcs,'tint')
    +S_('naming','Which words to use',f'<p>{fix(ah[0].decode_contents())}. When two pages disagree, use these.</p>',terms),
    E_('Read the plan as one document','The plan in one file, to read, print or import to Google Docs.',('The plan as a document',LIVE+'SERVIR-Engineering-Plan-doc.html'),('Overview','#overview')))
