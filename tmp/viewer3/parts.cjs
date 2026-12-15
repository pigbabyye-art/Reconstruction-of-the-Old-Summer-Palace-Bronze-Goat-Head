const {chromium}=require('/Users/pigbaby/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{
let browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--enable-unsafe-swiftshader']});
try{
let p=await browser.newPage({viewport:{width:1340,height:885},deviceScaleFactor:.8});
p.on('pageerror',s=>console.error(s));p.on('console',s=>console.log(s.type(),s.text()));
await p.route(/^https?:/,r=>r.abort());
await p.goto(pathToFileURL(path.resolve('06_展示/index.html')).href);
let shot=async s=>{await p.waitForTimeout(550);console.log(s,await p.evaluate(()=>[document.querySelector('canvas').getContext('webgl2').getError(),document.querySelector('#stats').textContent,document.querySelector('#status').hidden,document.querySelector('#partTitle').textContent]));await p.screenshot({path:'tmp/viewer3/'+s+'.png'})};

await shot('home');
await p.mouse.click(665,244);await shot('face');await p.click('#return');await p.waitForTimeout(500);
for(let i=1;i<=12;i++){
 await p.selectOption('#partSelect',String(i));await p.waitForTimeout(540);
 if(!(await p.locator('#partTitle').textContent()).startsWith('R'+String(i).padStart(2,'0')))throw Error('part'+i);
 if([3,4,8,11].includes(i))await shot('p'+i)
}
await p.click('#return');await p.waitForTimeout(550);await p.click('#reset');
await p.setViewportSize({width:390,height:845});await shot('mobile');await p.selectOption('#partSelect','3');await shot('ear');
await p.click('#return');await p.waitForTimeout(550);
await p.setViewportSize({width:340,height:720});await shot('tiny');
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
