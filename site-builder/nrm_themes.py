"""Puts the parts of source/06-nrm-themes.html where they belong on the Natural Resource Management page.

The big picture, the rights, the test traps and the scenarios are sections of their own. The rest sits inside the row
of its theme. The words stay in source/06-nrm-themes.html. The old address sends people to the new places.
"""
import collections
NTP=load('06-nrm-themes');nt=lambda i:NTP.find(id=i).select_one('.wrap')
nkids=lambda i:[c for c in nt(i).find_all(True,recursive=False)]
def nhead(i):
    """The heading and first words of a part, as they look inside a row."""
    h=nt(i).select_one('.g4-head');return f'<h4 class="fs-sub">{h.h3.decode_contents()}</h4>'+''.join(f'<p class="fs-lead">{p.decode_contents()}</p>' for p in h.select('div p'))
def ntrow(tb,name):
    """One row of a table, as a small list with the table's own column names."""
    r=next(r for r in tb.select('tbody tr') if r.td.get_text(' ',strip=True)==name);USED.append(name)
    return f'<div class="nt-card"><h5>{r.td.decode_contents()}</h5><dl>'+''.join(f'<div><dt>{t["data-l"]}</dt><dd>{t.decode_contents()}</dd></div>' for t in r.select('td')[1:])+'</dl></div>'
def fold_themes():
    """Extra content for each theme, by its number."""
    global USED
    USED=[];ln=nt('nrm-lines').select('table');lines,topics,have=ln;L=nkids('nrm-land');X=collections.defaultdict(str)
    k=next(i for i,c in enumerate(L) if c.get_text(strip=True)=='One change, read two ways')
    line=lambda *n:'<h4 class="fs-sub">What we start from, and the first test</h4><div class="nt-cards">'+''.join(ntrow(lines,x) for x in n)+'</div>'
    topic=lambda *n:f'<h4 class="fs-sub">{"One more topic" if len(n)==1 else "More topics"} inside this theme</h4><div class="nt-cards">'+''.join(ntrow(topics,x) for x in n)+'</div>'
    own=lambda c:f'<h4 class="fs-sub">What Peru and Nepal already have</h4><div class="nt-cards">'+''.join(f'<div class="nt-card"><h5><b>{r.td.get_text()}</b></h5><p>{r.select("td")[c].decode_contents()}</p></div>' for r in have.select('tbody tr'))+'</div>'
    see='<p class="fs-lead"><a href="06-nrm.html#nrm-rights">Whose land is it, and was the change allowed?</a> has the boundaries and permits that this theme depends on.</p>'
    X['01']=f'<div id="nrm-land">{nhead("nrm-land")}{"".join(str(c) for c in L[1:k])}</div>'+topic('Rangelands and land degradation')
    X['02']=see+topic('Fire','Air quality and smoke')
    X['03']=see+topic('Harm from mining to rivers and people')
    X['06']=line('MRV for REDD+')+str(nt('nrm-lines').select_one('p.fs-lead'))+own(2)+topic('National forest reports to FAO')
    X['07']=f'<div id="nrm-blue">{nhead("nrm-blue")}{"".join(str(c) for c in nkids("nrm-blue")[1:])}</div>'
    X['08']=topic('Peatlands')
    X['09']=line('Biodiversity','Conservation')+topic('Invasive species')
    X['10']=f'<div id="nrm-services">{nhead("nrm-services")}<p class="nx-big"><a href="06-nrm-methods.html#services-landscape">See all 28 services in one picture</a></p>{"".join(str(c) for c in nkids("nrm-services")[1:])}</div>'+line('Ecosystem service valuation')+own(1)+str(nt('nrm-lines').select_one('.g4-gap'))
    X['12']=line('Restoration')
    assert sorted(USED)==sorted(r.td.get_text(' ',strip=True) for t in(lines,topics) for r in t.select('tbody tr')),'a row of the themes page is left out or used twice'
    return X,''.join(str(c) for c in L[k:])
TAG={'01':'Hub maps, models and steps inside','02':'Fire and smoke inside','03':'River harm inside','06':'First test and country records inside','07':'Habitat table, maps and prototypes inside','08':'Peatlands inside','09':'First tests and invasive species inside','10':'All 28 services inside','12':'First test inside'}
def themes_band(band):
    """The table of themes, with the detail of each theme inside its row."""
    X,two=fold_themes();b=BeautifulSoup(str(band),'html.parser');left=set(X)
    for r in b.select('details.g4-haz'):
        n=r.select_one('.g4-name');q=n.get_text()[:2]
        if q not in X: continue
        left.discard(q);n.append(BeautifulSoup(f'<em class="nt-tag">{TAG[q]}</em>','html.parser'))
        r.append(BeautifulSoup(f'<div class="nt-in">{X[q]}</div>','html.parser'))
    assert not left,left
    return fix(b,frm='themes'),two
def nt_fold(i,sub=''):
    """A part that opens on request, with its heading always in view."""
    h=nt(i).select_one('.g4-head');return fix(f'<div class="g4-band" id="{i}"><div class="wrap"><details class="nf-fold"><summary><h3>{h.h3.decode_contents()}</h3></summary>'+''.join(f'<p class="fs-lead">{p.decode_contents()}</p>' for p in h.select('div p'))+''.join(str(c) for c in nkids(i)[1:])+'</details></div></div>')
def nt_part(i,more='',cls=''):
    """A part shown whole. more goes in before its end."""
    return fix(f'<div class="g4-band{cls}" id="{i}"><div class="wrap">'+''.join(str(c) for c in nkids(i))+more+'</div></div>')
def next_line():
    k=nkids('nrm-lines');i=next(i for i,c in enumerate(k) if c.get_text(strip=True)=='How one line feeds the next');h=nt('nrm-lines').select_one('.g4-head')
    return f'<div id="nrm-lines"><h4 class="fs-sub">{h.h3.decode_contents()}</h4>'+''.join(f'<p class="fs-lead">{p.decode_contents()}</p>' for p in h.select('div p'))+f'<h5 class="nt-h5">{k[i].decode_contents()}</h5>{k[i+1]}</div>'
