"""Parts of the Overview page that show the approach. Every number and quote here stands on another page of the site, and is checked against it."""
SH_P={k:re.sub(r'\s+',' ',BeautifulSoup(food if v=='food-security' else NEW[v],'html.parser').get_text(' ')) for k,v in(('gr','global-risk'),('fs','food-security'),('nrm','nrm'))}
SH_P['mcp']=re.sub(r'\s+',' ',OV_M.get_text(' '))
def sh_is(page,*words):
    for w in words: assert w in SH_P[page],(page,w)
SH_CK='<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10.5l4.5 4.5L17 5"/></svg>'
# ---- the test record, failures included ----
SH_T=[('c-pass',81,'Passes in part'),('c-test',23,'In testing'),('c-built',11,'Built, not tested'),('c-fail',2,'Failed its test'),('c-wait',13,'Tested each time')]
for _,n,t in SH_T: sh_is('mcp',f'{n} {t}')
assert sum(n for _,n,_ in SH_T)==130
SH_R=[('gr','84%','of the flooding that satellites saw falls inside our 100-year flood map. 15 regions checked','the map holds 84% of the flooding they saw','#global-risk','Passes in part','p'),
 ('fs','71 of 96','African country seasons start near a planting month the country reports','71 of 96 African country seasons start near a planting month the country reports','#food-security','Passes in part','p'),
 ('fs','15 to 51%','of food mills, stores and markets found, so the map is held back','the map found between 15 and 51% of sites','#food-security','Failed its test','f')]
for p,_,_,w,*_r in SH_R: sh_is(p,w)
sh_tests=f'<div class="sh-test">{sbar(SH_T)}<ul class="ck">'+''.join(f'<li><i class="{c}"></i><b>{n}</b> {t}</li>' for c,n,t in SH_T)+'</ul></div><ul class="sh-res">'+''.join(f'<li><span class="sh-st {k}">{s}</span><b>{n}</b><p>{d}. <a href="{h}">See the test</a></p></li>' for _,n,d,_w,h,s,k in SH_R)+'</ul><p class="sh-note sh-own">The teams that built the services ran these tests. No outside expert has reviewed one so far, and nothing here is ready for decisions.</p>'
# ---- an ordinary answer beside one of ours ----
SH_C=[('Where does this come from?','A plausible paragraph','Numbered citations to named documents, maps and feeds'),('How old is it?','Often not said','Each source carries its date and how it was checked'),('What is missing?','Often not said','A list of declared gaps, part of the answer'),('Can I open it again later?','The chat, if you kept it','A receipt that anyone with the link can open'),('Who did the arithmetic?','The model','The platform, with a stated method')]
for r in SH_C: sh_is('mcp',' '.join(r))
sh_vs='<table class="sh-vs"><thead><tr><th scope="col">What you ask of an answer</th><th scope="col">Ordinary AI answer</th><th scope="col">Through the SERVIR MCP</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{a}</th><td data-label="Ordinary AI answer">{b}</td><td data-label="Through the SERVIR MCP">{SH_CK}<span>{c}</span></td></tr>' for a,b,c in SH_C)+'</tbody></table>'
SH_L=[('Assemble','The platform','Maps, live feeds and documents go into one numbered pack, with a list of what could not be found.'),('Draft','Your assistant','It writes the answer, using that pack only.'),('Check','The platform','Every paragraph needs a citation that exists. A draft that fails does not ship.'),('Record','The platform','A receipt ties the question, the pack and the answer together. It outlives the chat.')]
sh_loop='<ol class="sh-loop">'+''.join(f'<li class="{"you" if w.startswith("Your") else ""}"><span>{w}</span><b>{t}</b><p>{d}</p></li>' for t,w,d in SH_L)+'</ol>'
# ---- the top of the page ----
OV_DEK=dek
def piece(a,z): i=ov_promo.index(a);return ov_promo[i:ov_promo.index(z,i)+len(z)]
ov_link=piece('<div class="ov-link">','</div></div>');ov_fit=piece('<p class="ov-fit">','</p></div>')[:-6];ov_chat=piece('<figure class="ov-chat">','</figure>');ov_four=piece('<dl class="ov-nums">','</dl>');ov_three=piece('<div class="ov-start">','</ol></div>');ov_plus=piece('<ul class="ov-plus">','</ul>')
sh_about=f'<section class="sec sh-about" id="inventory"><div class="head"><h2>Platform Inventory</h2><div class="head-text"><p>{dek}</p><p class="q">{tag_}</p></div></div><dl class="nums six">{rg}</dl></section>'
S_TEST=sec_('tests','We publish the tests, including the ones that fail','<p>130 services are built. Each one shows how its test went, or says that it has none yet, so you can see what to trust and what to leave.</p><a class="go" href="#all-services">See all 130 services</a>',sh_tests)
S_VS=sec_('compare','An ordinary AI answer, and one from SERVIR','<p>The model is always yours. What changes is the evidence it has to stand on.</p>',sh_vs)
S_LOOP=sec_('how','The evidence is fixed before a word is written','<p>Because the evidence comes first, the assistant cannot go looking for something to justify a sentence it has already written.</p>',sh_loop,'sh-dark')
OV_TOP=f'''<section class="win ov-mcp sh-first" id="servir-mcp"><div class="ov-in"><div class="ov-say"><p class="ov-tag"><b>SERVIR MCP</b> In use today</p><h1>Ask SERVIR. Check every answer.</h1><p class="ov-lead">SERVIR's maps, live feeds and reports, inside the AI assistant you already use. Ask about hazards, crops or land cover in plain words.</p>{ov_link}{ov_fit}</div>{ov_chat}</div>{ov_four}</section>
{S_VS}{S_LOOP}<section class="ov-mcp sh-go"><div><h2>SERVIR, inside the AI assistant you already use</h2>{ov_plus}{ov_three}</div></section>{S_TEST}{sh_about}'''
