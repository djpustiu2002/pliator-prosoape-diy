"""Interfață de studiu independentă de automatul LF și de F1/F2. Nu comandă utilajul."""
from geometrie import *
from compact import belt,F
from control.secventa import contact_sincron
from xml.etree import ElementTree as ET
def test():
    # Optical witness at 1713, continuously observed from before F1.
    # Require passage of both trailing edges, without assuming that movement of the two belts implies zero slip.
    trace=[]
    distance=belt(380)[0]['segment_coborare']
    for lg,width in ((900,500),(1400,700),(1800,900)):
        for scenario,slip,defect in [('ideal',0,''),('retard',.1,''),('agatat',1,''),('pasiv',0,'motor'),('deriva',0,'v'),('celula',0,'senzor')]:
            tail=F.blade_position({500:-12,700:0,900:8}[width],0)[0]-380-lg/2-(10+2.5+width/2*sin(radians(1))+15)
            history=[];occ=False;clear=False;state='urmarire'
            for mm in range(-700,ceil(distance),2):
                y=tail+(mm if mm<0 else mm*(1-slip))
                blocked=y<1713<y+lg and defect!='senzor'
                occ |= blocked
                clear=occ and not blocked
                if mm>=0:
                    history.append((200,201 if defect=='v' else 200,True,defect!='motor'))
                    if not contact_sincron(history,.01,2,1):state='P0_actionare'
                    elif mm>=20 and slip==1:state='P0_imobil'
                    elif mm>=260 and not clear:state='P0_coada'
                    elif mm*slip>5:state='P1_deriva_textil'
                    elif clear:state='confirmat'
                    if mm in (0,100,180,200,230,260,308) or state.startswith('P0'):
                        trace.append(dict(L=lg,caz=scenario,drum=mm,y_coada=y,rest=max(0,1678-y),
                                     martor=clear,diferenta=mm*slip,stare=state))
                    if state.startswith('P0'):break
            expected=dict(ideal='confirmat',retard='P1_deriva_textil',agatat='P0_imobil',pasiv='P0_actionare',deriva='P0_actionare',celula='P0_coada')
            assert state==expected[scenario],(lg,scenario,state)
    save('Monitor_aval',trace)
    print('18 cazuri, inclusiv preluare pasiva, senzori si viteze')
def motion():
    svg=(D/'Compact.svg').read_text(encoding='utf-8')
    data=svg.split('Mărire la ieșirea')[0].rsplit('<text',1)[0].replace('height="800" viewBox="0 0 1360 800"','height="300" viewBox="0 0 1360 300"')
    data=data.replace('L = 1 800 mm','L reglabil').replace('B = −12','repere fixe la B minim')
    data+='<g id="marcaj"></g></svg>'
    ET.fromstring(data)
    html="""<!doctype html><html lang="ro"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>LF + F1 • Ieșirea cozii</title>
<style>body{max-width:1180px;margin:2% auto;padding:0 2%;font:17px/1.5 system-ui;color:#17354c}svg{width:100%;height:auto}button,select{font:inherit;border:1px solid #728795;border-radius:6px;padding:.3em .7em;background:white;color:#17354c}button{background:#17354c;color:white}label{margin-right:20px;display:inline-block}input{width:100%;accent-color:#196f64}output{display:block;font-weight:600;background:#eff4f7;padding:15px;margin-top:8px}small{display:block;color:#546475}strong{color:#a13866}h2{font-size:1.15em}</style>
<body>"""+data+"""
<h2>Eliberarea cozii în timpul primului pliu transversal</h2>
<p><label>Lungime <select id="lg"><option>1800</option><option>1400</option><option>900</option></select> mm</label>
<label>Întârziere material <select id="sl"><option>0</option><option>10</option><option>50</option><option>100</option></select> %</label>
<label>Abateri <select id="ab"><option>Majorate</option><option>Nominale</option></select></label>
<button id="play">Pornește</button></p>
<input aria-label="Drumul impus benzilor" type="range" min="0" max="309" step="1" value="0" id="drum"><output id="report"></output>
<p><strong>Punctul mov</strong> urmărește coada dinspre alimentare. Marcajul verde indică locul unde verificăm ieșirea, la 35 mm după capătul șabloanelor. Punctul portocaliu reprezintă avansul de referință al mijlocului spre F2.</p>
<small>Mișcare încetinită. Deplasarea cozii este impusă prin raportul de alunecare. Se presupun captură reușită și alimentare sincronă. Desenul nu reproduce deformarea frotirului, lama, mișcarea casetei B sau pierderea de priză. O coadă ieșită nu garantează margini suprapuse.</small>
<script>
const $=id=>document.getElementById(id);let timer;
function show(){
let l=+$('lg').value,w=({1800:900,1400:700,900:500})[l],d=+$('drum').value,
err=$('ab').selectedIndex?0:27.5+w/2*Math.sin(Math.PI/180),
sl=+$('sl').value/100,yf=({900:2446.8,1400:2452.8,1800:2456.8})[l],y=yf-l/2-err+d*(1-sl),x=t=>50+(t+580)*.303,
r=Math.max(0,1678-y);
$('marcaj').innerHTML='<line x1="'+x(1713)+'" x2="'+x(1713)+'" y1="140" y2="201" stroke="#196f64" stroke-width="2"/><circle cx="'+x(y)+'" cy="158" r="7" fill="#a13866"/><circle cx="'+x(yf+.095*d)+'" cy="'+(174+.301*d)+'" r="6" fill="#cc510d"/>';
$('report').textContent='Y pliu '+yf+' mm  •  Avans '+d+' mm   •   rămas pe șablon '+r.toFixed(1)+' mm   •   decalaj ipotetic '+(sl*d).toFixed(1)+' mm   •   '+(y>=1713?'coada a trecut de martor':d>=260?'coada nu este confirmată la termen':r?'încă pe șablon':'înaintea martorului')}
function stop(){clearInterval(timer);timer=null;$('play').textContent='Pornește'}
$('play').onclick=()=>{if(timer){stop();return}if(+$('drum').value===309)$('drum').value=0;
$('play').textContent='Pauză';timer=setInterval(()=>{$('drum').value=+$('drum').value+1;show();if(+$('drum').value>=309)stop()},24)};
for(let id of ['drum','lg','sl','ab'])$(id).oninput=()=>{stop();show()};show()
</script></body></html>"""
    (D/'Miscare.html').write_text(html,encoding='utf-8')
if __name__=='__main__':test();motion()
