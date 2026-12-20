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
def wall(y=5.5,w=40,h=14):
    m=pm("wallB",(0.52,0.70,0.86),0.85,bumps=(('noise',22,0.35,None),('noise',160,0.18,None),('noise',900,0.10,None)))
    box("wall",(0,y,h/2-0.5),(w,0.4,h),m,0.0)
    # skirting + a few plaster cracks/stains as real micro-detail
    box("skirt",(0,y-0.25,0.35),(w,0.2,0.7),pm("wallB2",(0.82,0.80,0.74),0.7,bumps=(('noise',60,0.3,None),)),0.02)
def glass_tube(loc=(0,0,0),H=3.2,R=0.34,fill=1.0,glow=0.0,powder=True,open_top=True,tip=0.0,name="tb"):
    """vertical glass tube with a phosphor coating on the inside wall. glow 0..1 = green light of the coating. returns root"""
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc
    G=bpy.data.materials.get("tubeG") or pm("tubeG",(0.95,0.99,1.0),0.03,trans=1.0,ior=1.5)
    top=H
    if open_top: prof=[(0.0,R),(top,R)]
    else: prof=[(0.0,R),(top-0.5,R),(top-0.25,R*0.55),(top-0.05,R*max(0.10,0.55-0.45*tip)),(top,R*max(0.0,0.10-0.10*tip))]
    o=lathe_m(name+"g",prof,G,seg=64); o.parent=root
    if open_top:
        bpy.ops.mesh.primitive_torus_add(location=(0,0,top),major_radius=R,minor_radius=0.022,major_segments=48,minor_segments=8); t=bpy.context.object; t.data.materials.append(G); t.parent=root
    if powder:
        pc=wv(0.0,1.0,glow); col=(0.82*(1-pc)+0.10*pc,0.26*(1-pc)+0.75*pc,0.03*(1-pc)+0.08*pc)
        PM=mat("tubeP%d"%random.randint(0,99999),col,0.9,emit=(0.15,1.0,0.2) if glow>0 else None,es=glow*1.5,noise=0.7,nscale=260)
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
    m=mat("tubeB",(0.95,0.42,0.08),0.7,noise=0.4,nscale=500); grains(c,n,spread,m,seed=seed,zr=zr,size=size)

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
def setdress():
    """lived-in table: mug, plant, pencil, notebook, power cable, wall shelf; all matte and worn"""
    desk_props(cx=0.7,cy=0.0,skip=('phone','pencil','book','plant'))
    desk_props(cx=-1.0,cy=-1.0,skip=('phone','pencil','book','mug'))
    desk_props(cx=-0.3,cy=0.0,skip=('phone','mug','book','plant'))
    desk_props(cx=0.7,cy=0.2,skip=('phone','mug','pencil','plant'))
    PB=pm("cableK",(0.04,0.04,0.045),0.7,bumps=(('noise',300,0.3,None),))
    tube("cabl",[(-2.9,0.9,0.05),(-3.5,2.0,0.04),(-3.9,3.6,0.04)],0.035,PB)
    JG=bpy.data.materials.get("tubeG") or pm("tubeG",(0.95,0.99,1.0),0.03,trans=1.0,ior=1.5)
    lathe_m("jar",[(0.0,0.42),(0.9,0.42),(0.95,0.3),(1.05,0.3)],JG,loc=(2.3,0.4,0.0),seg=48)
    cyl((2.3,0.4,0.35),0.38,0.7,mat("tubeB4",(0.9,0.35,0.05),0.85,noise=0.5,nscale=300),seg=40)
    cyl((2.3,0.4,1.1),0.33,0.12,pm("jarLid",(0.1,0.1,0.11),0.5,bumps=(('noise',300,0.4,None),)),seg=40)
    cyl((1.25,-1.5,0.12),0.35,0.24,pm("tapeM",(0.5,0.42,0.22),0.8,bumps=(('noise',400,0.4,None),)),seg=36)
    cyl((-0.2,-2.0,0.12),0.07,1.4,pm("screwY",(0.9,0.5,0.08),0.55,bumps=(('noise',200,0.4,None),)),rot=(0,math.radians(90),0.4),seg=14)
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
    Y=mat("gasY",(0.78,0.48,0.02),0.6,noise=0.8,nscale=60)
    lathe_m("gcyl",[(0.0,R*0.98),(0.06,R),(H*0.82,R),(H*0.92,R*0.7),(H*0.97,R*0.3),(H,R*0.25)],Y,loc=loc,seg=64)
    cap=mat("gasT2",(0.07,0.07,0.07),0.4,metal=1.0)
    cyl((loc[0],loc[1],loc[2]+H+0.1),0.1,0.22,cap,seg=24)
    b=cyl((loc[0]+0.14,loc[1],loc[2]+H+0.18),0.07,0.18,mat("gasT3",(0.65,0.45,0.1),0.35,metal=1.0),rot=(0,math.radians(90),0),seg=20)
    cyl((loc[0],loc[1]-R*0.97,loc[2]+H*0.45),0.34,0.03,mat("gasT6",(0.95,0.9,0.4),0.5),rot=(math.radians(90),0,0),seg=40)
    trefoil((loc[0],loc[1]-R*0.97-0.02,loc[2]+H*0.45),0.3,rot=(math.radians(90),0,0))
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
if SCN==1:     # a hand-held paper funnel pours orange phosphor powder into the glass tube; the level rises
    desk(w=40,dd=26); setdress(); sunblinds(0.65); lights(0.35,cx=0,cy=0); rimstrips(0.5); dim(0.8)
    lamp((-2.4,0.8,0),on=1.0,aimat=(0,0,2.0))
    base_stand((0,0,0)); fill=eo(U)*0.55+0.08
    glass_tube((0,0,0.4),H=3.6,R=0.36,fill=fill,glow=0.0,name="t1")
    F=mat("tubeB2",(0.42,0.34,0.22),0.85,noise=0.7,nscale=160)
    lathe_m("funnel",[(0.0,0.05),(0.5,0.42),(1.2,0.8),(1.3,0.82),(1.25,0.82),(1.15,0.78),(0.45,0.38),(-0.02,0.0)],F,loc=(0,0,4.3),seg=48)
    cyl((0,0,4.3-0.35),0.05,0.5,F,seg=16)
    for k in range(70):
        f=(U*3.0+k/70)%1.0; z=4.0-f*3.7; sph((0.012*math.sin(k*3.1),0.012*math.cos(k*2.3),z),(0.025,0.025,0.025),mat("tubeB3",(0.95,0.42,0.08),0.7),8)
    powder_grains((0.0,0.0,0.45),160,0.55,seed=2,size=0.035,zr=(0.0,0.08))
    # a little heap of spilled powder + a spoon on the desk
    spoon((2.2,-0.8,0.0),rz=0.6,fill=0.8)
    cp=lerp((1.9,-8.2,3.2),(1.2,-7.0,3.0),eo(U)); camera(cp,(-0.6,0,2.4),lens=36,fstop=5.5)
elif SCN==2:   # red lamp over the tube: glows; the lamp goes off, the tube keeps a short green glow, then fades
    desk(w=40,dd=26); setdress(); sunblinds(1.0 if U<0.45 else 0.0)
    on=1.0 if U<0.45 else 0.0; gl=0.0 if U<0.45 else (1.0-ss2((U-0.62)/0.38)*0.85 if U>0.62 else 1.0)
    lights(0.9*(1.0 if U<0.45 else 0.0)+0.0); dim(0.9 if U<0.45 else 0.04+0.05*(1-ss2((U-0.45)/0.2)))
    lamp((-1.9,0.9,0),on=on,aimat=(0,0,2.0))
    base_stand((0,0,0)); glass_tube((0,0,0.4),H=3.6,R=0.36,fill=0.6,glow=max(0.0,gl)*(1.0 if U>=0.45 else 0.25),name="t2")
    powder_grains((0.0,0.0,0.45),160,0.55,seed=2,size=0.035,zr=(0.0,0.08))
    if U>=0.45:
        l=light('POINT',(0,-0.5,2.0),90*max(0.0,gl)*(0.6+0.4*ss2((U-0.45)/0.15)),(0.3,1.0,0.4),size=0.4)
    cp=lerp((1.2,-8.2,3.0),(0.9,-7.0,2.9),eo(U)); camera(cp,(-0.9,0,2.5),lens=32,fstop=6.0)
elif SCN==3:   # yellow gas cylinder with the radioactive trefoil feeds tritium through a hose into the tube; the tube glows brighter
    desk(w=40,dd=26); setdress(); sunblinds(0.7); lights(0.35); rimstrips(0.5); dim(0.3)
    gas_cyl((2.4,0.3,0.0),H=3.6)
    base_stand((-1.0,0,0)); gl=0.15+0.8*ss2(U)
    glass_tube((-1.0,0,0.4),H=3.6,R=0.36,fill=0.6,glow=gl,name="t3")
    powder_grains((-1.0,0.0,0.45),140,0.55,seed=3,size=0.035,zr=(0.0,0.08))
    hose=pm("gasHose",(0.05,0.05,0.06),0.6)
    tube("hose",[(2.54,0.3,3.9),(2.2,0.1,4.5),(-0.3,-0.1,4.6),(-1.0,0.0,4.15)],0.06,hose)
    pts=[Vector(p) for p in [(2.54,0.3,3.9),(2.2,0.1,4.5),(-0.3,-0.1,4.6),(-1.0,0.0,4.15),(-1.0,0.0,2.2)]]
    for i in range(12):
        f=(U*1.6+i/12)%1.0; k=f*(len(pts)-1); a=int(k); b=min(a+1,len(pts)-1); p=pts[a]+(pts[b]-pts[a])*(k-a)
        sph(tuple(p),(0.05,0.05,0.05),mat("tubeE_g",(0.55,1.0,0.65),0.3,emit=(0.4,1.0,0.5),es=6),10)
    l=light('POINT',(-1.0,-0.6,2.0),160*gl,(0.3,1.0,0.4),size=0.4)
    cp=lerp((0.3,-9.0,3.4),(0.5,-7.6,3.0),eo(U)); camera(cp,(0.7,0,2.4),lens=34,fstop=7.0)
elif SCN in (4,5):   # macro inside the tube: orange powder balls, a blue tritium ball races, electron hits make green flashes on the phosphor wall
    macro_set(); steady=(SCN==5); rr=random.Random(5)
    nb=70 if steady else 55
    def glowfun(i):
        ph=(U*(5.0 if steady else 2.5)+i*0.37)%1.0
        base=0.28 if steady else 0.0
        return min(1.0,base+(0.5 if steady else 1.0)*max(0.0,1.0-abs(ph-0.5)*(3.0 if steady else 7.0)))*(1.0 if ((i%5<2) if steady else (i%5==0)) else 0.0)
    gs=tube_wall_grains(5200,2.2,2.4,9,0.0,U,glowfun,Lz=4.0)          # dim phosphor bed far behind (out of focus)
    box("gwall",(0,2.45,0),(14,0.04,14),mat("tubeG2",(0.03,0.05,0.04),0.6),0.0)
    # foreground balls: orange powder balls with noise bump + slight sheen, at several depths; the ones hit by electrons light up green
    OB=mat("grainO",(0.85,0.32,0.04),0.55,noise=0.35,nscale=400,coat=0.25)
    for i in range(nb):
        d=rr.uniform(0.2,1.8); x=rr.uniform(-1.4,1.4); z=rr.uniform(-2.4,2.4)+0.15*math.sin(U*6.28*(1+i%3)+i)
        y=wv(0.2,1.85,d/1.8)+0.0; r=0.05+0.05*(1-d/1.8)
        hitg=glowfun(i*5)
        if hitg>0.03: m_=pemit("grainE%d"%i,(0.06,0.9,0.1),hitg*1.6)
        else: m_=OB
        sph((x,y,z),(r,r,r),m_,28)
    # blue tritium ball racing across with a trail; electrons leave it
    bx=wv(-1.8,1.8,(U*(1.3 if not steady else 2.6))%1.0); bz=0.9*math.sin(U*6.28*2)-0.2
    BM=pemit("atomBlue",(0.25,0.55,1.0),3.5)
    sph((bx,0.35,bz),(0.07,0.07,0.07),BM,32)
    sph((bx-0.2,0.35,bz),(0.2,0.012,0.012),pemit("atomBt",(0.2,0.45,1.0),2.0),24)
    sph((bx,0.35,bz),(0.1,0.1,0.1),pemit("atomHalo",(0.1,0.3,1.0),0.5),24)
    for i in range(10 if not steady else 22):
        ph=(U*(2.2 if not steady else 4.5)+i/(10 if not steady else 22))%1.0
        sx=rr.uniform(-1.4,1.4); sz=rr.uniform(-2.2,2.2); ex=sx+rr.uniform(-0.6,0.6); ez=sz+rr.uniform(-0.6,0.6)
        spark((wv(sx,ex,ph),wv(0.3,1.9,ph),wv(sz,ez,ph)),0.025,(1.0,0.95,0.7),8)
    l=light('POINT',(0,1.5,0),(14 if not steady else 40),(0.25,1.0,0.4),size=0.3); l2=light('AREA',(-1.8,-0.6,1.8),220,(1.0,0.85,0.7),size=2.0); aim(l2,(0,1.2,0))
    cp=lerp((0.5,-1.6,0.35),(0.25,-1.0,0.2),eo(U)); camera(cp,(0,1.4,0.0),lens=40,fstop=4.5)
elif SCN==6:   # the tube end is sealed in a flame: gas stays in
    desk(w=40,dd=26); setdress(); sunblinds(0.3); lights(0.4); rimstrips(0.5,cx=0.5); dim(0.2)
    base_stand((0,0,0)); k=ss2(U*1.15)
    glass_tube((0,0,0.4),H=3.6,R=0.36,fill=0.6,glow=0.25+0.5*k,open_top=False,tip=k,name="t6")
    powder_grains((0.0,0.0,0.45),140,0.55,seed=2,size=0.035,zr=(0.0,0.08))
    # burner: nozzle on the right, a tapered orange flame with a blue core pointing at the neck of the tube
    ff=1.0+0.08*math.sin(U*50)
    FL=mat("flame",(1.0,0.5,0.12),0.5,emit=(1.0,0.45,0.08),es=6)
    lathe_m("fl",[(0.0,0.05),(0.25,0.13*ff),(0.7,0.11),(1.1,0.045),(1.25,0.0)],FL,loc=(1.4,0,3.9),rot=(0,math.radians(-90),0),seg=24)
    lathe_m("flb",[(0.0,0.04),(0.2,0.07),(0.55,0.04),(0.7,0.0)],mat("flame2",(0.4,0.6,1.0),0.5,emit=(0.4,0.6,1.0),es=8),loc=(1.4,0,3.9),rot=(0,math.radians(-90),0),seg=24)
    cyl((2.1,0,3.9),0.11,1.5,mat("gasT5",(0.1,0.1,0.11),0.4,metal=1.0),rot=(0,math.radians(90),0),seg=24)
    cyl((1.4,0,3.9),0.15,0.12,mat("gasT5b",(0.25,0.22,0.2),0.4,metal=1.0),rot=(0,math.radians(90),0),seg=24)
    l=light('POINT',(0.5,-0.4,3.9),70,(1.0,0.5,0.2),size=0.3)
    cp=lerp((1.1,-6.8,4.1),(0.9,-5.4,3.9),eo(U)); camera(cp,(0.8,0,3.7),lens=34,fstop=6.0)
elif SCN==7:   # dozens of tubes behind a plastic panel: the panel slides away, then back, tubes glowing
    desk(w=40,dd=26); setdress(); sunblinds(0.35); lights(0.4); dim(0.18)
    G_=pm("tubeG3",(0.95,0.99,1.0),0.03,trans=1.0,ior=1.5)
    rows=5; cols=12
    for r_ in range(rows):
        for c_ in range(cols):
            x=-3.6+c_*0.66; z=0.9+r_*0.62; y=0.2
            lathe_m("sg%d_%d"%(r_,c_),[(-0.2,0.07),(0.2,0.07)],G_,loc=(x,y,z),seg=14)
            emc=mat("tubeE_s%d_%d"%(r_,c_),(0.15,0.85,0.2),0.4,emit=(0.15,1.0,0.2),es=1.8)
            lathe_m("sp%d_%d"%(r_,c_),[(-0.19,0.055),(0.19,0.055)],emc,loc=(x,y,z),seg=10)
    box("back",(0.5,0.45,1.9),(9.4,0.25,4.3),pm("panelB",(0.05,0.05,0.055),0.6),0.05)
    sl=eo(min(1.0,U*1.6))*1.0; sl2=ss2((U-0.55)/0.4)
    px=wv(0.0,-5.5,sl)*(1-sl2)+wv(-5.5,0.0,sl2)*sl2 if U>0.55 else wv(0,-5.5,sl)
    box("panel",(0.5+px,-0.05,1.9),(9.4,0.14,4.3),mat("panelG",(0.75,0.88,0.78),0.45,trans=0.9,ior=1.3,noise=0.1,nscale=300),0.08)
    cp=lerp((-1.5,-7.6,2.6),(1.5,-7.2,2.5),eo(U)); camera(cp,(0.5,0,1.9),lens=38,fstop=6.0)
    light('POINT',(0.5,-1.5,2.0),50,(0.3,1.0,0.4),size=1.0)
elif SCN==8:   # time passes: wall clock spins, the room lights die, the tube keeps glowing
    desk(w=40,dd=26); k=1.0-ss2((U-0.2)/0.45); setdress(); sunblinds(max(0.0,k)); lights(max(0.0,k)*0.9); dim(0.05+0.8*k)
    lamp((-3.0,1.4,0),on=max(0.0,k) if U<0.55 else 0.0,aimat=(0,0,2.0))
    base_stand((0.8,0,0)); glass_tube((0.8,0,0.4),H=3.6,R=0.36,fill=0.6,glow=0.85,name="t8")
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
elif SCN==9:   # dark room: the green exit sign (running man + arrow) glows, coloured cubes beside it catch the green
    desk(w=40,dd=26); wall(h=14); lights(0.0); dim(0.02,0.03)
    EW=emat("exitG",(0.05,0.75,0.12),1.9); WM=emat("exitW",(0.8,1.0,0.82),2.6)
    BK=pm("signK",(0.04,0.05,0.04),0.5,bumps=(('noise',80,0.2,None),))
    sx,sz=-0.2,3.6
    box("sfr",(sx,5.2,sz),(7.0,0.35,2.3),BK,0.08)
    box("sgl",(sx,5.0,sz),(6.6,0.05,1.95),EW,0.0)
    # running man (white): head, torso, legs, arms
    mx=sx-1.9; WH=WM
    sph((mx+0.05,4.96,sz+0.65),(0.17,0.04,0.17),WH,16)
    tube("tors",[(mx-0.12,4.96,sz+0.05),(mx,4.96,sz+0.45)],0.09,WH)
    tube("lg1",[(mx-0.12,4.96,sz+0.05),(mx+0.28,4.96,sz-0.2),(mx+0.62,4.96,sz-0.7)],0.075,WH)
    tube("lg2",[(mx-0.12,4.96,sz+0.05),(mx-0.45,4.96,sz-0.3),(mx-0.85,4.96,sz-0.55)],0.075,WH)
    tube("am1",[(mx,4.96,sz+0.4),(mx+0.45,4.96,sz+0.28),(mx+0.7,4.96,sz+0.5)],0.06,WH)
    tube("am2",[(mx,4.96,sz+0.4),(mx-0.38,4.96,sz+0.45),(mx-0.6,4.96,sz+0.2)],0.06,WH)
    # door + arrow
    box("door",(sx+0.5,4.96,sz),(0.9,0.02,1.5),WH,0.0); box("door2",(sx+0.5,4.95,sz),(0.55,0.02,1.2),EW,0.0)
    box("ar1",(sx+2.0,4.96,sz),(1.2,0.02,0.22),WH,0.0)
    for s_ in (1,-1): box("ar2",(sx+2.55,4.96,sz+s_*0.17),(0.6,0.02,0.2),WH,0.0,rot=(0,s_*math.radians(40),0))
    # housing details: screws, conduit with a clamp, a hanging cable, dust line on the top edge
    MS=pm("screwM",(0.45,0.45,0.47),0.45,bumps=(('noise',300,0.4,None),))
    for sxx in (-3.3,3.3):
        for szz in (-1.0,1.0): cyl((sx+sxx,5.0,sz+szz*0.8),0.05,0.04,MS,rot=(math.radians(90),0,0),seg=12)
    cyl((sx+2.9,5.3,sz+3.5),0.09,7.0,pm("conduit",(0.55,0.55,0.55),0.5,bumps=(('noise',60,0.4,None),('noise',500,0.3,None))),seg=20)
    box("clamp",(sx+2.9,5.2,sz+1.6),(0.3,0.1,0.18),MS,0.02)
    tube("cable9",[(sx-3.0,5.2,sz+1.15),(sx-3.4,5.1,sz+2.2),(sx-3.2,5.2,sz+3.4)],0.03,pm("cableK2",(0.03,0.03,0.035),0.7))
    # coloured cubes in front of the wall (catch the green light)
    for (cx_,cy_,cz_,sz_,col) in ((-2.6,2.2,0.45,0.9,(0.85,0.12,0.1)),(-1.5,2.7,0.38,0.76,(0.12,0.3,0.85)),(2.1,2.4,0.5,1.0,(0.95,0.75,0.05)),(3.0,2.0,0.34,0.68,(0.9,0.4,0.05))):
        box("cb",(cx_,cy_,cz_),(sz_,sz_,sz_),mat("cubeC",col,0.75,noise=0.45,nscale=150),0.05,rot=(0,0,math.radians(15*cy_)))
    rr9=random.Random(3)
    for i in range(9):
        c=[(0.85,0.12,0.1),(0.12,0.3,0.85),(0.95,0.75,0.05),(0.2,0.6,0.25),(0.9,0.4,0.05)][i%5]; q=rr9.uniform(0.35,0.55)
        box("cb2_%d"%i,(rr9.uniform(-4.5,4.5),rr9.uniform(0.5,2.0),q/2),(q,q,q),mat("cubeC2",c,0.75,noise=0.5,nscale=150),0.03,rot=(0,0,rr9.uniform(0,3)))
    box("rug",(0.0,1.2,0.012),(9,5,0.02),pm("rugM",(0.22,0.2,0.18),0.95,bumps=(('noise',200,0.9,None),('noise',1400,0.6,None))),0.0)
    l=light('AREA',(sx,3.2,sz),700,(0.2,1.0,0.35),size=5.0); aim(l,(0,3.5,0.5))
    cp=lerp((0.4,-7.5,2.2),(0.4,-5.2,2.6),eo(U)); camera(cp,(0.0,4.0,2.4),lens=30,fstop=6.0)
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
