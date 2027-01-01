"""The document export: one plain file that opens well in Google Docs and Word. Words and tables come from source/document.html, pictures of the site's own diagrams from site-builder/pictures/."""
import base64
DOCN=[('Global Risk',4,'risk'),('Food Security',5,'food'),('Natural Resource Management',6,'nrm'),('The SERVIR MCP',0,'mcp'),('Hub services',9,'hubs'),('NASA assets',10,'nasa'),('How to build this',1,'build'),('Gateway and repositories',2,'gateway'),('GeoAI strategy',3,'geoai'),('Shared parts',7,'shared'),('Roadmap to 2030',8,'decisions'),('Sources and naming',11,'sources')]
# chapter -> [(words in a heading, where the picture goes, picture, caption)]
PICT={1:[('The shared system','diagram','shared-system','The shared system, from the people who use it down to the data it stands on.'),('The shared system','end','built-today','How much of it exists today. Status on December 21, 2026.')],
2:[('The GitHub migration inventory','start','repositories','263 repositories, and what to do with each. Counted from the tables below.')],
4:[('1. Who needs it','start','risk-where','Where the twelve documented services are, and the hazard and clock each one needs.'),('Fig. 2: The build matrix','start','risk-glance','23 hazards on three clocks, at a glance. Drawn from the table below.'),('5. By country','start','risk-country','The model version used in each country, here for river flood. The live map on the Global Risk page shows all 23 hazards.'),('Fig. 3a','diagram','risk-elements','How the elements interact, from the data sources to the people who use the answers.')],
5:[('1. Following','before','food-need','The need is growing while the money shrinks.'),('3. Twelve services','start','food-where','Where the work is. Numbers mark the six places where the whole chain is tested.'),('Fig. 5','diagram','food-elements','How the elements interact, from the data sources to the people who use the answers.')],
6:[('1. Following','start','nrm-layers','How one change is read: a picture of the land, a land cover map, what changed, and whether it was allowed.'),('3. Twelve services','start','nrm-where','Where the twelve documented services are.'),('4. Twelve themes','start','nrm-glance','Twelve themes and three questions, at a glance. Drawn from the table below.'),('7. Some first tests','start','nrm-rules','Three rules hold the platform together.'),('Fig. 7','diagram','nrm-elements','How the elements interact, from the data sources to the people who use the answers.')],
8:[('Decisions 1','before','decisions','23 decisions, at a glance.'),('Four-phase roadmap','start','roadmap','The four phases.')],
9:[('Status across','start','hub-status',"What each hub's own pages say. Counted from the tables below."),('The six hubs','start','hub-services','123 services in six hubs. Colored where a hub names the country for at least one service.')],
10:[('Global Risk','before','nasa-gaps','Which gap each asset fills. Drawn from the tables below.')]}
SQC={'Live':'2F5E12','Counted':'4B7A1C','In part':'FFAB40','Passes in part':'4B7A1C','Operational':'4B7A1C','Resolved':'4B7A1C','In place':'4B7A1C','Wrap as MCP':'4B7A1C','Partly live':'4B7A1C','In testing':'7B5EB8','Active':'3F78AE','Partner':'3F78AE','Partner has it':'3F78AE','Migrate':'3F78AE','SERVIR tool exists':'1D4F7C','Existing tool':'1D4F7C','Built, not tested':'E9A93A','Partly built':'E9A93A','Partly live':'E9A93A','In development':'E9A93A','In build':'E9A93A','Review':'E9A93A','Waiting for data':'9DB0C2','Design only':'9DB0C2','Failed its test':'B5312B','Open':'B5312B','Gap':'B5312B','No longer active':'B5312B'}
FF="font-family:'Plus Jakarta Sans',Arial,sans-serif"
pic=lambda n:'data:image/png;base64,'+base64.b64encode(open(f'{HERE}/pictures/{n}.png','rb').read()).decode()
def figure(n,cap,w=640):
    if n=='mcp-picture': w=560
    return B(f'<p><img src="{pic(n)}" width="{w}" alt="{V.e(cap)}"/></p><p class="cap">{V.e(cap)}</p>','html.parser')
from bs4 import BeautifulSoup as B
src=B(open(R+'document.html').read(),'html.parser');base=src.body or src
blk=[n for n in base.find_all(True,recursive=False) if n.name!='hr']
heads=[i for i,n in enumerate(blk) if n.name=='h1']
front=blk[:heads[1]];chap={}
for a,b in zip(heads[1:],heads[2:]+[len(blk)]): chap[int(re.match(r'\s*(\d+)',blk[a].get_text())[1])]=blk[a+1:b]
def part(k,words):
    """Take one h2 and what follows it out of a chapter."""
    c=chap[k];i=next(i for i,n in enumerate(c) if n.name=='h2' and words in n.get_text());j=next((j for j in range(i+1,len(c)) if c[j].name=='h2'),len(c))
    got=c[i:j];chap[k]=c[:i]+c[j:];return got
def words_of(n,inline=True):
    """Same words as the site: page names, dates, spelling and hub names. Code stays as it is."""
    for x in n.find_all(True): 
        for at in('class','id'): del x[at]
    for s in n.find_all('span'): s.unwrap()
    n.smooth()
    for b in n.find_all('b')+([n] if n.name=='b' else []):
        m=re.fullmatch(r'\s*\[([^\]]+)\]\s*',b.get_text())
        if m: b.clear();c=SQC.get(m[1],'C6D2DD');b.append(B(f'<span style="color:#{c}">■</span>','html.parser'));b.append(' '+m[1])
    for t in list(n.find_all(string=True)):
        if {'code','pre'}&{p.name for p in t.parents}: continue
        w=txt(str(t))
        if w=='Not given' and t.find_parent(['td','th','li','p']) and t.find_parent(['td','th','li','p']).get_text().strip()!=str(t).strip(): w=', '
        t.replace_with(w)
    for a in n.find_all('a',href=True):
        h=a['href']
        if not re.match(r'[a-z]+:|#',h): a['href']=LIVE+h
    for i in n.find_all('img'): i['alt']=txt(i.get('alt',''))
    return n
def tidy(n):
    n=words_of(n)
    if n.name in('h2','h3'): n.string=re.sub(r'^(Fig\. \w+)[,:]? ',r'\1: ',n.get_text().strip())
    for t in ([n] if n.name=='table' else n.find_all('table')):
        del t['border'];t['cellspacing']='0'
        for r in t.find_all('tr'):
            c=r.find_all(['td','th'],recursive=False)
            for i,d in enumerate(c):
                if d.name=='th': d['style']='border:none;border-bottom:1px solid #7C8A97;color:#58636E;text-align:left;vertical-align:bottom;padding:5pt 8pt 4pt 0;font-weight:400;font-size:9pt'
                else: d['style']='border:none;border-bottom:1px solid #C6D2DD;vertical-align:top;padding:5pt 8pt 5pt 0;font-size:9.5pt'
    return n
SKIPT=0
def mcp_chapter():
    p=B(open(ROOT+'platform-services.html').read(),'html.parser');o=[]
    P=lambda q:[f'<p>{x.decode_contents()}</p>' for x in p.select(q)]
    fig=lambda n,c:str(figure(n,c))
    o+=P('.open-lead');o.append('<h2>In the MCP today, and what comes next</h2><p>Read from top to bottom: what an assistant can use now, the first results to add, and every service built so far.</p>'+fig('mcp-picture','What the MCP holds today, what is added first, and the 130 services waiting in line. Each square is one service.'))
    o+=P('#mcp-picture .info-n')
    o.append(f'<p>How to connect, what comes back, security, adding data, reference and help are on the <a href="{LIVE}platform-services.html">SERVIR MCP page</a>.</p>')
    o.append('<h2>Where it can answer today</h2>');o+=P('#mcp-holds .head-text p');o.append(fig('mcp-where','Colored where the MCP holds at least one map or table for the pack.'))
    o.append('<h3>38 sets of land cover and wetland maps, and the years they span</h3>');h=p.select('#mcp-holds p.text');o.append(str(h[0]).replace('A bar shows the first and last mapped year.','The years are the first and last ones mapped.'));rows='';g=''
    for li in p.select('.gantt li'):
        if 'gc' in li.get('class',[]): g=li.get_text()
        else: s=li.find('span').get_text();m=[x.get_text() for x in li.find_all('small')];rows+=f'<tr><td><b>{V.e(g)}</b></td><td>{V.e(s)}</td>'+''.join(f'<td>{V.e(x)}</td>' for x in m)+'</tr>'
    o.append('<table><tr><th>Place</th><th>Maps</th><th>Years</th><th>Detail</th></tr>'+rows+'</table>')
    o.append('<h3>76 feeds and tables, by subject</h3>'+str(h[1])+fig('mcp-feeds','Feeds and tables on the MCP, by subject.'));o.append('<p>'+p.select('#mcp-holds p.note')[-1].decode_contents()+'</p>')
    o.append('<h2>How it answers, step by step</h2>');o+=P('#mcp-tools .head-text p');o.append(fig('mcp-steps','The steps from a question to an answer with a receipt.'));o+=P('#mcp-tools > .note, #mcp-tools .note')
    for k,n in(('risk','Global Risk'),('food','Food Security'),('nrm','Natural Resource Management')):
        s=p.select_one('#mcp-'+k);o.append(f'<h2>{n}: what is on the MCP, and what will be added</h2>');o.append('<p>'+s.select_one('.lead2').decode_contents()+'</p><p><b>What happens next</b></p><ol>'+''.join(f'<li>{x.get_text()}</li>' for x in s.select('.steps5 li'))+'</ol><p><b>'+s.select('.pfh h3')[1].get_text()+'.</b> '+', '.join(x.get_text(' ',strip=True) for x in s.select('.ukey li'))+'</p>')
        t=B(str(s.select_one('table.adds')),'html.parser').table
        for i in t.select('i.u'): i.replace_with(B(f'<span style="color:#{SQC.get(i["title"],"9DC3DD")}">■</span> ','html.parser'))
        r='<tr><th>Topic</th><th>In the MCP today</th><th>What this platform adds</th></tr>'
        for q in t.select('tbody tr'):
            c=q.find_all(['th','td'],recursive=False);l=c[2].select('li')
            r+=f'<tr><td><b>{c[0].get_text()}</b></td><td>{c[1].decode_contents()}</td><td>'+('<br/>'.join(x.decode_contents() for x in l) or c[2].decode_contents())+'</td></tr>'
        o.append(f'<table>{r}</table><p>Green squares pass a test in part, purple are in testing, yellow are built and not tested, and pale blue are tested each time they run.</p>')
        o.append('<h3>What the MCP itself says is missing</h3>'+str(s.select_one('.gaps ul')))
    x=B(''.join(o),'html.parser')
    for s in x.find_all('span'):
        if '■' not in s.get_text(): s.unwrap()
    sq=[(s,str(s)) for s in x.find_all('span')]
    for t in x.find_all('table'):
        del t['class']
        for d in t.find_all(['td','th']): d['style']=('border:none;border-bottom:1px solid #7C8A97;color:#58636E;text-align:left;vertical-align:bottom;padding:5pt 8pt 4pt 0;font-weight:400;font-size:9pt' if d.name=='th' else 'border:none;border-bottom:1px solid #C6D2DD;vertical-align:top;padding:5pt 8pt 5pt 0;font-size:9.5pt')
    for a in x.find_all('a',href=True):
        if not re.match(r'[a-z]+:|#',a['href']): a['href']=LIVE+a['href']
    for n in x.find_all(True):
        if n.name!='p' or n.get('class')!=['cap']: del n['class']
        del n['id']
    return str(x)+''.join(str(tidy(n)) for n in part(7,'Services and the SERVIR MCP'))
def at_risk_part():
    """Who and what is at risk, from the Global Risk page and data/risk-coverage.json, so both follow the site."""
    p=B(open(R+'04-global-risk.html',encoding='utf-8').read(),'html.parser');a,b=p.select_one('#gr-counted'),p.select_one('#gr-at-risk-plan');W={'yes':'Counted','part':'In part','no':'Not yet'}
    hd=lambda n:n.select_one('.g4-head h3').get_text();ld=lambda n:n.select_one('.g4-head p').decode_contents();c=a.select('.g4-uc')
    o=f'<h2>Who and what is at risk</h2><p><b>{hd(a)}.</b> {ld(a)}</p><table><tr><th>Who or what</th>'+''.join(f'<th>{q.get_text()}</th>' for q in c[0].select('dt'))+'</tr>'
    o+=''.join(f'<tr><td><b>{u.h4.get_text()}</b></td>'+''.join(f'<td>{q.decode_contents()}</td>' for q in u.select('dd'))+'</tr>' for u in c)+'</table>'
    o+=f'<p>The website has <a href="{LIVE}methods/who-and-what-is-at-risk.html">the data, the method and the first results for each</a>.</p>'
    o+=f'<h3>What each hazard model counts today</h3><p>Counted: the model gives a number. In part: only some of it, or kept apart from the total. Checked on {RC["as_of"]}.</p><table><tr><th>Hazard</th>'+''.join(f'<th>{t}</th>' for _,t in RK)+'</tr>'
    o+=''.join(f'<tr><td><b>{h["name"]}</b></td>'+''.join(f'<td><b>[{W[h[k][0]]}]</b><br/>{V.e(h[k][1])}</td>' for k,_ in RK)+'</tr>' for h in RH)+'</table>'
    o+=f'<h3>{hd(b)}</h3><p>{ld(b)}</p><ol>'+''.join(f'<li><b>{l.b.get_text()}:</b> {l.decode_contents().split("</b>",1)[1]}</li>' for l in b.select('ol li'))+'</ol>'
    return [n for n in B(o,'html.parser').find_all(True,recursive=False)]
i=next(i for i,n in enumerate(chap[4]) if n.name=='h2' and n.get_text().startswith('3. What you get'));chap[4][i:i]=at_risk_part()
def plot_rows(n): return [(gt_(r.b),gt_(r.select_one('.gx-lab'))[len(gt_(r.b)):].strip(),gt_(r.select_one('.gx-val b')),gt_(r.select_one('.gx-val span')),r['title'].split(': ',1)[1]) for r in n.select('.gx-row')]
gt_=lambda n:re.sub(r'\s+',' ',n.get_text(' ',strip=True)).replace(' ,',',').replace(' .','.')
tab_=lambda h,rows:'<table><tr>'+''.join(f'<th>{x}</th>' for x in h)+'</tr>'+''.join('<tr><td><b>'+r[0]+'</b></td>'+''.join(f'<td>{x}</td>' for x in r[1:])+'</tr>' for r in rows)+'</table>'
def table_of(t):
    c=[[gt_(x) for x in r.find_all(['th','td'])] for r in t.find_all('tr')];return tab_(c[0],c[1:])
def nodes(o):
    x=B(o,'html.parser')
    for a in x.find_all('a',href=True):
        if not re.match(r'[a-z]+:|#',a['href']): a['href']=LIVE+a['href']
    return [n for n in x.find_all(True,recursive=False)]
def lifelines_part():
    """Schools, clinics and power on seven past disasters, from the Global Risk page."""
    n=B(open(R+'04-global-risk.html',encoding='utf-8').read(),'html.parser').select_one('#gr-lifelines');o=f'<h2>{gt_(n.h3)}</h2><p>{gt_(n.select_one(".g4-head p"))}</p>'
    for c in n.select('.ll-3 > div'): o+=f'<h3>{gt_(c.h4)}</h3><p>{gt_(c.p)}</p>'+tab_(['Event','Place','Ours ÷ record','Million dollars, ours against the record'],[r[:4] for r in plot_rows(c)])
    k=n.select('.g4-also');T=n.select('table');o+=f'<h3>{gt_(k[0])}</h3><p>{gt_(k[0].find_next("p"))}</p>{table_of(T[0])}<p>{gt_(T[0].find_next("p")).replace(", and the shading shows the share","")}</p><h3>{gt_(k[1])}</h3>{table_of(T[1])}<p>{gt_(T[1].find_next("p")).replace(" See the method, every test and the limits","")} <a href="methods/who-and-what-is-at-risk.html#infrastructure">See the method, every test and the limits</a></p>'
    return nodes(o)
def nrm_part():
    """One verdict for each of 28 services, and the check on real actions, from the NRM page."""
    p=B(open(R+'06-nrm.html',encoding='utf-8').read(),'html.parser');v,a=p.select_one('#nrm-verdicts'),p.select_one('#nrm-actions')
    o=f'<h2>{gt_(v.h3)}</h2><p>{gt_(v.select_one(".g4-head p"))}</p>'+tab_(['Verdict','Services'],[(gt_(d.dt),d.dd.decode_contents()) for d in v.select('.sv-g > div')])
    t=v.select_one('details table');h=[gt_(x) for x in t.select('thead th')];o+=f'<p>{v.select_one("dl").find_next_sibling("p").decode_contents()}</p>'+tab_(h,[[gt_(x) for x in r.find_all('td')] for r in t.select('tbody tr')])
    c=a.select_one('.ll-3 > div');o+=f'<h2>{gt_(a.h3)}</h2><p>{gt_(a.select_one(".g4-head p"))}</p><h3>{gt_(c.h4)}</h3><p>{gt_(c.p).replace("The line is the 95% range.","The range in brackets is the 95% range.")}</p>'+tab_(['What','Where','Change against places nearby'],[(r[0],r[1],r[4]) for r in plot_rows(c)])
    for d in a.select('.g4-two > div'): 
        o+=f'<h3>{gt_(d.h4)}</h3>'
        for x in d.find_all(['p','ul'],recursive=False): o+=str(x) if x.name=='ul' else f'<p>{x.decode_contents()}</p>'
        if d.table: o+=table_of(d.table)
    return nodes(o.replace(' class="sv-l"',''))
i=next(i for i,n in enumerate(chap[4]) if n.name=='h2' and n.get_text().startswith('3. What you get'));chap[4][i:i]=lifelines_part()
i=next(i for i,n in enumerate(chap[6]) if n.name=='h2' and n.get_text().startswith('8. Nepal and Peru'));chap[6][i:i]=nrm_part()
mcpc=mcp_chapter()
out=[];used=set()
for name,k,i in DOCN:
    out.append(f'<h1 id="{i}">{name}</h1>')
    if not k: out.append(mcpc);continue
    todo=list(PICT.get(k,[]));cur=None;end=[]
    for n in chap[k]:
        raw=n.get_text()
        if n.name=='h2':
            out+=end;end=[];cur=raw.strip()
            for q in [q for q in todo if cur.replace('\xa0',' ').startswith(q[0]) and q[1]=='before']: out.append(str(figure(q[2],q[3])));used.add(q[2]);todo.remove(q)
        if '[Diagram]' in raw:
            q=next((q for q in todo if q[1]=='diagram' and cur.startswith(q[0])));n=words_of(n);alt=n.get_text().replace('[Diagram] ','')
            out.append(str(figure(q[2],q[3])).replace('alt="'+V.e(q[3]),'alt="'+V.e(alt),1).replace('<p class="cap">'+V.e(q[3]),'<p class="cap">'+V.e(alt)));used.add(q[2]);todo.remove(q);continue
        out.append(str(tidy(n)))
        if n.name=='h2':
            for q in [q for q in todo if cur.replace('\xa0',' ').startswith(q[0]) and q[1] in('start','end')]:
                (end if q[1]=='end' else out).append(str(figure(q[2],q[3])));used.add(q[2]);todo.remove(q)
    out+=end
    if todo: raise SystemExit(f'document: no place for {todo}')
NEWH={'Hindu Kush Himalaya,':'South Asia: Hindu Kush Himalaya,','Southeast Asia,':'East Asia and the Pacific: Southeast Asia,','Eastern & Southern Africa,':'Eastern and Southern Africa:','Central America,':'Mesoamerica and the Caribbean: Central America,'}
for i,x in enumerate(out):
    if x.startswith('<h2'):
        for a,b in NEWH.items():
            if x.startswith('<h2>'+V.e(a)): out[i]='<h2>'+b+x[4+len(V.e(a)):]
for n in front:
    if n.get_text().strip().startswith('Hubs:'): n.clear();n.append(B('<b>Hubs:</b> '+', '.join(V.HUB[k][0] for k in('wa','mac','sa','eap','tsa','esa')),'html.parser'))
lead=''.join(str(tidy(n)) for n in front[2:] if not(n.name=='h1') and 'Contents' not in n.get_text() and n.name!='ul')
logo=base64.b64encode(open(ROOT+'assets/site/servir-full-color.png','rb').read()).decode()
page=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>SERVIR Platform Ecosystem Engineering Plan</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');
body{{{FF};font-size:10.5pt;line-height:1.45;color:#111A23;background:#fff;max-width:680px;margin:40px auto;padding:0 20px}}
h1{{{FF};font-weight:500;font-size:24pt;line-height:1.2;margin:48pt 0 10pt;color:#111A23;page-break-before:always}}
h1.first{{font-size:30pt;margin-top:24pt;page-break-before:avoid}}
h2{{{FF};font-weight:500;font-size:16pt;line-height:1.25;margin:26pt 0 8pt;color:#111A23}}
h3{{{FF};font-weight:500;font-size:12.5pt;margin:18pt 0 6pt;color:#111A23}}
b,strong{{font-weight:600}} a{{color:#1B6A94}} img{{max-width:100%;height:auto}}
table{{border-collapse:collapse;width:100%;margin:8pt 0 14pt}} .cap{{font-size:9pt;color:#58636E}} tr{{page-break-inside:avoid}} h1,h2,h3{{page-break-after:avoid}}
pre{{font-family:'Roboto Mono',Consolas,monospace;font-size:9pt;background:#EBF1F6;padding:10pt;white-space:pre-wrap}} code{{font-family:'Roboto Mono',Consolas,monospace;font-size:9.5pt}}
</style></head><body>
<p><img src="data:image/png;base64,{logo}" width="190" alt="SERVIR"/></p>
<h1 class="first">Platform Ecosystem Engineering Plan</h1>
{lead}
<h2>Contents</h2><ul>{''.join(f'<li><a href="#{i}">{n}</a></li>' for n,k,i in DOCN)}</ul>
{chr(10).join(out)}
</body></html>'''
open(ROOT+'SERVIR-Engineering-Plan-doc.html','w',encoding='utf-8').write(page)
