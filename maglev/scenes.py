import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rice','lib.py')).read()
exec(src.split("# ---------- materials ----------")[0])
import bpy, bmesh, math, random
from mathutils import Vector
import numpy as np
random.seed(7)
T=float(os.environ.get("TS","0"))
W.node_tree.nodes["Background"].inputs[0].default_value=(0.05,0.12,0.13,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.5

def pm(name,col,rough=0.5,metal=0.0,coat=0.0,emit=None,es=0.0,bumps=(),trans=0.0,ior=1.45,alpha=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Transmission Weight"].default_value=trans; b.inputs["IOR"].default_value=ior
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=es
    tc=nt.nodes.new("ShaderNodeTexCoord"); last=None
    for (kind,scale,strength,extra) in bumps:
        if kind=='noise':
            t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=scale; t.inputs["Detail"].default_value=12
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"]); out=t.outputs["Fac"]
        elif kind=='voro':
            t=nt.nodes.new("ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value=scale
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"]); out=t.outputs["Distance"]
        else:
            t=nt.nodes.new("ShaderNodeTexWave"); t.wave_type='BANDS'; t.bands_direction=extra or 'X'
            t.inputs["Scale"].default_value=scale; t.inputs["Distortion"].default_value=2; t.inputs["Detail"].default_value=1
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"]); out=t.outputs["Fac"]
        bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=strength; bm.inputs["Distance"].default_value=0.02
        nt.links.new(out,bm.inputs["Height"])
        if last is not None: nt.links.new(last,bm.inputs["Normal"])
        last=bm.outputs["Normal"]
    if last is not None: nt.links.new(last,b.inputs["Normal"])
    return m

def checker_mat(name,c1,c2,scale,rough=0.55):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); ck=nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value=scale; ck.inputs["Color1"].default_value=(*c1,1); ck.inputs["Color2"].default_value=(*c2,1)
    nt.links.new(tc.outputs["Object"],ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"],b.inputs["Base Color"])
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=60; n.inputs["Detail"].default_value=10
    nt.links.new(tc.outputs["Object"],n.inputs["Vector"])
    bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=0.12; nt.links.new(n.outputs["Fac"],bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=rough
    b.inputs["Coat Weight"].default_value=0.15
    return m

# ---------- materials ----------
white=pm("white",(0.88,0.86,0.80),0.3,coat=0.5,bumps=(("noise",200,0.05,None),))
steel=pm("steel",(0.42,0.40,0.38),0.35,metal=1.0,bumps=(("noise",400,0.08,None),("wave",80,0.15,"X")))
dsteel=pm("dsteel",(0.22,0.22,0.23),0.45,metal=1.0,bumps=(("noise",300,0.1,None),))
red=pm("red",(0.78,0.04,0.04),0.28,coat=0.9,bumps=(("noise",300,0.04,None),))
blue=pm("blue",(0.08,0.35,1.0),0.28,coat=0.9,emit=(0.05,0.2,0.8),es=0.6,bumps=(("noise",300,0.04,None),))
copper=pm("copper",(0.95,0.45,0.2),0.28,metal=1.0,bumps=(("wave",320,0.5,"Y"),))
copperZ=pm("copperZ",(0.72,0.36,0.17),0.28,metal=1.0,bumps=(("wave",320,0.5,"Z"),))
wood=pm("wood",(0.35,0.2,0.1),0.5,coat=0.2,bumps=(("wave",40,0.4,"Y"),("noise",100,0.2,None)))
wall=pm("wall",(0.13,0.38,0.38),0.8,bumps=(("noise",80,0.25,None),))
wall2=pm("wall2",(0.10,0.30,0.32),0.8,bumps=(("noise",80,0.25,None),))
conc=pm("conc",(0.55,0.54,0.52),0.85,bumps=(("noise",60,0.3,None),("voro",30,0.1,None)))
rubber=pm("rubber",(0.02,0.02,0.02),0.7)
yellow=pm("yellow",(0.95,0.7,0.05),0.3,coat=0.8)
green=pm("green",(0.1,0.5,0.15),0.5,coat=0.2,bumps=(("noise",80,0.3,None),))
teal=pm("teal",(0.05,0.55,0.6),0.3,coat=0.5,emit=(0.1,0.8,0.85),es=0.3)
glowC=pm("glowC",(0.3,0.8,1.0),0.2,emit=(0.3,0.8,1.0),es=6)
glowO=pm("glowO",(1.0,0.55,0.1),0.2,emit=(1.0,0.6,0.15),es=7)
glass=pm("glass",(0.7,0.9,0.95),0.05,trans=0.95,ior=1.4)
floor=checker_mat("floor",(0.05,0.20,0.21),(0.07,0.26,0.27),0.0 or 1.0)

def cube(name,loc,size,m,bw=0.0,rot=(0,0,0)): return box(name,loc,size,m,bw,rot)
def cyl(loc,r,h,m,rot=(0,0,0),seg=48):
    bpy.ops.mesh.primitive_cylinder_add(location=loc,radius=r,depth=h,vertices=seg,rotation=rot); o=bpy.context.object
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def sph(loc,sc,m,seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object; o.scale=sc
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def tubeP(pts,rad,m):
    cu=bpy.data.curves.new("t","CURVE"); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=5
    sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    sp.order_u=min(4,len(pts)); sp.use_endpoint_u=True
    o=bpy.data.objects.new("t",cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
def arrow(base,dirv,length,m,r=0.05):
    d=Vector(dirv).normalized(); tip=Vector(base)+d*length; sh=length*0.62
    rot=d.to_track_quat('Z','Y').to_euler()
    cyl(tuple(Vector(base)+d*sh/2),r,sh,m,rot,24)
    bpy.ops.mesh.primitive_cone_add(location=tuple(Vector(base)+d*(sh+(length-sh)/2)),radius1=r*2.4,radius2=0,depth=length-sh,vertices=24,rotation=rot)
    put(bpy.context.object,m)

# ---------- room ----------
def room(decor=True,rugx=0):
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,6,0)); put(bpy.context.object,floor)
    bpy.context.object.scale=(1,1,1)
    cube("bw",(0,8,3),(40,0.5,6),wall,0.0)
    cube("sw",(-9,3,3),(0.5,14,6),wall2,0.0)
    cube("base",(0,7.7,0.18),(40,0.14,0.36),wood,0.02)
    cube("basesw",(-8.7,3,0.18),(0.14,14,0.36),wood,0.02)
    if decor:
        # shelf with books and plant on back wall
        cube("shelf",(1.8,7.5,3.1),(4.2,0.7,0.12),wood,0.02)
        for i,(h,c) in enumerate([(0.55,red),(0.45,blue),(0.6,yellow),(0.5,green)]):
            cube("bk",(0.4+i*0.28,7.5,3.16+h/2),(0.22,0.5,h),c,0.01,rot=(0,0,0))
        cyl((3.3,7.5,3.35),0.25,0.5,pm("pot",(0.6,0.3,0.2),0.6),seg=24)
        for k in range(7):
            a=k/7*6.28; sph((3.3+0.28*math.cos(a),7.5+0.12*math.sin(a),3.9+0.12*(k%3)),(0.18,0.06,0.32),green,12)
        # fairy lights
        for k in range(14):
            x=-6+k*0.9; z=5.0-0.5*math.sin(k/13*math.pi)
            sph((x,7.3,z),(0.07,0.07,0.07),pm("fl",(1,0.8,0.4),0.3,emit=(1,0.75,0.35),es=14),8)
        # wall pegboard + frame
        cube("frame",(-3.3,7.55,3.4),(1.6,0.08,1.1),wood,0.03); cube("pic",(-3.3,7.48,3.4),(1.4,0.05,0.9),pm("pic",(0.1,0.35,0.45),0.4),0.01)
        # lamp
        cyl((-6.4,6.3,0.05),0.5,0.1,dsteel); cyl((-6.4,6.3,1.4),0.05,2.7,dsteel)
        bpy.ops.mesh.primitive_cone_add(location=(-6.4,6.3,3.0),radius1=0.8,radius2=0.25,depth=0.9,vertices=48); put(bpy.context.object,pm("shade",(0.9,0.85,0.7),0.6,emit=(1,0.85,0.55),es=1.2))
        # crates and toy cubes
        cube("crate",(-5.5,4.8,0.45),(1.2,1.2,0.9),wood,0.03); cube("crate2",(-5.5,4.8,1.15),(0.8,0.8,0.5),wood,0.03,rot=(0,0,0.5))
        cube("toy1",(-2.0,3.0,0.2),(0.4,0.4,0.4),yellow,0.06,rot=(0,0,0.4)); cube("toy2",(2.8,2.2,0.2),(0.4,0.4,0.4),blue,0.06,rot=(0,0,0.9))
        cube("toy3",(3.4,3.4,0.2),(0.4,0.4,0.4),red,0.06,rot=(0,0,0.2))
        # screws and nut on floor
        for (x,y) in ((1.0,1.0),(1.3,0.8),(-1.2,2.2)):
            cyl((x,y,0.04),0.04,0.35,steel,(0,math.pi/2,random.random()*3),12)
    # light
    light('AREA',(-4,-3,7),900,(1,0.88,0.7),size=5,rot=(math.radians(35),math.radians(-30),0))
    light('AREA',(6,-2,4),260,(0.7,0.85,1),size=5,rot=(math.radians(60),math.radians(40),0))
    light('AREA',(0,6,5),300,(1,0.6,0.3),size=3,rot=(math.radians(180),0,0))
    light('AREA',(0,-5,2.2),110,(1,0.95,0.85),size=4,rot=(math.radians(90),0,0))

def bar_magnet(loc,rot=(0,0,0),L=1.6,w=0.5,h=0.4,flip=False):
    # returns parent empty
    e=bpy.data.objects.new("mag",None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=rot
    a,b=(red,blue) if not flip else (blue,red)
    for s,m in ((-1,a),(1,b)):
        o=cube("mg",(0,0,0),(L/2,w,h),m,0.03); o.location=(s*L/4,0,0); o.parent=e
    return e

def beam_section(L=8.0,gap=0.1,y0=0.0,lit=None,top_z=0.0,mag_h=0.5):
    """cutaway of vehicle wrapped around steel T beam; extruded +Y from y0"""
    zf0,zf1=1.05,1.22  # flange
    cube("flange",(0,y0+L/2,(zf0+zf1)/2),(2.3,L,zf1-zf0),steel,0.01)
    cube("stem",(0,y0+L/2,(zf0+0.1)/2+0.05),(0.44,L,zf0-0.1),steel,0.01)
    cube("beambase",(0,y0+L/2,0.05),(1.1,L,0.1),dsteel,0.01)
    # vehicle
    zb=zf0-gap-mag_h-0.12
    cube("vtop",(0,y0+L/2,1.6+0.2),(3.4,L,0.5),white,0.08)
    for s in (-1,1):
        cube("vwall",(s*1.58,y0+L/2,(zb+1.6)/2+0.1),(0.24,L,1.6-zb+0.4),white,0.06)
        cube("vfloor",(s*1.0,y0+L/2,zb),(1.4,L,0.24),white,0.06)
        # magnets: core red top (N) / blue bottom (S), coil around
        cx=s*0.86
        cube("core",(cx,y0+L/2,zf0-gap-mag_h/2),(0.58,L,mag_h),red,0.02)
        cube("coreb",(cx,y0+L/2,zf0-gap-mag_h*0.78),(0.58,L,mag_h*0.44),blue,0.02)
        for k in range(8):
            yk=y0+0.4+k*(L-0.8)/7
            pass
        for sx in (-1,1): cube("coil",(cx+sx*0.35,y0+L/2,zf0-gap-mag_h/2),(0.12,L-0.02,mag_h*1.04),copper,0.02)
    return zb

def vehicle_hang(gap,y0=0.0): pass

def cam_cut(dx=0.0,dz=0.0,dist=6.2,lens=45,yaw=0.0):
    tgt=Vector((dx,0.3,1.1+dz))
    loc=Vector((dx+dist*math.sin(yaw)*0.35,-dist,1.45+dz+0.3))
    return camera(loc,tgt,lens=lens,fstop=5.0)

# ---------- scenes ----------
SC=int(os.environ.get("SCN","1"))
if SC==1: # hook: two magnets repel
    room()
    bar_magnet((-1.25,1.2,0.3),(0,0,0.0),L=1.7,w=0.7,h=0.55,flip=True)
    bar_magnet((1.25,1.2,0.3),(0,0,0.0),L=1.7,w=0.7,h=0.55)
    cube("gap",(0,1.2,0.04),(0.0001,0.0001,0.0001),white)
    for yy in (-0.35,0,0.35):
        tubeP([(-0.4,1.2+yy,0.62),(-0.12,1.2+yy*2.4,0.7+abs(yy)*1.4),(0.12,1.2+yy*2.4,0.7+abs(yy)*1.4),(0.4,1.2+yy,0.62)],0.02,glowC)
    arrow((-0.45,0.7,0.62),(-1,0,0),0.6,glowO,0.05); arrow((0.45,0.7,0.62),(1,0,0),0.6,glowO,0.05)
    camera(Vector((0.3,-2.4,1.5)),Vector((0,1.2,0.45)),lens=34,fstop=3.2)
elif SC==3: # flips and slams
    room()
    bar_magnet((0.35,1.5,0.17),(0,math.radians(8),math.radians(60)),flip=True)
    bpy.ops.mesh.primitive_cube_add(location=(0,1.45,1.15),rotation=(math.radians(14),math.radians(-18),math.radians(8)))
    o=bpy.context.object; o.scale=(1.0,1.2,0.55); bevel(o,0.1); put(o,white)
    bar_magnet((-1.2,1.1,0.9),(0,math.radians(65),math.radians(20)),L=1.2)
    for a in (-1,1): arrow((a*1.6,1.45,1.6),(a*0.6,0,-1),0.7,glowO,0.04)
    camera(Vector((0.5,-2.7,1.3)),Vector((0,1.4,0.8)),lens=38,fstop=3.5)
elif SC==4: # hang, magnets pull from below
    room(decor=False)
    zb=beam_section(L=9,gap=0.12)
    for s in (-1,1):
        arrow((s*0.86,-0.12,zb+0.15),(0,0,1),0.9,glowO,0.06)
    cam_cut(dist=7.4,dz=0.1)
elif SC==5: # too close -> slams into beam
    room(decor=False)
    zb=beam_section(L=9,gap=0.01)
    for s in (-1,1):
        for k in range(5):
            a=k*1.3+s; sph((s*(0.86+0.28*math.cos(a)),0.1,1.05+0.05*math.sin(a)),(0.045,0.045,0.045),pm("sp",(1,0.9,0.4),0.3,emit=(1,0.85,0.3),es=9),8)
    arrow((0.0,0.1,0.5),(0,0,1),0.6,glowO,0.06)
    cam_cut(dist=5.6,dz=-0.2)
elif SC==7: # sensor holds the gap
    room(decor=False)
    zb=beam_section(L=9,gap=0.12)
    # sensor blocks on the vehicle wall tops facing the beam
    for s in (-1,1):
        cube("sens",(s*0.36,0.3,1.05-0.12-0.12),(0.16,0.4,0.16),teal,0.02)
        cube("lens",(s*0.36,0.3,1.05-0.13),(0.07,0.07,0.02),glowC)
        for k in range(6): sph((s*0.36,0.3,1.0+k*0.01),(0.012,0.012,0.012),glowC,6)
    # ruler dimension marker
    cube("dimline",(-1.35,0.2,1.0),(0.015,0.015,0.14),yellow); cube("dl2",(-1.35,0.2,1.2),(0.12,0.015,0.015),yellow)
    cam_cut(dist=3.6,dz=-0.1,lens=50)
elif SC in (8,9,10):
    if SC!=10: room(decor=True)
    # rail
    LR=40
    if SC!=10:
        cube("rail",(0,LR/2-2,0.6),(1.6,LR,0.7),conc,0.05)
        cube("railtop",(0,LR/2-2,1.02),(2.4,LR,0.14),steel,0.01)
        for k in range(30):
            y=k*1.2-1.5
            lit=(k==int(T*0.9)+4)
            cube("coil",(0,y,1.12),(2.0,0.5,0.12),copperZ,0.02)
            if lit: cube("lit",(0,y,1.2),(2.1,0.56,0.06),glowC,0.01)
        # vehicle body
        yy=2.0+T*0.8*(1 if SC==9 else 0)
        cube("veh",(0,yy,1.9),(2.4,3.0,1.1),white,0.2)
        cube("vwin",(0,yy-1.52,2.0),(1.8,0.02,0.4),glass)
        cube("skirtL",(-1.15,yy,1.35),(0.12,3.0,0.5),white,0.05); cube("skirtR",(1.15,yy,1.35),(0.12,3.0,0.5),white,0.05)
        arrow((0,yy+2.2,1.45),(0,1,0),1.1,glowO,0.07)
        camera(Vector((2.6,-3.2,1.55 if SC==8 else 1.2)),Vector((0,yy+2.5,1.2)),lens=36 if SC==8 else 28,fstop=2.8)
    else:
        # reveal: train on elevated guideway at golden hour
        W.node_tree.nodes["Background"].inputs[0].default_value=(0.45,0.6,0.85,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.9
        bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-0.01)); put(bpy.context.object,pm("ground",(0.18,0.3,0.12),0.9,bumps=(("noise",20,0.4,None),)))
        for k in range(14):
            cube("pillar",(0,k*6-6,2.4),(1.0,1.2,4.8),conc,0.05)
        cube("guide",(0,60,5.0),(3.4,160,0.5),conc,0.06); cube("gtop",(0,60,5.3),(2.6,160,0.12),steel,0.01)
        cube("gl",(-1.5,60,5.45),(0.1,160,0.5),conc,0.03); cube("gr",(1.5,60,5.45),(0.1,160,0.5),conc,0.03)
        # train: long streamlined body (lathe along Y)
        import bmesh as _b
        prof=[(0.0,0),(0.4,0.15),(0.8,0.5),(1.05,1.4),(1.12,3),(1.12,16)]
        me=bpy.data.meshes.new("tr"); bm_=_b.new()
        rings=[]; seg=64
        for i in range(seg):
            a=2*math.pi*i/seg
            r=[]
            for (rad,yv) in prof: r.append(bm_.verts.new((rad*math.cos(a)*1.05,yv,1.1+rad*math.sin(a)*0.78)))
            rings.append(r)
        for i in range(seg):
            A=rings[i]; B=rings[(i+1)%seg]
            for k in range(len(prof)-1): bm_.faces.new((A[k],B[k],B[k+1],A[k+1]))
        bm_.to_mesh(me); tr=bpy.data.objects.new("tr",me); bpy.context.collection.objects.link(tr)
        for p in me.polygons: p.use_smooth=True
        tr.location=(0,4.0,5.45); tr.rotation_euler=(0,0,math.pi); sd=tr.modifiers.new("s","SUBSURF"); sd.levels=1; sd.render_levels=2
        put(tr,white)
        cube("stripe",(0,10.2,6.0),(2.25,12,0.18),pm("str",(0.04,0.4,0.8),0.3,coat=0.8))
        bpy.ops.mesh.primitive_uv_sphere_add(location=(0,-0.2,6.1),segments=24,ring_count=12); w=bpy.context.object; w.scale=(0.8,0.5,0.3); put(w,glass)
        # distant hills
        for hx,hs in ((-40,30),(25,38),(-90,45),(70,50)):
            sph((hx,200,0),(hs*1.4,hs*0.6,hs*0.5),pm("hill",(0.2,0.3,0.25),0.9),24)
        light('AREA',(-30,-20,15),9000,(1,0.7,0.4),size=14,rot=(math.radians(60),math.radians(-30),0))
        light('AREA',(30,10,25),2500,(0.7,0.85,1),size=20,rot=(math.radians(120),math.radians(20),0))
        camera(Vector((9.0,-8.0,4.0)),Vector((0,11,6.2)),lens=28,fstop=3.5)
else:
    raise SystemExit("unknown SCN")
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=-0.2
bpy.ops.render.render(write_still=True)
