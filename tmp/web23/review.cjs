const {chromium}=require('playwright');
const {pathToFileURL}=require('url'),path=require('path'),fs=require('fs'),assert=require('assert');
const {createHash}=require('crypto');
(async()=>{
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH,args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--enable-unsafe-swiftshader']});
const hash=b=>createHash('sha256').update(b).digest('hex');
try{
const temp=__dirname;
const target=process.argv[2]?path.resolve(process.argv[2]):temp;
const logs=[];
for(const uri of ['06_网页/index.html','07_交付/未羊坐像_离线演示.html']){
const page=await browser.newPage({viewport:{width:1360,height:864}});
const errors=[];page.on('pageerror',s=>errors.push(String(s)));
page.on('console',s=>console.log(s.type(),s.text().slice(0,200)));
await page.route(/^https?:/,r=>r.abort());
await page.goto(pathToFileURL(path.join(target,uri)).href);
await page.waitForFunction(()=>document.getElementById('status').hidden||document.body.classList.contains('still'),null,{timeout:30000});
if(!await page.locator('#status').isHidden())throw Error(await page.locator('#status').innerText());
const stat=await page.evaluate(async()=>{
 const gl=document.querySelector('canvas').getContext('webgl2');
 const ext=gl.getExtension('WEBGL_debug_renderer_info');
 const raf=()=>new Promise(resolve=>requestAnimationFrame(resolve));await raf();await raf();gl.finish();
 return {stats:document.querySelector('#stats').textContent,renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'unknown',readyMs:Math.round(performance.now()),error:gl.getError()};
});
assert.equal(stat.error,0);
const snapshots={};
async function cap(name){
 await page.mouse.move(6,6);
 await page.evaluate(async()=>{const f=()=>new Promise(r=>requestAnimationFrame(r));await f();await f();document.querySelector('canvas').getContext('webgl2').finish()});
 const screen=await page.screenshot({path:path.resolve(temp,(uri.includes('index')?'main':'demo')+name+'.png')});
 snapshots[name]=hash(screen);
}
await cap('A');await page.click('#legacy');await cap('A0');await page.click('#mapped');await page.click('#b');await cap('B');
assert.notEqual(snapshots.A,snapshots.B);assert.notEqual(snapshots.A,snapshots.A0);
await page.click('#a');await page.selectOption('#preset','head');await cap('Head');
if(uri.includes('index')){
 await page.selectOption('#preset','base');await cap('Base');
 await page.click('#legacy');await cap('Base0');await page.click('#mapped');await page.click('#reset');
 await page.click('#about');await cap('About');await page.click('#close');
 await page.click('#learn');await page.locator('.steps button').nth(3).click();await cap('Horns');await page.click('#look');
 for (let w of [390,320,834]){await page.setViewportSize({width:w,height:844});await page.waitForTimeout(300);await cap(String(w));
  assert(await page.evaluate(w=>document.documentElement.scrollWidth<=w,w))}
}
assert(await page.evaluate(()=>document.querySelector('canvas').getContext('webgl2').getError()===0));
assert.deepStrictEqual(errors,[]);
logs.push({uri,version:browser.version(),...stat,snapshots});await page.close();
}
console.log(logs);fs.writeFileSync(path.resolve(temp,'check.json'),JSON.stringify(logs,null,2));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
