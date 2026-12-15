const {chromium}=require('/Users/pigbaby/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{
let browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--enable-unsafe-swiftshader']});
try{
let p=await browser.newPage({viewport:{width:1340,height:885},deviceScaleFactor:.8});
p.on('pageerror',s=>console.error(s));p.on('console',s=>console.log(s.type(),s.text()));
await p.route(/^https?:/,r=>r.abort());
await p.goto(pathToFileURL(path.resolve('06_网页/index.html')).href);
let shot=async s=>{await p.waitForTimeout(550);console.log(s,await p.evaluate(()=>[document.querySelector('canvas').getContext('webgl2').getError(),document.querySelector('#stats').textContent,document.querySelector('#status').hidden,document.querySelector('#partTitle').textContent]));await p.screenshot({path:'tmp/viewer3/'+s+'.png'})};

await shot('home');
for(const v of ['front','left','right','back','top','under','head','base','oblique']){
 await p.selectOption('#preset',v); await shot(v)
}
await p.click('#b');await shot('bronze');await p.click('#a');
await p.mouse.click(665,244);await shot('face');await p.click('#return');await p.waitForTimeout(500);
for(let i=1;i<=12;i++){
 await p.selectOption('#partSelect',String(i));await p.waitForTimeout(465);
 if(!(await p.locator('#partTitle').textContent()).startsWith('R'+String(i).padStart(2,'0')))throw Error('part'+i);
}
await p.click('#return');await p.waitForTimeout(550);await p.click('#reset');
async function value(id,v){await p.locator('#'+id).evaluate((el,x)=>{el.value=x;el.dispatchEvent(new Event('input'))},v)}
await value('split',100);await shot('split');
await value('split',0);await p.click('#wire');await shot('wire');await p.click('#wire');await p.click('#lighting');await value('angle',140);await value('power',140);await shot('light');
await p.click('#defaultLight');await p.click('#dismissLight');
await p.click('#learn');await shot('sweep');await p.click('#play');await p.waitForTimeout(6600);await shot('played');
await p.setViewportSize({width:390,height:845});await shot('mh');
await p.click('#look');await shot('mobile');await p.selectOption('#partSelect','3');await shot('ear');
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
