// Simula l'API di Figma quanto basta per eseguire il plugin e far emergere errori e violazioni note.
const fs=require('fs');
let nid=1;const loaded=new Set(),stats={};
const MIXED=Symbol('mixed');
const fk=f=>f.family+'|'+f.style;
const HAS_KIDS=new Set(['FRAME','COMPONENT','INSTANCE','PAGE','SECTION','DOCUMENT','GROUP']);
class N{
  constructor(type){this.type=type;this.id=String(nid++);this.name=type;this.parent=null;this.x=0;this.y=0;this.width=100;this.height=100;this._pd={};this.fills=[];this.strokes=[];this._lm='NONE';this._lp='AUTO';this.removed=false;if(HAS_KIDS.has(type))this.children=[];stats[type]=(stats[type]||0)+1;
    if(type==='TEXT'){this._chars='';this._font={family:'Inter',style:'Regular'};this._r=[];this.fontSize=12;this.lineHeight={unit:'AUTO'};this.textCase='ORIGINAL';this.letterSpacing={unit:'PIXELS',value:0};}}
  get layoutMode(){return this._lm} set layoutMode(v){if(!['FRAME','COMPONENT','INSTANCE'].includes(this.type))throw Error('layoutMode su '+this.type);this._lm=v;}
  get layoutPositioning(){return this._lp} set layoutPositioning(v){if(v==='ABSOLUTE'&&!(this.parent&&this.parent.layoutMode!=='NONE'&&this.parent.layoutMode))throw Error('ABSOLUTE senza auto layout');this._lp=v;}
  set itemSpacing(v){this._is=v}
  set paddingTop(v){this._chk(v)} set paddingLeft(v){this._chk(v)} set paddingRight(v){this._chk(v)} set paddingBottom(v){this._chk(v)}
  _chk(v){if(!(v>=0))throw Error('padding '+v)}
  set effects(v){for(const e of v)if(!(e.radius>=0))throw Error('effect');}
  appendChild(c){this.insertChild(this.children.length,c)}
  insertChild(i,c){if(!this.children)throw Error('no children '+this.type);if(this.type==='INSTANCE'||this._inInst())throw Error('append in instance');if(c.removed)throw Error('removed');if(c.parent)c.parent.children.splice(c.parent.children.indexOf(c),1);c.parent=this;this.children.splice(i,0,c);}
  _inInst(){let p=this;while(p){if(p.type==='INSTANCE')return true;p=p.parent}return false}
  remove(){if(this.parent)this.parent.children.splice(this.parent.children.indexOf(this),1);this.parent=null;this.removed=true;}
  resize(w,h){if(!(w>=0.01&&h>=0.01))throw Error('resize '+w+'x'+h);this.width=w;this.height=h;}
  resizeWithoutConstraints(w,h){this.resize(w,h)}
  rescale(s){if(!(s>=0.01))throw Error('rescale '+s);const w=n=>{n.width*=s;n.height*=s;if(n.type==='TEXT'){n.fontSize*=s;n._r.forEach(r=>r.size*=s);if(n.lineHeight.value)n.lineHeight={unit:'PIXELS',value:n.lineHeight.value*s};}(n.children||[]).forEach(w)};w(this);}
  set relativeTransform(m){for(const r of m)for(const v of r)if(!Number.isFinite(v))throw Error('matrix');this.x=m[0][2];this.y=m[1][2];}
  setPluginData(k,v){this._pd[k]=v} getPluginData(k){return this._pd[k]||''}
  async loadAsync(){}
  findAll(f){const o=[];const w=n=>(n.children||[]).forEach(c=>{if(!f||f(c))o.push(c);w(c)});w(this);return o}
  findOne(f){return this.findAll(f)[0]||null}
  findAllWithCriteria({types}){return this.findAll(n=>types.includes(n.type))}
  // testo
  get characters(){return this._chars} set characters(v){if(!loaded.has(fk(this._font)))throw Error('font non caricato '+fk(this._font));this._chars=v;this._r=[{start:0,end:v.length,font:this._font,size:this.fontSize}];}
  get fontName(){return this._font} set fontName(v){if(!loaded.has(fk(v)))throw Error('font non caricato '+fk(v));this._font=v;this._r.forEach(r=>r.font=v)}
  _range(i,j){if(!(i>=0&&j>i&&j<=this._chars.length))throw Error(`range ${i}-${j}/${this._chars.length} "${this._chars}"`)}
  _split(i){const r=this._r.find(r=>r.start<i&&r.end>i);if(r){const b={...r,start:i};r.end=i;this._r.splice(this._r.indexOf(r)+1,0,b)}}
  _each(i,j,f){this._range(i,j);this._split(i);this._split(j);this._r.filter(r=>r.start>=i&&r.end<=j).forEach(f)}
  setRangeFontName(i,j,f){if(!loaded.has(fk(f)))throw Error('font');this._each(i,j,r=>r.font=f)}
  setRangeFontSize(i,j,v){if(!(v>=1))throw Error('size');this._each(i,j,r=>r.size=v);this.fontSize=v;}
  setRangeFills(i,j){this._range(i,j)} setRangeLetterSpacing(i,j,v){this._range(i,j);this.letterSpacing=v} setRangeTextCase(i,j,v){this._range(i,j);this.textCase=v}
  getStyledTextSegments(){return this._r.map(r=>({start:r.start,end:r.end,fontName:r.font,fontSize:r.size,lineHeight:this.lineHeight,letterSpacing:this.letterSpacing,textCase:this.textCase}))}
  async setRangeTextStyleIdAsync(i,j,id){for(let p=this.parent;p;p=p.parent)if(p.type==='INSTANCE')throw Error('stile assegnato dentro istanza');this._range(i,j);if(!styles.find(s=>s.id===id))throw Error('stile')}
  // componenti
  addComponentProperty(n){if(this.type!=='COMPONENT')throw Error('prop');this._prop=n+'#'+this.id;return this._prop}
  setProperties(p){for(const [k,v] of Object.entries(p)){const t=this.findOne(n=>n.componentPropertyReferences&&n.componentPropertyReferences.characters===k);if(!t)throw Error('proprietà '+k);t.characters=v;}}
  createInstance(){if(this.type!=='COMPONENT')throw Error('instance');const clone=(n,type)=>{const c=new N(type||n.type);for(const k of Object.keys(n))if(!['id','parent','children','type','_pd','_r'].includes(k))c[k]=n[k];c._pd={...n._pd};if(n._r)c._r=n._r.map(r=>({...r}));if(n.children){c.children=n.children.map(x=>{const y=clone(x);y.parent=c;return y})}return c};const i=clone(this,'INSTANCE');page.current.children.push(i);i.parent=page.current;return i;}
}
const root=new N('DOCUMENT');const page={current:new N('PAGE')};page.current.name='Page 1';root.appendChild(page.current);
const preesistente=new N('FRAME');page.current.appendChild(preesistente);
const styles=[],vars=[],cols=[];let report='';const notes=[];
const add=n=>{page.current.appendChild(n);return n};
const families=['Poppins','Nunito','Comfortaa','Inter'],st=['Regular','Medium','SemiBold','Bold','ExtraBold','Black'];
global.figma={command:process.argv[3]||'tutto',mixed:MIXED,root,
  listAvailableFontsAsync:async()=>families.flatMap(f=>st.map(s=>({fontName:{family:f,style:s}}))),loadFontAsync:async f=>loaded.add(fk(f)),
  createFrame:()=>add(new N('FRAME')),createText:()=>add(new N('TEXT')),createRectangle:()=>add(new N('RECTANGLE')),createEllipse:()=>add(new N('ELLIPSE')),createComponent:()=>add(new N('COMPONENT')),createSection:()=>add(new N('SECTION')),
  loadAllPagesAsync:async()=>{},createPage:()=>{const p=new N('PAGE');root.appendChild(p);return p},setCurrentPageAsync:async p=>{page.current=p},
  createNodeFromSvg:s=>{if(!/<svg[^>]*xmlns/.test(s))throw Error('svg');const f=add(new N('FRAME'));const n=(s.match(/<(path|circle|rect|line|polyline|polygon)/g)||[]).length;if(!n)throw Error('svg vuoto '+s);for(let i=0;i<n;i++){const v=new N('VECTOR');v.strokes=[{type:'SOLID',color:{r:1,g:1,b:1},opacity:1}];v.constraints={};f.appendChild(v)}return f},
  createImage:()=>({hash:'h'}),base64Decode:s=>Buffer.from(s,'base64'),
  createTextStyle:()=>{const s={id:'S'+styles.length,_pd:{},setPluginData(k,v){this._pd[k]=v},getPluginData(k){return this._pd[k]||''}};styles.push(s);return s},getLocalTextStylesAsync:async()=>styles,
  variables:{getLocalVariableCollectionsAsync:async()=>cols,createVariableCollection:n=>{const c={name:n,modes:[{modeId:'m'}],variableIds:[],_pd:{},setPluginData(k,v){this._pd[k]=v},getPluginData(k){return this._pd[k]||''}};cols.push(c);return c},
    createVariable:(n,c)=>{if(/[.{}]/.test(n))throw Error('nome variabile '+n);if(vars.some(v=>v.name===n))throw Error('variabile doppia '+n);const v={id:'V'+vars.length,name:n,_pd:{},setValueForMode(){},setPluginData(k,x){this._pd[k]=x},getPluginData(k){return this._pd[k]||''}};vars.push(v);c.variableIds.push(v.id);return v},
    getVariableByIdAsync:async id=>vars.find(v=>v.id===id),setBoundVariableForPaint:(p,f,v)=>({...p,boundVariables:{color:v.id}}),createVariableAlias:v=>({type:'VARIABLE_ALIAS',id:v.id})},
  notify:()=>{},saveVersionHistoryAsync:async()=>{},showUI:h=>{report=h.split('margin-top:8px">')[1].split('</textarea>')[0];
    setImmediate(()=>{console.log(report.slice(0,1500));
      for(const p of root.children){const secs=p.children.filter(c=>c.type==='SECTION');console.log(p.name,'figli',p.children.length,'sezioni',secs.length)}
      console.log('nodi preesistenti intatti:',!preesistente.removed);
      const all=root.findAll();const vuoti=all.filter(n=>n.type==='FRAME'&&!n.children.length&&!(n.fills||[]).length&&!(n.strokes||[]).length);console.log('frame vuoti',vuoti.length,[...new Set(vuoti.map(v=>v.name))].slice(0,8));
      const gen=all.filter(n=>/^(FRAME|TEXT|RECTANGLE|ELLIPSE|VECTOR|Gruppo)$/.test(n.name));const q={};for(const n of gen){const k=n.name+' < '+n.parent.type+':'+n.parent.name;q[k]=(q[k]||0)+1}console.log('nomi generici',gen.length,Object.entries(q).slice(0,8));
      console.log(JSON.stringify(stats),'variabili',vars.length,'stili',styles.length);
      const comp={};for(const n of all)if(n.type==='COMPONENT'){const k=n.name.split(' / ')[0];comp[k]=(comp[k]||0)+1}console.log(comp);});}};
eval(fs.readFileSync(process.argv[2],'utf8'));
