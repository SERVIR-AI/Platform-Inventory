"""The Food Security page, put in the order all three platforms share."""
# where the work is: 12 services and 6 test places (positions are by country, not exact sites)
SV=[('Senegal','wa','Crop mapping and condition','Senegal'),('Senegal2','wa','Water ponds for herders, WENDOU','Senegal'),('WAfrica','wa','Desert locust risk, P-LOCUST','West Africa'),('Afghanistan','sa','In-season wheat mapping','Afghanistan'),('Nepal','sa','Rice mapping from phones and satellites','Nepal'),('Nepal2','sa','Agriculture Atlas of Nepal','Nepal'),('Kenya','esa','National crop monitor','Kenya'),('Kenya2','esa','Crop insurance payouts','Kenya'),('Horn','esa','Crop insurance sampling','Greater Horn of Africa'),('ESAfrica','esa','Climate-informed decisions','Eastern and Southern Africa'),('Myanmar','eap','Land and Agriculture Monitoring Project','Myanmar'),('Ecuador2','tsa','Mapping soil fertility','Ecuador')]
PL=[('Zambia','esa','Zambia','maize','passed'),('Ecuador','tsa','Ecuador','rice','runs'),('DryCorridor','mac','Dry Corridor','maize and coffee','held'),('Niger','wa','Niger and Burkina Faso','sorghum and millet','passed'),('NepalW','sa','Nepal','wheat','passed'),('Thailand','eap','Thailand','cassava','held')]
dots=''.join(f'<circle cx="{G["pt"][k][0]}" cy="{G["pt"][k][1]}" r="5.5" fill="{V.HUB[h][1]}" stroke="#fff" stroke-width="1.5"><title>{e(n)}, {e(c)}</title></circle>' for k,h,n,c in SV)
offs={'Zambia':(14,16,'start'),'Ecuador':(-12,16,'end'),'DryCorridor':(-12,-10,'end'),'Niger':(12,-10,'start'),'NepalW':(-8,-14,'middle'),'Thailand':(14,6,'start')}
offs={'Zambia':(-14,16,'end'),'Ecuador':(-14,8,'end'),'DryCorridor':(-14,5,'end'),'Niger':(-2,34,'middle'),'NepalW':(4,-30,'middle'),'Thailand':(14,20,'start')}
CW={'passed':'Passes in part','runs':'Built, not tested','held':'Failed its test'}
for i,(k,h,n,c,s) in enumerate(PL,1):
    x,y=G['pt'][k];dx,dy,an=offs[k]
    dots+=f'<g class="pl s-{s}"><rect x="{x-8}" y="{y-8}" width="16" height="16"/><text x="{x}" y="{y+4.5}" text-anchor="middle" class="num">{i}</text><text x="{x+dx}" y="{y+dy}" text-anchor="{an}" class="lab">{n}<tspan x="{x+dx}" dy="13" class="sub">{c}</tspan></text></g>'
hubs=''.join(f'<li>{V.hub(k)}</li>' for k in ('mac','tsa','wa','esa','sa','eap'))
pll=''.join(f'<li><b>{i}</b><span>{n}<small>{c}</small></span>{V.stat(s)}</li>' for i,(k,h,n,c,s) in enumerate(PL,1))
where=f'''<div class="g4-band alt" id="fs-where"><div class="wrap"><header class="g4-head"><h3>Where the work is</h3><div><p>Round dots are the twelve SERVIR services that show what planners need. Numbered squares are the six places where the whole chain is being tested.</p></div></header>
<div class="mapfig">{worldmap(dots,'World map of twelve SERVIR food services and six test places, in Central and South America, West, Eastern and Southern Africa, South Asia and Southeast Asia','100 95 775 330')}<div><ol class="pll">{pll}</ol><ul class="hubl">{hubs}</ul></div></div><p class="g4-after">Dots show the country or region, not an exact site. Land outline from Natural Earth.</p></div></div>'''
need='''<div class="g4-band need" id="fs-need"><div class="wrap"><header class="g4-head"><h3>The need is growing while the money shrinks</h3><div><p>Knowing early where to act matters more each season. FAO and WFP also warned that this El Niño could be one of the most intense on record.</p></div></header>
<div class="needs"><figure><figcaption><b>Hunger hotspots</b> listed by FAO and WFP in 2026</figcaption><div class="hb"><span>June</span><i style="--w:81.25%"></i><b>13</b></div><div class="hb"><span>November</span><i class="hot" style="--w:100%"></i><b>16</b></div></figure>
<figure><figcaption><b>Funding for food and nutrition</b> in the five worst hotspots, with 2022 as 100</figcaption><div class="hb"><span>2022</span><i style="--w:100%"></i><b>100</b></div><div class="hb"><span>2025</span><i class="hot" style="--w:38%"></i><b>38</b></div></figure></div><p class="g4-after">SRC</p></div></div>'''
st=B('fs-strategy');src=st.select_one('.g4-head a');assert '16' in st.select_one('.g4-head p').get_text() and '62%' in st.select_one('.g4-head p').get_text()
need=need.replace('SRC',f'Source: <a href="{src["href"]}">FAO and WFP, Hunger Hotspots, November 2026</a>. Funding fell 62% from 2022 to 2025.')
# eight crops tally, from the page's own table
tr=[(r.td.get_text(strip=True),r.select_one('.pill').get_text(strip=True)) for r in B('fs-tests').select('table tbody tr')]
ok=[t for t in tr if t[1]!='Failed'];tally='<figure class="tally"><figcaption><b>'+f'{len(ok)} of {len(tr)} crops</b> beat a simple guess, each in limited places</figcaption><ul>'+''.join(f'<li class="{"yes" if p!="Failed" else "no"}"><i></i>{c}</li>' for c,p in tr)+'</ul></figure>'
tests=keep(B('fs-tests')).replace('<div class="g4-two">',tally+'<div class="g4-two">',1)
arch=BeautifulSoup(str(B('fs-architecture')),'html.parser');
crumbs='<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="'+LIVE+'">Overview</a></li><li><span>Platforms</span></li><li><span aria-current="page">Food Security</span></li></ol></nav>'
JF=spine('fs','Crops and climate');FN=hero_nums(P);assert [b for _,b in FN][0]=='parts in the plan'
status=caution(status,'Work in progress, not ready for decisions.','')
def jump(J): return '<nav class="jump" aria-label="On this page">'+''.join(f'<a href="#{i}"><b>{n}</b> {t}</a>' for i,n,t in J)+'</nav>'
food=f'''<main id="food-security" class="view" hidden>
<section class="win open pic" style="background-image:url(assets/{fig.img['src'].split('/')[-1]})"><div class="open-in">{crumbs}<h1>Food Security</h1><p class="open-lead">{txt(hp[0].get_text())}</p><p class="open-p">{txt(hp[1].get_text())}</p><dl class="onum">{nums4(FN[0][0],FN[1][0],"food")}</dl></div><p class="pic-cap">{txt(fig.figcaption.get_text(' ',strip=True))}</p></section>
{jump(JF)}<div class="keep"><div class="plan-section g4">{status}
{chap('fs-1','1','The picture, from the field to the people','Why this is needed, how we chose to build it, and the state of every part.')}
{own_nums([FN[2]])}{need}{keep(st)}{keep(B('fs-status'))}
{chap('fs-2','2','Who needs it, and for which decision','Twelve services that ministries and hubs already use, and the gaps between them.')}
{where}{keep(B('fs-users'))}
{chap('fs-3','3','What we have built','The services that other software can call, with the test each one has had. The state of every part is on the board in chapter 1.')}
{keep(B('food-services'))}<p class="wrap mcplink"><a class="go" href="#mcp">See what the SERVIR MCP holds, and what each platform adds</a></p>
{chap('fs-4','4','Crop by crop, and a warmer climate','What we know about each of eleven crops today, and what changes by 2050.')}
{when(keep(B('fs-crops')))}{keep(B('fs-climate'))}
{chap('fs-5','5','The evidence so far','Maps the models draw today, how they scored, and the places where the whole chain is tested.')}
{keep(B('fs-maps'))}{tests}{keep(B('fs-places'))}
{chap('fs-6','6','How it fits with others, and with SERVIR','What others do better, what runs on the shared platform, and what is on its way to the MCP.')}
{keep(B('fs-compare'))}{keep(arch.div)}
{chap('fs-7','7','What comes next','Ten steps, the risks, and where to read more.')}
{keep(B('fs-next'))}</div></div>
{deeper('One page for each part, with equations, data, test results, limits and papers.','#food-security-methods','#food-security-engineering')}</main>'''
def drop(c,pat):
    while (m:=re.search(pat,c)):
        i=c.index('{',m.start());d=0
        for j in range(i,len(c)):
            d+=(c[j]=='{')-(c[j]=='}')
            if d==0: break
        c=c[:m.start()]+c[j+1:]
    return c
