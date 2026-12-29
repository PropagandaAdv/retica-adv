const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),g=require('child_process');
const S=__dirname, v1=S+'/v1/output/serie', v2=S+'/v2/output';
const jobs=[];
const add=(id,html,png)=>jobs.push({id,html,png});
for(const p of ['01','02','03','04','05','06','07','08','09'])for(const [k,kk] of [['PS','problema-soluzione'],['S','solo-soluzione']]){
 const nv=fs.readdirSync(v2+'/singole-v2/png').filter(f=>f.startsWith('retica_li_p'+p)&&f.includes('_'+kk+'_'));
 for(const [r,c] of [['4x5','45'],['1x1','11']]){
  if(nv.length) add(`P${p}-${k}_${r}`,`${v2}/singole-v2/sorgenti/P${p}-${k}_${c}.html`,v2+'/singole-v2/png/'+nv.find(f=>f.includes(r)));
  else{const f=fs.readdirSync(v1+'/grafiche').find(f=>f.startsWith('retica_li_p'+p)&&f.endsWith('_'+kk+'_'+r+'.png'));add(`P${p}-${k}_${r}`,`${v1}/sorgenti/html/${f.replace('.png','.html')}`,v1+'/grafiche/'+f);}
 }
}
for(const p of ['01','02','03','04','05','06','07','08','09'])for(let n=1;n<=4;n++){
 const f=fs.readdirSync(v2+'/caroselli-v2/png').find(f=>f.startsWith('retica_li_p'+p)&&f.includes(`_card${n}_1x1_v2.png`));
 add(`P${p}-CAR_card${n}`,`${v2}/caroselli-v2/sorgenti/P${p}_card${n}.html`,v2+'/caroselli-v2/png/'+f);
 const o=fs.readdirSync(v1+'/caroselli/png').find(f=>f.startsWith('retica_li_p'+p)&&f.endsWith(`_card${n}_4x5.png`));
 add(`P${p}-CAR_card${n}_4x5`,`${v1}/sorgenti/html_car/${o.replace('.png','.html')}`,v1+'/caroselli/png/'+o);
}
module.exports=jobs;
if(require.main===module)(async()=>{
 fs.writeFileSync(S+'/jobs.json',JSON.stringify(jobs));fs.mkdirSync(S+'/shot',{recursive:true});
 const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1350}});
 for(const j of jobs){
  if(!fs.existsSync(j.html)){console.log('MANCA',j.id,j.html);continue}
  await pg.setViewportSize({width:1100,height:1400});await pg.goto('file://'+j.html);
  await pg.waitForSelector('body[data-ready="1"]',{timeout:8000});await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(120);
  await pg.locator('#cv, .canvas').first().screenshot({path:S+'/shot/'+j.id+'.png'});
 }
 await b.close();
})();
