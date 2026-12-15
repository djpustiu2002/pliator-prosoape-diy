// LF38. Free end of an inextensible strip, discrete cross section in mm.
// x positive inwards from the template edge. The template clamps x=0.
// Finite resolution, no hardware output and no fitted fabric properties.
'use strict';
const fs=require('fs'),path=require('path');
function solve(w,side,h,delta,mu,step=0.002,iters=24,record=false,shorten=0,speed=170,preset=true,adjust=0) {
 const span=w/3-adjust, a=700-span/2-(w===500?537:504), ready=w===500?40:32;
 const low=side==='S'?28.6:37.1, high=low+2.5;
 const park=preset?-ready:501+1/3-(700-span/2), end=span-4-shorten;
 const len=w/3+adjust/2+delta, r=h/2,n=Math.ceil(len/Math.min(3.9,h*.9)),seg=len/n;
 const arr=()=>new Float64Array(n+1);
 const x=arr(),z=arr(),ox=arr(),oz=arr();
 // Initial envelope. A sharp turn at the clamped point is regularised by the solver.
 const p=[[0,r],[-r,r]];
 if(preset&&ready<a&&high>48.6*(ready-r)/(a-r))p.push([-ready,high+r]);
 p.push([-a,48.6+r],[-a-4,50+r],[-1000,50+r]);
 for(let i=0;i<=n;i++){
  let rem=i*seg;
  for(let j=1;j<p.length;j++){
    const dx=p[j][0]-p[j-1][0],dz=p[j][1]-p[j-1][1],l=Math.sqrt(dx*dx+dz*dz);
    if(rem<=l){x[i]=ox[i]=p[j-1][0]+rem/l*dx;z[i]=oz[i]=p[j-1][1]+rem/l*dz;break}
    rem-=l;
  }
 }
 const move=(b,e,v)=>Math.ceil(Math.abs(e-b)/v/step);
 let frames=[],tip=park,maxStrain=0,maxMean=0,maxPen=0,under=0,tailAtPeak=0,peakX=0,time=0;
 const round=v=>Math.round(v*100)/100;
 // Contacts with rectangles expanded by strip radius. Per-step tangent loss
 // bounded by mu times the normal positional correction.
 function hit(i,l,b,u,t,dx,f) {
    const X=x[i],Z=z[i];
    if(X<=l-r||X>=u+r||Z<=b-r||Z>=t+r)return;
    let nx=X-Math.max(l,Math.min(u,X)),nz=Z-Math.max(b,Math.min(t,Z)),q=nx*nx+nz*nz;
    if(q>=r*r)return;
    let pen;
    if(q<1e-14){
      let d=Math.min(u-X,X-l,t-Z,Z-b);
      if(d===u-X)nx=1;else if(d===X-l)nx=-1;else if(d===t-Z)nz=1;else nz=-1;
      pen=r+d;
    }else{
      const R=Math.sqrt(q);nx/=R;nz/=R;pen=r-R;
    }
    const tang=-(X-ox[i]-dx)*nz+(Z-oz[i])*nx;
    const friction=Math.min(f*pen,Math.max(-f*pen,tang));
    x[i]+=nx*pen+nz*friction;z[i]+=nz*pen-nx*friction;
 }
 function phase(name,target,count){
   const start=tip; if(!count)return;
   for(let q=1;q<=count;q++){
     const t=q/count,last=tip;
     tip=start+(target-start)*t;time+=step;
     for(let i=1;i<=n;i++){
       let X=x[i],Z=z[i],damp=Math.exp(-9*step);
       x[i]+=damp*(X-ox[i]); z[i]+=damp*(Z-oz[i])-9810*step*step;
       ox[i]=X;oz[i]=Z;
     }
     for(let k=0;k<iters;k++){
       for(let j=1;j<=n;j++){
         const i=k%2?j:n+1-j;
         let dx=x[i]-x[i-1],dz=z[i]-z[i-1],d=Math.sqrt(dx*dx+dz*dz);
         if(d>1e-12){
           const f=(i===1?1:.5)*(1-seg/d);dx*=f;dz*=f;
           x[i]-=dx;z[i]-=dz;
           if(i>1){x[i-1]+=dx;z[i-1]+=dz}
         }
       }
       // Mild discrete bend regularisation, no calibration as material stiffness.
       for(let i=1;i<n;i++){
         let dx=x[i-1]+x[i+1]-2*x[i],dz=z[i-1]+z[i+1]-2*z[i];
         let k2=.012*step*step/.000004*24/iters;
         dx*=k2;dz*=k2;
         x[i]+=2*dx;z[i]+=2*dz;
         if(i>1){x[i-1]-=dx;z[i-1]-=dz}
         x[i+1]-=dx;z[i+1]-=dz;
       }
       for(let i=1;i<=n;i++){
         if(z[i]<r)z[i]=r;
         if(i>2&&x[i]>=0&&x[i]<span&&z[i]<h+r)z[i]=h+r;
         hit(i,-1000,45.6,-a,48.6,0,.2);
         hit(i,-a-29,48.6,-a-4,50,0,.4);
         hit(i,0,h,40,h+4,0,.18);
         hit(i,span-40,h,span,h+4,0,.18);
         if(side==='D')hit(i,0,h+4,span,2*h+4,0,.35);
         hit(i,tip-377,low,tip,high,tip-last,mu);
       }
     }
     let total=0;
     for(let i=1;i<=n;i++){
       const dx=x[i]-x[i-1],dz=z[i]-z[i-1],dl=Math.sqrt(dx*dx+dz*dz);
       total+=dl;
       maxStrain=Math.max(maxStrain,Math.abs(dl/seg-1));
       if(x[i]>tip-377&&x[i]<tip&&z[i]>low-r&&z[i]<high+r)
         maxPen=Math.max(maxPen,Math.min(z[i]-(low-r),high+r-z[i],tip-x[i]+r));
     }
     maxMean=Math.max(maxMean,Math.abs(total/len-1));peakX=Math.max(peakX,x[n]);
     if(record&&(q===count||q%Math.ceil(.045/step)===0))frames.push({name,time:round(time),tip:round(tip),p:Array.from(x,(X,i)=>[round(X),round(z[i])])});
   }
 }
 const wait=s=>Math.round(s/step);
 phase('Repaus',park,wait(.2));
 phase('Pregătire',-ready,move(park,-ready,90));
 const initial=round(-x[n]-a-4);
 phase('Avans',end,move(-ready,end,speed));phase('Depunere',end,wait(.15));
 tailAtPeak=x[n];
 phase('Retur',park,move(end,park,speed));phase('Relaxare',park,wait(.35));
 let reverse=0;
 for(let i=2;i<=n;i++)if(i>4)reverse+=Math.max(0,x[i-1]-x[i]);
 const result={W:w,latura:side,h,delta,mu,dt:step,iter:iters,scurtare:shorten,v:speed,preset,adjust,initial,la_capat:round(tailAtPeak),maxX:round(peakX),x_final:round(x[n]),z_final:round(z[n]),deficit:round(span-x[n]),retur_fir:round(reverse),eroare_locala_pct:round(maxStrain*100),eroare_lungime_pct:round(maxMean*100),penetratie:round(maxPen)};
 return {result,frames};
}
module.exports=solve;
if(require.main===module){
 let rows=[],frames={};
 for(const w of [500,700,900,1000])for(const side of ['S','D']){
   let {result,frames:f}=solve(w,side,5,0,.2,.002,24,true);
   rows.push(result);frames[w+side]=f;
   console.log(w,side,result.x_final,result.deficit,result.retur_fir,result.eroare_lungime_pct,result.eroare_locala_pct);
 }
 fs.writeFileSync(path.join(__dirname,'Cadre.json'),JSON.stringify(frames));
 fs.writeFileSync(path.join(__dirname,'Textil.json'),JSON.stringify(rows,null,2));
}