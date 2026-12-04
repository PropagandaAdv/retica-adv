const { chromium } = require('playwright'); const fs=require('fs'), path=require('path');
(async()=>{ const out=path.join(__dirname,'..','mockup-feed'); fs.mkdirSync(out,{recursive:true}); const b=await chromium.launch();
 for(const f of fs.readdirSync(__dirname).filter(f=>/^mock-.*\.html$/.test(f))){
  const pg=await b.newPage({viewport:{width:900,height:900},deviceScaleFactor:2}); await pg.goto('file://'+path.join(__dirname,f));
  await pg.evaluate(()=>document.fonts.ready); await pg.waitForTimeout(300);
  await pg.locator('.stage').screenshot({path:path.join(out,f.replace('mock-','').replace('.html','.png'))}); await pg.close(); console.log(f);} await b.close();})();
