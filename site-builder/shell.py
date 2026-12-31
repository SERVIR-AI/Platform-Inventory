# ---------- the shell, and one page that holds every view ----------
mlink=lambda v:[('#'+v,'Methods')] if v in MTH else []
MN=[('Platforms',['global-risk','global-risk-methods','global-risk-engineering','food-security','food-security-methods','food-security-engineering','nrm','nrm-methods','nrm-detail','nrm-engineering'],[('#global-risk','Global Risk','23 natural hazards',[('#global-risk-methods','Methods'),('#global-risk-engineering','Engineering detail')]),('#food-security','Food Security','From the field to the people',mlink('food-security-methods')+[('#food-security-engineering','Engineering detail')]),('#nrm','Natural Resource Management','Change on the land',mlink('nrm-methods')+[('#nrm-detail','Themes in detail'),('#nrm-engineering','Engineering detail')])]),
('Services',['services','nasa'],[('#services','Hub services','123 services in six hubs',[]),('#nasa','NASA assets','34 assets to use, not rebuild',[])]),
('Architecture',['architecture','gateway','geoai','shared-infra'],[('#architecture','How to build this','The shared system, top to bottom',[]),('#gateway','Gateway','What runs, and 262 repositories',[]),('#geoai','GeoAI strategy','Principles, technology and skills',[]),('#shared-infra','Shared parts','Built once for all three',[])]),
('Plan and sources',['decisions','appendix'],[('#decisions','Decisions and roadmap','23 decisions, to 2030',[]),('#appendix','Sources and terms','Where each fact comes from',[]),(LIVE+'full-plan.html','The plan on one page','Every section in one long page',[])])]
def dropm(t,vs,L_):
    return f'<details class="drop" data-v="{" ".join(vs)}"><summary>{t}</summary><div class="drop-panel p3"><ul>'+''.join(f'<li><a class="drop-link" href="{h}"><span>{a}<small>{b}</small></span></a>'+(f'<div class="subl">{"".join(f"<a class=drop-link href={x}>{y}</a>" for x,y in s)}</div>' if s else '')+'</li>' for h,a,b,s in L_)+'</ul></div></details>'
NAV3='<a href="#overview" data-v="overview">Overview</a>'+dropm(*MN[0])+'<a href="#mcp" data-v="mcp">SERVIR MCP</a>'+''.join(dropm(*m) for m in MN[1:])
def shm(t,vs,L_): return f'<details><summary>{t}</summary><ul>'+''.join(f'<li><a href="{h}">{a}</a></li>'+''.join(f'<li class="s2"><a href="{x}">{y}</a></li>' for x,y in s) for h,a,b,s in L_)+'</ul></details>'
SHEET3=f'<dialog class="sheet" id="sheet" aria-label="Menu"><div class="sheet-bar"><span class="mark"><img src="assets/servir-white.svg" alt="SERVIR" width="174" height="34"></span><button type="button" class="close" id="shut">Close</button></div><nav aria-label="Main, phone"><a href="#overview">Overview</a>{shm(*MN[0]).replace("<details>","<details open>")}<a href="#mcp">SERVIR MCP</a>{"".join(shm(*m) for m in MN[1:])}</nav></dialog>'
mall=lambda v:[v]+list(MTH[v]) if v in MTH else []
ORDER=['overview','global-risk']+mall('global-risk-methods')+['global-risk-engineering','FOOD']+mall('food-security-methods')+['food-security-engineering','nrm']+mall('nrm-methods')+['nrm-detail','nrm-engineering','MCP','services','nasa','architecture','gateway','geoai','shared-infra','decisions','appendix']
body='\n'.join({'FOOD':food,'MCP':mcp}.get(k) or NEW[k] for k in ORDER)
FT=V.FOOT
page=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Platform Inventory</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><link rel="icon" href="assets/globe-mark.svg">
{''.join(f'<link rel="stylesheet" href="assets/{c}.css">' for c in ('tokens','servir','kept','inventory','v2','v3'))}</head>
<body data-theme="website"><a class="skip" href="#overview">Skip to content</a>
<header class="nav" id="bar"><a class="mark" href="#overview" aria-label="Platform Inventory overview"><img class="on-dark" src="assets/servir-white.svg" alt="SERVIR" width="174" height="34"><img class="on-light" src="assets/servir-full-color.png" alt="SERVIR" width="155" height="34"></a><nav aria-label="Main">{NAV3}</nav><button type="button" class="menu" id="open">Menu</button></header>
{body}
{SHEET3}
<script src="assets/model-map-data.js"></script><script src="assets/model-map.js"></script><script src="assets/inventory.js"></script></body></html>'''
page=re.sub(r'href="('+re.escape(LIVE)+r'[^"]*)"',lambda m:f'href="{link(m[1])}"',page)
page=re.sub(r"href="+re.escape(LIVE)+r"full-plan.html>",'href="'+LIVE+'full-plan.html">',page)
# phones show each row as a card, so every cell needs its column name
def label(m):
    if 'data-l' in m[0] or re.search(r'class="[^"]*\b(dm|mf-res|wm)\b',m[0][:120]): return m[0]
    b=BeautifulSoup(m[0],'html.parser');T=b.table;hr=T.select('thead tr') or T.find_all('tr')[:1]
    if not hr or not hr[-1].find('th'): return m[0]
    H=[];[H.extend([x.get_text(' ',strip=True)]*int(x.get('colspan',1))) for x in hr[-1].find_all(['th','td'])]
    T['class']=(T.get('class') or [])+['lb'];sp={}
    for r in T.find_all('tr'):
        if r in hr: continue
        c=0
        for x in r.find_all(['th','td'],recursive=False):
            while sp.get(c,0)>0: sp[c]-=1;c+=1
            if x.name=='td' and c<len(H) and H[c]: x['data-l']=H[c]
            n=int(x.get('rowspan',1));w=int(x.get('colspan',1))
            for j in range(w): sp[c+j]=n-1
            c+=w;v=b.new_tag('div');v['class']='v'
            for q in list(x.contents): v.append(q.extract())
            x.append(v)
        while sp.get(c,0)>0: sp[c]-=1;c+=1
    return str(b)
page=re.sub(r'<table\b.*?</table>',label,page,flags=re.S)
