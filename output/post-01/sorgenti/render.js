// HTML -> PNG con Playwright (deviceScaleFactor 2). Uso: node render.js [prefisso]  (es. "A-" o "B-card")
const { chromium } = require('playwright'); const fs=require('fs'), path=require('path');
(async()=>{
  const out=path.join(__dirname,'..','grafiche','hires'); fs.mkdirSync(out,{recursive:true});
  const pref=process.argv[2]||''; const b=await chromium.launch();
  for(const f of fs.readdirSync(__dirname).filter(f=>/^[AB]-.*\.html$/.test(f)&&f.startsWith(pref))){
    const pg=await b.newPage({viewport:{width:1080,height:1080},deviceScaleFactor:2});
    await pg.goto('file://'+path.join(__dirname,f)); await pg.evaluate(()=>document.fonts.ready); await pg.waitForTimeout(300);
    await pg.locator('.canvas').screenshot({path:path.join(out,f.replace('.html','@2x.png'))}); await pg.close(); console.log(f);
  } await b.close();
})();
