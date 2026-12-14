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
WATER=pm("water",(0.78,0.92,1.0),0.02,trans=1.0,ior=1.33)
GLASST=pm("glassT",(0.95,0.97,1.0),0.02,trans=1.0,ior=1.5)
CHROME=metal(pm("chrome",(0.9,0.9,0.92),0.12))
SAND=pm("sand",(0.80,0.68,0.48),0.9,bumps=(('wave',0.08,0.5,'Y'),('noise',260,0.4,None),('voro',70,0.2,None)))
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
def ribbed(name,col,scale=0.35,axis='X',strength=0.6,dirt=0.25):
    """corrugated metal cladding: straight ribs (no distortion) plus soft dirt streaks running down"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; tc=nt.nodes.new("ShaderNodeTexCoord")
    wv=nt.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction=axis; wv.inputs["Scale"].default_value=scale; wv.inputs["Distortion"].default_value=0.0
    nt.links.new(tc.outputs["Object"],wv.inputs[0]); bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=strength; bp.inputs["Distance"].default_value=0.4
    nt.links.new(wv.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(0.02,0.02,0.002); nt.links.new(tc.outputs["Object"],mp.inputs[0])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=3; nz.inputs["Detail"].default_value=10; nt.links.new(mp.outputs[0],nz.inputs[0])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=1.0-dirt; mr.inputs["To Max"].default_value=1.0; nt.links.new(nz.outputs["Fac"],mr.inputs[0])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0; mx.inputs[6].default_value=(*col,1)
    cb=nt.nodes.new("ShaderNodeCombineXYZ"); [nt.links.new(mr.outputs[0],cb.inputs[k]) for k in range(3)]; nt.links.new(cb.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.45; b.inputs["Metallic"].default_value=0.3; return m
CLAD=ribbed("clad",(0.70,0.74,0.77)); CLAD2=ribbed("clad2",(0.82,0.83,0.82),scale=0.5)
YEL_RAIL=pm("rail",(0.85,0.62,0.05),0.4)
STEELP=metal(pm("steelp",(0.66,0.68,0.70),0.3,bumps=(('noise',80,0.05,None),)),1.0)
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
    S.view_settings.exposure=-1.25
def clouds(n=7,y=7000,z=1100,seed=2):
    """three-layer cumulus: dark flat base, body, bright tops"""
    rr=random.Random(seed); cm=pm("cloud",(0.95,0.96,0.98),0.9,sss=0.6,sss_rad=(1,1,1)); cb=pm("cloudB",(0.70,0.74,0.80),0.9,sss=0.4)
    for k in range(n):
        x=rr.uniform(-4000,4000); yy=y+rr.uniform(-800,1500); zz=z+rr.uniform(-200,300); w=rr.uniform(500,900)
        for j in range(7): sph((x+rr.uniform(-w/2,w/2),yy+rr.uniform(-80,80),zz),(rr.uniform(160,260),rr.uniform(120,200),rr.uniform(50,70)),cb,16)
        for j in range(9): sph((x+rr.uniform(-w/2.4,w/2.4),yy+rr.uniform(-80,80),zz+rr.uniform(60,160)),(rr.uniform(110,200),)*2+(rr.uniform(90,150),),cm,16)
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
def pipe_run(pts,r,m,flange=True):
    tube("prun",pts,r,m)
    if flange:
        for p in pts[1:-1]: sph(p,(r*1.25,r*1.25,r*1.25),m,16)
def palm(x,y,h=90,seed=0):
    rr=random.Random(seed); tr=pm("palmT",(0.35,0.27,0.18),0.9,bumps=(('wave',0.6,0.5,'Z'),))
    pts=[(x,y,0),(x+rr.uniform(-4,4),y+rr.uniform(-4,4),h*0.5),(x+rr.uniform(-8,8),y+rr.uniform(-8,8),h)]
    tube("palm",pts,3.0,tr); top=Vector(pts[-1])
    for k in range(9):
        a=k*0.7+rr.random()*0.3; d=Vector((math.cos(a),math.sin(a),0))
        tube("frond",[tuple(top),tuple(top+d*18+Vector((0,0,8))),tuple(top+d*34+Vector((0,0,-6)))],1.6,pm("frond%d"%(k%3),(0.16+0.03*(k%3),0.32,0.10),0.7))
def plant(cx=0,cy=0):
    """seawater desalination plant (reference: Sorek / Hadera on the Israeli coast): two long clad halls, an office block,
    big blue intake pipes on concrete supports crossing the beach to a jetty on piles, pipe racks, tanks, a fence and palms"""
    for k,(x,y,w,d,h) in enumerate(((cx,cy,900,200,110),(cx+120,cy+260,700,180,90))):
        box("hall%d"%k,(x,y,h/2),(w,d,h),CLAD,1.5)
        box("roof%d"%k,(x,y,h+1),(w+6,d+6,3),pm("roofm",(0.45,0.47,0.5),0.6),1.0)
        for i in range(int(w/40)):
            box("lv%d_%d"%(k,i),(x-w/2+20+i*40,y-d/2-0.8,h*0.72),(26,1.2,12),WIN,0.4)
        for i in range(int(w/120)): box("dr%d_%d"%(k,i),(x-w/2+60+i*120,y-d/2-0.8,14),(18,1.2,28),pm("door",(0.20,0.35,0.55),0.5),0.5)
        for i in range(int(w/60)): box("hvac%d_%d"%(k,i),(x-w/2+30+i*60,y,h+8),(20,26,12),STEELP,1.0)
    box("office",(cx-560,cy+40,110),(140,140,220),CLAD2,2.0)
    for f in range(6): box("ow%d"%f,(cx-560,cy-31.2,40+f*32),(120,1.2,18),WIN,0.4)
    for i in range(3):
        x=cx+600+i*140; cyl((x,cy+60,80),60,160,pm("tankP",(0.80,0.82,0.83),0.5,bumps=(('noise',8,0.05,None),)),seg=64); cyl((x,cy+60,161),62,4,pm("tr",(0.4,0.42,0.45),0.5),seg=64)
        for z in range(10,160,30): cyl((x,cy+60,z),60.6,1.2,pm("ring",(0.5,0.52,0.55),0.4),seg=64)
    # pipe rack between the halls
    for i in range(16):
        x=cx-420+i*55; box("rk%d"%i,(x,cy+130,22),(2,40,44),STEELP,0.3)
    for j,(zz,yy,r) in enumerate(((40,120,5),(40,140,4),(30,125,3.5))):
        cyl((cx,cy+yy,zz),r,880,PIPEB if j<2 else STEELP,rot=(0,math.pi/2,0),seg=32)
    # two big intake/outfall pipes over the beach to a jetty on piles (nothing floats)
    for k in (-1,1):
        x=cx+k*90; pipe_run([(x,cy-100,18),(x,cy-260,18),(x,cy-700,12),(x,cy-1150,12)],9,PIPEB)
        for yy in range(int(cy-1120),int(cy-120),70): box("ps",(x,yy,4),(16,6,16),CONC,1.0)
    box("jetty",(cx,cy-1150,16),(320,90,4),CONC,1.0)
    for i in range(-3,4):
        for k in (-1,1): cyl((cx+i*48,cy-1150+k*36,-10),3.5,52,CONC,seg=16)
    for i in range(-3,4): box("jr",(cx+i*48,cy-1196,22),(1,1,10),YEL_RAIL,0.2)
    box("jrr",(cx,cy-1196,26),(300,1,1),YEL_RAIL,0.2)
    for k in range(48): box("fn%d"%k,(cx-900+k*40,cy-180,10),(1.5,1.5,20),STEELP,0.2)
    box("fnr",(cx,cy-180,19),(1900,1.0,1.0),STEELP,0.2)
    for k in range(7): palm(cx-700+k*230,cy-230+(k%2)*30,h=70+10*(k%3),seed=k)
def beach(z=2.0):
    o=box("beach",(0,1600,z-4),(8000,3200,8),SAND,0.0)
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
    top=pm("ctopS",(0.10,0.10,0.11),0.3,coat=0.4,bumps=(('noise',80,0.08,None),('voro',300,0.05,None)))
    h=9.0; hw,hd=2.6,2.0
    box("ct1",(cx,cy+hd/2+3.0,h),(30,6.0-0.0,0.4),top,0.05); box("ct2",(cx,cy-hd/2-3.0,h),(30,6.0,0.4),top,0.05)
    box("ct3",(cx-hw/2-7.0,cy,h),(14,hd,0.4),top,0.05); box("ct4",(cx+hw/2+7.0,cy,h),(14,hd,0.4),top,0.05)
    sinkS=pm("sinkS",(0.90,0.90,0.88),0.12,coat=0.8,bumps=(('noise',200,0.02,None),))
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
    bpy.ops.mesh.primitive_torus_add(location=(x,y,z+1.38),major_radius=0.43,minor_radius=0.012,major_segments=64,minor_segments=8); rim=bpy.context.object; put(rim,GLASST)
    lathe_m(name+"b",[(0.0,0.0),(0.0,0.39),(0.06,0.395),(0.06,0.0)],GLASST,loc=loc)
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
PORE=0.6
def membrane_mat():
    """filter membrane: cream sheet with a regular grid of tiny dark pores (voronoi, randomness 0)"""
    m=bpy.data.materials.new("memb"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; tc=nt.nodes.new("ShaderNodeTexCoord")
    v=nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=1.0/PORE; v.inputs["Randomness"].default_value=0.0; nt.links.new(tc.outputs["Object"],v.inputs[0])
    sep=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(v.outputs["Position"],sep.inputs[0])
    d=nt.nodes.new("ShaderNodeTexVoronoi"); d.voronoi_dimensions='2D'; d.inputs["Scale"].default_value=1.0/PORE; d.inputs["Randomness"].default_value=0.0
    cmb=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],cmb.inputs[0]); yz=nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(cmb.outputs["Y"],yz.inputs[0]); nt.links.new(cmb.outputs["Z"],yz.inputs[1]); nt.links.new(yz.outputs[0],d.inputs[0])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=0.065; mr.inputs["From Max"].default_value=0.095; nt.links.new(d.outputs["Distance"],mr.inputs[0])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=18; nz.inputs["Detail"].default_value=10; nt.links.new(tc.outputs["Object"],nz.inputs[0])
    fib=nt.nodes.new("ShaderNodeMapRange"); fib.inputs["To Min"].default_value=0.85; fib.inputs["To Max"].default_value=1.05; nt.links.new(nz.outputs["Fac"],fib.inputs[0])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; nt.links.new(mr.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(0.03,0.05,0.06,1); mx.inputs[7].default_value=(0.86,0.84,0.78,1)
    mx2=nt.nodes.new("ShaderNodeMix"); mx2.data_type='RGBA'; mx2.blend_type='MULTIPLY'; mx2.inputs[0].default_value=1.0; nt.links.new(mx.outputs[2],mx2.inputs[6])
    cb=nt.nodes.new("ShaderNodeCombineXYZ"); [nt.links.new(fib.outputs[0],cb.inputs[k]) for k in range(3)]; nt.links.new(cb.outputs[0],mx2.inputs[7]); nt.links.new(mx2.outputs[2],b.inputs["Base Color"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.8; bp.inputs["Distance"].default_value=0.03; nt.links.new(mr.outputs[0],bp.inputs["Height"])
    bp2=nt.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value=0.15; nt.links.new(nz.outputs["Fac"],bp2.inputs["Height"]); nt.links.new(bp2.outputs["Normal"],bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.55; b.inputs["Subsurface Weight"].default_value=0.25; b.inputs["Subsurface Scale"].default_value=0.05
    return m
def net_set(cam_k=0.0):
    """macro set: one filter membrane in a steel frame; sea water side (left) and clean water side (right)"""
    nt=W.node_tree; bgn=nt.nodes.get("Background")
    if bgn: bgn.inputs[0].default_value=(0.05,0.09,0.12,1); bgn.inputs[1].default_value=0.4
    if DOME: DOME.hide_render=True
    box("nfloor",(0,0,-3.6),(40,40,0.2),pm("nfl",(0.20,0.27,0.30),0.7,bumps=(('noise',20,0.2,None),)),0.0)
    box("memb",(0,0,0),(0.14,6.0,6.0),membrane_mat(),0.02)
    for s_ in (-1,1): box("frame",(0,s_*3.1,0),(0.4,0.3,6.5),STEELP,0.06); box("frame2",(0,0,s_*3.1),(0.4,6.5,0.3),STEELP,0.06)
    for k in range(8): cyl((0,-3.1+k*0.88,3.1),0.06,0.5,STEELP,rot=(0,math.pi/2,0),seg=12)   # frame bolts
    l=light('AREA',(-6,-7,6),2600,(1,0.92,0.8),size=6); aim(l,(0,0,0))
    l=light('AREA',(7,-3,2),900,(0.7,0.85,1.0),size=5); aim(l,(0,0,0))
    l=light('AREA',(3,8,5),1400,(0.9,0.95,1.0),size=5); aim(l,(0,0,0))
def net(*a,**k): pass
def flow_particles(U,n,seed,left=-6.0,stop=None,size=0.09,m=None,kind="drop",bounce=False,lane=2.6,speed=1.0):
    """particles travel +x toward the net at x=0. stop=None: they pass; else they stop at x=-stop and bounce back"""
    rr=np.random.default_rng(seed); y=rr.uniform(-lane,lane,n); z=rr.uniform(-lane,lane,n); ph=rr.random(n)
    if kind=="drop": y=(np.floor(y/PORE)+0.5)*PORE; z=(np.floor(z/PORE)+0.5)*PORE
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
def terrain_mat():
    """dry Israeli field: olive-green grass mixed with brown soil patches, fine grass bump"""
    m=bpy.data.materials.new("terrain"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; tc=nt.nodes.new("ShaderNodeTexCoord")
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=0.004; nz.inputs["Detail"].default_value=12; nt.links.new(tc.outputs["Object"],nz.inputs[0])
    cr=nt.nodes.new("ShaderNodeValToRGB"); e=cr.color_ramp.elements; e[0].position=0.42; e[0].color=(0.20,0.24,0.09,1); e[1].position=0.62; e[1].color=(0.36,0.27,0.15,1)
    nt.links.new(nz.outputs["Fac"],cr.inputs[0])
    n2=nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=0.08; n2.inputs["Detail"].default_value=8; nt.links.new(tc.outputs["Object"],n2.inputs[0])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=0.7; mr.inputs["To Max"].default_value=1.15; nt.links.new(n2.outputs["Fac"],mr.inputs[0])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0; nt.links.new(cr.outputs[0],mx.inputs[6])
    cb=nt.nodes.new("ShaderNodeCombineXYZ"); [nt.links.new(mr.outputs[0],cb.inputs[k]) for k in range(3)]; nt.links.new(cb.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    g=nt.nodes.new("ShaderNodeTexNoise"); g.inputs["Scale"].default_value=1.5; g.inputs["Detail"].default_value=15; nt.links.new(tc.outputs["Object"],g.inputs[0])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.6; bp.inputs["Distance"].default_value=0.5; nt.links.new(g.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.95; return m
def landscape():
    """height-field terrain: level along the pipe corridor and under the city, rolling hills elsewhere"""
    from mathutils import noise
    nx,ny=180,220; xs=np.linspace(-6000,6000,nx); ys=np.linspace(-4000,10000,ny); V=[]; F=[]
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            k=min(1.0,max(0.0,(abs(x)-160)/900.0))*min(1.0,max(0.0,(4400-y)/900.0+0.15*0))
            if y>4400: k=0.0
            h=noise.fractal(Vector((x/2200,y/2200,0.3)),0.6,2.0,5)*k*170+ (k*60)
            V.append((x,y,h))
    for j in range(ny-1):
        for i in range(nx-1):
            a_=j*nx+i; F.append((a_,a_+1,a_+nx+1,a_+nx))
    me=bpy.data.meshes.new("terrain"); me.from_pydata(V,[],F); me.update(); o=bpy.data.objects.new("ground",me); bpy.context.collection.objects.link(o)
    for pg in me.polygons: pg.use_smooth=True
    me.materials.append(terrain_mat()); sb=o.modifiers.new("s","SUBSURF"); sb.levels=1; sb.render_levels=2
    return o
def haze(density=0.00012):
    """unused: a world volume swallows the sun lamp and renders black (15.12)"""
    nt=W.node_tree; out=[n for n in nt.nodes if n.type=='OUTPUT_WORLD'][0]
    vs=nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value=density; vs.inputs["Color"].default_value=(0.75,0.82,0.92,1)
    nt.links.new(vs.outputs[0],out.inputs["Volume"])
def olive(x,y,s=1.0,seed=0):
    rr=random.Random(seed); cyl((x,y,12*s),2.2*s,24*s,pm("oliveT",(0.30,0.26,0.20),0.9),seg=10)
    for k in range(6): sph((x+rr.uniform(-12,12)*s,y+rr.uniform(-12,12)*s,(28+rr.uniform(0,10))*s),(14*s,14*s,10*s),pm("oliveL%d"%(k%2),(0.22+0.04*(k%2),0.30,0.16),0.85),12)
def water_main(y0=-2000,y1=2500,z=14,r=8):
    cyl((0,(y0+y1)/2,z),r,y1-y0,PIPEB,rot=(math.pi/2,0,0),seg=48)
    for yy in range(int(y0),int(y1),120):
        box("sup",(0,yy,z/2-2),(r*1.6,4,z),CONC,0.5); cyl((0,yy,z),r*1.08,2.5,CHROME,rot=(math.pi/2,0,0),seg=48)
def tower_mat(col,seed):
    """apartment facade: window grid (brick texture: bricks = glass, mortar = wall), balconies read as darker bands"""
    m=bpy.data.materials.new("tow%d"%seed); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; tc=nt.nodes.new("ShaderNodeTexCoord")
    br=nt.nodes.new("ShaderNodeTexBrick"); br.offset=0.0; br.squash=1.0; br.inputs["Scale"].default_value=0.035
    br.inputs["Color1"].default_value=(0.10,0.13,0.16,1); br.inputs["Color2"].default_value=(0.16,0.19,0.22,1); br.inputs["Mortar"].default_value=(*col,1)
    br.inputs["Mortar Size"].default_value=0.35; br.inputs["Brick Width"].default_value=1.0; br.inputs["Row Height"].default_value=0.6
    mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(math.pi/2,0,0); nt.links.new(tc.outputs["Object"],mp.inputs[0]); nt.links.new(mp.outputs[0],br.inputs["Vector"])
    nt.links.new(br.outputs["Color"],b.inputs["Base Color"])
    rr=nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.75; rr.inputs["To Max"].default_value=0.15; nt.links.new(br.outputs["Fac"],rr.inputs[0]); nt.links.new(rr.outputs[0],b.inputs["Roughness"])
    return m
def city(cy=5200):
    """Israeli city skyline at real scale: 20-60 m apartment towers (beige/white), lower blocks in front, a few cranes"""
    rr=random.Random(8); cols=[(0.86,0.80,0.68),(0.90,0.88,0.84),(0.80,0.74,0.62),(0.88,0.84,0.76)]
    mats=[tower_mat(c,i) for i,c in enumerate(cols)]
    for i in range(46):
        x=rr.uniform(-2600,2600); y=cy+rr.uniform(-300,1600); h=rr.uniform(200,620) if rr.random()<0.6 else rr.uniform(90,180)
        w=rr.uniform(120,200); d=rr.uniform(110,170)
        box("tw%d"%i,(x,y,h/2),(w,d,h),mats[i%4],1.5,rot=(0,0,rr.uniform(-0.3,0.3)))
        box("tr%d"%i,(x,y,h+6),(w*0.5,d*0.5,12),pm("trm",(0.6,0.6,0.62),0.6),1.0)
    for k in range(3):
        x=rr.uniform(-1500,1500); y=cy+rr.uniform(0,800)
        box("cm",(x,y,350),(14,14,700),pm("crane",(0.85,0.62,0.10),0.5),0.5); box("cj",(x+150,y,700),(420,10,12),pm("crane",(0.85,0.62,0.10),0.5),0.5)
def town(cy=2600):
    city(cy)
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
    sky_world(); clouds(); ocean(t=2.0+U*2.5,sc=10.0,loc=(-2700,-5100,0),rep=10); beach(); plant(0,1300)
    for k in range(6): gable_house(-1500+k*180,1100+((k*37)%60),name="sh%d"%k)
    cp=lerp((-380,-900,40),(-160,-280,70),eo(U)); camera(cp,(-60,1150,70),lens=30,fstop=11); S.camera.data.clip_end=20000
elif SCN==3:   # inside the plant: long rows of white pressure tubes on steel racks; camera glides along the aisle
    if DOME: DOME.hide_render=True
    box("hfloor",(0,0,-0.1),(400,400,0.2),pm("epoxy",(0.30,0.42,0.40),0.3,coat=0.3,bumps=(('noise',30,0.1,None),)),0.0)
    for k in range(-6,7): box("line",(k*30,0,0.01),(0.6,400,0.02),YEL_RAIL,0.0)
    box("hceil",(0,0,62),(400,400,1),CLAD,0.0)
    for s_ in (-1,1): box("hwall",(s_*31,0,31),(1,400,62),CLAD,0.0)
    for yy in range(-200,201,25):      # roof trusses and cable trays
        box("truss",(0,yy,57),(62,1.2,2.4),STEELP,0.2)
        for k in range(-2,3): box("tw",(k*12,yy,55),(0.6,0.6,4),STEELP,0.1)
    for s_ in (-1,1): box("tray",(s_*22,0,50),(4,400,0.5),STEELP,0.1); box("tray2",(s_*22,0,51),(0.3,400,1.5),STEELP,0.0)
    for side in (-1,1):
        for lvl in range(6):
            for row in range(2):
                x=side*(8+row*8); z=4+lvl*3.2
                cyl((x,0,z),1.1,180,RO,rot=(math.pi/2,0,0),seg=32)
                for yy in (-90,90):
                    cyl((x,yy,z),1.32,1.4,PIPEB,rot=(math.pi/2,0,0),seg=32); cyl((x,yy+math.copysign(1.1,yy),z),0.35,1.2,STEELP,rot=(math.pi/2,0,0),seg=16)
        for yy in range(-90,91,30):
            for xx in (side*4,side*20): box("post",(xx,yy,11),(0.6,0.6,22),STEELP,0.1)
            box("beam",(side*12,yy,22.4),(17,0.6,0.6),STEELP,0.1)
        for xx in (side*4.6,side*19.5):
            for yy in (-92,92): cyl((xx,yy,11),0.9,22,STEELP,seg=24)   # vertical headers
        cyl((side*4.5,0,2.0),1.4,190,PIPEB,rot=(math.pi/2,0,0),seg=32)
        for yy in range(-80,81,40):   # pressure gauges and valve wheels on the header
            cyl((side*4.5,yy,3.6),0.35,0.6,STEELP,seg=16); cyl((side*4.5-side*0.4,yy,4.2),0.45,0.15,pm("gauge",(0.92,0.92,0.9),0.3),rot=(0,math.pi/2,0),seg=24)
            bpy.ops.mesh.primitive_torus_add(location=(side*4.5,yy+10,4.4),major_radius=0.8,minor_radius=0.1,rotation=(0,math.pi/2,0)); put(bpy.context.object,pm("valve",(0.75,0.08,0.06),0.4))
        for yy in range(-180,181,12): box("rail",(side*2.6,yy,3.2),(0.2,0.2,6.4),YEL_RAIL,0.05)
        box("railt",(side*2.6,0,6.4),(0.3,360,0.3),YEL_RAIL,0.05)
    for yy in range(-180,181,30):
        box("fix",(0,yy,48),(1.2,8,0.6),pm("fixt",(0.9,0.9,0.9),0.4),0.1)
        l=light('AREA',(0,yy,47),9000,(1,0.97,0.92),size=8)
    l=light('AREA',(-25,-120,20),12000,(0.75,0.85,1.0),size=20); aim(l,(0,0,8))
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.05,0.06,0.07,1)
    yy=-60+80*eo(U); camera((-1.5,yy,6.5),(4,yy+30,8.5),lens=22,fstop=5.6)
elif SCN==4:   # the net macro: water drops slip through, salt crystals hit it and bounce back
    net_set(); flow_particles(U,80,1,size=0.055,speed=0.9)
    flow_particles(U,12,2,stop=0.3,size=0.34,kind="salt",speed=0.7)
    cubes(np.stack([np.random.default_rng(5).uniform(-1.4,-0.4,14),np.random.default_rng(6).uniform(-2.4,2.4,14),np.full(14,-3.3)+np.random.default_rng(7).random(14)*0.3],1),0.32,SALT,seed=9,name="pile")
    a=math.radians(235-20*eo(U)); r=7.5-1.5*eo(U); camera((r*math.cos(a),r*math.sin(a),1.2),(-0.9,0,0),lens=38,fstop=5.0)
elif SCN==5:   # the net also stops the good stuff: white calcium beads and silver magnesium beads bounce off too
    net_set(); flow_particles(U,70,3,size=0.055,speed=0.9)
    flow_particles(U,6,4,stop=0.3,size=0.32,kind="salt",speed=0.7)
    flow_particles(U,9,5,stop=0.25,size=0.22,kind="ca",m=CA,speed=0.8)
    flow_particles(U,9,6,stop=0.25,size=0.22,kind="mg",m=MGB,speed=0.75)
    a=math.radians(212+15*eo(U)); r=6.5; camera((r*math.cos(a),r*math.sin(a),-0.6+1.2*eo(U)),(-1.0,0,0),lens=40,fstop=4.5)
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
elif SCN==7:   # the water main runs across the country to a city
    sky_world(sun_rot=(50,0,35)); clouds(y=9000,z=1600); landscape(); water_main(y0=-2000,y1=4300); city(5200)
    rr=random.Random(3)
    for k in range(26): olive(rr.choice((-1,1))*rr.uniform(60,500),rr.uniform(-1500,4000),s=rr.uniform(0.8,1.3),seed=k)
    y=-900+1500*eo(U); camera((45,y,38),(0,y+900,40),lens=26,fstop=11); S.camera.data.clip_end=30000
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
    net_set(); flow_particles(U,70,7,size=0.055,speed=0.9)
    flow_particles(U,10,8,stop=0.25,size=0.22,kind="mg",m=MGB,speed=0.8)
    rr=np.random.default_rng(9); n=12; ph=rr.random(n); t=(U*0.9+ph)%1.0
    P=np.stack([0.4+t*5.0,rr.uniform(-2.5,2.5,n),3.2-t*3.0+rr.uniform(-1.5,1.5,n)],1); blobs(P,np.full(n,0.2),CA,sub=2,name="caBack")
    cp=lerp((-1.6,-9.0,2.4),(-0.6,-7.6,1.6),eo(U)); camera(cp,(0.0,0,0.2),lens=32,fstop=6.0)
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
