# Self-glowing exit sign ("שלט בלי חשמל. איך?"), line B, 20.12.2026. Remake of builditups "How an exit sign works without power".
# Units: 1 = 10 cm, desk top z=0. Set: channel desk + light-blue plaster wall, white/clear glass tube on a black base, red desk lamp,
# yellow gas cylinder, macro of atoms/electrons/phosphor grains, a plastic panel with dozens of tubes, a dark room with the green sign.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
XD=os.path.dirname(os.path.abspath(__file__)); FD=os.path.join(XD,'..','fish')
_f=open(os.path.join(FD,'scenes.py')).read()
_h=_f.split("\n# ---------------- scenes ----------------")[0].replace("XD=os.path.dirname(os.path.abspath(__file__)); FD=os.path.join(XD,'..','fivesec')","XD=%r; FD=os.path.join(XD,'..','fivesec')"%os.path.join(XD,'..','fish'))
exec(_h)
GLOSS_OK=GLOSS_OK+("tubeG","tubeP","tubeE","tubeB","glow","lampR","lampB","gasY","gasT","wallB","panelG","exitG","exitW","cubeC","clockF","flame","atomC","elecE","grainE")
random.seed(23)
S.view_settings.exposure=-1.0
def ss2(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def wv(a,b,t): return a+(b-a)*t
GREEN=(0.25,1.0,0.35)
# ---------------- helpers ----------------
def dim(k,wk=None):
    """k = how bright the room is (1 = lit studio, 0 = dark room)"""
    d=bpy.data.objects.get('dome')
    if d:
        for n in d.data.materials[0].node_tree.nodes:
            if n.type=='EMISSION': n.inputs[1].default_value=0.75*k
    S.world.node_tree.nodes["Background"].inputs[1].default_value=0.35*k if wk is None else wk
def pemit(name,col,es):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=es
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0],o.inputs[0]); return m
def emat(name,col,es,rough=0.5):
    return mat(name,col,rough,emit=col,es=es)
def worn(name,col,rough=0.75,dark=None,scale=14,chip=0.0,chipcol=(0.42,0.40,0.38),bumps=(('noise',60,0.5,None),('noise',500,0.35,None)),metal=0.0):
    """matte worn real surface: colour mottling, darker grime in crevices (noise), edge chips down to bare metal (voronoi threshold), micro bump"""
    m=pm(name,col,rough,bumps=bumps); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    dark=dark or tuple(c*0.45 for c in col)
    tc=nt.nodes.new("ShaderNodeTexCoord")
    n1=nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value=scale; n1.inputs["Detail"].default_value=10; nt.links.new(tc.outputs["Object"],n1.inputs["Vector"])
    r1=nt.nodes.new("ShaderNodeValToRGB"); r1.color_ramp.elements[0].position=0.35; r1.color_ramp.elements[1].position=0.7; nt.links.new(n1.outputs["Fac"],r1.inputs[0])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.inputs["A"].default_value=(*col,1); mx.inputs["B"].default_value=(*dark,1); nt.links.new(r1.outputs[0],mx.inputs["Factor"])
    out=mx.outputs[2]
    if chip>0:
        vo=nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=scale*3.2; nt.links.new(tc.outputs["Object"],vo.inputs["Vector"])
        n2=nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=scale*1.5; nt.links.new(tc.outputs["Object"],n2.inputs["Vector"])
        mm=nt.nodes.new("ShaderNodeMath"); mm.operation='MULTIPLY'; nt.links.new(vo.outputs["Distance"],mm.inputs[0]); nt.links.new(n2.outputs["Fac"],mm.inputs[1])
        r2=nt.nodes.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].position=0.78-chip*0.5; r2.color_ramp.elements[1].position=0.78-chip*0.5+0.04
        r2.color_ramp.elements[0].color=(0,0,0,1); r2.color_ramp.elements[1].color=(1,1,1,1)
        nt.links.new(mm.outputs[0],r2.inputs[0])
        mx2=nt.nodes.new("ShaderNodeMix"); mx2.data_type='RGBA'; mx2.inputs["B"].default_value=(*chipcol,1); nt.links.new(out,mx2.inputs["A"]); nt.links.new(r2.outputs[0],mx2.inputs["Factor"]); out=mx2.outputs[2]
    nt.links.new(out,b.inputs["Base Color"])
    b.inputs["Metallic"].default_value=metal
    return m
_GV=[]
def grain_variants():
    """a handful of irregular crystal-like powder grain meshes (instanced): rounded blobs with facets and random bumps"""
    if _GV: return _GV
    for v in range(7):
        rr=random.Random(100+v); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1.0)
        sx,sy,sz=rr.uniform(0.7,1.25),rr.uniform(0.6,1.0),rr.uniform(0.75,1.3)
        for vt in bm.verts:
            k=rr.uniform(0.72,1.12); vt.co=Vector((vt.co.x*sx*k,vt.co.y*sy*k,vt.co.z*sz*k))
        me=bpy.data.meshes.new("gv%d"%v); bm.to_mesh(me); bm.free()
        if v%3!=0: me.shade_smooth()
        _GV.append(me)
    return _GV
def grain(loc,r,m,seed):
    rr=random.Random(seed); me=grain_variants()[seed%len(_GV)]
    if not m.name.startswith("grainO"): me=me.copy()
    o=bpy.data.objects.new("gr",me); bpy.context.collection.objects.link(o); o.location=loc; o.scale=(r,r,r); o.rotation_euler=(rr.uniform(0,6.3),rr.uniform(0,6.3),rr.uniform(0,6.3)); o.data.materials.clear(); o.data.materials.append(m)
    return o
def wall(y=5.5,w=40,h=14):
    m=pm("wallB",(0.52,0.70,0.86),0.85,bumps=(('noise',22,0.35,None),('noise',160,0.18,None),('noise',900,0.10,None)))
    box("wall",(0,y,h/2-0.5),(w,0.4,h),m,0.0)
    # skirting + a few plaster cracks/stains as real micro-detail
    box("skirt",(0,y-0.25,0.35),(w,0.2,0.7),pm("wallB2",(0.82,0.80,0.74),0.7,bumps=(('noise',60,0.3,None),)),0.02)
def glass_tube(loc=(0,0,0),H=3.2,R=0.34,fill=1.0,glow=0.0,powder=True,open_top=True,tip=0.0,name="tb",dens=0.62):
    """vertical glass tube with a phosphor coating on the inside wall. glow 0..1 = green light of the coating. returns root"""
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc
    G=bpy.data.materials.get("tubeG") or pm("tubeG",(0.95,0.99,1.0),0.03,trans=1.0,ior=1.5)
    top=H
    if open_top: prof=[(0.0,R),(top,R)]
    else: prof=[(0.0,R),(top-0.55,R),(top-0.42,R*0.93),(top-0.30,R*0.78),(top-0.20,R*(0.58-0.2*tip)),(top-0.11,R*(0.38-0.2*tip)),(top-0.04,R*(0.2-0.12*tip)),(top,0.0)]
    o=lathe_m(name+"g",prof,G,seg=64); o.parent=root
    if open_top:
        bpy.ops.mesh.primitive_torus_add(location=(0,0,top),major_radius=R,minor_radius=0.022,major_segments=48,minor_segments=8); t=bpy.context.object; t.data.materials.append(G); t.parent=root
    if powder:
        pc=wv(0.0,1.0,glow); col=(0.86*(1-pc)+0.10*pc,0.80*(1-pc)+0.75*pc,0.50*(1-pc)+0.08*pc)
        PM=mat("tubeP%d"%random.randint(0,99999),col,0.9,emit=(0.15,1.0,0.2) if glow>0 else None,es=glow*0.85,noise=0.7,nscale=260)
        nt=PM.node_tree; b_=nt.nodes["Principled BSDF"]
        vo=nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=70; vo.feature='F1'
        tcn=nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tcn.outputs["Object"],vo.inputs["Vector"])
        bp2=nt.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value=0.9; bp2.inputs["Distance"].default_value=0.02; nt.links.new(vo.outputs["Distance"],bp2.inputs["Height"])
        if b_.inputs["Normal"].is_linked:
            nt.links.remove(b_.inputs["Normal"].links[0])
        nt.links.new(bp2.outputs["Normal"],b_.inputs["Normal"])
        cm=nt.nodes.new("ShaderNodeMix"); cm.data_type='RGBA'; cm.blend_type='MULTIPLY'; cm.inputs["Factor"].default_value=1.0
        cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.55,0.5,0.5,1); cr.color_ramp.elements[1].color=(1.2,1.1,1.0,1); nt.links.new(vo.outputs["Distance"],cr.inputs[0])
        if not b_.inputs["Emission Strength"].default_value>0.01:
            cm.inputs["A"].default_value=(*col,1); nt.links.new(cr.outputs[0],cm.inputs["B"]); nt.links.new(cm.outputs[2],b_.inputs["Base Color"])
        vm=nt.nodes.new("ShaderNodeTexVoronoi"); vm.inputs["Scale"].default_value=120; vm.inputs["Randomness"].default_value=1.0; nt.links.new(tcn.outputs["Object"],vm.inputs["Vector"])
        nz2=nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value=9; nt.links.new(tcn.outputs["Object"],nz2.inputs["Vector"])
        mm2=nt.nodes.new("ShaderNodeMath"); mm2.operation='ADD'; nt.links.new(vm.outputs["Distance"],mm2.inputs[0]); nt.links.new(nz2.outputs["Fac"],mm2.inputs[1]); mm2.inputs[1].default_value=0.0
        mm3=nt.nodes.new("ShaderNodeMath"); mm3.operation='MULTIPLY_ADD'; mm3.inputs[1].default_value=0.5; nt.links.new(vm.outputs["Distance"],mm3.inputs[0]); nt.links.new(nz2.outputs["Fac"],mm3.inputs[2])
        rk=nt.nodes.new("ShaderNodeValToRGB"); rk.color_ramp.elements[0].position=dens-0.03; rk.color_ramp.elements[1].position=dens+0.03
        rk.color_ramp.elements[0].color=(1,1,1,1); rk.color_ramp.elements[1].color=(0,0,0,1); nt.links.new(mm3.outputs[0],rk.inputs[0])
        tr_=nt.nodes.new("ShaderNodeBsdfTransparent"); mxs=nt.nodes.new("ShaderNodeMixShader"); o_=nt.nodes["Material Output"]
        nt.links.new(rk.outputs[0],mxs.inputs[0]); nt.links.new(tr_.outputs[0],mxs.inputs[1]); nt.links.new(b_.outputs[0],mxs.inputs[2]); nt.links.new(mxs.outputs[0],o_.inputs["Surface"])
        c=lathe_m(name+"p",[(0.06,R-0.04),(H*0.97*fill,R-0.04)],PM,seg=64); c.parent=root
    return root
def base_stand(loc=(0,0,0),R=0.62):
    m=pm("baseK",(0.035,0.035,0.04),0.72,bumps=(('noise',40,0.7,None),('noise',300,0.5,None),('noise',1600,0.35,None)))
    lathe_m("stand",[(0.0,R),(0.16,R),(0.2,R*0.8),(0.34,R*0.72),(0.38,R*0.55),(0.40,0.0)],m,loc=loc,seg=64)
    cyl((loc[0],loc[1],loc[2]+0.41),R*0.55,0.03,pm("standRing",(0.5,0.5,0.52),0.45,bumps=(('noise',200,0.4,None),)),seg=64)
def lamp(loc=(-2.2,1.6,0),on=1.0,aimat=(0,0,1.5)):
    """red desk lamp: round base, jointed arm, cone shade, warm-white-red bulb. on 0..1 changes the bulb and the spot light"""
    R_=pm("lampR",(0.30,0.008,0.008),0.55,bumps=(('noise',200,0.2,None),)); K=pm("lampB",(0.05,0.05,0.055),0.5)
    x,y,z=loc
    lathe_m("lbase",[(0.0,0.7),(0.14,0.7),(0.22,0.55),(0.3,0.0)],R_,loc=(x,y,z),seg=48)
    tube("larm1",[(x,y,0.3),(x,y,1.9),(x-0.4,y-0.3,3.2)],0.07,K)
    tube("larm2",[(x-0.4,y-0.3,3.2),(x-0.9,y-0.6,4.0)],0.07,K)
    sh=lathe_m("lshade",[(0.0,0.0),(0.1,0.12),(0.45,0.62),(0.5,0.68),(0.46,0.68),(0.42,0.62),(0.08,0.1)],R_,loc=(x-0.9,y-0.6,3.95),rot=(math.radians(150),0,math.radians(30)),seg=48)
    b=sph((x-0.98,y-0.7,3.55),(0.16,0.16,0.2),mat("tubeE_l",(1.0,0.9,0.8),0.2,emit=(1.0,0.75,0.55),es=30*on),20)
    if on>0.02:
        l=light('AREA',(x-1.0,y-0.8,3.5),2600*on,(1.0,0.55,0.4),size=1.2); aim(l,aimat)
def beam(x0,tgt,k):
    """visible light cone from the bulb to the tube (fades with k)"""
    if k<0.02: return
    v=Vector(tgt)-Vector(x0); L=v.length
    m=flame_mat("beamM",(1.0,0.75,0.5),1.1*k,0.5)
    bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=0.02,radius2=0.5,depth=L,location=tuple(Vector(x0)+v*0.5)); c=bpy.context.object
    c.rotation_mode='QUATERNION'; c.rotation_quaternion=v.to_track_quat('Z','Y'); c.data.materials.append(m)
def powder_grains(c,n,spread,seed=1,size=0.012,zr=(0,0.3)):
    size=min(size,0.016); n=int(n*2.2); spread=spread*1.1
    m=mat("tubeB",(0.88,0.80,0.52),0.8,noise=0.4,nscale=500); grains(c,n,spread,m,seed=seed,zr=zr,size=size*0.7)

def rimstrips(k=1.0,cx=0.0):
    """two tall soft strips left/right-behind: bright edge lines on the glass, volume on every cylinder"""
    for sx_,col in ((-5.0,(1.0,0.92,0.8)),(5.2,(0.75,0.9,1.0))):
        l=light('AREA',(cx+sx_,-1.5,3.0),1500*k,col,size=1.0); l.data.shape='RECTANGLE'; l.data.size=0.7; l.data.size_y=5.0; aim(l,(cx,0,2.0))
    l=light('AREA',(cx+0.5,5.0,4.5),1800*k,(1.0,0.95,0.85),size=3.0); aim(l,(cx,0,2.0))     # back rim
def sunblinds(k=1.0):
    """warm window sun through venetian blinds: sharp stripe shadows on the table and wall (blinds are invisible to the camera, shadows stay)"""
    l=bpy.data.lights.new("sun","SUN"); l.energy=3.2*k; l.color=(1.0,0.86,0.66); l.angle=math.radians(0.9)
    o=bpy.data.objects.new("sun",l); bpy.context.collection.objects.link(o); o.rotation_euler=(math.radians(58),math.radians(6),math.radians(-38))
    if k>0.05:
        d=Vector((0,0,-1)); d.rotate(o.rotation_euler)
        for i in range(9):
            b=box("blind%d"%i,(-4.5+0.0,-9.0,5.5+i*0.55),(14,0.05,0.23),pm("blindM",(0.9,0.9,0.88),0.6),0.0,rot=(math.radians(-20),0,0))
            b.visible_camera=False
def shelf(x=-1.8,z=5.6):
    W_=pm("shelfW",(0.38,0.22,0.12),0.75,bumps=(('noise',40,0.5,None),('noise',300,0.3,None)))
    box("shelf",(x,5.15,z),(4.2,0.7,0.14),W_,0.02)
    rr=random.Random(11)
    xx=x-1.8
    for i in range(7):
        w=rr.uniform(0.18,0.34); h=rr.uniform(0.7,1.1); col=[(0.45,0.12,0.1),(0.12,0.25,0.4),(0.75,0.65,0.3),(0.2,0.35,0.2),(0.55,0.5,0.45)][i%5]
        box("bk%d"%i,(xx+w/2,5.1,z+0.07+h/2),(w,0.5,h),pm("bookM%d"%i,col,0.8,bumps=(('noise',80,0.4,None),('noise',500,0.25,None))),0.015,rot=(0,rr.uniform(-0.03,0.03),0))
        xx+=w+0.02
def tape_roll(loc):
    x,y,z=loc
    core=worn("tapeCore",(0.55,0.42,0.28),0.9,dark=(0.3,0.22,0.14),scale=30,bumps=(('noise',200,0.8,None),('noise',900,0.5,None)))
    TP=worn("tapeM",(0.62,0.50,0.30),0.62,dark=(0.40,0.30,0.16),scale=12,bumps=(('noise',500,0.35,None),('wave',90,0.3,'Z')))
    lathe_m("tcore",[(0.0,0.19),(0.26,0.19)],core,loc=(x,y,z),seg=48)
    lathe_m("troll",[(0.0,0.22),(0.0,0.42),(0.015,0.435),(0.235,0.435),(0.25,0.42),(0.25,0.22)],TP,loc=(x,y,z+0.0),seg=64)
    lathe_m("tinner",[(0.0,0.19),(0.0,0.22),(0.25,0.22),(0.25,0.19)],TP,loc=(x,y,z),seg=48)
    # loose tail curling off the roll onto the desk
    tube("ttail",[(x+0.40,y-0.12,0.2),(x+0.62,y-0.42,0.05),(x+0.95,y-0.55,0.012)],0.12,TP)
def screwdriver(loc,rz=0.4):
    x,y,z=loc; ax=Vector((math.cos(rz),math.sin(rz),0))
    HD=pm("sdH",(0.62,0.20,0.03),0.55,bumps=(('noise',500,0.12,None),('noise',2500,0.1,None)))
    HK=pm("sdHK",(0.03,0.03,0.035),0.6,bumps=(('noise',700,0.2,None),))
    ST=worn("sdS",(0.50,0.50,0.52),0.42,dark=(0.20,0.20,0.21),scale=60,chip=0.0,bumps=(('noise',400,0.5,None),('wave',300,0.6,'Y')),metal=0.9)
    base=Vector((x,y,0.14))
    prof=[(0.0,0.09),(0.04,0.16),(0.3,0.20)]
    for i in range(6): h0=0.45+i*0.17; prof+=[(h0,0.215),(h0+0.06,0.185),(h0+0.11,0.215)]
    prof+=[(1.55,0.17),(1.62,0.12),(1.66,0.1)]
    ho=lathe_m("sdh",prof,HD,loc=tuple(base),rot=(0,math.radians(90),rz),seg=40); ho.data.shade_smooth()
    lathe_m("sdhk",[(0.0,0.1),(0.04,0.165),(0.3,0.205),(0.32,0.205),(0.32,0.17)],HK,loc=tuple(base),rot=(0,math.radians(90),rz),seg=40)
    for i in range(10):
        a=2*math.pi*i/10; ofs=Vector((0,0,0))
    lathe_m("sds",[(1.55,0.045),(2.7,0.045),(2.72,0.03),(3.2,0.03),(3.2,0.0)],ST,loc=tuple(base),rot=(0,math.radians(90),rz),seg=14)
    cyl(tuple(base+ax*1.66),0.12,0.08,ST,rot=(0,math.radians(90),rz),seg=18)
def setdress():
    """lived-in table: mug, plant, pencil, notebook, power cable, wall shelf; all matte and worn"""
    desk_props(cx=0.7,cy=0.0,skip=('phone','pencil','book','plant'))
    desk_props(cx=-1.0,cy=-1.0,skip=('phone','pencil','book','mug'))
    # worn notebook (cloth cover, creased, curled paper edge) and a chewed wooden pencil
    NB=worn("nbW",(0.10,0.20,0.36),0.85,dark=(0.04,0.08,0.16),scale=16,chip=0.3,chipcol=(0.55,0.5,0.42),bumps=(('noise',400,0.8,None),('noise',2000,0.7,None)))
    box("nb2",(-1.5,-1.0,0.07),(1.4,1.9,0.14),NB,0.03,rot=(0,0,-0.25))
    box("nbp2",(-1.43,-1.0,0.075),(1.34,1.84,0.11),worn("pap2",(0.88,0.85,0.76),0.9,dark=(0.55,0.5,0.4),scale=25,bumps=(('wave',400,0.5,'Y'),('noise',1800,0.5,None))),0.0,rot=(0,0,-0.25))
    PW=worn("penW",(0.78,0.52,0.08),0.6,dark=(0.45,0.25,0.03),scale=30,chip=0.2,chipcol=(0.1,0.1,0.1),bumps=(('wave',500,0.5,'Y'),))
    cyl((0.9,-1.7,0.06),0.05,1.7,PW,rot=(0,math.radians(90),0.5),seg=6)
    cyl((0.9+0.85*math.cos(0.5),-1.7+0.85*math.sin(0.5),0.06),0.052,0.1,pm("penE",(0.7,0.3,0.3),0.8),rot=(0,math.radians(90),0.5),seg=8)
    PB=pm("cableK",(0.04,0.04,0.045),0.7,bumps=(('noise',300,0.3,None),))
    tube("cabl",[(-2.9,0.9,0.05),(-3.5,2.0,0.04),(-3.9,3.6,0.04)],0.035,PB)
    JG=bpy.data.materials.get("tubeG") or pm("tubeG",(0.95,0.99,1.0),0.03,trans=1.0,ior=1.5)
    lathe_m("jar",[(0.0,0.42),(0.9,0.42),(0.95,0.3),(1.05,0.3)],JG,loc=(2.3,0.4,0.0),seg=48)
    cyl((2.3,0.4,0.35),0.38,0.7,worn("tubeB4",(0.85,0.32,0.04),0.9,dark=(0.45,0.16,0.02),scale=120,bumps=(('noise',500,1.0,None),('noise',2200,0.9,None))),seg=40)
    cyl((2.3,0.4,1.1),0.33,0.12,pm("jarLid",(0.1,0.1,0.11),0.5,bumps=(('noise',300,0.4,None),)),seg=40)
    tape_roll((1.25,-1.5,0.0)); screwdriver((-0.9,-2.0,0.0),rz=0.45)
    # dust and fine scratches on the table: a few paper scraps
    PP=pm("scrap",(0.9,0.88,0.8),0.85,bumps=(('noise',200,0.5,None),))
    for i,(x,y,r) in enumerate(((1.5,-1.6,0.4),(-0.8,-1.9,1.2))): box("scr%d"%i,(x,y,0.01),(0.7,0.5,0.01),PP,0.0,rot=(0,0,r))
def trefoil(loc,r,rot=(math.radians(90),0,0)):
    K=mat("gasT",(0.02,0.02,0.02),0.5)
    bd=bpy.data.objects.new("tref",None); bpy.context.collection.objects.link(bd); bd.location=loc; bd.rotation_euler=rot
    for k in range(3):
        a0=math.radians(30+120*k); bm=bmesh.new(); vs=[bm.verts.new((0,0,0))]
        N=14
        for i in range(N+1):
            a=a0+math.radians(60)*i/N; vs.append(bm.verts.new((r*0.82*math.cos(a),r*0.82*math.sin(a),0)))
        for i in range(1,N+1): bm.faces.new((vs[0],vs[i],vs[i+1]))
        me=bpy.data.meshes.new("tw"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("tw",me); bpy.context.collection.objects.link(o); me.materials.append(K); o.parent=bd
        sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=0.01
    c=cyl((0,0,0),r*0.16,0.02,K,seg=24); c.parent=bd
def gas_cyl(loc,rz=0.0,H=3.4,R=0.55):
    """steel gas cylinder: matte worn mustard paint, chips to bare steel, rust at the foot, dents, a foot ring, shoulder, valve with handwheel and a collar, stencilled trefoil on a weathered label"""
    Y=worn("gasY",(0.52,0.31,0.015),0.78,dark=(0.20,0.10,0.02),scale=9,chip=0.35,chipcol=(0.33,0.31,0.30),bumps=(('noise',14,0.45,None),('noise',90,0.5,None),('noise',700,0.55,None)))
    RU=worn("gasRust",(0.30,0.13,0.05),0.95,dark=(0.10,0.05,0.03),scale=40,bumps=(('noise',50,0.9,None),('noise',600,0.7,None)))
    ST=worn("gasT2",(0.30,0.30,0.31),0.45,dark=(0.12,0.12,0.13),scale=50,bumps=(('noise',300,0.7,None),),metal=0.9)
    BR=worn("gasT3",(0.55,0.36,0.10),0.4,dark=(0.25,0.15,0.04),scale=40,bumps=(('noise',400,0.6,None),),metal=0.9)
    lathe_m("gfoot",[(0.0,R*1.06),(0.18,R*1.06),(0.2,R*1.0),(0.26,R*1.0)],RU,loc=loc,seg=64)
    lathe_m("gcyl",[(0.26,R*0.99),(0.32,R),(H*0.80,R),(H*0.86,R*0.93),(H*0.92,R*0.7),(H*0.965,R*0.34),(H*0.98,R*0.28)],Y,loc=loc,seg=96)
    lathe_m("gcol",[(H*0.97,R*0.34),(H*0.97,R*0.40),(H*1.02,R*0.40),(H*1.02,R*0.30)],ST,loc=loc,seg=32)
    lathe_m("gband",[(H*0.74,R*1.003),(H*0.74,R*1.012),(H*0.76,R*1.012),(H*0.76,R*1.003)],ST,loc=loc,seg=96)
    # valve block, outlet, handwheel
    cyl((loc[0],loc[1],loc[2]+H*1.02+0.17),0.17,0.34,BR,seg=24)
    cyl((loc[0]+0.26,loc[1],loc[2]+H*1.02+0.22),0.075,0.34,BR,rot=(0,math.radians(90),0),seg=18)
    cyl((loc[0]+0.44,loc[1],loc[2]+H*1.02+0.22),0.1,0.06,ST,rot=(0,math.radians(90),0),seg=18)
    cyl((loc[0],loc[1],loc[2]+H*1.02+0.40),0.24,0.04,ST,seg=32)
    cyl((loc[0],loc[1],loc[2]+H*1.02+0.43),0.05,0.1,BR,seg=12)
    # weathered label with a stencilled trefoil
    cyl((loc[0],loc[1]-R*0.995,loc[2]+H*0.45),0.36,0.015,worn("gasLab",(0.62,0.58,0.40),0.85,dark=(0.25,0.20,0.10),scale=20,chip=0.2,chipcol=(0.30,0.14,0.04),bumps=(('noise',300,0.6,None),)),rot=(math.radians(90),0,0),seg=48)
    trefoil((loc[0],loc[1]-R*0.995-0.012,loc[2]+H*0.45),0.3,rot=(math.radians(90),0,0))
def spark(c,r,col,es):
    return sph(c,(r,r,r),pemit("elecE",col,es),10)
def macro_set(glowk=0.5):
    d=bpy.data.objects.get('dome')
    if d: d.hide_render=True
    nt=S.world.node_tree; nt.nodes.clear(); out=nt.nodes.new("ShaderNodeOutputWorld"); bg=nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value=(0.004,0.02,0.018,1); bg.inputs[1].default_value=1.0; nt.links.new(bg.outputs[0],out.inputs[0])
    l=light('AREA',(-3,-4,3),120,(0.7,0.9,1.0),size=3); aim(l,(0,0,0))
def hotpoint(m_,k):
    pass
def pgrad(name,col,es_c,es_e):
    """emission panel brighter in the middle (diffuser vignette)"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tc=nt.nodes.new("ShaderNodeTexCoord"); g=nt.nodes.new("ShaderNodeTexGradient"); g.gradient_type='SPHERICAL'
    mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(0.5,0.5,0.5); nt.links.new(tc.outputs["Generated"],mp.inputs["Vector"]); nt.links.new(mp.outputs[0],g.inputs["Vector"])
    mp.inputs["Location"].default_value=(-0.5,-0.5,-0.5)
    r=nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value=0.0; r.inputs["From Max"].default_value=1.0; r.inputs["To Min"].default_value=es_e; r.inputs["To Max"].default_value=es_c
    nt.links.new(g.outputs["Fac"],r.inputs["Value"])
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); nt.links.new(r.outputs[0],e.inputs[1])
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0],o.inputs[0]); return m
def gem(name,col,es):
    """glowing crystal grain: emission brighter in the middle of each facet area, darker rim, tiny noise"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.4
    tc=nt.nodes.new("ShaderNodeTexCoord"); no=nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=6; no.inputs["Detail"].default_value=6; nt.links.new(tc.outputs["Object"],no.inputs["Vector"])
    ma=nt.nodes.new("ShaderNodeMath"); ma.operation='MULTIPLY'; nt.links.new(lw.outputs["Facing"],ma.inputs[0]); ma.inputs[1].default_value=1.0
    mb=nt.nodes.new("ShaderNodeMath"); mb.operation='ADD'; nt.links.new(ma.outputs[0],mb.inputs[0]); nt.links.new(no.outputs["Fac"],mb.inputs[1])
    mc=nt.nodes.new("ShaderNodeMath"); mc.operation='MULTIPLY'; mc.inputs[1].default_value=es*0.75; nt.links.new(mb.outputs[0],mc.inputs[0])
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); nt.links.new(mc.outputs[0],e.inputs[1])
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0],o.inputs[0]); return m
def comet_mat(name,col,es):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"],sp.inputs[0])
    r=nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value=0.0; r.inputs["From Max"].default_value=1.0; nt.links.new(sp.outputs[0],r.inputs["Value"])
    pw=nt.nodes.new("ShaderNodeMath"); pw.operation='POWER'; pw.inputs[1].default_value=2.2; nt.links.new(r.outputs[0],pw.inputs[0])
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=es
    t=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(pw.outputs[0],mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2])
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0],o.inputs[0]); return m
def flame_mat(name,col,es,alpha):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=es
    t=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader")
    lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.5
    ma=nt.nodes.new("ShaderNodeMath"); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=alpha; ma.inputs[2].default_value=0.0
    nt.links.new(lw.outputs["Facing"],ma.inputs[0]); nt.links.new(ma.outputs[0],mx.inputs[0])
    nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2])
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0],o.inputs[0]); return m
def tube_wall_grains(n,R,L,seed,zc,u,glowfun,Lz=2.8):
    """phosphor grains lining the glass wall seen from inside: dense bed of small irregular orange grains; glowfun(i)->0..1 lights one green"""
    rr=random.Random(seed); gs=[]
    om=mat("grainE_o",(0.55,0.22,0.04),0.8,noise=0.6,nscale=900)
    for i in range(n):
        x=rr.uniform(-L,L); z=zc+rr.uniform(-Lz,Lz); s=rr.uniform(0.022,0.046); y=R+rr.uniform(-0.05,0.04)
        gl=glowfun(i)
        if gl>0.03: m_=pemit("grainE%d"%i,(0.06,0.9,0.1),gl*float(os.environ.get("GES","1.2")))
        else: m_=om
        o=sph((x,y,z),(s*rr.uniform(0.8,1.25),s*0.7,s*rr.uniform(0.8,1.2)),m_,10); o.rotation_euler=(rr.uniform(0,3),rr.uniform(0,3),rr.uniform(0,3))
        gs.append((x,y,z,s))
    return gs
# ---------------- scenes ----------------
def pour_set(f0,f1,U_,cam):
    """shared set of the pour shots: funnel over the tube, powder falls and sticks to the inner wall (thin coating), lamp lit"""
    desk(w=40,dd=26); setdress(); sunblinds(1.0); lights(0.6,cx=0,cy=0); rimstrips(0.8); dim(0.85)
    lamp((-2.4,0.8,0),on=1.0,aimat=(0,0,2.0))
    base_stand((0,0,0)); fill=wv(f0,f1,eo(U_))
    glass_tube((0,0,0.4),H=3.6,R=0.36,fill=fill,glow=0.0,name="t1")
    F=worn("tubeB2",(0.50,0.40,0.26),0.9,dark=(0.26,0.2,0.12),scale=18,bumps=(('noise',300,0.9,None),('noise',1500,0.8,None)))
    fz=4.3+0.08*math.sin(U_*20)
    fz=4.18+0.05*math.sin(U_*9)
    lathe_m("funnel",[(-0.62,0.12),(-0.6,0.20),(0.0,0.20),(0.9,0.9),(1.0,0.96),(0.97,0.96),(0.88,0.86),(0.02,0.16),(-0.58,0.16),(-0.6,0.12)],F,loc=(0.0,0.0,fz),seg=48)
    # powder heap inside the bowl (the pour comes from it) and a few grains clinging to the rim
    rh=random.Random(4)
    DM=mat("tubeB3",(0.88,0.80,0.52),0.8)
    for k in range(90):
        r_=0.45*math.sqrt(rh.random()); a_=rh.uniform(0,6.283); zz=fz+0.42-0.2*(r_/0.45)**1.5+rh.uniform(0,0.04)
        sph((r_*math.cos(a_),r_*math.sin(a_),zz),(0.03,0.03,0.025),DM,6)
    # powder stream: leaves the spout tip, thin at first, fans out and lands on the inner wall
    tip=fz-0.6
    for k in range(260):
        f=(U_*2.0+k/260)%1.0; z=tip-f*(tip-0.5)
        a_=k*2.4; rr_=0.012+0.10*f*((k%5)/4)
        sph((rr_*math.sin(a_),rr_*math.cos(a_),z),(0.011,0.011,0.011),DM,6)
    powder_grains((0.0,0.0,0.45),160,0.55,seed=2,size=0.035,zr=(0.0,0.08))
    spoon((2.2,-0.8,0.0),rz=0.6,fill=0.8)
    camera(*cam)
if SCN==1:     # wide establishing shot, moving: crane and orbit toward the funnel
    pour_set(0.04,0.5,U,(lerp((2.6,-8.4,2.7),(1.4,-7.6,3.3),eo(U)),lerp((-0.1,0,2.2),(-0.05,0,2.9),eo(U)),34,5.5))
elif SCN==11:   # close-up on the pour: tight on the funnel mouth and the rim of the tube, slow push and drift
    pour_set(0.5,0.97,U,(lerp((0.9,-3.9,4.5),(0.4,-3.4,4.1),eo(U)),lerp((0,0,3.8),(0,0,3.6),eo(U)),55,2.8))
elif SCN==2:   # lamp wide, moving: red lamp shines on the coated tube; the powder soaks up light
    desk(w=40,dd=26); setdress(); sunblinds(1.0); lights(0.9); rimstrips(0.6); dim(0.9)
    gl=0.0
    lamp((-1.9,0.9,0),on=1.0,aimat=(0,0,2.0)); on_=ss2(U/0.2)
    beam((-2.88,0.1,3.5),(0,0,2.2),on_)
    l_=light('SPOT',(-2.9,0.1,3.5),9000*on_,(1.0,0.7,0.5),size=0.3); aim(l_,(0,0,2.1)); l_.data.spot_size=math.radians(24); l_.data.spot_blend=0.4
    base_stand((0,0,0)); glass_tube((0,0,0.4),H=3.6,R=0.36,fill=0.97,glow=0.0,name="t2")
    powder_grains((0.0,0.0,0.45),160,0.55,seed=2,size=0.035,zr=(0.0,0.08))
    cp=lerp((-2.0,-7.4,3.2),(0.2,-6.9,3.1),eo(U)); camera(cp,lerp((-0.6,0,2.6),(0,0,2.1),eo(U)),lens=32,fstop=6.0)
elif SCN==12:   # lamp close-up: the lamp snaps off, the tube keeps a green glow that slowly fades (camera pushes in on the glow)
    desk(w=40,dd=26); setdress(); k=1.0-ss2((U-0.02)/0.07)
    sunblinds(max(0.0,k)); lights(0.9*max(0.0,k)); dim(0.06+0.84*max(0.0,k))
    lamp((-1.9,0.9,0),on=max(0.0,k),aimat=(0,0,2.0))
    gl=ss2((U-0.06)/0.22)*(1.0-0.35*ss2((U-0.7)/0.3))
    base_stand((0,0,0)); glass_tube((0,0,0.4),H=3.6,R=0.36,fill=0.97,glow=gl,name="t12")
    powder_grains((0.0,0.0,0.45),160,0.55,seed=2,size=0.035,zr=(0.0,0.08))
    light('POINT',(0,-0.6,2.0),110*gl,(0.3,1.0,0.4),size=0.4)
    if gl>0.02:    # soft halo around the glowing tube
        for hr,ha,he in ((0.5,0.25,0.9),(0.65,0.22,0.7),(0.8,0.2,0.5),(1.0,0.18,0.35),(1.25,0.15,0.25),(1.6,0.12,0.15)):
            hm=flame_mat("halo%d"%int(hr*10),(0.25,1.0,0.35),he*gl,ha)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1.0,location=(0,0,2.2)); h_=bpy.context.object; h_.scale=(hr,hr,2.1+hr*0.4); h_.data.materials.append(hm)
    cp=lerp((-1.6,-4.6,3.2),(0.2,-3.8,2.5),eo(U)); camera(cp,lerp((-1.0,0.4,3.0),(0,0,2.3),eo(U)),lens=50,fstop=3.2)
elif SCN==3:   # yellow gas cylinder with the radioactive trefoil feeds tritium through a hose into the tube; the tube glows brighter
    desk(w=40,dd=26); setdress(); sunblinds(0.7); lights(0.35); rimstrips(0.5); dim(0.3)
    gas_cyl((2.4,0.3,0.0),H=3.6)
    base_stand((-1.0,0,0)); gl=0.15+0.8*ss2(U)
    glass_tube((-1.0,0,0.4),H=3.6,R=0.36,fill=0.97,glow=gl,name="t3")
    powder_grains((-1.0,0.0,0.45),140,0.55,seed=3,size=0.035,zr=(0.0,0.08))
    hose=pm("gasHose",(0.05,0.05,0.06),0.6)
    tube("hose",[(2.54,0.3,3.9),(2.2,0.1,4.5),(-0.3,-0.1,4.6),(-1.0,0.0,4.15)],0.06,hose)
    pts=[Vector(p) for p in [(2.54,0.3,3.9),(2.2,0.1,4.5),(-0.3,-0.1,4.6),(-1.0,0.0,4.15),(-1.0,0.0,2.2)]]
    for i in range(12):
        f=(U*1.6+i/12)%1.0; k=f*(len(pts)-1); a=int(k); b=min(a+1,len(pts)-1); p=pts[a]+(pts[b]-pts[a])*(k-a)
        sph(tuple(p),(0.035,0.035,0.035),pemit("tubeE_g",(0.3,1.0,0.4),3.0),10)
    l=light('POINT',(-1.0,-0.6,2.0),160*gl,(0.3,1.0,0.4),size=0.4)
    cp=lerp((0.3,-9.0,3.4),(0.5,-7.6,3.0),eo(U)); camera(cp,(0.7,0,2.4),lens=34,fstop=7.0)
elif SCN in (4,5):   # macro inside the empty sealed tube: a thin film of fine pale phosphor grains on the glass wall (far), clear gas space in front with tiny blue tritium atoms, electrons make single grains flash green
    macro_set(); steady=(SCN==5); rr=random.Random(5)
    def glowfun(i):
        ph=(U*(3.0 if steady else 1.6)+i*0.37)%1.0
        base=0.45 if steady else 0.0
        return min(1.0,base+(0.55 if steady else 1.0)*max(0.0,1.0-abs(ph-0.5)*(3.0 if steady else 6.0)))*(1.0 if ((i%3<2) if steady else (i%12==0)) else 0.0)
    box("gwall",(0,2.95,0),(16,0.04,16),worn("gwallM",(0.05,0.05,0.045),0.9,scale=10),0.0)
    OB=worn("grainO",(0.80,0.72,0.44),0.7,dark=(0.40,0.34,0.18),scale=70,bumps=(('noise',1400,0.7,None),('voro',900,0.6,None)))
    N=int(os.environ.get("NGR","7000"))
    for i in range(N):
        y=2.85+rr.uniform(-0.12,0.05); r=rr.uniform(0.014,0.034)
        x=rr.uniform(-1.9,1.9); z=rr.uniform(-3.2,3.2); g_=glowfun(i)
        if g_>0.03: m_=gem("grainE%d"%i,(0.04,0.9,0.08),g_*1.5)
        else: m_=OB
        grain((x,y,z),r,m_,i)
    # tiny tritium atoms drifting in the clear gas, one fast with a thin streak; electrons as faint sparks hitting the film
    for j in range(40):
        ph=(U*0.35+j/40.0)%1.0; ax=rr.uniform(-1.6,1.6)+0.2*math.sin(U*5+j); az=rr.uniform(-2.6,2.6)+0.2*math.cos(U*4+j); ay=rr.uniform(0.3,2.2)
        sph((ax,ay,az),(0.018,0.018,0.018),pemit("atomD%d"%j,(0.3,0.6,1.0),2.5),8)
    bx=wv(-1.8,1.8,(U*(1.0 if not steady else 1.6))%1.0); bz=0.4*math.sin(U*6.28)-0.1; by=1.0
    sph((bx,by,bz),(0.035,0.035,0.035),pemit("atomBlue",(0.3,0.6,1.0),4.0),20)
    sph((bx-0.3,by,bz),(0.3,0.008,0.008),comet_mat("atomTr",(0.25,0.5,1.0),3.0),16)
    for i in range(6 if not steady else 12):
        ph=(U*(1.2 if not steady else 2.0)+i/(6 if not steady else 12))%1.0
        sx=rr.uniform(-1.4,1.4); sz=rr.uniform(-2.2,2.2)
        spark((sx+0.2*ph,wv(1.0,2.8,ph),sz+0.2*ph),0.012,(1.0,0.95,0.7),6)
    for i in range(4): light('POINT',(rr.uniform(-1.2,1.2),rr.uniform(2.2,2.6),rr.uniform(-1.4,1.4)),(1.0 if not steady else 3.0)*(0.5+0.5*math.sin(U*8+i*2)),(0.25,1.0,0.4),size=0.05)
    l2=light('AREA',(-1.8,-0.8,1.8),200,(1.0,0.92,0.8),size=2.0); aim(l2,(0,1.5,0)); l3=light('AREA',(2.2,-0.4,-1.0),70,(0.6,0.8,1.0),size=2.0); aim(l3,(0,1.5,0))
    cp=lerp((0.35,-0.6,0.28),(0.2,-0.2,0.2),eo(U)); camera(cp,(0,2.0,0.0),lens=50,fstop=2.4,focus=3.5)
elif SCN==6:   # the tube end is sealed in a flame: gas stays in
    desk(w=40,dd=26); setdress(); sunblinds(0.3); lights(0.4); rimstrips(0.5,cx=0.5); dim(0.2)
    base_stand((0,0,0)); k=ss2(U*1.15)
    glass_tube((0,0,0.4),H=3.6,R=0.36,fill=0.97,glow=0.25+0.5*k,open_top=False,tip=k,name="t6")
    powder_grains((0.0,0.0,0.45),140,0.55,seed=2,size=0.035,zr=(0.0,0.08))
    # burner: worn steel nozzle on the right with a knurled grip + hose, a big layered flame (blue core, yellow, orange, soft outer) licking the neck of the tube
    ff=1.0+0.07*math.sin(U*61)+0.04*math.sin(U*113)
    nz=2.35; ly=1.0
    rf=random.Random(8); FM=[flame_mat("fp%d"%i,c,e_,al) for i,(c,e_,al) in enumerate((((1.0,0.12,0.005),1.3,0.45),((1.0,0.32,0.01),2.2,0.55),((1.0,0.6,0.08),3.2,0.65),((0.5,0.7,1.0),7.0,0.95)))]
    Lf=nz-0.1
    for i in range(110):
        t_=(i/109.0); x_=nz-0.1-t_*Lf
        wdt=(0.02+0.22*math.sin(min(1.0,t_*3.2)*math.pi*0.5)**0.8*(1-t_)**1.0)*ff*(1+0.3*math.sin(t_*23+U*52+i))
        ci=3 if t_<0.18 else (2 if t_<0.42 else (1 if t_<0.7 else 0))
        for rep_ in range(2):
            sp_=0.38 if ci==3 else 0.7
            y_=rf.uniform(-0.5,0.5)*wdt*sp_; z_=3.95+t_*0.22*(1+0.4*math.sin(U*40+i))+rf.uniform(-0.5,0.5)*wdt*sp_
            rr_=wdt*rf.uniform(0.45,0.8)*(0.55 if ci==3 else 1.0)
            sph((x_,y_,z_),(rr_*2.6,rr_,rr_*1.15),FM[ci],14)
    for q in range(7):    # licking tongues at the tip
        t_=rf.uniform(0.55,0.95); sph((nz-0.1-t_*Lf,rf.uniform(-0.05,0.05),3.95+t_*0.2+rf.uniform(-0.06,0.12)),(0.28,0.03,0.045),FM[0 if q%2 else 1],10)
    NS=worn("nozS",(0.42,0.42,0.44),0.45,dark=(0.12,0.12,0.13),scale=40,bumps=(('noise',300,0.6,None),),metal=0.9)
    cyl((nz+0.5,0,3.95),0.16,1.1,NS,rot=(0,math.radians(90),0),seg=28)
    cyl((nz,0,3.95),0.11,0.22,NS,rot=(0,math.radians(90),0),seg=28)
    for i in range(7): cyl((nz+0.25+i*0.1,0,3.95),0.19,0.04,NS,rot=(0,math.radians(90),0),seg=28)
    tube("bhose",[(nz+1.0,0,3.95),(nz+1.7,0.1,3.2),(nz+2.6,0.5,1.0),(nz+2.2,1.0,0.05)],0.09,pm("bhoseM",(0.06,0.045,0.04),0.75,bumps=(('noise',200,0.5,None),)))
    l=light('POINT',(0.5,-0.6,3.9),260*(0.8+0.2*math.sin(U*40)),(1.0,0.5,0.18),size=0.5)
    l2=light('POINT',(0.1,-0.3,3.9),40,(1.0,0.45,0.1),size=0.2)
    cp=lerp((1.4,-7.4,4.0),(1.1,-6.4,3.9),eo(U)); camera(cp,(1.2,0,3.5),lens=36,fstop=6.0)
elif SCN==7:   # dozens of tubes in a wooden display case behind a frosted acrylic panel: the panel slides away, then back, tubes glowing
    desk(w=40,dd=26); setdress(); sunblinds(0.25); lights(0.35); dim(0.14)
    rows=5; cols=11; CX=0.4; CZ=2.55; Wd=7.8; Ht=4.5
    WD=worn("caseW",(0.34,0.20,0.10),0.75,dark=(0.14,0.08,0.04),scale=10,chip=0.0,bumps=(('wave',60,0.7,'X'),('noise',300,0.6,None),('noise',1500,0.5,None)))
    MT=worn("railM",(0.45,0.45,0.47),0.4,dark=(0.18,0.18,0.19),scale=50,bumps=(('wave',500,0.5,'Y'),('noise',800,0.5,None)),metal=0.9)
    BKP=worn("panelB",(0.035,0.04,0.04),0.8,dark=(0.01,0.012,0.012),scale=14,bumps=(('noise',60,0.5,None),('noise',500,0.5,None)))
    # case: back plate, frame boards, top/bottom rails
    box("cback",(CX,0.9,CZ),(Wd,0.16,Ht),BKP,0.04)
    for sx_ in (-1,1): box("cside",(CX+sx_*(Wd/2+0.16),0.3,CZ),(0.32,1.4,Ht+0.5),WD,0.05)
    box("ctop",(CX,0.3,CZ+Ht/2+0.16),(Wd+0.64,1.4,0.32),WD,0.05)
    box("cbot",(CX,0.3,CZ-Ht/2-0.16),(Wd+0.64,1.4,0.32),WD,0.05)
    GT=bpy.data.materials.get("tubeG") or pm("tubeG",(0.95,0.99,1.0),0.03,trans=1.0,ior=1.5)
    CAP=pm("capK",(0.04,0.04,0.045),0.6,bumps=(('noise',400,0.4,None),))
    CORE=pemit("coreE",(0.03,1.0,0.08),1.0)
    for r_ in range(rows):
        z=CZ-Ht/2+0.5+r_*(Ht-1.0)/(rows-1)
        box("rail%d"%r_,(CX,0.62,z-0.52),(Wd,0.08,0.06),MT,0.01)
        for c_ in range(cols):
            x=CX-Wd/2+0.55+c_*(Wd-1.1)/(cols-1)
            lathe_m("sg%d_%d"%(r_,c_),[(-0.36,0.095),(0.36,0.095)],GT,loc=(x,0.45,z),seg=20)
            lathe_m("sp%d_%d"%(r_,c_),[(-0.34,0.06),(0.34,0.06)],CORE if (r_*cols+c_)%9 else pemit("coreD%d_%d"%(r_,c_),(0.03,1.0,0.08),0.55),loc=(x,0.45,z),seg=12)
            for e_ in (-1,1): cyl((x,0.45,z+e_*0.38),0.105,0.08,CAP,seg=16)
    sl=eo(min(1.0,U*1.6)); sl2=ss2((U-0.55)/0.4)
    px=(wv(0.0,-6.6,sl)*(1-sl2)+wv(-6.6,0.0,sl2)*sl2) if U>0.55 else wv(0.0,-6.6,sl)
    AC=pm("panelG",(0.82,0.93,0.86),0.42,trans=0.92,ior=1.35,bumps=(('noise',300,0.2,None),('noise',1500,0.25,None)))
    box("panel",(CX+px,-0.02,CZ),(Wd+0.1,0.16,Ht),AC,0.06)
    for sxx in (-1,1):
        for szz in (-1,1): cyl((CX+px+sxx*(Wd/2-0.18),-0.13,CZ+szz*(Ht/2-0.18)),0.07,0.06,MT,rot=(math.radians(90),0,0),seg=16)
    box("trk",(CX,-0.08,CZ+Ht/2-0.02),(Wd+0.7,0.28,0.1),MT,0.01); box("trk2",(CX,-0.08,CZ-Ht/2+0.02),(Wd+0.7,0.28,0.1),MT,0.01)
    l=light('AREA',(CX,-2.2,CZ),260,(0.3,1.0,0.45),size=5.0); aim(l,(CX,0,CZ))
    l=light('AREA',(CX,-2.0,0.6),120,(0.25,1.0,0.4),size=5.0); aim(l,(CX,0,0.0))
    cp=lerp((-1.4,-10.0,3.1),(1.4,-9.0,2.9),eo(U)); camera(cp,(CX,0,CZ-0.2),lens=34,fstop=6.0)
elif SCN==8:   # time passes: wall clock spins, the room lights die, the tube keeps glowing
    desk(w=40,dd=26); k=1.0-ss2((U-0.2)/0.45); setdress(); sunblinds(max(0.0,k)); lights(max(0.0,k)*0.9); dim(0.05+0.8*k)
    lamp((-3.0,1.4,0),on=max(0.0,k) if U<0.55 else 0.0,aimat=(0,0,2.0))
    base_stand((0.8,0,0)); glass_tube((0.8,0,0.4),H=3.6,R=0.36,fill=0.97,glow=0.85,name="t8")
    powder_grains((0.8,0.0,0.45),140,0.55,seed=2,size=0.035,zr=(0.0,0.08))
    # desk alarm clock (hands race: time passes)
    cx,cy=-1.6,1.0; Fc=mat("clockF",(0.93,0.9,0.82),0.6,noise=0.2,nscale=200)
    cyl((cx,cy,0.82),0.86,0.46,pm("clockR",(0.3,0.04,0.03),0.65,bumps=(('noise',200,0.5,None),)),rot=(math.radians(90),0,0),seg=48)
    for fx in (-0.5,0.5): cyl((cx+fx,cy,0.12),0.09,0.24,pm("clockFt",(0.5,0.5,0.52),0.45),seg=12)
    cyl((cx,cy-0.24,0.82),0.74,0.04,Fc,rot=(math.radians(90),0,0),seg=48)
    for hh in range(12):
        a_=hh/12*2*math.pi; box("tk%d"%hh,(cx+0.62*math.sin(a_),cy-0.27,0.82+0.62*math.cos(a_)),(0.04,0.02,0.1),mat("clockK",(0.05,0.05,0.05),0.5),0.0,rot=(0,-a_,0))
    a_m=U*2*math.pi*6; a_h=U*2*math.pi*0.5
    box("hm",(cx+0.28*math.sin(a_m),cy-0.28,0.82+0.28*math.cos(a_m)),(0.035,0.02,0.58),mat("clockK2",(0.05,0.05,0.05),0.5),0.0,rot=(0,-a_m,0))
    box("hh",(cx+0.18*math.sin(a_h),cy-0.28,0.82+0.18*math.cos(a_h)),(0.05,0.02,0.36),mat("clockK3",(0.05,0.05,0.05),0.5),0.0,rot=(0,-a_h,0))
    l=light('POINT',(0.8,-0.6,2.2),150,(0.3,1.0,0.4),size=0.4)
    cp=lerp((1.2,-8.2,3.0),(0.8,-7.2,2.8),eo(U)); camera(cp,(-0.3,0.5,1.9),lens=34,fstop=6.0)
elif SCN==9:   # dark studio: the green exit sign hangs on chains over the desk (our backdrop + our desk), coloured blocks catch the green
    desk(w=40,dd=26); setdress(); lights(0.07); dim(0.12,0.08)
    EW=pgrad("exitG",(0.05,0.75,0.1),1.25,0.55); WM=pemit("exitW",(0.55,0.95,0.62),1.5)
    AL=worn("signAl",(0.55,0.55,0.57),0.42,dark=(0.18,0.18,0.19),scale=40,chip=0.0,bumps=(('wave',700,0.6,'Y'),('noise',500,0.6,None),('noise',2500,0.5,None)),metal=0.9)
    DK=worn("signK",(0.03,0.035,0.03),0.7,dark=(0.01,0.012,0.01),scale=30,bumps=(('noise',200,0.5,None),('noise',1500,0.5,None)))
    sx,sy,sz=0.0,3.0,4.3; W_,H_=6.6,2.3
    # housing: aluminium extrusion frame with rounded profile, back box, end caps, diffuser face
    box("sback",(sx,sy+0.22,sz),(W_,0.3,H_),DK,0.05)
    for dz in (-1,1): box("sfh",(sx,sy,sz+dz*(H_/2-0.09)),(W_,0.5,0.2),AL,0.07)
    for dx in (-1,1): box("sfv",(sx+dx*(W_/2-0.09),sy,sz),(0.2,0.5,H_),AL,0.07)
    box("sgl",(sx,sy-0.1,sz),(W_-0.36,0.06,H_-0.36),EW,0.0)
    # pictogram: running man (left), door, arrow
    mx=sx-2.0; zz=sz-0.1; yy=sy-0.16
    sph((mx+0.12,yy,zz+0.78),(0.19,0.03,0.19),WM,20)
    tube("tors",[(mx-0.15,yy,zz-0.05),(mx+0.02,yy,zz+0.5)],0.11,WM)
    tube("lg1",[(mx-0.15,yy,zz-0.05),(mx+0.3,yy,zz-0.25),(mx+0.65,yy,zz-0.75)],0.09,WM)
    tube("lg2",[(mx-0.15,yy,zz-0.05),(mx-0.5,yy,zz-0.35),(mx-0.9,yy,zz-0.6)],0.09,WM)
    tube("am1",[(mx+0.02,yy,zz+0.45),(mx+0.5,yy,zz+0.3),(mx+0.75,yy,zz+0.55)],0.07,WM)
    tube("am2",[(mx+0.02,yy,zz+0.45),(mx-0.4,yy,zz+0.5),(mx-0.65,yy,zz+0.22)],0.07,WM)
    box("door",(sx+0.45,yy,sz),(0.95,0.02,1.55),WM,0.0); box("door2",(sx+0.45,yy-0.005,sz),(0.6,0.02,1.25),EW,0.0)
    box("ar1",(sx+2.0,yy,sz),(1.25,0.02,0.24),WM,0.0)
    for s_ in (1,-1): box("ar2",(sx+2.55,yy,sz+s_*0.19),(0.62,0.02,0.22),WM,0.0,rot=(0,s_*math.radians(40),0))
    # real hardware: top plate with 4 screws, two chains of links, a cable gland and a braided cable up to the ceiling, side clamps
    for dx in (-1,1):
        x0=sx+dx*2.6
        box("eye",(x0,sy,sz+H_/2+0.14),(0.5,0.4,0.12),AL,0.03)
        cyl((x0,sy,sz+H_/2+0.22),0.09,0.1,AL,seg=16)
        for i in range(13):
            zl=sz+H_/2+0.35+i*0.34
            bpy.ops.mesh.primitive_torus_add(location=(x0,sy,zl),major_radius=0.13,minor_radius=0.032,major_segments=20,minor_segments=8,rotation=(math.radians(90),0,math.radians(90) if i%2 else 0)); t_=bpy.context.object; t_.data.materials.append(AL)
    cyl((sx,sy+0.22,sz+H_/2+0.18),0.11,0.2,AL,seg=16)
    tube("cabS",[(sx,sy+0.22,sz+H_/2+0.2),(sx+0.3,sy+0.5,sz+H_/2+1.2),(sx+0.1,sy+0.6,sz+H_/2+3.5),(sx+0.2,sy+0.7,sz+H_/2+6.0)],0.045,pm("cableS",(0.03,0.03,0.035),0.65,bumps=(('wave',900,0.6,'Z'),)))
    MS=pm("screwM",(0.4,0.4,0.42),0.4,bumps=(('noise',300,0.4,None),))
    for dx in (-1,1):
        for dz in (-1,1): cyl((sx+dx*(W_/2-0.09),sy-0.26,sz+dz*(H_/2-0.09)),0.045,0.03,MS,rot=(math.radians(90),0,0),seg=12)
    # blocks on our desk, matte painted wood with chipped edges
    cols=[(0.65,0.08,0.06),(0.08,0.22,0.6),(0.85,0.62,0.04),(0.12,0.45,0.18),(0.8,0.32,0.05)]
    rr9=random.Random(3); k=0
    for (cx_,cy_,sz_) in ((-2.7,1.2,0.95),(-1.6,1.9,0.8),(2.0,1.5,1.05),(3.0,1.0,0.7),(0.4,2.0,0.6),(-0.9,0.6,0.5),(1.0,0.3,0.55),(-3.8,2.4,0.7),(4.0,2.4,0.6)):
        col=cols[k%5]; k+=1
        box("cb%d"%k,(cx_,cy_,sz_/2),(sz_,sz_,sz_),worn("cubeC%d"%k,col,0.62,dark=tuple(c*0.35 for c in col),scale=10,chip=0.4,chipcol=(0.52,0.36,0.18),bumps=(('wave',90,0.4,'X'),('noise',500,0.7,None),('noise',2500,0.5,None))),0.04,rot=(0,0,rr9.uniform(0,3)))
    # drifting dust motes lit by the sign
    for i in range(160):
        sph((rr9.uniform(-5,5),rr9.uniform(-1.5,4.5),rr9.uniform(0.5,7)),(0.012,0.012,0.012),pemit("dust%d"%(i%4),(0.2,0.9,0.3),0.5+0.5*(i%4)),6)
    l=light('AREA',(sx,sy-1.6,sz-0.2),420,(0.25,1.0,0.4),size=6.0); aim(l,(0,0.8,1.0))
    l=light('AREA',(-6,-5,4),90,(0.8,0.85,1.0),size=4.0); aim(l,(0,1.2,1.0))
    l=light('AREA',(-2.5,-4.0,9.0),420,(0.55,1.0,0.7),size=3.0); aim(l,(0,3.0,6.5))
    l=light('AREA',(2.5,-3.0,8.0),260,(0.7,0.85,1.0),size=3.0); aim(l,(0,3.0,6.5))
    cp=lerp((0.3,-12.5,3.4),(0.3,-10.5,3.6),eo(U)); camera(cp,(0.0,3.0,4.2),lens=30,fstop=7.0)
def clear_shadows2():
    for m in bpy.data.materials:
        if not m.use_nodes or not any(m.name.startswith(n) for n in ("tubeG","glassT")): continue
        nt=m.node_tree; out=nt.nodes.get("Material Output"); src=out.inputs["Surface"].links[0].from_socket
        lp=nt.nodes.new("ShaderNodeLightPath"); tr=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"],mx.inputs[0]); nt.links.new(src,mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs["Surface"])
finish(); clear_shadows2()
_d=bpy.data.objects.get('dome')
if _d and not _d.hide_render: _d.visible_transmission=True
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 35,fstop=8)
S.camera.data.clip_start=0.01
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=float(os.environ.get('AT','0.08'))
if os.environ.get('LITE','1')!='0':
    S.cycles.max_bounces=8; S.cycles.transmission_bounces=8; S.cycles.glossy_bounces=3; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
if OUT.lower().endswith((".jpg",".jpeg")): S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
