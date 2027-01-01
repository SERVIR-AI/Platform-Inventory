"""Small tools for every page, and the parts of the Food Security page."""
import json,re,html,glob,os
from bs4 import BeautifulSoup,NavigableString
import base as V
ROOT=V.ROOT;R=V.R;LIVE=V.LIVE;e=html.escape;L=V.L
G=json.load(open(ROOT+'site-builder/world.json'))
S=json.load(open(ROOT+'data/platform-services.json'))
MONTH='January February March April May June July August September October November December'.split()
def txt(t):
    t=re.sub(r' ?\((?:see )?§\d+\)','',t)
    t=re.sub(r'\b(\d{1,2}) ('+'|'.join(MONTH)+r') (\d{4})',r'\2 \1, \3',t)
    t=re.sub(r'(?<=\d)–(?=\d)',' to ',t);t=re.sub(r'~(?=\d)','about ',t)
    for a,b in {' · ':', ',' — ':', ','—':', ','–':' to ',' + ':', ','inter-annual':'year on year','>85%':'over 85%','→':'to','the SERVIR global collaborative':'SERVIR',**{k:v for k,v in V.US.items()}}.items():
        t=re.sub(rf'\b{re.escape(a)}\b',b,t) if a.isalpha() else t.replace(a,b)
    return t
HUBN=[('Hindu Kush Himalaya','sa'),('South Asia','sa'),('Eastern & Southern','esa'),('Southern Africa','esa'),('West Africa','wa'),('Southeast','eap'),('Amazonia','tsa'),('Tropical South','tsa'),('Mesoamerica','mac'),('Nepal','sa'),('Bhutan','sa'),('Zambia','esa')]
def keep(n):
    """Take part of today's page whole. Only links, dates, spelling and hub names change."""
    n=BeautifulSoup(str(n),'html.parser')
    for h in n.select('.g4-hub'):
        t=h.get_text();k=next(k for a,k in HUBN if a in t);inst=t.split(' · ')[1] if ' · ' in t else ''
        place=f'{t}, ' if t in('Nepal','Bhutan','Zambia and Kenya') else ''
        h.clear();h['style']=f'--hub:{V.HUB[k][1]}';h.append(n.new_tag('i'));h.append(place+V.HUB[k][0]+(', '+inst if inst else ''))
    for a in n.find_all('a',href=True):
        u=a['href']
        if u.startswith('#'): a['href']={'#fs-status':'#fs-status'}.get(u,u)
        elif not u.startswith('http'): a['href']=LIVE+u
    for i in n.find_all('img'): i['src']='assets/'+i['src'].split('/')[-1]; i['alt']=txt(i.get('alt',''))
    for t in n.find_all(string=True):
        if type(t) is NavigableString: t.replace_with(txt(str(t)))
        elif t.strip().startswith('food-status') or t.strip().startswith('/food'): t.extract()
    for x in n.find_all(title=True): x['title']=txt(x['title'])
    return str(n)
# ---------- FOOD SECURITY ----------
P=BeautifulSoup(open(R+'05-food-security.html').read(),'html.parser')
B=lambda i:P.find(id=i)
hero=P.select_one('.g4-hero');fig=hero.figure
hp=[p for p in hero.select('.g4-intro p')]
nums=''.join(f'<div><dt>{txt(x[1])}</dt><dd>{x[0]}</dd></div>' for x in re.findall(r'(\d+)\s*<span>([^<]+)',str(hero))) 
if not nums:
    ns=hero.select('.g4-intro li, .g4-intro dl > div, .g4-nums > *');nums=''.join(f'<div><dt>{txt(re.sub(r"^\d+\s*","",x.get_text(" ",strip=True)))}</dt><dd>{re.match(r"\d+",x.get_text(strip=True))[0]}</dd></div>' for x in ns)
status=keep(P.select_one('.g4-status'))
def chap(i,n,h,p): return f'<header class="chap" id="{i}"><div class="chap-in"><span class="chap-n">{n}</span><h2>{h}</h2><p>{p}</p></div></header>'
# split the architecture section so partners and the list of pieces sit where they are read
def worldmap(inner,label,vb='60 20 900 420'): return f'<svg class="world" viewBox="{vb}" role="img" aria-label="{e(label)}"><path class="land" d="{G["land"]}"/>{inner}</svg>'
