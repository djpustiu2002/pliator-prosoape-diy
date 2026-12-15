<!doctype html><html lang="ro"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>R38 · Pliul longitudinal</title>
<style>
*{box-sizing:border-box}body{background:#edf3f5;color:#182f42;margin:0;font:16px/1.5 system-ui,sans-serif}main{max-width:1180px;margin:auto;padding:28px 20px}h1{font-size:clamp(23px,3vw,34px);line-height:1.2;margin:.35em 0}small,.muted{color:#456175}strong,b,small{font-weight:650}small{font-size:13px;letter-spacing:1.2px;text-transform:uppercase}section{border:1px solid #d5dfe6;background:white;padding:20px;border-radius:14px;margin-top:16px}nav,.flex,.legend{display:flex;align-items:center;gap:12px;flex-wrap:wrap}nav{margin-top:22px}button,select{background:white;border:1px solid #aebfcd;border-radius:7px;color:inherit;padding:9px 14px;font:inherit;cursor:pointer}button[aria-pressed=true],button#run{color:#fff;background:#123d5e;border-color:#123d5e}button:focus-visible{outline:3px solid #ffbd52}input{accent-color:#086d74;cursor:pointer}svg{display:block;width:100%;margin:12px auto}.flex{justify-content:space-between}.legend{font-size:14px}.legend i{display:inline-block;width:14px;height:7px;margin-right:6px;border-radius:2px}.rule{margin:12px 0;border-top:1px solid #e6eced}#slide{flex:1;min-width:120px}.data{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;font-size:14px}.data b{font-size:22px;display:block;font-variant-numeric:tabular-nums}p{margin:6px 0}.note{border-left:4px solid #d18128;padding:8px 16px;background:#fff7e9;margin-top:17px}label{font-weight:600}output{font-variant-numeric:tabular-nums}#state{color:#067367}#warn{font-weight:600}
</style>
<main><small>R38 &nbsp; / &nbsp; Stația 29 &nbsp; / &nbsp; Studiu digital</small><h1>Pliul longitudinal în două mișcări</h1>
<p class=muted>Secțiune transversală prin zona de pliere. Material centrat, strat de 5 mm. F1 și F2 sunt suspendate.</p>
<nav id=choices aria-label="Dimensiune în centimetri"></nav>
<section><div class=flex><strong id=state></strong><output id=stamp></output></div>
<svg xmlns="http://www.w3.org/2000/svg" id=scene viewBox="0 0 1080 320" role="img" aria-label="Două rampe, două șabloane și traseul textilei în timpul cursei lamei"></svg>
<div class=legend><span><i style="background:#c05413"></i>Prosop</span><span><i style="background:#1255ae"></i>Lamă activă</span><span><i style="background:#112e46"></i>Șabloane</span><span><i style="background:#00867c"></i>Benzi laterale</span><span><i style="background:#9daab3"></i>Reazeme</span></div>
<div class=rule></div>
<div class=flex><button id=run>Pornește</button><button id=back>Stânga</button><button id=next>Dreapta</button><input id=slide type=range min=0 step=1 aria-label="Poziție în ciclu"><select id=rate aria-label="Viteză"><option value=.5>0,5 ×</option><option value=1 selected>1 ×</option><option value=2>2 ×</option></select></div>
<div class=rule></div><div class=data id=results></div><p class=muted>La tiv, plus indică lipsă de acoperire, minus indică depășirea liniei opuse.</p></section>
<section><strong>Ce se întâmplă dacă prosopul intră strâmb?</strong>
<div class=flex><label for=offset>Deplasare laterală</label><input id=offset type=range min=-20 max=20 step=1 value=20><output id=offval></output>
<label for=yaw>Rotire</label><input id=yaw type=range min=-1 max=1 step=.1 value=1><output id=rotval></output></div>
<p id=warn></p><p class=muted>Calcul separat pentru capetele piesei de lățime nominală. Reglajele de aici nu modifică animația.</p></section>
<div class=note><b>Limita simulării</b><p>Fiecare aripă se calculează separat. La a doua trecere, prima aripă este idealizată ca un strat plat. Linia centrală și aripa în așteptare sunt repere schematice. Modelul pornește cu materialul deja așezat. Intrarea tivului, contactul pe lungime, autointersecția, tracțiunea și eliberarea de pe șabloane cer confirmare.</p></div>
</main><script>
const data=/*DATA*/;
const el=id=>document.getElementById(id),sizes={500:900,700:1400,900:1800,1000:2000};
let w=500,idx=0,frames=[],cut=0,playing=false,then=0;
const fmt=(x,k=1)=>Number(x).toFixed(k).replace('.',',');
function choose(v){
 w=v;playing=false;idx=0;then=0;
 const a=data.frames[w+'S'],b=data.frames[w+'D'];cut=a.length;frames=[...a,...b];el('slide').max=frames.length-1;
 for(const n of el('choices').children)n.setAttribute('aria-pressed',String(n.value==w));
 const s=data.settings[w];el('results').innerHTML=[['Între linii',fmt(s.g)],['Cursă activă',fmt(s.cursa)],['Tiv stâng',fmt(s.eroare_S,2)],['Tiv drept',fmt(s.eroare_D,2)]].map(([l,x])=>'<div>'+l+'<b>'+x+' mm</b></div>').join('');
 draw();alignment();
}
function draw(){
 const s=data.settings[w],f=frames[idx],left=idx<cut,sc=1010/(w+120),map=x=>540+x*sc,up=z=>245-z*sc;
 let out='';
 const rect=(a,b,z,h,c)=>{out+='<rect x="'+map(Math.min(a,b))+'" y="'+up(z+h)+'" width="'+(Math.abs(b-a)*sc)+'" height="'+Math.max(.9,h*sc)+'" fill="'+c+'"/>'};
 const line=(pts,c,t=.8)=>{out+='<polyline stroke="'+c+'" stroke-linecap="round" stroke-linejoin="round" fill="none" stroke-width="'+t+'" points="'+pts.map(([x,z])=>map(x)+','+up(z)).join(' ')+'"/>'};
 const label=(x,y,title)=>{out+='<text x="'+map(x)+'" y="'+y+'" font-size="16" text-anchor="middle" fill="#455d70">'+title+'</text>'};
 for(let a=-Math.floor(w/200)*100;a<=w/2;a+=100){line([[a,-16],[a,115]],'#e4ecef');label(a,294,a)}
 for(let z=0;z<=100;z+=25)line([[-w/2-34,z],[w/2+34,z]],'#e4ecef');
 const g=s.g,edge=w===500?163:196;
 rect(-187,187,-5,3,'#9daab3');
 for(const k of [-1,1]){
  const F=k*g/2;
  rect(6*k,158*k,-2,2,'#386671');
  rect(k*edge,k*(edge+396),45.6,3,'#9daab3');rect(k*(edge+4),k*(edge+29),48.6,1.4,'#00867c');
  rect(F,F-k*40,5,4,'#112e46');
  const active=k===(left?-1:1),a=active?f.tip:-(w===500?40:32);
  rect(F-k*a,F-k*a+k*377,k===-1?28.6:37.1,2.5,active?'#1255ae':'#90b6d8');
  if(active)line(f.p.map(([x,z])=>[F-k*x,z]),'#c05413',5*sc);
  else if(left)line(data.frames[w+'D'][0].p.map(([x,z])=>[F-x,z]),'#dc9a66',5*sc);
  else line([[-g/2,2.5],[-g/2-4,6],[-g/2,11.5],[g/2,11.5]],'#dc9a66',5*sc);
 }
 line([[-g/2,2.5],[g/2,2.5]],'#c05413',5*sc);
 label(0,32,'X față de axa mașinii · mm');
 el('scene').innerHTML=out;el('slide').value=idx;el('run').textContent=playing?'Pauză':'Pornește';
 el('state').textContent=(left?'1 / Stânga · ':'2 / Dreapta · ')+f.name;
 el('stamp').textContent='Timp local '+fmt(f.time,2)+' s';
}
function alignment(){
 let d=+el('offset').value,y=+el('yaw').value,a=y*Math.PI/180;
 const err=Math.abs(d)+sizes[w]*Math.abs(Math.sin(a))/2+w*(1-Math.cos(a))/2;
 el('offval').textContent=d+' mm';el('rotval').textContent=fmt(y)+'°';
 el('warn').textContent='Abatere ideală până la '+fmt(err,2)+' mm. '+(err>3?'Reașezare înainte de pliu.':'În bugetul geometric de 3 mm. Verifică și lățimea reală.');
}
for(let n in sizes){let b=document.createElement('button');b.value=n;b.textContent=n/10+' × '+sizes[n]/10+' cm';b.onclick=()=>choose(+n);el('choices').append(b)}
el('run').onclick=()=>{playing=!playing;if(idx===frames.length-1)idx=0;then=0;draw()};
function jump(i){idx=i;playing=false;draw()}
el('slide').oninput=e=>jump(+e.target.value);el('next').onclick=()=>jump(cut);el('back').onclick=()=>jump(0);
el('offset').oninput=el('yaw').oninput=alignment;
function tick(t){if(playing){if(!then)then=t;let limit=frames[idx+1]?.time-frames[idx].time;
 if(t-then>=1000*(limit>0?limit:.3)/Number(el('rate').value)){idx++;then=t;if(idx>=frames.length-1)playing=false;draw()}}
 requestAnimationFrame(tick)}
choose(500);requestAnimationFrame(tick);
</script></html>