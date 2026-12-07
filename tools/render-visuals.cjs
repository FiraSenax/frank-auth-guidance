// Requires Playwright and a local Chrome installation. No account or network is needed.
const {chromium}=require('playwright'),{execFileSync}=require('node:child_process');
const fs=require('node:fs/promises'),p=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const dest=process.argv[2];if(!dest)throw Error('Pass the output directory');
 const only=process.argv[3];
 const assets=p.join(__dirname,'..','assets'),b=await chromium.launch({channel:'chrome',headless:true});
 try {
 for(const [folder,outputFolder,width,height,scale] of [['architecture','architecture',1600,1000,2],['method-cards','method-cards',1440,880,2],['visuals','overview',1440,1024,1.5],['blueprints','blueprints',1600,1000,2]]){
  if(only && folder!==only)continue;
  const out=p.join(dest,outputFolder);await fs.mkdir(out,{recursive:true});
  for(const name of (await fs.readdir(p.join(assets,folder))).filter(f=>f.endsWith('.svg')).sort()){
   const page=await b.newPage({viewport:{width,height},deviceScaleFactor:scale,reducedMotion:'reduce'});
   await page.goto(pathToFileURL(p.join(assets,folder,name)).href,{waitUntil:'load'});
   await page.evaluate(()=>document.fonts.ready);
   if(folder==='blueprints'){
    const overflow=await page.locator('text[data-right]').evaluateAll(nodes=>nodes.filter(n=>n.getBBox().x+n.getBBox().width>Number(n.dataset.right)+1).map(n=>n.textContent));
    if(overflow.length)throw Error(name+' has overlong text: '+overflow.join(' | '));
   }
   const png=p.join(out,name.replace(/\.svg$/,'.png'));
   await page.locator('svg').screenshot({path:png,animations:'disabled'});
   if(folder!=='architecture') execFileSync('cwebp',['-quiet','-mt','-q',folder==='blueprints'?'89':'88','-resize',String(width),'0',png,'-o',p.join(assets,folder,name.replace(/\.svg$/,'.webp'))]);
   await page.close();
  }
 }
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exit(1)});
