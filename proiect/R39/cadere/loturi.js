'use strict';
const fs=require('fs'),solve=require('./sectiune');
const rows=[],clips={};
let file=process.argv[2]||'Cazuri';
const run=(batch,cfg,record=false)=>{
 const {result:r,frames}=solve({...cfg,record});if(file!=='Reactii'){delete r.reactie_medie_max_N_m;delete r.reactie_varf_N_m;}rows.push({lot:batch,...r});
 if(record)clips[r.W+'_'+r.latura+'_'+r.delta]={result:r,frames};
};
for(const w of [500,700,900,1000])for(const side of ['S','D'])for(const h of [3,5,8]){
 const cfg={w,side,h,...((h===3&&w>=900)?{step:.0015,iters:32}:{})};
 if(file==='Cazuri'){
   for(const delta of [0,-3,3,-20,20])run('sectiune', {...cfg,delta},h===5&&(delta===0||w===500&&delta===20));
 } else if(file==='Limite'){
   run('inaltimi_R38',{...cfg,old:true});
   run('sablon_inalt',{...cfg,lift:5});
   if(h===5)for(const mu of [.10,.40])run('frecare',{...cfg,mu});
   if(h===5)run('fin',{...cfg,step:.0015,iters:36});
 } else if(file==='Reactii'){
   if(h===5){run('presiune',cfg);run('presiune_fin',{...cfg,step:.0015,iters:36});}
 } else if(file==='Rafinare'){
   if(w>=900&&h===5)run('frecare_fin',{...cfg,mu:.4,step:.001,iters:48});
   if(w===700&&h===3&&side==='D')run('inalt_fin',{...cfg,lift:5,step:.001,iters:48});
   if(w===1000&&h===5)run('extra_fin',{...cfg,delta:20,step:.001,iters:48},true);
 } else throw Error(file);
 console.log(file,w,side,h,rows.length);
}
fs.writeFileSync(file+'.csv',[Object.keys(rows[0]),...rows.map(r=>Object.values(r))].map(r=>r.join(';')).join('\n')+'\n');
if(Object.keys(clips).length)fs.writeFileSync(file==='Rafinare'?'Limita.json':'Cadre.json',JSON.stringify(clips));
