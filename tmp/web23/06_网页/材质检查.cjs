// Optional regression check for both file:// entries. Requires Playwright and a WebGL 2 browser.
const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const hash=data=>createHash('sha256').update(data).digest('hex');
const target=path.resolve(__dirname,'..');
const sources=['A','B'].map(side=>hash(fs.readFileSync(path.join(target,'05_建模','未羊坐像_'+side+'.glb'))));
async function check(browser,uri){
 const errors=[],page=await browser.newPage({viewport:{width:1360,height:864}});
 page.on('pageerror',s=>errors.push(String(s)));
 await page.route(/^https?:/,r=>r.abort());
 await page.goto(pathToFileURL(path.join(target,uri)).href);
 await page.waitForFunction(()=>document.getElementById('status').hidden||document.body.classList.contains('still'),null,{timeout:30000});
 if(!await page.locator('#status').isHidden())throw Error(await page.locator('#status').innerText());
 const stats=await page.locator('#stats').textContent();
 const areas={head:{x:560,y:125,width:210,height:152},robe:{x:530,y:335,width:325,height:211},base:{x:505,y:629,width:370,height:100}};
 const screenshots={};
 async function capture(name,rect){
  await page.mouse.move(5,5);
  await page.evaluate(async()=>{
   const raf=()=>new Promise(r=>requestAnimationFrame(r));
   await raf();await raf();document.querySelector('canvas').getContext('webgl2').finish();
  });
  screenshots[name]=hash(await page.screenshot({clip:rect}));
 }
 for(const key of Object.keys(areas))await capture('A_'+key,areas[key]);
 await page.click('#b');
 for(const key of Object.keys(areas))await capture('B_'+key,areas[key]);
 // Switching robe material should leave pixels in the head and plinth crops unmodified.
 assert.equal(screenshots.A_head,screenshots.B_head);
 assert.equal(screenshots.A_base,screenshots.B_base);
 assert.notEqual(screenshots.A_robe,screenshots.B_robe);
 await page.click('#a');
 for(const key of ['head','base']){
  await page.selectOption('#preset',key);
  const rect={x:430,y:key==='head'?176:414,width:520,height:key==='head'?460:180};
  await capture('mapped_'+key,rect);
  await page.click('#legacy');await capture('legacy_'+key,rect);
  assert.notEqual(screenshots['mapped_'+key],screenshots['legacy_'+key]);
  await page.click('#mapped');await capture('restored_'+key,rect);
  assert.equal(screenshots['mapped_'+key],screenshots['restored_'+key]);
 }
 await page.click('#reset');
 for(const width of [390,320,834]){
  await page.setViewportSize({width,height:844});
  await page.waitForTimeout(120);
  assert(await page.evaluate(w=>document.documentElement.scrollWidth<=w,width));
  assert(await page.locator('#legacy').isVisible()&&await page.locator('#mapped').isVisible());
 }
 assert.equal(await page.evaluate(()=>document.querySelector('canvas').getContext('webgl2').getError()),0);
 assert.deepEqual(errors,[]);
 await page.close();
 return {uri,stats,screenshots};
}
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH,args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--enable-unsafe-swiftshader']});
 try{
  const results=[];
  for(const uri of ['06_网页/index.html','07_交付/未羊坐像_离线演示.html']){
   let data=fs.readFileSync(path.join(target,uri.includes('index')?'06_网页/model.js':uri));
   assert(sources.every(digest=>data.includes(digest)));
   data=null;
   results.push(await check(browser,uri));
  }
  assert.deepEqual(results[0].screenshots,results[1].screenshots);
  console.log(JSON.stringify({browser:browser.version(),sha256:sources,ok:true,results},null,2));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
