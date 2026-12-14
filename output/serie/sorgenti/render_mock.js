const { chromium } = require('playwright'); const fs=require('fs'), path=require('path');
(async()=>{ const S=path.join(__dirname,'html'); const out=path.join(__dirname,'..',process.env.OUT||'mockup-feed'); fs.mkdirSync(out,{recursive:true});
 const stems=JSON.parse(fs.readFileSync(path.join(S,'_mock_stems.json'))).filter(s=>!process.argv[2]||s.includes(process.argv[2])); const b=await chromium.launch();
 for(const st of stems){ const pg=await b.newPage({viewport:{width:600,height:1200},deviceScaleFactor:2}); await pg.goto('file://'+path.join(S,st+'.html'));
  await pg.evaluate(()=>document.fonts.ready); await pg.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0)); await pg.waitForTimeout(150);
  await pg.locator('.stage').screenshot({path:path.join(out,st+'.png')}); await pg.close(); console.log(st);} await b.close();})();
