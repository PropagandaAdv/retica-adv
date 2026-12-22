const {chromium}=require('playwright');const path=require('path');
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:950,height:1400}});
for(let i=2;i<process.argv.length;i+=2){await pg.goto('file://'+path.resolve(process.argv[i]));await pg.evaluate(()=>document.fonts.ready);await new Promise(r=>setTimeout(r,300));
await pg.screenshot({path:process.argv[i+1],fullPage:true});}await br.close();})();