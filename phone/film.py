# timeline for the phone video sample (first ~10 s): table push-in -> dive into the screen -> bacteria world
import os, math, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
FPS=30
SHOTS=[("table",4.0,0),("dive",2.4,2),("micro",3.8,1)]   # name, seconds, scene id
NFR=[int(round(d*FPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
F=int(os.environ.get("F","0")); si=max(i for i in range(len(SHOTS)) if START[i]<=F); name,D,scn=SHOTS[si]; t=(F-START[si])/FPS; u=t/D
os.environ["SCN"]=str(scn); os.environ["NOREND"]="1"
g={}
try: g=runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
except SystemExit: pass
import bpy
from mathutils import Vector
import sys
mod=sys.modules.get("__main__")
def ss(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lerp(a,b,k): return Vector(a)*(1-k)+Vector(b)*k
S=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type=='CAMERA': bpy.data.objects.remove(o,do_unlink=True)
def cam(loc,tgt,lens,fstop,clip=0.05):
    c=bpy.data.cameras.new("C"); c.lens=lens; c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.clip_start=clip
    o=bpy.data.objects.new("C",c); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.dof.focus_distance=(Vector(tgt)-Vector(loc)).length; S.camera=o
k=ss(u)
if name=="table":   # push from the wide table toward the phone lying in front of the toilet
    cam(lerp((-46,-60,30),(-12,-24,13),k),lerp((0,0,8),(2,-8,1),k),30+10*k,5.6-2*k)
elif name=="dive":  # straight down into the dirty screen
    cam(lerp((-12,-28,12),(-0.8,-12.5,2.2),k),lerp((0,-6,3),(0,-9,0.8),k),36+14*k,4.5-2.5*k,0.01)
else:               # gliding over the cover glass among the bacteria
    cam(lerp((-6,-14,10.5),(-3,-4,5.5),k),lerp((0.5,4,0.0),(1.5,12,0.2),k),40,1.8,0.01)
import numpy as np
from PIL import Image, ImageFilter
OUT=os.environ.get("OUT","/tmp/f.png"); RP=os.path.splitext(OUT)[0]+'_raw.png'
S.cycles.samples=int(os.environ.get("SMP","48")); S.render.image_settings.file_format='PNG'; S.render.filepath=RP
bpy.ops.render.render(write_still=True)
x=np.asarray(Image.open(RP).convert('RGB')).astype(np.float32)/255; os.remove(RP)
hh,ww,_=x.shape; yy,xx=np.mgrid[0:hh,0:ww]; r=np.hypot((xx-ww/2)/(ww/2),(yy-hh/2)/(hh/2))
x=x*(1-0.3*np.clip(r-0.4,0,1)**1.6)[...,None]
kk=0.5; x=(x*(1-0.07*kk))**(1+0.22*kk); x=x+0.05*kk*np.sin((x-0.5)*np.pi)
l=(x*np.array([0.2126,0.7152,0.0722],dtype=np.float32)).sum(-1,keepdims=True); x=l+(x-l)*(1+0.3*kk)
o=Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.5,percent=35,threshold=2))
o.save(OUT,quality=94) if OUT.endswith(".jpg") else o.save(OUT)
