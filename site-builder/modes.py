"""Light and dark mode.

Every fixed color in the styles, and in the charts drawn on the pages, becomes a name that holds two values:
its own color in light mode and a matching one in dark mode. `background:#d6e6f1` turns into
`background:var(--g-d6e6f1)`. The name says the job (g ground, t text, l line, f the fill of a shape) and the light color,
so light mode looks exactly as written. The dark values follow the section Dark mode of the SERVIR Design System.
Write plain colors in source/ and in the styles as before: the next build names them. The list is assets/site/modes.css.
"""
import json,math,os,re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
NAMES={}
# Colors that mean the same in both modes: the hubs, and what stands on a window onto the globe.
HUBS={'2380b0','91af3d','ffab40','e2725b','8e7cc3','26a69a','3db4f2'}
# Set by eye. Everything else is worked out by dark().
SET={'g-ffffff':'#0a1624','g-ebf1f6':'#0a1624','g-f6f9fb':'#08111b','g-d6e6f1':'#16273a','g-dfe7ee':'#16273a','g-e1eaf1':'#16273a',
 'g-c9d5df':'#2b3b4c','g-9cc7e2':'#24506e','g-bcd8ea':'#1f3a52','f-ffffff':'#0a1624','f-dfe7ee':'#22364a','f-cbd7e0':'#22364a',
 't-111a23':'#ebf1f6','l-111a23':'#ebf1f6','f-111a23':'#ebf1f6','l-ffffff':'#0a1624','l-c9d5df':'#2b3b4c','l-c6d2dd':'#2b3b4c',
 't-1b6a94':'#3db4f2','l-1b6a94':'#3db4f2','l-f6f9fb':'#08111b','f-fdfefe':'#0a1624',
 'f-e6ecf0':'#05080d','f-c3ccd0':'#4d5a61','f-86b6ee':'#2a5f9a','f-76838a':'#a1adb3'}   # the country map
SET.update({'f-a9cbda':'#24506e','f-1d5c86':'#1d5c86','f-a8690c':'#c98a2e','g-e9bdb8':'#5a2f2b','g-8fbbd8':'#3f8fc4'})
def lch(h):
    r,g,b=[(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in(int(h[i:i+2],16)/255 for i in(0,2,4))]
    l,m,s=[max(x,0)**(1/3) for x in(.4122214708*r+.5363325363*g+.0514459929*b,.2119034982*r+.6806995451*g+.1073969566*b,.0883024619*r+.2817188376*g+.6299787005*b)]
    L=.2104542553*l+.793617785*m-.0040720468*s;a=1.9779984951*l-2.428592205*m+.4505937099*s;b=.0259040371*l+.7827717662*m-.808675766*s
    return L,math.hypot(a,b),math.atan2(b,a)
def hexa(L,C,H):
    while True:
        a,b=C*math.cos(H),C*math.sin(H);l,m,s=(L+.3963377774*a+.2158037573*b)**3,(L-.1055613458*a-.0638541728*b)**3,(L-.0894841775*a-1.291485548*b)**3
        v=(4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.707614701*s)
        if C<.002 or all(-.001<=x<=1.001 for x in v): break
        C*=.95
    return '#'+''.join('%02x'%round(255*min(1,max(0,12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055))) for x in v)
def dark(job,h):
    if f'{job}-{h}' in SET: return SET[f'{job}-{h}']
    if h in HUBS: return '#'+h
    L,C,H=lch(h);plain=C<.045
    if job=='t':
        if L>=.68: return '#'+h
        return ('#ebf1f6' if L<.3 else '#c6d2dd' if L<.5 else '#a5b3c0') if plain else hexa(.8,min(C,.13),H)
    if job=='l': return ('#2b3b4c' if L>.8 else '#70818f' if L>.45 else '#a5b3c0') if plain else '#'+h if L>.6 else hexa(.72,min(C,.14),H)
    if L>.84 and C<.09: return hexa(.27 if job=='g' else .34,min(max(C,.03),.05),H)   # pale: a deep ground of the same hue
    if job=='g': return '#'+h
    if plain: return '#a5b3c0' if L<.45 else '#'+h
    return '#'+h if L>=.56 else hexa(.62,min(C,.15),H)
def long(h): h=h.lower();return ''.join(c*2 for c in h) if len(h)==3 else h
def name(job,h):
    h=long(h)
    if h in HUBS: return None
    NAMES[f'{job}-{h}']=dark(job,h);return f'var(--{job}-{h})'
HX=re.compile(r'(?<![\w&-])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![\w-])')
def job(p):
    """What a property, or one of the site's own color names, is used for."""
    if p in('color','-webkit-text-fill-color','caret-color'): return 't'
    if p in('background','background-color','background-image'): return 'g'
    if p.startswith(('border','outline','text-decoration')) or p in('stroke','column-rule'): return 'l'
    if p=='box-shadow': return 'l'
    if p in('fill','stop-color'): return 'f'
    if p.startswith('--'):
        n=p[2:]
        if n in('b','mf-ln') or n.startswith('line'): return 'l'
        if n in('t','accent','accent-strong','ink-soft','ink-faint','resolved','open') or n.startswith('status-'): return 't'
        if n in('k','paper-raised','card') or n.endswith('-soft'): return 'g'
        return 'f'
def turn(css,only=''):
    """Name the colors of a style sheet, or of the style of one element. A rule whose ground stays bright keeps its dark words."""
    def rule(m):
        s=m[0];ds=[d.split(':',1) for d in s.split(';') if ':' in d]
        if any(p.strip() in('background','background-color','--k') and (h:=HX.search(v)) and lch(dark('g',long(h[1]))[1:])[0]>.68 for p,v in ds): return s
        def one(d):
            p,_,v=d.partition(':');j=job(p.strip().lower())
            return d if not j or not v else p+':'+HX.sub(lambda h:name(j,h[1]) or h[0],v)
        return ';'.join(one(d) if 'url(' not in d else d for d in s.split(';'))
    # What is written for dark mode only stays as written.
    return ''.join(t if 'website-dark' in t else re.sub(r'[^{}]+',rule,t) for t in re.split(r'([^{}]*website-dark[^{}]*\{[^{}]*\})',css))
def turn_page(s):
    """The same for the styles and the drawings inside a page."""
    s=re.sub(r'style="([^"]*#[^"]*)"',lambda m:f'style="{turn(m[1])}"',s)
    def draw(m):
        out=[];stack=[]
        for part in re.split(r'(<[^>]+>)',m[0]):
            t=re.match(r'<(\w+)',part)
            if t:
                words=t[1] in('text','tspan') or (t[1]=='g' and 'font' in part)
                part=re.sub(r'\b(fill|stroke|stop-color)="#([0-9a-fA-F]{3,6})"',lambda a:f'{a[1]}="{name("l" if a[1]=="stroke" else "t" if words else "f",a[2]) or "#"+a[2]}"',part)
            out.append(part)
        return ''.join(out)
    return re.sub(r'<svg\b.*?</svg>',draw,s,flags=re.S)
def write_modes(texts):
    """Only the names in use, in both modes."""
    used=sorted({n for t in texts for n in re.findall(r'var\(--([gtlf]-[0-9a-f]{6})\)',t)})
    D=json.load(open(ROOT+'data/design-tokens-dark.json'))
    return ('/* Made by site-builder/modes.py. Do not edit. Light and dark values of every color of this site. */\n:root{color-scheme:light;'+''.join(f'--{n}:#{n[2:]};' for n in used)+'}\n'
     ':root:has(>[data-theme="website-dark"]){color-scheme:dark}\n[data-theme="website-dark"]{'+''.join(f'--{k}:{v};' for k,v in D.items())+''.join(f'--{n}:{dark(*n.split("-"))};' for n in used)+'}\n')
