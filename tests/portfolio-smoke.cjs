const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const http = require('node:http');
const { chromium } = require('playwright');
const pages = new Map([['/','index.html'],['/students/','students/index.html'],['/immersive/','immersive/index.html']]);
for (const file of pages.values()) {
  const html=fs.readFileSync(file,'utf8');
  const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
  assert.ok(scripts.length, 'Missing scripts: '+file);
  scripts.forEach(s=>new vm.Script(s[1]));
  const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
  assert.equal(new Set(ids).size,ids.length,'Duplicate IDs in '+file);
  for(const m of html.matchAll(/href="#([^"]+)"/g)) assert.ok(ids.includes(m[1]), 'Missing anchor '+m[1]);
}
const server=http.createServer((req,res)=>{const file=pages.get(new URL(req.url,'http://localhost').pathname);if(!file){res.writeHead(404);return res.end()}res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});res.end(fs.readFileSync(file))});
(async()=>{
  let browser;
  try{
    await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
    const base='http://127.0.0.1:'+server.address().port;
    browser=await chromium.launch({headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
    const page=await browser.newPage({viewport:{width:1280,height:900}});
    const errors=[];page.on('pageerror',error=>errors.push(String(error)));
    const module=fs.readFileSync('node_modules/three/build/three.module.js');
    await page.route('https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js',route=>route.fulfill({status:200,contentType:'application/javascript',headers:{'Access-Control-Allow-Origin':'*'},body:module}));
    await page.goto(base);
    assert.equal(await page.locator('.project:visible').count(),9);
    const projectLinks = await page.locator('.project a').evaluateAll(links => links.map(a => a.href));
    assert.equal(new Set(projectLinks).size, 9, 'Distinct project links');
    for (const name of ['route-arena', 'tokenwatch']) {
      assert.ok(projectLinks.includes('https://github.com/Danush-Aries/' + name), 'Missing ' + name);
    }
    await page.getByRole('button',{name:'Security',exact:true}).click();
    assert.equal(await page.locator('.project:visible').count(),3);
    await page.getByRole('button',{name:'All projects'}).click();
    assert.equal(await page.locator('.project:visible').count(),9);
    await page.setViewportSize({width:390,height:844});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Mobile horizontal overflow');
    await page.getByRole('link',{name:'Student tools',exact:true}).click();
    await page.locator('#task-name').fill('Revision notes');
    await page.locator('#task-date').fill('2027-01-20');
    await page.getByRole('button',{name:'Add assignment'}).click();
    await page.getByRole('checkbox',{name:'Complete Revision notes'}).check();
    await page.reload();
    assert.equal(await page.getByRole('checkbox',{name:'Complete Revision notes'}).isChecked(),true);
    await page.getByRole('button',{name:'Remove Revision notes'}).click();
    assert.equal(await page.locator('#task-list li').count(),0);
    for(const [grade,credits] of [[8,3],[10,1]]){await page.locator('#grade').fill(String(grade));await page.locator('#credits').fill(String(credits));await page.getByRole('button',{name:'Add course'}).click()}
    assert.equal(await page.locator('#gpa').textContent(),'8.50 / 10');
    await page.getByRole('button',{name:'Remove course 2'}).click();
    assert.equal(await page.locator('#gpa').textContent(),'8.00 / 10');
    await page.getByRole('button',{name:'Clear',exact:true}).click();
    assert.equal(await page.locator('#gpa').textContent(),'—');
    await page.locator('#minutes').fill('1');await page.locator('#minutes').press('Tab');
    await page.getByRole('button',{name:'Start',exact:true}).click();
    await page.waitForTimeout(1250);
    assert.notEqual(await page.locator('#clock').textContent(),'01:00');
    await page.getByRole('button',{name:'Pause',exact:true}).click();
    const stopped=await page.locator('#clock').textContent();await page.waitForTimeout(1100);
    assert.equal(await page.locator('#clock').textContent(),stopped);
    await page.getByRole('button',{name:'Reset',exact:true}).click();
    assert.equal(await page.locator('#clock').textContent(),'01:00');
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Student mobile horizontal overflow');
    await page.goto(base+'/immersive/');
    await page.locator('#scene.ready canvas').waitFor({timeout:15000});
    await page.getByRole('button',{name:'03 · Security'}).click();
    assert.ok((await page.locator('#detail-link').getAttribute('href')).endsWith('/mcp-sentinel'));
    await page.getByRole('button',{name:'Pause motion'}).click();
    assert.equal(await page.getByRole('button',{name:'Resume motion'}).getAttribute('aria-pressed'),'true');
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'3D mobile horizontal overflow');
    assert.deepEqual(errors,[],'Unhandled browser errors');
    const fallback=await browser.newPage({reducedMotion:'reduce'});
    await fallback.route('https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js',route=>route.abort());
    await fallback.goto(base+'/immersive/');
    await fallback.getByText('3D unavailable on this device or network.',{exact:false}).waitFor();
    await fallback.getByRole('button',{name:'02 · Software'}).click();
    assert.ok((await fallback.locator('#detail-link').getAttribute('href')).endsWith('/financial-data-analyst'));
    console.log('PASS: static syntax, anchors, project filtering, mobile layout, task persistence, grades, timer, Three.js rendering and network fallback');
  } finally {if(browser)await browser.close();server.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
