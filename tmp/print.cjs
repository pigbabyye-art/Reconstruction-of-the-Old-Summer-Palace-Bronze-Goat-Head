const {chromium}=require('/Users/pigbaby/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')
const path=require('path'),url=require('url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--disable-gpu']});
 try{
 for(const file of process.argv.slice(2)){
 let p=await browser.newPage({viewport:{width:1000,height:1080},deviceScaleFactor:1});
 await p.route('http://**/*',route=>route.abort());await p.route('https://**/*',route=>route.abort());
 await p.goto(url.pathToFileURL(path.resolve(file)).href);await p.evaluate(()=>document.fonts.ready);
 if (file.endsWith('.svg')) {await p.screenshot({path:'tmp/pdfs/sketch.png'});continue}
 await p.emulateMedia({media:'print'});
 const audit=await p.evaluate(()=>({badimages:[...document.images].filter(el=>!el.naturalWidth).map(el=>el.src),overflow:[...document.querySelectorAll("section")].map(s=>({count:s.querySelectorAll('*').length,over:Math.round(s.querySelector('main').getBoundingClientRect().bottom-s.querySelector('footer').getBoundingClientRect().y)}))}));
 console.log(file, JSON.stringify(audit));await p.pdf({path:file.replace(/\.html$/,'.pdf'),printBackground:true,preferCSSPageSize:true,tagged:true});await p.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
