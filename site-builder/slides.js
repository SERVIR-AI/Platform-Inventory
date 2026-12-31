// Draws SERVIR-Engineering-Plan.pptx from slides-plan.json, which slides.py writes. Needs pptxgenjs and jszip.
const fs=require('fs'),path=require('path'),P=require('pptxgenjs'),JSZip=require('jszip');
const H=__dirname,ROOT=path.dirname(H),S=ROOT+'/source/slides/',D=JSON.parse(fs.readFileSync(H+'/slides-plan.json','utf8'));
const TH={dk1:'111A23',lt1:'FFFFFF',dk2:'58636E',lt2:'EBF1F6',accent1:'1B6A94',accent2:'E9A93A',accent3:'4B7A1C',accent4:'7B5EB8',accent5:'3F78AE',accent6:'7C8A97',hlink:'1B6A94',folHlink:'1B6A94'};
const BF='Plus Jakarta Sans',HF=BF+' Medium',SB=BF+' SemiBold';
const p=new P();p.layout='LAYOUT_16x9';p.title='SERVIR Platform Ecosystem Engineering Plan';p.author='SERVIR';p.theme={headFontFace:HF,bodyFontFace:BF};
const C=p.SchemeColor,map={'111A23':C.text1,'58636E':C.text2,'FFFFFF':C.background1,'EBF1F6':C.background2,'1B6A94':C.accent1,'E9A93A':C.accent2,'4B7A1C':C.accent3,'7B5EB8':C.accent4,'3F78AE':C.accent5,'7C8A97':C.accent6},col=c=>map[c]||c,u=v=>v/128;
const ph=(name,type,x,y,w,h,o)=>({placeholder:{options:{name,type,x:u(x),y:u(y),w:u(w),h:u(h),margin:0,align:'left',valign:'top',...o},text:''}});
const num=c=>({x:u(1136),y:u(660),w:u(80),h:u(26),fontSize:10,color:c,align:'right',margin:0,fontFace:BF});
const logo={image:{path:S+'logo-white.png',x:u(64),y:u(56),w:u(180),h:u(35.2)}};
p.defineSlideMaster({title:'Title',background:{path:S+'title.jpg'},objects:[logo,ph('title','title',64,150,720,180,{fontSize:38,color:C.background1,valign:'bottom',lineSpacingMultiple:.95}),ph('lead','body',64,356,540,150,{fontSize:13,color:'D8E1E9'}),ph('facts','body',64,540,540,130,{fontSize:10,color:'D8E1E9'})]});
p.defineSlideMaster({title:'Section',background:{color:'05080D'},objects:[ph('title','title',64,300,560,130,{fontSize:32,color:C.background1,valign:'bottom'}),ph('lead','body',64,450,560,170,{fontSize:13,color:'D8E1E9',lineSpacingMultiple:1.1})]});
p.defineSlideMaster({title:'Content',background:{color:'FFFFFF'},objects:[ph('title','title',64,50,1152,40,{fontSize:18,color:C.text1,valign:'middle'}),ph('sub','body',64,100,1152,56,{fontSize:11,color:C.text2})],slideNumber:num(C.text2)});
const rn=(runs,s,c,wt)=>{const o=[];for(const [t,q] of runs){const a=String(t).split('\n');a.forEach((x,i)=>{if(x||i<a.length-1)o.push({text:x,options:{fontSize:q.s||s,color:col(q.c||c),fontFace:(q.b||wt==600)?SB:wt==500?HF:BF,...(i<a.length-1?{breakLine:true}:{})}})})}return o.length?o:[{text:'',options:{}}]};
let sec='';const jpg=f=>f;
for(const d of D){if(d.section!=sec){sec=d.section;p.addSection({title:sec})}
 const s=p.addSlide({masterName:d.m,sectionTitle:sec});
 if(d.part)s.addText([{text:d.title},{text:'  '+d.part,options:{fontSize:11,color:C.text2,fontFace:BF}}],{placeholder:'title'});else s.addText(d.title,{placeholder:'title'});
 if(d.m=='Title'){s.addText(d.sub,{placeholder:'lead'});s.addText(d.more.map((t,i)=>({text:t,options:{breakLine:i<d.more.length-1}})),{placeholder:'facts'})}
 else if(d.m=='Section'){if(d.sub)s.addText(d.sub,{placeholder:'lead'});if(d.pic)s.addImage({path:ROOT+'/assets/maps/'+d.pic,x:u(720),y:0,w:u(560),h:u(720),sizing:{type:'cover',w:u(560),h:u(720)},altText:'Map from the '+d.title+' platform'})}
 else if(d.sub)s.addText(d.sub,{placeholder:'sub'});
 if(d.notes)s.addNotes(d.notes);
 for(const i of d.items){const b={x:u(i.x),y:u(i.y),w:u(i.w),h:u(i.h)};
  if(i.k=='text')s.addText(rn(i.runs,i.s,i.c,i.wt),{...b,margin:0,isTextBox:true,fontSize:i.s,valign:i.va,align:i.al,fit:'none'});
  else if(i.k=='rect')s.addShape(i.shape,{...b,fill:{color:col(i.c)},line:i.line?{color:col(i.line),width:1}:{color:col(i.c),width:0},objectName:i.n});
  else if(i.k=='line')s.addShape('line',{...b,line:{color:col(i.c),width:i.arrow?1.5:.75,...(i.arrow?{endArrowType:'triangle'}:{})},objectName:'line'});
  else if(i.k=='img')s.addImage({path:i.p,...b,altText:i.alt});
  else if(i.k=='table'){const N={type:'none'},L=(c)=>({type:'solid',color:c,pt:.75});
   const cell=(r,o)=>({text:r,options:{margin:[.047,.14,.03,0],...o}});
   const hd=i.head.map(t=>cell(t||' ',{fontSize:10,color:C.text2,fontFace:BF,valign:'bottom',border:[N,N,L('7C8A97'),N]}));
   const rows=i.rows.map((r,k)=>r.map((v,j)=>cell(rn(v,i.s,'111A23',j==0?600:400),{fontSize:i.s,valign:'top',border:[k?L('C6D2DD'):L('7C8A97'),N,L('C6D2DD'),N]})));
   s.addTable([hd,...rows],{x:b.x,y:b.y,w:u(i.w),colW:i.colW.map(u),rowH:i.rowH.map(u),objectName:'table'})}}}
(async()=>{const f=process.argv[2]||ROOT+'/SERVIR-Engineering-Plan.pptx';await p.writeFile({fileName:f});
 const z=await JSZip.loadAsync(fs.readFileSync(f));for(const n of Object.keys(z.files).filter(n=>/ppt\/theme\/theme\d+\.xml$/.test(n))){let x=await z.file(n).async('string');for(const [k,v] of Object.entries(TH))x=x.replace(new RegExp(`<a:${k}>.*?</a:${k}>`,'s'),`<a:${k}><a:srgbClr val="${v}"/></a:${k}>`);x=x.replace(/<a:clrScheme name="[^"]*"/,'<a:clrScheme name="SERVIR"').replace(/(<a:theme [^>]*name=")[^"]*"/,'$1SERVIR"');z.file(n,x)}
 for(const n of Object.keys(z.files))if(z.files[n].dir)delete z.files[n];
 fs.writeFileSync(f,await z.generateAsync({type:'nodebuffer',compression:'DEFLATE'}));console.log(D.length,'slides written')})();
