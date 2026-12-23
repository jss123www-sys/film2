# manhole covers (line B, 22.12.2026). Reuses the handshakes helper chain (street_set, house2, tree2, ground ...). No people.
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, Euler
XD=os.path.dirname(os.path.abspath(__file__)); HD=os.path.join(XD,'..','handshakes')
_h=open(os.path.join(HD,'scenes.py')).read()
_head=_h.split("\nif SCN==1:")[0].replace("XD=os.path.dirname(os.path.abspath(__file__)); FD=os.path.join(XD,'..','fish')","XD=%r; FD=os.path.join(XD,'..','fish')"%HD)
_tail=_h[_h.index("def clear_shadows2():"):]
exec(_head)
random.seed(5)
IRON=lambda n="iron",c=(0.07,0.065,0.06): pm(n,c,0.55,bumps=(('noise',90,0.35,None),('voro',400,0.25,None)),spec=0.6)
RUST=lambda n="rustR": pm(n,(0.075,0.065,0.06),0.8,bumps=(('noise',60,0.5,None),('noise',500,0.4,None)))
def brickmat(name="brickN"):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); br=nt.nodes.new("ShaderNodeTexBrick"); nz=nt.nodes.new("ShaderNodeTexNoise"); bp=nt.nodes.new("ShaderNodeBump"); mx=nt.nodes.new("ShaderNodeMix")
    br.inputs["Color1"].default_value=(0.42,0.16,0.10,1); br.inputs["Color2"].default_value=(0.30,0.12,0.08,1); br.inputs["Mortar"].default_value=(0.30,0.28,0.25,1)
    br.inputs["Scale"].default_value=1.0; br.inputs["Mortar Size"].default_value=0.05; br.inputs["Brick Width"].default_value=2.2; br.inputs["Row Height"].default_value=0.75; br.inputs["Bias"].default_value=0.2
    nz.inputs["Scale"].default_value=6.0; nz.inputs["Detail"].default_value=8.0
    sp=nt.nodes.new("ShaderNodeSeparateXYZ"); cb=nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(tc.outputs["Object"],sp.inputs[0])
    nt.links.new(sp.outputs[1],cb.inputs[0]); nt.links.new(sp.outputs[2],cb.inputs[1]); nt.links.new(cb.outputs[0],br.inputs["Vector"]); nt.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=0.6
    nt.links.new(br.outputs["Color"],mx.inputs[6]); nt.links.new(nz.outputs["Color"],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"],bp.inputs["Height"]); bp.inputs["Strength"].default_value=0.5; bp.inputs["Distance"].default_value=0.05; nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.9; return m
def grp(fn,loc=(0,0,0)):
    """build with fn() at the origin, parent everything new to an empty, return the empty"""
    before=set(bpy.data.objects); fn(); new=[o for o in bpy.data.objects if o not in before]
    e=bpy.data.objects.new("grp",None); S.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.location=loc; return e
def cover_round(r=0.3,th=None):
    th=th or r*0.055; M=IRON("ironR")
    cyl((0,0,0),r,th,M,seg=64)
    for i in range(1,4): cyl((0,0,th/2),r*(0.2+0.2*i),th*0.25,M,seg=64)
    for k in range(-3,4):
        box("rib",(0,k*r*0.2,th*0.7),(r*1.5*math.sqrt(max(0,1-(k*0.2)**2)),r*0.025,th*0.6),M,0.0)
    cyl((0,0,th/2+th*0.25),r*0.93,th*0.3,M,seg=64)
    for sx in (-1,1): box("pick",(sx*r*0.55,0,th*0.55),(r*0.16,r*0.045,th*0.8),pm("pickH",(0.01,0.01,0.01),0.9),0.0)
def cover_sq(a=0.3,th=None):
    th=th or a*0.17; M=IRON("ironS")
    box("sqc",(0,0,0),(a*2,a*2,th),M,th*0.15)
    for k in range(-4,5):
        box("sr",(0,k*a*0.2,th*0.55),(a*1.7,a*0.03,th*0.35),M,0.0); box("sr2",(k*a*0.2,0,th*0.55),(a*0.03,a*1.7,th*0.35),M,0.0)
def frame_round(r,z=0.0,w=None):
    w=w or r*0.22; cyl((0,0,z-0.01),r+w,0.02,RUST("frameR"),seg=64); cyl((0,0,z-0.012),r+r*0.04,0.022,pm("gapM",(0.005,0.005,0.005),0.9),seg=64)
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def sect_block(hole,half=True,size=(30,30,16),z0=-16,roundh=True,brick=True):
    """a cut-through block of asphalt over soil with a vertical shaft; the near half is cut away so the shaft shows"""
    sx,sy,sz=size
    asph=pm("asphB",(0.17,0.17,0.18),0.9,bumps=(('noise',200,0.5,None),('noise',900,0.4,None)))
    soil=pm("soilB",(0.28,0.18,0.10),0.95,bumps=(('noise',80,0.7,None),('noise',500,0.5,None)))
    box("asph",(0,0,-0.4),(sx,sy,0.8),asph,0.0); box("soil",(0,0,z0/2-0.8),(sx,sy,-z0-0.8),soil,0.0)
    # shaft wall: brick tube
    br=pm("brickW",(0.45,0.2,0.14),0.85,bumps=(('voro',60,0.8,None),('noise',300,0.3,None)))
    return asph,soil,br
def cutblock(roundh,R,depth=14,sq=False):
    """returns shaft liner (open on near side) built from segments; near half (y<0) removed"""
    br=brickmat()
    soil=pm("soilB",(0.16,0.11,0.07),0.97,bumps=(('noise',80,0.9,None),('noise',500,0.6,None),('voro',250,0.8,None)))
    asph=pm("asphB",(0.20,0.20,0.21),0.9,bumps=(('noise',200,0.1,None),('noise',900,0.08,None)))
    W=34
    # back half-block (y>=0) with the shaft
    box("soilB",(0,W/4+R*0.5,-depth/2-0.8),(W,W/2+R,depth),soil,0.0) if False else None
    n=40
    for i in range(n):
        a0=math.pi*i/n; a1=math.pi*(i+1)/n; am=(a0+a1)/2; w=2*R*math.sin((a1-a0)/2)+0.02
        if not sq:
            box("wl",((R+0.2)*math.cos(am),(R+0.2)*math.sin(am),-depth/2),(0.4,w,depth),br,0.0,rot=(0,0,am))
    if sq:
        box("w1",(0,R+0.2,-depth/2),(2*R+0.8,0.4,depth),br,0.0); box("w2",(R+0.2,R/2,-depth/2),(0.4,R,depth),br,0.0); box("w3",(-R-0.2,R/2,-depth/2),(0.4,R,depth),br,0.0)
    # soil behind and beside, asphalt cap, floor of shaft
    box("soilBack",(0,R+0.4+9,-0.9-(depth-0.9)/2),(W,18,depth-0.9),soil,0.0)
    box("soilL",(-(R+0.4+9),R/2,-depth/2),(18,R+0.4,depth),soil,0.0) if False else None
    box("soilL2",(-(R+0.4+9),2,-0.9-(depth-0.9)/2),(18,6+2*R,depth-0.9),soil,0.0); box("soilR2",((R+0.4+9),2,-0.9-(depth-0.9)/2),(18,6+2*R,depth-0.9),soil,0.0)
    box("cap",(0,R+6,-0.4),(W,2*R+12+0.4,0.8),mat("capM",(0.22,0.22,0.23),0.9),0.0); box("capL",(-(R+9),-0.0,-0.4),(18,2*R+0.8,0.8),asph,0.0) if False else None
    box("floorS",(0,0,-depth-0.2),(W,W,0.4),soil,0.0)
    lo=light('AREA',(0,6,22),12000,(1.0,0.97,0.9),size=14.0); aim(lo,(0,6,0))
    ST=pm("steelR",(0.3,0.3,0.32),0.35,spec=0.8)
    for k in range(5): cyl((0,R-0.05,-2.0-k*2.6),0.16,1.4,ST,rot=(0,math.radians(90),0),seg=12); 
    cyl((0.0,R+1.5,-depth+1.3),1.25,3.2,pm("pipeC",(0.30,0.29,0.27),0.85,bumps=(('noise',60,0.5,None),)),rot=(math.radians(90),0,0),seg=32)
    cyl((0.0,R+0.1,-depth+1.3),1.0,0.3,pm("pipeD",(0.01,0.01,0.01),0.9),rot=(math.radians(90),0,0),seg=32)
    box("gravel",(0,R+6,-1.4),(W,2*R+12+0.4,1.2),pm("gravM",(0.38,0.36,0.33),0.95,bumps=(('voro',90,0.15,None),)),0.0)
def road_cover(x,y,r=0.3,sq=False):
    if sq: grp(lambda:cover_sq(r),(x,y,0.025)); 
    else:
        grp(lambda:cover_round(r),(x,y,0.025)); grp(lambda:frame_round(r),(x,y,0.01))
def lite(): 
    S2=light('SUN',(0,0,10),9.0,(1.0,0.92,0.78)); S2.rotation_euler=(math.radians(55),0,math.radians(-35))
eo=globals().get("eo") or (lambda x: x*x*(3-2*x))
# ---------------------------------------------------------------- scenes
if SCN in (1,9,5,6):                   # the real street. 1 hero, 9 end, 5 rolling, 6 drop-in
    nodesk(); car=lambda *a,**k:None; tree2=lambda *a,**k:None; street_set(); world((0.62,0.74,0.92),2.4)
    rr_=random.Random(8)
    for i in range(26): box('tar',(rr_.uniform(-6,6),rr_.uniform(-2.8,2.8),0.003),(rr_.uniform(0.3,1.6),0.012,0.006),pm('tarM',(0.02,0.02,0.02),0.5),0.0,rot=(0,0,rr_.uniform(-0.4,0.4)))
    if SCN==1:
        road_cover(1.0,-1.6); camera(lerp((-0.3,-1.6,0.19),(0.2,-1.6,0.24),eo(U)),(1.0,-1.6,0.03),36,9.0)
    elif SCN==9:
        road_cover(1.0,-1.6); camera(lerp((2.9,-1.6,0.45),(2.4,-1.6,0.35),eo(U)),(1.0,-1.6,0.02),34,9.0)
    elif SCN==5:
        # a heavy round cover rolled on its edge along the road
        x=lerp((-1.8,0,0),(3.4,0,0),eo(U))[0]; r=0.3; ang=-x/r
        e=grp(lambda:(cover_round(r),)); e.rotation_mode='XYZ'
        e.matrix_world=Matrix.Translation((x,-1.6,r))@Matrix.Rotation(ang,4,'Y')@Matrix.Rotation(math.pi/2,4,'X')
        # open hole it left behind (dark)
        cyl((-2.0,-1.6,0.03),r*1.02,0.02,pm("hole",(0.003,0.003,0.003),0.9),seg=48)
        camera(lerp((-0.5,-3.4,0.45),(1.6,-3.2,0.5),eo(U)),(x,-1.6,0.3),36,2.2)
    else:
        r=0.3; road_cover(-0.45,-1.6,r,sq=True)
        # round cover lowers onto its opening in whatever angle; square stays crooked above its opening
        z=lerp((0.9,),(0.03,),eo(min(1,U*1.6)))[0]; spin=U*4.0
        cyl((0.55,-1.6,0.03),r*1.02,0.02,pm("hole2",(0.003,0.003,0.003),0.9),seg=48)
        e=grp(lambda:cover_round(r),(0.55,-1.6,z)); e.rotation_euler=(0,0,spin)
        camera(lerp((0.05,-2.9,2.2),(0.05,-2.6,1.9),eo(U)),(0.05,-1.6,0.05),26,3.0)
elif SCN==7:                           # a UK-style pavement: rectangular covers
    nodesk(); world((0.55,0.66,0.85),2.2)
    ground(60,8,0.0,(0.08,0.08,0.09),0.9,name="road7"); 
    box("paving",(0,4.5,0.03),(60,4.0,0.06),pm("pavB",(0.30,0.29,0.27),0.9,bumps=(('noise',250,0.3,None),('noise',900,0.25,None))),0.0)
    for xj in range(-50,50): box('fj',(xj*0.6,4.5,0.062),(0.012,4.0,0.004),pm('fjM',(0.12,0.12,0.12),0.9),0.0)
    for yj in range(0,7): box('fj2',(0,2.8+yj*0.6,0.062),(60,0.012,0.004),pm('fjM2',(0.12,0.12,0.12),0.9),0.0)
    box("kerb",(0,2.45,0.05),(60,0.25,0.12),PM((0.6,0.58,0.55),"kerbM"),0.0)
    for i,(x,y) in enumerate(((0.4,3.6),(-1.4,4.6),(2.2,5.1))):
        e=grp(lambda:cover_sq(0.28),(x,y,0.08)); e.scale=(1.0,0.75 if i!=1 else 0.5,1.0); e.rotation_euler=(0,0,0.0)
    rr=random.Random(3)
    for i,x in enumerate(range(-12,14,5)): house2(x,12,4.4,4.0,4.2,[(0.55,0.25,0.18),(0.5,0.22,0.16),(0.58,0.3,0.22)][i%3],roof=(0.12,0.12,0.14),seed=i+7)
    lite(); camera(lerp((-2.4,2.0,0.55),(-0.6,2.2,0.7),eo(U)),(0.6,4.4,0.1),32,5.0)
elif SCN in (2,8,3):                   # cutaway sections (units 1=10 cm): famous answer, square falls through, the lip
    nodesk(); world((0.45,0.45,0.47),1.2)
    if SCN==3:
        R=3.1; cutblock(False,R,sq=True)
        a=3.05; k=eo(min(1,max(0,(U-0.25)/0.55))); s=min(1,U/0.25)
        tilt=lerp((0,),(1.25,),eo(s))[0]; zc=lerp((6.0,),(-9.0,),k)[0]; rot=lerp((0,),(2.2,),k)[0]
        e=grp(lambda:cover_sq(a),(0,0,0)); e.rotation_euler=(tilt,rot*0.3,0.78+0.4*k); e.location=(0,0.0+0.5*k,zc)
        box("lipF",(0,-R-0.3,0.05),(2*R+4,0.7,0.2),RUST("rustF"),0.0) if False else None
        l=light('AREA',(0,-9,9),9000,(1.0,0.9,0.75),size=8.0); aim(l,(0,1,-2))
        l=light('AREA',(0,8,12),5000,(0.8,0.85,1.0),size=8.0); aim(l,(0,0,-6)); l=light('AREA',(0,-16,8),6000,(1.0,0.95,0.9),size=10.0); aim(l,(0,0,-1))
        camera(lerp((0,-17,6),(2,-15,4),eo(U)),(0,1,-4.5),34,6.0)
    elif SCN==2:
        R=3.0; cutblock(True,R)
        cyl((0,0,-0.12),3.55,0.3,RUST("ledge"),seg=64)
        e=grp(lambda:cover_round(3.3),(0,0,0.0)); e.location=(0,0,0.0+0.12*(1-eo(min(1,U*2))))
        l=light('AREA',(0,-9,9),9000,(1.0,0.9,0.75),size=8.0); aim(l,(0,1,-2))
        l=light('AREA',(0,8,12),5000,(0.8,0.85,1.0),size=8.0); aim(l,(0,0,-6)); l=light('AREA',(0,-16,8),6000,(1.0,0.95,0.9),size=10.0); aim(l,(0,0,-1))
        camera(lerp((0,-16,5),(1.5,-14,3.5),eo(U)),(0,1,-3.5),34,6.0)
    else:
        # the lip: a SQUARE cover resting on a ledge inside a square hole (cover bigger than the opening)
        R=2.7; cutblock(False,R,sq=True)
        box("ledgeS",(0,R/2,-0.3),(2*R+2.2,R+1.2,0.5),RUST("ledgeS"),0.0)
        e=grp(lambda:cover_sq(3.0),(0,0,0.0)); e.location=(0,0.5,0.15)
        l=light('AREA',(0,-9,9),9000,(1.0,0.9,0.75),size=8.0); aim(l,(0,1,-2))
        l=light('AREA',(0,8,12),5000,(0.8,0.85,1.0),size=8.0); aim(l,(0,0,-6)); l=light('AREA',(0,-16,8),6000,(1.0,0.95,0.9),size=10.0); aim(l,(0,0,-1))
        camera(lerp((0,-14,3.5),(1.0,-12,2.5),eo(U)),(0,1,-2.0),34,6.0)
elif SCN==4:                           # top view: calipers measure the width of a circle and of a square while turning
    nodesk(); world((0.62,0.74,0.92),2.2); ground(40,40,0,(0.17,0.165,0.16),0.9,name="r4",bump=0.5)
    R=3.0; cover=grp(lambda:cover_round(R),(-4.4,0,0.2)); sq=grp(lambda:cover_sq(R),(4.4,0,0.2))
    a=U*math.pi*0.9; sq.rotation_euler=(0,0,a)
    YEL=emat("calY",(1.0,0.8,0.1),4.0)
    # circle: constant width 2R in any direction
    d=Vector((math.cos(a),math.sin(a),0))
    for s_ in (-1,1): box("cb",Vector((-4.4,0,0.5))+d*s_*R,(0.12,2*R+3,0.1),YEL,0.0,rot=(0,0,a))
    h=R*(abs(math.cos(a))+abs(math.sin(a)))
    for s_ in (-1,1): box("sb",Vector((4.4,0,0.5))+d*s_*h,(0.12,2*R+3,0.1),YEL,0.0,rot=(0,0,a))
    lite(); camera((0,-1.2,22),(0,0,0),34,8.0)
    S.camera.rotation_euler=(0,0,0); 
else: raise SystemExit("unknown SCN")
exec(_tail)
