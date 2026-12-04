// Verifica che nessun elemento visibile sfori la safe zone LinkedIn. Uso: node check_safe.js
const { chromium } = require('playwright'); const fs=require('fs'), path=require('path');
const SAFE={'A-1x1':{t:120,r:120,b:120,l:120,w:1200,h:1200},'B-card':{t:90,r:90,b:130,l:90,w:1080,h:1350}};
(async()=>{ const b=await chromium.launch(); let bad=0;
 for(const f of fs.readdirSync(__dirname).filter(f=>/^[AB]-.*\.html$/.test(f))){
  const z=SAFE[f.startsWith('A-')?'A-1x1':'B-card'];
  const pg=await b.newPage({viewport:{width:1300,height:1500}}); await pg.goto('file://'+path.join(__dirname,f)); await pg.evaluate(()=>document.fonts.ready);
  const res=await pg.evaluate(z=>{ const c=document.querySelector('.canvas').getBoundingClientRect(); const out=[];
    document.querySelectorAll('.canvas *').forEach(e=>{ const cs=getComputedStyle(e); if(cs.display==='none')return;
      const leaf=e.children.length===0 || e.matches('img,svg'); const hasBox=e.matches('.ddt,.erp,.ddt-back,.badge,.tag,.chip,.cta,.logo,.h1,.micro,.dots');
      if(!(leaf||hasBox)) return; if(e.closest('svg')&&!e.matches('svg'))return; if(e.parentElement.closest('.clip'))return;
      const r=e.getBoundingClientRect(); if(r.width<2||r.height<2)return;
      const L=r.left-c.left,T=r.top-c.top,R=c.right-r.right,B=c.bottom-r.bottom;
      if(L<z.l-.5||T<z.t-.5||R<z.r-.5||B<z.b-.5) out.push({el:(e.className&&e.className.baseVal===undefined?e.className:e.tagName)+' '+(e.textContent||'').slice(0,24),L:Math.round(L),T:Math.round(T),R:Math.round(R),B:Math.round(B)});});
    return out;},z);
  console.log(f, res.length?'SFORA':'ok'); res.forEach(r=>{bad++;console.log('   ',JSON.stringify(r));}); await pg.close();}
 await b.close(); process.exit(bad?1:0);})();
