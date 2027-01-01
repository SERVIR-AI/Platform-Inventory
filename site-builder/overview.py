# ---------- OVERVIEW ----------
IX=load('index');hd=IX.select_one('.site-hero');cards_={a['href'][:-5]:a for a in IX.select('.toc-card')}
FS_=load('05-food-security')
def pbar(P,sel): return [(next((CHIP[c] for c in x.get('class') if c in CHIP),'c-na'),int(x.get_text())) for x in P.select(sel+' .fs-bar')[0].find_all('span')]
def keyw(P,sel): return [(int(li.b.get_text()),re.sub(r'^\s*\d+\s*','',''.join(li.find_all(string=True,recursive=True)[:0]) or (li.button or li).get_text(' ',strip=True))) for li in P.select(sel+' .fs-key')[0].find_all('li')]
def prog(name,href,P,sel,unit):
    b=pbar(P,sel);k=[]
    for li in P.select(sel+' .fs-key')[0].find_all('li'):
        z=BeautifulSoup(str(li),'html.parser');[s.extract() for s in z.select('span')];n,w=re.match(r'(\d+)\s*(.*)',z.get_text(' ',strip=True)).groups()
        if int(n): k.append((int(n),w))  # a state that holds nothing has no piece in the bar
    assert [n for _,n in b]==[n for n,_ in k],(name,b,k)
    b=[('c-tool' if w=='Existing tool, SERVIR' else c,n,w) for (c,n),(_,w) in zip(b,k)];T_=sum(n for _,n,_ in b)
    return f'<li><h4><a href="{href}">{name}</a> <small>{T_} parts: {unit}</small></h4>{sbar(b)}<ul class="ck">'+''.join(f'<li><i class="{c}"></i><b>{n}</b> {txt(w)}</li>' for c,n,w in b)+'</ul></li>'
pg='<ul class="prog">'+prog('Global Risk','#global-risk',GR,'#gr-matrix','23 hazards on three clocks, less three that are out of scope')+prog('Food Security','#food-security',FS_,'#fs-status','from the field to the people')+prog('Natural Resource Management','#nrm',NP,'#nrm-dashboard','12 themes, from first alert to recovery')+'</ul>'
def pc(k,pic,alt,cap,q):
    a=cards_[k];return f'<article class="plat"><figure><img src="assets/{pic}" alt="{alt}" loading="lazy"><figcaption>{cap}</figcaption></figure><div><h3><a href="#{VIEW[k]}">{fix(a.h3.decode_contents())}</a></h3><p class="q">{q}</p><p>{fix(a.p.decode_contents())}</p><a class="go" href="#{VIEW[k]}">Open the page</a></div></article>'
alt_=lambda P:txt(P.select_one('.g4-hero img')['alt']);cap_=lambda P:txt(P.select_one('.g4-hero figcaption').get_text(' ',strip=True));q_=lambda P:txt(P.select_one('.g4-dek').get_text(' ',strip=True))
plats=pc('04-global-risk','hero-bengal-delta.jpg',alt_(GR),cap_(GR),q_(GR))+pc('05-food-security','hero-africa-soil-moisture.jpg',alt_(FS_),cap_(FS_),q_(FS_)).replace('class="plat"','class="plat flip"')+pc('06-nrm','hero-mekong-tree-cover.jpg',alt_(NP),cap_(NP),q_(NP))
def full(k):
    """The first page shortens some page descriptions. Use the page's own words in full."""
    a=cards_[k];t=a.p.decode_contents()
    if a.p.get_text().strip().endswith('…'):
        d=load(k).select_one('.section-dek');t=d.decode_contents()
    return fix(t)
GRP=[('Services',['09-services','10-nasa']),('Architecture',['01-architecture','02-gateway','03-geoai','07-shared-infra']),('Plan and sources',['roadmap','sources'])]
find=''.join(f'<h3 class="mid">{g}</h3><ul class="rows3">'+''.join(f'<li><h4><a href="#{VIEW[k]}">{fix(cards_[k].h3.decode_contents())}</a></h4><p>{full(k)}</p></li>' for k in ks)+'</ul>' for g,ks in GRP)
find='<h3 class="mid">SERVIR MCP</h3><ul class="rows3"><li><h4><a href="#mcp">The SERVIR MCP</a></h4><p>What the connector holds today, and what each platform will add, led by an infographic. It also lists all 130 platform services with their test results.</p></li></ul>'+find
S1=IX.select('section.plan-section');reg=S1[1].select('.stat');note=S1[1].select_one('.note')
rg=''.join(f'<div><dt>{fix(x.select_one(".k").decode_contents()).replace("<br/>",", ")}</dt><dd>{x.select_one(".n").get_text()}</dd></div>' for x in reg)
meta=''.join(f'<div><dt>{txt(m.select_one(".k").get_text(strip=True))}</dt><dd>{txt(re.sub(chr(92)+"s+"," ",m.select_one(".v").get_text(" ",strip=True)))}</dd></div>' for m in hd.select('.meta-item'))
HC=[('sa',42),('esa',23),('tsa',22),('eap',18),('wa',12),('mac',6)]
ticks=''.join(f'<span style="--hub:{V.HUB[k][1]};--n:{c}" title="{V.HUB[k][0]}: {c}">{"<i></i>"*c}</span>' for k,c in HC)
hl=''.join(f'<li>{V.hub(k)} <b>{c}</b></li>' for k,c in HC)
today='''<table class="tt"><thead><tr><th scope="col">Part</th><th scope="col">What it does</th><th scope="col">Today</th></tr></thead><tbody>
<tr><th scope="row"><a href="#mcp">SERVIR MCP</a></th><td data-label="What it does">Lets an AI assistant use SERVIR maps, tables and tools</td><td data-label="Today"><span class="tag is-on">In use</span></td></tr>
<tr><th scope="row"><a href="#all-services">Platform services</a></th><td data-label="What it does">130 services that other software can call. 81 pass a test in part. Each still runs on one computer, and none is on the MCP</td><td data-label="Today"><span class="tag">In development</span></td></tr>
<tr><th scope="row"><a href="#shared-infra">Job layer and data catalog</a></th><td data-label="What it does">Run the models, then publish results with their source and license</td><td data-label="Today"><span class="tag">In development</span></td></tr>
<tr><th scope="row"><a href="#gateway">Gateway</a></th><td data-label="What it does">One sign-in and one address for every part</td><td data-label="Today"><span class="tag">Not built yet</span></td></tr></tbody></table>'''
dek=txt(re.sub(r'\s+',' ',hd.select_one('.dek').get_text(' ',strip=True)));tag_=hd.select_one('.tagline').get_text(strip=True)
foot_=txt(IX.footer.select('p')[1].get_text(' ',strip=True))
def sec_(i,h,p,b,cls=''): return f'<section class="sec {cls}" id="{i}"><div class="head"><h2>{h}</h2><div class="head-text">{p}</div></div>{b}</section>'
# The SERVIR MCP, right under the opening. Its numbers come from the MCP page, so change them there.
OV_M=BeautifulSoup(mcp,'html.parser');OV_N={d.dt.get_text():d.dd.get_text() for d in OV_M.select('.onum > div')}
OV_RC='https://servirplatform.sig-gis.com/api/resolve/receipt/e23e34276b42f568';assert OV_RC in mcp and '121.3 km² of mangrove in 1996' in mcp
ov_promo=f'''<section class="ov-mcp" id="servir-mcp" aria-labelledby="ov-mcp-h"><div class="ov-in"><div class="ov-say"><p class="ov-tag"><b>SERVIR MCP</b> In use today</p><h2 id="ov-mcp-h">SERVIR, inside the AI assistant you already use</h2>
<p class="ov-lead">Ask about hazards, crops or land cover in plain words. Your assistant answers from SERVIR's maps, live feeds and reports, shows every source and says what is missing.</p>
<ul class="ov-plus"><li><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10.5l4.5 4.5L17 5"/></svg>Every claim has a source</li><li><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10.5l4.5 4.5L17 5"/></svg>Gaps are stated, not hidden</li><li><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10.5l4.5 4.5L17 5"/></svg>A receipt you can reopen</li><li><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10.5l4.5 4.5L17 5"/></svg>Room for your own data</li></ul>
<div class="ov-link"><p><b>Link to connect</b><span>By invitation</span></p><div class="ov-url"><code id="ov-addr">{ADDR}</code></div><div class="acts">{V.btn('Connect your assistant','#mcp-connect')}{V.btn('See what it can do','#mcp','line')}</div></div>
<p class="ov-fit"><span>Works with</span><b>Claude</b><b>ChatGPT</b><span>and other apps that speak MCP, the open standard for connecting AI assistants to tools</span></p></div>
<figure class="ov-chat"><div class="ov-win"><p class="ov-q"><span>You ask</span>How much mangrove is inside the Térraba-Sierpe wetland today, and has it grown or shrunk since 1996?</p>
<div class="ov-a"><span>Your assistant, with the SERVIR MCP</span><p>The map shows 121.3 km² of mangrove in <span>1996 <i>1</i></span> and 122.1 km² in <span>2020 <i>2</i>,</span> a change of +0.9 km² <span>(+0.7%) <i>3</i>.</span></p>
<img src="assets/mcp-map.jpg" width="1130" height="974" alt="Map of the Térraba-Sierpe wetland in Costa Rica. Most mangrove is stable, with thin edges of loss and gain along the channels."><ul><li><b>20</b> numbered evidence entries</li><li>Gaps listed</li><li><a href="{OV_RC}">Open the receipt</a></li></ul></div></div>
<figcaption>A real answer of October 20, 2026, shortened. Read it as little net change, not as proof of growth. Green is stable mangrove, red is lost and light green is gained. Global Mangrove Watch v3.0. Base map © OpenStreetMap contributors.</figcaption></figure></div>
<dl class="ov-nums"><div><dt>map layers</dt><dd>{OV_N['map layers']}</dd></div><div><dt>data feeds and tables</dt><dd>{OV_N['data feeds and tables']}</dd></div><div><dt>platforms it can answer for, each in part</dt><dd>{OV_N['platforms it can answer for, each in part']}</dd></div><div><dt>receipt with every checked answer</dt><dd>1</dd></div></dl>
<div class="ov-start"><h3>Three steps to your first answer</h3><ol><li><b>Get invited</b><span>Access is for invited SERVIR accounts. Each person signs in as themselves, with no shared keys.</span></li><li><b>Paste the link</b><span>Add it once in your assistant's settings. Nothing to install in Claude or ChatGPT.</span></li><li><b>Ask in plain words</b><span>Start with a place and a question. The answer comes back with its sources, its gaps and a receipt.</span></li></ol></div></section>'''
ov_hero=opener('globe-network.webp','Platform Inventory',dek,tag_,low=False).replace('</div></section>',f'<div class="acts">{V.btn("Meet the SERVIR MCP","#servir-mcp")}{V.btn("See the three platforms","#platforms","line")}</div></div></section>')
assert 'servir-mcp' in ov_hero
NEW['overview']=f'''<main id="overview" class="view" hidden>{ov_hero}
{ov_promo}
<section class="sec tight"><dl class="nums six">{rg}</dl></section>
{sec_('platforms','Three platforms, one shared system','<p>'+fix(S1[0].select_one('.section-dek').decode_contents())+'</p>',plats)}
{sec_('progress','How far along each platform is','<p>The same colors mean the same thing on every page. Each platform counts its own parts, so compare the shares and not the totals.</p>',pg,'tint')}
{sec_('today','What runs today','<p>SERVIR can already answer some questions in all three areas through one connector, the SERVIR MCP. It answers from maps and tables it holds, and cannot start a model yet.</p>',today)}
{sec_('hubs','Six hubs, 123 services','<p>Every hub is open. Each small bar is one service in the inventory.</p><a class="go" href="#services">See every service</a>',f'<div class="ticks" aria-hidden="true">{ticks}</div><ul class="hubl">{hl}</ul>','tint')}
{sec_('find','Everything else in the inventory','<p>Each page keeps its full content, with its tables, charts and sources.</p>',find)}
<section class="sec tight"><div class="keep plan-section bare">{fix(note)}</div><dl class="meta">{meta}</dl><p class="note">{foot_}</p></section>
{E_('Start with a platform','Each one opens with what it can show today.',('Global Risk','#global-risk'),('Food Security','#food-security'),('Natural Resource Management','#nrm'))}</main>'''
