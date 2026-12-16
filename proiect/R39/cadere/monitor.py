"""Embed recorded section data for offline review. Python 3."""
from pathlib import Path
import json
d = Path(__file__).resolve().parent
sets = {**json.loads((d/'Cadre.json').read_text('utf8')),**json.loads((d/'Limita.json').read_text('utf8'))}
template = '''<!doctype html><html lang="ro"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>LF39-C · Căderea aripii</title>
<style>
*{box-sizing:border-box}body{font:16px/1.5 system-ui,sans-serif;background:#f2f5f6;color:#182d39;margin:4vw auto;max-width:1180px;padding:0 20px}
h1{font-size:clamp(23px,3vw,36px);line-height:1.16;margin:.3em 0}b{color:#235564}button,select{color:#20414b;background:white;font:inherit;border:1px solid #bdcdd2;border-radius:6px;padding:.4em .65em;cursor:pointer}
#play{background:#145264;color:white}header,footer{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:15px 0}
section{padding:1em;background:white;border-radius:10px;border:1px solid #d5e0e3}svg{width:100%;display:block}input{width:100%;accent-color:#14727c}
small{font-size:14px}#metric{font-variant-numeric:tabular-nums;padding:.7em;background:#edf5f5}#message{font-weight:550;margin-top:.7em}
</style>
<body><b>R39-C &nbsp;/&nbsp; Pliere longitudinală &nbsp;·&nbsp; Secțiune 2D</b><h1>Tivul se desprinde înainte de retur?</h1>
<p>Material de 5 mm. Alegeți o lamă și urmăriți firul până la capătul cursei, apoi după 0,30 s de așteptare. Cazurile cu aripa mai lungă simulează un plus de 20 mm la acea margine.</p>
<header><select id="sel" aria-label="Format și secțiune"></select><button id="play">Pornește</button><button id="initial">Intrare</button><button id="max">Capăt avans</button><button id="wait">După 0,30 s</button><button id="last">Final</button></header>
<section>
<b id="time"></b>
<svg viewBox="0 0 1100 245" role="img" aria-label="Secțiune prin lamă și prosop cu poziția calculată a tivului"></svg>
<small><b style="color:#c06c13">━ Prosop</b> &nbsp; <b style="color:#aa2947">● Tiv</b> &nbsp; <b style="color:#007177">━ Lamă activă</b> &nbsp; <b style="color:#6b798f">━ Șabloane</b> &nbsp; <b style="color:#7c5134">━ Primul strat presupus</b> &nbsp; ◦ Linia de pliu reținută</small>
<input id="cursor" type="range" min="0" step="1" aria-label="Moment din simulare">
<div id="metric"></div><div id="message"></div></section>
<p><b>Domeniu.</b> Secțiuni separate ale celor două aripi. Modelul presupune reținerea centrului, iar pentru dreapta un prim pliu plan și imobil. Vederea reprezintă cotele transversale în mm. Alunecarea pe lungime, eliberarea de pe șablon, compresia și interacțiunile dintre toate straturile rămân de verificat. Cazurile de 100 cm cu +20 mm folosesc pasul rafinat. O indicație de risc de recontact privește întreaga cursă, inclusiv intervalele dintre cadre.</p>
<script>
const data=__DATA__,id=n=>document.getElementById(n),sel=id('sel'),slider=id('cursor'),svg=document.querySelector('svg'),play=id('play');
let frames,r,run=null;
for(const [key,val] of Object.entries(data)){const t=val.result;sel.add(new Option(t.W/10+' × '+({500:90,700:140,900:180,1000:200})[t.W]+' cm  /  '+(t.latura==='S'?'Stânga':'Dreapta')+(t.delta?'  /  +20 mm':'  /  Centrat'),key))}
const index=n=>frames.map(f=>f.name).lastIndexOf(n);
function stop(){clearTimeout(run);run=null;play.textContent='Pornește'}
function move(i){stop();slider.value=i;draw()}
function draw(){
 const i=+slider.value,f=frames[i],g=r.W/3-r.c,sign=r.latura==='S'?1:-1,k=1050/(3*g+96),X=x=>550+sign*(x-g/2)*k,Z=z=>192-z*k,p=f.p.at(-1),q=f.above+f.atTip+f.below;
 const rect=(x,z,w,h,color)=>'<rect x="'+Math.min(X(x),X(x+w))+'" y="'+Z(z+h)+'" width="'+w*k+'" height="'+h*k+'" fill="'+color+'"/>';
 const dot=(x,z,a,c)=>'<circle cx="'+X(x)+'" cy="'+Z(z)+'" r="'+a+'" fill="'+c+'"/>';
 let v=rect(g/2-158,-5,316,5,'#b5cad2')+rect(0,0,g,5,'#edc691')+rect(0,5,40,4,'#6b798f')+rect(g-40,5,40,4,'#6b798f');
 if(sign<0)v+=rect(0,9,g,5,'#946243');
 v+=rect(g+36,sign>0?29.5:24.5,377,2.5,'#c6d9db')+rect(f.tip-377,r.Z-2.5,377,2.5,'#007177');
 v+='<polyline stroke-linejoin="round" fill="none" stroke="#dc8926" stroke-width="'+k*5+'" points="'+f.p.map(([x,z])=>X(x)+','+Z(z)).join(' ')+'"/>';
 svg.innerHTML=v+dot(...p,Math.max(4,k*2.7),'#aa2947')+dot(0,2.5,4,'white');
 id('time').textContent=f.name+'   ·   '+f.time.toFixed(2)+' s   ·   cursă '+(f.tip+r.b).toFixed(1)+' / '+r.cursa+' mm';
 id('metric').textContent='Noduri în contact posibil   ·   deasupra '+f.above+'   ·   la vârf '+f.atTip+'   ·   dedesubt '+f.below+'   ·   înălțime tiv '+p[1].toFixed(1)+' mm';
 let warn=r.recontact||!r.revenire_simulata||Math.abs(r.deficit)>10;
 id('message').style.color=warn?'#a02235':'#165966';
 id('message').textContent=(!r.revenire_simulata?'Retur blocat în model.':r.recontact?'Recontact în timpul returului.':Math.abs(r.deficit)>10?'Retur liber în model, tiv în afara țintei.':'Retur liber în secțiunea calculată.')+'   '+(r.revenire_simulata&&!r.recontact?'Eroare absolută la final '+Math.abs(r.deficit).toFixed(2)+' mm.':'Verificați tivul înainte de revenire.');
}
function init(){({frames,result:r}=data[sel.value]);slider.max=frames.length-1;move(index('Avans'))}
function step(){draw();if(+slider.value>=frames.length-1)return stop();const d=frames[+slider.value+1].time-frames[+slider.value].time;
 run=setTimeout(()=>{slider.value=+slider.value+1;step()},Math.max(15,d*1500));}
slider.oninput=()=>move(+slider.value);sel.onchange=init;play.onclick=()=>{if(run)return stop();if(+slider.value===frames.length-1)slider.value=0;play.textContent='Pauză';step()};
id('max').onclick=()=>move(index('Avans'));id('wait').onclick=()=>move(index('Depunere'));id('last').onclick=()=>move(frames.length-1);id('initial').onclick=()=>move(0);init();
</script></body></html>'''
(d/'Monitor.html').write_text(template.replace('__DATA__',json.dumps(sets,separators=(',',':'),ensure_ascii=False)),encoding='utf8')
