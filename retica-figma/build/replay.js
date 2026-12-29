// Ridisegna scene.json emulando Auto Layout con flexbox, per confrontarlo con le PNG approvate.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const jobs=require('./diff.js'),S=__dirname,sc=JSON.parse(fs.readFileSync(S+'/scene.json'));
const F=[];for(const d of [S+'/v2/output/singole-v2/sorgenti/fonts'])for(const f of fs.readdirSync(d)){const [fam,w]=f.replace('.ttf','').split('-');F.push(`@font-face{font-family:'${fam}';font-weight:${w};src:url('file://${d}/${f}')}`)}
const rgba=c=>{const h=c.c;return `rgba(${parseInt(h.slice(1,3),16)},${parseInt(h.slice(3,5),16)},${parseInt(h.slice(5,7),16)},${c.a})`};
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const assets=S+'/v2/output/singole-v2/sorgenti/assets/';
function html(n,inflow){
  let st=`width:${n.w}px;height:${n.h}px;box-sizing:border-box;flex:none;`+(inflow?'position:relative;':`position:absolute;left:${n.x}px;top:${n.y}px;`);
  if(n.op)st+=`opacity:${n.op};`;
  if(n.tf)st+=`transform:translate(${n.tf.tx}px,${n.tf.ty}px) rotate(${n.tf.r}deg) scale(${n.tf.s});transform-origin:${n.tf.o[0]}px ${n.tf.o[1]}px;`;
  if(n.t==='svg')return `<div style="${st}">${n.svg}</div>`;
  if(n.t==='img')return `<img style="${st}object-fit:contain" src="file://${assets}${n.img}">`;
  if(n.t==='text'){const spans=n.runs.map(r=>`<span style="font-family:'${r.f}';font-weight:${r.wt};font-size:${r.sz}px;color:${rgba(r)};letter-spacing:${r.ls}px;${r.up?'text-transform:uppercase':''}">${esc(r.t).replace(/\u2028/g,'\n')}</span>`).join('');
    return `<div style="${st}white-space:pre;line-height:${n.lh}px;font-size:${n.runs[0].sz}px;font-family:'${n.runs[0].f}';text-align:${n.al.toLowerCase()};overflow:visible;${n.auto?'width:auto;':''}">${spans}</div>`;}
  const bgs=[];if(n.grad)for(const g of [...n.grad].reverse())bgs.push(`${g.type}-gradient(${g.head?g.head+',':''}${g.st.map(s=>rgba(s)+' '+s.p*100+'%').join(',')})`);
  if(bgs.length)st+=`background-image:${bgs.join(',')};`;if(n.bg)st+=`background-color:${rgba(n.bg)};`;
  if(n.rad)st+=`border-radius:${n.rad.map(v=>v+'px').join(' ')};`;
  if(n.shadow)st+=`box-shadow:${n.shadow.map(s=>`${s.x}px ${s.y}px ${s.b}px ${s.s}px ${rgba(s)}`).join(',')};`;
  if(n.clip)st+='overflow:hidden;';
  let border='';if(n.border){const w=n.border.w;border=`<div style="position:absolute;inset:0;box-sizing:border-box;border-style:solid;border-color:${rgba(n.border)};border-width:${w.join('px ')}px;border-radius:inherit;pointer-events:none"></div>`;}
  let inner='';const L=n.al;
  if(L){const H=L.dir==='H',flow=n.k.filter(c=>!c.abs),abs=n.k.filter(c=>c.abs);
    const pad=H?`padding:${L.cross==='MIN'?L.pc:0}px 0 ${L.cross==='MAX'?L.pc:0}px ${L.lead}px`:`padding:${L.lead}px ${L.cross==='MAX'?L.pc:0}px 0 ${L.cross==='MIN'?L.pc:0}px`;
    const items=flow.map(c=>{const h=html(c,true);return c.pad?`<div style="flex:none;${H?`padding:${c.pad.c}px 0 0 ${c.pad.m}px`:`padding:${c.pad.m}px 0 0 ${c.pad.c}px`}">${h}</div>`:h}).join('');
    const right=L.between?`padding-right:${L.lead}px;justify-content:space-between;`:'';
    inner=`<div style="position:absolute;inset:0;display:flex;box-sizing:border-box;flex-direction:${H?'row':'column'};gap:${L.gap}px;align-items:${{MIN:'flex-start',CENTER:'center',MAX:'flex-end'}[L.cross]};${pad};${right}">${items}</div>`+abs.map(c=>html(c)).join('');
  }else inner=(n.k||[]).map(c=>html(c)).join('');
  return `<div style="${st}">${inner}${border}</div>`;
}
module.exports={html};
(async()=>{fs.mkdirSync(S+'/replay',{recursive:true});const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1100,height:1400}});
 for(const j of jobs){const n=sc[j.id];fs.writeFileSync(S+'/replay.html',`<!doctype html><meta charset="utf-8"><style>${F.join('')}body{margin:0;-webkit-font-smoothing:antialiased}</style><div id="r" style="position:relative;width:${n.w}px;height:${n.h}px">${html(n)}</div>`);
  await pg.goto('file://'+S+'/replay.html');await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(60);await pg.locator('#r').screenshot({path:S+'/replay/'+j.id+'.png'});}
 await b.close();})();
