"""Write the files: one page per view at its public address, with its own title, links and scripts."""
import hashlib
SITE=ROOT+'assets/site/'
def put(f,s):
    os.makedirs(os.path.dirname(ROOT+f) or '.',exist_ok=True)
    open(ROOT+f,'w',encoding='utf-8').write(s)
# ---------- styles and the country map ----------
# The layout rules of the older style sheets, limited to the content that is kept whole, in the new look.
c='\n'.join(open(ROOT+'assets/'+f).read() for f in('style.css','nrm.css','methods.css'))
c+='\n'+re.sub(r'#nrm-board','#nrm-board',load('06-nrm').select_one('main style, .plan-section style').get_text())
c+='\n'+'\n'.join(s.get_text() for k in('04-global-risk-engineering',) for s in load(k).select('style'))
c=re.sub(r'/\*.*?\*/','',c,flags=re.S)
c=drop(c,r'@media\s*\(prefers-color-scheme:\s*dark\)');c=drop(c,r'@media print')
c=drop(c,r':root\[data-theme="dark"\][^{]*');c=drop(c,r':root\s*(?=\{)')
c=re.sub(r'font-size:\s*(\d+(?:\.\d+)?)px',lambda m:f'font-size:{max(13,float(m[1])):g}px',c)
c=re.sub(r'border-radius:\s*(?!50%)[^;}]+','border-radius:0',c)
c=re.sub(r'(?<![\w-])section\.plan-section','.plan-section',c);c=re.sub(r'\.open(?![\w-])','.nt-open',c)
c=re.sub(r'@font-face\s*\{[^}]*\}|@import[^;]*;','',c)
put('assets/site/kept.css','/* Made by site-builder/write.py from assets/style.css, nrm.css and methods.css. Do not edit. */\n.keep{\n'+c+'\n}\n')
for f in('model-map-data.js','model-map.js'):
    s=us(open(ROOT+'assets/'+f,encoding='utf-8').read()).replace('Not modelled','Not modeled')
    put('assets/site/'+f,'// Made by site-builder/write.py from assets/'+f+'. Do not edit.\n'+re.sub(r'(?<=\d)–(?=\d)',' to ',s).replace(' — ',', ').replace(' · ',', '))
# ---------- one file for each view ----------
FILE={v:k+'.html' for k,v in VIEW.items()}
VIEWS={re.search(r'\sid="([^"]+)"',m[1])[1]:'<main id="'+re.search(r'\sid="([^"]+)"',m[1])[1]+'" class="view">'+m[2] for m in re.finditer(r'(<main\b[^>]*>)(.*?</main>)',page,re.S)}
for v in VIEWS:
    if v.startswith('m-'): FILE.setdefault(v,'methods/'+v[2:]+'.html')
assert set(FILE)==set(VIEWS),set(FILE)^set(VIEWS)
OWN={i:v for v,b in VIEWS.items() for i in re.findall(r'\sid="([^"]+)"',b)}
def was(v,i):
    """The name a part has on its own page. In the shared build, method pages and the NRM services carry a longer one."""
    if v.startswith('m-') and i.startswith(v+'-'): return i[len(v)+1:]
    return 'nrm-services' if i=='nrm-28-services' else i
def href(v,u):
    if u.startswith('#'):
        i=u[1:];o=OWN[i];t='' if i==o else '#'+was(o,i)
        if o==v: return t or '#'+i
        u=FILE[o]+t
    elif u.startswith(LIVE): u=u[len(LIVE):]
    else: return u
    return ('../' if '/' in FILE[v] else '')+u
def asset(v,f):
    p=next(p for p in('assets/site/','assets/maps/','assets/') if os.path.exists(ROOT+p+f))+f
    q='?v='+hashlib.sha256(open(ROOT+p,'rb').read()).hexdigest()[:8] if f.endswith(('.css','.js')) else ''
    return ('../' if '/' in FILE[v] else '')+p+q
bar_=re.search(r'<header class="nav".*?</header>',page,re.S)[0]
def write(v):
    b=VIEWS[v];tab='global-risk-methods' if v.startswith('m-') else v
    h1=html.unescape(re.sub(r'<[^>]+>','',re.search(r'<h1>(.*?)</h1>',b,re.S)[1]));lead=re.search(r'<p class="?open-lead"?>(.*?)</p>',b,re.S)
    if v.startswith('m-'): d=txt(load(FILE[v][:-5]).find('meta',attrs={'name':'description'})['content'])
    else: d=' '.join(html.unescape(re.sub(r'<[^>]+>','',lead[1])).split())
    title='SERVIR Platform Inventory' if v=='overview' else h1+', SERVIR Platform Inventory'
    nav=re.sub(r'(<(?:a|details)\b[^>]*?) data-v="([^"]*)"',lambda m:m[1]+(' data-here' if tab in m[2].split() else ''),bar_)
    nav=re.sub(r'<a ([^>]*?) data-here>',r'<a class="here" \1 aria-current="page">',nav);nav=nav.replace('<details class="drop" data-here>','<details class="drop here">')
    css=''.join(f'<link rel="stylesheet" href="assets/{x}.css">' for x in('tokens','servir','kept','inventory','v2','v3'))
    js=''.join(f'<script src="assets/{x}.js"></script>' for x in((['model-map-data','model-map'] if 'id="mm-svg"' in b else [])+['inventory']))
    s=f'''<!DOCTYPE html>
<!-- Made by site-builder from source/{FILE[v]}. Edit that file, then run: python site-builder/build.py -->
<html lang="en"><head><meta charset="utf-8"><title>{e(title)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(d)}"><meta name="color-scheme" content="light"><link rel="icon" href="assets/globe-mark.svg">
{css}</head>
<body data-theme="website"><a class="skip" href="#{v}">Skip to content</a>
{nav}
{b}
{SHEET3}
{js}</body></html>
'''
    s=re.sub(r'href="?((?:#|'+re.escape(LIVE)+r')[^"\s>]*)"?',lambda m:f'href="{href(v,m[1])}"',s)
    s=re.sub(r'((?:src|href)="|url\()assets/([^"/)]+)',lambda m:m[1]+asset(v,m[2]),s)
    for a in('id','for','aria-labelledby','aria-controls','popovertarget'): s=re.sub(rf'(\s{a}=")([^"]+)"',lambda m:m[1]+was(v,m[2])+'"',s)
    s=re.sub(r'url\(#([^)]+)\)',lambda m:f'url(#{was(v,m[1])})',s)
    put(FILE[v],s)
for v in VIEWS: write(v)
# ---------- the whole plan on one page ----------
WHOLE=[('Overview',['overview']),('Platforms',['global-risk','global-risk-methods','global-risk-engineering','food-security','food-security-engineering','nrm','nrm-detail','nrm-engineering']),('SERVIR MCP',['mcp']),('Services',['services','nasa']),('Architecture',['architecture','gateway','geoai','shared-infra']),('Plan and sources',['decisions','appendix'])]
def whole():
    head1=lambda v:re.sub(r'<[^>]+>','',re.search(r'<h1>(.*?)</h1>',VIEWS[v],re.S)[1])
    f='full-plan.html';here=[v for _,vs in WHOLE for v in vs]
    assert set(here)=={v for v in VIEWS if not v.startswith('m-')}
    con=''.join(f'<div><h2>{t}</h2><ul>'+''.join(f'<li><a href="#{v}">{head1(v)}</a></li>' for v in vs)+'</ul></div>' for t,vs in WHOLE if vs!=['overview'])
    parts=''
    for v in here:
        b=re.sub(r'<footer class="win foot">.*?</footer>','',VIEWS[v],flags=re.S).replace('<main id=','<section id=',1).replace('</main>','</section>')
        b=re.sub(r'<h1>(.*?)</h1>',r'<h2 class="h1">\1</h2>',b,flags=re.S) if v!='overview' else b.replace('<h1>Platform Inventory</h1>','<h1>The whole plan on one page</h1>').replace('</section>',f'</section><nav class="whole-in" aria-label="Contents">{con}</nav>',1)
        parts+=re.sub(r'<details\b(?! open)(?=[^>]*nf-fold)','<details open',b)+'\n'
    css=''.join(f'<link rel="stylesheet" href="assets/{x}.css">' for x in('tokens','servir','kept','inventory','v2','v3','whole'))
    js=''.join(f'<script src="assets/{x}.js"></script>' for x in('model-map-data','model-map','inventory'))
    nav=re.sub(r' data-v="[^"]*"','',bar_).replace(f'<a href="{LIVE}full-plan.html">','<a aria-current="page" href="#plan">')
    s=f'''<!DOCTYPE html>
<!-- Made by site-builder from every page in source/. Edit those, then run: python site-builder/build.py -->
<html lang="en"><head><meta charset="utf-8"><title>The whole plan on one page, SERVIR Platform Inventory</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Every section of the SERVIR Platform Inventory on one page, to search and to print."><meta name="color-scheme" content="light"><link rel="icon" href="assets/globe-mark.svg">
{css}</head>
<body data-theme="website"><a class="skip" href="#plan">Skip to content</a>
{{NAV}}
<main id="plan">{parts}</main>
<footer class="win foot">{V.FOOT}</footer>
{{SHEET}}
{js}</body></html>
'''
    s=s.replace('{NAV}','@@NAV').replace('{SHEET}','@@SHEET')
    def go(u,inside):
        if u.startswith('#'):
            i=u[1:];o=OWN.get(i)
            if i=='plan' or (inside and o in here): return u
            return FILE[o]+('' if i==o else '#'+was(o,i))
        return u[len(LIVE):] or 'index.html'
    link_=lambda s,inside:re.sub(r'href="?((?:#|'+re.escape(LIVE)+r')[^"\s>]*)"?',lambda m:f'href="{go(m[1],inside)}"',s)
    s=link_(s,True).replace('@@NAV',link_(nav,False)).replace('@@SHEET',link_(SHEET3,False))
    put(f,re.sub(r'((?:src|href)="|url\()assets/([^"/)]+)',lambda m:m[1]+asset('overview',m[2]),s))
whole()
print(len(VIEWS)+1,'pages written')
