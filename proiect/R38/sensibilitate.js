const solve=require('./textil.js'),fs=require('fs'),path=require('path');
const w=Number(process.argv[2]),rows=[];
for(const s of 'SD'){
 const err=Math.ceil(20+(w===500?905:w===700?1405:w===900?1805:2005)*Math.sin(Math.PI/180)/2+2.6);
 for(const t of [3,5,8]){
   let adj=Math.round(4+1.2*t);
   for(const d of [-3,3])rows.push(solve(w,s,t,d,.2,.002,24,false,0,170,true,adj).result);
 }
 for(const d of [0,-err])rows.push(solve(w,s,5,d,.2,.002,24,false,0,170,false,10).result);
 if(w===1000){
   for(const dt of [.001,.00075])rows.push(solve(w,s,5,0,.45,dt,32,false,0,170,true,10).result);
   for(const speed of [90,170])rows.push(solve(w,s,5,0,.35,.0015,32,false,0,speed,true,10).result);
 }
}
fs.writeFileSync(path.join(__dirname,'Control'+w+'.json'),JSON.stringify(rows,null,2));
console.log(w,rows.map(r=>r.deficit));