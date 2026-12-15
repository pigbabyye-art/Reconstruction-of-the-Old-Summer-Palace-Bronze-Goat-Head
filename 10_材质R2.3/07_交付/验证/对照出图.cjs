const {chromium}=require("playwright"),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),assert=require('assert');
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH,args:['--disable-background-networking','--disable-sync','--no-first-run']});
  try{
    const page=await browser.newPage({viewport:{width:1550,height:1300}});
    const errors=[];page.on('pageerror',e=>errors.push(String(e)));
    await page.route(/^https?:/,r=>r.abort());
    const url=pathToFileURL(path.resolve('材质对照.html')).href;
    await page.goto(url);
    const files=fs.readdirSync('同机位/精修前').filter(n=>n.endsWith('.png')).sort();
    assert.equal(files.length,16);const list=[];
    for(const [i,file] of files.entries()){
      await page.selectOption('#views',String(i));
      const dims=await page.evaluate(async()=>{
        const imgs=Array.from(document.images);await Promise.all(imgs.map(im=>im.decode()));await document.fonts.ready;
        return imgs.map(im=>[decodeURIComponent(im.src.split('/').pop()),im.naturalWidth,im.naturalHeight])
      });
      assert.deepEqual(dims[0],dims[1]);assert.equal(dims[0][0],file);
      const a=fs.readFileSync('同机位/精修前/'+file.replace('png','json')),b=fs.readFileSync('同机位/精修后/'+file.replace('png','json'));
      assert(a.equals(b));const m=JSON.parse(a);assert.deepEqual(m.resolution,dims[0].slice(1));
      const output='对照图/'+file;
      await page.locator('#board').screenshot({path:output});
      list.push({file,identicalCameraLightExposureAndSamples:true,resolution:m.resolution});
    }
    await page.click('#slideMode');
    await page.locator('#range').fill('25');
    assert((await page.locator('#images').getAttribute('style')).includes('25%'));
    await page.setViewportSize({width:390,height:844});await page.goto(url+'#13');await page.reload();
    assert(await page.evaluate(()=>document.documentElement.scrollWidth===390&&!document.getElementById('range').hidden));
    await page.click('#pairMode');assert(await page.evaluate(()=>document.documentElement.scrollWidth===390));
    assert.deepStrictEqual(errors,[]);fs.writeFileSync('07_交付/验证/渲染对照.json',JSON.stringify(list,null,2));
    console.log('OK',list.length,'pairs, slider and mobile');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
