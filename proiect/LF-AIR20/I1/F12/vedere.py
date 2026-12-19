"""Vedere de ansamblu, fără bucle; a doua fereastră arată detaliul mobil la 49."""
from mecanica import *
import vtk
from vtk.util.numpy_support import vtk_to_numpy, numpy_to_vtk, numpy_to_vtkIdTypeArray
from PIL import Image,ImageDraw,ImageFont


def view(shapes,eye,target,scale,size):
    ren=vtk.vtkRenderer();ren.SetBackground(.942,.963,.968)
    win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.AddRenderer(ren);win.SetSize(*size);win.SetMultiSamples(4)
    for m,col in shapes:
        pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(np.asarray(m.vertices),deep=True));poly=vtk.vtkPolyData();poly.SetPoints(pts)
        cells=vtk.vtkCellArray();cells.SetData(numpy_to_vtkIdTypeArray(np.arange(len(m.faces)+1,dtype=np.int64)*3,deep=True),numpy_to_vtkIdTypeArray(np.array(m.faces,dtype=np.int64).ravel(),deep=True));poly.SetPolys(cells)
        normals=vtk.vtkPolyDataNormals();normals.SetInputData(poly);normals.SetFeatureAngle(35);normals.AutoOrientNormalsOn();normals.Update()
        mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(normals.GetOutputPort());actor=vtk.vtkActor();actor.SetMapper(mapper)
        material=actor.GetProperty();material.SetColor(*(np.array(list(bytes.fromhex(col)))/255));material.SetAmbient(.28);material.SetDiffuse(.78);material.SetSpecular(.20);material.SetSpecularPower(25);material.SetInterpolationToPhong();ren.AddActor(actor)
    cam=ren.GetActiveCamera();cam.ParallelProjectionOn();cam.SetParallelScale(scale);cam.SetPosition(*eye);cam.SetFocalPoint(*target);cam.SetViewUp(0,0,1);ren.ResetCameraClippingRange()
    lights=vtk.vtkLightKit();lights.SetKeyLightIntensity(.88);lights.SetKeyLightAzimuth(-34);lights.SetKeyLightElevation(49);lights.AddLightsToRenderer(ren)
    win.Render();grab=vtk.vtkWindowToImageFilter();grab.SetInput(win);grab.Update();a=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(size[1],size[0],3)
    img=Image.fromarray(a[::-1].copy());win.Finalize();return img


def draw():
    pic=Image.new('RGB',(1800,1160),'white');ink=ImageDraw.Draw(pic)
    def label(pos,t,size,bold=0,c='#102f42'):
        ink.text(pos,t,font=ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size),fill=c)
    label((50,30),'F12   /   Mecanism de probă',46,1)
    label((1430,44),'C380-M   •   B = 0',29,1,'#486476')
    data=make(belts=False)
    left=[(mesh(s,col),col) for s,col,_ in data.values()]
    a=pregrip(contours()[49],40)[0];active=make(20,TOP,a,belts=False)
    right=[(mesh(s,col),col) for k,(s,col,_) in active.items() if not k.startswith(NAME+'L')]
    _,_,orig=read_machine(True)
    right.append((orig['P31A_0_ax'],'AEBAC5'))
    for items,x,eye,target,scale in [(left,50,(1430,1280,1300),(700,2418,920),528),
                                     (right,915,(-235,1780,1040),(700,2413,667),405)]:
        im=view(items,eye,target,scale,(1670,1790));pic.paste(im.resize((835,895),Image.Resampling.LANCZOS),(x,115))
    label((50,1029),'01   Repaus   /   g = 12, vârf Z960',28,1)
    label((915,1029),'02   Detaliu la 49   /   g = 20, 31P la −48,23°',28,1)
    label((50,1085),'Pentru vizibilitate lipsesc benzile și mașina de bază, cu excepția axului 31A în detaliul 02. Cote în mm.',26,0,'#486476')
    pic.save(HERE/'Mecanism.png')

if __name__=='__main__':draw()
