"""Regresie HTML din fișier local; compară starea de redare cu flux.py, inclusiv suprapunerea a două articole."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,csv,hashlib
D=Path(__file__).resolve().parent;V=D/'.control';V.mkdir(exist_ok=True);html=D/'ATF-01-K36R.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage','--no-sandbox']);p=b.new_page(viewport={'width':1500,'height':950});err=[];p.on('pageerror',lambda e:(err.append(str(e)),print(str(e)[:240],flush=True)))
 p.on('console',lambda m:err.append(m.text[:800]) if m.type=='error' else None)
 p.goto(html.as_uri(),timeout=90000);p.wait_for_function('document.getElementById("num").textContent.includes("1065")',timeout=55000);p.wait_for_timeout(800)
 info=p.evaluate('''()=>({piese:Object.keys(nodes).length,triunghiuri:renderer.info.render.triangles,grupe:Object.keys(modules),latime:document.body.scrollWidth,inaltime:document.body.scrollHeight})''');print(info,flush=True);assert info['piese']==1065 and len(info['grupe'])==7
 info['benzi_marcate']=p.evaluate('()=>Object.values(nodes).filter(o=>o.material.hasOwnProperty("onBeforeCompile")).length')
 assert info['benzi_marcate']==38, info
 p.screenshot(path=V/'ansamblu.png',full_page=True)
 for w in (500,700):
  nw=p.evaluate('w=>{format(w);let lf=Object.keys(lfMesh);let ts=Object.values(nodes).reduce((a,v)=>a+v.geometry.index.count/3,0);return [lf.length,ts,lf.every(id=>nodes[id].geometry===lfMesh[id][w])] }',w)
  assert nw==[177,json.loads((D/('GLB_W500.json' if w==500 else 'GLB.json')).read_text())['triunghiuri'],True],nw
  trace=[[float(row[x]) for x in ['s','E','A','B','C','h31','h32']] for row in csv.DictReader((D/f'Control/Trasa{w}.csv').open(),delimiter=';')]
  r=p.evaluate('''([w,trace])=>{format(w);let j=LOT['W'+w],mx=0,low=999,both=0,overlap=0,ready=0,articles=new Set();
  for(let [s,...expected] of trace){let {q}=local(s);q.t=s;q.ix=0;let h=fabric(j,q),dt=s-j.E_brake,u=Math.max(0,Math.min(1/3,dt)),e=dt<=0?q.A:j.L+220+500*u-750*u*u,vals=[e,q.A,q.B,q.C,h[2],h[3]];for(let k=0;k<6;k++)mx=Math.max(mx,Math.abs(expected[k]-vals[k]));if(h[2]&&h[3])both++}
  let rev=0,tail=0; for(let [s,e,a,b,c,h31,h32] of trace){let q=state(s).q;let H=fabric(j,q);if(q.ix&&q.prev){if(!pads[9]?.visible&&q.prev.r<2750)throw Error('evacuare lipsă');tail++}
   if(Math.abs(q.globalC-c)>.003||Math.abs(H[2]-h31)>.003||Math.abs(H[3]-h32)>.003)throw Error('decalaj între articole la '+s);
   if(q.vC>200)rev++;if((H[2]>0||H[3]>0)&&Math.abs(q.vC)>300.1)throw Error('C accelerează sub presă la '+s);}
  if(!tail||(rev>0)!==(w===700))throw Error('inversare/evacuare');
  for(let i=0;i<=650;i++){clock=i*j.finish/650;let st=state(clock);animateMachine(j,st.q);if(phaseMM.C.value!==st.q.globalC||phaseMM.E.value!==st.q.totalE)throw Error("fază");articles.add(st.q.ix);if(st.q.prev&&pads[9]?.visible)overlap++;if(pads[8]?.visible)ready++;
   if(!Object.values(nodes).every(m=>isFinite(m.position.x+m.position.y+m.position.z+m.rotation.x)))throw Error('nonfinit');low=Math.min(low,34-st.q.b)}return {w,mostre:trace.length,mx,low,both,overlap,ready,tail,rev,articole:articles.size}}''',[w,trace]);print(r,flush=True);r.update(triunghiuri_CAD=nw[1],geometrii_LF=nw[0]);info[str(w)]=r
  assert r['mx']<.003 and abs(r['low']-(16 if w==500 else 20))<.001 and r['ready']>0 and r['overlap']>0 and r['articole']==3 and bool(r['both'])==(w==700)
 for nm,cam,ts,cut in [('punte','Punte E–A',.48,True),('lama','F1 / F2',9.31,True),('presor','Presoare C',13.17,True),('lot','Lateral',15.2,True),('evacuare','Ansamblu',13.6,False)]:
  p.evaluate('''([cam,ts,cut])=>{format(700);clock=ts;$('cut').checked=cut;$('cut').onchange();view(cam);paint()}''',[cam,ts,cut]);p.wait_for_timeout(320);p.screenshot(path=V/(nm+'.png'),full_page=True)
 p.evaluate("()=>{format(500);clock=8.85;view('F1 / F2');$('cut').checked=true;$('cut').onchange();paint()}");p.wait_for_timeout(220);p.screenshot(path=V/'W500.png',full_page=True)
 assert p.evaluate("()=>{$('explode').value='80';paint();let ok=modules.E.position.z>.5&&!cloth.visible;$('explode').value=0;paint();return ok&&cloth.visible}")
 p.locator('#mods input').first.uncheck();assert not p.evaluate('modules.Cadru.visible');p.locator('#w5').click();p.locator('#go').click();p.wait_for_timeout(1300);assert p.evaluate('clock')>0;assert not err,err[:2];b.close()
 info.update(html_sha256=hashlib.sha256(html.read_bytes()).hexdigest(),erori=err);(D/'TestHTML.json').write_text(json.dumps(info,indent=2)+'\n')
