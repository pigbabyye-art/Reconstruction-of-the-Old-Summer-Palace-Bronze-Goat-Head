const {chromium}=require('/Users/pigbaby/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')
const path=require('path'),url=require('url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--disable-gpu']});
 try{
 for(const side of ["正面","背面","左侧","右侧","俯视"]){
 let p=await browser.newPage({viewport:{width:800,height:1000},deviceScaleFactor:.54});
 await p.route('http://**/*',route=>route.abort());await p.route('https://**/*',route=>route.abort());
 p.on('console',m=>console.log(m.text()))
 await p.goto(url.pathToFileURL(path.resolve('03_图纸/可编辑图稿/'+side+'.svg')).href);
 console.log(side,await p.evaluate(()=>[...document.querySelectorAll('g[id]')].map(g=>[g.id,...['left','top','right','bottom'].map(k=>Math.round(g.getBoundingClientRect()[k]))])));
 await p.screenshot({path:'tmp/second/'+side+'.png'});
 await p.close()
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
