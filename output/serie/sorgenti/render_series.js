// Render + QA DOM. Uso: node render_series.js [filtro]
const { chromium } = require('playwright'); const fs=require('fs'), path=require('path');
const S=path.join(__dirname,'html'); const HI=path.join(__dirname,'..','_tmp','hires'); const QA=path.join(__dirname,'..','_tmp','qa');
fs.mkdirSync(HI,{recursive:true}); fs.mkdirSync(QA,{recursive:true});
(async()=>{
 const stems=JSON.parse(fs.readFileSync(path.join(S,'_stems.json'))).filter(s=>!process.argv[2]||s.includes(process.argv[2]));
 const b=await chromium.launch();
 for(const st of stems){
  const pg=await b.newPage({viewport:{width:1100,height:1400},deviceScaleFactor:2});
  await pg.goto('file://'+path.join(S,st+'.html')); await pg.waitForFunction(()=>document.body.dataset.ready==='1'); await pg.waitForTimeout(200);
  const r=await pg.evaluate(()=>{
    const cv=document.querySelector('.canvas'), c=cv.getBoundingClientRect();
    const L=+cv.dataset.l, T=+cv.dataset.t, SW=+cv.dataset.sw, SH=+cv.dataset.sh;
    const norm=t=>t.replace(/\s+/g,' ').trim();
    const out={stem:cv.dataset.stem,w:c.width,h:c.height,
      headline:norm(document.querySelector('.h1').textContent), sub:(document.querySelector('.sub')||{textContent:''}).textContent.trim(),
      cta:norm(document.querySelector('.cta').textContent), fs:document.body.dataset.fs, scale:document.body.dataset.scale, issues:[]};
    // 1) nessun elemento (testo/box) fuori dalla safe zone
    const art=document.querySelector('.art').getBoundingClientRect();
    cv.querySelectorAll('*').forEach(e=>{
      if(e.closest('svg')&&!e.matches('svg'))return; const cs=getComputedStyle(e); if(cs.display==='none')return;
      const isScene=!!e.closest('.scene'); const r=e.getBoundingClientRect(); if(r.width<2||r.height<2)return;
      const leaf=e.children.length===0||e.matches('.ddt,.erp,.mini,.badge,.tag,.cta,.logo,.h1,.sub,.pin');
      if(!leaf)return;
      const x0=c.left+L-1,y0=c.top+T-1,x1=c.left+L+SW+1,y1=c.top+T+SH+1;
      if(r.left<x0||r.top<y0||r.right>x1||r.bottom>y1) out.issues.push('fuori safe: '+e.className+' '+(e.textContent||'').slice(0,20));
      if(isScene&&(r.left<art.left-8||r.right>art.right+8||r.top<art.top-8||r.bottom>art.bottom+8)&&!e.matches('.pin')) out.issues.push('scena fuori art: '+e.className);
    });

    cv.querySelectorAll('.ddt').forEach(e=>{const er=e.getBoundingClientRect(); e.querySelectorAll('.head *, .band span, .row span').forEach(k=>{const r=k.getBoundingClientRect(); if(r.width>0&&r.right>er.right-8) out.issues.push('testo documento troncato: '+k.textContent.slice(0,24));});});
    // 2) testo troncato (overflow) nei blocchi testuali
    cv.querySelectorAll('.h1,.sub,.cta,.tag,.ddt .row span,.erp .tr span,.band span,.th span').forEach(e=>{ if(e.scrollWidth>e.clientWidth+2&&e.clientWidth>0&&getComputedStyle(e).display!=='inline') out.issues.push('overflow: '+e.className+' '+e.textContent.slice(0,20)); });
    // 3) sovrapposizione hd / art / ft
    const rr=s=>document.querySelector(s).getBoundingClientRect(); const hd=rr('.hd'), ft=rr('.ft');
    if(hd.bottom>art.top+1) out.issues.push('hd sovrappone art'); if(art.bottom>ft.top+1) out.issues.push('art sovrappone ft');
    out.heads={hd:[hd.top-c.top,hd.bottom-c.top],art:[art.top-c.top,art.bottom-c.top]};
    out.h1lines=Math.round(rr('.h1').height/(parseFloat(getComputedStyle(document.querySelector('.h1')).fontSize)*1.12));
    // 4) contrasto testo principale
    return out; });
  fs.writeFileSync(path.join(QA,st+'.json'),JSON.stringify(r,null,1));
  await pg.locator('.canvas').screenshot({path:path.join(HI,st+'@2x.png')}); await pg.close();
  console.log(st, r.issues.length?('ISSUES '+r.issues.length):'ok', 'fs',r.fs,'sc',r.scale,'lines',r.h1lines);
 }
 await b.close();
})();
