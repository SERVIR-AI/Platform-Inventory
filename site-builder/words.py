"""Words and links: US spelling, page names in place of section numbers, dates, and where each link of a source page goes."""
from collections import Counter as C3
SECN={1:'How to build this',2:'Gateway',3:'GeoAI strategy',4:'Global Risk',5:'Food Security',6:'Natural Resource Management',7:'Shared parts',8:'Roadmap to 2030',9:'Hub services',10:'NASA assets'}
BR={'modelled':'modeled','modelling':'modeling','defences':'defenses','defence':'defense','catalogues':'catalogs','catalogue':'catalog','catalogued':'cataloged','labelled':'labeled','programmes':'programs','programme':'program','harmonised':'harmonized','labour':'labor','grey':'gray','metres':'meters','metre':'meter','kilometres':'kilometers','kilometre':'kilometer','centimetres':'centimeters','behaviour':'behavior','generalise':'generalize','generalised':'generalized','generalising':'generalizing','prioritisation':'prioritization','unprioritised':'unprioritized','prioritised':'prioritized','prioritises':'prioritizes','optimisation':'optimization','optimised':'optimized','colours':'colors','coloured':'colored','colour':'color','visualisation':'visualization','unauthorised':'unauthorized','authorised':'authorized','neighbouring':'neighboring','neighbours':'neighbors','organisations':'organizations','organised':'organized','organising':'organizing','summarised':'summarized','vigour':'vigor','characterisation':'characterization','finalised':'finalized','favour':'favor','licences':'licenses','licence':'license','customised':'customized','annualised':'annualized','annualisation':'annualization','analysing':'analyzing','standardised':'standardized','penalised':'penalized','acclimatised':'acclimatized','smouldering':'smoldering','ploughed':'plowed','travelled':'traveled','centre':'center','artefacts':'artifacts','artefact':'artifact','prioritise':'prioritize','prioritising':'prioritizing','centralisation':'centralization','judgement':'judgment','judgements':'judgments'}
KEEPW=re.compile(r'(Food|Environment|Karakoram|Centre|Labour) $')
def us(t):
    def f(m):
        w=m[0];l=w.lower()
        if l not in BR: return w
        if w[0].isupper():
            if l=='centre' or (l in('programme','programmes') and re.search(r'(World Food|Environment|Development) $',t[:m.start()])): return w
            r=BR[l];return r.upper() if w.isupper() and len(w)>1 else r[0].upper()+r[1:]
        return BR[l]
    return re.sub(r'[A-Za-z]+',f,t)
def sect(t,svg=False):
    if svg: t=re.sub(r'\s*\(§ ?\d+(?:[–-]\d+)?(?:, §\d+)*\)|\s*[—·] §\d+|§ ?\d+ — |§\d+ ','',t); return t
    t=re.sub(r'§04[–-]0?6(’|\')s',r"the three platforms'",t);t=re.sub(r'§04[–-]0?6','the three platform pages',t);t=re.sub(r'§04[–-]0?8','the platform and plan pages',t)
    return re.sub(r'§ ?(\d+)',lambda m:SECN[int(m[1])] if int(m[1]) in SECN else m[0],t)
def txt(t,svg=False):
    if re.fullmatch(r'\s*[—–]\s*',t): return 'Not given'
    t=sect(t,svg)
    # NASA–USAID is two partners. March–May is a span.
    t=re.sub(r'(?<=[A-Za-z])–(?=([A-Z][A-Za-z]+))',lambda m:' to ' if m[1] in MONTH or m[1][:3] in {x[:3] for x in MONTH} and len(m[1])<5 else ' and ',t)
    t=re.sub(r'to the ["“‘\']SERVIR Global Collaborative,?["”’\'],?','to a global network,',t)
    t=re.sub(r'\b(\d{1,2}) ('+'|'.join(MONTH)+r')(?: (\d{4}))?\b',lambda m:f'{m[2]} {m[1]}'+(f', {m[3]}' if m[3] else ''),t)
    t=re.sub(r'\b(\d{1,2}) (Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec) (\d{4})\b',r'\2 \1, \3',t)
    t=re.sub(r'^(\s*(?:Fig\. ?\w+|L\d|Step \d|Phase \w+|[IV]+)) — ',r'\1: ',t)
    t=re.sub(r'(?<=\d)[–](?=\d)',' to ',t);t=re.sub(r'~(?=[\d.])','about ',t)
    for a,b in {' · ':', ','· ':', ','· ':', ',' — ':', ',' —':',','— ':'','—':', ',' – ':', ','–':' to ',' + ':' and ','inter-annual':'year on year',' → ':' to ','→ ':'to ',' →':' to','→':' to ','← ':'','↓':'','the SERVIR global collaborative':'SERVIR','SERVIR Global Collaborative':'SERVIR','under the Global Collaborative':'under SERVIR'}.items(): t=t.replace(a,b)
    t=re.sub(r'\s*·\s*',', ',t);t=t.replace(', ,',',').replace(',,',',').replace(':,',':')
    return us(t)
HUBN=[('Hindu Kush','sa'),('South Asia','sa'),('Eastern & Southern','esa'),('Southern Africa','esa'),('West Africa','wa'),('Southeast','eap'),('Mekong','eap'),('Amazonia','tsa'),('Tropical South','tsa'),('Mesoamerica','mac'),('Central America','mac'),('Nepal','sa'),('Bhutan','sa'),('Zambia','esa')]
VIEW={'index':'overview','01-architecture':'architecture','02-gateway':'gateway','03-geoai':'geoai','04-global-risk':'global-risk','04-global-risk-methods':'global-risk-methods','04-global-risk-engineering':'global-risk-engineering','05-food-security':'food-security','05-food-security-engineering':'food-security-engineering','06-nrm':'nrm','06-nrm-engineering':'nrm-engineering','platform-services':'mcp','07-shared-infra':'shared-infra','roadmap':'decisions','09-services':'services','10-nasa':'nasa','sources':'appendix'}
# Methods sections. One line for each: folder with one page per model, prefix of its views, front page, view of the front page.
# A section is built when its front page is in source/.
MSEC=[(f,p,k,v) for f,p,k,v in (('methods','m-','04-global-risk-methods','global-risk-methods'),('methods-food','mf-','05-food-security-methods','food-security-methods'),('methods-nrm','mn-','06-nrm-methods','nrm-methods')) if os.path.exists(R+k+'.html')]
VIEW.update({k:v for _,_,k,v in MSEC})
def msec(v): return next((s for s in MSEC if v.startswith(s[1])),None)
def link(u,pre=''):
    """Where a link of today's site goes in the new version."""
    if u.startswith(LIVE): u=u[len(LIVE):] or 'index.html'
    elif re.match(r'[a-z]+:',u): return u
    u=u.replace('../','')
    if u.startswith('#'): return '#'+pre+u[1:]
    p,_,h=u.partition('#');k=p.split('?')[0].removesuffix('.html');k={'08-decisions':'roadmap','11-appendix':'sources'}.get(k,k)
    for f,x,*_ in MSEC:
        if k.startswith(f+'/') or os.path.exists(f'{R}{f}/{k}.html'): return '#'+x+k.removeprefix(f+'/')+('-'+h if h else '')
    if k=='06-nrm-themes': return '#'+('nrm-28-services' if h=='nrm-services' else h or 'nrm-themes')
    if k in VIEW:
        if k=='05-food-security' and h=='food-services': h='food-services'
        return '#'+(h or VIEW[k])
    return LIVE+u
def pic_(u):  # a small copy points at the full picture, unless the small one is all there is
    f=u.split('/')[-1]
    return 'thumbs/'+f if '/thumbs/' in u and not os.path.exists(ROOT+'assets/maps/'+f) else f
def fix(n,pre='',frm=''):
    """Take part of today's page whole. Links, dates, spelling, hub names and section numbers change. Nothing else."""
    n=BeautifulSoup(str(n),'html.parser')
    for x in n.select('.open'): x['class']=['nt-open' if c=='open' else c for c in x['class']]
    for h in n.select('.g4-hub'):
        t=h.get_text();k=next(k for a,k in HUBN if a in t);inst=re.split(r' · |, ',t,maxsplit=1);inst=inst[1] if len(inst)>1 else ''
        place=f'{t}, ' if t in('Nepal','Bhutan','Zambia and Kenya') else ''
        h.clear();h['style']=f'--hub:{V.HUB[k][1]}';h.append(n.new_tag('i'));h.append(place+V.HUB[k][0]+(', '+inst if inst else ''))
    for a in n.find_all('a',href=True): a['href']='#nrm-28-services' if frm=='themes' and a['href']=='#nrm-services' else link(a['href'],pre)
    for x in n.find_all(id=True): x['id']='nrm-28-services' if frm=='themes' and x['id']=='nrm-services' else pre+x['id']
    for at in('aria-labelledby','aria-controls','popovertarget','for'):
        for x in n.find_all(attrs={at:True}): x[at]=pre+x[at]
    for i in n.find_all('img'): i['src']='assets/'+pic_(i['src']);i['alt']=txt(i.get('alt',''));i['loading']='lazy'
    for t in n.find_all(string=True):
        if type(t) is NavigableString:
            ps=[p.name for p in t.parents]
            if not {'code','pre','script','style','math'}&set(ps) and 'contract' not in [c for p in t.parents for c in (p.get('class') or [])]:
                w=txt(str(t),'svg' in ps)
                if w=='Not given' and t.parent.find(True,recursive=False) and t.parent.get_text().strip()!=str(t).strip(): w=', '
                t.replace_with(w)
        elif type(t).__name__=='Comment': t.extract()
    for x in n.find_all(attrs={'aria-label':True}): x['aria-label']=txt(x['aria-label'])
    for x in n.find_all(title=True): x['title']=txt(x['title'])
    for s in n.find_all('style'): s.extract()
    for s in n.find_all('script'): s.extract()
    return str(n)
def load(k): return BeautifulSoup(open(f'{R}{k}.html').read(),'html.parser')
def crumb(*p): return '<nav class="crumbs" aria-label="Breadcrumb"><ol>'+''.join(f'<li><a href="{h}">{t}</a></li>' if h else f'<li><span>{t}</span></li>' for t,h in p[:-1])+f'<li><span aria-current="page">{p[-1][0]}</span></li></ol></nav>'
def graf(i,h,p,b,cls=''): return f'<div class="g4-band new {cls}" id="{i}"><div class="wrap"><header class="g4-head"><h3>{h}</h3><div><p>{p}</p></div></header>{b}</div></div>'
def skey(items): return '<ul class="ck">'+''.join(f'<li><i class="{k}"></i>{t}</li>' for k,t in items)+'</ul>'
def sbar(parts,tot=None):
    return '<div class="cb">'+''.join(f'<span class="{k}" style="flex-grow:{n}" title="{n} {t}">{n}</span>' for k,n,t in parts if n)+'</div>'
CHIP={'s-live':'c-pass','fs-live':'c-live','fs-test':'c-test','s-build':'c-built','s-partner':'c-has','fs-tool':'c-tool','fs-wait':'c-wait','fs-none':'c-none','s-gap':'c-fail'}
