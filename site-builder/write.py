"""Write the files: one page per view at its public address, with its own title, links and scripts."""
import hashlib
SITE=ROOT+'assets/site/'
# Before anything is drawn: the mode the visitor chose, or else the one their device uses.
MODE="<script>{const d=document,q=matchMedia('(prefers-color-scheme: dark)');let s;try{s=localStorage.getItem('mode')}catch{}d.documentElement.classList.add('js');d.body.dataset.theme=(s?s==='dark':q.matches)?'website-dark':'website'}</script>"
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
put('assets/site/kept.css','/* Made by site-builder/write.py from assets/style.css, nrm.css and methods.css. Do not edit. */\n.keep{\n'+turn(c)+'\n}\n')
# The styles of this site keep their place; a color that is new in them gets its two values here.
for f in('inventory','v2','v3','mcp','plan','overview','film'): put(f'assets/site/{f}.css',turn(open(ROOT+f'assets/site/{f}.css',encoding='utf-8').read()))
VIEWS_CSS=[open(ROOT+f'assets/site/{f}.css',encoding='utf-8').read() for f in('kept','inventory','v2','v3','mcp','plan','overview','film')]
for f in('model-map-data.js','model-map.js'):
    s=us(open(ROOT+'assets/'+f,encoding='utf-8').read()).replace('Not modelled','Not modeled')
    put('assets/site/'+f,'// Made by site-builder/write.py from assets/'+f+'. Do not edit.\n'+re.sub(r'(?<=\d)–(?=\d)',' to ',s).replace(' — ',', ').replace(' · ',', '))
# ---------- one file for each view ----------
FILE={v:k+'.html' for k,v in VIEW.items()}
VIEWS={re.search(r'\sid="([^"]+)"',m[1])[1]:'<main id="'+re.search(r'\sid="([^"]+)"',m[1])[1]+'" class="view">'+m[2] for m in re.finditer(r'(<main\b[^>]*>)(.*?</main>)',page,re.S)}
for v in VIEWS:
    if msec(v): FILE.setdefault(v,f'{msec(v)[0]}/{v[len(msec(v)[1]):]}.html')
assert set(FILE)==set(VIEWS),set(FILE)^set(VIEWS)
OWN={i:v for v,b in VIEWS.items() for i in re.findall(r'\sid="([^"]+)"',b)}
def was(v,i):
    """The name a part has on its own page. In the shared build, method pages and the NRM services carry a longer one."""
    if msec(v) and i.startswith(v+'-'): return i[len(v)+1:]
    return i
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
    q='?v='+hashlib.sha256(open(ROOT+p,'rb').read()).hexdigest()[:8] if f.endswith(('.css','.js')) or f.startswith('app-icon') else ''
    return ('../' if '/' in FILE[v] else '')+p+q
bar_=re.search(r'<header class="nav".*?</header>',page,re.S)[0]
def write(v):
    b=VIEWS[v];tab=msec(v)[3] if msec(v) else v
    h1=html.unescape(re.sub(r'<[^>]+>','',re.search(r'<h1>(.*?)</h1>',b,re.S)[1]));lead=re.search(r'<p class="?open-lead"?>(.*?)</p>',b,re.S)
    if msec(v): d=txt(load(FILE[v][:-5]).find('meta',attrs={'name':'description'})['content'])
    else: d=' '.join(html.unescape(re.sub(r'<[^>]+>','',OV_DEK if v=='overview' else lead[1])).split())
    title='SERVIR Platform Inventory' if v=='overview' else h1+', SERVIR Platform Inventory'
    nav=bar_.replace('<button type="button" class="menu"','<button type="button" class="mode">Dark mode</button><button type="button" class="menu"')
    nav=re.sub(r'(<(?:a|details)\b[^>]*?) data-v="([^"]*)"',lambda m:m[1]+(' data-here' if tab in m[2].split() else ''),nav)
    nav=re.sub(r'<a ([^>]*?) data-here>',r'<a class="here" \1 aria-current="page">',nav);nav=nav.replace('<details class="drop" data-here>','<details class="drop here">')
    css=''.join(f'<link rel="stylesheet" href="assets/{x}.css">' for x in('tokens','modes','servir','kept','inventory','v2','v3',*(['film'] if v in FILMS else []),*(['mcp'] if v=='mcp' else []),*(['overview'] if v=='overview' else []),*(['plan'] if v in('decisions','appendix') else [])))
    js=''.join(f'<script src="assets/{x}.js"></script>' for x in((['model-map-data','model-map'] if 'id="mm-svg"' in b else [])+['inventory']+(['film'] if v in FILMS else [])+(['mcp'] if v in('mcp','overview') else [])))
    s=f'''<!DOCTYPE html>
<!-- Made by site-builder from source/{FILE[v]}. Edit that file, then run: python site-builder/build.py -->
<html lang="en"><head><meta charset="utf-8"><title>{e(title)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(d)}"><meta name="color-scheme" content="light"><link rel="icon" href="assets/globe-mark.svg"><link rel="apple-touch-icon" href="assets/app-icon-180.png"><link rel="manifest" href="{'../' if '/' in FILE[v] else ''}site.webmanifest"><meta name="apple-mobile-web-app-title" content="SERVIR">
{css}</head>
<body data-theme="website">{MODE}<a class="skip" href="#{v}">Skip to content</a>
{nav}
{b}
{SHEET3}
{js}</body></html>
'''
    s=re.sub(r'href="?((?:#|'+re.escape(LIVE)+r')[^"\s>]*)"?',lambda m:f'href="{href(v,m[1])}"',s)
    s=re.sub(r'((?:src|href|poster)="|url\()assets/([^"/)]+)',lambda m:m[1]+asset(v,m[2]),s)
    for a in('id','for','aria-labelledby','aria-controls','popovertarget'): s=re.sub(rf'(\s{a}=")([^"]+)"',lambda m:m[1]+was(v,m[2])+'"',s)
    s=re.sub(r'url\(#([^)]+)\)',lambda m:f'url(#{was(v,m[1])})',s)
    put(FILE[v],s)
VIEWS={v:turn_page(b) for v,b in VIEWS.items()}
put('assets/site/modes.css',write_modes([*VIEWS_CSS,*VIEWS.values()]))
for v in VIEWS: write(v)
# Addresses that changed. Each old one sends the visitor on, to the same part of the page where there is one.
for old,new,t in(('full-plan.html','index.html','Overview'),('08-decisions.html','roadmap.html','Roadmap to 2030'),('11-appendix.html','sources.html','Sources and naming')):
    put(old,f'''<!DOCTYPE html>
<!-- Made by site-builder. This page has a new address. -->
<html lang="en"><head><meta charset="utf-8"><title>{t}, SERVIR Platform Inventory</title><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><link rel="canonical" href="{LIVE+new.replace('index.html','')}">{"" if new=="index.html" else f"<script>location.replace('{new}'+location.hash)</script>"}<meta http-equiv="refresh" content="0; url={new}"></head>
<body><p>This page has moved. <a href="{new}">Go to {t if new!="index.html" else "the Overview"}</a></p></body></html>
''')
# The themes page is now part of the main page. Its old address, and links to its parts, still work.
put('06-nrm-themes.html','''<!DOCTYPE html>
<!-- Made by site-builder. The themes are now part of 06-nrm.html. -->
<html lang="en"><head><meta charset="utf-8"><title>Natural Resource Management themes, SERVIR Platform Inventory</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><link rel="canonical" href="06-nrm.html">
<script>location.replace('06-nrm.html'+(location.hash==='#nrm-services'?'#nrm-28-services':location.hash||'#nrm-themes'))</script>
<noscript><meta http-equiv="refresh" content="0; url=06-nrm.html#nrm-themes"></noscript></head>
<body><h1>The themes have moved</h1><p>They are now part of the <a href="06-nrm.html#nrm-themes">Natural Resource Management page</a>.</p></body></html>
''')
print(len(VIEWS),'pages written')
