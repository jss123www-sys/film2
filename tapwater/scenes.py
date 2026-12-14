# Israeli tap water ("מי הברז בישראל"), line B, 15.12.2026. Units: 1 = 10 cm.
# Starts from the library: fivesec set (kitchen, floor, lab bench, blobs, materials) on top of caffeine/knuckles.
# New parts: sky world + sun, ocean (OCEAN modifier), desalination plant, RO pressure hall, filter net macro,
# kitchen sink + faucet + glass of water, water main to a town, test-tube tray, balance scale, PET bottle.
# Lighting rule (Levi 15.12): nothing self-lit except real light sources; every object takes scene light and shadow.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler
TD=os.path.dirname(os.path.abspath(__file__)); FD=os.path.join(TD,'..','fivesec')
_f=open(os.path.join(FD,'scenes.py')).read()
_h=_f.split("\n# ---------------- scenes ----------------")[0].replace("FD=os.path.dirname(os.path.abspath(__file__))","FD=%r"%FD)
exec(_h)
GLOSS_OK=GLOSS_OK+("water","glassT","chrome","sea","pet","pipeB","ro","salt","mgB","dropW","tubeg","liq","sinkS","brass","capB")
DOME=bpy.data.objects.get("dome")
random.seed(21)
def metal(m,v=1.0):
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=v; return m
WATER=pm("water",(0.86,0.95,1.0),0.02,trans=1.0,ior=1.33)
GLASST=pm("glassT",(0.95,0.97,1.0),0.02,trans=1.0,ior=1.5)
CHROME=metal(pm("chrome",(0.9,0.9,0.92),0.12))
SAND=pm("sand",(0.78,0.66,0.46),0.9,bumps=(('noise',260,0.4,None),('voro',70,0.2,None)))
CONC=pm("conc",(0.58,0.58,0.56),0.85,bumps=(('noise',50,0.2,None),('voro',200,0.1,None)))
BLD=pm("bld",(0.84,0.85,0.85),0.6,bumps=(('noise',30,0.05,None),))
WIN=pm("win",(0.10,0.14,0.18),0.15,coat=0.6)
PIPEB=pm("pipeB",(0.06,0.24,0.55),0.32,coat=0.3)
RO=pm("ro",(0.90,0.90,0.88),0.3,coat=0.4)
SALT=pm("salt",(0.96,0.96,0.98),0.22,trans=0.25,ior=1.54)
CA=pm("ca",(0.95,0.92,0.86),0.6,bumps=(('noise',200,0.2,None),))
MGB=metal(pm("mgB",(0.72,0.74,0.78),0.22),0.85)
DROPW=pm("dropW",(0.55,0.80,1.0),0.03,trans=0.92,ior=1.33)
NETM=pm("netm",(0.86,0.84,0.80),0.55,bumps=(('noise',300,0.1,None),))
GRASS=pm("grass",(0.18,0.30,0.10),0.9,bumps=(('noise',120,0.4,None),('voro',40,0.2,None)))
ROOF=pm("roof",(0.55,0.20,0.12),0.7,bumps=(('wave',60,0.2,'X'),))
WALLH=pm("wallh",(0.88,0.84,0.76),0.8,bumps=(('noise',40,0.1,None),))
# ---------------- world / outdoor ----------------
def sky_world(sun_rot=(52,0,-35),energy=3.2):
    nt=W.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"],sp.inputs[0])
    cr=nt.nodes.new("ShaderNodeValToRGB"); e=cr.color_ramp.elements; e[0].position=0.0; e[0].color=(0.70,0.78,0.86,1); e[1].position=0.5; e[1].color=(0.16,0.34,0.66,1)
    nt.links.new(sp.outputs["Z"],cr.inputs[0])
    bg=nt.nodes.new("ShaderNodeBackground"); bg.inputs[1].default_value=0.9; nt.links.new(cr.outputs[0],bg.inputs[0])
    out=nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0],out.inputs[0])
    if DOME: DOME.hide_render=True
    sun=bpy.data.lights.new("sun",'SUN'); sun.energy=energy; sun.angle=math.radians(1.5); sun.color=(1,0.94,0.84)
    so=bpy.data.objects.new("sun",sun); bpy.context.collection.objects.link(so); so.rotation_euler=Euler(tuple(math.radians(a) for a in sun_rot))
    S.view_settings.exposure=-1.6
def sea_mat():
    m=bpy.data.materials.new("sea"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(0.012,0.07,0.09,1); b.inputs["Roughness"].default_value=0.05; b.inputs["Specular IOR Level"].default_value=0.6
    b.inputs["Subsurface Weight"].default_value=0.2; b.inputs["Subsurface Radius"].default_value=(0.1,0.5,0.6); b.inputs["Subsurface Scale"].default_value=2.0
    tc=nt.nodes.new("ShaderNodeTexCoord"); nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=0.4; nz.inputs["Detail"].default_value=10
    nt.links.new(tc.outputs["Object"],nz.inputs[0]); bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.15; bp.inputs["Distance"].default_value=0.5
    nt.links.new(nz.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
SEAM=sea_mat()
def ocean(t=0.0,sc=10.0,loc=(0,0,0),spatial=60,res=12,wind=9.0,chop=1.1,rep=4,m=None):
    me=bpy.data.meshes.new("sea"); o=bpy.data.objects.new("sea",me); bpy.context.collection.objects.link(o)
    oc=o.modifiers.new("oc","OCEAN"); oc.geometry_mode='GENERATE'; oc.spatial_size=spatial; oc.resolution=res; oc.wind_velocity=wind
    oc.choppiness=chop; oc.time=t; oc.repeat_x=rep; oc.repeat_y=rep; oc.random_seed=3; oc.wave_alignment=0.4; oc.wave_direction=math.radians(80)
    me.materials.append(m or SEAM); o.scale=(sc,sc,sc); o.location=loc
    sm=o.modifiers.new("sm","SMOOTH"); sm.iterations=1
    for p in me.polygons: p.use_smooth=True
    return o
def gable_house(x,y,w=60,d=50,h=45,rz=0.0,name="h"):
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=(x,y,0); root.rotation_euler=(0,0,rz)
    b=box(name+"w",(0,0,h/2),(w,d,h),WALLH,1.0); b.parent=root
    for s in (-1,1):
        r=box(name+"r",(0,s*d*0.27,h+d*0.17),(w*1.08,d*0.62,2.0),ROOF,0.3,rot=(s*math.radians(-33),0,0)); r.parent=root
    for k in range(-1,2):
        wn=box(name+"n",(k*w*0.3,-d/2-0.2,h*0.55),(w*0.14,0.6,h*0.25),WIN,0.2); wn.parent=root
    return root
def plant(cx=0,cy=0):
    """seawater desalination plant on the shore: low white halls, a tall block, tanks, a big intake pipe running into the sea"""
    box("hall1",(cx,cy,60),(520,220,120),BLD,3.0); box("hall2",(cx+380,cy+60,90),(260,260,180),BLD,3.0)
    box("tower",(cx-300,cy+40,160),(120,120,320),BLD,3.0)
    for i in range(9): box("hw%d"%i,(cx-220+i*55,cy-110.5,85),(30,1.2,40),WIN,0.3)
    for i in range(5): box("tw%d"%i,(cx-300,cy-20.5,90+i*48),(80,1.2,22),WIN,0.3)
    for i in range(3): cyl((cx+620+i*130,cy+40,70),55,140,pm("tank%d"%i,(0.78,0.80,0.82),0.4),seg=48)
    for k in range(4): cyl((cx-200+k*130,cy-125,14+k%2*10),6,230,PIPEB,rot=(0,math.pi/2,0),seg=32)
    for k in range(12): box("rf%d"%k,(cx-240+k*44,cy+20,125),(26,30,10),pm("rfu",(0.55,0.57,0.6),0.5),1.0)
    for k in range(40): box("fn%d"%k,(cx-700+k*40,cy-170,10),(1.5,1.5,20),CHROME,0.2)
    box("fnr",(cx+80,cy-170,19),(1600,1.0,1.0),CHROME,0.2)
    box("stripe",(cx,cy-110.7,108),(520,0.6,6),PIPEB,0.2)
def beach(z=2.0):
    o=box("beach",(0,1400,z-4),(6000,2400,8),SAND,0.0)
    tx=bpy.data.textures.new("dun",'CLOUDS'); tx.noise_scale=200; d=o.modifiers.new("d","DISPLACE"); d.texture=tx; d.strength=4.0
    sub=o.modifiers.new("s","SUBSURF"); sub.levels=4; sub.render_levels=4; o.modifiers.move(1,0)
    return o
def shell(prof,th):
    """(z,r) outline -> thin-walled vessel outline (outer up, inner back down), so glass and water are separate layers"""
    inner=[(max(z,th),max(r-th,0.0)) for z,r in prof][::-1]; return list(prof)+inner
GLASSPROF=[(0,0.0),(0.0,0.40),(1.38,0.43)]
def vessel(name,prof,th,m,loc,seg=64):
    """unused: a solidified glass wall rendered black next to water (15.12); single lathe sheets render clear"""
    o=lathe_m(name,prof,m,loc=loc,seg=seg); bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for pg in o.data.polygons: pg.use_smooth=True
    sd=o.modifiers.new("so","SOLIDIFY"); sd.thickness=th; sd.offset=-1.0; sd.use_even_offset=True; sd.use_quality_normals=True
    return o
# ---------------- kitchen sink ----------------
def counter_sink(cx=0,cy=0):
    top=pm("ctopS",(0.80,0.78,0.74),0.35,bumps=(('noise',80,0.08,None),('voro',300,0.05,None)))
    h=9.0; hw,hd=2.6,2.0
    box("ct1",(cx,cy+hd/2+3.0,h),(30,6.0-0.0,0.4),top,0.05); box("ct2",(cx,cy-hd/2-3.0,h),(30,6.0,0.4),top,0.05)
    box("ct3",(cx-hw/2-7.0,cy,h),(14,hd,0.4),top,0.05); box("ct4",(cx+hw/2+7.0,cy,h),(14,hd,0.4),top,0.05)
    sinkS=metal(pm("sinkS",(0.86,0.87,0.89),0.32,bumps=(('wave',600,0.05,'X'),)),1.0)
    l=light('AREA',(cx-1.5,cy-2.5,h+7),900,(1,0.95,0.88),size=3); aim(l,(cx,cy,h-1.2))
    l=light('AREA',(cx+2.5,cy-1.0,h+3),250,(0.8,0.9,1.0),size=2); aim(l,(cx,cy,h-1.0))
    box("sb",(cx,cy,h-1.8),(hw,hd,0.1),sinkS,0.05)
    for s in (-1,1):
        box("sw",(cx+s*hw/2,cy,h-0.9),(0.1,hd,1.8),sinkS,0.03); box("sw2",(cx,cy+s*hd/2,h-0.9),(hw,0.1,1.8),sinkS,0.03)
    cyl((cx,cy,h-1.74),0.25,0.03,sinkS)
    cabinets(cy+6.0)
    box("tiles",(cx,cy+4.6,h+6),(30,0.2,12),pm("wtile",(0.86,0.87,0.86),0.3,bumps=(('noise',60,0.03,None),)),0.0)
    # faucet: base, gooseneck, aerator
    cyl((cx,cy+1.4,h+0.35),0.22,0.5,CHROME)
    pts=[(cx,cy+1.4,h+0.5),(cx,cy+1.4,h+2.6),(cx,cy+1.2,h+3.3),(cx,cy+0.7,h+3.5),(cx,cy+0.25,h+3.2),(cx,cy+0.1,h+2.8)]
    tube("neck",pts,0.12,CHROME)
    cyl((cx,cy+0.1,h+2.72),0.13,0.16,CHROME)
    lever=box("lev",(cx+0.35,cy+1.4,h+0.95),(0.7,0.1,0.1),CHROME,0.04,rot=(0,math.radians(-20),0))
    # props: soap bottle, sponge, plant pot, dish rack
    lathe_m("soap",[(0,0.35),(0.9,0.38),(1.0,0.3),(1.2,0.08),(1.4,0.08)],pm("soap",(0.25,0.55,0.4),0.3,trans=0.4),loc=(cx-2.6,cy+1.6,h+0.2))
    box("sponge",(cx-1.9,cy+1.2,h+0.32),(0.8,0.5,0.25),pm("spg",(0.95,0.75,0.15),0.95,bumps=(('voro',90,0.6,None),)),0.05)
    lathe_m("pot",[(0,0.45),(0.9,0.55),(0.95,0.6)],pm("pot",(0.6,0.32,0.2),0.8),loc=(cx+3.2,cy+2.2,h+0.2))
    for i in range(7): sph((cx+3.2+0.25*math.cos(i),cy+2.2+0.25*math.sin(i),h+1.3+0.1*i),(0.35,0.12,0.04),pm("leaf%d"%i,(0.12,0.38,0.12),0.6),12)
    return h
def glass_of_water(loc,fill=0.8,slosh=0.0,name="gl"):
    x,y,z=loc
    lathe_m(name,GLASSPROF,GLASST,loc=loc)
    hgt=max(0.06,1.3*fill)
    w=cyl((x,y,z+0.03+hgt/2),0.368,hgt,WATER,seg=64)
    if slosh:   # a separate rippled surface disc; the cylinder edge stays clean
        bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,segments=64,radius=0.367); me=bpy.data.meshes.new(name+"top"); bm.to_mesh(me); bm.free()
        o=bpy.data.objects.new(name+"top",me); bpy.context.collection.objects.link(o); me.materials.append(WATER); o.location=(x,y,z+0.03+hgt+0.004)
        sb=o.modifiers.new("s","SUBSURF"); sb.levels=5; sb.render_levels=5; sb.subdivision_type='SIMPLE'
        tx=bpy.data.textures.new(name+"s",'CLOUDS'); tx.noise_scale=0.45; tx.noise_depth=0; d=o.modifiers.new("d","DISPLACE"); d.texture=tx; d.strength=slosh*0.5; d.texture_coords='GLOBAL'
        sm=o.modifiers.new("sm","SMOOTH"); sm.iterations=6; sm.factor=0.8
        sd=o.modifiers.new("so","SOLIDIFY"); sd.thickness=0.01
    return w
def stream(top,bot,r=0.07,wob=0.0):
    pts=[]; n=10
    for i in range(n+1):
        t=i/n; p=Vector(top).lerp(Vector(bot),t); p.x+=wob*math.sin(t*9+wob*40)*0.02; pts.append(tuple(p))
    return tube("stream",pts,r,WATER)
# ---------------- membrane / net ----------------
def net(x=0.0,size=6.0,pitch=0.22,r=0.035,m=None):
    """woven filter net in the YZ plane at x"""
    bm=bmesh.new(); n=int(size/pitch)
    for k in range(-n//2,n//2+1):
        for ax in (0,1):
            res=bmesh.ops.create_cone(bm,cap_ends=False,segments=8,radius1=r,radius2=r,depth=size)
            vs=res['verts']; c=k*pitch
            Mr=Matrix.Rotation(math.pi/2,4,'X') if ax==0 else Matrix.Identity(4)
            bmesh.ops.transform(bm,matrix=Matrix.Translation((x+0.02*math.sin(k*1.7),0 if ax==0 else c,c if ax==0 else 0))@Mr,verts=vs)
    me=bpy.data.meshes.new("net"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("net",me); bpy.context.collection.objects.link(o); me.materials.append(m or NETM)
    for p in me.polygons: p.use_smooth=True
    return o
def cubes(P,size,m,seed=1,name="salt"):
    P=np.asarray(P,np.float32); rr=np.random.default_rng(seed)
    bm=bmesh.new()
    for p in P:
        res=bmesh.ops.create_cube(bm,size=size*(0.8+0.4*rr.random())); M=Matrix.Translation(Vector(p.tolist()))@Euler(tuple(rr.random(3)*6.28)).to_matrix().to_4x4()
        bmesh.ops.transform(bm,matrix=M,verts=res['verts'])
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    bv=o.modifiers.new("b","BEVEL"); bv.width=size*0.08; bv.segments=2
    return o
def net_set(cam_k=0.0):
    """the macro set around the net: soft blue-grey studio so water drops read as water"""
    nt=W.node_tree; bgn=nt.nodes.get("Background")
    if bgn: bgn.inputs[0].default_value=(0.05,0.09,0.12,1); bgn.inputs[1].default_value=0.4
    if DOME: DOME.hide_render=True
    box("nfloor",(0,0,-3.4),(40,40,0.2),pm("nfl",(0.20,0.27,0.30),0.7,bumps=(('noise',20,0.2,None),)),0.0)
    net(0.0)
    for s in (-1,1): box("frame",(0,s*3.05,0),(0.3,0.3,6.4),CHROME,0.05); box("frame2",(0,0,s*3.05),(0.3,6.4,0.3),CHROME,0.05)
    l=light('AREA',(-6,-7,6),2600,(1,0.92,0.8),size=6); aim(l,(0,0,0))
    l=light('AREA',(7,-3,2),900,(0.7,0.85,1.0),size=5); aim(l,(0,0,0))
    l=light('AREA',(3,8,5),1400,(0.9,0.95,1.0),size=5); aim(l,(0,0,0))
def flow_particles(U,n,seed,left=-6.0,stop=None,size=0.09,m=None,kind="drop",bounce=False,lane=2.6,speed=1.0):
    """particles travel +x toward the net at x=0. stop=None: they pass; else they stop at x=-stop and bounce back"""
    rr=np.random.default_rng(seed); y=rr.uniform(-lane,lane,n); z=rr.uniform(-lane,lane,n); ph=rr.random(n)
    x=left+((U*speed+ph)%1.0)*(-left*2.0)
    if stop is not None:
        hit=x>-stop; over=x+stop
        x=np.where(hit,-stop-np.abs(np.sin(over*1.2))*1.2,x)
    P=np.stack([x,y,z],1)
    if kind=="drop": return blobs(P,np.full(n,size),m or DROPW,sub=2,name="drops")
    if kind=="salt": return cubes(P,size,SALT,seed=seed)
    return blobs(P,np.full(n,size),m,sub=2,name=kind)
# ---------------- lab / tray / scale ----------------
def text3d(txt,loc,size,col,rot=(math.radians(90),0,0),name="t"):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=txt; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=size; cu.extrude=size*0.12; cu.bevel_depth=size*0.02; cu.bevel_resolution=3
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    o.data.materials.append(pm(name+"m",col,0.35)); return o
TUBEG=pm("tubeg",(0.95,0.97,1.0),0.03,trans=1.0,ior=1.47)
LIQ=pm("liq",(0.80,0.92,1.0),0.05,trans=0.85,ior=1.33)
LIQR=pm("liqR",(0.85,0.08,0.05),0.1,trans=0.4,ior=1.33)
def test_tube(x,y,z0=0.0,h=1.4,r=0.12,fill=0.6,m=None,name="tt"):
    lathe_m(name,[(0,0.0),(0.04,r*0.7),(r,r),(h,r)],TUBEG,loc=(x,y,z0),seg=24)
    if fill>0: cyl((x,y,z0+0.15+h*fill/2),r-0.022,h*fill,m or LIQ,seg=20)
def tray(cx=0,cy=0,n=10,pitch=0.36,red=None,redk=0.0):
    box("tray",(cx,cy,0.25),(n*pitch+0.3,n*pitch+0.3,0.5),pm("trayM",(0.88,0.90,0.92),0.5),0.05)
    for i in range(n):
        for j in range(n):
            x=cx+(i-(n-1)/2)*pitch; y=cy+(j-(n-1)/2)*pitch
            isred=red is not None and (i,j)==red and redk>0
            test_tube(x,y,0.3,fill=0.55,m=LIQR if isred else LIQ,name="tt%d_%d"%(i,j))
            if isred: cyl((x,y,0.3+1.47),0.15,0.12,pm("capR",(0.8,0.05,0.04),0.4))
            else: cyl((x,y,0.3+1.47),0.15,0.12,pm("capB",(0.15,0.35,0.75),0.4))
BRASS=metal(pm("brass",(0.78,0.58,0.26),0.25),1.0)
def pet_bottle(loc,name="pet"):
    PET=pm("pet",(0.85,0.93,1.0),0.04,trans=1.0,ior=1.45)
    prof=[(0,0.0),(0.05,0.32),(0.2,0.36),(0.25,0.33),(0.32,0.37),(1.5,0.37),(1.6,0.34),(1.7,0.37),(2.3,0.37),(2.75,0.16),(2.95,0.12),(3.15,0.12)]
    lathe_m(name,prof,PET,loc=loc,seg=48)
    x,y,z=loc
    cyl((x,y,z+1.35),0.35,1.8,WATER,seg=48)
    cyl((x,y,z+3.2),0.135,0.18,pm("capB",(0.1,0.3,0.75),0.4),seg=32)
    cyl((x,y,z+1.95),0.375,0.6,pm("lab",(0.15,0.45,0.85),0.5),seg=48)   # plain label band, no logo
def balance(cx,cy,ang):
    """two-pan brass balance; ang = beam tilt (rad); returns pan centres"""
    base=pm("bwood",(0.30,0.16,0.07),0.5,bumps=(('wave',25,0.2,'X'),))
    box("bbase",(cx,cy,0.25),(5.2,1.8,0.5),base,0.12); cyl((cx,cy,2.9),0.14,4.8,BRASS)
    sph((cx,cy,5.4),(0.26,0.26,0.26),BRASS,24)
    L=2.0; c=Vector((cx,cy,5.3)); d=Vector((math.cos(ang),0,math.sin(ang)))
    box("beam",tuple(c),(2*L,0.16,0.16),BRASS,0.05,rot=(0,-ang,0))
    pans=[]
    for s in (-1,1):
        e=c+d*L*s; top=e; pan=Vector((e.x,e.y,e.z-3.9))
        for k in range(3):
            a=k*2.094; q=pan+Vector((0.75*math.cos(a),0.75*math.sin(a),0.1))
            tube("ch%d%d"%(s,k),[tuple(top),tuple(q)],0.012,BRASS)
        lathe_m("pan%d"%s,[(0,0.0),(0.06,0.75),(0.16,0.9)],BRASS,loc=tuple(pan),seg=48)
        pans.append(pan)
    return pans
# ---------------- town / pipe ----------------
def landscape():
    g=box("ground",(0,0,-2),(8000,8000,4),GRASS,0.0)
    tx=bpy.data.textures.new("hill",'CLOUDS'); tx.noise_scale=900
    sub=g.modifiers.new("s","SUBSURF"); sub.levels=5; sub.render_levels=5; sub.subdivision_type='SIMPLE'
    d=g.modifiers.new("d","DISPLACE"); d.texture=tx; d.strength=30; d.mid_level=0.6
    return g
def water_main(y0=-2000,y1=2500,z=14,r=8):
    cyl((0,(y0+y1)/2,z),r,y1-y0,PIPEB,rot=(math.pi/2,0,0),seg=48)
    for yy in range(int(y0),int(y1),120):
        box("sup",(0,yy,z/2-2),(r*1.6,4,z),CONC,0.5); cyl((0,yy,z),r*1.08,2.5,CHROME,rot=(math.pi/2,0,0),seg=48)
def town(cy=2600):
    rr=random.Random(4)
    for i in range(-6,7):
        for j in range(0,4):
            if rr.random()<0.2: continue
            gable_house(i*120+rr.uniform(-15,15),cy+j*130+rr.uniform(-15,15),w=rr.uniform(50,75),d=rr.uniform(45,60),h=rr.uniform(35,55),rz=rr.uniform(-0.15,0.15),name="h%d%d"%(i,j))
    for k in range(18):
        x=rr.uniform(-800,800); y=rr.uniform(cy-250,cy+600)
        cyl((x,y,15),2.5,30,pm("trunk",(0.25,0.16,0.08),0.8),seg=12)
        sph((x,y,40),(18,18,22),pm("crown%d"%(k%3),(0.14+0.03*(k%3),0.32,0.10),0.8),16)
# ---------------- scenes ----------------
if SCN==1:     # hook: kitchen tap fills a glass; camera pushes in and dives into the water
    h=counter_sink(); lights(0.7)
    if DOME: DOME.hide_render=True
    fill=0.15+0.65*eo(U/0.8)
    glass_of_water((0,0.12,h-1.74),fill=fill,slosh=0.04)
    stream((0,0.1,h+2.62),(0,0.12,h-1.74+0.1+1.3*fill),r=0.07,wob=U)
    k=ss_((U-0.4)/0.6); ws=h-1.74+0.05+1.3*fill
    cp=lerp((-0.7,-2.3,h+2.4),(0.0,-0.10,ws+0.55),k); camera(cp,(0,0.12,lerp((h-0.7,),(ws-0.15,),k)[0]),lens=32+14*k,fstop=2.8)
elif SCN==2:   # the sea: waves roll toward a desalination plant on the shore
    sky_world(); ocean(t=2.0+U*2.5,sc=10.0,loc=(-2700,-5100,0),rep=10); beach(); plant(0,900)
    for k in range(6): gable_house(-1500+k*180,1100+((k*37)%60),name="sh%d"%k)
    cp=lerp((-260,-1400,30),(-120,-500,55),eo(U)); camera(cp,(0,700,60),lens=24,fstop=11); S.camera.data.clip_end=20000
elif SCN==3:   # inside the plant: long rows of white pressure tubes; camera glides along the aisle
    if DOME: DOME.hide_render=True
    box("hfloor",(0,0,-0.1),(400,400,0.2),pm("epoxy",(0.32,0.42,0.40),0.35,bumps=(('noise',30,0.1,None),)),0.0)
    box("hceil",(0,0,60),(400,400,1),CONC,0.0)
    for s in (-1,1): box("hwall",(s*30,0,30),(1,400,60),BLD,0.0)
    for side in (-1,1):
        for lvl in range(6):
            for row in range(2):
                x=side*(8+row*8); z=4+lvl*3.2
                cyl((x,0,z),1.1,180,RO,rot=(math.pi/2,0,0),seg=32)
                for yy in (-90,90): cyl((x,yy,z),1.25,1.2,PIPEB,rot=(math.pi/2,0,0),seg=32)
        for yy in range(-90,91,30): box("rack",(side*12,yy,10),(18,0.6,22),pm("rk",(0.35,0.36,0.38),0.5),0.1)
        cyl((side*4.5,0,2.0),1.4,190,PIPEB,rot=(math.pi/2,0,0),seg=32)
    for yy in range(-180,181,30):
        l=light('AREA',(0,yy,58),16000,(1,0.97,0.92),size=12); l.rotation_euler=(0,0,0)
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.05,0.06,0.07,1)
    l=light('AREA',(-25,-120,20),20000,(0.75,0.85,1.0),size=20); aim(l,(0,0,8))
    yy=-60+80*eo(U); camera((-2.5,yy,7),(4,yy+30,9),lens=22,fstop=5.6)
elif SCN==4:   # the net macro: water drops slip through, salt crystals hit it and bounce back
    net_set(); flow_particles(U,140,1,size=0.075,speed=0.9)
    flow_particles(U,40,2,stop=0.28,size=0.32,kind="salt",speed=0.7)
    cubes(np.stack([np.random.default_rng(5).uniform(-1.2,-0.3,30),np.random.default_rng(6).uniform(-2.6,2.6,30),np.full(30,-3.1)+np.random.default_rng(7).random(30)*0.4],1),0.3,SALT,seed=9,name="pile")
    a=math.radians(-55+25*eo(U)); r=9.0-1.5*eo(U); camera((r*math.cos(a)-2,r*math.sin(a),1.4),(-0.6,0,0),lens=40,fstop=5.0)
elif SCN==5:   # the net also stops the good stuff: white calcium beads and silver magnesium beads bounce off too
    net_set(); flow_particles(U,110,3,size=0.075,speed=0.9)
    flow_particles(U,25,4,stop=0.28,size=0.3,kind="salt",speed=0.7)
    flow_particles(U,22,5,stop=0.22,size=0.2,kind="ca",m=CA,speed=0.8)
    flow_particles(U,22,6,stop=0.22,size=0.2,kind="mg",m=MGB,speed=0.75)
    a=math.radians(-35+20*eo(U)); r=7.5; camera((r*math.cos(a)-3,r*math.sin(a),-0.8+1.2*eo(U)),(-1.0,0,0),lens=42,fstop=4.5)
elif SCN==6:   # calcium goes back: a big scoop pours white powder into a tank of clean water
    if DOME: DOME.hide_render=True
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.05,0.07,0.08,1)
    box("tfloor",(0,0,-0.1),(200,200,0.2),pm("epoxy",(0.32,0.42,0.40),0.35),0.0)
    lathe_m("tank",[(0,6.0),(8.0,6.0),(8.2,6.3)],metal(pm("tankS",(0.72,0.74,0.76),0.3),1.0),loc=(0,0,0),seg=96)
    wat=ocean(t=U*1.5,sc=0.12,loc=(0,0,7.0),spatial=50,res=8,wind=4.0,chop=0.5,rep=1,m=WATER)
    cyl((0,0,3.6),5.95,7.0,pm("tankIn",(0.55,0.75,0.82),0.2,trans=0.6,ior=1.33),seg=96)
    tilt=math.radians(10+60*eo(U/0.5)); sc_=bpy.data.objects.new("scoop",None); bpy.context.collection.objects.link(sc_); sc_.location=(-2.5,0,12); sc_.rotation_euler=(0,tilt,0)
    bw=lathe_m("scb",[(0,1.6),(1.6,1.6),(1.65,1.7)],STEEL,loc=(0,0,0),rot=(0,math.pi/2,0),seg=48); bw.parent=sc_
    hd=cyl((-3.0,0,0),0.25,3.0,STEEL,rot=(0,math.pi/2,0)); hd.parent=sc_
    k=ss_((U-0.25)/0.5); rr=np.random.default_rng(3); n=int(900*k)
    if n>0:
        t=rr.random(n); P=np.stack([-1.2+rr.normal(0,0.25,n)+t*0.6,rr.normal(0,0.3,n),11.0-t*4.2],1)
        blobs(P,rr.uniform(0.04,0.09,n),CA,sub=1,name="powder")
    m2=int(300*k)
    if m2>0:
        P=np.stack([rr.normal(-0.5,1.6,m2),rr.normal(0,1.6,m2),6.6+rr.random(m2)*0.5],1); blobs(P,rr.uniform(0.05,0.14,m2),CA,sub=1,name="cloud")
    l=light('AREA',(-10,-12,22),9000,(1,0.92,0.8),size=10); aim(l,(0,0,6))
    l=light('AREA',(12,-4,14),3000,(0.7,0.85,1.0),size=8); aim(l,(0,0,6))
    cp=lerp((-9,-15,17),(-6,-11,13),eo(U)); camera(cp,(-0.5,0,7.5),lens=32,fstop=5.6)
elif SCN==7:   # the water main runs across the country to a town
    sky_world(sun_rot=(48,0,30)); landscape(); water_main(); town()
    y=-900+1700*eo(U); camera((40,y,40),(0,y+600,18),lens=26,fstop=11); S.camera.data.clip_end=20000
elif SCN==8:   # lab: tubes fill one by one, a counter races to 100,000
    lab_bench(); lights(0.55)
    for i in range(8):
        x=-3.0+i*0.55; f=min(1.0,max(0.0,U*9-i))*0.6
        test_tube(x,0.6,0.0,fill=f,name="lt%d"%i)
    nx=-3.0+min(7,int(U*9))*0.55
    cyl((nx,0.6,2.4),0.06,1.0,CHROME); box("disp",(nx,0.6,3.2),(0.5,0.5,0.6),pm("dsp",(0.85,0.86,0.88),0.4),0.05)
    if (U*9)%1<0.7: stream((nx,0.6,1.9),(nx,0.6,0.9),r=0.025)
    n=int(100000*eo(U*1.05)); text3d("{:,}".format(n),(0,8.2,6.4),1.6,(0.10,0.22,0.45),name="cnt")
    cp=lerp((-3.5,-7.0,3.2),(-1.0,-5.8,2.6),eo(U)); camera(cp,(-0.6,2.5,2.4),lens=30,fstop=4.0)
elif SCN==9:   # a tray of 100 tests: only one turns red
    lab_bench(); lights(0.55)
    for o in list(bpy.data.objects):
        if o.name.startswith("ttile"): bpy.data.objects.remove(o)
    tray(0,0.8,red=(6,3),redk=1.0 if U>0.3 else 0.0)
    k=eo(U); cp=lerp((-1.0,-5.2,5.4),(0.6,-1.8,3.2),k); camera(cp,(0.2+0.4*k,0.6,1.0),lens=32+10*k,fstop=4.5)
elif SCN==10:  # balance: bottle vs a glass of tap water; the beam settles level
    desk(); lights(0.75); desk_props(0,0,skip=('phone',))
    ang=math.radians(14)*math.exp(-3.2*U)*math.cos(U*10)
    pans=balance(0,0.4,ang)
    pet_bottle((pans[0].x,pans[0].y,pans[0].z+0.07)); glass_of_water((pans[1].x,pans[1].y,pans[1].z+0.07),fill=0.8,name="gl2")
    cp=lerp((-1.2,-12.5,4.0),(-0.4,-11.0,3.4),eo(U)); camera(cp,(0,0.4,3.0),lens=36,fstop=6.0)
elif SCN==11:  # magnesium leaves: a silver bead rises out of the glass and flies away
    desk(); lights(0.75); desk_props(0,0,skip=('phone',))
    glass_of_water((0,0,0),fill=0.75,slosh=0.015)
    up=eo((U-0.15)/0.6); p=(0.0+2.5*max(0,up-0.6),0.0,0.6+2.6*up)
    sph(p,(0.16,0.16,0.16),MGB,32)
    cp=lerp((-1.4,-5.2,1.8),(-0.8,-4.2,2.4),eo(U)); camera(cp,(0.2,0,1.0+0.9*up),lens=40,fstop=3.5)
elif SCN==12:  # back at the net: calcium is added after the net, magnesium stays out
    net_set(); flow_particles(U,110,7,size=0.075,speed=0.9)
    flow_particles(U,24,8,stop=0.22,size=0.2,kind="mg",m=MGB,speed=0.8)
    rr=np.random.default_rng(9); n=34; ph=rr.random(n); t=(U*0.9+ph)%1.0
    P=np.stack([0.4+t*5.0,rr.uniform(-2.5,2.5,n),3.2-t*3.0+rr.uniform(-1.5,1.5,n)],1); blobs(P,np.full(n,0.2),CA,sub=2,name="caBack")
    a=math.radians(-80+40*eo(U)); r=8.5; camera((r*math.cos(a),r*math.sin(a),1.2),(0.2,0,0),lens=36,fstop=5.0)
elif SCN==13:  # loop: back at the kitchen tap, a calm glass of water
    h=counter_sink(); lights(0.7)
    if DOME: DOME.hide_render=True
    glass_of_water((0,0.12,h-1.74),fill=0.15+0.2*eo(U),slosh=0.03)
    stream((0,0.1,h+2.62),(0,0.12,h-1.74+0.1+1.3*(0.15+0.2*eo(U))),r=0.07,wob=U)
    cp=lerp((0.0,-0.4,h+0.9),(-0.7,-2.3,h+2.4),eo(U)); camera(cp,(0,0.12,h-0.7),lens=32,fstop=2.8)
finish()
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 35,fstop=8)
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=float(os.environ.get('AT','0.08'))
if os.environ.get('LITE','1')!='0':
    S.cycles.max_bounces=12; S.cycles.transmission_bounces=12; S.cycles.glossy_bounces=3; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
if OUT.lower().endswith((".jpg",".jpeg")): S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
