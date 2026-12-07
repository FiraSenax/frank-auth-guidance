// Run against an isolated local preview with Playwright on NODE_PATH and Chrome installed.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const base=process.argv[2] || 'http://127.0.0.1:5911';
if(new URL(base).hostname!=='127.0.0.1')throw Error('Use an isolated local preview');
(async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 try{
 const page=await browser.newPage({viewport:{width:390,height:844},reducedMotion:'reduce'});
 const failures=[];page.on('pageerror', e=>failures.push(e.message));
 page.setDefaultTimeout(5500);
 const text=s=>page.locator(s).innerText();
 const open=async p=>assert((await page.goto(base+p)).ok());
 const fits=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),page.url());
 let inventoryCalls=0;
 page.on('request',r=>{if(r.url().includes('/api/readiness'))inventoryCalls++});
 for(const suffix of ['', '&lang=de']){
   await open('/checker.html?example'+suffix);
   await page.locator('#result').waitFor();
   assert.equal(await page.locator('.method-result').count(),3);
   assert.match(await text('.nonPra'),/push/i);
   assert.match(await text('.pra'),/passkey/i);
   assert.match(await text('.recovery'),/PRA/);
   assert.match(await text('#mode'),/fictional account/i);
   await fits();
   await page.locator('#scenario').selectOption('hardware');
   assert.match(await page.locator('.pra').nth(1).innerText(), /Hello for Business/);
   assert.match(await page.locator('.pra .fit').nth(1).innerText(),/Outside/);
   assert.match(await page.locator('.pra .fit').nth(2).innerText(),/unverified/);
   await open('/checker.html?example&scenario=hello-before'+suffix);
   assert.equal(await page.locator('#inventory .pra').count(),0);
   await page.getByRole('link',{name:'See the PC after Hello setup'}).click();
   await page.locator('#sample-controls').waitFor();
   assert.match(await text('#inventory .pra'),/Windows Hello for Business/);
   await open('/checker.html?example&scenario=phone-signin'+suffix);
   assert.equal(await page.locator('#inventory .pra').count(),0);
   await page.locator('#rehearsal-step a').first().click();
   await page.locator('#sample-controls').waitFor();
   assert.equal(await page.locator('#scenario').inputValue(),'phone-enrolled');
   assert.equal(await page.locator('#inventory .pra').count(),1);
   assert.match(await text('#inventory .pra'),/passkey/i);
   await page.locator('#scenario').selectOption('missing');assert.equal(await page.locator('.method-result').count(),0);
 }
 assert.equal(inventoryCalls,0);
 await open('/compare.html?review=fips#critical');
 const evidence=page.locator('#review-fields select');
 await evidence.first().waitFor();
 assert.equal(await evidence.count(),8);
 assert.match(await text('#critical output'),/Evidence pending/);
 await page.locator('#review-fields [name=mode]').selectOption('gap');
 assert.match(await text('#critical output'),/Readiness blocked/);
 await page.locator('#review-profile').selectOption('workforce');
 assert.equal(await evidence.count(),2);
 assert.match(await text('#critical output'),/Evidence pending/);
 await open('/compare.html#profiles');
 const box=page.locator('#options-list input'),out=page.locator('#export-profile');
 await box.first().waitFor();await box.first().uncheck();
 assert.equal(await text('#hello-outcome'),'Hidden in guide');
 assert.equal(JSON.parse(await page.locator('#profile-json').textContent()).target,'phishingResistantMfa');
 await page.getByText('Security keys only',{exact:true}).click();
 assert.equal(await text('#hello-outcome'),'Outside target');assert.equal(await text('#key-outcome'),'Candidate');assert.equal(await text('#unknown-outcome'),'Unknown');
 await box.first().uncheck();assert(await out.isDisabled());await box.nth(1).check();assert.equal(await text('#key-outcome'),'Outside target');
 await box.first().check();await box.nth(1).uncheck();
 const downloading=page.waitForEvent('download');await out.click();
 const file=await downloading;assert.deepEqual(JSON.parse(await fs.readFile(await file.path())),JSON.parse(await fs.readFile(__dirname+'/../profiles/security-keys.json')));
 await fits();
 for(const role of ['guide','proof']){
   const peer='https://example.org';
   await page.route('**/api/config',r=>r.fulfill({json:{live:true,role,peer,profile:{target:'phishingResistantMfa',visibleMethods:['windows','mac','phone','key'],allowedAAGUIDs:[]}}}));
   await page.route('**/api/readiness',r=>r.fulfill({json:{role,session:{status:role==='guide'?'signed-in':'target-reached'},inventory:role==='proof'?{status:'not-requested'}:{status:'available',methods:[{name:'Other registration',kind:'other',count:2,assurance:'unknown',fit:'unknown'}]}}}));
   await open('/');
   const peerLink = role === 'guide' ? '#test-link' : '#inventory-link';
   await page.waitForFunction(([selector,href])=>document.querySelector(selector)?.href===href,[peerLink,peer+'/checker.html']);
   assert.equal(await page.locator(role==='guide'?'#inventory-link':'#test-link').getAttribute('href'),'checker.html');
   await open('/checker.html?lang=de');await page.locator('#result').waitFor();
   assert.match(await text('#inventory'),role==='proof'?/Only app A/i:/Unclassified/i);
   assert.equal(await page.locator('#live-controls a').first().getAttribute('href'),peer+'/checker.html');await fits();
   await page.unrouteAll();
 }
 for(const p of ['/', '/guides.html','/migration.html','/azure.html','/front-door.html']){await open(p);await fits();}
 assert.deepEqual(failures,[]);
 console.log('Passed browser checks for method explanations, scenarios, language, mobile layout, profile export and paired rendering with synthetic data.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
