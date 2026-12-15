"""Desene de verificare A1, mm. Gabaritul de centrare se scoate înainte de mișcare."""
from pathlib import Path
import math
import ezdxf
from ezdxf import units
D=Path(__file__).resolve().parent
def gauge():
    doc=ezdxf.new("R2010",units=units.MM,setup=False)
    m=doc.modelspace()
    for name,color in [('CONTUR',7),('REPER',5),('GRADATIE',3),('TEXT',4)]:doc.layers.add(name,color=color)
    def line(x,y,x1,y1,layer='REPER'):
        m.add_line((x,y),(x1,y1),dxfattribs={'layer':layer})
    def txt(x,y,text,height=4):
        m.add_text(text,dxfattribs={'height':height,'layer':'TEXT'}).set_placement((x,y))
    m.add_lwpolyline([(0,0),(1100,0),(1100,74),(0,74)],close=True,dxfattribs={'layer':'CONTUR'})
    line(10,30,1090,30)
    line(550,4,550,70)
    for w in [500,700,900]:
        for side in (-1,1):
            x=550+side*w/2
            line(x,5,x,68)
            txt(x-10,63,str(w))
            for a in range(-40,41):
                h=14 if not a%10 else 9 if not a%5 else 4
                line(x+a,31,x+a,31+h,'GRADATIE')
                if not a%10:txt(x+a-3,48,str(a),2.6)
            px=x-side*10
            for y in (29.2,30.8):line(px-4,y,px+4,y,'GRADATIE')
            line(px,19,px,29,'GRADATIE')
    txt(340,13,"A1 G01   |   ALINIERE LA OPRIRE   |   SCOATETI INAINTE DE PORNIRE",4)
    txt(560,58,"X700   |   1:1 mm   |   PC 2",4)
    p=D/'G01_centrare.dxf'
    doc.saveas(p)
    r=ezdxf.readfile(p)
    assert r.units==4 and not r.audit().has_errors
    assert len(list(r.modelspace().query('LWPOLYLINE')))==1
    print(len(r.modelspace()))
if __name__=='__main__':gauge()
