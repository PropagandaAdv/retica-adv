(async()=>{
await Promise.all(['700 60px Poppins','600 30px Poppins','700 32px Nunito','700 26px Comfortaa','600 20px Comfortaa','700 20px Nunito'].map(f=>document.fonts.load(f,'Aàèé→')));
await document.fonts.ready;
const cv=document.getElementById('cv'),t=document.getElementById('t'),b=document.getElementById('b'),sc=document.getElementById('sc');
const lines=(el,lh)=>Math.round(el.getBoundingClientRect().height/lh);
let tf=60;t.style.fontSize=tf+'px';
while(lines(t,tf*1.12)>3&&tf>56){tf-=2;t.style.fontSize=tf+'px';}
let bf=32;b.style.fontSize=bf+'px';
while(lines(b,bf*1.3)>4&&bf>30){bf-=1;b.style.fontSize=bf+'px';}
const tl=lines(t,tf*1.12),bl=lines(b,bf*1.3);
const bottom=b.getBoundingClientRect().bottom;
const hall=+cv.dataset.hall,sb=+cv.dataset.sb,n=+cv.dataset.n;
let top=+cv.dataset.top||Math.ceil(bottom+26);
let s=Math.min(1,(sb-top)/hall);
let stop=top;
if(n==4){s=1;}
sc.style.top=stop+'px';sc.style.transform='scale('+s+')';
const cta=cv.querySelector('.cta');
let sr=sc.getBoundingClientRect();
// bounding box effettivo dei figli visibili della scena
let L=1e9,R=-1e9,B=-1e9;
for(const ch of sc.querySelectorAll('.doc,.mail,.ccard,.erp,.tag,.badge,.alert')){const cs=getComputedStyle(ch);if(cs.display==='none')continue;const r=ch.getBoundingClientRect();L=Math.min(L,r.left);R=Math.max(R,r.right);B=Math.max(B,r.bottom);}
if(cta){cta.style.top=Math.ceil(B+44)+'px';B=cta.getBoundingClientRect().bottom;L=Math.min(L,cta.getBoundingClientRect().left);R=Math.max(R,cta.getBoundingClientRect().right);}
const nv=cv.querySelector('.cta,.nav');const res={title:t.textContent,body:b.textContent,nav:nv.textContent,tfs:tf,tl,bfs:bf,bl,textBottom:Math.ceil(bottom),top:stop,scale:+s.toFixed(3),L:Math.round(L),R:Math.round(R),B:Math.round(B)};
cv.dataset.res=JSON.stringify(res);document.body.dataset.ready='1';
})();
