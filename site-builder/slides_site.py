"""Slides drawn from the built pages, so they follow the site when it changes. Read by slides.py."""
_P={}
def page(f):
    if f not in _P: _P[f]=B(re.sub(r'var\(--[gtlf]-([0-9a-f]{6})\)',r'#\1',open(ROOT+f+'.html',encoding='utf-8').read()),'html.parser')
    return _P[f]
gt=lambda n:re.sub(r'\s+',' ',n.get_text(' ',strip=True)).replace(' ,',',').replace(' .','.')
CC={'c-pass':LGREEN,'c-has':STEEL,'c-live':GREEN,'c-built':YEL,'c-test':PUR,'c-none':LINE,'c-wait':PALE,'c-fail':RED,'c-tool':NAVY}
hubc=lambda n:re.search(r'#(\w{6})',n['style'])[1]
def head(f,q): n=page(f).select_one(q);return n,gt(n.find(['h2','h3'])),gt(n.select_one('.head p,.g4-head p'))
def world(marks,pic='land',w=760,box=(100,95,775,330),r=11):
    """A world map with native numbered marks on it."""
    k=w/box[2];h=box[3]*k
    def dr(y): return [Im(PICS+pic+'.png',X0,y,w,h,'World map')]+[z for x,v,c,n in marks for z in ([R(X0+(x-box[0])*k-r,y+(v-box[1])*k-r,2*r,2*r,c,'place','ellipse','FFFFFF')]+([T(X0+(x-box[0])*k-r-4,y+(v-box[1])*k-r,2*r+8,2*r,n,10,'FFFFFF' if c!='FFAB40' else INK,'middle','center',600)] if n else []))]
    return dr,h
def site(k):
    if k in('risk-where','nrm-where'):
        f,q=('04-global-risk','#gr-where') if k[0]=='r' else ('06-nrm','#nrm-where');n,h,p=head(f,q)
        m=[(float(g.circle['cx']),float(g.circle['cy']),g.circle['fill'].strip('#'),gt(g.find('text'))) for g in n.select('g.nd')];dr,mh=world(m,w=690)
        L=[(gt(l.b),l.span.find(string=True).strip(),gt(l.small) if l.small else '',hubc(l)) for l in n.select('ol.nl li')]
        def d(y):
            r=dr(y+6);z=y-12;x=X0+716;w=W-716
            for a,t,s,c in L: 
                hh_=hh(t,w-16,10);r+=[T(x,z,28,24,a,10,wt=600),T(x+28,z,w-28,hh_,t,10)];z+=hh_-3
                if s: r.append(T(x+28,z,w-28,20,s,10,Q));z+=19
                z+=0 if s else 14
            hu=[];[hu.append((HUBNAME[c],c)) for *_,c in L if (HUBNAME[c],c) not in hu]
            for i,(a,c) in enumerate(hu): r.append(T(X0+(i%2)*340,y+mh+44+(i//2)*22,330,20,[['● ',{'c':c}],[a,{}]],10,Q))
            r.append(T(X0,y+mh+116,700,40,gt(n.select_one('.g4-after,.note') or n.find_all('p')[-1]),10,Q));return r
        return dict(title=h,sub=p,blocks=[dict(t='raw',h=490,draw=d)])
    if k=='food-where':
        n,h,p=head('05-food-security','#fs-where');sv=n.find('svg');m=[(float(c['cx']),float(c['cy']),c['fill'].strip('#'),'') for c in sv.find_all('circle')]
        dr,mh=world(m,w=760,r=7);kx=760/775
        num=[(float(g.find('rect')['x'])+float(g.find('rect').get('width',14))/2,float(g.find('rect')['y'])+float(g.find('rect').get('height',14))/2,gt(g.find('text'))) for g in sv.find_all('g') if g.find('rect')]
        L=[(gt(l.b),l.span.find(string=True).strip(),gt(l.small),gt(l.select_one('.stat'))) for l in n.select('ol.pll li')]
        def d(y):
            r=dr(y);z=y;x=X0+800
            for a,b_,c in num:
                q=re.match(r'\d',c)
                if q: X,Y=X0+(a-100)*kx,y+(b_-95)*kx;r+=[R(X-11,Y-11,22,22,NIGHT,'test place'),T(X-13,Y-11,26,22,q[0],10,'FFFFFF','middle','center',600)]
            for a,t,s,st in L: r+=[T(x,z,24,24,a,12,wt=600),T(x+28,z,320,48,[[t,{'b':1}],[', '+s,{'c':Q}]],11),T(x+28,z+(48 if tw(t+', '+s,11,600)>320 else 24),320,22,cellruns(st),10)];z+=86 if tw(t+', '+s,11,600)>320 else 62
            hs=[(gt(q),hubc(q)) for q in n.select('.hubl .hub-mark')]
            for i,(a,c) in enumerate(hs): r.append(T(X0+(i%2)*330,y+mh+16+(i//2)*24,320,20,[['● ',{'c':c}],[a,{}]],10,Q))
            r.append(T(X0,y+mh+92,760,22,gt(n.find_all('p')[-1]),10,Q));return r
        return dict(title=h,sub=p,blocks=[dict(t='raw',h=460,draw=d)])
    if k=='food-need':
        n,h,p=head('05-food-security','#fs-need');bl=[]
        for f in n.find_all('figure'): bl+=[dict(t='head',text=gt(f.figcaption)),dict(t='bars',rh=52,rows=[[gt(q.span),[[int(gt(q.b)),'C2551B' if q.select_one('.hot') else '7BB6DD','bar']],gt(q.b)] for q in f.select('.hb')])]
        return dict(title=h,sub=p,blocks=bl+[dict(t='note',lead='',text=gt(n.select_one('.g4-after')))])
    if k in('nrm-layers','nrm-rules'):
        n=page('06-nrm').select_one('#nrm-fit');la=k=='nrm-layers';L=n.select('.nf-layers li') if la else n.select('.nf-rules > div');c=len(L);g=40;w=(W-g*(c-1))/c;ih=w*.6 if la else w*110/240
        P_=[[gt(q) for q in l.find_all(['b','h5','h4','p','span','small']) if not q.find(['b','h5','p'])] for l in L];h1=max(hh(q[0],w,13,600) for q in P_)
        def d(y):
            r=[]
            for i,(l,q) in enumerate(zip(L,P_)):
                x=X0+i*(w+g);r+=[Im(PICS+f'{"layer" if la else "rule"}-{i+1}.png',x,y,w,ih,gt(l)),T(x,y+ih+20,w,h1,q[0],13,wt=600),T(x,y+ih+28+h1,w,140,' '.join(q[1:]),12)]
                if la and i<c-1: r.append(Ln(x+w+4,y+ih/2,g-8,0,STRONG,arrow=1))
            return r
        return dict(title='How one change on the land is read' if la else 'Three rules hold it together',sub=gt(n.select_one('.g4-head p')).split(' This is the design')[0]+' This is the design.' if la else 'They apply to every theme.',blocks=[dict(t='raw',h=ih+h1+180,draw=d)])
    M=page('platform-services') if k.startswith('mcp') else None
    if k=='mcp':
        n=M.select_one('#mcp-picture');C=n.select('.cols > .ic');cw=360;g=36
        def d(y):
            r=[];I=cw-28
            H1=max(24+hh(gt(c.select_one('.now b')),I,12,600)+hh(', '.join(gt(q) for q in c.select('.now li')),I,10)+30 for c in C)+12
            H2=max(24+hh(gt(c.select_one('.next b')),I,12,600)+hh('\n'.join(f'{a+1}. {gt(q)}' for a,q in enumerate(c.select('.next li'))),I,10) for c in C)+16
            for j,c in enumerate(C):
                x=X0+j*(cw+g);now=c.select_one('.now');nx=c.select_one('.next');li=c.select_one('.line');t1=gt(now.b);a1=hh(t1,I,12,600);t2=gt(nx.b);a2=hh(t2,I,12,600)
                r+=[T(x,y,cw,26,gt(c.h3),13,wt=500),R(x,y+30,cw,H1,BLUE,'in the MCP today'),T(x+14,y+36,I,20,'In the MCP today',10,'D8E8F2'),T(x+14,y+56,I,a1,t1,12,'FFFFFF',wt=600),T(x+14,y+58+a1,I,H1-a1-54,', '.join(gt(q) for q in now.select('li')),10,'FFFFFF'),T(x+14,y+30+H1-28,I,20,gt(now.p),10,'D8E8F2')]
                z=y+38+H1;r+=[R(x,z,cw,H2,'FDEFC8','first to be added'),T(x+14,z+6,I,20,gt(nx.h4),10,Q),T(x+14,z+26,I,a2,t2,12,wt=600),T(x+14,z+28+a2,I,H2-a2-32,'\n'.join(f'{a+1}. {gt(q)}' for a,q in enumerate(nx.select('li'))),10)]
                z+=H2+6;r+=[T(x,z,cw,36,[[gt(li.h4.strong)+' ',{'s':18,'c':BLUE}],['services waiting in line',{}]],11)]
                bs=[SQ_SV[q['class'][1] if len(q['class'])>1 else ''] for q in li.select('button.u')];per=20
                for a,q in enumerate(bs): r.append(R(x+(a%per)*18,z+40+(a//per)*18,14,14,q,'one service'))
            y=z+40+54-444+8
            z=y+444;x=X0
            for q in n.select('.ukey li'): t=gt(q);w=tw('■\u00a0'+t,10)+30;r.append(T(x,z,w,20,[['■\u00a0',{'c':SQ_NM[re.sub(r'^\d+ ','',t)]}],[t,{}]],10,Q));x+=w
            return r
        return dict(title=gt(n.h2),sub='',blocks=[dict(t='raw',h=505,draw=d)],notes=gt(n.select_one('.info-n')))
    if k=='mcp-where':
        n,h,p=head('platform-services','#mcp-holds');fg=n.select('.maps3 figure')
        def d(y):
            r=[]
            for i,f in enumerate(fg):
                c=f.figcaption;b=gt(c.b);places=', '.join(t.get_text() for t in f.find_all('title'));t=gt(c)[len(b):].strip();x=X0+i*396;r+=[Im(PICS+f'mcp-map-{i+1}.png',x,y,360,168,b),T(x,y+182,360,hh(b,360,12,600),b,12,wt=600),T(x,y+234,360,80,t,11),T(x,y+310,360,150,places+'.',10,Q)]
            return r
        return dict(title=h,sub=p,blocks=[dict(t='raw',h=440,draw=d)],notes=gt(n.select_one('p.note')))
    if k=='mcp-feeds':
        n=M.select_one('#mcp-holds');h=n.select('h3.mid')[1];return dict(title=gt(h),sub=gt(h.find_next('p')),blocks=[dict(t='bars',rh=44,rows=[[gt(l.span),[[int(gt(l.b)),STEEL,'feeds']],gt(l.b)] for l in n.select('.feeds li')]),dict(t='note',lead='',text=gt(n.select('p.note')[-1]))])
    if k=='mcp-steps':
        n,h,p=head('platform-services','#mcp-tools');it=[dict(head=gt(l.b),body=gt(l.span)+'\n'+l.code.get_text(),foot=gt(l.em),off='none' in l['class']) for l in n.select('.pipe li')]
        return dict(title=h,sub=p,blocks=[dict(t='flow',items=it[:4]),dict(t='flow',items=it[4:]),dict(t='note',lead='',text=gt(n.select('p.note')[-1]))])
    if k in('mcp-risk','mcp-food','mcp-nrm'):
        n=M.select_one('#'+k);rows=[]
        for q in n.select('table.adds tbody tr'):
            c=q.find_all(['th','td'],recursive=False);add=[]
            for l in c[2].select('li'): add+=[['■\u00a0',{'c':SQ_SV.get(l.i['class'][-1],LINE)}],[gt(l)+'   ',{}]]
            rows.append([gt(c[0]),gt(c[1]),R_uns(add) if add else gt(c[2])])
        return dict(title=gt(n.h2)+' on the MCP, now and next',sub=gt(n.select_one('.lead2')),blocks=[dict(t='table',head=['Topic','In the MCP today','What this platform adds'],rows=rows),dict(t='note',lead='What happens next',text=' '.join(gt(q) for q in n.select('.steps5 li'))),dict(t='note',lead=gt(n.select_one('.gaps h3')),text='\n'.join(gt(q) for q in n.select('.gaps li'))),dict(t='note',lead=gt(n.select('.pfh h3')[1]),text=', '.join(gt(q).lower() for q in n.select('.pfh .ukey li')))])
    if k=='hub-map':
        n,h,p=head('09-services','#services-map');L=[(gt(l.select_one('.hub-mark')),gt(l.b),hubc(l.select_one('.hub-mark'))) for l in n.select('.hubl li')]
        def d(y):
            r=[Im(PICS+'hub-map.png',X0,y,790,368.7,h)]
            for i,(a,b_,c) in enumerate(L): z=y+i*58;r+=[T(X0+830,z,250,48,[['● ',{'c':c}],[a,{}]],11,va='middle',wt=600),T(X0+1090,z,62,48,b_,18,BLUE,'middle','right',500),Ln(X0+830,z+53,322,0)]
            return r+[T(X0,y+386,790,48,gt(n.find_all('p')[-1]),10,Q)]
        return dict(title=h,sub=p,blocks=[dict(t='raw',h=430,draw=d)])
    if k in('hub-status','repositories'):
        n,h,p=head(*(('09-services','#services-bars') if k[0]=='h' else ('02-gateway','#gateway-triage')));bl=[];K=[(re.sub(r'^\d+ ','',gt(l)),CC[l.i['class'][0]]) for l in n.select('.ck')[0].select('li')]
        seg=lambda c:[[int(gt(s)),CC[s['class'][0]],s['title']] for s in c.select('span')]
        rows=[]
        for l in n.select('.cbl > li'): m=l.span.select_one('.hub-mark');rows.append([gt(m) if m else l.span.find(string=True).strip(),seg(l.select_one('.cb')),gt(l.span.find('b',recursive=False))]+([hubc(m)] if m else []))
        if k[0]=='r': c=n.select_one('.cbig .cb');bl=[dict(t='bars',rh=54,rows=[['All seven',seg(c),str(sum(v for v,*_ in seg(c)))]]),dict(t='head',text='By GitHub organization')]
        return dict(title=h,sub=p,blocks=bl+[dict(t='bars',rh=42 if k[0]=='r' else 56,rows=rows,key=K)])
    if k=='nasa-gaps':
        n,h,p=head('10-nasa','#nasa-map');bl=[]
        for t in n.select('table'): bl.append(dict(t='table',tight=1,head=[gt(q) for q in t.select('thead th')],rows=[[gt(r.th)]+['●' if d.i else '' for d in r.find_all('td')] for r in t.select('tbody tr')]))
        return dict(title=h,sub=p.replace('Left, the clock','First, the clock').replace('Right, the platform','Then, the platform').replace(' further down',' on the slides before'),blocks=bl)
    if k=='built-today':
        n,h,p=head('01-architecture','#architecture-now');return dict(title=h,sub=p,blocks=[dict(t='table',head=['Part','Today'],rows=[[gt(l.b),gt(l.span)] for l in n.select('.lad li')]),dict(t='note',lead='',text='Status on December 21, 2026.')])
    if k in('decisions-1','decisions-2'):
        n,h,p=head('roadmap','#decisions-board');L=[(gt(l.b),gt(l.span),gt(l.small),CC.get(l['class'][0],PUR)) for l in n.select('.dq li')];L=L[:12] if k[-1]=='1' else L[12:];cw=279;ch=144
        def d(y):
            r=[]
            for i,(a,t,s,c) in enumerate(L):
                x=X0+(i%4)*291;z=y+(i//4)*(ch+12);f=INK if c==YEL else 'FFFFFF';cw=570 if i==len(L)-1 and i%4<3 else 279;r+=[R(x,z,cw,ch,c,'decision '+a),T(x+14,z+8,60,30,a,16,f,wt=500),T(x+70,z+12,cw-84,22,s,10,f,al='right'),T(x+14,z+42,cw-28,ch-46,t,11 if hh(t,cw-28,11)<ch-46 else 10,f)]
            return r
        return dict(title=h+(', 1 to 12' if k[-1]=='1' else ', 13 to 23'),sub=p,blocks=[dict(t='raw',h=460,draw=d)])
    if k=='risk-who':
        n,h,p=head('04-global-risk','#gr-counted');c=n.select('.g4-uc')
        return dict(title='Who and what is at risk',sub=h+'. '+p,blocks=[dict(t='table',head=['']+[gt(q) for q in c[0].select('dt')],rows=[[gt(u.h4)]+[gt(q) for q in u.select('dd')] for u in c])])
    if k=='risk-covered':
        n,h,p=head('04-global-risk','#gr-covered');d=json.load(open(ROOT+'data/risk-coverage.json',encoding='utf-8'));w={'yes':'Counted','part':'In part','no':'Not yet'}
        return dict(title=h,sub=p,blocks=[dict(t='matrix',tight=1,head=['Hazard','People','Vulnerable groups','Infrastructure','Environment'],rows=[[r['name']]+[dict(t='cell',s=w[r[q][0]],text='') for q in('people','vulnerable','infrastructure','environment')] for r in d['hazards']]),dict(t='note',lead='',text='"In part" means only some of it, or kept apart from the total. Checked on '+d['as_of']+'. The methods pages say what each hazard counts.')])
    if k=='risk-steps':
        n,h,p=head('04-global-risk','#gr-at-risk-plan');it=[]
        for i,l in enumerate(n.select('ol li')): b=gt(l.b);it.append(dict(n=str(i+1),head=b,body=gt(l)[len(b):].strip()))
        return dict(title=h,sub=p,blocks=[dict(t='steps',items=it)])
    if k in('risk-lifelines','risk-power','nrm-actions'):
        n,h,p=head(*(('04-global-risk','#gr-lifelines') if k[0]=='r' else ('06-nrm','#nrm-actions')));C=n.select('.ll-3 > div');C=C[:2] if k=='risk-lifelines' else C[-1:];one=len(C)==1;pw=k=='risk-power';g=40;cw=(W-g*(len(C)-1))/len(C);rh=44 if k[0]=='r' else 48;nr=len(C[0].select('.gx-row'))
        pc=lambda q,a:float(re.search(a+r':([\d.]+)%',q['style'])[1])/100
        def d(y):
            r=[]
            for i,c in enumerate(C):
                x=X0+i*(cw+g);lw=228 if not one else 480;vw=82 if not one else 180;tx=x+lw+8;tw_=cw-lw-vw-16;z=y+(0 if one else 98)
                if not one: r+=[T(x,y,cw,24,gt(c.h4),13,wt=500),T(x,y+26,cw,70,gt(c.p),10,Q)]
                ax=c.select('.gx-axis i');sc=[pc(q,'left') for q in ax]
                if k[0]=='r': r.append(R(tx+tw_*sc[1],z+22,tw_*(sc[3]-sc[1]),rh*len(c.select('.gx-row')),'EBF1F6','within a factor of three'))
                for a,q in enumerate(ax):
                    if 1: r.append(T(tx+tw_*sc[a]-45,z,90,20,gt(q),10,Q,al='center'))
                if k[0]=='r': r.append(T(x+cw-vw,z,vw,20,'Million $',10,Q,al='right'))
                z+=24;r.append(Ln(tx+tw_*.5,z-2,0,rh*len(c.select('.gx-row')),STRONG))
                for q in c.select('.gx-row'):
                    b=gt(q.b);l=gt(q.select_one('.gx-lab'))[len(b):].strip();l=l if one else l.replace(', 37 of 163 schools on the map','').replace(', recorded as',', record');e,o=q.select_one('.gx-range'),q.select_one('.gx-dot');m=z+rh/2-3
                    r+=[T(x,z,lw,rh-4,[[b+'\n',{'b':1}],[l,{'c':Q}]],10,va='middle')]
                    if e: r.append(R(tx+tw_*pc(e,'left'),m-2,tw_*pc(e,'width'),5,STEEL,'range'))
                    v=q.select_one('.gx-val');r+=[R(tx+tw_*pc(o,'left')-6,m-6,12,12,BLUE,gt(v.b),'ellipse'),T(x+cw-vw,z,vw,rh-4,[[gt(v.b)+'\n',{'b':1}],[gt(v.span).replace(' against ',' / ') if k[0]=='r' else gt(v.span),{'c':Q}]],10,va='middle',al='right'),Ln(x,z+rh-2,cw,0)];z+=rh
            return r
        if pw:
            K=n.select('.g4-also')[1];b=[[gt(q) for q in r.find_all(['th','td'])] for r in n.select('table')[1].find_all('tr')]
            return dict(title='Power, replayed on four of them, and what an average year costs',sub=gt(C[0].p)+' Dot, line, band and numbers as on the slide before. Below, million dollars, middle (low to high): '+(lambda q:q[:1].lower()+q[1:])(gt(K.find_next('table').find_next('p')).replace(' See the method, every test and the limits','')),blocks=[dict(t='raw',h=24+rh*nr,draw=d,gap=10),dict(t='table',tight=1,head=['Damage in an average year']+b[0][1:],rows=b[1:])])
        if one: bl=[dict(t='note',lead='',text=gt(C[0].p))]
        else:
            bl=[]
            for a,b in (('falls inside our range','falls inside our range (the line)'),('our middle result is within a factor of three.','our middle result (the dot) is within a factor of three (the pale band).')): assert a in p;p=p.replace(a,b)
        if not one: p=p.replace('of 18 comparisons the recorded','of 18 the recorded').replace('so these results show the size of a problem and not a budget','so they show the size of a problem, not a budget')
        return dict(title=h if not one else 'Did it work? The check, asked about real actions',sub=p,blocks=[dict(t='raw',h=(122 if not one else 24)+rh*nr,draw=d,gap=10)]+bl,notes='')
    if k=='risk-kinds':
        n=page('04-global-risk').select_one('#gr-lifelines');K=n.select('.g4-also');TT=n.select('table');cells=lambda t:[[gt(q) for q in r.find_all(['th','td'])] for r in t.find_all('tr')];a,b=cells(TT[0]),cells(TT[1])
        return dict(title=gt(K[0]),sub=gt(K[0].find_next('p')),blocks=[dict(t='table',tight=1,head=a[0],rows=[q[:2]+[re.sub(r' (\d+%)$',r' (\1)',v) for v in q[2:]] for q in a[1:]]),dict(t='note',lead='How to read it',text=gt(TT[0].find_next('p')).replace(', and the shading shows the share',''))])
    if k in('nrm-verdicts','nrm-verdicts-all'):
        n,h,p=head('06-nrm','#nrm-verdicts');D=n.select('.sv-g > div');col={'p':LGREEN,'tc':YEL,'f':RED,'n':PALE}
        if k=='nrm-verdicts':
            def d(y):
                r=[];x=X0;tot=sum(int(gt(q.dt.b)) for q in D)
                for q in D: v=int(gt(q.dt.b));w=(W-4*(len(D)-1))*v/tot;c=col[q['class'][0]];f=INK if c in(YEL,PALE) else 'FFFFFF';r+=[R(x,y,w,54,c,gt(q.dt)),T(x+10,y,w-14,54,str(v),18,f,'middle',wt=500)];x+=w+4
                cw=(W-4*24)/5;z=y+76
                for i,q in enumerate(D): X=X0+i*(cw+24);v=gt(q.dt);r+=[R(X,z,cw,4,col[q['class'][0]],v),T(X,z+12,cw,44,v,12,wt=600),T(X,z+64,cw,240,'\n'.join(gt(a) for a in q.select('dd a')),11)]
                return r
            return dict(title=h,sub=p,blocks=[dict(t='raw',h=362,draw=d),dict(t='note',lead='A pass holds only in the places it names',text='Not every pass gives an amount.')],notes=gt(n.select_one('dl').find_next_sibling('p')))
        t=n.select_one('details table');w={'p':'Passed in the places named'}
        return dict(title='All 28: what was tested, where, and what to measure on site',sub='The best model of each service. A pass holds only in the places it names.',blocks=[dict(t='table',head=[gt(q) for q in t.select('thead th')],rows=[[gt(q) for q in r.find_all('td')] for r in t.select('tbody tr')])])
    if k=='nrm-places':
        n=page('06-nrm').select_one('#nrm-actions');a,b=n.select('.g4-two > div');c=[[gt(q) for q in r.find_all(['th','td'])] for r in a.find_all('tr')]
        return dict(title=gt(a.h4),sub=gt(a.p),blocks=[dict(t='table',head=c[0],rows=c[1:]),dict(t='note',lead='So plan on 40 places, and never read one alone',text=gt(a.find_all('p')[-1]).split('never read one alone. ')[1])]+[dict(t='note',lead=gt(l.strong),text=gt(l)[len(gt(l.strong)):].strip()) for l in b.select('li')])
    raise SystemExit('no slide called '+k)
class R_uns(str):
    """Table text that keeps its colored squares."""
    def __new__(c,runs): o=str.__new__(c,''.join(t for t,_ in runs));o.runs=runs;return o
HUBNAME={'2380B0':'Mesoamerica and the Caribbean','91AF3D':'Tropical South America','FFAB40':'West Africa','E2725B':'Eastern and Southern Africa','8E7CC3':'South Asia','26A69A':'East Asia and the Pacific'}
SQ_SV={'failed':RED,'passed':LGREEN,'test':PUR,'runs':YEL,'tool':'9DC3DD','each':'9DC3DD','':'9DC3DD','u':'9DC3DD'}
SQ_NM={'Failed its test':RED,'Passes in part':LGREEN,'In testing':PUR,'Built, not tested':YEL,'Tested each time':'9DC3DD'}
_cr=cellruns
def cellruns(v): return v.runs if isinstance(v,R_uns) else _cr(v)
