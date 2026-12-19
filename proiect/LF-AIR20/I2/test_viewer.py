from playwright.sync_api import sync_playwright
from pathlib import Path
import json
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage','--no-sandbox']);p=b.new_page(viewport={'width':1430,'height':905});err=[];p.on('pageerror',lambda e: (err.append(str(e)),print('ERROR',str(e)[:240])));p.on('console',lambda m:print(m.type,m.text[:120]) if m.type=='error' else None)
 p.goto(Path('K36/ATF-01.html').resolve().as_uri());p.wait_for_function('window.document.getElementById("num").textContent.includes("791")',timeout=30000);p.wait_for_timeout(950)
 print(p.evaluate('''() => [Object.keys(nodes).length,renderer.info.render.triangles,document.body.scrollWidth,document.body.scrollHeight,document.getElementById('stage').clientHeight]'''))
 p.screenshot(path='kviewer.png');
 for w in (500,700):
  r=p.evaluate('''w=>{format(w);let j=LOT['W'+w],mx=0,s=0,low=999; for(let p of j.phases)for(let k of p.keys){let u=k.t1-k.t0;for(let n in k.q0){let q=k.q0[n]+(k.v0[n]||0)*u+(k.a[n]||0)*u*u/2;let val=state(k.t1).q[n];mx=Math.max(mx,Math.abs(q-val))}s++}for(let i=0;i<=200;i++){clock=i*j.duration/200;let st=state(clock);animateMachine(j,st.q);if(!Object.values(nodes).every(m=>isFinite(m.position.x+m.position.y+m.position.z+m.rotation.x)))throw Error('nonfinit');low=Math.min(low,34-st.q.b)}return{w,s,mx,low}}''',w);print(r);assert r['mx']<1e-5 and r['low']==(16 if w==500 else 20)
  p.evaluate('''w=>{format(w);clock=w===500?8.2:12.87;$('cut').checked=true;$('cut').onchange();view('F1 / F2');paint()}''',w);p.wait_for_timeout(380);p.screenshot(path=f'k{w}view.png')
 p.evaluate('''()=>{format(700);$('cut').checked=false;$('cut').onchange();$('explode').value=85;$('explode').oninput();paint()}''');p.wait_for_timeout(450);p.locator('#stage').screenshot(path='kexplode.png');
 p.locator('#mods input').first.uncheck();assert not p.evaluate('modules.Cadru.visible');p.locator('#w5').click();p.locator('#go').click();p.wait_for_timeout(650);print('running',p.evaluate('clock'));assert p.evaluate('clock')>0;assert not err;b.close()
