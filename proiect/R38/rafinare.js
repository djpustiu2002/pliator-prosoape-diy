// Recompute flagged and comparison cases. Preserve original runs.
const fs=require('fs'),path=require('path'),solve=require('./textil.js');
const w=Number(process.argv[2]);
const read=prefix=>JSON.parse(fs.readFileSync(path.join(__dirname,prefix+w+'.json'),'utf8'));
let rows=[];
for(const r of [...read('Textil'),...read('Control')]){
 if (r.eroare_lungime_pct<=5&&r.eroare_locala_pct<=20&&r.penetratie<=.5)continue;
 const row=solve(w,r.latura,r.h,r.delta,r.mu,.001,48,false,r.scurtare,r.v,r.preset,r.adjust).result;
 rows.push(row);
 console.log(row.W,row.latura,row.delta,row.mu,row.deficit,row.eroare_locala_pct,row.eroare_lungime_pct);
}
fs.writeFileSync(path.join(__dirname,'Rafinat'+w+'.json'),JSON.stringify(rows,null,2));