import os
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,'..','rice','lib.py')).read()
exec(src.split("# ---------- materials ----------")[0])
exec(open(os.path.join(HERE,'..','common','stage.py')).read())
import bpy, bmesh, math, random
from mathutils import Vector
random.seed(11)
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=-0.8
T=float(os.environ.get("TS","0"))
SC=int(os.environ.get("SCN","1"))
build_stage(W,S,mat,put,light)

# ---------- materials (table scale: top surface is z=0) ----------
white=mat("w",(0.72,0.7,0.65),0.28,coat=0.6,noise=0.03,nscale=300)
steel=mat("st",(0.55,0.56,0.58),0.3,metal=1.0,noise=0.05,nscale=200)
dsteel=mat("dst",(0.22,0.23,0.25),0.4,metal=1.0,noise=0.08,nscale=150)
red=mat("red",(0.85,0.04,0.04),0.22,coat=1.0,noise=0.03,nscale=300)
blue=mat("blue",(0.05,0.3,1.0),0.22,coat=1.0,noise=0.03,nscale=300)
copper=mat("cu",(0.95,0.45,0.2),0.25,metal=1.0,noise=0.12,nscale=120)
conc=mat("conc",(0.42,0.4,0.38),0.85,noise=0.35,nscale=40)
glassd=mat("gl",(0.02,0.04,0.07),0.05,coat=1.0,metal=0.3)
stripe=mat("stp",(0.04,0.4,0.9),0.3,coat=0.8)
glowC=mat("gC",(0.3,0.85,1.0),0.2,emit=(0.3,0.85,1.0),es=3)
glowO=mat("gO",(1.0,0.55,0.1),0.2,emit=(1.0,0.6,0.15),es=3)
glowY=mat("gY",(1.0,0.85,0.3),0.2,emit=(1.0,0.8,0.25),es=12)
tealM=mat("teal",(0.05,0.55,0.6),0.3,coat=0.5,emit=(0.1,0.8,0.85),es=0.4)
filM=mat("fil",(0.04,0.04,0.045),0.4,metal=1.0)

def cyl(loc,r,h,m,rot=(0,0,0),seg=48):
    bpy.ops.mesh.primitive_cylinder_add(location=loc,radius=r,depth=h,vertices=seg,rotation=rot); o=bpy.context.object
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def sph(loc,sc,m,seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object; o.scale=sc
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def tubeP(pts,rad,m):
    cu=bpy.data.curves.new("t","CURVE"); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=5
    sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    sp.order_u=min(4,len(pts)); sp.use_endpoint_u=True
    o=bpy.data.objects.new("t",cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
def arrow(base,dirv,length,m,r=0.18):
    d=Vector(dirv).normalized(); sh=length*0.62; rot=d.to_track_quat('Z','Y').to_euler()
    cyl(tuple(Vector(base)+d*sh/2),r,sh,m,rot,24)
    bpy.ops.mesh.primitive_cone_add(location=tuple(Vector(base)+d*(sh+(length-sh)/2)),radius1=r*2.4,radius2=0,depth=length-sh,vertices=24,rotation=rot)
    put(bpy.context.object,m)
def letter(ch,loc,size=1.0,rot=(0,0,0)):
    try:
        bpy.ops.object.text_add(location=loc,rotation=rot); o=bpy.context.object
        o.data.body=ch; o.data.size=size; o.data.extrude=0.04; o.data.align_x='CENTER'; o.data.align_y='CENTER'
        o.data.materials.append(mat("ltr",(0.95,0.95,0.95),0.35,coat=0.4)); return o
    except Exception: return None

def bar_magnet(x,y,L=8.0,w=3.0,h=2.4,redleft=False,z=0.0,rot=(0,0,0)):
    """lying bar magnet, long axis X. z = rest height of the bottom. returns end x of red/blue"""
    e=bpy.data.objects.new("mag",None); bpy.context.collection.objects.link(e); e.location=(x,y,z+h/2); e.rotation_euler=rot
    a,b=(red,blue) if redleft else (blue,red)
    for s,m in ((-1,a),(1,b)):
        o=box("mg",(0,0,0),(L/2-0.02,w,h),m,0.16); o.location=(s*L/4,0,0); o.parent=e
    o=box("seam",(0,0,0),(0.1,w+0.05,h+0.05),steel,0.02); o.parent=e
    for s,ch in ((-1,'S' if not redleft else 'N'),(1,'N' if not redleft else 'S')):
        t=letter(ch,(s*L/4,0,h/2+0.03),size=w*0.55)
        if t: t.parent=e
    return e

def filings(poles,xr,yr,n=900,z=0.0,avoid=()):
    """iron filings on the table following the field of point poles [(x,y,q),...]"""
    me=bpy.data.meshes.new("fil"); bm=bmesh.new(); cnt=0
    tries=0
    while cnt<n and tries<n*8:
        tries+=1
        x=random.uniform(*xr); y=random.uniform(*yr)
        if any(x0<x<x1 and y0<y<y1 for (x0,x1,y0,y1) in avoid): continue
        fx=fy=0.0
        for (px,py,q) in poles:
            dx,dy=x-px,y-py; d2=dx*dx+dy*dy+0.4; d=d2**0.5; fx+=q*dx/(d2*d); fy+=q*dy/(d2*d)
        m=math.hypot(fx,fy)+1e-9; ux,uy=fx/m,fy/m
        # density falls off with distance
        if random.random()>min(1,m*30): continue
        L=0.34; hw=0.028
        px_,py_=-uy,ux
        c=[(x-ux*L,y-uy*L),(x+ux*L,y+uy*L)]
        vs=[]
        for (cx,cy) in c:
            for dz in (0.0,0.055):
                for sgn in (-1,1): vs.append(bm.verts.new((cx+px_*hw*sgn,cy+py_*hw*sgn,z+dz)))
        # quad faces of a thin prism
        idx=[(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6)]
        for f in idx: bm.faces.new([vs[i] for i in f])
        cnt+=1
    bm.to_mesh(me); o=bpy.data.objects.new("filings",me); bpy.context.collection.objects.link(o); o.data.materials.append(filM); return o

def spark_ring(c,n,r,m=glowY):
    for k in range(n):
        a=random.random()*6.28; rr=r*random.uniform(0.4,1.0)
        sph((c[0]+rr*math.cos(a),c[1]+random.uniform(-0.3,0.3),c[2]+rr*abs(math.sin(a))*1.2),(0.09,0.09,0.09),m,8)

def beam_section(L=18.0,gap=0.5,y0=0.0,sensor=False):
    """cutaway: T-guideway with the vehicle wrapped around it, magnets pulling up under the flange"""
    zf0,zf1=5.4,6.4      # flange bottom/top
    cube=lambda n,l,s,m,b=0.0: box(n,l,s,m,b)
    cube("flange",(0,y0+L/2,(zf0+zf1)/2),(9.4,L,zf1-zf0),steel,0.06)
    cube("stem",(0,y0+L/2,(zf0+0.2)/2),(2.0,L,zf0-0.2),steel,0.05)
    cube("plinth",(0,y0+L/2,0.25),(5.5,L,0.5),dsteel,0.08)
    # rail coil strip on flange top
    cube("topcoil",(0,y0+L/2,zf1+0.1),(7.0,L,0.2),copper,0.04)
    mag_h=2.2; zb=zf0-gap-mag_h
    for s in (-1,1):
        cx=s*3.9
        # vehicle wall + floor shelf, cut face open towards camera
        cube("vwall",(s*5.6,y0+L/2,(zb-0.7+8.4)/2),(0.8,L,8.4-zb+0.7),white,0.15)
        cube("vfloor",(s*3.6,y0+L/2,zb-0.45),(4.8,L,0.9),white,0.15)
        cube("core",(cx,y0+L/2,zf0-gap-mag_h*0.72),(2.2,L,mag_h*0.56),red,0.06)
        cube("coreb",(cx,y0+L/2,zf0-gap-mag_h*0.22),(2.2,L,mag_h*0.44),blue,0.06)
        for sx in (-1,1): cube("coil",(cx+sx*1.45,y0+L/2,zf0-gap-mag_h/2),(0.7,L-0.06,mag_h*1.04),copper,0.1)
        # coil windings texture: thin ridges
        for k in range(int(L/0.9)):
            cube("w",(cx,y0+0.45+k*0.9,zf0-gap-mag_h/2),(4.0,0.12,mag_h*1.1),copper,0.04) if False else None
    cube("vroof",(0,y0+L/2,8.9),(12.0,L,1.0),white,0.2)
    # roof end hangers + cut face cap in orange so the section reads
    return zb,zf0

def make_train(x0,y,zc,L=24.0,flipx=False,lit=0):
    """streamlined train along +X. zc = body centre height. nose at +x."""
    Lb=L; nose=9.6
    prof=[(0.0,0),(1.4,0.02),(1.5,0.3),(1.5,Lb),(1.45,Lb+2),(1.28,Lb+4),(1.0,Lb+6),(0.65,Lb+8),(0.28,Lb+9.2),(0.0,Lb+nose)]
    o=lathe("body",prof,white,loc=(x0,y,zc),sx=0.85,sy=1.0,seg=96)
    o.rotation_euler=(0,math.pi/2,0)
    for s in (-1,1):
        # window band, blue stripe, door lines
        cnt=int(Lb/1.9)
        for k in range(cnt):
            box("win",(x0+0.9+k*1.9+0.55,y+s*1.455,zc+0.28),(1.35,0.07,0.55),glassd,0.12)
        box("str",(x0+Lb/2,y+s*1.49,zc-0.32),(Lb,0.06,0.2),stripe,0.03)
        box("skirt",(x0+Lb/2+1.0,y+s*1.43,zc-0.9),(Lb+3,0.08,0.7),white,0.1)
    # windshield + nose tip trim
    sph((x0+Lb+4.2,y,zc+0.55),(1.7,0.85,0.42),glassd,24)
    sph((x0+Lb+2.4,y,zc+0.6),(1.5,1.05,0.5),white,24) if False else None
    cyl((x0+Lb+nose-0.35,y,zc-0.05),0.28,0.35,dsteel,(0,math.pi/2,0),24)
    return o

# ---------------------------- scenes -----------------------------------
if SC==1:   # hook: two magnets facing like poles; they push apart; filings show the field
    g=1.6; L=7.0; w=3.0; h=2.4
    bar_magnet(-g/2-L/2,0,L,w,h,redleft=False)
    bar_magnet( g/2+L/2,0,L,w,h,redleft=True)
    poles=[(-g/2-L,0,-1),(-g/2,0,1),(g/2,0,1),(g/2+L,0,-1)]
    filings(poles,(-14,14),(-8,8),1800,avoid=[(-g/2-L-0.1,-g/2+0.1,-w/2-0.1,w/2+0.1),(g/2-0.1,g/2+L+0.1,-w/2-0.1,w/2+0.1)])
    for yy in (-0.9,0,0.9):
        k=1-abs(yy)*0.3
        for sgn in (-1,1):
            xn=sgn*g/2; xs=sgn*(g/2+L)
            tubeP([(xn,yy,h*0.55),(xn+sgn*0.1*0,yy*1.8,h+2.6*k),(xn+sgn*L*0.5,yy*1.8,h+3.8*k),(xs-sgn*0.2,yy*1.4,h+2.0*k),(xs,yy,h*0.55)],0.07,glowC)
    arrow((-g/2-0.4,w/2+1.2,1.4),(-1,0,0),2.6,glowO,0.16); arrow((g/2+0.4,w/2+1.2,1.4),(1,0,0),2.6,glowO,0.16)
    camera(Vector((1.0,-19,9)),Vector((0,0,1.4)),lens=28,fstop=4.0)
elif SC==3: # flip: a magnet slams the heavy block
    bar_magnet(0,0,10,3.4,2.6,redleft=False)
    # heavy block tilted, caught on the magnet
    bpy.ops.mesh.primitive_cube_add(location=(0.5,0,6.1),rotation=(math.radians(14),math.radians(-10),math.radians(6)))
    o=bpy.context.object; o.scale=(5.2,3.6,2.8); bevel(o,0.35); put(o,white)
    box("plate",(0.5,-1.9,5.9),(5.2,0.1,1.4),stripe,0.03,rot=(math.radians(14),math.radians(-10),math.radians(6)))
    for a in (-1,1): arrow((a*6.5,0,8.6),(a*0.5,0,-1),3.4,glowO,0.18)
    for k in range(10):
        sph((random.uniform(-3,3),random.uniform(-2,2),random.uniform(2.6,4.2)),(0.1,0.1,0.1),glowY,8)
    camera(Vector((4,-22,9)),Vector((0.3,0,3.6)),lens=34,fstop=4.0)
elif SC==4: # hanging: magnets pull the vehicle up to the beam
    zb,zf0=beam_section(L=20,gap=0.55)
    for s in (-1,1): arrow((s*3.9,-0.3,zb+0.2),(0,0,1),2.4,glowO,0.18)
    light('AREA',(0,-14,9),1500,(1,0.95,0.9),size=10,rot=(math.radians(90),0,0))
    camera(Vector((4,-21,7.5)),Vector((0,0,4.8)),lens=30,fstop=4.5)
elif SC==5: # too close -> slams
    zb,zf0=beam_section(L=20,gap=0.03)
    for s in (-1,1): spark_ring((s*3.9,-0.2,zf0),14,2.0)
    arrow((0,-0.3,1.0),(0,0,1),2.4,glowO,0.2)
    light('AREA',(0,-14,9),1500,(1,0.95,0.9),size=10,rot=(math.radians(90),0,0))
    camera(Vector((3,-18,7)),Vector((0,0,5.0)),lens=32,fstop=4.5)
elif SC==7: # sensor holds the gap
    zb,zf0=beam_section(L=20,gap=0.55)
    for s in (-1,1):
        box("sens",(s*1.9,1.0,zf0-0.55-0.35),(0.9,1.4,0.8),tealM,0.1)
        for k in range(5): tubeP([(s*1.9,1.0-0.5*0,zf0-0.2),(s*1.9,1.0,zf0-0.05)],0.03,glowC)
        tubeP([(s*1.9,1.0,zf0-0.55-0.02),(s*1.9,1.0,zf0)],0.05,glowC)
    box("dl1",(-3.1,-0.4,zf0-0.27),(0.07,0.07,0.55),glowY); box("dl2",(-3.1,-0.4,zf0-0.55),(0.9,0.07,0.07),glowY); box("dl3",(-3.1,-0.4,zf0),(0.9,0.07,0.07),glowY)
    light('AREA',(0,-12,9),1200,(1,0.95,0.9),size=8,rot=(math.radians(90),0,0))
    camera(Vector((1.5,-15,5.4)),Vector((-0.4,0,4.9)),lens=44,fstop=3.5)
elif SC in (8,9,10):
    RZ=4.2   # pillar top (rail bottom)
    def guideway(x0,x1,y=0.0):
        n=int((x1-x0)/1.0)
        box("gway",((x0+x1)/2,y,RZ+0.7),(x1-x0,2.8,1.4),conc,0.1)
        box("gtop",((x0+x1)/2,y,RZ+1.45),(x1-x0,2.2,0.12),steel,0.02)
        k=0
        xx=x0+0.3
        while xx<x1-0.2:
            cu=copper
            box("coil",(xx,y,RZ+1.56),(0.5,2.0,0.1),cu,0.02)
            xx+=0.75
        for px in range(int(x0)+2,int(x1),9):
            box("pillar",(px,y,RZ/2),(1.3,1.8,RZ),conc,0.12); box("pbase",(px,y,0.15),(2.3,2.8,0.3),conc,0.05)
    if SC==10:
        guideway(-34,34,2.0)
        make_train(-12.0+T*1.2,2.0,RZ+1.6+1.28+0.35,L=24.0)
        light('AREA',(-30,-30,24),40000,(1.0,0.82,0.6),size=14,rot=(math.radians(55),math.radians(-30),0))
        camera(Vector((-24,-26,10)),Vector((2,2,7.2)),lens=30,fstop=4.5)
    elif SC==8:
        guideway(-34,34,2.0)
        make_train(-20+T*0.8,2.0,RZ+1.6+1.28+0.35,L=24.0)
        # lit coil segment
        lx=-8+T*0.8
        box("lit",(lx,2.0,RZ+1.62),(2.4,2.2,0.08),glowC,0.01)
        arrow((10.0,2.0,RZ+4.6),(1,0,0),5.0,glowO,0.2)
        camera(Vector((22,-17,6.4)),Vector((7,2,7.6)),lens=30,fstop=3.5)
    else:
        guideway(-34,34,2.0)
        tx=-6+T*0.8
        make_train(tx,2.0,RZ+1.6+1.28+0.35,L=24.0)
        for k in range(6):
            lx=tx+22+k*3
            box("lit",(lx,2.0,RZ+1.62),(1.2,2.2,0.08),glowC if k%2==0 else glowO,0.01)
        camera(Vector((tx+30,-12,5.6)),Vector((tx+17,2,7.4)),lens=26,fstop=3.5)
else:
    raise SystemExit("unknown SCN")
S.cycles.samples=SMP
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
import numpy as np
im=Image.open(OUT).convert('RGB'); a=np.asarray(im).astype(np.float32)/255
h,w,_=a.shape; yy,xx=np.mgrid[0:h,0:w]; r=np.hypot((xx-w/2)/(w/2),(yy-h/2)/(h/2))
a=a*(1-0.38*np.clip(r-0.35,0,1)**1.6)[...,None]
g=np.random.default_rng(3).normal(0,0.012,(h,w,1)); a=np.clip(a+g,0,1)
Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2)).save(OUT)
