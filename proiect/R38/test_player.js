const fs=require("fs"),path=require('path'),vm=require('vm');
let ui={},snapshots=0,cb;
const get=id=>ui[id]??={value:0,children:[],setAttribute(k,x){this[k]=x},append(n){this.children.push(n)}};
const page=fs.readFileSync(path.join(__dirname,'Simulare_LF38.html'),'utf8');
const src=page.split('<script>')[1].split('</script>')[0];
get('rate').value=1;
vm.runInNewContext(src+`
for (let choice of el('choices').children){
 choice.onclick();
 for(let i=0;i<frames.length;i++){
    jump(i);
    if(/NaN|undefined|Infinity/.test(el('scene').innerHTML)||!el('scene').innerHTML.includes('polyline'))throw Error('cadru '+i);
    checkFrame()
 }
 el('back').onclick(); if(idx!==0)throw Error('index');
 el('next').onclick(); if(idx!==cut)throw Error('index');
 el('run').onclick();if(!playing)throw Error('start');
 el('run').onclick();if(playing)throw Error('stop');
 el('offset').value=20;el('yaw').value=1;alignment();
 if(!el('warn').textContent.includes('Reașezare'))throw Error('offset');
}
`,{document:{getElementById:get,createElement:()=>get(Math.random())},requestAnimationFrame:c=>cb=c,checkFrame:()=>snapshots++});
console.log('Cadre HTML verificate',snapshots);
