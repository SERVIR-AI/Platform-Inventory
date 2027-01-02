"""The SERVIR MCP page."""
# The SERVIR MCP page. "Today" was read from the live server's own list of what it holds on December 30, 2026.
KEYS={'Climate drivers, such as El Niño':'aao amm_sst amo_unsmoothed enso_cpc_probabilities enso_discussion enso_event_history enso_icen enso_oni enso_outlook enso_soi iod_dmi ipo_tpi mei_v2 nao nino12_sst nino34_sst nino4_sst pdo qbo_30mb tna_sst tni tsa_sst whwp',
'Mangrove trees, soil and carbon':'cr_nicoya_ccn_methods cr_nicoya_ccn_plant_biomass cr_nicoya_ccn_plot_carbon cr_nicoya_ccn_soil_depthseries cr_nicoya_ccn_woody_debris cr_nicoya_mangrove_soc_factor_ccn cr_terraba_ccn_methods cr_terraba_ccn_plant_biomass cr_terraba_ccn_plot_carbon cr_terraba_ccn_soil_depthseries cr_terraba_ccn_understory cr_terraba_ccn_woody_debris cr_terraba_mangrove_soc_factor_ccn global_ccn_cores_v170 global_ipcc2013_wetlands_mangrove_tier1_factors global_mangrove_forest_structure_geb2021 marsoc_tidal_marsh_soc pa_chiriqui_ccn_crop_carbon pa_chiriqui_ccn_methods pa_chiriqui_ccn_plant_biomass pa_chiriqui_ccn_plot_carbon pa_chiriqui_ccn_soil_depthseries pa_chiriqui_ccn_understory pa_chiriqui_ccn_woody_debris',
'Floods, rain, air and earthquakes':'bangkok_flood_districts_lightsail_diagnostic_20261007 bangkok_thaiwater_observations_pilot btb_station_rainfall ec_geoglows_flood_signal ec_geoglows_parish_signal_2026 ec_geoglows_replay_2026_skill sea_pm25_province_forecast sea_pm25_upstream_direct_diagnostic_20261007 usgs_quakes_m45_month',
'Mangrove restoration, flood protection and tourism':'ke_mow_flood_protection_units mangrove_restoration_mow_americas_africa mangrove_restoration_mow_sea_pacific mangrove_restoration_mow_south_asia sn_mow_flood_protection_units sn_mow_mangrove_tourism',
'Species and sea temperature':'cr_gbif_mangrove_occurrences cr_nicoya_biooracle_sst_2010s cr_nicoya_obis_checklist ec_gbif_mangrove_occurrences ec_guayaquil_obis_checklist gt_gbif_mangrove_occurrences',
'Rice, food prices and crop conditions':'ec_espac_arroz_provincia_anual ec_hdba_arroz_anual ec_ipc_alimentos_mensual ec_mag_spr_arroz_provincia_anual geoglam_conditions',
'Land cover areas and check points':'ec_mapbiomas_lulc_validation_points mapbiomas_colombia_lulc_c3_area','Population':'th_subdistrict_population'}
FC={k:len(set(v.split())) for k,v in KEYS.items()};FT=sum(FC.values())
STK=[('South Asia and neighbors','Himalaya land cover, ICIMOD',2000,2022,9),
('Costa Rica','Mangrove baseline, Gulf of Nicoya, CATIE',1956,2014,2),('Costa Rica','Mangrove mask, CATIE, 1956',1956,1956,1),('Costa Rica','Mangrove masks, CATIE, 1985 and 2014',1985,2014,1),('Costa Rica','Global Mangrove Watch',1996,2020,2),('Costa Rica','ESA WorldCover, 10 m',2020,2021,11),('Costa Rica','Wetland map, Gulf of Nicoya',2020,2022,9),('Costa Rica','Wetland map, Térraba-Sierpe',2020,2022,9),
('Ecuador','MapBiomas land cover, yearly',1990,2025,21),('Ecuador','MapBiomas water surface, yearly',1990,2025,2),('Ecuador','Global Mangrove Watch, Gulf of Guayaquil',1996,2020,2),('Ecuador','Official land cover, MAATE',2020,2022,10),('Ecuador','Wetland map, Gulf of Guayaquil',2020,2022,9),('Ecuador','ESA WorldCover, 10 m',2020,2021,11),('Ecuador','MapBiomas, before and after 2020',2020,2025,21),('Ecuador','Soil fertility, Gulf of Guayaquil',2022,2022,5),('Ecuador','Soil fertility, Esmeraldas mangroves',2022,2022,5),
('Brazil','Global Mangrove Watch, Pará coast',1996,2020,2),('Brazil','MapBiomas land cover, 10 m',2017,2025,23),('Brazil','MapBiomas, Salinópolis, 10 m',2017,2025,23),('Brazil','Wetland map, Pará coast',2020,2022,9),('Brazil','ESA WorldCover, Pará coast',2021,2021,11),
('Peru, Brazil and Bolivia','MapBiomas Amazonia, MAP region',1985,2023,21),
('Guatemala','Land use, MAGA, Pacific coast',2003,2025,13),('Guatemala','Global Mangrove Watch, Pacific coast',1996,2020,2),('Guatemala','Wetland map, Pacific coast',2020,2022,9),('Guatemala','ESA WorldCover, Pacific coast',2021,2021,11),
('Kenya','Global Mangrove Watch, Vanga to Lamu',1996,2020,2),('Kenya','Wetland map, Vanga to Lamu',2020,2022,9),('Kenya','ESA WorldCover, Lamu',2021,2021,11),
('Senegal and The Gambia','Global Mangrove Watch, Saloum and Casamance',1996,2020,2),
('Indonesia','Global Mangrove Watch, Demak coast',1996,2020,2),('Indonesia','Mangrove extent',2017,2024,2),('Indonesia','Landforms, South Sumatra',2026,2026,15),
('Thailand','Global Mangrove Watch, Phuket',1996,2020,2),('Thailand','ESA WorldCover, Phuket',2021,2021,11),
('Vietnam','Global Mangrove Watch, Cà Mau coast',1996,2020,2),('Vietnam','Protected areas, Cà Mau coast',2026,2026,3)]
TW={'failed':'Failed its test','passed':'Passes in part','test':'In testing','runs':'Built, not tested','each':'Tested each time'}
TC={'failed':'failed','passed':'passed','test':'test','runs':'runs','each':'each'}
ALL=[(p,g,s) for p in S['platforms'] for g in p['groups'] for s in g['services']];assert len(ALL)==130
from collections import Counter as Ct
TOT=Ct(s['test'] for _,_,s in ALL)
PID={'risk':'Global Risk','food':'Food Security','nrm':'Natural Resource Management'}
FACT={ # what the live MCP holds, by theme. None: nothing found in its list.
'risk':[('Floods, coasts and water','River flood maps for 10-year to 500-year floods and flash flood maps, Southeast Asia. Flood susceptibility for Guayas and Los Ríos, and river flood signals, Ecuador. Water levels, Bangkok pilot.'),
 ('Storms and wind','Cyclone and storm maps, Southeast Asia.'),('Heat, cold, drought and fire','Drought and fire maps, Southeast Asia. One heat map, as a demonstration.'),
 ('Air and dust','Fine particle forecast by province, Southeast Asia.'),('Earth hazards','Earthquake, tsunami and landslide maps, Southeast Asia. Earthquake shaking for Taiwan. The past month of earthquakes, worldwide.'),
 ('Snow, ice and glaciers',None),('Across all hazards','People, roads, hospitals, schools, buildings and shelters inside a mapped hazard, with risk weighted by vulnerability.')],
'food':[('The field','Official rice maps by season, 2014 to 2025, Ecuador.'),('The harvest','Crop conditions from GEOGLAM. Maize calendars for Kenya and Zambia. Rice harvest by province, Ecuador, 2002 to 2025.'),
 ('Infrastructure and trade',None),('The people','Food prices and rice supply, Ecuador. Reports by FEWS NET, IPC, WFP and others in the document library.')],
'nrm':[('Forest and mining','Fires by land cover class. Mining as a class in the MapBiomas maps. Clearing from 2022 to 2024, Gulf of Guayaquil.'),('Land maps and areas',f'{len(STK)} sets of maps in 20 countries, with change between mapped years.'),
 ('Carbon','Mangrove trees and soil measured in Costa Rica and Panama, soil cores worldwide, and IPCC default values.'),('Did it work?',None),
 ('Water, heat and daily life','Yearly water surface, Ecuador. Coastal wetland maps. Flood protection and tourism value of mangroves, Kenya and Senegal.'),
 ('Wildlife and restoration','Protected areas, species records, and where mangroves could be restored.')]}
for p in S['platforms']: assert [g['name'] for g in p['groups']]==[a for a,_ in FACT[p['id']]],p['id']
def usq(s,p): return f'<button type="button" class="u {TC[s["test"]]}" data-n="{e(txt(s["name"]))}" data-t="{TW[s["test"]]}" data-w="{e(txt(s["note"]))}" aria-label="{e(txt(s["name"]))}, {TW[s["test"]]}"></button>'
HOLD={'risk':('Hazard maps made by others',['Floods, 10 to 500 years','Flash floods','Drought','Fire','Landslides','Cyclones and storms','Tsunami','Earthquakes'],'Southeast Asia, Taiwan and Ecuador'),
 'food':('Reports, calendars and climate signals',['Maize outlook evidence','Rice supply and prices','Crop conditions',f'{FC["Climate drivers, such as El Niño"]} climate feeds','Document library'],'Kenya, Zambia and Ecuador'),
 'nrm':('Land cover made by hubs and partners',[f'{len(STK)} sets of maps','Change between years','Mangrove carbon','Mining','Fires','Restoration potential'],'20 countries, often one region of each')}
FIRST={'risk':'A flood map for one country','food':'Crop calendars, drafts ready for 32 countries','nrm':'One service that passed, as a map or a table'}
def col(p):
    h,items,wh=HOLD[p['id']];sv=[s for g in p['groups'] for s in g['services']];c=Ct(s['test'] for s in sv)
    un=''.join(f'<div class="ug"><span>{e(txt(g["name"]))}</span><div>{"".join(usq(s,p) for s in g["services"])}</div></div>' for g in p['groups'])
    nx=''.join(f'<li>{txt(n)}</li>' for n in p['next'])
    return f'''<div class="ic"><h3>{p['name']}</h3><div class="now"><b>{h}</b><ul>{''.join(f'<li>{i}</li>' for i in items)}</ul><p>{wh}</p></div>
<div class="next"><span class="up" aria-hidden="true"></span><h4>First to be added</h4><b>{FIRST[p['id']]}</b><ol>{nx}</ol></div>
<div class="line"><span class="up dash" aria-hidden="true"></span><h4><strong>{len(sv)}</strong> services waiting in line</h4>{un}</div></div>'''
key=''.join(f'<li><i class="u {k}"></i><b>{TOT[k]}</b> {TW[k]}</li>' for k in('passed','test','runs','failed','each'))
info=f'''<section class="info" id="mcp-picture" aria-labelledby="ih"><div class="info-in"><div class="info-h"><h2 id="ih">In the MCP today, and what comes next</h2><p>Read from top to bottom: what an assistant can use now, the first results to add, and every service built so far. Choose a square to see what it does.</p></div>
<div class="ask"><span>A person asks an AI assistant</span><span>The SERVIR MCP gathers the evidence</span><span>The answer comes back with sources and a receipt</span></div>
<div class="rowl"><span class="l1">In the MCP today</span><span class="l2">Added next</span><span class="l3">Built, on one computer</span></div>
<div class="cols">{''.join(col(p) for p in S['platforms'])}</div>
<div class="ubar"><ul class="ukey">{key}</ul><p id="uinfo" aria-live="polite">Choose a square above to see the service, its test and its result.</p></div></div>
<p class="info-n">No service from the three platforms is on the MCP yet. What it holds today comes from hubs, partners and public sources. Adding anything needs a person's approval. This is work in progress and not ready for decisions: the teams that built the services ran the tests, and no outside expert has reviewed one so far.</p></section>'''
# three small maps
CN={'risk':['Brunei','Cambodia','Indonesia','Laos','Malaysia','Myanmar','Philippines','Singapore','Thailand','Timor-Leste','Vietnam','Taiwan','Ecuador'],'food':['Ecuador','Kenya','Zambia'],
'nrm':['Afghanistan','Pakistan','India','Nepal','Bhutan','Bangladesh','Myanmar','China','Costa Rica','Ecuador','Brazil','Guatemala','Kenya','Indonesia','Thailand','Vietnam','Senegal','Gambia','Peru','Bolivia']}
MT={'risk':('Hazards','Southeast Asia, Taiwan and Ecuador. Place by place, people and buildings exposed to a mapped hazard.'),'food':('Food','Maize in Kenya and Zambia, and rice in Ecuador.'),'nrm':('Land cover','20 countries, in many of them only a coast or one region.')}
maps3=''.join(f'<figure>{worldmap("".join(chr(60)+f"path class=on d={chr(34)}{G[chr(99)][n]}{chr(34)}><title>{n}</title></path>" for n in CN[k]),MT[k][0]+": "+", ".join(CN[k]))}<figcaption><b>{PID[k]}: {MT[k][0].lower()}</b> {MT[k][1]}</figcaption></figure>' for k in CN)
mx=max(FC.values());feeds=''.join(f'<li><span>{k}</span><i style="--w:{v/mx*100:.1f}%"></i><b>{v}</b></li>' for k,v in sorted(FC.items(),key=lambda x:-x[1]))
# timeline
Y0,Y1=1955,2027;X=lambda y:(y-Y0)/(Y1-Y0)*100
rows='';last=''
for c,nm,a,b,k in STK:
    rows+=(f'<li class="gc">{c}</li>' if c!=last else '')+f'<li><span>{nm}</span><span class="gt"><i style="left:{X(a):.2f}%;width:{max(X(b+1)-X(a),1.4):.2f}%"></i></span><small>{a if a==b else f"{a} to {b}"}</small><small>{k} class{"es" if k>1 else ""}</small></li>';last=c
axis=''.join(f'<span style="left:{X(y):.2f}%">{y}</span>' for y in range(1960,2027,10))
# tools
TL=[('Find','Turn a place and a season into an area and dates','resolve_place_time, start_here','live'),('Fetch','Search the library, open a document, read a feed','corpus_search, corpus_document, feeds_query','live'),('Compute','Run a model on request','planned','none'),('Add context','Bring in the crop calendar and risk weights','context_get, risk_weights','live'),('Assemble','Put numbered evidence in one pack','assemble_pack, compose_run','live'),('Check','Block paragraphs without a source','verify_groundedness, publish_answer','live'),('Record','Issue a receipt that anyone can open','record_receipt','live'),('Contribute','Let hubs add their own data and methods','contribute_submit, contribute_status, contribute_share','live')]
pipe=''.join(f'<li class="{s}"><b>{a}</b><span>{b}</span><code>{c}</code><em>{"Works today" if s=="live" else "Not built yet"}</em></li>' for a,b,c,s in TL)
def adds(p):
    F=dict(FACT[p['id']]);r=''
    for g in p['groups']:
        t=F[g['name']];c=Ct(s['test'] for s in g['services'])
        r+=f'<tr><th scope="row">{e(txt(g["name"]))}</th><td data-label="In the MCP today" class="{"" if t else "no"}">{t or "Nothing yet"}</td><td data-label="What this platform adds"><ul class="addl">'+''.join(f'<li><i class="u {s["test"]}" title="{TW[s["test"]]}"></i>{e(txt(s["name"]))}</li>' for s in g['services'])+'</ul></td></tr>'
    return f'<table class="adds"><thead><tr><th scope="col">Topic</th><th scope="col">In the MCP today</th><th scope="col">What this platform adds</th></tr></thead><tbody>{r}</tbody></table>'
GAP={'risk':['It scores 3 of the 11 vulnerability indicator families that the regional scheme names.','Dates and licenses are missing for some of the older layers.'],
'food':['Rain, temperature and season forecast feeds are named and not connected: CHIRPS, TAMSAT, CHIRTS, ERA5, ECMWF, NMME and others.','Its crop calendars are approximations. Better ones from the hubs are pending.','It cannot yet say how much planted area is under stress.'],
'nrm':['Accuracy is given only where the map maker published it.','Carbon comes only from tables that people contributed, never from a model.','A land cover map for Southeast Asia is listed and not ready to use.']}
IMG={'risk':('hero-bengal-delta.jpg','Coastal flood depth in a 1-in-100-year storm tide, Bengal delta. A Global Risk model output, not on the MCP yet.'),'food':('hero-africa-soil-moisture.jpg','Soil moisture over cropland, September to November 2026. A Food Security model output, not on the MCP yet.'),'nrm':('hero-mekong-tree-cover.jpg','Trees around the lower Mekong: blue still stands, orange was lost from 2001 to 2025. Drawn from open partner data, not on the MCP yet.')}
LK={'risk':L('04-global-risk.html'),'food':'#food-security','nrm':L('06-nrm.html')}
plats=''
for p in S['platforms']:
    k=p['id'];sv=[s for g in p['groups'] for s in g['services']];c=Ct(s['test'] for s in sv)
    bar=''.join(f'<span class="{t}" style="flex:{c[t]}"><b>{c[t]}</b></span>' for t in('passed','test','runs','failed','each') if c[t])
    plats+=f'''<section class="sec pf" id="mcp-{k}" aria-labelledby="h-{k}"><div class="pfh"><div><h2 id="h-{k}">{p['name']}</h2><p class="lead2">{txt(p['mcp_today'])}</p><h3>What happens next</h3><ol class="steps5 one">{''.join(f'<li><span>{txt(n)}</span></li>' for n in p['next'])}</ol><h3>{len(sv)} services to bring over, by test result</h3><div class="sbar2">{bar}</div><ul class="ukey">{''.join(f'<li><i class="u {t}"></i><b>{c[t]}</b> {TW[t]}</li>' for t in('passed','test','runs','failed','each') if c[t])}</ul><a class="go" href="{LK[k]}">See {p['name']}</a></div><figure><img src="assets/{IMG[k][0]}" alt="{IMG[k][1]}" loading="lazy" width="1500" height="1140"><figcaption>{IMG[k][1]}</figcaption></figure></div>
{adds(p)}<div class="gaps"><h3>What the MCP itself says is missing</h3><ul>{''.join(f'<li>{g}</li>' for g in GAP[k])}</ul></div></section>'''
O=BeautifulSoup(open(R+'platform-services.html').read(),'html.parser');om=O.find(id='platform-services')
bands=om.select('.g4-band');kb=''.join(keep(b) for b in bands if b.get('id')!='x')
# The product and guide sections: words from the runbook, in source/mcp-guide.html.
GD=BeautifulSoup(open(R+'mcp-guide.html',encoding='utf-8').read(),'html.parser')
gd={x['id']:str(x) for x in GD.find_all('section',recursive=False)}
def guide(k): return gd.pop(k)
ADDR='https://servirplatform.sig-gis.com/mcp'
JM=[('mcp-why','1','Why it is different'),('mcp-proof','2','A real answer'),('mcp-picture','3','What it holds'),('mcp-tools','4','How it works'),('mcp-use','5','Uses'),('mcp-connect','6','Connect'),('mcp-trust','7','Security'),('mcp-add','8','Add your data'),('mcp-risk','9','Coming next'),('mcp-ref','10','Reference'),('mcp-help','11','Help')]
mcp=f'''<main id="mcp" class="view" hidden><section class="win open mo mp-top"><video class="mp-earth" muted loop playsinline preload="none" poster="assets/earth-turn.webp" aria-hidden="true" tabindex="-1"><source src="assets/earth-turn-small.mp4" type="video/mp4" media="(max-width:640px)"><source src="assets/earth-turn.mp4" type="video/mp4"></video><div class="open-in"><h1>The SERVIR MCP</h1><p class="open-lead">Give your AI assistant SERVIR's maps, data and reports. Get answers that carry their sources, their gaps and a receipt.</p><div class="acts">{V.btn('Connect your assistant','#mcp-connect')}{V.btn('See a real answer','#mcp-proof','line')}</div><dl class="onum"><div><dt>platforms it can answer for, each in part</dt><dd>3</dd></div><div><dt>map layers</dt><dd>644</dd></div><div><dt>data feeds and tables</dt><dd>{FT}</dd></div><div><dt>services built and not yet added</dt><dd>130</dd></div></dl></div><p class="mp-credit"><span>Earth images: NASA</span></p></section>
<div class="mp-addr"><p><b>One address for every assistant</b><code id="mcp-addr">{ADDR}</code></p><p>Works with Claude, ChatGPT, Google Antigravity and other apps that speak MCP. By invitation.</p></div>
{jump(JM)}{guide('mcp-why')}{guide('mcp-proof')}{info}
<section class="sec" id="mcp-holds"><div class="head"><h2>Where it can answer today</h2><div class="head-text"><p>Three packs, three different reaches. A question outside the colored places gets a plain "not covered", never a guess.</p></div></div><div class="maps3">{maps3}</div><p class="note">Colored where the MCP holds at least one map or table for the pack. Outlines from Natural Earth, which imply no position on status.</p>
<h3 class="mid">{len(STK)} sets of land cover and wetland maps, and the years they span</h3><p class="text">The longest reaches back to 1956, for the mangroves of the Gulf of Nicoya. A bar shows the first and last mapped year. Many sets have gaps between.</p><div class="gantt"><div class="gax" aria-hidden="true"><span class="gt">{axis}</span></div><ul>{rows}</ul></div>
<h3 class="mid">{FT} feeds and tables, by subject</h3><p class="text">El Niño signals and mangrove carbon are well covered. Crops and people are thin, and that is where the platforms add most.</p><ul class="feeds">{feeds}</ul><p class="note">Our grouping of the server's own list. It includes a few pilots, demonstrations and checks. The MCP also holds more than 100 sets of boundaries, points and lines added by hubs and partners, 5 calculation methods, and a library of reports.</p></section>
<section class="sec" id="mcp-tools"><div class="head"><h2>How it answers, step by step</h2><div class="head-text"><p>Twenty tools do the work. One step is missing: the MCP cannot start a model yet. So a finished map can be added sooner than the service that made it.</p></div></div><ol class="pipe">{pipe}</ol><p class="note">Four more tools help people build their own screens, and one lists what the server holds.</p></section>
{guide('mcp-loop')}{guide('mcp-output')}{guide('mcp-use')}{guide('mcp-connect')}{guide('mcp-trust')}{guide('mcp-add')}
{plats}
<div class="keep" id="mcp-all"><div class="plan-section g4">{chap('mcp-all-h','9','All 130 services, and how far each one is','The five steps, what could go on the MCP, each service with its test, and the status words.')}<div class="g4-band"><div class="wrap"><p class="mcp-lead">What Global Risk, Food Security and Natural Resource Management can already answer, and how far each service is from the shared connector.</p><p class="g4-after"><b>Work in progress, not ready for decisions.</b> Tests were run by the teams that built the services. None is on the SERVIR MCP so far. Status on December 30, 2026.</p></div></div>{kb}</div></div>
{guide('mcp-ref')}{guide('mcp-help')}
<p class="srcline">The guide sections follow the <a href="https://servirplatform.sig-gis.com/runbook/">MCP runbook</a>, checked against the live server. What the MCP holds was read from the live server on December 30, 2026. The services come from the three platforms' own records on the same day.</p>
{V.end('Put your assistant to work','Connect in minutes with an invited SERVIR account, or see the platforms behind it.',V.btn('Connect your assistant','#mcp-connect')+V.btn('Overview','#overview','line'))}</main>'''
print('feeds',FT,FC,'stacks',len(STK),[b.get('id') for b in bands])

assert not gd,'not placed: '+', '.join(gd)
