"""The slides. Reads source/slides.json and the charts on the built pages, lays everything out at 10 x 5.625 inches with
text of 10 points or more, and writes the slide plan that slides.js turns into SERVIR-Engineering-Plan.pptx.

    python site-builder/build.py && python site-builder/slides.py && node site-builder/slides.js

Units are 1/128 inch, so a slide is 1280 by 720."""
import json,re,os,io,functools
from bs4 import BeautifulSoup as B
from fontTools.ttLib import TTFont
from PIL import Image,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)+'/';PICS=HERE+'/pictures/';SRC=ROOT+'source/slides/'
INK,Q,LINE,STRONG,BLUE,PAPER,NIGHT='111A23','58636E','C6D2DD','7C8A97','1B6A94','EBF1F6','05080D'
X0,W,BOT=64,1152,646
GREEN,LGREEN,YEL,RED,PUR,STEEL,NAVY,PALE='2F5E12','4B7A1C','E9A93A','B5312B','7B5EB8','3F78AE','1D4F7C','9DB0C2'
SQ={'Live':GREEN,'Counted':LGREEN,'Passes in part':LGREEN,'Operational':LGREEN,'Resolved':LGREEN,'Built, reuse':LGREEN,'Mapped':LGREEN,'Works today':LGREEN,'In testing':PUR,'Active':STEEL,'Adopt a partner':STEEL,'Partner has it':STEEL,'SERVIR tool exists':NAVY,'Existing tool':NAVY,'SERVIR tool':NAVY,'Partner tool':STEEL,'Used by the models':NAVY,'Built, not tested':YEL,'New build work':YEL,'Partly built':YEL,'Mapped in part':YEL,'In development':YEL,'Waiting for data':PALE,'Design only':PALE,'Proposed':PALE,'Failed its test':RED,'Gap, flag it':RED,'No longer active':RED,'Retired':RED,'Open':RED,'Not built yet':LINE,'Not built':LINE,'Not planned':LINE,'Yes':LGREEN,'In part':YEL,'Not yet':LINE,'n/a':PAPER,'Not mapped yet':LINE,'Out of scope':LINE,'Different question':LINE,'Does not apply':LINE,'Status unclear':LINE}
PLAINW={'Open','Active','Yes','In part','Not yet','n/a'}
F={}
def font(w,s):
    if (w,s) not in F:
        f=TTFont(ROOT+f'assets/site/pjs-{w}.woff2');f.flavor=None;b=io.BytesIO();f.save(b);b.seek(0);F[w,s]=ImageFont.truetype(b,round(s*17.78))
    return F[w,s]
@functools.lru_cache(None)
def tw(t,s,w=400): return font(w,s).getlength(t)/10*1.02
LH=lambda s:s*1.778*1.27
@functools.lru_cache(None)
def lines(t,width,s,w=400):
    n=0
    for p in str(t).split('\n'):
        x=0;k=1
        for q in re.findall(r'[^ \n]+ *',p):
            a=tw(q.rstrip(),s,w)
            if x and x+a>width: k+=1;x=0
            x+=tw(q,s,w)
            if a>width: k+=int(a//width)
        n+=k
    return n
hh=lambda t,width,s,w=400:lines(t,width,s,w)*LH(s)
def T(x,y,w,h,runs,s=11,c=INK,va='top',al='left',wt=400): return dict(k='text',x=x,y=y,w=w,h=h,runs=[[runs,{}]] if isinstance(runs,str) else runs,s=s,c=c,va=va,al=al,wt=wt)
R=lambda x,y,w,h,c,n='mark',shape='rect',line=None:dict(k='rect',x=x,y=y,w=w,h=h,c=c,n=n,shape=shape,line=line)
Ln=lambda x,y,w,h,c=LINE,**o:dict(k='line',x=x,y=y,w=w,h=h,c=c,**o)
Im=lambda p,x,y,w,h,alt:dict(k='img',p=p,x=x,y=y,w=w,h=h,alt=alt)
def fit(p,w,h): i=Image.open(p);r=min(w/i.width,h/i.height);return i.width*r,i.height*r
class U:
    note=False
    """One piece that stays whole. draw(y) gives its items."""
    def __init__(s,h,draw,gap=20,glue=False,tab=None): s.h,s.draw,s.gap,s.glue,s.tab=h,draw,gap,glue,tab
# ---- blocks
def b_note(b):
    l,t=b.get('lead','').strip(),b.get('text','').strip();t=t[:1].upper()+t[1:]
    if l and t: w1,w2=280,W-312;h=max(hh(l,w1,11,600),hh(t,w2,11));dr=lambda y:[Ln(X0,y,W,0),T(X0,y+10,w1,h,l,wt=600),T(X0+312,y+10,w2,h,t)]
    else: h=hh(l+t,W,11,600 if l else 400);dr=lambda y:[Ln(X0,y,W,0),T(X0,y+10,W,h,l or t,wt=600 if l else 400)]
    u=U(h+14,dr,16);u.note=True;return [u]
def b_head(b): return [U(26,lambda y:[T(X0,y,W,26,b['text'],13,wt=500)],22,True)]
def cellruns(v):
    if isinstance(v,dict): 
        r=[]
        if v['s']: r+=[['■\u00a0',{'c':SQ[v['s']]}]]
        return r+([[v['text']+'\n',{}],[v['s'],{'c':Q,'s':10}]] if v['text'] else [[v['s'],{}]])
    if v in SQ and v not in PLAINW: return [['■\u00a0',{'c':SQ[v]}],[v,{}]]
    return [[str(v),{}]]
plain=lambda v:('■\u00a0'+(v['text']+'\n'+v['s'] if v['text'] else v['s'])) if isinstance(v,dict) else (('■\u00a0'+v) if v in SQ and v not in PLAINW else str(v))
def widths(head,rows,total,s):
    n=len(head);PAD=20;mn=[];pr=[]
    for i in range(n):
        c=[plain(r[i]) for r in rows]
        mn.append(max([max([tw(q,s,600 if i==0 else 400) for q in ([t] if t[:1]=='■' and '\n' not in t and len(t)<24 else re.split(r'[ \n]+',t))] or [0]) for t in c]+[tw(q,10) for q in head[i].split()] )+PAD+4)
        full=[max(tw(l,s,600 if i==0 else 400) for l in t.split('\n')) for t in c]+[tw(head[i],10)]
        pr.append(max(mn[-1],min(max(full)+PAD+4,900)))
    mn[0]=max(mn[0],min(pr[0],total*.135))
    for i in range(n):
        if len(head[i])<15: mn[i]=max(mn[i],min(tw(head[i],10)+PAD+4,110))
        pr[i]=max(pr[i],mn[i])
    if sum(pr)<=total: 
        ex=total-sum(pr);last=sum(pr[1:]) or 1
        return [pr[0]]+[p+ex*p/last for p in pr[1:]]
    # shrink the widest columns until the table fits, giving the most text the most room
    w=mn[:];
    def cost(i,x): return sum(lines(plain(r[i]),x-PAD,s,600 if i==0 else 400) for r in rows)
    def tot(ws): return sum(max(lines(plain(r[i]),ws[i]-PAD,s,600 if i==0 else 400) for i in range(n)) for r in rows)
    left=total-sum(w)
    if left<0: return [x*total/sum(w) for x in w]
    step=max(left/24,8)
    while left>1:
        d=min(step,left);best=min(range(n),key=lambda i:(tot([x+(d if j==i else 0) for j,x in enumerate(w)]),-(pr[i]-w[i])));w[best]+=d;left-=d
    return w
def b_table(b,s=11):
    head,rows=b['head'],b['rows'];cw=widths(head,rows,W,s);hs=max(lines(h,w-20,10) for h,w in zip(head,cw))*LH(10)+12
    tab=dict(head=head,cw=cw,hh=hs,s=s,id=id(b));out=[];pad=8 if b.get('tight') else 12
    for r in rows: out.append(U(max(lines(plain(v),w-20,s,600 if i==0 else 400) for i,(v,w) in enumerate(zip(r,cw)))*LH(s)+pad,r,0,tab=tab))
    out[0].gap=20
    return out
def b_matrix(b): return b_table(b)
def b_steps(b):
    o=[];num=max(tw(i['n'],20,500) for i in b['items'])+24
    for it in b['items']:
        w1=300;w2=W-num-w1-32
        if it['body']: h=max(hh(it['head'],w1,12,600),hh(it['body'],w2,11),36)
        else: w1=W-num;h=max(hh(it['head'],w1,12,600),36)
        def dr(y,it=it,h=h,w1=w1,w2=w2): return [Ln(X0,y,W,0),T(X0,y+8,num,40,it['n'],20,BLUE,wt=500),T(X0+num,y+12,w1,h,it['head'],12,wt=600)]+([T(X0+num+w1+32,y+13,w2,h,it['body'])] if it['body'] else [])
        o.append(U(h+26,dr,0))
    for u in o: u.step=id(b)
    o[0].gap=16;return o
def b_cards(b):
    n=b['cols'];g=40;cw=(W-g*(n-1))/n;o=[];it=b['items']
    def parts(c):
        p=[]
        for x in c:
            t=x['text'];s=12 if x['b'] else 11 if x['sz']>8 or ': ' in t or len(t)>60 else 10
            runs=[]
            for i,l in enumerate(t.split('\n')):
                m=re.match(r'(User|Decision): ',l);nl='\n' if i<len(t.split('\n'))-1 else ''
                runs+=[[m[0],{'c':Q}],[l[m.end():]+nl,{}]] if m else [[l+nl,{}]]
            p.append((t,runs,s,600 if x['b'] else 400,Q if s==10 else INK))
        return p
    for i in range(0,len(it),n):
        P=[parts(c) for c in it[i:i+n]];h=max(sum(hh(t,cw,s,w)+5 for t,_,s,w,_ in p) for p in P)
        def dr(y,P=P,h=h):
            r=[]
            for j,p in enumerate(P):
                x=X0+j*(cw+g);r.append(Ln(x,y,cw,0));z=y+12
                for t,runs,s,w,c in p: q=hh(t,cw,s,w);r.append(T(x,z,cw,q,runs,s,c,wt=w));z+=q+5
            return r
        o.append(U(h+20,dr,16))
    return o
def b_stats(b):
    it=b['items'];n=len(it);g=24;cw=(W-g*(n-1))/n
    P=[(i['n'],*(i['text'].split(': ',1)+[''])[:2]) for i in it];sq=lambda t:hh('■■'+t,cw,11,600) if n>=5 else hh(t,cw,11,600);h=max(sq(a)+hh(c,cw,10) for _,a,c in P)
    share=n>=5;tot=sum(int(p[0]) for p in P[1:] if p[0].isdigit()) if share else 0
    first=share and P[0][0].isdigit() and abs(int(P[0][0])-tot)<=3
    V=P[1:] if first else P;S=sum(int(p[0]) for p in V) if share else 0
    def col(a,i): return SQ.get(a) or [LGREEN,STEEL,YEL,PUR,LINE,PALE,RED][i%7]
    def dr(y):
        r=[]
        for j,(a,t,c) in enumerate(P):
            x=X0+j*(cw+g);k=j-first
            mark=[['■\u00a0',{'c':col(t,k)}]] if share and k>=0 else []
            r+=[T(x,y,cw,48,a,28,BLUE,wt=500),T(x,y+52,cw,hh(t,cw,11,600),mark+[[t,{}]],11,wt=600)]
            if c: r.append(T(x,y+52+(sq(t) if k>=0 else hh(t,cw,11,600)),cw,hh(c,cw,10),c[0].upper()+c[1:],10,Q))
        if share:
            x=X0;yy=y+h+68
            for k,(a,t,c) in enumerate(V): w=W*int(a)/S;r.append(R(x,yy,max(w-2,1),26,col(t,k),'share of '+t.strip()));x+=w
        return r
    return [U(h+(100 if share else 60),dr,8)]
def b_flow(b):
    it=b['items'];n=len(it);g=20;cw=(W-g*(n-1))/n;hb=max(hh(i['head'],cw-44,12,600) for i in it)+20;hb0=max([LH(10) if i.get('kick') else 0 for i in it])
    h=hb+hb0+12+max(hh(i['body'],cw-10,11)+(LH(10)*(1 if i.get('foot') else 0)) for i in it)+(30 if any('foot' in i for i in it) else 0)
    def dr(y):
        r=[]
        for j,i in enumerate(it):
            x=X0+j*(cw+g);on=not i.get('off')
            r+=[R(x,y,cw+14 if j<n-1 else cw,hb+hb0,BLUE if on else LINE,'step','homePlate')]
            if i.get('kick'): r.append(T(x+14,y+8,cw-30,LH(10),i['kick'],10,'FFFFFF' if on else INK))
            r+=[T(x+14,y+8+hb0,cw-44,hb-12,i['head'],12,'FFFFFF' if on else INK,wt=600),T(x,y+hb+hb0+12,cw-10,h-hb-hb0-12,i['body'])]
            if i.get('foot'): r.append(T(x,y+h-LH(10)-2,cw,LH(10),[['■\u00a0',{'c':SQ[i['foot']]}],[i['foot'],{}]],10,Q))
        return r
    return [U(h,dr,22)]
def b_pairs(b): return sum([b_note(dict(lead=a,text=t)) for a,t in b['items']],[])
def b_layers(b):
    it=b['items'];bh=66
    def dr(y):
        r=[T(X0,y,W,24,b['around'],11,BLUE,wt=500)];y+=34
        for j,(a,t) in enumerate(it):
            f=[PAPER,BLUE,PAPER,PAPER,'D9E6C8'][j];r+=[R(X0,y,W,bh-14,f,'layer'),T(X0+20,y,360,bh-14,a,12,'FFFFFF' if j==1 else INK,'middle',wt=600),T(X0+390,y,W-410,bh-14,t,11,'FFFFFF' if j==1 else INK,'middle')]
            if j<len(it)-1: r.append(Ln(X0+W/2,y+bh-14,0,14,STRONG,arrow=1))
            y+=bh
        return r
    return [U(34+bh*len(it)-14,dr,8)]
def b_lanes(b):
    n=len(b['cols']);g=40;cw=(W-g*(n-1))/n;ih=lambda i:LH(10)+hh(i['head'],cw,12,600)+hh(i['body'],cw,11)+4;h=44+max(sum(ih(i)+9 for i in c['items']) for c in b['cols'])
    def dr(y):
        r=[]
        for j,c in enumerate(b['cols']):
            x=X0+j*(cw+g);r+=[R(x,y,cw+(26 if j<n-1 else 0),34,BLUE,'stage','homePlate'),T(x+12,y,cw-40,34,c['head'],12,'FFFFFF','middle',wt=600)];z=y+48
            for i in c['items']:
                a=hh(i['head'],cw,12,600);r+=[T(x,z,cw,LH(10),[['■\u00a0',{'c':SQ[i['s']]}],[i['s'],{}]],10,Q),T(x,z+LH(10)+2,cw,a,i['head'],12,wt=600),T(x,z+LH(10)+a+4,cw,hh(i['body'],cw,11),i['body'])];z+=ih(i);r.append(Ln(x,z,cw,0));z+=9
        return r
    return [U(h,dr,8)]
def b_pct(b):
    def dr(y):
        r=[]
        for i,q in enumerate(b['items']):
            m=re.match(r'(\d+)%',q['text']);v=int(m[1]);x=X0+i*596;r+=[T(x,y,556,24,q['head'],11,wt=600),R(x,y+30,280*v/100,22,BLUE,'pass share'),R(x+280*v/100,y+30,280*(100-v)/100,22,LINE,'rest'),T(x+292,y+28,264,24,q['text'],11,va='middle')]
        return r
    return [U(58,dr,16)]
def b_fork(b):
    w1=300;w2=W-w1-60;hs=[max(hh(t,w2-230,11),26)+18 for _,t in b['items']];h=sum(hs)+10
    def dr(y):
        r=[R(X0,y,w1,h,BLUE,'one pipeline'),T(X0+18,y,w1-36,h,b['root'],12,'FFFFFF','middle',wt=600)];z=y
        for (a,t),q in zip(b['items'],hs): r+=[Ln(X0+w1,z+q/2,44,0,STRONG,arrow=1),R(X0+w1+50,z,w2+10,q,PAPER,'read'),T(X0+w1+66,z,196,q,a,11,va='middle',wt=600),T(X0+w1+270,z,w2-230,q,t,11,va='middle')];z+=q+10
        return r
    return [U(h,dr,8)]
def b_shares(b):
    o=[];nw=max(tw(q[0],11,600) for q in b['rows'])+24;cx=[X0,X0+nw,X0+850,X0+950,X0+1050];bw=850-nw-40;col=[BLUE,'D0632A','B9C2CA']
    def hd(y): return [T(cx[0],y,240,22,b['head'][0],10,Q),T(cx[1],y,bw,22,b['head'][1].split(',')[0],10,Q)]+[T(cx[2+i],y,96,22,[['■\u00a0',{'c':col[i]}],[b['head'][2+i],{}]],10,Q) for i in range(3)]+[Ln(X0,y+26,W,0,STRONG)]
    tab=dict(custom=hd,hh=30,id=id(b))
    for r in b['rows']:
        def dr(y,r=r):
            t=sum(r[1:]);x=cx[1];q=[T(cx[0],y,nw,28,r[0],11,va='middle',wt=600)]
            for i,v in enumerate(r[1:]):
                w=bw*v/t
                if v: q.append(R(x,y+6,max(w-1,1),16,col[i],b['keys'][i]))
                x+=w;q.append(T(cx[2+i]+18,y,70,28,str(v),11,va='middle'))
            return q+[Ln(X0,y+30,W,0)]
        o.append(U(31,dr,0,tab=tab))
    return o
def b_bars(b):
    """Rows of bars: [label, [[value,color,name],...], end text]. One bar can hold several parts."""
    mx=max(sum(v for v,*_ in r[1]) for r in b['rows']);lw=max(tw(r[0],11,600) for r in b['rows'])+30;bw=W-lw-90;o=[];rh=b.get('rh',40)
    for r in b['rows']:
        def dr(y,r=r):
            x=X0+lw;q=[T(X0,y,lw-10,rh,[['● ',{'c':r[3]}],[r[0],{}]] if len(r)>3 else r[0],11,va='middle',wt=600)]
            for v,c,n in r[1]:
                w=bw*v/mx;q.append(R(x,y+5,max(w-2,1),rh-10,c,n))
                if w>30 and len(r[1])>1: q.append(T(x,y+5,w-2,rh-10,str(v),10,INK if c in(YEL,LINE,PALE) else 'FFFFFF','middle','center'))
                x+=w
            return q+[T(x+8,y,86,rh,str(r[2]),12,va='middle',wt=600)]
        o.append(U(rh,dr,0))
    if b.get('key'):
        def k(y):
            x=X0;q=[]
            for n,c in b['key']: q.append(T(x,y,tw('■\u00a0'+n,10)+14,20,[['■\u00a0',{'c':c}],[n,{}]],10,Q));x+=tw('■\u00a0'+n,10)+28
            return q
        o.append(U(22,k,16))
    o[0].gap=12;return o
def b_gallery(b):
    n=b['per'];o=[];it=b['items'];P=lambda i:i['p'] if 'p' in i else SRC+i['img']
    if n==5: return b_gallery(dict(b,per=2,items=it[:2],h=b.get('h') or 400))+b_gallery(dict(b,per=3,items=it[2:],h=b.get('h') or 380))
    if n==3: cols,rows,side=3,1,False
    elif n==6: cols,rows,side=3,2,True
    else: cols,rows,side=2,1,False
    if n==4 and len(it)==4 and b.get('h'): side=False
    g=32;cw=(W-g*(cols-1))/cols
    for a in range(0,len(it),cols):
        q=it[a:a+cols]
        if side:
            iw=300 if cols==2 else 196;H=max(225 if cols==2 else 170,*[hh(i['head'],cw-iw-14,11,600)+hh(i['cap'],cw-iw-14,10)+24 for i in q])
            def dr(y,q=q,iw=iw,H=H):
                r=[]
                for j,i in enumerate(q):
                    x=X0+j*(cw+g);w,h=fit(P(i),iw,H-16);tw_=cw-w-14;a=hh(i['head'],tw_,11,600);r+=[Im(P(i),x,y,w,h,i['alt'] or i['head']),T(x+w+14,y,tw_,a,i['head'],11,wt=600)]
                    if i['cap']: r.append(T(x+w+14,y+a+4,tw_,hh(i['cap'],tw_,10),i['cap'],10,Q))
                return r
            o.append(U(H,dr,14))
        else:
            cp=max(hh(i['head']+i['cap'],cw,11) for i in q)+8;mh=b.get('h') or 440-cp;sz=[fit(P(i),cw,mh) for i in q];h=max(z[1] for z in sz)
            def dr(y,q=q,sz=sz,h=h,cp=cp):
                r=[]
                for j,(i,(w,z)) in enumerate(zip(q,sz)): x=X0+j*(cw+g);r+=[Im(P(i),x,y,w,z,i['alt'] or i['head'] or i['cap']),T(x,y+h+10,cw,cp,[[i['head'],{'b':1}],['\n'*bool(i['head'] and i['cap'])+i['cap'],{}]])]
                return r
            o.append(U(h+cp+10,dr,14))
    return o
def b_key(b):
    def k(y):
        x=X0;q=[]
        for n,c in b['items']: q.append(T(x,y,tw('■ '+n,10)+14,20,[['■\u00a0',{'c':c}],[n,{}]],10,Q));x+=tw('■ '+n,10)+20
        return q
    return [U(22,k,8)]
def b_raw(b): return [U(b['h'],b['draw'],b.get('gap',8))]
# ---- pages
def pages(us,avail):
    """Fewest slides first, then the most even fill. A heading stays with what follows it."""
    n=len(us)
    def hgt(i,j):
        h=0;t=None
        for k in range(i,j):
            u=us[k]
            if u.tab and u.tab['id']!=t: h+=u.tab['hh']
            t=u.tab['id'] if u.tab else None
            h+=u.h+(u.gap if k>i else 0)
        return h
    same=lambda a,b:0<=a and b<n and us[a].tab and us[b].tab and us[a].tab['id']==us[b].tab['id']
    lone=lambda i,j:(1 if same(j-1,j) and not(j-2>=i and same(j-2,j-1)) else 0)+(1 if same(i-1,i) and not(i+1<j and same(i,i+1)) else 0)
    st=lambda k:getattr(us[k],'step',None) if 0<=k<n else None
    lone_=lambda i,j:lone(i,j)+(1 if st(i) and st(i)==st(i-1) and st(i)!=st(i+1) else 0)+(1 if st(j-1) and st(j-1)==st(j) and st(j-1)!=st(j-2) else 0)
    INF=(9e9,9e18);best=[INF]*(n+1);best[n]=(0,0);nx=[n]*(n+1)
    for i in range(n-1,-1,-1):
        for j in range(i+1,n+1):
            h=hgt(i,j)
            if h>avail and j>i+1: break
            if j<n and us[j-1].glue: continue
            if best[j]==INF: continue
            c=(best[j][0]+1,best[j][1]+(avail-h)**2+(9e6 if h>avail else 0)+lone_(i,j)*3e5)
            if c<best[i]: best[i]=c;nx[i]=j
    o=[];i=0
    while i<n: o.append((us[i:nx[i]],hgt(i,nx[i])));i=nx[i]
    return o
def render(us,top):
    y=top;out=[];i=0
    while i<len(us):
        u=us[i]
        if i: y+=u.gap
        if u.tab and 'custom' in u.tab:
            out+=u.tab['custom'](y);y+=u.tab['hh'];t=u.tab['id']
            while i<len(us) and us[i].tab and us[i].tab['id']==t: out+=us[i].draw(y);y+=us[i].h;i+=1
            continue
        if u.tab:
            t=u.tab;rs=[]
            while i<len(us) and us[i].tab and us[i].tab['id']==t['id']: rs.append(us[i]);i+=1
            h=t['hh']+sum(r.h for r in rs);out.append(dict(k='table',x=X0,y=y,w=W,colW=t['cw'],rowH=[t['hh']]+[r.h for r in rs],head=t['head'],rows=[[cellruns(v) for v in r.draw] for r in rs],s=t['s']));y+=h;continue
        d=u.draw(y);out+=d[1:] if u.note and i and us[i-1].tab else d;y+=u.h;i+=1
    return out
BL={k[2:]:v for k,v in globals().items() if k.startswith('b_')}
exec(open(HERE+'/slides_site.py',encoding='utf-8').read())
PIC={'Global Risk':'hero-bengal-delta.jpg','Food Security':'hero-africa-soil-moisture.jpg','Natural Resource Management':'hero-mekong-tree-cover.jpg'}
deck=[];over=[]
for g in json.load(open(ROOT+'source/slides.json',encoding='utf-8')):
    for s in g['slides']:
        if 'site' in s: s=site(s['site'])
        if s.get('kind')=='section':
            deck.append(dict(m='Title' if not deck else 'Section',section=g['section'],title=s['title'],sub=s['sub'],more=s.get('more',[]),notes=s['notes'],items=[],pic=PIC.get(g['section'])));continue
        sub=s.get('sub','').strip();sl=lines(sub,W,11) if sub else 0;top=104+(sl*25+22 if sub else 16)
        pg=pages(sum([BL[b['t']](b) for b in s['blocks']],[]),BOT-top)
        for i,(us,h) in enumerate(pg):
            if h>BOT-top+2: over.append((s['title'],i+1,round(h-(BOT-top))))
            deck.append(dict(m='Content',section=g['section'],title=s['title'],part=f'{i+1} of {len(pg)}' if len(pg)>1 else '',sub=sub,subh=sl*25,items=render(us,top),notes=s.get('notes','')))
json.dump(deck,open(HERE+'/slides-plan.json','w'),ensure_ascii=False)
print(len(deck),'slides');[print('  too tall:',*o) for o in over]
