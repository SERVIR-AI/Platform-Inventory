"""Small helpers shared by every page: status squares, hub names and colors, buttons and the footer."""
import html,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
R=ROOT+'source/'
LIVE='https://servir-ai.github.io/Platform-Inventory/'
e=html.escape

US={'licences':'licenses','licence':'license','Licence':'License','ploughed':'plowed','neighbouring':'neighboring','colours':'colors','colour':'color','programmes':'programs','programme':'program','grey':'gray','metres':'meters','kilometres':'kilometers','labelled':'labeled','travelled':'traveled','harmonised':'harmonized'}
# status: words, square, what it means
ST={'live':('Live','answers questions on the SERVIR MCP'),
 'passed':('Passes in part','passes its test in some places, seasons or crops, and not in others'),
 'runs':('Built, not tested','gives real results that have not been tested yet'),
 'held':('Failed its test','runs on real data, and is held back because it missed the mark'),
 'started':('Waiting for data','built, and has run only on sample data'),
 'none':('Not built yet','planned, no code yet'),'na':('Not planned','')}
def sq(s,t=''): return f'<i class="sq {s}"{f" title={chr(34)}{e(t)}{chr(34)}" if t else ""}></i>'
def stat(s): return f'<span class="stat">{sq(s)}{ST[s][0]}</span>'
HUB={'mac':('Mesoamerica and the Caribbean','#2380B0'),'tsa':('Tropical South America','#91AF3D'),'wa':('West Africa','#FFAB40'),'esa':('Eastern and Southern Africa','#E2725B'),'sa':('South Asia','#8E7CC3'),'eap':('East Asia and the Pacific','#26A69A')}
def hub(k): n,c=HUB[k]; return f'<span class="hub-mark" style="--hub:{c}"><i></i>{n}</span>'
def end(h,p,acts): return f'<footer class="win foot"><section class="end"><h2>{h}</h2><div><p>{p}</p><div class="acts">{acts}</div></div></section>{FOOT}</footer>'
def btn(t,h,c='light'): return f'<a class="pill {c}" href="{h}">{t}</a>'
L=lambda p:LIVE+p
FOOT=f'''<div class="foot-in"><div class="foot-top"><a class="mark" href="#overview" aria-label="Platform Inventory overview"><img class="on-dark" src="assets/servir-white.svg" alt="SERVIR" width="174" height="34"></a><p class="about">Engineering draft for review, not a final build commitment. It is a working record of three shared platforms and the services behind them.</p></div>
<nav class="foot-links" aria-label="Footer">
<div><h3>Platforms</h3><ul><li><a href="{L('04-global-risk.html')}">Global Risk</a></li><li><a href="#food-security">Food Security</a></li><li><a href="{L('06-nrm.html')}">Natural Resource Management</a></li></ul></div>
<div><h3>Services</h3><ul><li><a href="{L('platform-services.html')}">Platform services</a></li><li><a href="{L('09-services.html')}">Hub services</a></li><li><a href="{L('10-nasa.html')}">NASA assets</a></li></ul></div>
<div><h3>Architecture</h3><ul><li><a href="{L('01-architecture.html')}">How to build this</a></li><li><a href="{L('02-gateway.html')}">Gateway and repositories</a></li><li><a href="{L('07-shared-infra.html')}">Shared parts</a></li></ul></div>
<div><h3>Plan and sources</h3><ul><li><a href="{L('08-decisions.html')}">Decisions and roadmap</a></li><li><a href="{L('11-appendix.html')}">Sources</a></li><li><a href="{L('full-plan.html')}">The plan on one page</a></li></ul></div></nav>
<p class="note">The Global Secretariat is hosted by SIG-NAL. Earth imagery: NASA Earth Observatory. The hub network is drawn over land outlines from Natural Earth.</p></div>'''
