// Estrae dagli HTML sorgente l'albero di ogni frame (box, testi, svg, immagini) con layout Auto Layout.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const jobs=require('./diff.js');
function inPage(){
  const cv=document.querySelector('#cv, .canvas');
  const all=[cv,...cv.querySelectorAll('*')].filter(e=>!e.closest('svg')||e.tagName==='svg');
  const tf=new Map();
  for(const e of all){const s=getComputedStyle(e);if(s.transform!=='none'){const m=new DOMMatrix(s.transform);
    tf.set(e,{s:Math.hypot(m.a,m.b),r:Math.atan2(m.b,m.a)*180/Math.PI,o:s.transformOrigin.split(' ').map(parseFloat),tx:m.e,ty:m.f});}}
  for(const e of tf.keys())e.style.setProperty('transform','none','important');
  const rect=r=>({x:r.left,y:r.top,w:r.width,h:r.height});
  const col=s=>{const m=s&&s.match(/rgba?\(([^)]+)\)/);if(!m)return null;const p=m[1].split(/[,\/ ]+/).filter(Boolean).map(Number);const a=p.length>3?p[3]:1;if(!a)return null;return{c:'#'+p.slice(0,3).map(v=>Math.round(v).toString(16).padStart(2,'0')).join(''),a:+a.toFixed(3)}};
  const splitTop=s=>{const o=[];let d=0,c='';for(const ch of s){if(ch==='(')d++;if(ch===')')d--;if(ch===','&&!d){o.push(c.trim());c=''}else c+=ch}o.push(c.trim());return o};
  const grads=s=>{if(!s||s==='none')return[];return splitTop(s).map(g=>{const m=g.match(/^(linear|radial)-gradient\((.*)\)$/);if(!m)return null;const parts=splitTop(m[2]);let head=null;if(!/^rgb|^transparent/.test(parts[0]))head=parts.shift();
    const st=parts.map((p,i)=>{const c=p.startsWith('transparent')?{c:null,a:0}:(col(p)||{c:null,a:0});const q=p.replace(/rgba?\([^)]*\)|transparent/,'').trim();return{...c,p:q?parseFloat(q)/100:i/(parts.length-1)}});
    st.forEach((x,i)=>{if(!x.c)x.c=(st[i-1]&&st[i-1].c)||(st[i+1]&&st[i+1].c)||'#ffffff'});
    return{type:m[1],head,st}}).filter(Boolean).reverse()};
  const shadows=s=>{if(!s||s==='none')return[];return splitTop(s).map(x=>{const c=col(x);if(!c)return null;const n=x.replace(/rgba?\([^)]*\)/,'').replace('inset','').trim().split(/\s+/).map(parseFloat);return{x:n[0],y:n[1],b:n[2]||0,s:n[3]||0,c:c.c,a:c.a}}).filter(Boolean)};
  const deco=e=>{const s=getComputedStyle(e);return !!col(s.backgroundColor)||s.backgroundImage!=='none'||s.boxShadow!=='none'||['Top','Right','Bottom','Left'].some(k=>parseFloat(s['border'+k+'Width'])>0)||['Top','Right','Bottom','Left'].some(k=>parseFloat(s['padding'+k])>0)};
  const textOnly=e=>{const s=getComputedStyle(e);if(/flex|grid/.test(s.display)&&e.children.length)return false;if(!e.textContent.trim())return false;
    return [...e.children].every(c=>{const cs=getComputedStyle(c);return /^(SPAN|B|SMALL|EM|STRONG)$/.test(c.tagName)&&!deco(c)&&c.textContent.trim()&&parseFloat(cs.marginLeft)===0&&parseFloat(cs.marginTop)===0&&c.children.length===0&&cs.position==='static'})};
  const style=e=>{const s=getComputedStyle(e);const c=col(s.color)||{c:'#000000',a:1};return{f:s.fontFamily.split(',')[0].replace(/["']/g,'').trim(),wt:+s.fontWeight,sz:parseFloat(s.fontSize),c:c.c,a:c.a,ls:parseFloat(s.letterSpacing)||0,up:s.textTransform==='uppercase'}};
  // testo con gli a capo reali del browser
  function textNode(tnodes,container){
    let runs=[],out='',lastTop=null,lastBlock=null,rects=[];
    for(const tn of tnodes){const el=tn.parentElement,st=style(el);const block=el!==container&&getComputedStyle(el).display==='block'?el:null;
      let s='';const t=tn.textContent;
      for(let i=0;i<t.length;i++){let ch=t[i];if(/[ \t\n\r]/.test(ch)){ch=' ';if(!(out+s).length||/[ \n\u2028]$/.test(out+s))continue;}
        const r=document.createRange();r.setStart(tn,i);r.setEnd(tn,i+1);const q=r.getClientRects()[0];
        if(q&&q.width){rects.push(q);if(lastTop!==null&&q.top>lastTop+q.height*.6&&ch!==' '){
          let sep=block&&block!==lastBlock?'\n':'\u2028';
          if(s.endsWith(' '))s=s.slice(0,-1)+sep;else if(!s&&out.endsWith(' ')){out=out.slice(0,-1)+sep;runs[runs.length-1].t=runs[runs.length-1].t.slice(0,-1)+sep}else s+=sep;}
          if(lastTop===null||q.top>lastTop+q.height*.6)lastTop=q.top;lastBlock=block;}
        s+=ch;}
      if(s){runs.push({t:s,...st});out+=s;}}
    if(runs.length){const l=runs[runs.length-1];l.t=l.t.replace(/[ \n\u2028]+$/,'');}
    runs=runs.filter(r=>r.t);if(!runs.length||!rects.length)return null;
    return{runs,glyph:{x:Math.min(...rects.map(r=>r.left)),y:Math.min(...rects.map(r=>r.top)),r:Math.max(...rects.map(r=>r.right)),b:Math.max(...rects.map(r=>r.bottom))}};
  }
  const walkText=e=>{const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT),o=[];while(w.nextNode())if(w.currentNode.textContent.length)o.push(w.currentNode);return o};
  function blockText(e,s){const t=textNode(walkText(e),e);if(!t)return null;const r=e.getBoundingClientRect();
    let lh=parseFloat(s.lineHeight);const lines=t.runs.map(x=>x.t).join('').split(/[\n\u2028]/).length;
    const pt=parseFloat(s.paddingTop),pb=parseFloat(s.paddingBottom),pl=parseFloat(s.paddingLeft),pr=parseFloat(s.paddingRight);
    const inner={x:r.left+pl,y:r.top+pt,w:r.width-pl-pr,h:r.height-pt-pb};
    if(!lh)lh=(t.glyph.b-t.glyph.y)/lines;
    let y=inner.y; if(inner.h>lines*lh+1||inner.h<lines*lh-1){y=(t.glyph.y+t.glyph.b)/2-lines*lh/2}
    const al=s.textAlign==='right'||s.textAlign==='end'?'RIGHT':s.textAlign==='center'?'CENTER':'LEFT';
    return{t:'text',x:inner.x,y,w:inner.w,h:lines*lh,lh,al,gw:t.glyph.r-t.glyph.x,runs:t.runs,auto:false};}
  function anonText(tn,parent){const t=textNode([tn],parent);if(!t)return null;const g=t.glyph;const lines=t.runs[0].t.split(/[\n\u2028]/).length;
    return{t:'text',x:g.x,y:g.y,w:g.r-g.x,h:g.b-g.y,lh:(g.b-g.y)/lines,al:'LEFT',runs:t.runs,auto:true};}
  function node(e){
    const s=getComputedStyle(e);if(s.display==='none'||s.visibility==='hidden'||e.tagName==='SCRIPT'||e.tagName==='BR')return null;
    const r=e.getBoundingClientRect();if((r.width<.5||r.height<.5)&&!e.children.length)return null;
    const n={t:'box',tag:e.tagName.toLowerCase(),cls:(e.getAttribute('class')||'').trim(),...rect(r)};
    if(s.position==='absolute'||s.position==='fixed')n.abs=1;
    if(s.zIndex!=='auto')n.z=+s.zIndex;
    if(+s.opacity<1)n.op=+s.opacity;
    if(tf.has(e))n.tf=tf.get(e);
    if(e.tagName==='svg'){n.t='svg';let h=e.outerHTML.replace(/currentColor/g,col(s.color)?.c||'#000').replace(/ (class|style)="[^"]*"/g,'');
      if(!h.includes('xmlns='))h=h.replace('<svg','<svg xmlns="http://www.w3.org/2000/svg"');h=h.replace(/<svg([^>]*)>/,(m,a)=>'<svg'+a.replace(/ (width|height)="[^"]*"/g,'')+` width="${r.width}" height="${r.height}">`);n.svg=h;return n;}
    if(e.tagName==='IMG'){n.t='img';n.img=e.getAttribute('src').split('/').pop();return n;}
    const bg=col(s.backgroundColor);if(bg)n.bg=bg;const g=grads(s.backgroundImage);if(g.length)n.grad=g;
    const sh=shadows(s.boxShadow);if(sh.length)n.shadow=sh;
    const bw=['Top','Right','Bottom','Left'].map(k=>parseFloat(s['border'+k+'Width'])||0);
    if(bw.some(v=>v)){const k=['Top','Right','Bottom','Left'][bw.findIndex(v=>v)];const c=col(s['border'+k+'Color']);if(c)n.border={w:bw,...c};}
    const rad=['TopLeft','TopRight','BottomRight','BottomLeft'].map(k=>{const v=s['border'+k+'Radius'];return v.endsWith('%')?parseFloat(v)/100*Math.min(r.width,r.height):Math.min(parseFloat(v)||0,Math.min(r.width,r.height)/2)});
    if(rad.some(v=>v))n.rad=rad;
    if(s.overflow==='hidden')n.clip=1;
    if(textOnly(e)){const t=blockText(e,s);if(!t)return n;
      if(!n.bg&&!n.grad&&!n.shadow&&!n.border&&!n.rad&&!['SPAN','B'].includes('')){const extra=Math.abs(t.w-n.w)>.5||Math.abs(t.h-n.h)>1.5;
        if(!extra)return Object.assign(t,{tag:n.tag,cls:n.cls,abs:n.abs,z:n.z,op:n.op,tf:n.tf,y:t.y,x:t.x});}
      n.k=[t];return n;}
    const k=[];
    for(const c of e.childNodes){
      if(c.nodeType===3){if(c.textContent.trim()){const t=anonText(c,e);if(t)k.push(t);}}
      else if(c.nodeType===1){const x=node(c);if(x)k.push(x);}}
    if(k.length)n.k=k;
    else if(!n.bg&&!n.grad&&!n.shadow&&!n.border&&e!==cv)return null; // niente livelli vuoti
    return n;
  }
  const root=node(cv);root.hd=null;return root;
}
// ---- layout: deduce Auto Layout dalle posizioni reali ----
function layout(n){
  if(!n.k)return;
  n.k.forEach(layout);
  const flow=n.k.filter(c=>!c.abs);
  if(!flow.length)return;
  const ov=(a,b,p,s)=>a[p]+a[s]-1>b[p]&&b[p]+b[s]-1>a[p];
  const sortY=[...flow].sort((a,b)=>a.y-b.y),sortX=[...flow].sort((a,b)=>a.x-b.x);
  const isV=sortY.every((c,i)=>!i||c.y>=sortY[i-1].y+sortY[i-1].h-1);
  const isH=sortX.every((c,i)=>!i||c.x>=sortX[i-1].x+sortX[i-1].w-1);
  let dir=null;
  if(flow.length===1)dir='H'; else if(isH&&!isV)dir='H'; else if(isV&&!isH)dir='V'; else if(isH&&isV)dir='V';
  if(!dir)return;
  const [m,ms,c,cs]=dir==='H'?['x','w','y','h']:['y','h','x','w'];
  const seq=dir==='H'?sortX:sortY;
  const gaps=seq.slice(1).map((q,i)=>Math.max(0,q[m]-(seq[i][m]+seq[i][ms])));
  const gap=gaps.length?Math.min(...gaps):0;
  const lead=seq[0][m]-n[m];
  const starts=seq.map(q=>q[c]-n[c]),centers=seq.map(q=>(q[c]-n[c])+q[cs]/2-n[cs]/2),ends=seq.map(q=>n[c]+n[cs]-q[c]-q[cs]);
  const same=a=>Math.max(...a)-Math.min(...a)<=1;
  let cross='MIN',pc=Math.min(...starts),off=null;
  if(centers.every(v=>Math.abs(v)<=1.5)){cross='CENTER';pc=0;}
  else if(same(starts)){pc=starts[0];}
  else if(same(ends)&&ends[0]>=0){cross='MAX';pc=ends[0];}
  else off=starts.map(v=>v-pc);
  const L={dir,gap,lead:Math.max(0,lead),cross,pc,between:false};
  if(seq.length===2&&dir==='H'&&gaps[0]>12&&Math.abs((n.x+n.w-seq[1].x-seq[1].w)-lead)<=1.5){L.between=true;}
  n.al=L;
  seq.forEach((q,i)=>{const extra=i?gaps[i-1]-gap:0;const o=off?off[i]:0;
    if(extra>.6||o>.6)q.pad={m:extra>.6?extra:0,c:o>.6?o:0};});
  const abs=n.k.filter(c=>c.abs).sort((a,b)=>(a.z||0)-(b.z||0));
  n.k=[...seq,...abs];
}
// coordinate relative al genitore
function relative(n,px,py){const ax=n.x,ay=n.y;n.x=+(ax-px).toFixed(2);n.y=+(ay-py).toFixed(2);n.w=+n.w.toFixed(2);n.h=+n.h.toFixed(2);(n.k||[]).forEach(c=>relative(c,ax,ay));}
(async()=>{
  const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1100,height:1400}});const out={};
  for(const j of jobs){
    await pg.goto('file://'+j.html);await pg.waitForSelector('body[data-ready="1"]');await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(120);
    const root=await pg.evaluate(inPage);layout(root);relative(root,root.x,root.y);out[j.id]=root;
  }
  await b.close();fs.writeFileSync(path.join(__dirname,'scene.json'),JSON.stringify(out));
  console.log(Object.keys(out).length,fs.statSync(path.join(__dirname,'scene.json')).size);
})();
