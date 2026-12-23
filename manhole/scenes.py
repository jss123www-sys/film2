# manhole covers (line B, 22.12.2026). Reuses the handshakes helper chain (street_set, house2, tree2, ground ...). No people.
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, Euler
XD=os.path.dirname(os.path.abspath(__file__)); MD=XD; HD=os.path.join(XD,'..','handshakes')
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
def wenv(top=(0.45,0.62,0.95),hor=(0.85,0.85,0.85),bot=(0.25,0.24,0.22),es=1.2):
    nt=S.world.node_tree; bg=nt.nodes["Background"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); mr=nt.nodes.new("ShaderNodeMapRange"); cr=nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"],sp.inputs[0]); nt.links.new(sp.outputs[2],mr.inputs[0])
    mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; mr.inputs[3].default_value=0; mr.inputs[4].default_value=1
    nt.links.new(mr.outputs[0],cr.inputs[0])
    cr.color_ramp.elements[0].position=0.40; cr.color_ramp.elements[0].color=(*bot,1); cr.color_ramp.elements[1].position=0.78; cr.color_ramp.elements[1].color=(*top,1)
    e=cr.color_ramp.elements.new(0.52); e.color=(*hor,1)
    nt.links.new(cr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=es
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
# ---------------------------------------------------------------- V3 helpers (23.12)
def tor(loc,R,r,m,rot=(0,0,0),seg=56,rs=18):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=seg,minor_segments=rs)
    o=bpy.context.active_object; o.location=loc; o.rotation_euler=rot; bpy.ops.object.shade_smooth()
    return put(o,m)
def tri_prism(Rc,th,m,loc=(0,0,0),rot=(0,0,0),a0=90):
    bm=bmesh.new(); pts=[(Rc*math.cos(math.radians(a0+120*i)),Rc*math.sin(math.radians(a0+120*i))) for i in range(3)]
    lo=[bm.verts.new((x,y,-th/2)) for x,y in pts]; hi=[bm.verts.new((x,y,th/2)) for x,y in pts]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(3): bm.faces.new((lo[i],lo[(i+1)%3],hi[(i+1)%3],hi[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new("tri"); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("tri",me); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    return put(o,m)
def cover_tri(Rc,th=None):
    th=th or Rc*0.1; M=IRON("ironT")
    tri_prism(Rc,th,M)
    tri_prism(Rc*0.78,th*0.4,M,loc=(0,0,th*0.6))
    for k in range(3): box("trb",(0,0,th*0.6),(Rc*1.0,Rc*0.05,th*0.5),M,0.0,rot=(0,0,math.radians(30+120*k+90)))
def sprite(name,loc,w,png,es=3.0,rot=None):
    bpy.ops.mesh.primitive_plane_add(size=1.0); o=bpy.context.active_object; o.scale=(w,w,1); o.location=loc
    o.rotation_euler=rot if rot is not None else S.camera.rotation_euler
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    im=nt.nodes.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(os.path.join(MD,png)); im.extension='CLIP'
    em=nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value=es; tr=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader"); out=nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(im.outputs["Color"],em.inputs[0]); nt.links.new(im.outputs["Alpha"],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
    o.data.materials.append(m); o.visible_shadow=False; return o
def MET(name,col,rough=0.3,metal=1.0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough; return m
GOLD=lambda n="gold": MET(n,(0.95,0.68,0.20),0.22)
def coin(loc,r,h,rot=(0,0,0),name='gold'):
    o=cyl(loc,r,h,GOLD(name),rot=rot,seg=64)
    for p in o.data.polygons: p.use_smooth=False
    return o
STEEL=lambda n="steelP": MET(n,(0.62,0.63,0.66),0.28)
def pipe_seg(loc,Ro,Ri,L,m,rot=(0,0,0)):
    cyl(loc,Ro,L,m,rot=rot,seg=48)
def tire(loc,R=0.22,r=0.085,rot=(math.radians(90),0,0)):
    tor(loc,R-r*0.2,r,pm("tireM",(0.015,0.015,0.016),0.85,bumps=(('noise',300,0.3,None),)),rot=rot)
    cyl(loc,R-r*1.15,r*1.2,STEEL("rimM"),rot=rot,seg=40)
    cyl(loc,R*0.28,r*1.5,pm("hubM",(0.55,0.55,0.57),0.3),rot=rot,seg=24)
# ---------------------------------------------------------------- scenes
if SCN in (1,9,5):                   # the real street. 1 hero, 9 end, 5 rolling, 6 drop-in
    nodesk(); car=lambda *a,**k:None; tree2=lambda *a,**k:None; street_set(); world((0.62,0.74,0.92),2.4)
    rr_=random.Random(8)
    for i in range(26): box('tar',(rr_.uniform(-6,6),rr_.uniform(-2.8,2.8),0.003),(rr_.uniform(0.3,1.6),0.012,0.006),pm('tarM',(0.02,0.02,0.02),0.5),0.0,rot=(0,0,rr_.uniform(-0.4,0.4)))
    if SCN==1:
        road_cover(1.0,-1.6); lite(); camera(lerp((-0.35,-1.6,0.42),(0.15,-1.6,0.50),eo(U)),(1.0,-1.6,0.02),34,7.0)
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
elif SCN==6:                           # top view: round cover always sits; square one overhangs unless turned to match
    nodesk(); wenv(); ground(40,40,0,(0.22,0.215,0.21),0.9,name="r6",bump=0.5); S.view_settings.exposure=-0.1
    R=2.4
    for y,sq in ((4.0,False),(-4.0,True)):
        if sq: box("holeS",(0,y,0.05),(2*R*0.98,2*R*0.98,0.1),pm("holeSM",(0.002,0.002,0.002),0.9),0.0); grp(lambda:box("frS",(0,0,0),(2*R*1.25,2*R*1.25,0.06),RUST("frameS6"),0.0),(0,y,0.02))
        else: cyl((0,y,0.05),R*0.98,0.1,pm("holeRM",(0.002,0.002,0.002),0.9),seg=64); grp(lambda:frame_round(R),(0,y,0.02))
    dr=eo(min(1,U/0.6)); grp(lambda:cover_round(R*0.97),(0,4.0,lerp((1.6,),(0.18,),dr)[0]+0.05)).rotation_euler=(0,0,U*3.6)
    st=eo(min(1,U/0.45)); tt=eo(min(1,max(0,(U-0.55)/0.25))); ld=eo(min(1,max(0,(U-0.78)/0.2)))
    zs=lerp((1.6,),(0.62,),st)[0]; zs=lerp((zs,),(0.25,),ld)[0]
    grp(lambda:cover_sq(R*0.97),(0,-4.0,zs+0.05)).rotation_euler=(0,0,lerp((math.radians(42),),(0,),tt)[0])
    lite(); camera((0,-1.5,17.5),(0,0.0,0),34,9.0)
elif SCN==17:                          # end: the same round things, pulling back
    nodesk(); wenv((0.42,0.46,0.55),(0.75,0.70,0.66),(0.05,0.05,0.06),0.7); S.view_settings.exposure=-0.3
    ground(40,40,0,(0.07,0.072,0.08),0.4,name="r17",bump=0.1)
    grp(lambda:cover_round(0.62),(0.0,0.1,0.03)); 
    coin((-0.78,-0.62,0.23),0.23,0.05,rot=(math.radians(90),0,math.radians(58)))
    coin((-0.52,-0.95,0.012),0.15,0.025,name="gold2")
    tire((0.85,-0.45,0.34),R=0.34,r=0.12,rot=(math.radians(90),0,math.radians(-28)))
    cyl((-0.65,1.35,0.26),0.26,1.0,STEEL("pipeP"),rot=(math.radians(90),0,0),seg=56); cyl((-0.65,0.855,0.26),0.205,0.02,pm("pipeIn",(0.003,0.003,0.003),0.9),rot=(math.radians(90),0,0),seg=56)
    TKR=MET("tankR",(0.70,0.08,0.05),0.25,0.6)
    cyl((0.78,1.55,0.36),0.36,0.95,TKR,rot=(0,math.radians(90),math.radians(-8)),seg=48)
    for sx in (-1,1): sph((0.78+sx*0.475*math.cos(math.radians(8)),1.55-sx*0.475*math.sin(math.radians(8)),0.36),(0.20,0.36,0.36),TKR,32)
    l=light('AREA',(-4,-5,6),4200,(1.0,0.92,0.80),size=4.0); aim(l,(0,0.5,0.2)); l=light('AREA',(5,3,4),2600,(0.7,0.8,1.0),size=3.0); aim(l,(0,0.5,0.2)); l=light('AREA',(0,-6,3),900,(1,1,1),size=6.0); aim(l,(0,0.5,0.2))
    camera(lerp((0.1,-4.0,1.6),(0.3,-6.2,2.6),eo(U)),(0.0,0.45,0.25),34,5.6)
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
        camera(lerp((0,-17,0.6),(2,-15,0.2),eo(U)),(0,1,-4.5),34,6.0)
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
# ---------------------------------------------------------------- V3 scenes
elif SCN==10:                          # hook: round things of everyday life, dark studio still life
    nodesk(); wenv((0.42,0.46,0.55),(0.75,0.70,0.66),(0.05,0.05,0.06),0.7); S.view_settings.exposure=-0.3
    ground(40,40,0,(0.07,0.072,0.08),0.4,name="r10",bump=0.1)
    grp(lambda:cover_round(0.62),(0.0,0.1,0.03)); 
    coin((-0.78,-0.62,0.23),0.23,0.05,rot=(math.radians(90),0,math.radians(58)))
    coin((-0.52,-0.95,0.012),0.15,0.025,name="gold2")
    tire((0.85,-0.45,0.34),R=0.34,r=0.12,rot=(math.radians(90),0,math.radians(-28)))
    cyl((-0.65,1.35,0.26),0.26,1.0,STEEL("pipeP"),rot=(math.radians(90),0,0),seg=56); cyl((-0.65,0.855,0.26),0.205,0.02,pm("pipeIn",(0.003,0.003,0.003),0.9),rot=(math.radians(90),0,0),seg=56)
    TKR=MET("tankR",(0.70,0.08,0.05),0.25,0.6)
    cyl((0.78,1.55,0.36),0.36,0.95,TKR,rot=(0,math.radians(90),math.radians(-8)),seg=48)
    for sx in (-1,1): sph((0.78+sx*0.475*math.cos(math.radians(8)),1.55-sx*0.475*math.sin(math.radians(8)),0.36),(0.20,0.36,0.36),TKR,32)
    l=light('AREA',(-4,-5,6),4200,(1.0,0.92,0.80),size=4.0); aim(l,(0,0.5,0.2)); l=light('AREA',(5,3,4),2600,(0.7,0.8,1.0),size=3.0); aim(l,(0,0.5,0.2)); l=light('AREA',(0,-6,3),900,(1,1,1),size=6.0); aim(l,(0,0.5,0.2))
    camera(lerp((0.0,-4.4,1.7),(0.1,-4.0,1.6),eo(U)),(0.0,0.45,0.25),34,5.6)
elif SCN==11:                          # a triangular cover must be turned to match its triangular hole (top view)
    nodesk(); wenv(); ground(40,40,0,(0.22,0.215,0.21),0.9,name="r11",bump=0.5); S.view_settings.exposure=-0.1
    Rc=3.4
    tri_prism(Rc*1.28,0.08,RUST("frameT"),loc=(0,0,0.04))
    tri_prism(Rc*1.02,0.1,pm("holeT",(0.002,0.002,0.002),0.9),loc=(0,0,0.06))
    t=eo(min(1,U/0.5)); d=eo(min(1,max(0,(U-0.55)/0.4)))
    ang=lerp((math.radians(38),),(0,),t)[0]
    e=grp(lambda:cover_tri(Rc*0.97),(0,0,lerp((1.3,),(0.2,),d)[0]+0.14)); e.rotation_euler=(0,0,ang)
    lite(); camera((0,-2.2,15.5),(0,0.3,0),34,9.0)
elif SCN in (12,13):                   # stress: a press loads the cover; heat shows where the stress goes
    nodesk(); wenv(); ground(40,40,0,(0.22,0.215,0.21),0.9,name="r12",bump=0.5); S.view_settings.exposure=-0.1
    R=3.0; k=eo(min(1,U*1.3)); zp=lerp((4.5,),(0.62,),k)[0]
    DS=MET("pressS",(0.30,0.31,0.34),0.30)
    if SCN==12:
        grp(lambda:box("fr",(0,0,0),(2*R*1.18,2*R*1.18,0.06),RUST("frameS"),0.0),(0,0,0.03)); cover=grp(lambda:cover_sq(R),(0,0,0.25)); corners=[(sx*R,sy*R) for sx in (-1,1) for sy in (-1,1)]
    else:
        grp(lambda:frame_round(R),(0,0,0.03)); cover=grp(lambda:cover_round(R),(0,0,0.25))
    grp(lambda:box("blk",(0,0,0),(2.4,2.4,1.0),DS,0.12),(0,0,zp+0.5)); grp(lambda:cyl((0,0,0),0.65,2.6,DS,seg=32),(0,0,zp+2.3))
    lite(); camera((0,-9.4,10.6),(0,0.3,0.2),34,11.0)
    es=5.0*k; sz=lerp((1.0,),(2.8,),k)[0]
    if SCN==12:
        for (x,y) in corners: sprite("hot",(x,y,0.78),sz,"blob.png",es,rot=(0,0,0))
    else:
        sprite("ringh",(0,0,0.70),2*R*1.04,"ring.png",es*0.45,rot=(0,0,0))
elif SCN==14:                          # pressure vessel and pipe: round, no corners
    nodesk(); wenv(es=1.0); ground(60,40,0,(0.20,0.19,0.18),0.95,name="r14",bump=0.4); S.view_settings.exposure=-0.9
    box("wall14",(0,6.5,2.0),(40,0.4,6.0),pm("wallC",(0.40,0.38,0.35),0.9,bumps=(('noise',200,0.2,None),)),0.0)
    TK=MET("tankW",(0.70,0.71,0.72),0.32)
    cyl((-0.3,3.6,1.55),1.45,5.2,TK,rot=(0,math.radians(90),0),seg=64)
    for sx in (-1,1): sph((-0.3+sx*2.6,3.6,1.55),(0.7,1.45,1.45),TK,48)
    for sx in (-1.4,1.0): box("saddle",(sx,3.6,0.35),(0.5,2.4,0.7),STEEL("sadl"),0.05)
    for sx in (-2.0,-0.3,1.4): tor((sx,3.6,1.55),1.45,0.04,STEEL("band"),rot=(0,math.radians(90),0))
    PP=MET("pipeS",(0.50,0.51,0.54),0.34)
    cyl((0.3,0.2,0.95),0.78,3.4,PP,rot=(math.radians(90),0,0),seg=64); cyl((0.3,-1.52,0.95),0.64,0.04,pm("pipeIn",(0.003,0.003,0.003),0.9),rot=(math.radians(90),0,0),seg=64)
    tor((0.3,-1.5,0.95),0.70,0.07,PP,rot=(math.radians(90),0,0))
    es=3.0*eo(min(1,U*1.6)); sprite("ringp",(0.3,-1.6,0.95),1.72,"ring.png",es,rot=(math.radians(90),0,0))
    lite(); camera(lerp((-0.6,-6.2,1.3),(0.1,-6.0,1.2),eo(U)),(0.3,0.5,1.1),35,7.0)
elif SCN==15:                          # coin slot: the round coin slides in, the square one jams
    nodesk(); wenv((0.30,0.32,0.38),(0.55,0.52,0.50),(0.04,0.04,0.05),0.7); S.view_settings.exposure=-0.2
    PL=pm("panelV",(0.05,0.055,0.07),0.4,spec=0.8,bumps=(('noise',150,0.1,None),))
    box("panel",(0,2.0,1.4),(4.4,0.4,4.4),PL,0.1); box("plate",(0,1.76,1.4),(3.6,0.05,3.6),MET("plateM",(0.45,0.46,0.50),0.35),0.03)
    for sx in (-0.95,0.95): box("bez",(sx,1.74,1.4),(0.5,0.03,1.15),MET("bezM",(0.10,0.10,0.11),0.4),0.03)
    for sx in (-0.95,0.95): box("slot",(sx,1.72,1.4),(0.09,0.02,0.85),pm("slotB",(0.002,0.002,0.002),0.9),0.0)
    GD=GOLD("gold"); t=eo(U)
    cz=lerp((2.6,),(1.55,),t)[0]; coin((-0.95,1.58,cz),0.40,0.06,rot=(math.radians(90),math.radians(90),0))
    box("sqcoin",(0.95,1.58,lerp((2.7,),(2.14,),eo(min(1,U*1.4)))[0]),(0.72,0.06,0.72),GD,0.015,rot=(0,math.radians(32),0))
    l=light('AREA',(-3,-5,5),1800,(1.0,0.93,0.82),size=4.0); aim(l,(0,1.7,1.5)); l=light('AREA',(4,-4,3),800,(0.8,0.85,1.0),size=4.0); aim(l,(0,1.7,1.3))
    camera(lerp((0,-4.6,1.4),(0.3,-4.3,1.45),eo(U)),(0,1.6,1.5),36,5.0)
elif SCN==16:                          # a square wheel bumps its axle up and down, a round wheel keeps it level (axle trail shown)
    nodesk(); wenv(es=1.1); ground(60,40,0,(0.30,0.24,0.17),0.97,name="r16",bump=0.6); S.view_settings.exposure=-0.5
    a=0.26; Lq=2*a; smax=0.62*2.0; trav=eo(U)*smax
    WH=pm("wheelQ",(0.07,0.07,0.08),0.85); YEL=emat("trailY",(1.0,0.78,0.1),3.0)
    def axle_h(s,sq):
        if not sq: return a
        k=int(s//Lq); tt=(s-k*Lq)/Lq; return a*math.sqrt(2)*math.cos((tt-0.5)*math.pi/2)
    def lane(y,sq):
        s=trav; k=int(s//Lq); tt=(s-k*Lq)/Lq
        ang=-(k*math.pi/2+tt*math.pi/2) if sq else -s/a; x=-0.62+s; ax=axle_h(s,sq)
        if sq: box("sw",(x,y,ax),(2*a,0.12,2*a),WH,0.012,rot=(0,ang,0))
        else:
            cyl((x,y,a),a,0.12,WH,rot=(math.radians(90),0,0),seg=64)
            for q in (0,1): box("spk",(x,y-0.065,a),(2*a*0.92,0.02,0.03),pm("spokeM",(0.6,0.6,0.62),0.4),0.0,rot=(0,ang+q*math.pi/2,0))
        sph((x,y-0.1,ax),(0.05,0.05,0.05),YEL,16)                      # axle marker
        n=int(smax/0.035)
        for i in range(n+1):
            ss=i*0.035; sph((-0.62+ss,y-0.1,axle_h(ss,sq)),(0.016,0.016,0.016),YEL,8)
    lane(-0.6,True); lane(3.0,False)
    lite(); camera((0.35,-4.0,2.5),(0.35,1.2,0.25),32,9.0)
else: raise SystemExit("unknown SCN")
exec(_tail)
