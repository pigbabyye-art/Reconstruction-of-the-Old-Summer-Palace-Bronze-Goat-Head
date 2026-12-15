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
if(!await p.locator('#status').isHidden())throw Error(await p.locator('#status').textContent());
await p.click('#learn');await shot('sweep');await p.click('.steps button:last-child');await shot('horns');
await p.click('#look');await p.mouse.click(670,525);await shot('picked');await p.click('#reset');await p.click('#b');
await p.setViewportSize({width:390,height:845});await shot('mobile');
await p.click('#learn');await p.click('.steps button:nth-child(2)');await shot('mc');
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
