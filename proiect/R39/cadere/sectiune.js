// LF39-C. Adapted from R38/textil.js. No side conveyor. Millimetres, seconds.
// Positive x is inwards from the template edge. Study under the explicit
// hypothesis of centre restraint by the former. No PLC or machine outputs.
'use strict';
function solve({w=500,side='S',h=5,delta=0,mu=.2,step=.002,iters=24,record=false,shorten=0,speed=170,
                ready=36,adjust=({3:8,5:10,8:14})[h],lift=0,old=false,dwell=.30,top=undefined}={}){
 const span=w/3-adjust,high=top??(old?(side==='S'?31.1:39.6):17+(side==='S'?2:3)*h),low=high-2.5;
 const park=-ready,end=span-4-shorten,former=h+lift,other=old?(side==='S'?39.6:31.1):17+(side==='S'?3:2)*h;
 const len=w/3+adjust/2+delta, r=h/2,n=Math.ceil(len/Math.min(3.9,h*.9)),seg=len/n;
 const arr=()=>new Float64Array(n+1);
 const x=arr(),z=arr(),ox=arr(),oz=arr();
 // Initial envelope. A sharp turn at the clamped point is regularised by the solver.
 const p=[[0,r],[-r,r]];
 p.push([-ready,high+r],[-1000,high+r]);
 for(let i=0;i<=n;i++){
  let rem=i*seg;
  for(let j=1;j<p.length;j++){
    const dx=p[j][0]-p[j-1][0],dz=p[j][1]-p[j-1][1],l=Math.sqrt(dx*dx+dz*dz);
    if(rem<=l){x[i]=ox[i]=p[j-1][0]+rem/l*dx;z[i]=oz[i]=p[j-1][1]+rem/l*dz;break}
    rem-=l;
  }
 }
 const move=(b,e,v)=>Math.ceil(Math.abs(e-b)/v/step);
 let impulse=0,sum=0,avgPeak=0,forcePeak=0,cnt=0;
 let frames=[],tip=park,maxStrain=0,maxMean=0,maxPen=0,time=0;
 let minOther=1e6,lastHeld=0,maxLayerOverrun=0;
 // Surface distances after projection, including the hem. A 0.1 mm band is counted as possible contact.
 const tol=.1; let supported=0,nose=0,under=0,held=0;
 function contacts(){
   supported=0;nose=0;under=0;held=0;
   for(let i=1;i<=n;i++){
     let X=x[i],Z=z[i],d=X-tip;
     if(X<tip-377-r||X>tip+r+tol)continue;
     const dist=Math.sqrt(Math.max(0,d)**2+Math.max(0,Z-high,low-Z)**2)-r;
     maxPen=Math.max(maxPen,-dist);
     if(dist<=tol){
       held++;
       if(Z>=high&&d<=0)supported++;
       else if (Z<=low&&d<=0)under++;
       else nose++;
     }
   }
 }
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
     impulse=0;
     for(let k=0;k<iters;k++){
       for(let j=1;j<=n;j++){
         const i=k%2?j:n+1-j;
         let dx=x[i]-x[i-1],dz=z[i]-z[i-1],d=Math.sqrt(dx*dx+dz*dz);
         if(d>1e-12){
           const f=(i===1?1:.5)*(1-seg/d);dx*=f;dz*=f;
           x[i]-=dx;z[i]-=dz;
           if(i>1){x[i-1]+=dx;z[i-1]+=dz}else impulse+=dx;
         }
       }
       // Mild discrete bend regularisation, no calibration as material stiffness.
       for(let i=1;i<n;i++){
         let dx=x[i-1]+x[i+1]-2*x[i],dz=z[i-1]+z[i+1]-2*z[i];
         let k2=.012*step*step/.000004*24/iters;
         dx*=k2;dz*=k2;
         x[i]+=2*dx;z[i]+=2*dz;
         if(i>1){x[i-1]-=dx;z[i-1]-=dz}else impulse-=dx;
         x[i+1]-=dx;z[i+1]-=dz;
       }
       for(let i=1;i<=n;i++){
         if(x[i]>=span/2-158&&x[i]<=span/2+158&&z[i]<r)z[i]=r;
         if(i>2&&x[i]>=0&&x[i]<span&&z[i]<h+r)z[i]=h+r;
         hit(i,0,former,40,former+4,0,.18);
         hit(i,span-40,former,span,former+4,0,.18);
         if(side==='D')hit(i,0,former+4,span,former+h+4,0,.35);
         hit(i,tip-377,low,tip,high,tip-last,mu);
       }
     }
     let total=0;
     for(let i=1;i<=n;i++){
       const dx=x[i]-x[i-1],dz=z[i]-z[i-1],dl=Math.sqrt(dx*dx+dz*dz);
       total+=dl;
       maxStrain=Math.max(maxStrain,Math.abs(dl/seg-1));
       minOther=Math.min(minOther,span+ready-r-x[i]);
       maxLayerOverrun=Math.max(maxLayerOverrun,x[i]-span);
     }
     maxMean=Math.max(maxMean,Math.abs(total/len-1));
     if(name==='Avans'||name==='Depunere'){
        const force=Math.abs(impulse)*.6*seg*1e-6/(step*step);
        forcePeak=Math.max(forcePeak,force);
        sum+=force;
        if(++cnt===Math.round(.05/step)){avgPeak=Math.max(avgPeak,sum/cnt);cnt=0;sum=0;}
     }
     contacts();
     if(held)lastHeld=time;
     if(record&&(q===count||q%Math.ceil(.045/step)===0))frames.push({name,time:round(time),tip:round(tip),
       above:supported,atTip:nose,below:under,p:Array.from(x,(X,i)=>[round(X),round(z[i])])});
   }
 }
 const wait=s=>Math.round(s/step);
 phase('Așezare',park,wait(.2));
 const initial=-x[n]-ready,nodesInitial=supported;
 phase('Avans',end,move(-ready,end,speed));
 const atStroke=[supported,nose,under,x[n],z[n]];
 phase('Depunere',end,wait(dwell));
 const atDwell=[supported,nose,under,x[n],z[n]],T=time,settled=round(T-lastHeld);
 const pad=side==='D'?h:0;
 const clearance=low-(former+4+h+pad);
 const released=!held && z[n]<=former+4+pad+r+1 && settled>=.05;
 if(released&&clearance>0){ phase('Retur',park,move(end,park,speed));phase('Relaxare',park,wait(.25)); }
 let reverse=0;
 for(let i=5;i<=n;i++)reverse=Math.max(0,reverse,x[i-1]-x[i]);
 const result={W:w,latura:side,h,delta,mu,dt:step,iter:iters,c:adjust,b:ready,lift,
   Z:high,vechi:+old,cursa:round(end-park),sprijin_initial:round(initial),noduri_initial:nodesInitial,
   rezerva_Z:round(clearance),contact_sus_A:atStroke[0],contact_varf_A:atStroke[1],contact_jos_A:atStroke[2],
   X_A:round(atStroke[3]),Z_A:round(atStroke[4]),asteptare:dwell,contact_sus_B:atDwell[0],
   contact_varf_B:atDwell[1],contact_jos_B:atDwell[2],X_B:round(atDwell[3]),Z_B:round(atDwell[4]),
   liber_s:settled,revenire_simulata:+(released&&clearance>0),recontact:+(lastHeld>T),
   X_final:round(x[n]),deficit:round(span-x[n]),dist_lama_opusa_X:round(minOther),
   depasire_X:round(maxLayerOverrun),retur_segment:round(reverse),eroare_locala_pct:round(maxStrain*100),
   eroare_lungime_pct:round(maxMean*100),penetratie:round(maxPen),
   reactie_medie_max_N_m:Math.round(avgPeak*1000)/1000,reactie_varf_N_m:Math.round(forcePeak*1000)/1000,numeric_ok:+(maxMean<=.05&&maxStrain<=.20&&maxPen<=.5)};
 return {result,frames};
}
module.exports=solve;
