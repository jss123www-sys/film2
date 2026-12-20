# (handshakes, line B, 20.12.2026; helpers reused from exitsign)  Self-glowing exit sign ("שלט בלי חשמל. איך?"), line B, 20.12.2026. Remake of builditups "How an exit sign works without power".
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
def envelope(loc,rz=0.0,s=1.0,name="env",stamp=True,namebar=False,tilt=0.0):
    E=PM((0.93,0.9,0.78),"envP")
    box(name,loc,(0.9*s,0.62*s,0.03*s),E,0.004,rot=(tilt,0,rz))
    for sg in (1,-1): box(name+"f",(loc[0]+sg*0.0,loc[1]+0.06*s,loc[2]+0.02*s),(0.5*s,0.012*s,0.012*s),PM((0.55,0.5,0.4),"envF"),0.0,rot=(tilt,0,rz-sg*math.radians(18)))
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
def diag(n,x0,y0,x1,y1,s=1.1,cols=None,rz0=0.0,sw=0.45):
    out=[]
    for i in range(n):
        f=i/max(1,n-1); x=wv(x0,x1,f)+sw*math.sin(i*1.9); y=wv(y0,y1,f)
        pawn((x,y,0.07),(cols or HC)[i%len(cols or HC)],s,"c%d"%i,rz=rz0+i); out.append((x,y))
    return out
if SCN==1:      # envelope on our desk; it lifts, spins away and vanishes
    hset(); k=eo(max(0.0,(U-0.45)/0.55))
    envelope((0.0,-0.2+1.0*k,0.02+3.0*k),rz=0.2+3.0*k,s=2.0*(1-0.8*k),tilt=1.2*k)
    for i in range(14): sph((0.4*math.sin(i*2.1)*k,-0.2+1.0*k+0.2*math.cos(i),0.1+1.5*k+0.2*i/14),(0.02,0.02,0.02),pemit("dm%d"%i,(1.0,0.95,0.7),2.0),6)
    camera(lerp((1.2,-6.0,4.6),(0.6,-5.0,4.9),eo(U)),(0,0.0,1.0+0.8*U),32,5.0)
elif SCN==2:    # a pawn with a clipboard hands letters to ordinary pawns spread over a map of America
    hset(); usmap(0,0.6,0.62,0.0); clipboard((-1.9,-1.9,0.75)); pawn((-1.9,-1.7,0.06),(0.15,0.15,0.18),1.2,"boss")
    rr=random.Random(5); pts=[(-1.3,0.9),(-0.5,0.2),(0.2,1.3),(0.8,0.3),(1.4,1.1),(-0.2,2.1),(-1.5,-0.2),(0.5,2.3),(1.7,-0.1),(-0.9,1.9)]
    for i,(x,y) in enumerate(pts):
        if i/len(pts)<=U*1.3+0.1:
            pawn((x,y,0.07),HC[i%7],0.8,"p%d"%i,rz=rr.uniform(0,6)); envelope((x+0.05,y-0.42,0.34),rz=0.4*i,s=0.5,name="e%d"%i)
    camera(lerp((-1.6,-6.5,5.6),(0.0,-6.0,5.4),eo(U)),(0.0,0.5,0.3),34,5.0)
elif SCN==3:    # close-up of a letter: one name line, no address
    hset(); envelope((0,0.0,0.02),rz=0.0,s=2.4,stamp=True); P=PM((0.12,0.12,0.14),"ink")
    box("namebar",(0.0,-0.1,0.065),(1.5,0.12,0.01),P,0.0)
    box("stamp2",(1.0,0.5,0.065),(0.36,0.45,0.01),PM((0.7,0.1,0.08),"stampR"),0.0)
    camera(lerp((0.3,-4.8,6.0),(0.1,-3.9,5.2),eo(U)),(0.0,0.0,0.0),42,6.0)
elif SCN==4:    # mailbox with a red X: not allowed to post; the pawn hands the letter to a friend instead
    hset(); MB=PM((0.16,0.3,0.62),"mbx")
    box("mbb",(-1.7,0.8,0.55),(1.0,1.5,1.0),MB,0.05); cyl((-1.7,0.8,1.05),0.5,1.5,MB,rot=(math.radians(90),0,0),seg=28)
    R=pemit("xred",(1.0,0.12,0.1),3.0)
    for s_ in (1,-1): box("xb",(-1.7,0.0,2.3),(1.1,0.12,0.22),R,0.03,rot=(0,s_*math.radians(40),0))
    k=eo(min(1.0,max(0.0,(U-0.3)/0.5)))
    pawn((0.2,-1.0,0.07),HC[0],1.2,"me",rz=0.3); pawn((1.7,0.4,0.07),HC[1],1.2,"fr",rz=2.8)
    envelope((wv(0.6,1.3,k),wv(-0.8,0.1,k),0.9+0.2*math.sin(k*3.14)),rz=0.3,s=0.7,name="ep")
    camera(lerp((-0.6,-6.0,4.6),(0.2,-5.2,4.4),eo(U)),(0.0,0.0,0.9),32,5.0)
elif SCN==5:    # a chain of pawns passing the letter hand to hand (diagonal into depth)
    hset(); pts=diag(6,-1.6,-2.0,1.6,2.4,1.1,sw=0.4)
    f=eo(U)*(len(pts)-1); i0=min(len(pts)-2,int(f)); t=f-i0; ex=wv(pts[i0][0],pts[i0+1][0],t); ey=wv(pts[i0][1],pts[i0+1][1],t)
    envelope((ex,ey-0.35,0.9+0.25*math.sin(t*3.14)),rz=0.3,s=0.6,name="ep")
    camera(lerp((-0.4,-8.0,4.8),(0.8,-7.6,4.6),eo(U)),(0.0,0.3,0.8),32,6.0)
elif SCN==6:    # most letters vanish on the way, a few arrive at the target; six pawns between
    hset(); pts=diag(6,-1.5,-2.2,1.2,1.8,1.0,sw=0.35); pawn((1.9,2.8,0.07),(0.95,0.72,0.12),1.3,"tg")
    for j in range(8):
        a=j/8; f=(U*0.7+a*0.3)%1.0; ok=(j%4==0)
        if ok or f<0.5: envelope((wv(-1.8,1.6,f)+0.2*j%0.5,wv(-2.4,2.6,f),0.45+0.05*j),rz=j,s=0.45,name="l%d"%j)
    camera(lerp((-1.2,-7.0,4.6),(1.0,-6.6,4.4),eo(U)),(0.2,0.3,0.7),32,6.5)
elif SCN in (7,17):   # growth: 1 -> 100 -> 10 000 -> a million -> the world (dots; globe at the end)
    hset()
    if SCN==7:
        n1=100; pawn((0,-1.2,0.07),HC[0],1.4,"me")
        for i in range(n1):
            f=min(1.0,max(0.0,(U*2.2-0.15)))
            if i/n1<=f: a=i*2.399; r=0.8+1.6*math.sqrt(i/n1); sph((r*math.cos(a)*1.0,r*math.sin(a)*0.9+0.9,0.08),(0.07,0.07,0.07),PM(HC[i%7],"dd"),8)
        g=max(0.0,(U-0.55)/0.45)
        for i in range(int(900*g)):
            a=i*2.399; r=0.4+3.0*math.sqrt(i/900); sph((r*math.cos(a),r*math.sin(a)*0.9+0.9,0.03),(0.035,0.035,0.035),PM(HC[i%7],"dd2"),6)
        camera(lerp((0.0,-6.0,6.0),(0.0,-4.6,7.2),eo(U)),(0,0.9,0.1),32,6.5)
    else:
        GL=worn("globeM",(0.12,0.3,0.5),0.8,dark=(0.04,0.12,0.25),scale=7,bumps=(('noise',60,0.3,None),('noise',500,0.2,None)))
        sph((0,0.8,2.0),(1.6,1.6,1.6),GL,48); rr=random.Random(11)
        for i in range(500):
            u_=rr.uniform(-1,1); t_=rr.uniform(0,6.283); r_=math.sqrt(1-u_*u_)*1.62; sph((r_*math.cos(t_),0.8+r_*math.sin(t_),2.0+u_*1.62),(0.03,0.03,0.03),pemit("wd%d"%(i%3),(1.0,0.8,0.3),3.0),6)
        camera(lerp((0.0,-8.0,4.2),(0.0,-6.2,3.9),eo(U)),(0,0.8,1.9),32,6.5)
elif SCN==8:    # a network: dots joined by lines; the short path between two people lights up
    hset(); rr=random.Random(9); pts=[(rr.uniform(-2.3,2.3),3.0,rr.uniform(1.0,6.2)) for i in range(30)]
    L=pm("netL",(0.5,0.52,0.56),0.7)
    for i,p in enumerate(pts):
        sph(p,(0.1,0.1,0.1),PM(HC[i%7],"nn"),10)
        q=min((j for j in range(len(pts)) if j!=i),key=lambda j:(pts[j][0]-p[0])**2+(pts[j][2]-p[2])**2)
        tube("ne%d"%i,[p,pts[q]],0.012,L)
    path=[(-2.0,2.9,1.3),(-0.7,2.9,2.8),(0.6,2.9,4.2),(1.9,2.9,5.6)]; E=pemit("pathE",(1.0,0.75,0.15),2.5)
    for a_,b_ in zip(path[:-1],path[1:]): tube("pa",[a_,b_],0.04,E)
    for p in path: sph(p,(0.2,0.2,0.2),E,12)
    camera(lerp((0.0,-8.0,3.4),(0.0,-6.4,3.5),eo(U)),(0,3.0,3.4),32,7.5)
elif SCN==9:    # a golden star pawn far away, a chain of friends leads to it
    hset(); usmap(0,1.0,0.6,0.0); star_pawn((1.2,2.6,0.07),1.2)
    pts=diag(5,-1.5,-2.0,0.7,1.6,1.0,sw=0.35)
    camera(lerp((-1.8,-6.8,4.6),(0.6,-6.4,4.0),eo(U)),(0.0,0.6,0.9),32,6.5)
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
