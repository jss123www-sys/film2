# Stove igniter film ("מאיפה בא הניצוץ?") on the signature set (giant wooden table, pine backdrop).
# SCN selects the scene, TS (0..1) moves things inside it. 1 unit = 2 cm. A built-in style gas hob stands on the table
# (56 x 48 cm stainless top, 4 burners, cast-iron grates, knobs on the top front), later a kitchen drawer with a long
# piezo lighter, and an 1880 bench with a quartz crystal and a gold-leaf electroscope.
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'..','solar','scenes.py')).read().split("# ---------------- the roof ----------------")[0])
S.view_settings.exposure=-0.9
# ---------------- materials ----------------
inox=brushed("inox",(0.62,0.62,0.63),0.3,'X')
inoxD=brushed("inoxD",(0.3,0.3,0.31),0.35,'Y')
iron=mat("iron",(0.03,0.03,0.032),0.62,metal=0.4,noise=0.4,nscale=90)            # cast-iron grate, matte
capB=mat("capB",(0.015,0.015,0.017),0.22,coat=0.8,noise=0.03,nscale=250)          # black enamel burner cap
alB=brushed("alB",(0.55,0.53,0.5),0.38,'Z')                                       # aluminium burner body
port=mat("port",(0.01,0.01,0.01),0.8)
cer=mat("cer",(0.52,0.5,0.47),0.4,coat=0.2,noise=0.05,nscale=300)                # white ceramic of the electrode
wireM=mat("wire",(0.78,0.72,0.62),0.3,metal=1.0,noise=0.05,nscale=200)
hvW=mat("hvW",(0.8,0.79,0.76),0.45,coat=0.2,noise=0.03,nscale=200)                 # white silicone high-voltage wire
redW=mat("redW",(0.55,0.04,0.03),0.4,coat=0.3); blkW=mat("blkW",(0.03,0.03,0.03),0.4,coat=0.3)
plast=mat("plast",(0.035,0.035,0.04),0.38,coat=0.2,noise=0.04,nscale=150)          # black module housing
bak=mat("bak",(0.02,0.02,0.022),0.25,coat=0.6,noise=0.02,nscale=200)               # bakelite knob
chrome=mat("chrome",(0.85,0.85,0.87),0.06,metal=1.0)
coilM=mat("coil",(0.9,0.42,0.16),0.25,metal=1.0,noise=0.08,nscale=300)
pcb=mat("pcb",(0.03,0.22,0.1),0.4,coat=0.4,noise=0.05,nscale=120)
capC=mat("capC",(0.08,0.2,0.6),0.3,coat=0.6)
battM=mat("batt",(0.05,0.18,0.55),0.3,coat=0.7); battT=mat("battT",(0.75,0.7,0.6),0.25,metal=1.0)
lightO=mat("lightO",(0.035,0.036,0.04),0.42,coat=0.35,noise=0.12,nscale=260)          # charcoal plastic lighter body
lightG=mat("lightG",(0.16,0.16,0.17),0.7,noise=0.5,nscale=60)            # ribbed grey rubber grip
trigR=mat("trigR",(0.45,0.03,0.02),0.35,coat=0.4,noise=0.05,nscale=200)   # red trigger
butane=glass("butane",(0.95,0.75,0.45),0.05,1.4)
pzH=mat("pzH",(0.16,0.16,0.15),0.45,coat=0.3)                           # translucent piezo housing
crys=glass("crys",(0.92,0.95,0.98),0.08,1.54)                                      # quartz
leaf=mat("leaf",(1.0,0.72,0.25),0.2,metal=1.0)
woodD=mat("woodD",(0.2,0.1,0.045),0.5,noise=0.25,nscale=40)
paper=mat("paper",(0.75,0.68,0.52),0.85,noise=0.1,nscale=80)
sparkM=emit("spark",(0.75,0.82,1.0),40); sparkC=emit("sparkC",(1.0,1.0,1.0),80)
flameB=emit_fade("flameB",(0.1,0.32,1.0),7,0.55); flameI=emit_fade("flameI",(0.5,0.8,1.0),10,0.75); flameT=emit_fade("flameT",(1.0,0.55,0.15),5,0.5)
pulseM=emit("pulse",(0.55,0.75,1.0),18)
plusM=mat("plus",(0.95,0.15,0.08),0.2,coat=1.0,emit=(1.0,0.2,0.1),es=2.5); minusM=mat("minus",(0.1,0.35,1.0),0.2,coat=1.0,emit=(0.15,0.4,1.0),es=2.5)
def clipcam(c,near=0.01): c.data.clip_start=near; return c
# ---------------- the hob ----------------
HZ=3.0                                    # top of the body tray = underside of the steel top
BUR={"FL":(-7.2,-4.8,2.3),"FR":(6.8,-4.8,1.7),"BL":(-7.2,5.2,1.8),"BR":(6.8,5.2,2.6)}   # x, y, crown radius
KX={"BL":-11.0,"FL":-8.2,"FR":8.2,"BR":11.0}; KY=-10.4
def spark(a,b,seed=1,r=0.035,n=9,amp=0.18,le=60):
    """a jagged bright arc from a to b, with a small light"""
    a=Vector(a); b=Vector(b); d=b-a; rr=random.Random(seed); side=d.orthogonal().normalized(); up=d.cross(side).normalized()
    pts=[a+d*(k/n)+(side*rr.uniform(-amp,amp)+up*rr.uniform(-amp,amp))*(0 if k in (0,n) else 1) for k in range(n+1)]
    tubePoly(pts,r*2.4,sparkM); tubePoly(pts,r,sparkC)
    light('POINT',tuple((a+b)/2),le,(0.7,0.8,1.0),size=0.15)
def cone_at(base,dirv,r,L,m,seg=20):
    d=Vector(dirv).normalized(); bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=0.0,depth=L,location=tuple(Vector(base)+d*L/2),rotation=d.to_track_quat('Z','Y').to_euler())
    o=bpy.context.object
    for p in o.data.polygons: p.use_smooth=True
    sub=o.modifiers.new("s","SUBSURF"); sub.levels=1; sub.render_levels=2; return put(o,m)
def flame(c,rb,h=1.0,n=40):
    """one small blue cone per port, leaning out and up (natural gas burns as short blue cones), a pale inner cone in each"""
    rr=random.Random(5)
    for k in range(n):
        a=2*math.pi*k/n; out=Vector((math.cos(a),math.sin(a),0)); o=Vector((c[0],c[1],c[2]))+out*(rb+0.03)
        dv=out*0.62+Vector((0,0,0.78)); L=(0.62+rr.uniform(-0.06,0.08))*h
        cone_at(o,dv,0.085,L,flameB); cone_at(o+dv.normalized()*0.02,dv,0.045,L*0.45,flameI,14)
        if k%9==0: cone_at(o+dv.normalized()*L*0.8,dv,0.025,0.16*h,flameT,10)
    light('POINT',(c[0],c[1],c[2]+0.6),150*h,(0.3,0.5,1.0),size=1.0)
def electrode_pos(key):
    x,y,rb=BUR[key]; a=math.radians(-60 if y<0 else 60) if x>0 else math.radians(-120 if y<0 else 120)
    return Vector((x+math.cos(a)*(rb+0.55),y+math.sin(a)*(rb+0.55),0)),a
def burner(key,lit=0.0,spk=False,cut=False,seed=1):
    x,y,rb=BUR[key]
    lathe("bbase",[(0.0,1.2),(rb*0.55,1.2),(rb*0.6,1.6),(rb*0.85,2.6),(rb+0.2,HZ+0.3),(rb+0.2,HZ+0.42),(0.0,HZ+0.42)],alB,(x,y,0),seg=64)
    cyl((x,y,HZ+0.3),rb+0.95,0.08,inox,seg=64)                                    # spill skirt over the hole in the top
    lathe("crown",[(rb*0.5,HZ+0.42),(rb,HZ+0.42),(rb,HZ+0.86),(rb-0.12,HZ+0.9),(rb*0.5,HZ+0.9)],alB,(x,y,0),seg=72)
    for k in range(int(rb*14)):                                                    # flame ports: notches round the crown
        a=2*math.pi*k/int(rb*14); obox("pt",(x+math.cos(a)*rb,y+math.sin(a)*rb,HZ+0.74),(0.1,0.16,0.14),port,0.0,(0,0,a))
    lathe("cap",[(0,HZ+0.9),(rb+0.08,HZ+0.9),(rb+0.12,HZ+0.98),(rb+0.02,HZ+1.08),(rb*0.6,HZ+1.16),(0,HZ+1.18)],capB,(x,y,0),seg=72)
    e,a=electrode_pos(key)
    if cut:      # the ceramic is cut open: the metal wire runs through its middle
        c=cyl((e.x,e.y,HZ+0.15),0.2,1.9,cer,seg=32)
        cu=box("cutE",(0,0,0),(1.0,1.0,3.0),darkP); cu.location=(e.x,e.y-0.5,HZ+0.2); cu.hide_render=True
        bo=c.modifiers.new("b","BOOLEAN"); bo.object=cu; bo.operation='DIFFERENCE'
    else: cyl((e.x,e.y,HZ+0.15),0.2,1.9,cer,seg=32)
    cyl((e.x,e.y,HZ-0.95),0.26,0.5,cer,seg=32)                                    # the ceramic collar under the top
    tip=Vector((x+math.cos(a)*(rb+0.12),y+math.sin(a)*(rb+0.12),HZ+1.0))
    tubePoly([Vector((e.x,e.y,HZ-1.2)),Vector((e.x,e.y,HZ+1.1)),Vector((e.x,e.y,HZ+1.18)),tip.lerp(Vector((e.x,e.y,HZ+1.18)),0.45)],0.075 if cut else 0.05,coilM if cut else wireM)
    if spk and globals().get('BIGSPARK'): spark(tip.lerp(Vector((e.x,e.y,HZ+1.18)),0.45),Vector((x+math.cos(a)*(rb+0.02),y+math.sin(a)*(rb+0.02),HZ+1.02)),seed+FR,0.06,8,0.14,14)
    elif spk: spark(tip.lerp(Vector((e.x,e.y,HZ+1.18)),0.45),Vector((x+math.cos(a)*(rb+0.02),y+math.sin(a)*(rb+0.02),HZ+1.02)),seed+FR,0.03,7,0.07,4)
    if lit>0.01: flame((x,y,HZ+0.78),rb,lit)
    return Vector((e.x,e.y,HZ-1.2))
def grate(key):
    x,y,rb=BUR[key]; s=rb+1.9; z=HZ+1.55
    sq=[Vector((x-s,y-s,z)),Vector((x+s,y-s,z)),Vector((x+s,y+s,z)),Vector((x-s,y+s,z)),Vector((x-s,y-s,z))]
    tubePoly(sq,0.24,iron,4)
    for k in range(4):
        a=math.pi/4+k*math.pi/2; o=Vector((x+math.cos(a)*s*1.41,y+math.sin(a)*s*1.41,z)); i=Vector((x+math.cos(a)*(rb*0.62),y+math.sin(a)*(rb*0.62),z+0.05))
        tubePoly([o,i,i+Vector((0,0,-0.12))],0.2,iron,4)
        for c in (sq[k],): cyl((c.x,c.y,HZ+0.5+0.5),0.28,1.1,iron,seg=12); sph((c.x,c.y,HZ+0.32),(0.34,0.34,0.12),mat("rub",(0.02,0.02,0.02),0.8),12)
    for (sx,sy) in ((0,1),(1,0)):
        tubePoly([Vector((x-s*sx,y-s*sy,z)),Vector((x-s*sx*0.6,y-s*sy*0.6,z+0.02))],0.2,iron,4)
def knob(key,turn=0.0):
    x=KX[key]; o=lathe("knob",[(0,HZ+0.28),(1.05,HZ+0.28),(1.1,HZ+0.38),(0.98,HZ+0.55),(0.95,HZ+1.25),(0.85,HZ+1.4),(0,HZ+1.42)],bak,(x,KY,0),seg=48)
    ring((x,KY,HZ+0.33),1.08,0.07,chrome,'Z')
    g=obox("grip",(x,KY,HZ+1.55),(0.38,1.7,0.42),bak,0.12); g.rotation_euler=(0,0,turn); sph((x+math.sin(-turn)*-0.0,KY,HZ+1.78),(0.05,0.05,0.02),chrome,8)
    m=obox("mark",(x-0.6*math.sin(turn),KY+0.6*math.cos(turn),HZ+1.78),(0.08,0.32,0.02),chrome,0.0,(0,0,turn))
    return o
TOP=[]
def top_panel(lift=0.0):
    p=box("top",(0,0,0),(28.4,24.4,0.25),inox,0.12); p.location=(0,0,HZ+0.12)
    for k,(x,y,rb) in BUR.items():
        c=cyl((x,y,HZ),rb+0.85,2,darkP,seg=64); c.hide_render=True; bo=p.modifiers.new("b","BOOLEAN"); bo.object=c; bo.operation='DIFFERENCE'
    for k,x in KX.items():
        c=cyl((x,KY,HZ),0.45,2,darkP,seg=24); c.hide_render=True; bo=p.modifiers.new("b","BOOLEAN"); bo.object=c; bo.operation='DIFFERENCE'
    H=bpy.data.objects.new("hinge",None); bpy.context.collection.objects.link(H); H.location=(0,12.2,HZ+0.25)   # opens like a car bonnet, hinged at the back
    p.location=(0,-12.2,-0.13); p.parent=H; H.rotation_euler=(-math.radians(28)*lift,0,0); H.location.z+=22.0*lift; H.location.y+=9.0*lift   # lifts up and back, out of the way
    for f in p.data.polygons: f.use_smooth=False
    TOP.append(p); return p
def hob(lift=0.0,lit=None,spk=(),cutE=None,lid=0.0,pulses=None,turn=None,grates=True):
    lit=lit or {}; turn=turn or {}
    obox("tray",(0,0,HZ/2),(28,24,HZ),inoxD,0.1)
    cu=box("trc",(0,0,0),(27.4,23.4,HZ),darkP); cu.location=(0,0,HZ*0.5+0.35); cu.hide_render=True
    bo=bpy.data.objects["tray"].modifiers.new("b","BOOLEAN"); bo.object=cu; bo.operation='DIFFERENCE'
    obox("trim",(0,-12.1,HZ+0.1),(28.6,0.3,0.4),inox,0.08)
    # gas: brass rail along the front, a valve under each knob, aluminium tubes out to every burner
    tubePoly([Vector((-13.5,-11.2,1.3)),Vector((13.0,-11.2,1.3))],0.28,brass)
    cyl((-13.8,-11.2,1.3),0.42,0.9,brass,(0,math.pi/2,0),16)
    eb={}
    for k,x in KX.items():
        obox("valve",(x,KY,1.6),(1.1,1.4,1.3),brass,0.12); cyl((x,KY,2.6),0.17,1.6,chrome,seg=16)
        obox("msw",(x+0.75,KY+0.3,2.1),(0.4,0.7,0.5),mat("msw",(0.8,0.78,0.72),0.4),0.05)     # the micro-switch the knob presses
        bx,by,rb=BUR[k]
        tubePoly(catmull([(x,KY+0.75,1.3),(x,KY+2.2,0.75),(bx*0.9,by-2.6,0.75),(bx,by,0.9),(bx,by,1.25)],10),0.17,alu)
    for k in BUR: eb[k]=burner(k,lit.get(k,0.0),k in spk,cutE==k,seed=hash(k)%97)
    for k in BUR: knob(k,turn.get(k,0.0))
    # the spark module: one small black box at the back, a lid that can lift, four white high-voltage leads
    M=Vector((0.0,8.2,0.35))
    obox("mod",(M.x,M.y,M.z+0.8),(4.6,2.8,1.6),plast,0.14)
    lidO=obox("lid",(M.x,M.y,M.z+1.68+lid*2.6),(4.7,2.9,0.18),plast,0.08,(lid*-0.5,0,0))
    if lid>0.05:
        obox("pcb",(M.x,M.y,M.z+0.7),(4.2,2.4,0.08),pcb,0.0)
        bpy.ops.mesh.primitive_torus_add(location=(M.x-0.8,M.y,M.z+1.05),major_radius=0.55,minor_radius=0.28,major_segments=40,minor_segments=16); put(bpy.context.object,coilM)
        cyl((M.x+0.9,M.y-0.3,M.z+1.0),0.32,0.6,capC,seg=24); cyl((M.x+1.6,M.y+0.6,M.z+0.95),0.18,0.5,capC,seg=16)
        for j in range(4): obox("ic",(M.x+0.6+j*0.35,M.y+0.75,M.z+0.8),(0.22,0.4,0.12),darkP,0.0)
        light('POINT',(M.x,M.y,M.z+1.5),12*lid,(1.0,0.55,0.2),size=0.4)
    paths={}
    for j,k in enumerate(BUR):
        sx=M.x-1.5+j*1.0; s0=Vector((sx,M.y-1.45,M.z+1.1)); cyl(tuple(s0),0.2,0.45,darkP,(math.pi/2,0,0),16)
        e=eb[k]; P=catmull([s0,s0+Vector((0,-0.9,-0.4)),Vector(((sx+e.x)/2,(M.y+e.y)/2,0.55)),e+Vector((0,0,-0.6)),e],12)
        tubePoly(P,0.13,hvW); paths[k]=P
        if pulses is not None:
            for q in range(5):
                u=(pulses+q*0.2)%1.0; pp=along(P[::-1],1-u); sph(tuple(pp),(0.2,0.2,0.2),pulseM,12)
    # thin switch wires from every valve back to the box
    for k,x in KX.items():
        tubePoly(catmull([(x+0.75,KY+0.65,2.1),(x+0.9,KY+2.0,0.55),(x*0.4,4.0,0.5),(M.x+2.3,M.y-0.6,M.z+0.6)],10),0.06,redW)
    # power: a cord out the back to a plug on the table, and a battery holder on the box for the battery-powered models
    tubePoly(catmull([(M.x+2.3,M.y+0.3,M.z+0.9),(4.0,12.6,0.4),(6.5,16.0,0.25),(9.0,17.5,0.3)],12),0.16,blkW)
    obox("plug",(9.6,17.7,0.55),(1.1,1.6,1.1),whiteP,0.2,(0,0,0.5))
    for d in (-0.3,0.3): cyl((10.2+d*0.5,17.2+d,0.55),0.09,0.9,chrome,(math.pi/2,0,0.5),12)
    obox("bh",(M.x-3.4,M.y+0.2,M.z+0.55),(2.8,1.2,1.0),plast,0.08)
    cyl((M.x-3.4,M.y+0.2,M.z+0.9),0.38,2.4,battM,(0,math.pi/2,0),24); cyl((M.x-2.15,M.y+0.2,M.z+0.9),0.14,0.1,battT,(0,math.pi/2,0),12)
    tp=top_panel(lift)
    for k in (BUR if grates else ()):
        before=set(bpy.data.objects); grate(k)
        for o in set(bpy.data.objects)-before:
            if o.type in ('MESH','CURVE'): o.parent=tp.parent; o.location=Vector(o.location)-Vector((0,12.2,HZ+0.25))
    return M,paths
def kitchen_props():
    # a few kitchen things on the table around the hob: a pot with a lid, a wooden spoon, a matchbox, a tea towel
    lathe("pot",[(0,0),(2.6,0),(2.8,0.2),(2.9,3.0),(3.05,3.1),(2.9,3.15),(0,3.0)],inox,(-21.0,-3.0,0),seg=64)
    lathe("potlid",[(0,3.15),(3.0,3.15),(2.6,3.5),(0.6,3.9),(0,3.95)],glass("pg",(0.85,0.88,0.9),0.03),(-21.0,-3.0,0),seg=64)
    sph((-21.0,-3.0,4.1),(0.5,0.5,0.35),bak,16)
    for s in (-1,1): obox("ph",(-21.0+s*3.3,-3.0,2.4),(0.9,0.5,0.4),bak,0.15)
    tubePoly([Vector((17.5,-10.0,0.25)),Vector((23.5,-6.5,0.25))],0.2,woodD); sph((24.3,-6.0,0.3),(1.0,0.7,0.25),woodD,16)
    obox("mbox",(18.6,-1.5,0.45),(2.6,1.6,0.9),paper,0.05,(0,0,-0.3))
# ---------------- the long lighter ----------------
def helix(x0,x1,r,turns,yc,zc,n=160):
    return [Vector((x0+(x1-x0)*k/n,yc+r*math.cos(2*math.pi*turns*k/n),zc+r*math.sin(2*math.pi*turns*k/n))) for k in range(n+1)]
def lighter(loc=(0,0,0),rz=0.0,cut=False,press=0.0,hit=0.0,spk=0.0):
    """long BBQ lighter along +X (handle) / -X (nozzle). press 0..1 pulls the hammer back; hit 0..1 = struck; spk = spark at the tip"""
    E=bpy.data.objects.new("LT",None); bpy.context.collection.objects.link(E); E.location=loc; E.rotation_euler=(0,0,rz)
    objs=[]
    def keep(o): objs.append(o); return o
    hz=1.35
    outer=keep(box("handle",(0,0,0),(12.0,1.7,2.7),lightO,0.5)); outer.location=(6.0,0,hz)
    if cut:
        inn=box("hin",(0,0,0),(11.4,1.3,2.2),darkP); inn.location=(6.0,0,hz); inn.hide_render=True
        cu=box("hcut",(0,0,0),(14,2,4),darkP); cu.location=(6.0,-1.0,hz); cu.hide_render=True
        for c in (inn,cu): bo=outer.modifiers.new("b","BOOLEAN"); bo.object=c; bo.operation='DIFFERENCE'
    g=keep(box("grip",(0,0,0),(5.0,1.78,0.6),lightG,0.25)); g.location=(8.0,0,hz-1.15)
    for k in range(9): keep(box("rib",(0,0,0),(0.12,1.82,0.66),lightG,0.04)).location=(5.9+k*0.52,0,hz-1.15)
    keep(box("lock",(0,0,0),(1.0,0.3,0.4),trigR,0.1)).location=(4.6,-0.86 if not cut else 0.9,hz+1.1)   # child-lock slider
    if cut:
        cu2=box("gcut",(0,0,0),(14,2,4),darkP); cu2.location=(6.0,-1.0,hz); cu2.hide_render=True; bo=g.modifiers.new("b","BOOLEAN"); bo.object=cu2; bo.operation='DIFFERENCE'
    # nozzle: steel tube with a guard at the end
    nz=keep(cyl((-6.0,0,hz+0.75),0.38,12.0,chrome,(0,math.pi/2,0),40))
    if cut:
        ni=cyl((-6.0,0,hz+0.75),0.3,12.4,darkP,(0,math.pi/2,0),24); ni.hide_render=True
        cu3=box("ncut",(0,0,0),(14,1,2),darkP); cu3.location=(-6.0,-0.5,hz+0.75); cu3.hide_render=True
        for c in (ni,cu3): bo=nz.modifiers.new("b","BOOLEAN"); bo.object=c; bo.operation='DIFFERENCE'
    keep(cyl((-12.1,0,hz+0.75),0.44,0.3,chrome,(0,math.pi/2,0),40))
    keep(box("collar",(0,0,0),(1.0,1.8,1.6),lightO,0.3)).location=(0.3,0,hz+0.7)
    # trigger under the front of the handle, pushed in by 'press'
    tr=keep(box("trig",(0,0,0),(1.4,1.0,1.4),trigR,0.3)); tr.location=(1.6+press*0.9,0,hz-1.55+press*0.45)
    if cut:
        keep(box("tank",(0,0,0),(4.4,1.0,1.7),butane,0.3)).location=(8.6,0.1,hz+0.1)
        keep(cyl((6.2,0.1,hz+0.6),0.12,1.0,brass,(0,math.pi/2,0),12))
        # piezo unit: housing, crystal, hammer, spring
        keep(box("pzh",(0,0,0),(3.8,0.45,1.2),pzH,0.12)).location=(2.6,0.5,hz+0.2)   # back half of the housing only, so spring and hammer show
        keep(box("cap1",(0,0,0),(0.18,0.8,0.8),brass,0.03)).location=(1.05,0.05,hz+0.2)
        keep(cyl((1.45,0.05,hz+0.2),0.34,0.7,mat("pzs",(0.5,0.47,0.4),0.35,coat=0.3),(0,math.pi/2,0),24))                        # crystal (ceramic piezo stack)
        keep(box("cap2",(0,0,0),(0.18,0.8,0.8),brass,0.03)).location=(1.85,0.05,hz+0.2)
        hx=2.05+press*1.1*(1-hit)                                                                # hammer: pulled back, then flies in
        keep(box("ham",(0,0,0),(0.55,0.7,0.7),chrome,0.06)).location=(hx+0.28,0.05,hz+0.2)
        keep(tubePoly(helix(hx+0.56,4.3,0.3,7,0.05,hz+0.2),0.06,chrome))
        keep(box("back",(0,0,0),(0.2,0.8,0.8),brass,0.03)).location=(4.4,0.05,hz+0.2)
        keep(tubePoly(catmull([(1.0,0.05,hz+0.2),(0.4,0.05,hz+0.55),(-1.0,0.05,hz+0.75),(-11.8,0.05,hz+0.82)],10),0.06,redW))
        if hit>0.3: light('POINT',(1.9,-0.5,hz+0.2),2.5,(0.7,0.85,1.0),size=0.2); sph((1.95,0.0,hz+0.2),(0.06,0.22,0.22),sparkM,12)
    if spk>0.01:
        spark((-12.0,0.05,hz+0.82),(-12.25,0.05,hz+0.45),5,0.025,6,0.06,4)
    for o in objs: o.parent=E
    return E
def drawer(loc):
    x,y,z=loc; wdM=_wood("drw",(0.36,0.2,0.1),9,'X')
    obox("dbot",(x,y,z+0.2),(30,13,0.4),wdM,0.06)
    for (dx,dy,sx,sy) in [(0,-6.4,30,0.6),(0,6.4,30,0.6),(-14.7,0,0.6,13),(14.7,0,0.6,13)]: obox("dw",(x+dx,y+dy,z+2.0),(sx,sy,3.6),wdM,0.08)
    obox("front",(x,y-7.2,z+2.6),(32,1.0,5.6),mat("dfront",(0.55,0.52,0.46),0.35,coat=0.3,noise=0.03,nscale=200),0.15)
    obox("handleD",(x,y-7.85,z+3.4),(8,0.35,0.5),inox,0.12)
    # drawer clutter: scissors, a roll of foil, a few clothes pegs, a peeler
    cyl((x+8.0,y+3.5,z+1.35),0.95,9.0,mat("foilbox",(0.12,0.3,0.6),0.4,coat=0.3),(0,math.pi/2,0.1),24)
    for k in range(4): obox("peg",(x-10+k*1.4,y+3.0,z+0.7),(0.5,3.2,0.6),woodD,0.15,(0,0,0.3+k*0.1))
    tubePoly([Vector((x-6,y-3.5,z+0.6)),Vector((x-1.5,y-2.2,z+0.6))],0.25,lightG); obox("peel",(x-0.3,y-1.9,z+0.6),(2.2,0.7,0.12),inox,0.05,(0,0,0.28))
# ---------------- the 1880 bench ----------------
def curie_bench(open_=0.5):
    wdM=_wood("bench",(0.3,0.15,0.07),13,'X')
    obox("base",(0,0,0.5),(18,9,1.0),wdM,0.15)
    # quartz crystal (hexagonal prism with a point) between two brass plates, pressed by a screw clamp
    bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=1.3,depth=3.2,location=(-4.0,0,3.0),rotation=(0,math.pi/2,0)); q=bpy.context.object; put(q,crys); bevel(q,0.05,2)
    bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=1.3,radius2=0.0,depth=1.4,location=(-1.7,0,3.0),rotation=(0,math.pi/2,0)); put(bpy.context.object,crys)
    for zz in (1.55,4.45): obox("plate",(-4.0,0,zz),(3.6,2.6,0.25),brass,0.05)
    for sx in (-6.1,-1.9): cyl((sx,0,3.4),0.18,5.2,brass,seg=16)
    obox("yoke",(-4.0,0,6.1),(4.6,1.2,0.5),brass,0.08); cyl((-4.0,0,5.25),0.22,1.4,chrome,seg=16)
    lathe("wheel",[(0,6.4),(0.9,6.4),(0.95,6.55),(0.9,6.7),(0,6.7)],brass,(-4.0,0,0),seg=40)
    for s in (0.6,0.9): lathe("wt",[(0,0),(s,0),(s,0.7),(0,0.7)],mat("wt",(0.25,0.24,0.22),0.4,metal=1.0),(-7.8+s*2,2.8,1.0),seg=32)
    # copper leads from both plates to the electroscope
    tubePoly(catmull([(-2.2,0,4.45),(0.5,-1.0,5.0),(3.2,0,6.8),(4.0,0,7.6)],10),0.07,coilM)
    tubePoly(catmull([(-2.2,0.6,1.55),(0.5,1.5,1.1),(4.0,2.0,1.1)],10),0.07,coilM)
    # gold-leaf electroscope: glass jar, brass rod and ball, two leaves that open with the charge
    lathe("jar",[(0,1.0),(2.0,1.0),(2.1,1.3),(2.1,5.6),(1.6,6.4),(0.5,6.7),(0,6.7)],glass("jarG",(0.9,0.95,0.92),0.02),(4.0,0,0),seg=64)
    lathe("jbase",[(0,1.0),(2.4,1.0),(2.5,1.3),(2.3,1.45),(0,1.45)],woodD,(4.0,0,0),seg=48)
    cyl((4.0,0,6.6),0.45,0.5,cer,seg=24); cyl((4.0,0,5.4),0.09,3.4,brass,seg=12); sph((4.0,0,7.6),(0.4,0.4,0.4),brass,24)
    a=math.radians(6+40*open_)
    for s in (-1,1):
        l=obox("leaf",(0,0,0),(0.04,0.55,1.9),leaf,0.0); l.location=(4.0+s*math.sin(a)*0.95,0,3.75-math.cos(a)*0.95+0.95); l.rotation_euler=(0,s*a,0)
    if open_>0.2: light('POINT',(4.0,-1.2,4.0),6*open_,(1.0,0.75,0.35),size=0.3)
    # the period touches: an open notebook, an ink pot with a pen, a brass candlestick
    obox("book",(-12.5,-1.5,0.25),(6.5,4.6,0.5),paper,0.05,(0,0,0.12)); obox("bookc",(-12.5,-1.5,0.04),(6.8,4.8,0.08),mat("bc",(0.25,0.05,0.04),0.6),0.02,(0,0,0.12))
    for k in range(7): obox("line",(-13.9+(k%2)*3.0,-2.8+(k//2)*0.6,0.52),(2.3,0.05,0.01),mat("ink",(0.03,0.03,0.05),0.5),0.0,(0,0,0.12))
    lathe("ink",[(0,0),(0.9,0),(1.0,0.9),(0.5,1.2),(0.35,1.5),(0,1.5)],glass("inkG",(0.1,0.12,0.2),0.03),(-11.5,3.5,1.0),seg=32)
    tubePoly([Vector((-11.4,3.5,2.3)),Vector((-10.0,4.5,4.6))],0.06,mat("quill",(0.82,0.78,0.7),0.6))
    lathe("cstick",[(0,0),(1.2,0),(1.2,0.25),(0.3,0.5),(0.25,3.8),(0.6,4.0),(0.45,4.1),(0,4.1)],brass,(8.5,3.0,1.0),seg=40)
    cyl((8.5,3.0,5.9),0.3,1.6,mat("wax",(0.85,0.8,0.68),0.5,trans=0.2),seg=24)
    f=sph((8.5,3.0,7.0),(0.14,0.14,0.36),flameT,12); light('POINT',(8.5,3.0,7.2),25,(1.0,0.6,0.25),size=0.2)
# ---------------- scenes ----------------
def key_light(e=1.0):
    sb=light('AREA',(0,-6,40),900*e,(1.0,0.97,0.92),size=36); sb.data.shape='RECTANGLE'; sb.data.size_y=20; sb['keepgloss']=1   # big softbox overhead: what the steel reflects
    k=light('AREA',(-22,-26,30),2600*e,(1.0,0.88,0.72),size=14); aim(k,(0,0,3)); k['keepgloss']=1
    f=light('AREA',(26,-14,16),700*e,(0.7,0.8,1.0),size=12); aim(f,(0,0,3))
SC=int(os.environ.get("SCN","1"))
if SC==1:            # HOOK: close on the front-right burner: click, click, click (sparks), then the blue flame ring
    key_light(); kitchen_props()
    S.view_settings.exposure=-0.45; BIGSPARK=True
    ss=[k for k,(a,b) in enumerate([(0.0,0.05),(0.1,0.15),(0.2,0.25)]) if a<=T<=b]          # click, click, click
    hob(spk=("FR",) if ss else (),lit={"FR":sm((T-0.27)*6)},turn={"FR":-math.radians(60)*sm(T*12)})
    x,y,rb=BUR["FR"]
    clipcam(camera(Vector((x-3.6-0.8*T,y-6.4+1.0*T,HZ+8.6-0.8*T)),Vector((x+0.2,y-0.2,HZ+0.9)),lens=42,fstop=4.0))
elif SC==2:          # "let's lift the hob top": the steel top with its grates rises and tilts away, the inside shows
    key_light(); kitchen_props(); hob(lift=sm(T*1.2))
    clipcam(camera(Vector((-14+4*T,-30,19-2*T)),Vector((0,0,4.5)),lens=32,fstop=7.0))
elif SC==3:          # macro: the white ceramic rod beside the burner, cut open: a metal wire runs through it
    key_light(); hob(lift=1.0,cutE="FL")
    e,a=electrode_pos("FL")
    clipcam(camera(Vector((e.x+2.8-0.5*T,e.y-2.6+0.4*T,HZ+2.4)),Vector((e.x,e.y,HZ+0.4)),lens=50,fstop=3.2))
elif SC==4:          # all four white leads run back to one small black box, which gets power from the plug or a battery
    key_light(); hob(lift=1.0)
    clipcam(camera(Vector((-6+5*T,-6,15-1.5*T)),Vector((0.5,6.5,1.2)),lens=30,fstop=6.0))
elif SC in (5,6):    # the knob turns, the box opens: a coil turns the mains into thousands of volts, pulses run out on the leads
    key_light(); hob(lift=1.0,lid=1.0,pulses=T*2.0,turn={"FR":-math.radians(70)*sm(T*5)})
    clipcam(camera(Vector((7-3*T,-4.5,12.5)),Vector((1.5,4.0,1.2)),lens=30,fstop=6.0))
elif SC==7:          # macro: the voltage jumps through the air from the rod to the burner: the spark, then the gas lights
    key_light(0.7); hob(spk=("FR",) if (T<0.74 and (FR//2)%3!=2) else (),lit={"FR":sm((T-0.72)*4)},grates=False)
    x,y,rb=BUR["FR"]; e,a=electrode_pos("FR")
    clipcam(camera(Vector((e.x-2.6,e.y-2.6,HZ+2.0)),Vector((e.x-0.3,e.y+0.4,HZ+1.0)),lens=55,fstop=2.8))
elif SC==8:          # one knob turned, and every burner ticks at once (only the open one lights)
    key_light(0.8); kitchen_props(); hob(spk=tuple(BUR) if (FR//2)%2==0 else (),lit={"FR":0.8},turn={"FR":-math.radians(70)})
    clipcam(camera(Vector((0,-22,24)),Vector((0,0.5,3.0)),lens=34,fstop=8.0))
elif SC==9:          # the long lighter in the kitchen drawer: no battery, no cord
    key_light(); drawer((0,0,0)); lighter((-1.5+0*T,-0.5,0.4+2.5*sm(T*1.5)),0.18)
    clipcam(camera(Vector((2-2*T,-7,21-1.5*T)),Vector((-1.5,-0.5,1.6)),lens=38,fstop=6.0))
elif SC==10:         # cut open: a spring and a small hammer; press - the spring loads, the hammer snaps forward and strikes the crystal
    key_light(0.6); pr=sm((T-0.3)*3.4); hit=sm((T-0.8)*14)
    lighter((-1,0,0.0),0.0,cut=True,press=pr,hit=hit,spk=1.0 if 0.82<T<0.97 else 0.0)
    clipcam(camera(Vector((2.4,-6.2+0.8*T,2.6)),Vector((2.0,0,1.5)),lens=42,fstop=4.0))
elif SC==11:         # the crystal makes electricity when struck: + gathers on one face, - on the other, enough for a spark
    key_light(0.5)
    q=cyl((0,0,3.0),1.6,3.2,glass("pzc",(0.88,0.9,0.93),0.04,1.3),(0,math.pi/2,0),48)
    for sx in (-1.68,1.68): cyl((sx,0,3.0),1.62,0.16,brass,(0,math.pi/2,0),48)
    hx=2.0+3.5*(1-sm(T*5)); obox("ham",(hx+1.4,0,3.0),(2.6,2.4,2.4),chrome,0.2)
    sq=sm((T-0.2)*3)
    rr=random.Random(3)
    for k in range(18):
        a=rr.uniform(0,6.28); r=rr.uniform(0,1.2); x=rr.uniform(-1.1,1.1)
        xp=x+(1.3-x)*sq; xm=x+(-1.3-x)*sq
        sph((xp,math.cos(a)*r,3.0+math.sin(a)*r-0.0),(0.17,0.17,0.17),plusM,12); sph((xm,math.cos(a+1)*r,3.0+math.sin(a+1)*r),(0.17,0.17,0.17),minusM,12)
    tubePoly(catmull([(-1.9,0,3.0),(-3.5,-0.5,3.6),(-6.0,-1.0,3.0)],10),0.1,redW); tubePoly(catmull([(1.9,0,4.6),(0.0,-0.8,5.8),(-6.0,-1.5,4.2)],10),0.1,blkW)
    if T>0.72: spark((-6.0,-1.0,3.0),(-6.0,-1.5,4.2),11,0.04,7,0.12,6)
    obox("stand",(0,0,0.8),(6,3.6,1.6),plast,0.2)
    clipcam(camera(Vector((-2.0+1.5*T,-10.5,5.5)),Vector((-1.0,0,3.2)),lens=38,fstop=4.0))
elif SC==12:         # 1880: a quartz crystal squeezed in a brass clamp, and the leaves of an electroscope spread apart
    key_light(0.85); curie_bench(sm(T*1.5))
    clipcam(camera(Vector((-3+5*T,-17,7.6-0.5*T)),Vector((0.0,0,4.6)),lens=23,fstop=6.0))
else: raise SystemExit("unknown SCN")
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; clipcam(camera(Vector(v[:3]),Vector(v[3:6]),lens=v[6],fstop=16))
for _o in bpy.data.objects:
    if _o.type=='LIGHT': _o.visible_camera=False; _o.visible_glossy=False if (_o.data.type=='AREA' and not _o.get('keepgloss')) else _o.visible_glossy
    if _o.type=='LIGHT' and _o.data.type in ('POINT','SPOT'): _o.visible_glossy=False; _o.visible_transmission=False
if os.environ.get("NORENDER"): print("BUILD OK",SC,len(bpy.data.objects)); raise SystemExit(0)
S.cycles.samples=SMP
RP=os.path.splitext(OUT)[0]+'_raw.png'; S.render.image_settings.file_format='PNG'; S.render.filepath=RP
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
x=np.asarray(Image.open(RP).convert('RGB')).astype(np.float32)/255; os.remove(RP)
br=np.clip((x.max(-1,keepdims=True)-0.9)/0.1,0,1)*x
gimg=Image.fromarray((br*255).astype(np.uint8)); hh,ww,_=x.shape
g1=np.asarray(gimg.filter(ImageFilter.GaussianBlur(ww*0.006))).astype(np.float32)/255; g2=np.asarray(gimg.filter(ImageFilter.GaussianBlur(ww*0.022))).astype(np.float32)/255
x=1-(1-x)*(1-np.clip(g1*0.5+g2*0.3,0,1))
yy,xx=np.mgrid[0:hh,0:ww]; r=np.hypot((xx-ww/2)/(ww/2),(yy-hh/2)/(hh/2))
x=x*(1-0.3*np.clip(r-0.4,0,1)**1.6)[...,None]
k=0.5; x=(x*(1-0.07*k))**(1+0.22*k); x=x+0.05*k*np.sin((x-0.5)*np.pi)
l=(x*np.array([0.2126,0.7152,0.0722],dtype=np.float32)).sum(-1,keepdims=True); x=l+(x-l)*(1+0.3*k)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.5,percent=35,threshold=2)).save(OUT)
