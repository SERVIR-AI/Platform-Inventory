"""Who and what is at risk: people, vulnerable groups, infrastructure and environment, from data/risk-coverage.json.

It draws the squares on the Global Risk page, the table on the shared methods page, and one short list on each hazard page.
"""
import json
RC=json.load(open(ROOT+'data/risk-coverage.json',encoding='utf-8'));RH=RC['hazards'];assert len(RH)==23
RK=[('people','People'),('vulnerable','Vulnerable groups'),('infrastructure','Infrastructure'),('environment','Environment')]
RW={'yes':'Counted','part':'In part','no':'Not yet'}
RCN={k:C3(h[k][0] for h in RH) for k,_ in RK}
RKEY=skey([('q-yes','Counted: the model gives a number'),('q-part','In part: only some of it, or kept apart from the total'),('q-no','Not yet')])
def risk_grid():
    head='<li class="hh"><span></span><b>People</b><b>Vulner- able groups</b><b>Infra- struc- ture</b><b>Envi- ron- ment</b></li>'.replace('- ','&shy;')
    gs=[]
    for g in dict.fromkeys(h['group'] for h in RH):
        gs.append((sum(h['group']==g for h in RH),f'<li class="gg">{g}</li>'+''.join(f'<li><span><a href="#m-{h["page"]}-at-risk">{h["name"]}</a></span>'+''.join(f'<i class="q-{h[k][0]}" role="img" aria-label="{t}: {RW[h[k][0]]}" title="{e(h["name"])}, {t.lower()}: {RW[h[k][0]].lower()}. {e(h[k][1])}"></i>' for k,t in RK)+'</li>' for h in RH if h['group']==g)))
    l=r='';n=0
    for c,x in gs:
        if n<11: l+=x
        else: r+=x
        n+=c
    return f'<figure class="hg wr-g" style="--c:4"><div class="hgw"><ul class="hgl">{head}{l}</ul><ul class="hgl">{head}{r}</ul></div><figcaption>{RKEY}<span>One row for each methods page. Checked on {RC["as_of"]}. Choose a hazard to see what it counts.</span></figcaption></figure>'
def risk_sums():
    return '<ul class="wr-sum">'+''.join(f'<li><h4>{t}</h4>{sbar([("q-"+s,RCN[k][s],RW[s].lower()) for s in RW])}<p>{", ".join(f"{RCN[k][s]} {RW[s].lower()}" for s in RW if RCN[k][s])}</p></li>' for k,t in RK)+'</ul>'
def risk_table():
    rows='';last=None
    for h in RH:
        if h['group']!=last: rows+=f'<tr class="wr-gr"><th colspan="5" scope="colgroup">{h["group"]}</th></tr>';last=h['group']
        rows+=f'<tr><th scope="row"><a href="#m-{h["page"]}-at-risk">{h["name"]}</a></th>'+''.join(f'<td><b class="wr-w"><i class="q-{h[k][0]}"></i>{RW[h[k][0]]}</b>{h[k][1]}</td>' for k,_ in RK)+'</tr>'
    return f'<div class="table-scroll" tabindex="0"><table class="w4 wr-t"><thead><tr><th>Hazard</th>{"".join(f"<th>{t}</th>" for _,t in RK)}</tr></thead><tbody>{rows}</tbody></table></div>{RKEY}'
RMADE={'grid':risk_grid,'sums':risk_sums,'table':risk_table}
def risk_fill(html_):
    """Put the made parts where a source page asks for them: <div data-risk="table"></div>."""
    return re.sub(r'<div data-risk="(\w+)"></div>',lambda m:RMADE[m[1]](),html_)
def risk_line(M,page):
    """Add 'Who and what is counted' to a hazard page, after its limits."""
    h=next((h for h in RH if h['page']==page),None)
    if not h: return
    s=''.join(f'<div><dt>{t}</dt><dd><b class="wr-w"><i class="q-{h[k][0]}"></i>{RW[h[k][0]]}</b>{h[k][1]}</dd></div>' for k,t in RK)
    M.select_one('#limits').insert_after(BeautifulSoup(f'<section class="mf-sec" id="at-risk"><h2>Who and what is counted</h2><dl class="wr-l">{s}</dl><p><a href="who-and-what-is-at-risk.html">How each group is counted, and what comes next</a></p></section>','html.parser'))
    M.select_one('.mf-toc a[href="#limits"]').insert_after(BeautifulSoup('<a href="#at-risk">Who and what is counted</a>','html.parser'))
