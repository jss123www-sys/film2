# (handshakes, line B, 20.12.2026; helpers reused from exitsign)  Self-glowing exit sign ("שלט בלי חשמל. איך?"), line B, 20.12.2026. Remake of builditups "How an exit sign works without power".
# Units: 1 = 10 cm, desk top z=0. Set: channel desk + light-blue plaster wall, white/clear glass tube on a black base, red desk lamp,
# yellow gas cylinder, macro of atoms/electrons/phosphor grains, a plastic panel with dozens of tubes, a dark room with the green sign.
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, Euler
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
    lathe_m("funnel",[(0.0,0.05),(0.5,0.42),(1.2,0.8),(1.3,0.82),(1.25,0.82),(1.15,0.78),(0.45,0.38),(-0.02,0.0)],F,loc=(0.04*math.sin(U_*9),0,fz),seg=48)
    cyl((0,0,fz-0.35),0.05,0.5,F,seg=16)
    # falling grains (several streams) that splash against the inner wall and stay stuck
    DM=mat("tubeB3",(0.88,0.80,0.52),0.8)
    for k in range(260):
        f=(U_*2.0+k/260)%1.0; z=4.0-f*3.5
        a_=k*2.4; rr_=0.015+0.09*f*((k%5)/4)
        sph((rr_*math.sin(a_),rr_*math.cos(a_),z),(0.011,0.011,0.011),DM,6)
    powder_grains((0.0,0.0,0.45),160,0.55,seed=2,size=0.035,zr=(0.0,0.08))
    spoon((2.2,-0.8,0.0),rz=0.6,fill=0.8)
    camera(*cam)

# ======================= handshakes =======================
PC={}
_cam0=camera
_VARS=[(0,1.0,0.0),(26,0.82,0.15),(-24,1.12,0.25),(12,0.62,-0.05),(-38,0.9,0.35),(40,1.2,0.4)]
def camera(loc,tgt,lens=35,fstop=4.0,focus=None):
    """multi-angle coverage: VAR picks an orbit/dolly variant around the target (new shot every ~3.5 s, same action)"""
    k=int(os.environ.get("VAR","0"))
    if k>0:
        yaw,ds,dz=_VARS[k%len(_VARS)]; L=Vector(loc); T=Vector(tgt); v=L-T
        v=Matrix.Rotation(math.radians(yaw),3,'Z')@v; v*=ds; v.z+=dz*v.length*0.35
        loc=T+v
    return _cam0(loc,tgt,lens,fstop,focus)
def PM(col,name="pw"):
    k=(name,col)
    if k not in PC: PC[k]=pm("%s%d"%(name,len(PC)),tuple(c*0.9 for c in col),0.88,bumps=(('noise',700,0.35,None),('noise',3000,0.3,None)))
    return PC[k]
def tape_roll(*a,**k): pass
def screwdriver(*a,**k): pass
def pawn(loc,col,s=1.0,name="pawn",rz=0.0):
    M=PM(col)
    prof=[(0,0.0),(0,0.32*s),(0.07*s,0.34*s),(0.17*s,0.26*s),(0.5*s,0.15*s),(0.6*s,0.22*s),(0.66*s,0.15*s),(0.74*s,0.13*s)]
    lathe_m(name,prof,M,loc=loc,rot=(0,0,rz),seg=28)
    sph((loc[0],loc[1],loc[2]+0.95*s),(0.21*s,0.21*s,0.21*s),M,20)
_ENVM=[None]
def env_paper():
    """envelope paper with the name and stamp INK-PRINTED in the texture (env_tex.png), matte with fibre bump"""
    if _ENVM[0] is None:
        m=pm("envTex",(0.9,0.86,0.72),0.92,bumps=(('noise',900,0.35,None),('noise',120,0.15,None))); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
        im=nt.nodes.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"env_tex.png")); im.image.colorspace_settings.name="sRGB"
        uv=nt.nodes.new("ShaderNodeUVMap"); nt.links.new(uv.outputs["UV"],im.inputs["Vector"]); nt.links.new(im.outputs["Color"],b.inputs["Base Color"])
        _ENVM[0]=m
    return _ENVM[0]
def envelope(loc,rz=0.0,s=1.0,name="env",stamp=True,namebar=False,tilt=0.0):
    E=PM((0.93,0.9,0.78),"envP")
    stamp=False
    # decal plane with the ink-printed texture, lying 0.2 mm above the paper top, same transform as the body
    R_=Euler((tilt,0,rz)).to_matrix(); hz=0.0155*s+0.0004*s
    q=[R_@Vector((sx_*0.45*s,sy_*0.31*s,hz)) for sx_,sy_ in ((-1,-1),(1,-1),(1,1),(-1,1))]
    me=bpy.data.meshes.new(name+"dec"); me.from_pydata([(loc[0]+v.x,loc[1]+v.y,loc[2]+v.z) for v in q],[],[(0,1,2,3)])
    uvl=me.uv_layers.new(name="UVMap")
    for li,uvp in zip(me.polygons[0].loop_indices,((0,0),(1,0),(1,1),(0,1))): uvl.data[li].uv=uvp
    dob=bpy.data.objects.new(name+"dec",me); S.collection.objects.link(dob); dob.data.materials.append(env_paper())
    box(name,loc,(0.9*s,0.62*s,0.03*s),E,0.004,rot=(tilt,0,rz))
    if stamp: box(name+"s",(loc[0]+0.3*s*math.cos(rz),loc[1]+0.3*s*math.sin(rz),loc[2]+0.035*s),(0.14*s,0.17*s,0.01*s),PM((0.7,0.1,0.08),"stampR"),0.0,rot=(0,0,rz))
def usmap(cx=0,cy=0,sc=1.0,z=0.0):
    pts=[(-4.0,1.2),(-3.9,2.0),(-3.2,2.3),(-1.5,2.4),(0,2.2),(1.5,2.3),(2.2,2.0),(3.0,2.3),(3.6,1.5),(3.9,0.4),(3.2,-0.6),(3.0,-1.6),(2.6,-2.2),(2.2,-1.4),(1.6,-0.9),(0.8,-1.2),(0.2,-2.0),(-0.4,-1.6),(-1.2,-1.9),(-2.0,-1.5),(-3.0,-1.4),(-3.6,-0.4),(-3.9,0.4)]
    bm=bmesh.new(); vs=[bm.verts.new((cx+x*sc,cy+y*sc,z)) for x,y in pts]; bm.faces.new(vs)
    r=bmesh.ops.extrude_face_region(bm,geom=list(bm.faces)); vv=[e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]
    bmesh.ops.translate(bm,vec=(0,0,0.06),verts=vv); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new("usm"); bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new("usm",me); S.collection.objects.link(ob)
    ob.data.materials.append(worn("usmapM",(0.62,0.66,0.45),0.9,dark=(0.36,0.4,0.24),scale=9,bumps=(('noise',200,0.5,None),('noise',1500,0.6,None))))
    return ob
def clipboard(loc,rz=0.0):
    box("cbd",loc,(0.45,0.05,0.62),PM((0.45,0.3,0.15),"cbdW"),0.02,rot=(0,0,rz))
    box("cbp",(loc[0],loc[1]-0.03,loc[2]),(0.36,0.01,0.5),PM((0.92,0.9,0.82),"cbpP"),0.0,rot=(0,0,rz))
    box("cbc",(loc[0],loc[1]-0.03,loc[2]+0.28),(0.16,0.03,0.07),pm("cbcM",(0.5,0.5,0.52),0.4),0.0,rot=(0,0,rz))
def star_pawn(loc,s=1.2):
    G=pm("goldM",(0.95,0.68,0.12),0.35,bumps=(('noise',300,0.3,None),)) if False else PM((0.95,0.72,0.12),"gold")
    pawn(loc,(0.95,0.72,0.12),s,"sp")
    E=pemit("starE",(1.0,0.78,0.15),2.2); n=10; pts=[]
    for i in range(n):
        r=0.34*s if i%2==0 else 0.14*s; a=math.pi/2+i*math.pi/5; pts.append((r*math.cos(a),r*math.sin(a)))
    bm=bmesh.new(); vs=[bm.verts.new((loc[0]+x,loc[1],loc[2]+1.65*s+y)) for x,y in pts]; bm.faces.new(vs)
    r=bmesh.ops.extrude_face_region(bm,geom=list(bm.faces)); vv=[e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]
    bmesh.ops.translate(bm,vec=(0,0.05,0),verts=vv); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new("star"); bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new("star",me); S.collection.objects.link(ob); ob.data.materials.append(E)
    l=light('POINT',(loc[0],loc[1]-0.5,loc[2]+1.8*s),60,(1.0,0.8,0.3)) if True else None
def hset(wide=True):
    desk(w=40,dd=26); setdress(); sunblinds(1.0); lights(0.6,cx=0,cy=0); rimstrips(0.8); dim(0.85)
HC=[(0.7,0.09,0.07),(0.07,0.25,0.6),(0.85,0.5,0.04),(0.08,0.42,0.16),(0.42,0.12,0.5),(0.8,0.28,0.05),(0.05,0.42,0.48)]
def chain_row(n,x0,x1,y,tgt_phase,hero_col=None):
    for i in range(n):
        x=lerp(x0,x1,i/max(1,n-1)); pawn((x,y+0.3*math.sin(i*1.7),0.06),HC[i%7],1.0,"c%d"%i,rz=i)
_REAL={"n":0}
def real_person(loc,s,rz,name):
    """approved realistic human (man/woman from humans/): idle or relaxed poses from mocap, scaled to the scene's pawn height"""
    sys_path=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","humans")
    if sys_path not in sys.path: sys.path.insert(0,sys_path)
    import hload
    k=_REAL["n"]; _REAL["n"]+=1
    ch=("man","woman")[k%2]; clip,fr=(("82_08",30),("40_10",60),("79_69",90),("82_08",60))[k%4]
    lib=os.environ.get("HLIB","/home/user/film2-out")
    rig=hload.load_character(ch,lib=lib,location=loc,yaw=0.0,scale=0.8*s,suffix="%s_%d"%(ch,k))
    import hmotion  # pose is computed in world space: facing = yaw arg (0 -> faces -Y like pawns), rig rotation is ignored
    hmotion.apply_bvh(rig,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","humans","mocap",clip+".bvh"),frame_start=1,src_start=fr,src_end=fr,in_place=True,yaw=math.degrees(rz))
    return (loc[0],loc[1],loc[2]+1.1*s)
def person(loc,col,s=1.0,name="pp",rz=0.0,arm=0.0,skin=(0.78,0.56,0.42),hair=(0.1,0.07,0.05),pants=(0.12,0.14,0.22),shades=False,arm2=0.0):
    if os.environ.get("REAL","1")=="1" and s>=0.9 and not name.startswith(("bg","d","sp")) and _REAL["n"]<int(os.environ.get("REALMAX","5")):
        return real_person(loc,s,rz,name)
    x,y,z=loc; c,sn=math.cos(rz),math.sin(rz)
    def at(dx,dy,dz): return (x+(dx*c-dy*sn)*s, y+(dx*sn+dy*c)*s, z+dz*s)
    PT=PM(pants,"pnt"); TM=PM(col,"tor"); SK=PM(skin,"skn"); HR=PM(hair,"hr"); SH=PM((0.05,0.05,0.06),"shoe")
    for sx in (-1,1):
        cyl(at(sx*0.09,0,0.27),0.065*s,0.54*s,PT,seg=12); box(name+"sh",at(sx*0.09,-0.04,0.03),(0.12*s,0.22*s,0.07*s),SH,0.02,rot=(0,0,rz))
    lathe_m(name,[(0.0,0.0),(0.0,0.17*s),(0.1*s,0.2*s),(0.5*s,0.19*s),(0.62*s,0.14*s),(0.68*s,0.06*s)],TM,loc=at(0,0,0.5),rot=(0,0,rz),seg=20)
    cyl(at(0,0,1.2),0.05*s,0.12*s,SK,seg=10); sph(at(0,0,1.3),(0.14*s,0.14*s,0.15*s),SK,16)
    sph(at(0,0.03,1.37),(0.15*s,0.15*s,0.1*s),HR,12)
    if shades: box(name+"gl",at(0,-0.13,1.32),(0.26*s,0.03*s,0.06*s),pm("shd",(0.01,0.01,0.012),0.15),0.01,rot=(0,0,rz))
    hand=None
    for sx,k in ((-1,arm2),(1,arm)):
        sh=at(sx*0.2,0,1.08); hg=at(sx*0.27,0.0,0.62); rc=at(sx*0.32,-0.34,1.0)
        hd=tuple(hg[i]*(1-k)+rc[i]*k for i in range(3)); mid=tuple((sh[i]+hd[i])/2 for i in range(3))
        tube(name+"a",[sh,mid,hd],0.045*s,TM); sph(hd,(0.05*s,0.05*s,0.05*s),SK,10)
        if sx==1: hand=hd
    return hand
def pawn(loc,col,s=1.0,name="pawn",rz=0.0): return person(loc,col,s*0.95,name,rz)
def diag(n,x0,y0,x1,y1,s=1.1,cols=None,rz0=0.0,sw=0.45,arm=0.0):
    out=[]; P=[]
    for i in range(n):
        f=i/max(1,n-1); P.append((wv(x0,x1,f)+sw*math.sin(i*1.9),wv(y0,y1,f)))
    for i in range(n):
        x,y=P[i]; j=i+1 if i<n-1 else i-1; dx,dy=P[j][0]-x,P[j][1]-y
        rz=math.atan2(dx,-dy)+(0.0 if i<n-1 else math.pi)   # face the next person in the chain (last one turns back to the previous)
        if os.environ.get("FACEOLD"): rz=rz0
        h=person((x,y,0.0),(cols or HC)[i%len(cols or HC)],s*0.95,"c%d"%i,rz=rz,arm=arm); out.append((x,y,h))
    return out
def world(col,es):
    nt=S.world.node_tree; nt.nodes["Background"].inputs[0].default_value=(*col,1); nt.nodes["Background"].inputs[1].default_value=es
def nodesk():
    for o in list(bpy.data.objects): o.hide_render=True; o.hide_viewport=True
def ground(w=80,d=80,y=0.0,col=(0.1,0.1,0.11),rough=0.9,z=-0.05,name="gr",bump=0.4,sc=300):
    box(name,(0,y,z),(w,d,0.1),pm(name+"M",col,rough,bumps=(('noise',sc,bump,None),('noise',sc*5,bump,None))),0.0)
def prism(loc,w,d,h,m,name="rf"):
    bm=bmesh.new(); x,y,z=loc
    v=[bm.verts.new(p) for p in [(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z),(x,y-d/2,z+h),(x,y+d/2,z+h)]]
    for f in [(0,1,4),(2,3,5),(1,2,5,4),(3,0,4,5),(0,3,2,1)]: bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new(name,me); S.collection.objects.link(ob); ob.data.materials.append(m)
def house(x,y,w,d,h,col,roof=(0.3,0.12,0.1),trim=(0.92,0.9,0.85)):
    WL=pm("hsW%d"%int(x*7),col,0.85,bumps=(('wave',90,0.4,'Z'),('noise',500,0.4,None))); TR=PM(trim,"trim"); GL=emat("hsWin",(1.0,0.82,0.5),0.9)
    box("hs",(x,y,h/2),(w,d,h),WL,0.03); prism((x,y,h),w*1.1,d*1.1,h*0.42,pm("hsR%d"%int(x*5),roof,0.9,bumps=(('noise',300,0.6,None),('wave',50,0.4,'X'))))
    box("chim",(x+w*0.28,y+d*0.2,h*1.3),(0.35,0.35,h*0.5),PM((0.5,0.2,0.15),"brk"),0.0)
    fy=y-d/2-0.01
    for i in (-1,1):
        box("wf",(x+i*w*0.27,fy,h*0.62),(w*0.2,0.05,h*0.34),TR,0.01); box("wg",(x+i*w*0.27,fy-0.02,h*0.62),(w*0.16,0.03,h*0.29),GL,0.0)
        box("wc",(x+i*w*0.27,fy-0.03,h*0.62),(0.03,0.02,h*0.29),TR,0.0); box("wc2",(x+i*w*0.27,fy-0.03,h*0.62),(w*0.16,0.02,0.03),TR,0.0)
        box("wl",(x+i*w*0.27,fy-0.05,h*0.62-h*0.18),(w*0.23,0.08,0.04),TR,0.0)
    box("hd",(x,fy-0.01,h*0.24),(w*0.17,0.06,h*0.46),pm("hsDr",(0.28,0.12,0.07),0.7,bumps=(('wave',200,0.4,'Z'),)),0.01)
    box("hdf",(x,fy,h*0.25),(w*0.21,0.05,h*0.5),TR,0.01)
    for k in range(3): box("st",(x,fy-0.25-k*0.18,0.05+(2-k)*0.06),(w*0.3,0.3,0.12),PM((0.6,0.58,0.55),"stoneS"),0.0)
    cyl((x-w*0.14,fy-0.55,h*0.3),0.04,h*0.6,TR,seg=8); cyl((x+w*0.14,fy-0.55,h*0.3),0.04,h*0.6,TR,seg=8)
    box("prf",(x,fy-0.5,h*0.6),(w*0.38,0.7,0.05),PM(roof,"prfM"),0.0)
    for i in range(-5,6): box("pk",(x+i*w*0.095,fy-1.4,0.22),(0.07,0.04,0.45),TR,0.0)
    BU=pm("bush",(0.08,0.3,0.08),0.95,bumps=(('noise',60,0.8,None),('noise',500,0.5,None)))
    for i in (-1,1): sph((x+i*w*0.38,fy-0.5,0.3),(0.38,0.34,0.3),BU,10)
def tree(x,y,s=1.0):
    cyl((x,y,0.55*s),0.1*s,1.1*s,pm("trk",(0.25,0.15,0.08),0.9,bumps=(('noise',200,0.8,None),)),seg=10)
    for dx,dy,dz,r in ((0,0,1.5,0.7),(0.35,0.1,1.25,0.5),(-0.35,-0.1,1.3,0.55),(0.1,0.25,1.85,0.45),(-0.15,-0.2,1.75,0.45)):
        sph((x+dx*s,y+dy*s,dz*s),(r*s,r*s,r*s*0.9),pm("lv%d"%int(dz*10),(0.10,0.36,0.10),0.9,bumps=(('noise',50,0.9,None),('noise',500,0.6,None))),12)
def car(x,y,col,s=1.0):
    B=PM(col,"carB"); GL=pm("carG",(0.08,0.12,0.18),0.1); K=pm("tire",(0.03,0.03,0.035),0.8)
    box("cb",(x,y,0.42*s),(2.7*s,1.15*s,0.4*s),B,0.1); box("cc",(x-0.1*s,y,0.82*s),(1.4*s,1.0*s,0.38*s),GL,0.12)
    box("cc2",(x-0.1*s,y,0.82*s+0.2*s),(1.3*s,0.95*s,0.04*s),B,0.03)
    for dx in (-0.85,0.85):
        for dy in (-0.55,0.55): cyl((x+dx*s,y+dy*s,0.24*s),0.24*s,0.18*s,K,rot=(math.radians(90),0,0),seg=16)
    for dy in (-0.3,0.3): sph((x+1.36*s,y+dy*s,0.5*s),(0.06*s,0.1*s,0.06*s),emat("hl",(1.0,0.95,0.8),4.0),8)
def lamppost(x,y,h=3.2):
    cyl((x,y,h/2),0.05,h,pm("lpP",(0.1,0.12,0.12),0.5),seg=8); sph((x,y,h+0.1),(0.22,0.22,0.22),emat("lpG",(1.0,0.85,0.55),5.0),12)
def hydrant(x,y):
    R=worn("hyd",(0.62,0.07,0.05),0.55,chip=0.5,chipcol=(0.35,0.3,0.28),scale=30); cyl((x,y,0.3),0.14,0.6,R,seg=12); sph((x,y,0.62),(0.15,0.15,0.1),R,10); cyl((x,y,0.38),0.07,0.4,R,rot=(0,math.radians(90),0),seg=8)
def clouds(seed=1):
    rr=random.Random(seed); C=emat("cld",(1.0,1.0,1.0),1.1)
    for i in range(7):
        cx=rr.uniform(-18,18); cz=rr.uniform(9,16)
        for k in range(5): sph((cx+k*1.4-3,40,cz+rr.uniform(-0.5,0.5)),(2.4,1.2,1.0),C,10)

def house2(x,y,w,d,h,col,roof=(0.16,0.15,0.15),trim=(0.88,0.86,0.80),seed=1,door=(0.10,0.22,0.18)):
    """front-gable American suburban house: real clapboard courses, shingled roof with fascia+gutter, 6-over-6 windows with shutters and curtains, porch with steps, railing, door lights, house number, doormat"""
    rr=random.Random(seed); fy=y-d/2
    WL=pm("hs2W%d"%seed,col,0.88,bumps=(('noise',400,0.3,None),('noise',60,0.25,None)))
    TR=pm("hs2T%d"%seed,trim,0.8,bumps=(('noise',300,0.25,None),))
    SH=pm("hs2S%d"%seed,tuple(c*0.55 for c in col),0.85,bumps=(('wave',260,0.5,'Z'),))
    FD=pm("hs2F",(0.50,0.49,0.47),0.95,bumps=(('voro',22,0.8,None),('noise',300,0.5,None)))
    GLs=pm("hs2G",(0.05,0.07,0.1),0.06,coat=0.6)
    box("hs2",(x,y,h/2),(w,d,h),WL,0.0)
    box("fnd",(x,y,0.12),(w+0.1,d+0.1,0.26),FD,0.0)
    n=int(h/0.155)
    for i in range(1,n): box("cl",(x,fy-0.018,0.26+i*0.155),(w+0.04,0.045,0.03),SH,0.0)          # shadow line under every board = clapboard courses
    for sx in (-1,1): box("cnr",(x+sx*(w/2+0.02),fy,h/2),(0.1,0.1,h),TR,0.0)
    # roof (front gable, ridge along y) with shingle courses
    RM=pm("hs2R%d"%seed,roof,0.95,bumps=(('wave',170,0.9,'Z'),('noise',700,0.7,None),('voro',140,0.4,None)))
    prism((x,y,h),w*1.12,d*1.1,h*0.5,RM)
    for sx in (-1,1): box("fas",(x+sx*w*0.56,y,h+h*0.02),(0.06,d*1.12,0.09),TR,0.0,rot=(0,sx*math.atan2(h*0.5,w*0.56)*-1,0))
    # gable: louvre vent + trim
    box("gvt",(x,fy-0.03,h+h*0.17),(w*0.2,0.04,h*0.2),TR,0.01)
    for k in range(5): box("gvl",(x,fy-0.06,h+h*0.09+k*h*0.035),(w*0.17,0.03,0.025),SH,0.0)
    # chimney (brick)
    BR=pm("brk2",(0.45,0.20,0.15),0.95,bumps=(('voro',60,0.9,None),('noise',300,0.5,None)))
    box("chim",(x+w*0.3,y+d*0.2,h*1.35),(0.42,0.42,h*0.55),BR,0.0); box("chc",(x+w*0.3,y+d*0.2,h*1.63),(0.5,0.5,0.06),FD,0.0)
    # windows
    CUR=pm("hs2cur",(0.8,0.74,0.62),0.95,bumps=(('wave',400,0.6,'X'),))
    for i in (-1,1):
        wx=x+i*w*0.3; wz=h*0.6; ww=w*0.17; wh=h*0.36
        box("wfr",(wx,fy-0.03,wz),(ww+0.16,0.05,wh+0.16),TR,0.01); box("wgl",(wx,fy-0.045,wz),(ww,0.02,wh),GLs,0.0)
        box("win_in",(wx,fy+0.1,wz),(ww,0.01,wh),CUR,0.0)
        for k in range(1,3): box("wmv",(wx-ww/2+k*ww/3,fy-0.06,wz),(0.025,0.03,wh),TR,0.0)
        for k in range(1,6): box("wmh",(wx,fy-0.06,wz-wh/2+k*wh/6),(ww,0.03,0.022),TR,0.0)
        box("wsl",(wx,fy-0.1,wz-wh/2-0.1),(ww+0.28,0.14,0.05),TR,0.0)
        for sx in (-1,1):
            box("shu",(wx+sx*(ww/2+0.2),fy-0.04,wz),(0.16,0.035,wh+0.12),pm("hs2sh",(0.10,0.20,0.17),0.85,bumps=(('wave',500,0.8,'Z'),)),0.0)
    # porch: deck, steps, posts, roof, railing
    WD=pm("hs2wd",(0.55,0.52,0.47),0.92,bumps=(('wave',90,0.6,'Y'),('noise',400,0.6,None)))
    pw=w*0.38
    box("pdk",(x,fy-0.55,0.3),(pw,1.0,0.1),WD,0.0)
    for k in range(3): box("stp",(x,fy-1.2-k*0.25,0.08+(2-k)*0.09),(pw*0.55,0.28,0.18),FD,0.0)
    for sx in (-1,1):
        box("ppo",(x+sx*pw*0.47,fy-0.95,1.15),(0.09,0.09,1.7),TR,0.0)
        for k in range(8): box("bal",(x+sx*pw*0.47-sx*(k+1)*pw*0.088*0.9*(1 if sx>0 else 1),fy-1.0,0.65),(0.03,0.03,0.55),TR,0.0) if False else None
    box("prf2",(x,fy-0.6,h*0.62+0.12),(pw+0.3,1.3,0.06),pm("hs2pr",roof,0.95,bumps=(('wave',170,0.7,'Z'),)),0.0,rot=(math.radians(-8),0,0))
    for sx in (-1,1):
        for k in range(1,6): box("bal",(x+sx*pw*0.47*(1-k*0.0),fy-1.0+(k-3)*0.0,0.6),(0.03,0.03,0.5),TR,0.0) if False else None
    for k in range(7):
        bx=x-pw*0.47+k*(pw*0.94)/6
        if abs(bx-x)>pw*0.26: box("bal",(bx,fy-1.02,0.66),(0.035,0.035,0.5),TR,0.0)
    box("rail",(x-pw*0.37,fy-1.02,0.93),(pw*0.24,0.06,0.05),TR,0.0); box("rail",(x+pw*0.37,fy-1.02,0.93),(pw*0.24,0.06,0.05),TR,0.0)
    # front door with lights, frame, number, doormat, porch lamp
    DR=pm("hs2dr%d"%seed,door,0.55,coat=0.2,bumps=(('wave',300,0.4,'Z'),('noise',500,0.3,None)))
    box("dfr",(x,fy-0.02,0.35+h*0.2),(w*0.16,0.06,h*0.42),TR,0.01); box("dr",(x,fy-0.05,0.35+h*0.2),(w*0.12,0.04,h*0.38),DR,0.01)
    for k in range(3): box("dlt",(x,fy-0.075,0.35+h*0.33+k*0.17),(w*0.07,0.02,0.12),GLs,0.0)
    box("dkn",(x+w*0.04,fy-0.085,0.35+h*0.2),(0.04,0.04,0.04),worn("brass",(0.55,0.42,0.18),0.35,metal=0.9),0.0)
    box("mat",(x,fy-0.45,0.355),(w*0.14,0.2,0.02),pm("mat",(0.25,0.16,0.09),1.0,bumps=(('noise',900,0.9,None),)),0.0)
    box("lamp",(x+w*0.12,fy-0.05,0.35+h*0.33),(0.07,0.07,0.16),emat("plamp",(1.0,0.8,0.45),1.3),0.0)
    # garage-less side: porch is main; shrubs along foundation (lumpy, noise-displaced look)
    BU=pm("bush2",(0.07,0.24,0.07),0.95,bumps=(('noise',45,0.9,None),('noise',400,0.7,None)))
    for i in range(-3,4):
        if abs(i)<=1: continue
        r=rr.uniform(0.2,0.34)
        for k in range(3): sph((x+i*w*0.14+rr.uniform(-0.1,0.1),fy-0.35+rr.uniform(-0.1,0.1),0.18+k*0.07),(r,r*0.9,r*0.8),BU,8)
    MU=pm("mulch",(0.16,0.09,0.05),1.0,bumps=(('noise',700,1.0,None),))
    box("mul",(x,fy-0.35,0.03),(w*1.0,0.7,0.05),MU,0.0)
def tree2(x,y,s=1.0,seed=1,col=(0.09,0.30,0.08)):
    rr=random.Random(seed)
    cyl((x,y,0.9*s),0.14*s,1.8*s,pm("trk2",(0.20,0.14,0.09),0.97,bumps=(('noise',90,0.9,None),('wave',140,0.8,'Z'),('noise',500,0.6,None))),seg=10)
    LM=pm("lv2_%d"%seed,col,0.92,bumps=(('noise',35,1.0,None),('noise',260,0.9,None),('voro',120,0.5,None)))
    for i in range(16):
        a=rr.uniform(0,6.28); r_=rr.uniform(0.0,0.85)*s; zz=rr.uniform(1.7,3.1)*s; q=rr.uniform(0.38,0.62)*s
        sph((x+math.cos(a)*r_,y+math.sin(a)*r_*0.8,zz),(q,q,q*0.85),LM,8)
def mailbox2(x,y,rz=0.0):
    """US curbside mailbox: wooden post, black rounded-top steel box, red flag"""
    K=pm("mbpost",(0.30,0.22,0.14),0.95,bumps=(('wave',120,0.7,'Z'),('noise',400,0.6,None)))
    MB=worn("mbx2",(0.045,0.045,0.05),0.4,metal=0.5)
    box("mbp",(x,y,0.65),(0.12,0.12,1.3),K,0.01); box("mbarm",(x,y-0.3,1.25),(0.1,0.7,0.07),K,0.0)
    box("mbb",(x,y-0.45,1.52),(0.42,0.85,0.34),MB,0.02)
    cyl((x,y-0.45,1.69),0.21,0.85,MB,rot=(math.radians(90),0,0),seg=24)
    box("mbd",(x,y-0.88,1.55),(0.36,0.02,0.34),worn("mbd2",(0.03,0.03,0.035),0.35,metal=0.6),0.0)
    box("mbfl",(x+0.23,y-0.55,1.62),(0.03,0.04,0.34),PM((0.8,0.09,0.06),"flag"),0.0); box("mbfl2",(x+0.23,y-0.66,1.78),(0.03,0.2,0.1),PM((0.8,0.09,0.06),"flag"),0.0)

def grass_patch(cx,cy,w,d,count=60000,L=0.09,seed=1):
    """real hair-particle grass blades (Cycles strands) over a lawn patch"""
    GM=pm("grassB",(0.10,0.33,0.06),0.85,bumps=(('noise',600,0.3,None),))
    me=bpy.data.meshes.new("gb"); me.from_pydata([(cx-w/2,cy-d/2,0.06),(cx+w/2,cy-d/2,0.06),(cx+w/2,cy+d/2,0.06),(cx-w/2,cy+d/2,0.06)],[],[(0,1,2,3)])
    o=bpy.data.objects.new("grassbase",me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(GM)
    ps=o.modifiers.new("g","PARTICLE_SYSTEM"); st=ps.particle_system.settings
    st.type="HAIR"; st.count=count; st.hair_length=L; st.use_advanced_hair=False; ps.particle_system.seed=seed;
    st.render_type='PATH'; st.display_step=1; st.render_step=1; st.child_type='NONE'
    st.use_modifier_stack=False; st.material=1
    try: st.hair_step=2
    except Exception: pass
    st.normal_factor=L/4; st.brownian_factor=0.0; st.use_clump_noise=False
    return o
def street_set():
    world((0.45,0.68,1.0),2.6)
    ground(90,6,0.0,(0.10,0.10,0.11),0.9,name="road"); ground(90,1.9,3.5,(0.62,0.60,0.56),0.9,name="walk",z=0.02,sc=120,bump=0.7)
    for xj in range(-30,30,2): box("jt",(xj*0.8,3.5,0.075),(0.025,1.9,0.01),PM((0.25,0.25,0.24),"jtM"),0.0)
    box("curb",(0,2.5,0.04),(90,0.18,0.12),PM((0.7,0.68,0.64),"curbM"),0.0)
    ground(90,6,7.0,(0.13,0.30,0.08),0.95,name="lawn",z=0.03,sc=60,bump=0.9); grass_patch(1.5,5.6,16,3.2,count=int(os.environ.get("GRASSN","120000")),L=0.11)
    for x in range(-40,40,3): box("rl",(x,-0.2,0.012),(1.3,0.12,0.01),pm("rlM",(0.9,0.85,0.4),0.8),0.0)
    for k in range(7): box("cw",(-6.5+k*0.5,0.9,0.012),(0.28,3.2,0.01),PM((0.9,0.9,0.88),"cwM"),0.0)
    rr=random.Random(4); cols=[(0.85,0.75,0.6),(0.62,0.35,0.3),(0.5,0.62,0.74),(0.9,0.88,0.8),(0.45,0.6,0.5)]
    for i,x in enumerate(range(-11,13,6)): house2(x+rr.uniform(-0.3,0.3),10.5,4.2,3.4,3.0+rr.random()*0.6,cols[i%5],roof=[(0.17,0.15,0.14),(0.14,0.16,0.19),(0.2,0.16,0.12)][i%3],seed=i+1)
    for j,x in enumerate((-12,-7,8.5,12.5)): tree2(x,8.2,1.6,seed=j+3)
    car(4.5,1.3,(0.7,0.08,0.08)); car(-5.5,-1.2,(0.15,0.3,0.55),1.0)
    lamppost(3.5,3.3); lamppost(-8,3.3); hydrant(2.0,3.1)
    for hx,hz,hs in ((-30,60,14),(10,70,18),(35,60,12)): sph((hx,hz,-2),(hs*2,hs,hs*0.6),pm("hill%d"%hx,(0.25,0.4,0.25),0.95),12)
    clouds(2)
    S2=light('SUN',(0,0,10),8.0,(1.0,0.95,0.85)); S2.rotation_euler=(math.radians(50),0,math.radians(-30))
def mailbox(x,y):
    MB=PM((0.1,0.22,0.62),"mbx"); K=pm("mbp",(0.28,0.28,0.3),0.6)
    cyl((x,y,0.55),0.07,1.1,K,seg=10); box("mbb",(x,y,1.35),(0.8,1.3,0.62),MB,0.06); cyl((x,y,1.66),0.4,1.3,MB,rot=(math.radians(90),0,math.radians(90)),seg=24)
    box("mbd",(x,y-0.66,1.4),(0.62,0.03,0.58),pm("mbdm",(0.07,0.17,0.5),0.7),0.0); box("mbfl",(x+0.43,y,1.6),(0.05,0.05,0.5),PM((0.8,0.1,0.08),"flag"),0.0); box("mbfl2",(x+0.43,y-0.12,1.85),(0.05,0.3,0.14),PM((0.8,0.1,0.08),"flag"),0.0)
def redx(loc,k=1.0):
    R=pemit("xred",(1.0,0.08,0.06),2.2)
    for s_ in (1,-1): box("xb",loc,(1.3*k,0.06,0.2*k),R,0.03,rot=(0,s_*math.radians(45),0))
def squig(x0,y,z,n,sc,m,name="sq"):
    pts=[(x0+i*0.065*sc,y+0.05*math.sin(i*0.9)*sc,z+0.16*sc*abs(math.sin(i*0.55))*(1 if i%5 else 0.4)+0.04*math.sin(i*2.3)*sc) for i in range(n)]
    tube(name,pts,0.016*sc,m)

def winmat(name,col_on,col_off,es,sc=(1,1,1)):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs[3].default_value=(1.0,1.0,0.8)
    br=nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Color1"].default_value=(*col_on,1); br.inputs["Color2"].default_value=(*col_off,1); br.inputs["Mortar"].default_value=(0.02,0.025,0.04,1)
    br.inputs["Scale"].default_value=2.2; br.inputs["Mortar Size"].default_value=0.28; br.inputs["Brick Width"].default_value=1.4; br.inputs["Row Height"].default_value=1.8
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value=es
    bd=nt.nodes.new("ShaderNodeBsdfDiffuse"); bd.inputs[0].default_value=(0.04,0.045,0.07,1)
    mx=nt.nodes.new("ShaderNodeMixShader"); o=nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tc.outputs["Object"],mp.inputs[0]); nt.links.new(mp.outputs[0],br.inputs[0]); nt.links.new(br.outputs[0],e.inputs[0])
    nt.links.new(br.outputs[1],mx.inputs[0]); nt.links.new(bd.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); return m
US=[(-124.7,48.4),(-124.1,46.2),(-124.4,43.0),(-124.2,40.4),(-123.8,39.0),(-122.5,37.5),(-121.9,36.6),(-120.6,34.6),(-118.5,34.0),(-117.1,32.5),(-114.7,32.7),(-111.0,31.3),(-108.2,31.3),(-106.5,31.8),(-104.5,29.6),(-103.1,29.0),(-101.4,29.8),(-99.5,27.5),(-97.2,25.9),(-97.4,27.8),(-95.0,29.2),(-93.8,29.7),(-91.0,29.2),(-89.4,29.0),(-89.4,30.2),(-88.0,30.3),(-86.5,30.4),(-85.0,29.7),(-83.0,29.0),(-82.7,27.8),(-81.8,26.1),(-80.4,25.2),(-80.1,26.8),(-80.6,28.5),(-81.4,30.7),(-80.9,32.0),(-79.0,33.5),(-76.5,34.7),(-75.5,35.3),(-76.0,36.9),(-75.1,38.4),(-74.0,39.8),(-74.0,40.6),(-72.0,41.0),(-70.0,41.7),(-70.6,42.6),(-69.0,44.0),(-67.0,44.8),(-67.8,47.1),(-69.2,47.4),(-70.4,45.7),(-71.5,45.0),(-74.7,45.0),(-76.5,44.0),(-79.0,43.3),(-83.0,42.0),(-82.5,43.6),(-82.5,45.3),(-84.5,46.5),(-88.0,48.0),(-89.5,48.0),(-94.6,48.7),(-95.2,49.0),(-123.0,49.0),(-122.8,48.2)]
def usmap2(cx,cy,sc,z=0.0):
    k=0.17*sc; pr=lambda lo,la:(cx+(lo+96)*0.79*k,cy+(la-38)*k)
    box("sea",(cx,cy,z+0.01),(9.6*sc,6.0*sc,0.04),pm("seaM",(0.15,0.35,0.55),0.85,bumps=(('noise',200,0.3,None),)),0.02)
    bm=bmesh.new(); vs=[bm.verts.new((*pr(lo,la),z+0.03)) for lo,la in US]; bm.faces.new(vs)
    r=bmesh.ops.extrude_face_region(bm,geom=list(bm.faces)); vv=[e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]
    bmesh.ops.translate(bm,vec=(0,0,0.07),verts=vv); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new("us2"); bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new("us2",me); S.collection.objects.link(ob)
    ob.data.materials.append(pm("us2M",(0.78,0.7,0.45),0.9,bumps=(('noise',150,0.5,None),('noise',1200,0.5,None)))); return pr

def tex_plane(name,cx,cy,cz,w,h,png,rough=0.9,facing=-1):
    """flat decal/poster with an image texture (printed on the surface), plane facing -Y (facing=-1) in the XZ plane at y=cy"""
    m=pm(name+"M",(1,1,1),rough,bumps=(('noise',500,0.25,None),)); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    im=nt.nodes.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),png))
    uv=nt.nodes.new("ShaderNodeUVMap"); nt.links.new(uv.outputs["UV"],im.inputs["Vector"]); nt.links.new(im.outputs["Color"],b.inputs["Base Color"])
    me=bpy.data.meshes.new(name); me.from_pydata([(cx-w/2,cy,cz-h/2),(cx+w/2,cy,cz-h/2),(cx+w/2,cy,cz+h/2),(cx-w/2,cy,cz+h/2)],[],[(0,1,2,3)] if facing<0 else [(3,2,1,0)])
    uvl=me.uv_layers.new(name="UVMap")
    for li,uvp in zip(me.polygons[0].loop_indices,((0,0),(1,0),(1,1),(0,1)) if facing<0 else ((0,1),(1,1),(1,0),(0,0))): uvl.data[li].uv=uvp
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o); o.data.materials.append(m); return o
def post_set():
    world((0.08,0.06,0.05),0.4)
    ground(40,40,0,(0.35,0.22,0.12),0.5,name="pfl",z=-0.05,sc=60)
    for ix in range(-10,10):
        for iy in range(-4,16):
            if (ix+iy)%2==0: box("tl",(ix*1.0+0.5,iy*1.0,0.001),(1.0,1.0,0.01),pm("tlM",(0.55,0.5,0.4),0.45),0.0)
    WD=worn("pwood",(0.30,0.16,0.08),0.55,dark=(0.14,0.07,0.03),scale=20,bumps=(('wave',80,0.5,'X'),('noise',700,0.4,None)))
    box("pwall",(0,6.5,3.0),(14,0.3,6.0),pm("pwallM",(0.5,0.42,0.3),0.9,bumps=(('noise',200,0.4,None),)),0.0)
    for ix in range(10):
        for iz in range(6):
            box("ph",(-4.5+ix*1.0,6.2,0.9+iz*0.8),(0.9,0.6,0.72),pm("phM",(0.05,0.035,0.03),0.9),0.0)
            box("phf",(-4.5+ix*1.0,5.88,0.9+iz*0.8+0.34),(0.95,0.03,0.05),WD,0.0)
            if (ix*7+iz*3)%5==0: box("phl",(-4.5+ix*1.0,5.9,0.9+iz*0.8-0.15),(0.45,0.04,0.3),PM((0.93,0.9,0.78),"envP"),0.0)
            if (ix*5+iz)%7==1: box("phl2",(-4.5+ix*1.0+0.1,5.88,0.9+iz*0.8-0.18),(0.3,0.03,0.22),PM((0.8,0.78,0.6),"envQ"),0.0)
    box("ctr",(0,1.5,0.5),(7.5,1.2,1.0),WD,0.04); box("ctt",(0,1.5,1.03),(7.9,1.4,0.08),worn("ctop",(0.4,0.22,0.1),0.4,dark=(0.2,0.1,0.05),scale=25),0.02)
    BR=pm("brass",(0.7,0.55,0.2),0.4)
    cyl((0,0.85,0.8),0.03,7.4,BR,rot=(0,math.radians(90),0),seg=8)
    cyl((0,5.0,5.6),0.5,0.1,pm("clkF",(0.9,0.88,0.8),0.6),rot=(math.radians(90),0,0),seg=32)
    box("clkh",(0,4.94,5.75),(0.04,0.03,0.3),pm("clkK",(0.05,0.05,0.05),0.5),0.0); box("clkm",(0.1,4.94,5.6),(0.22,0.03,0.04),pm("clkK",(0.05,0.05,0.05),0.5),0.0)
    SB=pm("sack",(0.5,0.42,0.28),0.95,bumps=(('noise',60,0.9,None),('noise',500,0.6,None)))
    for i,(x,y) in enumerate(((-4.2,3.6),(-3.4,4.1),(4.0,3.4),(4.8,4.0),(-4.8,2.4))): sph((x,y,0.45),(0.55,0.45,0.5),SB,12)
    box("scl",(2.8,1.5,1.2),(0.5,0.4,0.25),pm("scaleM",(0.6,0.6,0.62),0.4),0.02); cyl((2.8,1.5,1.45),0.22,0.06,pm("scaleD",(0.9,0.9,0.9),0.4),seg=16)
    FRW=pm("pwfr",(0.35,0.2,0.1),0.6,bumps=(('wave',90,0.5,'Z'),)); GW=emat("winL",(0.85,0.9,1.0),0.55)
    for x in (-6.0,6.0):
        box("win",(x,6.3,3.4),(1.3,0.05,2.2),GW,0.0); box("wfv",(x,6.27,3.4),(0.07,0.06,2.3),FRW,0.0); box("wfh",(x,6.27,3.4),(1.4,0.06,0.07),FRW,0.0)
        for sx_ in (-1,1): box("wfs",(x+sx_*0.68,6.27,3.4),(0.09,0.07,2.35),FRW,0.0)
        box("wft",(x,6.27,4.55),(1.45,0.07,0.09),FRW,0.0); box("wfb",(x,6.27,2.25),(1.5,0.12,0.09),FRW,0.0)
    tex_plane("flag",0.0,6.3,4.5,1.6,0.85,"flag_tex.png",rough=0.95) if False else None
    tex_plane("flag",5.3,6.3,3.3,1.9,1.0,"flag_tex.png",rough=0.95)
    for x in (-2.0,2.0):   # pendant lamps with warm glass shades
        cyl((x,2.5,5.7),0.015,0.9,pm("cord",(0.05,0.05,0.05),0.5),seg=6); sph((x,2.5,5.15),(0.28,0.28,0.22),emat("pend",(1.0,0.82,0.55),3.0),12)
    for k in range(13): cyl((-3.6+k*0.6,0.85,1.35),0.012,0.35,BR,seg=6)    # teller grille bars on the counter
    box("grl",(0,0.85,1.7),(7.4,0.04,0.04),BR,0.0)
    l=light('AREA',(0,-2,6),700,(1.0,0.85,0.65),size=5.0); aim(l,(0,2.5,0.8))
    l=light('AREA',(0,3.0,5.0),500,(1.0,0.8,0.55),size=5.0); aim(l,(0,5.5,2.5))
def wgrid(x,y,w,h,z0,rr,cols=4,rows=None):
    """real windows: stone lintel+sill+frame, recessed glass (dark reflective or warm lit with curtain), mullions"""
    L=emat("wlit",(1.0,0.74,0.4),0.9); D=pm("wdark",(0.05,0.07,0.1),0.06,coat=0.7); FR=pm("wfrm",(0.62,0.60,0.55),0.85,bumps=(('noise',300,0.4,None),)); CU=pm("wcur",(0.55,0.4,0.28),0.95,bumps=(('wave',500,0.7,'X'),))
    rows=rows or int(h/1.5); cw=w/cols; rh=h/rows
    for r in range(rows):
        for c in range(cols):
            wx=x-w/2+(c+0.5)*cw; wz=z0+(r+0.6)*rh; ww=cw*0.5; wh=rh*0.52; lit=rr.random()<0.5
            box("wf",(wx,y-0.01,wz),(ww+0.22,0.05,wh+0.22),FR,0.0)
            box("wg",(wx,y-0.04,wz),(ww,0.02,wh),L if lit else D,0.0)
            if lit: box("wc",(wx+rr.uniform(-0.1,0.1)*ww,y-0.06,wz+wh*0.12),(ww*0.5,0.01,wh*0.7),CU,0.0)
            box("wm",(wx,y-0.065,wz),(0.045,0.03,wh),FR,0.0); box("wm2",(wx,y-0.065,wz+wh*0.1),(ww,0.03,0.04),FR,0.0)
            box("ws",(wx,y-0.1,wz-wh/2-0.14),(ww+0.4,0.18,0.07),FR,0.0); box("wl",(wx,y-0.06,wz+wh/2+0.14),(ww+0.34,0.1,0.07),FR,0.0)
def plaza():
    world((0.9,0.5,0.3),1.3); ground(120,90,10,(0.5,0.47,0.42),0.85,name="plz",z=-0.05,sc=100)
    for i in range(-20,20): box("sm",(i*2.2,10,0.001),(0.05,80,0.01),pm("seam",(0.32,0.3,0.28),0.9),0.0)
    rr=random.Random(2); BC=[(0.3,0.3,0.36),(0.45,0.36,0.3),(0.25,0.3,0.4),(0.5,0.48,0.44)]
    for i in range(-5,6):
        h=rr.uniform(10,26); w=5.0; yy=34+rr.uniform(-2,3)
        box("bd",(i*5.6,yy,h/2),(w,4.5,h),pm("bdM%d"%(i%4),BC[i%4],0.9,bumps=(('wave',60,0.6,'Z'),('wave',38,0.35,'X'),('noise',300,0.5,None))),0.0); wgrid(i*5.6,yy-2.28,w,h,0.0,rr,4)
        box("bdt",(i*5.6,yy,h+0.2),(w+0.3,4.8,0.4),pm("bdT",(0.2,0.2,0.22),0.8),0.0)
    for i in range(-3,4):
        h=rr.uniform(3,5); box("bl",(i*8+3,19,h/2),(5.5,4,h),pm("blM%d"%(i%3),BC[(i+1)%4],0.9,bumps=(('wave',60,0.6,'Z'),('wave',38,0.35,'X'),('noise',300,0.5,None))),0.0); wgrid(i*8+3,16.98,5.5,h,0.0,rr,4,2)
    BM=pm("fnt",(0.55,0.53,0.5),0.8,bumps=(('noise',100,0.5,None),)); cyl((3.0,7.0,0.18),1.8,0.36,BM,seg=40); cyl((3.0,7.0,0.3),1.55,0.2,pm("wtr",(0.2,0.4,0.55),0.05),seg=40)
    cyl((3.0,7.0,0.9),0.18,1.4,BM,seg=16); cyl((3.0,7.0,1.6),0.55,0.1,BM,seg=24)
    for i in range(34):
        a=i*0.47; t=(i%9)/9; sph((3.0+0.55*t*math.cos(a),7.0+0.55*t*math.sin(a),1.7+1.1*math.sin(t*3.14)),(0.04,0.04,0.04),emat("wdrop",(0.8,0.9,1.0),1.5),6)
    for x in (-6,-2.5,8): lamppost(x,5.0,3.6)
    for x,y in ((-7,9),(8.5,13)): tree(x,y,1.8)
    for bx in (-5.0,7.0):
        box("bn",(bx,3.0,0.35),(1.6,0.5,0.1),PM((0.4,0.22,0.1),"bnc"),0.0); box("bn2",(bx,3.25,0.65),(1.6,0.08,0.5),PM((0.4,0.22,0.1),"bnc"),0.0)
        for lx in (-0.7,0.7): box("bnl",(bx+lx,3.0,0.17),(0.08,0.4,0.34),pm("bnL",(0.1,0.1,0.1),0.5),0.0)
    car(-9,15,(0.95,0.75,0.05)); car(10,14,(0.5,0.1,0.1))
    for i in range(16):
        a=rr.uniform(-9,11); b=rr.uniform(9,16); person((a,b,0.0),HC[i%7],0.9,"bg%d"%i,rz=rr.uniform(0,6),pants=(0.1,0.1,0.14))
    l=light('SUN',(0,0,10),5.0,(1.0,0.6,0.35)); l.rotation_euler=(math.radians(70),0,math.radians(-25))
def photoflash(x,y,z): sph((x,y,z),(0.07,0.07,0.07),emat('flash',(1.0,1.0,1.0),40.0),6)
def pawnL(loc,col,s,name,rz=0.0,arm=0.0): return person(loc,col,s,name,rz,arm)
if SCN==1:      # envelope on our desk; it lifts, spins away and vanishes
    hset(); k=eo(max(0.0,(U-0.45)/0.55))
    envelope((0.0,-0.2+1.0*k,0.02+3.0*k),rz=0.2+3.0*k,s=2.0*(1-0.8*k),tilt=1.2*k)
    box("seal",(0.3,-0.1,0.07),(0.28,0.28,0.04),PM((0.65,0.08,0.06),"wax"),0.05)
    for i in range(14): sph((0.4*math.sin(i*2.1)*k,-0.2+1.0*k+0.2*math.cos(i),0.1+1.5*k+0.2*i/14),(0.02,0.02,0.02),pemit("dm%d"%i,(1.0,0.95,0.7),2.0),6)
    camera(lerp((1.2,-6.0,4.6),(0.6,-5.0,4.9),eo(U)),(0,0.0,1.0+0.8*U),32,5.0)
elif SCN==2:    # a man with a clipboard hands letters to people in cities over a real-shaped map of the USA (home table)
    hset(); pr=usmap2(0,0.8,0.8,0.0)
    person((-3.2,-1.6,0.0),(0.15,0.15,0.2),1.0,"boss",rz=0.4,arm=0.8,shades=False); clipboard((-2.95,-1.95,0.95),rz=0.0)
    cities=[(-122.3,47.6),(-118.2,34.0),(-112.0,40.8),(-104.9,39.7),(-97.5,35.4),(-96.8,32.8),(-93.3,45.0),(-87.6,41.9),(-84.4,33.7),(-81.7,41.5),(-77.0,38.9),(-74.0,40.7),(-71.1,42.4),(-80.2,25.8)]
    RS=pm("string",(0.8,0.1,0.08),0.8); prev=None
    for i,(lo,la) in enumerate(cities):
        if i/len(cities)<=U*1.35+0.15:
            x,y=pr(lo,la); h=person((x,y,0.1),HC[i%7],0.5,"p%d"%i,rz=i*0.7,arm=0.5); envelope((x+0.1,y-0.3,0.33),rz=0.4*i,s=0.32,name="e%d"%i)
            sph((x,y+0.25,0.12),(0.05,0.05,0.07),pemit("pin%d"%i,(0.9,0.1,0.1),1.0),8)
    camera(lerp((-1.0,-4.2,7.8),(0.4,-3.4,7.6),eo(U)),(0.2,0.8,0.0),30,6.0)
elif SCN==3:    # close-up of a letter: ONE handwritten name, nothing else (no address)
    hset(); envelope((0,0.0,0.02),rz=0.0,s=2.4,stamp=True)
    camera(lerp((0.3,-4.8,6.0),(0.1,-3.9,5.2),eo(U)),(0.0,0.0,0.0),42,6.0)
elif SCN==4:    # a real street: mailbox with a red X (not allowed to post); the man hands the letter to a friend instead
    nodesk(); street_set(); mailbox2(-0.6,4.6); redx((-0.6,3.65,1.6),0.5)
    k=eo(min(1.0,max(0.0,(U-0.3)/0.5)))
    h1=person((1.2,3.2,0.0),HC[0],1.0,"me",rz=-1.3,arm=0.9+0.1*k); person((2.9,3.3,0.0),HC[1],1.0,"fr",rz=1.6,arm=0.5*k,arm2=0.0)
    envelope((wv(1.5,2.5,k),3.0,1.35+0.1*math.sin(k*3.14)),rz=0.3,s=0.4,name="ep")
    camera(lerp((-0.4,-1.6,2.1),(1.0,-1.2,2.0),eo(U)),(0.8,3.6,1.2),28,5.0)
elif SCN==5:    # a city square at dusk: a chain of people passes the letter hand to hand
    nodesk(); plaza()
    pts=diag(6,-1.8,-0.5,1.8,3.8,1.0,sw=0.5,rz0=-1.6,arm=0.7)
    f=eo(U)*(len(pts)-1); i0=min(len(pts)-2,int(f)); t=f-i0
    envelope((wv(pts[i0][0],pts[i0+1][0],t),wv(pts[i0][1],pts[i0+1][1],t)-0.2,1.0+0.2*math.sin(t*3.14)),rz=0.3,s=0.4,name="ep")
    camera(lerp((-1.2,-4.5,2.2),(0.8,-4.2,2.0),eo(U)),(0.0,3.0,1.2),30,5.0)
elif SCN==6:    # post office: most letters vanish on the way, a few arrive
    nodesk(); post_set(); person((-2.2,2.6,0.0),(0.7,0.09,0.07),1.1,"clerk",rz=3.14,arm=0.5)
    for j in range(10):
        a=j/10; f=(U*0.8+a*0.3)%1.0; ok=(j%5==0)
        if ok or f<0.45: envelope((wv(-3.0,3.2,f)+0.15*(j%3),1.45+0.2*(j%2),1.12+0.05*j),rz=j,s=0.5,name="l%d"%j)
    for i in range(3): person((-2.5+i*2.5,-0.2,0.0),HC[i],1.1,"q%d"%i,rz=0.2*i,arm=0.4)
    camera(lerp((-1.6,-4.0,2.8),(1.0,-3.8,2.6),eo(U)),(0.0,3.2,1.6),30,6.0)
elif SCN==7:    # growth 1 -> 100 -> 10 000: dark stage, one spot-lit person, then rings of people
    nodesk(); world((0.01,0.012,0.02),0.2); ground(60,60,0,(0.05,0.05,0.06),0.5,name="stg",sc=200)
    l=light('AREA',(0,-1.0,9),900,(1.0,0.95,0.85),size=3.5); aim(l,(0,0.5,0))
    l=light('AREA',(-5,-5,5),150,(0.5,0.6,1.0),size=4); aim(l,(0,0.5,0))
    person((0,-1.6,0.0),HC[0],1.5,"me",rz=0.0,arm=0.4)
    for i in range(100):
        f=min(1.0,max(0.0,(U*2.2-0.15)))
        if i/100<=f: a=i*2.399; r=1.2+1.9*math.sqrt(i/100); person((r*math.cos(a),r*math.sin(a)*0.9+0.6,0.0),HC[i%7],0.45,"d%d"%i,rz=a)
    g=max(0.0,(U-0.55)/0.45); n=int(1400*g)
    for i in range(n):
        a=i*2.399; r=0.8+4.8*math.sqrt(i/1400); sph((r*math.cos(a),r*math.sin(a)*0.9+0.6,0.06),(0.06,0.06,0.06),emat("pd%d"%(i%5),HC[i%7],1.2),6)
    camera(lerp((0.0,-7.0,6.5),(0.0,-5.0,9.0),eo(U)),(0,0.6,0.0),30,6.0)
elif SCN==17:   # the world in space: America faces us; glowing comets run along arcs between people
    nodesk(); world((0.0,0.0,0.004),0.1); rr=random.Random(11)
    for i in range(500):
        u_=rr.uniform(-1,1); t_=rr.uniform(0,6.283); r_=math.sqrt(1-u_*u_)*60; sph((r_*math.cos(t_),r_*math.sin(t_)+20,u_*60),(0.08,0.08,0.08),emat("star%d"%(i%3),(0.9,0.93,1.0),6.0),4)
    EM=bpy.data.materials.new("earthM"); EM.use_nodes=True; nt=EM.node_tree; pb=nt.nodes["Principled BSDF"]
    it=nt.nodes.new("ShaderNodeTexImage"); it.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"earth.png")); it.projection='SPHERE'; it.interpolation='Linear'
    tc=nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"],it.inputs[0]); nt.links.new(it.outputs[0],pb.inputs[0]); pb.inputs[2].default_value=0.75
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs[2].default_value=40; nz.inputs[3].default_value=6; bp=nt.nodes.new("ShaderNodeBump"); bp.inputs[0].default_value=0.25
    nt.links.new(tc.outputs["Object"],nz.inputs[0]); nt.links.new(nz.outputs[0],bp.inputs[2]); nt.links.new(bp.outputs[0],pb.inputs["Normal"])
    SG=float(os.environ.get('SG','-1')); TLT=float(os.environ.get('TLT','38')); C_=Vector((0,0,2.0))
    def dloc(lon,lat):
        la=math.radians(lat); th=math.radians(lon+136.0); return Vector((math.cos(la)*math.cos(th),math.cos(la)*math.sin(th),math.sin(la)))
    def mk(z): return Euler((math.radians(TLT),0,math.radians(z)),'ZXY')
    bestz=min(range(360),key=lambda z:(mk(z).to_matrix()@dloc(-98,38)-Vector((0,-1,0))).length)
    ZR=float(os.environ.get('ZROT',bestz)); RM=mk(ZR)
    g=sph((0,0,2.0),(2.0,2.0,2.0),EM,96); g.rotation_mode='ZXY'; g.rotation_euler=RM
    CL=bpy.data.materials.new("cloudM"); CL.use_nodes=True; nt=CL.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tc=nt.nodes.new("ShaderNodeTexCoord"); nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs[2].default_value=3.0; nz.inputs[3].default_value=8
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.64; cr.color_ramp.elements[1].position=0.78
    bd=nt.nodes.new("ShaderNodeBsdfDiffuse"); bd.inputs[0].default_value=(0.95,0.95,0.97,1); tr=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader"); o=nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tc.outputs["Object"],nz.inputs[0]); nt.links.new(nz.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(bd.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
    cg=sph((0,0,2.0),(2.04,2.04,2.04),CL,64); cg.rotation_euler=(0,0,U*0.5)
    AT=bpy.data.materials.new("atmoM"); AT.use_nodes=True; nt=AT.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=0.2; em=nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=(0.25,0.55,1.0,1); em.inputs[1].default_value=1.6
    tr=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader"); o=nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(lw.outputs["Facing"],mx.inputs[0]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(mx.outputs[0],o.inputs[0])
    sph((0,0,2.0),(2.2,2.2,2.2),AT,48)
    def ll(lon,lat): return (RM.to_matrix()@dloc(lon,lat)).normalized()
    CITY={"NY":(-74,40.7),"LA":(-118.2,34.0),"CHI":(-87.6,41.9),"SEA":(-122.3,47.6),"MIA":(-80.2,25.8),"DAL":(-96.8,32.8),"MEX":(-99,19.4),"LON":(-0.1,51.5),"PAR":(2.3,48.9),"LAG":(3.4,6.5),"DEL":(77,28.6),"TOK":(139.7,35.7),"SYD":(151,-33.9),"SAO":(-46.6,-23.5)}
    LINKS=[("NY","LON"),("NY","CHI"),("CHI","LA"),("LA","SEA"),("MIA","SAO"),("DAL","MEX"),("NY","MIA"),("SEA","TOK"),("LA","TOK"),("DAL","CHI"),("NY","PAR"),("MEX","SAO"),("LON","LAG"),("SEA","CHI")]
    G=pemit("gArc",(1.0,0.75,0.2),2.0); GH=pemit("gHead",(1.0,0.95,0.6),14.0)
    for k,(a,b) in enumerate(LINKS):
        A=ll(*CITY[a]); B=ll(*CITY[b]); ph=(U*1.3+k*0.23)%1.0; ang=math.acos(max(-1,min(1,A.dot(B))))
        def pt(t): q=(A*(1-t)+B*t).normalized(); return tuple(C_+q*(2.02+0.35*math.sin(math.pi*t)*ang/1.5))
        tube("arcF%d"%k,[pt(j/12) for j in range(13)],0.006,pemit("gFaint",(0.8,0.55,0.15),0.8))
        t0=max(0.0,ph-0.3); tube("arcC%d"%k,[pt(t0+(ph-t0)*j/6) for j in range(7)],0.016,G); sph(pt(ph),(0.05,0.05,0.05),GH,8)
    for c_,(lo,la) in CITY.items(): sph(tuple(C_+ll(lo,la)*2.02),(0.035,0.035,0.035),emat("cty",(1.0,0.9,0.5),6.0),6)
    mo=bpy.data.materials.new("moon"); sph((9,25,7),(1.3,1.3,1.3),pm("moonM",(0.6,0.6,0.62),0.95,bumps=(('noise',8,0.8,None),('noise',60,0.5,None))),24)
    l=light('SUN',(5,-6,4),5.0,(1.0,0.95,0.85)); l.rotation_euler=(math.radians(62),0,math.radians(28))
    camera(lerp((0.0,-8.4,3.0),(0.0,-7.0,2.7),eo(U)),(0,0,2.0),34,6.0)
elif SCN==8:    # a network: glowing people joined by lines; the short path between two people lights up gold
    nodesk(); world((0.003,0.006,0.02),0.2); rr=random.Random(9); pts=[(2.4*math.tanh(rr.gauss(0,1.6)/2.4),rr.gauss(2.0,1.3),3.3+3.0*math.tanh(rr.gauss(0,2.0)/3.0)) for i in range(150)]
    L=pemit("netL",(0.25,0.4,0.8),1.0)
    for i,p in enumerate(pts):
        sph(p,(0.07,0.07,0.07),emat("nd%d"%(i%6),HC[i%7],3.0),8)
        ds=sorted(range(len(pts)),key=lambda j:(pts[j][0]-p[0])**2+(pts[j][1]-p[1])**2+(pts[j][2]-p[2])**2)[1:4]
        for j in ds:
            if j>i: tube("ne",[p,pts[j]],0.007,L)
    A=min(pts,key=lambda p:p[0]+p[2]); B=max(pts,key=lambda p:p[0]+p[2])
    path=[Vector(A)]
    for t in (0.33,0.66):
        q=Vector(A)*(1-t)+Vector(B)*t; path.append(Vector(min(pts,key=lambda p:(Vector(p)-q).length)))
    path.append(Vector(B)); E=pemit("pathE",(1.0,0.75,0.15),8.0)
    n_=int(1+3*min(1.0,U*1.5))
    for a_,b_ in list(zip(path[:-1],path[1:]))[:n_]: tube("pa",[a_,b_],0.03,E)
    for p in path: sph(p,(0.16,0.16,0.16),E,12)
    camera(lerp((-0.8,-7.6,3.4),(0.8,-7.2,3.6),eo(U)),(0,2.0,3.3),32,3.5)
elif SCN==9:    # a famous golden star on a red carpet, flashes, a chain of friends leads to them
    nodesk(); world((0.01,0.008,0.012),0.15); ground(60,60,0,(0.07,0.06,0.07),0.6,name="stg2")
    box("rc",(0,4.0,0.02),(2.4,16,0.04),pm("carpet",(0.55,0.04,0.06),0.95,bumps=(('noise',600,0.6,None),)),0.0)
    for y in range(-2,12,2):
        for x in (-1.5,1.5): cyl((x,y,0.35),0.04,0.7,pm("stn",(0.8,0.65,0.2),0.35),seg=10); sph((x,y,0.72),(0.09,0.09,0.09),pm("stnb",(0.8,0.65,0.2),0.35),10)
    for y in range(0,12,3): box("wf",(0,y,0.05),(0.5,0.5,0.02),emat("gstar",(1.0,0.78,0.2),2.0),0.0,rot=(0,0,0.78))
    box("bkd",(0,14,3.5),(14,0.3,7),winmat("bkdM",(1.0,0.8,0.3),(0.05,0.04,0.06),2.0),0.0)
    box("pod",(0,10.0,0.25),(2.0,2.0,0.5),pm("podM",(0.5,0.4,0.1),0.4),0.03)
    star_pawn((0,10.0,0.5),2.2) if False else None
    person((0,10.0,0.5),(0.9,0.68,0.1),2.0,"vip",rz=3.14,arm=0.8,arm2=0.8,shades=True)
    E=emat("starE",(1.0,0.78,0.15),3.0); pts5=[]
    for i in range(10):
        r=0.8 if i%2==0 else 0.33; a=math.pi/2+i*math.pi/5; pts5.append((r*math.cos(a),r*math.sin(a)))
    bm=bmesh.new(); vs=[bm.verts.new((x,9.9,5.2+y)) for x,y in pts5]; bm.faces.new(vs)
    r_=bmesh.ops.extrude_face_region(bm,geom=list(bm.faces)); vv=[e for e in r_['geom'] if isinstance(e,bmesh.types.BMVert)]
    bmesh.ops.translate(bm,vec=(0,0.1,0),verts=vv); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new("star"); bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new("star",me); S.collection.objects.link(ob); ob.data.materials.append(E)
    diag(5,-0.2,0.5,0.2,7.4,1.2,sw=0.35,rz0=0.0,arm=0.3)
    rr=random.Random(int(U*6))
    for i in range(34):
        x=rr.choice((-1,1))*rr.uniform(2.2,5.0); y=rr.uniform(1,12)
        person((x,y,0.0),(0.1+0.1*(i%3),0.1,0.15),1.0,"cr%d"%i,rz=(-1.57 if x>0 else 1.57),arm=0.9,pants=(0.05,0.05,0.08))
        box("cam",(x-(0.35 if x>0 else -0.35),y-0.3,1.25),(0.2,0.12,0.14),pm("camB",(0.05,0.05,0.06),0.4),0.02)
        if rr.random()<0.4: photoflash(x*0.9,y-0.35,1.25)
    for sx in (-6,6):
        l=light('AREA',(sx,4,8),1800,(1.0,0.9,0.7),size=2.0); aim(l,(0,9.0,1.0))
    l=light('AREA',(0,-1,6),500,(1.0,0.75,0.5),size=3.0); aim(l,(0,4.0,0.5))
    l=light('AREA',(0,6.0,5.0),1500,(1.0,0.9,0.7),size=2.0); aim(l,(0,10.0,2.0))
    camera(lerp((-1.0,-3.0,1.6),(0.8,-2.6,1.4),eo(U)),(0.0,8.0,1.8),30,4.5)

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
if os.environ.get("CHARCHECK"):
    sys.path.insert(0,os.path.join(XD,"..","common")); import charcheck
    if charcheck.run((1,int(os.environ.get("CCF","24")))): raise SystemExit(1)
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
