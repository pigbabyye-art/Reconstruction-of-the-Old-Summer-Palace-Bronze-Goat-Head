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

await p.click('#wire');await shot('wire');
await p.click('#wire');await p.click('#spin');await p.waitForTimeout(600);await p.click('#spin');
await p.click('#reset');
await p.mouse.move(660,436);await p.mouse.down();await p.mouse.move(540,493,{steps:4});await p.mouse.up();await p.mouse.wheel(0,-120);
await p.mouse.down({button:'right'});await p.mouse.move(568,496);await p.mouse.up({button:'right'});await shot('rotate');
await p.click('#reset');await p.click('#about');await p.click('#close');
await p.click('#learn');await p.click('.steps button:first-child');await shot('line');await p.click('.steps button:nth-child(2)');await shot('rings');
await p.click('.steps button:nth-child(3)');await p.locator('#sweep').evaluate(e=>{e.value=55;e.dispatchEvent(new Event('input'))});await p.click('#control');await shot('stage');
await p.click('#look');await shot('home2');
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
