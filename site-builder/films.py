"""One film near the top of its page: a picture with a play button, the chapters to jump to, and the words to read."""
FILMS={k:v for k,v in json.load(open(ROOT+'data/films.json',encoding='utf-8')).items() if k[0]!='_'}
mmss=lambda s:f'{int(s)//60}:{int(s)%60:02d}'
def spoken(f):
    """The captions as one paragraph for each chapter."""
    P=[[] for _ in f['parts']]
    for b in re.split(r'\n\s*\n',open(ROOT+f'data/films/{f["key"]}.srt',encoding='utf-8').read().strip()):
        _,t,*w=b.split('\n');h,m,s=t.split(' --> ')[0].replace(',','.').split(':');t=int(h)*3600+int(m)*60+float(s)
        P[max(i for i,(a,_) in enumerate(f['parts']) if t>=a-.3)].append(' '.join(w))
    return ''.join(f'<h4>{e(n)}</h4><p>{e(" ".join(p))}</p>' for (_,n),p in zip(f['parts'],P))
def film(v):
    f=FILMS[v];ps=''.join(f'<li><button type="button" data-t="{a}"><span>{e(n)}</span><small>{mmss(a)}</small></button></li>' for a,n in f['parts'])
    return f'''<section class="film" id="{v}-film" aria-labelledby="{v}-film-h" style="--film:{f["color"]}"><div class="film-in">
<header><h2 id="{v}-film-h">{e(f["heading"])}</h2><p>{e(f["lead"])}</p></header>
<div class="film-box"{f' data-youtube="{e(f["youtube"])}"' if f.get("youtube") else ""}>{f'<img src="assets/film-{f["key"]}.jpg" alt="" width="1280" height="720">' if f.get("youtube") else f"""<video playsinline preload="none" poster="assets/film-{f["key"]}.jpg" src="{f["src"]}" aria-label="Film: {e(f["title"])}"></video>"""}<button type="button" class="film-go" aria-label="Play the film, {f["length"]} minutes"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4l13 8-13 8z"/></svg><span>Play film</span><small>{f["length"]}</small></button><p class="film-no" role="status" hidden>The film did not load. Check your connection and try again.</p></div>
<ol class="film-parts" aria-label="Chapters of the film">{ps}</ol>
<div class="film-more"><p>{e(f["note"])}{f' <a href="https://www.youtube.com/watch?v={e(f["youtube"])}">Watch on YouTube</a>' if f.get("youtube") else ""}</p><details><summary>Read the words of the film</summary><div class="film-words">{spoken(f)}</div></details></div>
</div></section>'''
def add_film(s,v):
    """Right after the caution line of a platform page, or after the page menu where there is none."""
    m=re.search(rf'<main id="{v}".*?</main>',s,re.S);b=m[0]
    c=re.search(r'<p class="g4-status">.*?</p>',b,re.S) if v!='architecture' else re.search(r'<nav class="jump".*?</nav>',b,re.S)
    return s[:m.start()+c.end()]+film(v)+s[m.start()+c.end():]
for v in FILMS: page=add_film(page,v)
