// Run from 09_精修R2.2. Uses the approved local JPEG/SVG and both sets of Blender renders.
const {chromium}=require('playwright'),assert=require('assert'),path=require('path'),fs=require('fs'),{pathToFileURL}=require('url');
const dest=n=>pathToFileURL(path.resolve(n)).href;
(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--disable-background-networking','--disable-sync','--disable-gpu','--no-first-run']});
try{
const p=await b.newPage({viewport:{width:1536,height:1070},deviceScaleFactor:1.5});
await p.route(/^https?:/,r=>r.abort());let err=[];p.on('pageerror',e=>err.push(String(e)));
async function openFile(x){await p.goto(dest(x));await waitImages()}
async function waitImages(){await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))})}
await openFile('史料与精修总览.html');
assert(await p.locator('article').evaluate(el=>el.scrollWidth===el.clientWidth));
await p.locator('article').screenshot({path:'对照图/00_史料图纸与模型.png'});
if(process.env.SHOTS)await p.locator('article').screenshot({path:'../tmp/r22/summary.png',scale:'css'});
if(!process.argv.includes('web')){
await openFile('十二组并排.html');
const cards=p.locator('article');
assert.equal(await cards.count(),12);
for(let item of await cards.all()){
  const name=await item.getAttribute('data-file');
  assert(await item.evaluate(el=>el.scrollWidth<=el.clientWidth&&el.querySelector('footer').scrollWidth<=el.querySelector('footer').clientWidth));
  await item.screenshot({path:'对照图/'+name+'.png'})
}
await openFile('精修图册.html');await p.emulateMedia({media:'print'});
const pages=await p.evaluate(()=>[...document.querySelectorAll('section')].map(s=>{let $=k=>s.querySelector(k),bb=el=>el.getBoundingClientRect();return {space:Math.round(bb($('footer')).top-bb($('main')).bottom),clips:[...s.querySelectorAll('.clip')].map(el=>{let r=bb(el),a=bb(el.firstElementChild);return Math.round((r.width-r.height*Number(el.style.aspectRatio.split('/')[0])/Number(el.style.aspectRatio.split('/')[1]))*100)/100})}}));
console.log(pages);assert.equal(pages.length,14);assert(pages.every(x=>x.space>=0&&x.clips.every(d=>Math.abs(d)<0.5)));
await p.pdf({path:'精修图册.pdf',preferCSSPageSize:true,printBackground:true,tagged:true});
}
await p.emulateMedia({media:'screen'});await openFile('精修前后对照.html');
let log=[];
for (let [width,height] of [[1366,900],[390,844]]){
  await p.setViewportSize({width,height});await p.reload();await waitImages();
  if(process.env.SHOTS)await p.screenshot({path:'../tmp/r22/gallery'+width+'.png',scale:'css',fullPage:true});
  for(let i=0;i<12;i++){
    await p.locator('nav button').nth(i).click();await waitImages();
    await p.click('#both');
    let stat=await p.evaluate(()=>[document.documentElement.scrollWidth,document.getElementById('before').naturalWidth,document.getElementById('after').naturalWidth,document.getElementById('after').src,document.querySelector('#dip').getAttribute('href')]);
    assert(stat[0]<=width&&stat[1]&&stat[1]===stat[2]&&fs.existsSync(stat[4]));
    await p.click('#slide');await p.focus('#range');await p.keyboard.press('ArrowRight');
    assert.equal(await p.locator('#range').inputValue(),'51');assert(await p.locator('.pair.slide').count());
    let r=await p.locator('#pair').boundingBox();await p.mouse.click(r.x+r.width*.3,r.y+r.height*.5);
    assert(Math.abs(30-Number(await p.locator('#range').inputValue()))<=1);
  }
  log.push({width,height,views:12,modeTests:['pair','slider','keyboard','pointer','fullResPairLoaded']})
}
assert.deepEqual(err,[]);fs.writeFileSync('07_交付/验证/对照图测试.json',JSON.stringify(log,null,2));console.log(log)
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
