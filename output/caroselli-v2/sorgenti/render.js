// uso: NODE_PATH=$(npm root -g) node render.js <outDir> <measuresOut|-> file.html...
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{const out=process.argv[2],mo=process.argv[3],files=process.argv.slice(4);
const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1080},deviceScaleFactor:1});
const res={};
for(const f of files){await pg.goto('file://'+path.resolve(f));await pg.waitForSelector('body[data-ready="1"]');
 const r=JSON.parse(await pg.evaluate(()=>document.getElementById('cv').dataset.res));const id=path.basename(f,'.html');res[id]=r;
 if(out!=='-')await pg.screenshot({path:path.join(out,id+'.png'),clip:{x:0,y:0,width:1080,height:1080}});}
fs.writeFileSync(mo==='-'?'/dev/null':mo,JSON.stringify(res,null,1));await br.close();})();
