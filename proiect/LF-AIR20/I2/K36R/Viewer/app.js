/* Vizualizator local. Coordonatele textile sunt ipoteze cinematice, nu coliziuni sau FEM. */
'use strict';
const $=k=>document.getElementById(k),T=THREE,V=T.Vector3,stage=$('stage'),PI=Math.PI;
let W=700,clock=0,run=false,model,frame=0,activeScene=false,selected,dirty=true,focus='Ansamblu';
const scene=new T.Scene(), camera=new T.PerspectiveCamera(32,1,.005,80),renderer=new T.WebGLRenderer({antialias:true});
renderer.setClearColor(0xedf1f2);renderer.outputEncoding=T.sRGBEncoding;renderer.setPixelRatio(Math.min(1.5,devicePixelRatio));
stage.prepend(renderer.domElement);const orbit=new T.OrbitControls(camera,renderer.domElement);orbit.addEventListener('change',()=>dirty=true);
const ambient=new T.HemisphereLight(0xffffff,0xc3d6e3,.68);scene.add(ambient);
for(let a of [[2,4,2,.88],[-3,1,-3,.48]]){let l=new T.DirectionalLight(0xfffdf5,a[3]);l.position.set(...a);scene.add(l)}
const plane=new T.Plane(new V(-1,0,0),.700),modules={},nodes={},groups={Cadru:'Șasiu',E:'Alimentare E',AB:'Mese A și B',DUO:'Țevi DUO',LF:'Reglaj longitudinal',F1:'Portal și presoare F1',C:'Retur C și F2'};
const positions={Ansamblu:[.7,.66,-.99,1,.76,.61,5.92],Intrare:[.7,.72,-1.10,0,0,1,2.85],Lateral:[.7,.70,-1.0125,1,0,0,5.48],Sus:[.7,.7,-1.0125,0,1,.00001,5.61],LF:[.7,.93,-1.24,1,1.3,.3,2.6],'F1 / F2':[.7,.78,-2.81,1,.08,.04,1.08],'Punte E–A':[.7,.916,-.062,1,.03,.01,.31],'Presoare C':[.7,.60,-2.81,1,.02,0,.85]};
function view(key){focus=key;let [a,b,c,x,y,z,w]=positions[key],d=w/Math.min(1.6,camera.aspect)/2/Math.tan(PI*camera.fov/360)*1.16;if(key==='Sus')d=w/2/Math.tan(PI*camera.fov/360)*1.11;if(key==='Intrare')d=Math.max(d,6.5);if(+$('explode').value&&key==='Ansamblu')d*=1.52;orbit.target.set(a,b,c);camera.position.set(x,y,z).normalize().multiplyScalar(d).add(orbit.target);orbit.update();dirty=true}
function resize(){camera.aspect=stage.clientWidth/stage.clientHeight;camera.updateProjectionMatrix();renderer.setSize(stage.clientWidth,stage.clientHeight);view(focus)}
new ResizeObserver(resize).observe(stage);resize();
for(let v in positions){let b=document.createElement('button');b.textContent=v;b.onclick=()=>view(v);$('views').append(b)}
// Marcaje grafice de sens pe ramurile utile, în mm de fibră. Nu modifică geometria GLB.
const lfMesh={},phaseMM={E:{value:0},A:{value:0},B:{value:0},C:{value:0}};
function markBelt(id,o){
 const band=id.match(/^([EAB])_Banda_\d+$/), mp=id.match(/^C_(31|32)_mob_Banda$/);
 if(!band&&!mp&&id!=='C_Covor_440')return;
 const key=band?band[1]:'C',group=mp?mp[1]:key;
 let mode={E:'if(y>-1585.&&y<28.&&(z>948.4||z<888.6)){s=z>900.?y:-y;useMark=1.;}',
 A:'if(y>95.&&y<2761.5&&z>948.4){s=y;useMark=1.;}else if(y>2791.4&&z>735.&&z<918.5){s=-z;useMark=1.;}else if(y>207.&&y<2608.5&&abs(z-794.25)<.8){s=-y;useMark=1.;}',
 B:'if(y>2858.5&&y<3595.&&z>948.4){s=y;useMark=1.;}else if(y<2828.6&&z>735.&&z<918.5){s=z;useMark=1.;}else if(y>2924.5&&y<3479.&&abs(z-777.25)<.8){s=-y;useMark=1.;}',
 C:'if(y>95.&&y<3400.&&z>548.4){s=y;useMark=1.;}'}[key];
 if(mp)mode=`float u=y-${MOT.C[group].centru_YZ[0].toFixed(6)};pitch=44.;if(abs(u)<82.&&z>617.3){s=-u;useMark=1.;}else if(abs(u)<86.&&z<604.2){float a=min(abs(u),11.996);s=sign(u)*(21.4*asin(a/21.4)+(abs(u)-a)/0.8281);useMark=1.;}`;
 const m=o.material;m.customProgramCacheKey=()=>group;
 m.onBeforeCompile=shader=>{
   shader.uniforms.travelMM=phaseMM[key];
   shader.vertexShader='varying vec2 beltYZ;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nbeltYZ=vec2(-position.z,position.y)*1000.;');
   shader.fragmentShader='varying vec2 beltYZ;uniform float travelMM;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    {float y=beltYZ.x,z=beltYZ.y,s=0.,pitch=168.,useMark=0.;${mode}
     float ink=1.-smoothstep(.02,.045,abs(fract((s-travelMM)/pitch)-.5));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.75,.92,.88),.38*useMark*ink);}`);
 };
}
function encoded(a){const s=atob(a),ar=new Uint8Array(s.length);for(let i=0;i<s.length;i++)ar[i]=s.charCodeAt(i);return ar.buffer}
function switchLF(){for(const [id,pair] of Object.entries(lfMesh))nodes[id].geometry=pair[W]}
function load(bytes){new T.GLTFLoader().parse(bytes,'',data=>{
 if(model)scene.remove(model);model=data.scene;scene.add(model);$('mods').replaceChildren();
 for(let [id,txt] of Object.entries(groups)){
  const g=modules[id]=model.getObjectByName(id);let count=0;
  g.traverse(o=>{if(o.isMesh){nodes[o.name]=o;o.userData.g=id;count++;o.material=o.material.clone();o.material.color.multiplyScalar(.79);o.material.flatShading=true;o.material.side=T.DoubleSide;}});
  let l=document.createElement('label');l.innerHTML=`<input type="checkbox" checked>${txt}<small>${count}</small>`;l.firstChild.onchange=e=>{g.visible=e.target.checked;dirty=true};$('mods').append(l)
 }
 for(const [n,o] of Object.entries(nodes))markBelt(n,o);
 if(!window.LF500&&!Object.keys(lfMesh).length){$('w5').disabled=true;$('w5').title='Pentru W500 folosiți HTML-ul autonom cu ambele geometrii.';format(700)}
 if(window.LF500){for(const [id,[pos,idx]] of Object.entries(window.LF500)){
   const d=new T.BufferGeometry();d.setAttribute('position',new T.BufferAttribute(new Float32Array(encoded(pos)),3));d.setIndex(new T.BufferAttribute(new Uint32Array(encoded(idx)),1));d.computeBoundingSphere();lfMesh[id]={500:d,700:nodes[id].geometry};
 }window.LF500=null;switchLF()}
 if(Object.keys(nodes).length!==1065)throw Error('Altă revizie GLB');$('num').textContent=' / 1065';$('load').className='ready';$('hit').textContent='5.315 × 1.107 × 1.427,5 mm  ·  1065 repere';activeScene=true;dirty=true;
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
function local(t){let job=LOT['W'+W],list=job.phases,p=list.find(a=>a.t1>t)||list.at(-1),k=p.keys.find(a=>a.t1>t)||p.keys.at(-1),u=Math.max(0,Math.min(k.t1,t)-k.t0),q={};for(let key in k.q0)q[key]=k.q0[key]+(k.v0[key]||0)*u+(k.a[key]||0)*u*u/2;return {p,q,job}}
const mm=(x,y,z)=>new V(x/1000,z/1000,-y/1000),axisX=new V(1,0,0);
function pivot(o,y,z,a){const c=mm(0,y,z);o.position.sub(c).applyAxisAngle(axisX,a).add(c);o.rotateX(a)}
const cloth=new T.Group();scene.add(cloth);let pads=[];const clamp=x=>Math.max(0,Math.min(x,1));
function pad(i,x,y,z,s,d,h,angle=0,ax='z',color=0xf6bd60){if(s<.01||d<.01||h<.01)return;let o=pads[i];if(!o){o=pads[i]=new T.Mesh(new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({roughness:1,side:T.DoubleSide}));cloth.add(o)}o.visible=true;o.scale.set(s/1000,h/1000,d/1000);o.rotation.set(0,0,0);o.rotation[ax]=angle;o.position.copy(mm(x,y,z));o.material.color.set(color).convertSRGBToLinear()}
function state(time){
 const job=LOT['W'+W],ix=Math.min(2,Math.floor(time/job.pitch)),t=time-job.starts[ix],{p,q}=local(t),last=local(job.duration).q;
 const dt=t-job.E_brake,u=Math.max(0,Math.min(1/3,dt));q.E=dt<=0?q.A:job.L+220+500*u-750*u*u;
 q.t=t;q.ix=ix;q.prev=ix&&t+job.pitch<job.duration?local(t+job.pitch).q:null;
 q.globalC=q.C+ix*last.C+(q.prev?q.prev.C-last.C:0);
 const tc=t+(q.prev?job.pitch:0),eps=.00001;q.vC=(local(tc).q.C-local(Math.max(0,tc-eps)).q.C)/eps;
 q.totalA=q.A+ix*last.A;q.totalB=q.B+ix*last.B;q.totalE=q.E+ix*(job.L+220+500/6);
 return {p,q,job};
}
function ramp(k,seg){let x=MOT.C[k],h=0,a=34.09406924322053*PI/180;
 for(let i=0;i<16;i++){
  let y=x.pivot_YZ[0]+x.semn_osc_X*Math.sqrt(32400-(h-28)**2),n=0;
  for(let [l,r,z] of seg){let d=Math.max(l-y,y-r,0);
   let gap=d<=21.8*Math.sin(a)?21.8-Math.sqrt(21.8**2-d*d):d<82+7.8*Math.sin(a)?d*Math.tan(a)-21.8*(1/Math.cos(a)-1):d<=89.8?60.4-Math.sqrt(Math.max(0,7.8**2-(d-82)**2)):9999;
   n=Math.max(n,z-gap)}if(Math.abs(n-h)<1e-6)return n;h=n;
 }return h;
}
function lowerPack(job,q,i,high){
 if(q.p<400-1e-6)return;
 let {t6,L}=job,l=2800-q.r,r=l+(W===700?q.i:Math.min(L/2,q.r)),r2=l+Math.min(q.r,350),g=job.g;
 const piece=(ix,beg,end,z,col)=>{let a=Math.max(20,beg);pad(ix,700,(a+end)/2,z,g,end-a,t6,0,'x',col)};
 piece(i,l,r,550+t6/2,0xf3ae48);let parts=[[l,r,t6]];
 if(W===700&&q.r>1e-7){piece(i+1,l,r2,550+1.5*t6,0xe27d43);parts.push([l,r2,job.t12])}
 high[2]=ramp('31',parts);high[3]=ramp('32',parts)
}
function fabric(job,q){
 pads.forEach(o=>o.visible=false);cloth.visible=$('textile').checked&&!+$('explode').value;
 const {L,t3,t6,phases}=job,H=L/2,g=W/3-10,wing=(W-g)/2,h=t3/3,front=-105+q.A,y0=front-L,high=[0,0,0,0];
 const fraction=key=>{const p=phases.find(e=>e.phase===key);return clamp((q.t-p.t0)/(p.t1-p.t0))};
 const lift=(lo,hi,y)=>clamp((hi-y+12)/24)*clamp((y-lo+12)/24);
 if(q.prev)lowerPack(job,q.prev,9,high);
 if(q.ix<2&&q.t>=job.E_ready)pad(8,700,-105-H,950+h/2,W,L,h,0,'x',0x16b4b0);
 if(q.p<.001){
  const inHand=Math.min(1000,Math.max(0,-1585-y0)),y=front-H+inHand/2;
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
 let p=q.p,b=q.b,mid=2810-b/2,d=q.A-(2810+H+105),flat=Math.max(0,H-48.5-d);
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
 lowerPack(job,q,5,high);
 return high;
}
const displacement={E:[0,.20,.68],Cadru:[0,-.65,0],C:[0,-.23,.10],AB:[0,.12,0],LF:[0,1.02,.12],DUO:[-.73,.54,.04],F1:[.26,.83,-.32]};
function animateMachine(job,q){
 phaseMM.E.value=q.totalE;phaseMM.A.value=q.totalA;phaseMM.B.value=q.totalB;phaseMM.C.value=q.globalC;
 const heights=fabric(job,q);q.heights=heights;if(!activeScene)return;
 let f=+$('explode').value/100;
 for(let key in modules)modules[key].position.set(...displacement[key]).multiplyScalar(f);
 let ang=[];
 for(let [i,y,z,py,pz,sg,travel] of [[0,2730,981,2590,1011,1,q.totalA],[1,2890,981,3030,1011,-1,q.totalB-q.b]]){
  let h=heights[i],dz=z-pz,a=sg*(Math.asin((dz+h)/Math.hypot(140,dz))-Math.atan2(dz,140));
  let change=(y-py)*(Math.cos(a)-1)-dz*Math.sin(a);ang.push([py,pz,a,y,z,(travel-change)/31-a]);
 }
 for(let [id,o] of Object.entries(nodes)){
  o.position.set(0,0,0);o.rotation.set(0,0,0);
  if(id.startsWith('F1_Z_'))o.position.y=(q.z-1010)/1000;
  let k=id.match(/^F1_(21|22)_mob_(rot_)?/);
  if(k){let [py,pz,a,y,z,rot]=ang[['21','22','31','32'].indexOf(k[1])];if(k[2])pivot(o,y,z,rot);pivot(o,py,pz,a)}
  k=id.match(/^([AB])_T([1-5])_/);
  if(k&&/(Tambur|_Fus|_Opritor|_Surub|_Pana)$/.test(id)){
    const t=k[1],z=MOT.AB[t].segments.find(v=>v.T===+k[2]);pivot(o,z.Y,z.Z,q['total'+t]*z.omega_X_par_v_sup)
  }
  if(id.startsWith('B_'))o.position.z+=q.b/1000;
  if(id.startsWith('E_T')&&MOT.E.rotire[id.slice(0,4)]?.includes(id))pivot(o,MOT.E.axe_y[+id[3]-1],MOT.E.z,-q.totalE/30.75);
  const c=q.globalC;
  if(id.startsWith('C_Nas_rot_')||id.startsWith('C_Motor_rot_'))pivot(o,id.startsWith('C_Nas_')?95:3400,518.5,-c/30.75);
  if(/^C_Retur[12]_rot_/.test(id))pivot(o,id.startsWith('C_Retur1')?1100:2600,467,c/20);
  if(id.startsWith('C_MP_rot_'))pivot(o,...MOT.C.MP.pivot_YZ,c/21.4);
  k=id.match(/^C_(31|32)_/);
  if(k){let x=MOT.C[k[1]],h=heights[k[1]==='31'?2:3],sign=x.semn_osc_X,angle=sign*(Math.asin((h-28)/180)+Math.asin(28/180));
   if(id.startsWith(x.prefix_osc))pivot(o,...x.pivot_YZ,angle);
   if(id.startsWith(x.prefix_osc_sus))pivot(o,...x.pivot_sus_YZ,angle);
   if(id.startsWith(x.prefix_rot_fix))pivot(o,...x.pivot_YZ,c/21.4);
   if(id.startsWith(x.prefix_translatie)){
    if(id.startsWith(x.prefix_rot_mobil))pivot(o,...x.centru_YZ,c/21.4);
    for(let v of x.nasuri)if(id.startsWith(v.prefix))pivot(o,...v.centru_YZ,c/v.R);
    o.position.add(mm(0,sign*(Math.sqrt(32400-(h-28)**2)-Math.sqrt(32400-28**2)),h));
   }
  }
 }
}
const tags={intrare:'Intrare',LF:'LF',transfer:'Spre F1',F1:'F1',predare:'Spre C',F2:'F2',direct:'Direct',evacuare:'Ieșire'};
function play(v){run=v;$('go').textContent=v?'Pauză':'Redare'}
function format(w){W=w;switchLF();play(false);clock=0;const job=LOT['W'+W];$('seek').max=job.finish;$('phases').replaceChildren();
 for(let a of [500,700])$('w'+(a/100)).classList.toggle('on',W===a);
 $('mode').textContent=W===700?'F1 + F2 · inversare C':'F1 · retur direct fără J40';
 for(let g of new Set(job.phases.map(v=>v.group))){let b=document.createElement('button');let p=job.phases.find(v=>v.group===g);b.textContent=tags[g];b.dataset.group=g;b.style.flex='1 1 0';b.onclick=()=>{play(false);clock=job.starts[state(clock).q.ix]+p.t0;dirty=true};$('phases').append(b)}dirty=true;
}
$('w5').onclick=()=>format(500);$('w7').onclick=()=>format(700);$('reset').onclick=()=>format(W);
$('go').onclick=()=>{if(clock>=LOT['W'+W].finish)clock=0;play(!run)};
$('seek').oninput=e=>{play(false);clock=+e.target.value;dirty=true};$('explode').oninput=()=>{view('Ansamblu');dirty=true};$('textile').onchange=()=>dirty=true;
$('cut').onchange=()=>{renderer.clippingPlanes=$('cut').checked?[plane]:[];dirty=true};
function paint(){const {p,q,job}=state(clock);animateMachine(job,q);
 const n=x=>x.toFixed(1).replace('.',',');$('phase').textContent=(q.ix+1)+'/3 · '+p.phase.toLowerCase().replaceAll('_',' ')+ (p.jet?' · aer '+p.jet:'')+(q.prev?' + evacuare':'');
 $('seek').value=clock;$('time').textContent=n(clock)+' / '+n(job.finish)+' s';
 for(let b of $('phases').children)b.classList.toggle('on',p.group===b.dataset.group);
 $('coords').textContent=`E ${q.ix<2&&q.t>=job.E_ready?'pregătit':q.t>=job.E_stop?'liber':n(q.E)+' mm'} · Rost ${n(34-q.b)} · Lamă Z${n(q.z)} · 31 / 32: ${n(q.heights[2])} / ${n(q.heights[3])} mm · C și MP: ${Math.abs(q.vC)<.1?'oprite':(q.vC>0?'+Y':'−Y')+' '+n(Math.abs(q.vC))+' mm/s'}`;
 renderer.render(scene,camera);dirty=false;
}
function tick(t){if(run&&activeScene){clock=Math.min(LOT['W'+W].finish,clock+(t-frame)/1000*Number($('speed').value));if(clock>=LOT['W'+W].finish)play(false);dirty=true}frame=t;if(dirty)paint();requestAnimationFrame(tick)}
format(700);requestAnimationFrame(tick);
