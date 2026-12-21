// HTML -> PNG. Uso: node render.js <outDir> <file.html> [...]  (nome file *_45.html -> 1080x1350, *_11.html -> 1080x1080)
const { chromium } = require('playwright'); const path=require('path'), fs=require('fs');
(async()=>{
  const out=process.argv[2]; fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch();
  for(const f of process.argv.slice(3)){
    const F=f.match(/_(45|11)\.html$/)[1]; const H=F==='45'?1350:1080;
    const pg=await b.newPage({viewport:{width:1080,height:H},deviceScaleFactor:1});
    await pg.goto('file://'+path.resolve(f)); await pg.waitForSelector('body[data-ready="1"]'); await pg.waitForTimeout(250);
    const info=await pg.evaluate(()=>{const c=document.getElementById('cv');return {scale:c.dataset.scale,hb:c.dataset.hb,lines:c.dataset.lines}});
    await pg.locator('#cv').screenshot({path:path.join(out,path.basename(f).replace('.html','.png'))});
    console.log(path.basename(f),JSON.stringify(info)); await pg.close();
  } await b.close();
})();
