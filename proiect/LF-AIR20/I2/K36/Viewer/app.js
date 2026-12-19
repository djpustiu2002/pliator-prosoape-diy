/* Vizualizator local. Coordonatele textile sunt ipoteze cinematice, nu coliziuni sau FEM. */
'use strict';
const $=k=>document.getElementById(k),T=THREE,V=T.Vector3,stage=$('stage'),PI=Math.PI;
let W=700,clock=0,run=false,model,frame=0,activeScene=false,selected,dirty=true,focus='Ansamblu';
const scene=new T.Scene(), camera=new T.PerspectiveCamera(32,1,.005,80),renderer=new T.WebGLRenderer({antialias:true});
renderer.setClearColor(0xedf1f2);renderer.outputEncoding=T.sRGBEncoding;renderer.setPixelRatio(Math.min(1.5,devicePixelRatio));
stage.prepend(renderer.domElement);const orbit=new T.OrbitControls(camera,renderer.domElement);orbit.addEventListener('change',()=>dirty=true);
const ambient=new T.HemisphereLight(0xffffff,0xc3d6e3,.68);scene.add(ambient);
for(let a of [[2,4,2,.88],[-3,1,-3,.48]]){let l=new T.DirectionalLight(0xfffdf5,a[3]);l.position.set(...a);scene.add(l)}
const plane=new T.Plane(new V(-1,0,0),.700),modules={},nodes={},groups={Cadru:'Șasiu',AB:'Mese A și B',DUO:'Țevi DUO',LF:'Reglaj longitudinal',F1:'Portal și presoare F1',C:'Retur C și F2'};
const positions={Ansamblu:[.7,.69,-1.605,1,.72,.72,5.15],Intrare:[.7,.68,-1.845,0,0,1,2.05],Lateral:[.7,.69,-1.845,1,0,0,4.25],Sus:[.7,.7,-1.845,0,1,.00001,4.35],LF:[.7,.93,-1.24,1,1.3,.3,2.6],'F1 / F2':[.7,.80,-2.81,1,.10,.16,1.32]};
function view(key){focus=key;let [a,b,c,x,y,z,w]=positions[key],d=w/Math.min(1.6,camera.aspect)/2/Math.tan(PI*camera.fov/360)*1.16;if(key==='Sus')d=w/2/Math.tan(PI*camera.fov/360)*1.11;if(key==='Intrare')d=Math.max(d,5.1);if(+$('explode').value&&key==='Ansamblu')d*=1.52;orbit.target.set(a,b,c);camera.position.set(x,y,z).normalize().multiplyScalar(d).add(orbit.target);orbit.update();dirty=true}
function resize(){camera.aspect=stage.clientWidth/stage.clientHeight;camera.updateProjectionMatrix();renderer.setSize(stage.clientWidth,stage.clientHeight);view(focus)}
new ResizeObserver(resize).observe(stage);resize();
for(let v in positions){let b=document.createElement('button');b.textContent=v;b.onclick=()=>view(v);$('views').append(b)}
function load(bytes){new T.GLTFLoader().parse(bytes,'',data=>{
 if(model)scene.remove(model);model=data.scene;scene.add(model);$('mods').replaceChildren();
 for(let [id,txt] of Object.entries(groups)){
  const g=modules[id]=model.getObjectByName(id);let count=0;
  g.traverse(o=>{if(o.isMesh){nodes[o.name]=o;o.userData.g=id;count++;o.material=o.material.clone();o.material.color.multiplyScalar(.79);o.material.flatShading=true;o.material.side=T.DoubleSide;}});
  let l=document.createElement('label');l.innerHTML=`<input type="checkbox" checked>${txt}<small>${count}</small>`;l.firstChild.onchange=e=>{g.visible=e.target.checked;dirty=true};$('mods').append(l)
 }
 if(Object.keys(nodes).length!==791)throw Error('Altă revizie GLB');$('num').textContent=' / 791';$('load').className='ready';$('hit').textContent='3.650 × 1.107 × 1.427,5 mm  ·  791 repere';activeScene=true;dirty=true;
},err=>$('hit').textContent='GLB incompatibil: '+err.message)}
$('file').onchange=async e=>load(await e.target.files[0].arrayBuffer());
if(window.MODEL){let bin=atob(window.MODEL);let array=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)array[i]=bin.charCodeAt(i);window.MODEL=null;load(array.buffer)}else $('hit').textContent='Alege modelul GLB din panoul de control.';
let down;renderer.domElement.onpointerdown=e=>down=[e.clientX,e.clientY];renderer.domElement.onclick=e=>{
 if(!model||!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return;
 let r=stage.getBoundingClientRect(),ray=new T.Raycaster();ray.setFromCamera(new T.Vector2((e.clientX-r.left)/r.width*2-1,1-2*(e.clientY-r.top)/r.height),camera);
 let h=ray.intersectObjects(Object.values(nodes)).find(a=>modules[a.object.userData.g].visible&&(!$('cut').checked||a.point.x<=.7));
 if(selected)selected.material.emissive.set(0);selected=h?.object;if(selected)selected.material.emissive.set(0x984618);
 $('hit').textContent=selected?selected.name+'  ·  '+groups[selected.userData.g]:'Clic pe piesă pentru ID-ul din BOM';dirty=true
};
function state(t){let job=LOT['W'+W],list=job.phases,p=list.find(a=>a.t1>t)||list.at(-1),k=p.keys.find(a=>a.t1>t)||p.keys.at(-1),u=Math.max(0,Math.min(k.t1,t)-k.t0),q={};for(let key in k.q0)q[key]=k.q0[key]+(k.v0[key]||0)*u+(k.a[key]||0)*u*u/2;return {p,q,job}}
const mm=(x,y,z)=>new V(x/1000,z/1000,-y/1000),axisX=new V(1,0,0);
function pivot(o,y,z,a){const c=mm(0,y,z);o.position.sub(c).applyAxisAngle(axisX,a).add(c);o.rotateX(a)}
const cloth=new T.Group();scene.add(cloth);let pads=[];const clamp=x=>Math.max(0,Math.min(x,1));
function pad(i,x,y,z,s,d,h,angle=0,ax='z',color=0xf6bd60){if(s<.01||d<.01||h<.01)return;let o=pads[i];if(!o){o=pads[i]=new T.Mesh(new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({roughness:1}));cloth.add(o)}o.visible=true;o.scale.set(s/1000,h/1000,d/1000);o.rotation.set(0,0,0);o.rotation[ax]=angle;o.position.copy(mm(x,y,z));o.material.color.set(color).convertSRGBToLinear()}
function fabric(job,q){
 pads.forEach(o=>o.visible=false);cloth.visible=$('textile').checked&&!+$('explode').value;
 const {L,t3,t6,phases}=job,H=L/2,g=W/3-10,wing=(W-g)/2,h=t3/3,front=95+q.A,y0=front-L,high=[0,0,0,0];
 const fraction=key=>{const p=phases.find(e=>e.phase===key);return clamp((clock-p.t0)/(p.t1-p.t0))};
 const lift=(lo,hi,y)=>clamp((hi-y+12)/24)*clamp((y-lo+12)/24);
 if(q.p<.001){
  const inHand=Math.min(1000,Math.max(0,-y0)),y=front-H+inHand/2;
  // Alimentarea progresivă este ghidată de operator în afara cadrului, fără model de mâini.
  const proj=Math.min(470,inHand),angle=Math.acos(Math.min(1,proj/(inHand||1)));
  pad(7,700,y0+inHand-proj/2,950+h/2-inHand*Math.sin(angle)/2,W,inHand,h,angle,'x');
  pad(0,700,y,950+h/2,g,L-inHand,h);
  for(let j=0;j<2;j++){
   let sign=j?1:-1,u=fraction(j?'LF_D':'LF_S'),a=PI*u;
   pad(j+1,700+sign*(g+wing*Math.cos(a))/2,y,950+h/2+wing*Math.sin(a)/2+(j+1)*h*u,wing,L-inHand,h,sign*a,'z',j?0xec8157:0xf6a742);
  }
  high[0]=t3*lift(y0,front,2730);high[1]=t3*lift(y0,front,2890);return high;
 }
 // Racordul de la fiecare tangentă la pachetul vertical este o coardă grafică.
 let p=q.p,b=q.b,mid=2810-b/2,d=q.A-(2810+H-95),flat=Math.max(0,H-48.5-d);
 let top=Math.min(950,Math.max(550,950-Math.max(0,p-H))),low=Math.max(950-p,550);
 if(p>=H)top=Math.min(top,918.5);
 for(let j=0;j<2;j++){
  let sign=j?1:-1,Y=j?2858.5-b:2761.5;
  pad(j,700,Y+sign*flat/2,950+t3/2,g,flat,t3);
  let nipY=mid+sign*(t3/2+2*clamp((950-q.z)/30)),nipZ=Math.max(918.5,low)+t3/2;
  let u=clamp((H-d)/48.5),dy=(nipY-Y)*u,dz=(nipZ-950-t3/2)*u;
  pad(j+2,700,nipY-dy/2,nipZ-dz/2,g,Math.hypot(dy,dz),t3,Math.atan2(dz,dy),'x');
  high[j]=t3*clamp((flat-(j?31.5+b:31.5)+12)/24);
 }
 const yc=2800,zt=Math.min(top,918.5+t3/2),zb=low;
 if(zt>zb){let dy=(yc-mid)*clamp((950-p<550?1:p/400)),dz=zb-zt;
  pad(4,700,mid+dy/2,(zt+zb)/2,g,Math.hypot(dy,dz),t6,Math.atan2(dz,dy),'x');}
 // O singură jumătate întoarsă pe C pentru W500. Două tronsoane suprapuse la W700.
 if(p>=400){
  const l=yc-q.r,r=W===700?yc+q.i-q.r:l+Math.min(q.r,H),r2=l+Math.min(q.r,350);
  const lower=(idx,beg,end,z,col)=>{let a=Math.max(20,beg);pad(idx,700,(a+end)/2,z,g,end-a,t6,0,'x',col)};
  lower(5,l,r,550+t6/2,0xf3ae48);if(W===700)lower(6,l,r2,550+t6*1.5,0xe27d43);
  for(let j=0;j<2;j++){let y=j?2920:2718;high[j+2]=t6*(lift(l,r,y)+(W===700?lift(l,r2,y):0))}
 }
 return high;
}
const displacement={Cadru:[0,-.65,0],C:[0,-.23,.10],AB:[0,.12,0],LF:[0,1.02,.12],DUO:[-.73,.54,.04],F1:[.26,.83,-.32]};
function animateMachine(job,q){
 const heights=fabric(job,q);if(!activeScene)return;
 let f=+$('explode').value/100;
 for(let key in modules)modules[key].position.set(...displacement[key]).multiplyScalar(f);
 let ang=[];
 for(let [i,y,z,py,pz,sg,travel] of [[0,2730,981,2590,1011,1,q.A],[1,2890,981,3030,1011,-1,q.B-q.b],[2,2718,581,2578,550,1,q.C],[3,2920,581,3060,550,-1,q.C]]){
  let h=heights[i],dz=z-pz,a=sg*(Math.asin((dz+h)/Math.hypot(140,dz))-Math.atan2(dz,140));
  let change=(y-py)*(Math.cos(a)-1)-dz*Math.sin(a);ang.push([py,pz,a,y,z,(travel-change)/31-a]);
 }
 for(let [id,o] of Object.entries(nodes)){
  o.position.set(0,0,0);o.rotation.set(0,0,0);
  if(id.startsWith('F1_Z_'))o.position.y=(q.z-1010)/1000;
  if(W===500&&id.startsWith('LFM_I2_'))o.position.x=id.startsWith('LFM_I2_S_')?1/30:id.startsWith('LFM_I2_D_')?-1/30:0;
  let k=id.match(/^(?:F1|C)_(21|22|31|32)_mob_(rot_)?/);
  if(k){let [py,pz,a,y,z,rot]=ang[['21','22','31','32'].indexOf(k[1])];if(k[2])pivot(o,y,z,rot);pivot(o,py,pz,a)}
  k=id.match(/^([AB])_T([1-4])_/);
  if(k&&/(Tambur|_Fus|_Opritor|_Surub|_Pana)$/.test(id)){let ix=+k[2]-1,t=k[1],ya=t==='A'?[95,2761.5,2761.5,95]:[2858.5,3595,3595,2858.5];pivot(o,ya[ix],ix<2?918.5:735,-q[t]/30.75)}
  if(id.startsWith('B_'))o.position.z+=q.b/1000;
  if(id.startsWith('C_Nas_rot_')||id.startsWith('C_Motor_rot_'))pivot(o,id.startsWith('C_Nas_')?95:3400,518.5,-q.C/30.75);
  if(/^C_Retur[12]_rot_/.test(id))pivot(o,id.startsWith('C_Retur1')?1100:2600,467,q.C/20);
 }
}
const tags={intrare:'Intrare',LF:'LF',transfer:'Spre F1',F1:'F1',predare:'Spre C',F2:'F2',direct:'Direct',evacuare:'Ieșire'};
function play(v){run=v;$('go').textContent=v?'Pauză':'Redare'}
function format(w){W=w;play(false);clock=0;const job=LOT['W'+W];$('seek').max=job.duration;$('phases').replaceChildren();
 for(let a of [500,700])$('w'+(a/100)).classList.toggle('on',W===a);
 $('mode').textContent=W===700?'F1 + F2 · inversare C':'F1 · retur direct fără J40';
 for(let g of new Set(job.phases.map(v=>v.group))){let b=document.createElement('button');let p=job.phases.find(v=>v.group===g);b.textContent=tags[g];b.dataset.group=g;b.style.flex='1 1 0';b.onclick=()=>{play(false);clock=p.t0;dirty=true};$('phases').append(b)}dirty=true;
}
$('w5').onclick=()=>format(500);$('w7').onclick=()=>format(700);$('reset').onclick=()=>format(W);
$('go').onclick=()=>{if(clock>=LOT['W'+W].duration)clock=0;play(!run)};
$('seek').oninput=e=>{play(false);clock=+e.target.value;dirty=true};$('explode').oninput=()=>{view('Ansamblu');dirty=true};$('textile').onchange=()=>dirty=true;
$('cut').onchange=()=>{renderer.clippingPlanes=$('cut').checked?[plane]:[];dirty=true};
function paint(){const {p,q,job}=state(clock);animateMachine(job,q);
 const n=x=>x.toFixed(1).replace('.',',');$('phase').textContent=p.phase.toLowerCase().replaceAll('_',' ')+ (p.jet?' · aer '+p.jet:'');
 $('seek').value=clock;$('time').textContent=n(clock)+' / '+n(job.duration)+' s';
 for(let b of $('phases').children)b.classList.toggle('on',p.group===b.dataset.group);
 $('coords').textContent=`Rost ${n(34-q.b)} mm  ·  Lamă Z ${n(q.z)}  ·  A ${n(q.A)}  ·  B ${n(q.B)}  ·  C ${n(q.C)} mm  ·  Pachet LF / F1 : ${job.t3} / ${job.t6} mm`;
 renderer.render(scene,camera);dirty=false;
}
function tick(t){if(run&&activeScene){clock=Math.min(LOT['W'+W].duration,clock+(t-frame)/1000*Number($('speed').value));if(clock>=LOT['W'+W].duration)play(false);dirty=true}frame=t;if(dirty)paint();requestAnimationFrame(tick)}
format(700);requestAnimationFrame(tick);
