const solve=require('./textil.js'),fs=require('fs'),path=require('path');
const w=Number(process.argv[2]);
const rows=[],sample={};
function run(s,h,d,mu,dt,it,speed,preset,adjust,keep=false){
 const v=solve(w,s,h,d,mu,dt,it,keep,0,speed,preset,adjust);
 rows.push(v.result);
 if(keep)sample[w+s]=v.frames;
}
for(const s of 'SD'){
 const err=Math.ceil(20+(w===500?905:w===700?1405:w===900?1805:2005)*Math.sin(Math.PI/180)/2+2.6);
 for(const t of [3,5,8]){
   let adj=Math.round(4+1.2*t);
   run(s,t,0,.2,.002,24,170,true,0);
   run(s,t,0,.2,.002,24,170,true,adj,t===5);
   run(s,t,-err,.2,.002,24,170,true,adj);
   run(s,t,err,.2,.002,24,170,true,adj);
 }
 run(s,5,0,.2,.002,24,170,false,0);
 run(s,5,0,.2,.001,32,170,true,10);
 for(const f of [.08,.45])run(s,5,0,f,.002,24,170,true,10);
}
fs.writeFileSync(path.join(__dirname,'Cadre'+w+'.json'),JSON.stringify(sample));
fs.writeFileSync(path.join(__dirname,'Textil'+w+'.json'),JSON.stringify(rows,null,2));
console.log(w,rows.map(r=>r.deficit));