# XL energy drink ("כמה פחיות אקסל יהרגו אתכם?"), line B, 16.12.2026. Built on the coffee video (caffeine/): same desk set,
# lights, finish pass, heart and monitor; new: gym set, energy cans 250/500 ml (no brand logo), school desk with three drinks, scale.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler
XD=os.path.dirname(os.path.abspath(__file__)); FD=os.path.join(XD,'..','fivesec')
_f=open(os.path.join(FD,'scenes.py')).read()
_h=_f.split("\n# ---------------- scenes ----------------")[0].replace("FD=os.path.dirname(os.path.abspath(__file__))","FD=%r"%FD)
exec(_h)
GLOSS_OK=GLOSS_OK+("canAl","canS","fizz","mirr","rubber","soda","ice","straw","scaleG","lcdS")
random.seed(9)
TV=float(os.environ.get("TV","-1"))
def ss2(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
# ---------------- cans ----------------
AL=pm("canAl",(0.86,0.87,0.89),0.18,bumps=(('noise',300,0.02,None),)); AL.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=1.0
def sleeve_mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; L=nt.links.new
    b.inputs["Metallic"].default_value=0.7; b.inputs["Roughness"].default_value=0.24; b.inputs["Coat Weight"].default_value=0.5
    tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0])
    # diagonal coordinate: height + a little of the angle round the can, so the red band slants
    at=nt.nodes.new("ShaderNodeMath"); at.operation='ARCTAN2'; L(sp.outputs["Y"],at.inputs[0]); L(sp.outputs["X"],at.inputs[1])
    dg=nt.nodes.new("ShaderNodeMath"); dg.operation='MULTIPLY_ADD'; dg.inputs[1].default_value=0.05; L(at.outputs[0],dg.inputs[0]); L(sp.outputs["Z"],dg.inputs[2])
    hz=nt.nodes.new("ShaderNodeMath"); hz.operation='DIVIDE'; L(dg.outputs[0],hz.inputs[0]); hz.inputs[1].default_value=1.0
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation='CONSTANT'; e=cr.color_ramp.elements
    BL=(0.26,0.38,0.88); BL2=(0.45,0.58,0.95); RD=(0.85,0.06,0.07); WH=(0.95,0.95,0.97)
    e[0].position=0.0; e[0].color=(*BL,1); e[1].position=0.62; e[1].color=(*WH,1)
    for p,c in ((0.635,RD),(0.75,WH),(0.765,BL2)): ee=e.new(p); ee.color=(*c,1)
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=0.0; mr.inputs["From Max"].default_value=1.0; L(dg.outputs[0],mr.inputs[0])
    nt.links.new(mr.outputs[0],cr.inputs[0])
    # soft vertical shading on the blue (lighter at the top), like the real can
    g=nt.nodes.new("ShaderNodeMix"); g.data_type='RGBA'; g.blend_type='MULTIPLY'; g.inputs[0].default_value=1.0
    gr=nt.nodes.new("ShaderNodeMapRange"); gr.inputs["To Min"].default_value=0.8; gr.inputs["To Max"].default_value=1.12; L(sp.outputs["Z"],gr.inputs[0])
    cb=nt.nodes.new("ShaderNodeCombineXYZ"); [L(gr.outputs[0],cb.inputs[k]) for k in range(3)]
    L(cr.outputs[0],g.inputs[6]); L(cb.outputs[0],g.inputs[7]); L(g.outputs[2],b.inputs["Base Color"])
    return m
SLV=sleeve_mat("canS")
def ecan(name,loc,big=False,rot=(0,0,0),open_=False,s=1.0):
    """250 ml (0.33 wide, 1.12 high: real 53x134 mm) or 500 ml (0.33 wide, 1.68 high: real 66x168 mm, scaled)."""
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=rot
    r=0.27 if not big else 0.33; h=1.34 if not big else 1.68; root.scale=(s,s,s)
    b=lathe_m(name+"b",[(0,0.0),(0,r*0.78),(0.04,r*0.95),(0.09,r),(h-0.1,r),(h-0.03,r*0.86),(h,r*0.84),(h+0.01,r*0.76),(h-0.02,r*0.72)],AL,seg=48); b.parent=root
    sl=lathe_m(name+"s",[(0.14,r+0.003),(h-0.14,r+0.003)],SLV,seg=48,close=False); sl.parent=root; sl.scale=(1,1,1)
    sl.data.transform(Matrix.Diagonal((1,1,1/h,1))); sl.scale=(1,1,h)
    t=box(name+"tab",(0.06,0,h+0.012),(0.24,0.11,0.012),AL,0.004); t.parent=root
    if open_:
        o=box(name+"hole",(-0.10,0,h-0.005),(0.13,0.10,0.02),pm(name+"hm",(0.02,0.02,0.02),0.5),0.02); o.parent=root
    return root
# ---------------- gym set ----------------
def gym():
    rub=pm("rubber",(0.07,0.075,0.08),0.85,bumps=(('voro',90,0.25,None),('noise',300,0.2,None)))
    for i in range(-4,5):
        for j in range(-2,5): box("tile",(i*2.0,j*2.0,-0.06),(1.98,1.98,0.12),rub,0.01)
    wall=pm("gymwall",(0.20,0.22,0.25),0.75,bumps=(('noise',30,0.1,None),))
    box("gwall",(0,9.0,4),(20,0.3,8),wall,0.02); box("gband",(0,8.83,2.2),(20,0.04,0.5),pm("gband",(0.95,0.45,0.05),0.5),0.01)
    box("mirr",(0,8.8,4.6),(14,0.05,3.2),pm("mirr",(0.9,0.92,0.95),0.03),0.0).data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=1.0
    iron=pm("iron",(0.08,0.085,0.09),0.35,coat=0.3,bumps=(('noise',80,0.08,None),))
    # dumbbell rack along the wall
    frame=pm("rackm",(0.12,0.12,0.13),0.45); box("rack1",(0,7.6,0.9),(9,1.2,0.12),frame,0.03); box("rack2",(0,7.9,1.6),(9,1.0,0.12),frame,0.03)
    for x in (-4.4,4.4): box("rleg",(x,7.7,0.8),(0.15,1.4,1.6),frame,0.02)
    for k in range(9):
        x=-3.8+k*0.95; r=0.16+0.015*k
        for z,y in ((1.06,7.6),(1.76,7.9)):
            cyl((x,y,z+r),0.04,0.55,STEEL,rot=(0,math.pi/2,0))
            for dx in (-0.2,0.2): cyl((x+dx,y,z+r),r,0.14,iron,rot=(0,math.pi/2,0),seg=6)
    # bench
    pad=pm("pad",(0.08,0.08,0.09),0.55,bumps=(('noise',120,0.1,None),)); box("bench",(2.6,2.2,0.75),(1.2,3.4,0.25),pad,0.1)
    for y in (1.0,3.4): box("bleg",(2.6,y,0.35),(0.9,0.15,0.7),frame,0.02)
    # a kettlebell and a towel by the bench
    lathe_m("kb",[(0,0.0),(0,0.32),(0.2,0.42),(0.45,0.40),(0.7,0.22),(0.72,0.0)],iron,loc=(-2.4,1.6,0))
    bpy.ops.mesh.primitive_torus_add(location=(-2.4,1.6,0.82),major_radius=0.2,minor_radius=0.05,rotation=(math.pi/2,0,0)); put(bpy.context.object,iron)
    l=light('AREA',(-5,-4,7),2600,(1,0.92,0.82),size=5); aim(l,(0,1,1.2))
    l=light('AREA',(5,-3,3),700,(0.7,0.82,1.0),size=5); aim(l,(0,1,1.2))
    l=light('AREA',(0,6,7),1200,(1,0.8,0.6),size=6); aim(l,(0,0,1.2))
def drinker(u,can_big=True):
    """a hand lifts a big can and tips it as if drinking (the drinker is just off frame, top right)"""
    lift=ss2(u/0.35); tip=ss2((u-0.30)/0.35)
    c=Vector((0.2,0.2,0.0+2.0*lift)); rot=(0,math.radians(-70*tip),0)
    ecan("bigc",tuple(c),big=can_big,rot=rot,open_=True)
    bpy.context.view_layer.update(); can_=bpy.data.objects["bigc"]
    grip=can_.matrix_world@Vector((0.40,0,0.85))
    FISTC={'index':(55,60,35),'middle':(60,62,35),'ring':(62,62,35),'pinky':(64,60,32)}
    root,arm,me=hand("h",'right',(0,0,0),rot=FLAT,curl=FISTC,thumb=(45,35,20))
    root.location=(0,0,0); pinch_at(root,arm,tuple(grip)); arm_sleeve(arm,me,(0.75,0.14,0.10),L=4)
    return can_
# ---------------- school desk and drinks ----------------
def latte(loc):
    cup=pm("cupw",(0.95,0.94,0.92),0.4); lathe_m("cup",[(0,0.0),(0,0.26),(1.15,0.36),(1.15,0.0)],cup,loc=loc)
    lathe_m("lid",[(1.15,0.0),(1.15,0.39),(1.25,0.38),(1.27,0.0)],pm("lidm",(0.15,0.12,0.1),0.4),loc=loc)
    lathe_m("slv2",[(0.35,0.31),(0.75,0.34)],pm("kraft",(0.62,0.42,0.24),0.8,bumps=(('wave',90,0.2,'Z'),)),loc=loc,close=False)
def soda(loc):
    lathe_m("sodac",[(0,0.0),(0,0.32),(1.9,0.46),(1.9,0.0)],pm("sodaw",(0.88,0.1,0.08),0.35),loc=loc)
    lathe_m("sodal",[(1.9,0.0),(1.9,0.49),(1.96,0.48),(1.98,0.0)],pm("sodal",(0.95,0.95,0.95),0.3,trans=0.5),loc=loc)
    cyl((loc[0]+0.08,loc[1],loc[2]+2.4),0.04,1.2,pm("straw",(0.95,0.95,0.95),0.3),rot=(0.12,0,0))
def school_desk():
    wood=_wood("sdesk",(0.72,0.46,0.22),5,'X',2.0); box("sdtop",(0,0.3,-0.12),(7,4.5,0.24),wood,0.04)
    frame=pm("sdf",(0.12,0.3,0.5),0.4); [box("sdl",(x,y,-1.6),(0.12,0.12,3.0),frame,0.02) for x in (-3.3,3.3) for y in (-1.7,2.3)]
    box("sdfl",(0,0,-3.1),(30,30,0.1),pm("sfloor",(0.55,0.52,0.48),0.6,bumps=(('voro',8,0.1,None),)),0.0)
    box("board",(0,9,3.5),(16,0.2,5),pm("board",(0.10,0.22,0.16),0.8,bumps=(('noise',20,0.15,None),)),0.05)
    box("bframe",(0,8.88,3.5),(16.4,0.1,5.4),_wood("bfr",(0.6,0.4,0.2),2,'X',2.0),0.04)
    box("nbk2",(-2.2,-0.6,0.06),(1.6,2.1,0.12),mat("nbk2",(0.85,0.3,0.15),0.6,noise=0.1,nscale=30),0.02,rot=(0,0,0.3))
    cyl((2.4,-1.0,0.04),0.04,1.6,mat("pen2",(0.95,0.7,0.05),0.3,coat=0.8),rot=(0,math.pi/2,-0.4),seg=6)
def clock(loc,u,s=1.0):
    """wall clock: the minute hand runs two full turns (two hours) as u goes 0..1"""
    root=bpy.data.objects.new("clk",None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=(math.pi/2,0,0); root.scale=(s,s,s)
    child=lambda o:(setattr(o,'parent',root),o)[1]
    child(cyl((0,0,0),1.0,0.15,pm("clkr",(0.12,0.12,0.13),0.4),seg=64)); child(cyl((0,0,0.08),0.9,0.02,pm("clkf",(0.95,0.94,0.9),0.5),seg=64))
    for k in range(12):
        a=k/12*2*math.pi; child(box("tk",(0.78*math.sin(a),0.78*math.cos(a),0.1),(0.04,0.14,0.02),pm("tkc",(0.1,0.1,0.1),0.5),0.0,rot=(0,0,-a)))
    am=-u*2*2*math.pi; ah=-(10/12)*2*math.pi-u*2*2*math.pi/12
    child(box("mh",(0.32*math.sin(-am),0.32*math.cos(-am),0.12),(0.05,0.66,0.02),pm("hand1",(0.05,0.05,0.05),0.4),0.0,rot=(0,0,am)))
    child(box("hh",(0.22*math.sin(-ah),0.22*math.cos(-ah),0.13),(0.07,0.44,0.02),pm("hand2",(0.05,0.05,0.05),0.4),0.0,rot=(0,0,ah)))
    child(cyl((0,0,0.14),0.05,0.03,pm("hub",(0.8,0.2,0.1),0.4)))
def bath_scale(loc,txt):
    g=pm("scaleG",(0.85,0.88,0.9),0.08,trans=0.4,coat=1.0); box("scl",(loc[0],loc[1],loc[2]+0.06),(2.4,2.4,0.12),g,0.15)
    box("scll",(loc[0],loc[1]-0.6,loc[2]+0.125),(1.2,0.55,0.01),pm("lcdS",(0.62,0.72,0.66),0.3,emit=(0.62,0.74,0.64),es=0.25),0.02)
    digits(txt,(loc[0],loc[1]-0.6,loc[2]+0.14),0.56,col=(0.03,0.03,0.04),rot=(0,0,0),es=0.0,name="sclnum")
def tower(n_on,cx=0,cy=0,s=1.0):
    """pyramid of small cans, up to 125 (rows 14..1 would be 105; 15 rows = 120, plus 5 on top of the side = 125)"""
    k=0; rows=15
    for r in range(rows):
        for c_ in range(rows-r):
            if k>=n_on: return
            x=cx+(c_-(rows-r-1)/2)*0.64*s; z=r*1.13*s
            ecan("tc%d"%k,(x,cy+0.02*((k*7)%3),z),rot=(0,0,(k*1.7)%6.28),s=s); k+=1
    for j in range(5):
        if k>=n_on: return
        ecan("tx%d"%j,(cx-5.2*s+0.64*s*j,cy-1.0*s,0),rot=(0,0,j),s=s); k+=1
# ---------------- scenes ----------------
if SCN in (1,13):     # hook: the friend at the gym lifts a big can; 5 / 20 / 100 pop up (13: loop, closer)
    gym(); drinker(U if SCN==1 else 0.6+0.4*U)
    if SCN==1:
        for t,x,txt in ((2.16,-1.5,"5"),(2.96,-0.2,"20"),(3.92,1.2,"100")):
            a=eo((TV-t+0.05)/0.2) if TV>=0 else 0
            if a>0: digits(txt,(0.95,-0.9,2.85-0.42*["5","20","100"].index(txt)+0.06*math.sin(a*math.pi)),0.30*a,rot=(math.radians(84),0,0),es=1.2)
        cp=lerp((-0.6,-4.9,2.5),(-0.3,-4.2,2.4),eo(U)); camera(cp,(0.2,0.3,2.2),lens=32,fstop=5)
    else:
        cp=lerp((1.6,-4.0,2.6),(1.1,-3.4,2.4),eo(U)); camera(cp,(0.2,0.3,2.1),lens=38,fstop=3.5)
elif SCN==2:          # 125 small cans build a pyramid, the camera rises with it
    desk(w=48,dd=30); lights(1.2); n=int(125*min(1,0.1+1.05*U)); tower(n,s=0.9)
    cp=lerp((0.0,-9.5,2.0),(0.0,-14.5,9.5),eo(U)); camera(cp,lerp((0,0,1.5),(0,0,6.5),eo(U)),lens=30,fstop=8)
elif SCN==3:          # one can in front of the huge tower: you can hardly get there from cans
    desk(w=48,dd=30); lights(1.2); tower(125,cy=4.0,s=0.9); ecan("one",(0.4,-2.2,0))
    cp=lerp((0.9,-4.4,0.8),(1.6,-8.0,2.6),eo(U)); camera(cp,lerp((0.4,-2.2,0.6),(0.2,0.5,3.0),eo(U)),lens=34,fstop=4)
elif SCN==4:          # "but you don't need to get there": a can is opened, it fizzes
    desk(); lights(); desk_props(skip=('mug','book'))
    op=TV>13.2 if TV>=0 else U>0.3
    ecan("c1",(0,0,0),open_=op)
    if op:
        rr=random.Random(3); FZ=pm("fizz",(0.95,0.97,1.0),0.05,trans=0.9,ior=1.33)
        for j in range(40):
            f=((U*3+j*0.07)%1.0); sph((-0.1+rr.uniform(-0.1,0.1),rr.uniform(-0.08,0.08),1.14+0.6*f),(0.012+0.012*rr.random(),)*3,FZ,8)
    cp=lerp((0.8,-2.6,1.8),(0.4,-1.9,1.5),eo(U)); camera(cp,(0,0,0.95),lens=40,fstop=3.5)
elif SCN==5:          # small can 80 mg, big can 160 mg
    desk(); lights(); desk_props(skip=('mug','book'))
    ecan("c250",(-0.6,0,0)); ecan("c500",(0.6,0,0),big=True)
    for t,x,txt,z in ((17.76,-0.6,"80",1.55),(21.68,0.6,"160",2.1)):
        a=eo((TV-t+0.05)/0.2) if TV>=0 else 0
        if a>0: digits(txt,(x,-0.3,z+0.1*math.sin(a*math.pi)),0.32*a,rot=(math.radians(80),0,0),es=1.2)
    cp=lerp((-0.6,-4.6,1.7),(0.3,-4.0,1.5),eo(U)); camera(cp,(0,0,1.0),lens=34,fstop=6)
elif SCN==6:          # a school desk: coffee, a big soda and an energy drink, a clock runs two hours
    school_desk(); lights(1.0)
    for i,(t,f) in enumerate(((26.64,lambda p:latte(p)),(27.56,lambda p:soda(p)),(28.88,lambda p:ecan("sc",p,big=True)))):
        if TV<0 or TV>=t-0.2: f((-1.4+1.4*i,0.4,0))
    clock((2.2,8.7,3.3),ss2(U),s=1.1)
    cp=lerp((-0.3,-7.2,2.7),(0.1,-6.4,2.5),eo(U)); camera(cp,(0.0,0.5,1.25),lens=28,fstop=6)
elif SCN==7:          # the same caffeine as three big cans
    school_desk(); lights(1.0)
    for i in range(3):
        a=eo((U-0.1-0.15*i)/0.15)
        if a>0: ecan("bc%d"%i,(-1.2+1.2*i,0.4,0),big=True,s=max(0.05,a))
    cp=lerp((0.5,-6.2,2.2),(0.2,-5.4,2.0),eo(U)); camera(cp,(0,0.4,0.9),lens=30,fstop=6)
elif SCN==8:          # the heart falls out of rhythm
    W.node_tree.nodes["Background"].inputs[1].default_value=0.0
    tissue_bg()
    for o_ in bpy.data.objects:
        if o_.name.startswith("tis"):
            for m_ in o_.data.materials: m_.node_tree.nodes["Emission"].inputs[1].default_value=0.32
    ph=U*math.pi*14; beat=abs(math.sin(ph+0.9*math.sin(ph*0.37)))**(0.6+0.8*abs(math.sin(ph*0.21)))
    heart_nih((0.0,0.0,0.15),2.5,beat)
    l=light('AREA',(-3,-4,3),900,(1,0.85,0.75),size=3); aim(l,(0,0,0.3)); l=light('AREA',(3,-2,1),350,(0.7,0.8,1.0),size=3); aim(l,(0,0,0.3))
    ang=math.radians(-30+50*eo(U)); rad=5.0-0.5*eo(U); camera((math.sin(ang)*rad,-math.cos(ang)*rad,0.5+0.6*eo(U)),(0.05,0,0.55),lens=44,fstop=2.8)
elif SCN==9:          # the monitor: the line races, then goes flat on "he didn't survive"
    desk(); lights(0.9)
    u2=0.0 if TV<0 else max(0.0,min(1.0,(TV-34.0)/3.4))
    monitor((0,0.6,0),0.62+0.25*u2 if TV>=36.6 else 0.6*u2)
    cp=lerp((-0.8,-4.4,1.9),(-0.1,-3.6,1.6),eo(U)); camera(cp,(0.12,0.1,1.4),lens=38,fstop=6)
elif SCN==10:         # not a hundred cans: it was the speed. three cans and a stopwatch racing
    desk(); lights(); desk_props(skip=('mug','book','pencil'))
    for i in range(3): ecan("fc%d"%i,(-1.6+0.8*i,0.3,0),big=True)
    sw=stopwatch((1.05,-0.3,0.7),"%d:%02d"%(int(U*2),int((U*120)%60)),0.6)
    cp=lerp((0.2,-5.6,2.1),(0.0,-5.0,1.9),eo(U)); camera(cp,(-0.1,0.2,0.85),lens=30,fstop=6)
elif SCN==11:         # safe: five small cans a day (checks), no more than two and a half at once
    desk(); lights(); desk_props(skip=('mug','book'))
    tv=TV if TV>=0 else 44+U*5
    for i in range(5):
        x=(i-2)*0.85; ecan("sf%d"%i,(x,0,0))
        a=eo((tv-44.5-0.25*i)/0.2); check3d((x,-0.1,1.55),0.32*a,a)
    if tv>46.6:   # "no more than two and a half at once": an orange bar slides under the first two and a half cans
        k=eo((tv-46.6)/0.5); w=2.5*0.85*k
        box("onceb",(-2*0.85-0.42+w/2,-0.55,0.03),(max(0.01,w),0.18,0.06),mat("onceM",(1.0,0.45,0.05),0.35,emit=(1.0,0.45,0.05),es=1.5),0.02)
    cp=lerp((0.2,-7.4,2.2),(0.0,-6.8,2.0),eo(U)); camera(cp,(0,-0.2,0.85),lens=30,fstop=8)
elif SCN==12:         # a 50 kg teen: almost two small cans is the whole day
    desk(); lights(); desk_props(skip=('mug','book','phone'))
    bath_scale((-0.55,0.4,0),"50")
    ecan("tn1",(1.05,0.5,0)); a=eo((U-0.35)/0.2)
    if a>0: ecan("tn2",(1.75,0.5,0),s=max(0.05,a)*0.92)
    cp=lerp((0.3,-5.4,3.6),(0.5,-4.8,3.2),eo(U)); camera(cp,(0.55,0.4,0.45),lens=30,fstop=6)
finish()
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 35,fstop=8)
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=float(os.environ.get('AT','0.08'))
if os.environ.get('LITE','1')!='0':
    S.cycles.max_bounces=6; S.cycles.transmission_bounces=4; S.cycles.glossy_bounces=3; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
if OUT.lower().endswith((".jpg",".jpeg")): S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
