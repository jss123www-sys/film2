import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rice','lib.py')).read()
exec(src.split("# ---------- materials ----------")[0])
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'stage.py')).read())
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=-0.2
build_stage(W,S,mat,put,light)
# maglev demo set (tiny)
def mg(x,y,flip):
    for s,m in ((-1,mat("r",(0.78,0.04,0.04),0.25,coat=0.9)),(1,mat("b",(0.08,0.35,1.0),0.25,coat=0.9))):
        box("m",(x+(s*0.45 if not flip else -s*0.45),y,0.42),(0.9,0.9,0.84),m,0.05)
mg(2,-4,True); mg(3.8,-4,False)
box("beam",(10,2,1.6),(10,1.8,0.5),mat("st",(0.4,0.4,0.42),0.3,metal=1.0),0.05); box("stem",(10,2,0.7),(10,0.7,1.4),mat("st2",(0.35,0.35,0.37),0.3,metal=1.0),0.04)
box("veh",(10,2,3.3),(6,3.2,1.8),mat("wh",(0.9,0.88,0.82),0.3,coat=0.5),0.4)
FR=os.environ.get("FR","wide")
if FR=="wide": camera(Vector((-52,-72,22)),Vector((0,0,-4)),lens=32,fstop=4.0)
elif FR=="mid": camera(Vector((-30,-38,9)),Vector((2,0,0)),lens=34,fstop=3.2)
else: camera(Vector((-6,-17,3.2)),Vector((5,0,1.4)),lens=40,fstop=2.8)
S.cycles.samples=SMP
if os.environ.get('CROP'):
    x0,y0,x1,y1=[float(v) for v in os.environ['CROP'].split(',')]
    S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x=x0; S.render.border_min_y=y0; S.render.border_max_x=x1; S.render.border_max_y=y1
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
import numpy as np
im=Image.open(OUT).convert('RGB'); a=np.asarray(im).astype(np.float32)/255
h,w,_=a.shape; yy,xx=np.mgrid[0:h,0:w]; r=np.hypot((xx-w/2)/(w/2),(yy-h/2)/(h/2))
a=a*(1-0.38*np.clip(r-0.35,0,1)**1.6)[...,None]
g=np.random.default_rng(3).normal(0,0.012,(h,w,1)); a=np.clip(a+g,0,1)
out=Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2)); out.save(OUT)
