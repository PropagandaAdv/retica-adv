// Render + QA caroselli. Uso: node render_car.js [filtro]
const { chromium } = require('playwright'); const fs=require('fs'), path=require('path');
const S=path.join(__dirname,'html_car'); const HI=path.join(__dirname,'..','caroselli','_tmp','hires'); const QA=path.join(__dirname,'..','caroselli','_tmp','qa');
fs.mkdirSync(HI,{recursive:true}); fs.mkdirSync(QA,{recursive:true});
(async()=>{
 const stems=JSON.parse(fs.readFileSync(path.join(S,'_stems.json'))).filter(s=>!process.argv[2]||s.includes(process.argv[2]));
 const b=await chromium.launch();
 for(const st of stems){
  const pg=await b.newPage({viewport:{width:1100,height:1400},deviceScaleFactor:2});
  await pg.goto('file://'+path.join(S,st+'.html')); await pg.waitForFunction(()=>document.body.dataset.ready==='1'); await pg.waitForTimeout(200);
  const r=await pg.evaluate(()=>{
    const cv=document.querySelector('.canvas'), c=cv.getBoundingClientRect();
    const L=+cv.dataset.l, T=+cv.dataset.t, SW=+cv.dataset.sw, SH=+cv.dataset.sh; const norm=t=>t.replace(/\s+/g,' ').trim();
    const h1=document.querySelector('.h1'); const cta=document.querySelector('.cta');
    const out={stem:cv.dataset.stem,w:c.width,h:c.height,headline:norm(h1.textContent),cta:cta?norm(cta.textContent):'',fs:document.body.dataset.fs,scale:document.body.dataset.scale||'',issues:[]};
    const art=document.querySelector('.art').getBoundingClientRect();
    cv.querySelectorAll('*').forEach(e=>{
      if(e.closest('svg')&&!e.matches('svg'))return; const cs=getComputedStyle(e); if(cs.display==='none')return;
      const r=e.getBoundingClientRect(); if(r.width<2||r.height<2)return;
      const leaf=e.children.length===0||e.matches('.ddt,.erp,.mini,.badge,.tag,.cta,.logo,.h1,.pin,.sw,.cdots');
      if(!leaf)return;
      const x0=c.left+L-1,y0=c.top+T-1,x1=c.left+L+SW+1,y1=c.top+T+SH+1;
      if(r.left<x0||r.top<y0||r.right>x1||r.bottom>y1) out.issues.push('fuori safe: '+e.className+' '+(e.textContent||'').slice(0,20));
    });

    cv.querySelectorAll('.ddt').forEach(e=>{const er=e.getBoundingClientRect(); e.querySelectorAll('.head *, .band span, .row span').forEach(k=>{const r=k.getBoundingClientRect(); if(r.width>0&&r.right>er.right-8) out.issues.push('testo documento troncato: '+k.textContent.slice(0,24));});});
    cv.querySelectorAll('.h1,.cta,.tag,.ddt .row span,.erp .tr span,.band span,.th span').forEach(e=>{ if(e.scrollWidth>e.clientWidth+2&&e.clientWidth>0&&getComputedStyle(e).display!=='inline') out.issues.push('overflow: '+e.className+' '+e.textContent.slice(0,20)); });
    const hd=document.querySelector('.hd'), ft=document.querySelector('.ft').getBoundingClientRect();
    if(hd){const hr=hd.getBoundingClientRect(); if(hr.bottom>art.top+1&&art.height>0) out.issues.push('hd sovrappone art');}
    if(art.height>0&&art.bottom>ft.top+1) out.issues.push('art sovrappone ft');
    out.h1lines=Math.round(h1.getBoundingClientRect().height/(parseFloat(getComputedStyle(h1).fontSize)*1.14));
    return out; });
  fs.writeFileSync(path.join(QA,st+'.json'),JSON.stringify(r,null,1));
  await pg.locator('.canvas').screenshot({path:path.join(HI,st+'@2x.png')}); await pg.close();
  console.log(st, r.issues.length?('ISSUES '+r.issues.join('; ')):'ok','fs',r.fs,'sc',r.scale,'lines',r.h1lines);
 }
 await b.close();
})();
