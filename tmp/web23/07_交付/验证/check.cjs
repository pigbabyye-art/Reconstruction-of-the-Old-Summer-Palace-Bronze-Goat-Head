// Run from the extracted root. Requires Node, Playwright and a WebGL 2 browser.
const {chromium}=require('playwright');
const {pathToFileURL}=require('url'),path=require('path'),fs=require('fs'),assert=require('assert');
(async()=>{
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH,args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--enable-unsafe-swiftshader']});
try{
const logs=[];
for(const uri of ['06_网页/index.html','07_交付/未羊坐像_离线演示.html']){
const page=await browser.newPage({viewport:{width:1280,height:820}});
const errors=[];page.on('pageerror',s=>errors.push(String(s)));
await page.route(/^https?:/,r=>r.abort());
await page.goto(pathToFileURL(path.resolve(uri)).href);
await page.waitForFunction(()=>document.getElementById('status').hidden,null,{timeout:14000});
const stat=await page.evaluate(async(expected)=>{
 const gl=document.querySelector('canvas').getContext('webgl2');
 const ext=gl.getExtension('WEBGL_debug_renderer_info');
 function frame(){return new Promise(resolve=>requestAnimationFrame(resolve))}
 await frame();await frame();gl.finish();
 const load=performance.now();
 const stats=document.querySelector('#stats').textContent;
 if(!stats.replace(/[,.\s]/g,'').includes(String(expected)))throw Error('mesh mismatch');
 document.querySelector('#spin').click();
 const start=performance.now();let n=0;do{await frame();n++}while(performance.now()-start<2500);
 gl.finish();const elapsed=performance.now()-start;
 document.querySelector('#spin').click();
 return {stats,renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'unknown',readyMs:Math.round(load),elapsedMs:Math.round(elapsed),frames:n,rafHz:Math.round(1000*n/elapsed*10)/10,error:gl.getError()};
},JSON.parse(fs.readFileSync('05_建模/复核/导出检查.json','utf8')).triangles);
assert.equal(stat.error,0);
if(uri.includes('index')){
 for (const id of ['front','left','right','top','under','back','oblique','head','base']){await page.selectOption('#preset',id);await page.waitForTimeout(90)}
 for (let i=1;i<=12;i++){await page.selectOption('#partSelect',String(i));await page.waitForTimeout(80);assert((await page.locator('#partTitle').textContent()).startsWith('R'+String(i).padStart(2,'0')))}
 await page.click('#return');await page.click('#reset');await page.click('#b');await page.click('#a');
 await page.click('#wire');await page.click('#wire');await page.click('#lighting');await page.click('#dismissLight');
}
await page.click('#learn');
for(let k of [1,2,3,4,3,1]){await page.locator('.steps button').nth(k-1).click();await page.waitForTimeout(125)}
await page.click('#look');await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);
assert(await page.evaluate(()=>document.documentElement.scrollWidth<=390 && document.querySelector('canvas').getContext('webgl2').getError()===0));
assert.deepStrictEqual(errors,[]);
logs.push({uri,version:browser.version(),...stat});await page.close()
}
console.log(logs);fs.writeFileSync('07_交付/验证/离线测试.json',JSON.stringify(logs,null,2))
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

