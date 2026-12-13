# Stove igniter v2 (script v3, hook 2 "בכיריים שלכם יש ברק קטן"), Levi's 13.12 rules: subject centred and close,
# named part highlighted when it is said, a real (blurred) kitchen behind, no flat backdrop, one eased move per shot.
# SCN 1..12 (shot list in videos/solar-igniter/igniter-shotlist-v2.md), TS 0..1 inside the shot.
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,'scenes.py')).read()
head,tail=src.split("# ---------------- scenes ----------------")
exec(head)
exec(open(os.path.join(HERE,'..','common','fastprims.py')).read())   # fast bmesh primitives (build time)

# ---- the spark rod must read as a porcelain insulator with a metal electrode, not a candle:
# glossy white porcelain, three ridges, a steel mounting nut on the hob top, and a thicker bright steel electrode bent to the burner
cer.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.62,0.61,0.58,1)
cer.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=0.12
try: cer.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=1.0
except Exception: pass
steelE=mat("steelE",(0.85,0.85,0.88),0.18,metal=1.0)
_burner0=burner
def burner(key,lit=0.0,spk=False,cut=False,seed=1):
    r=_burner0(key,lit,spk,cut,seed)
    x,y,rb=BUR[key]; e,a=electrode_pos(key)
    if not cut:
        for zz in (HZ+0.35,HZ+0.65,HZ+0.95):
            bpy.ops.mesh.primitive_torus_add(location=(e.x,e.y,zz),major_radius=0.2,minor_radius=0.028,major_segments=32,minor_segments=10); put(bpy.context.object,cer)
    cyl((e.x,e.y,HZ+0.36-0.18),0.3,0.12,steelE,seg=6)                     # hex nut that holds it on the hob top
    tip=Vector((x+math.cos(a)*(rb+0.12),y+math.sin(a)*(rb+0.12),HZ+1.0))
    tubePoly([Vector((e.x,e.y,HZ+1.02)),Vector((e.x,e.y,HZ+1.18)),tip.lerp(Vector((e.x,e.y,HZ+1.18)),0.45)],0.07,steelE)
    return r
post=tail.split('if os.environ.get("NORENDER"):')[1]
SC=int(os.environ.get("SCN","1")); U=sm(T)
def cone_sharp(base,dirv,r,L,m,seg=16):
    d=Vector(dirv).normalized(); bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=0.0,depth=L,location=tuple(Vector(base)+d*L/2),rotation=d.to_track_quat('Z','Y').to_euler())
    o=bpy.context.object
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
FLB=emit_fade("flameB2",(0.12,0.38,1.0),5,0.4); FLI=emit_fade("flameI2",(0.55,0.85,1.0),8,0.6)
def flame(c,rb,h=1.0,n=56):
    # gas flames as thin, pointed blue cones (the old rounded cones read as water drops)
    rr=random.Random(5)
    for k in range(n):
        a=2*math.pi*k/n; out=Vector((math.cos(a),math.sin(a),0)); o=Vector((c[0],c[1],c[2]))+out*(rb+0.03)
        dv=out*0.5+Vector((0,0,0.87)); L=(0.75+rr.uniform(-0.08,0.1))*h
        cone_sharp(o,dv,0.05,L,FLB); cone_sharp(o+dv.normalized()*0.02,dv,0.025,L*0.45,FLI,10)
    light('POINT',(c[0],c[1],c[2]+0.6),150*h,(0.3,0.5,1.0),size=1.0)
SPK_CORE=emit("spkCore",(0.85,0.92,1.0),30); SPK_HALO=emit_fade("spkHalo",(0.35,0.55,1.0),5,0.35); SPK_W=1.0
def spark(a,b,seed=1,r=0.035,n=9,amp=0.18,le=60):
    # a thin, sharp lightning line (the old thick tube read as a white cloud): bright core + faint blue halo
    a=Vector(a); b=Vector(b); d=b-a; rr=random.Random(seed); side=d.orthogonal().normalized(); up=d.cross(side).normalized()
    n=max(n,10); amp=max(amp,0.06)
    pts=[a+d*(k/n)+(side*rr.uniform(-amp,amp)+up*rr.uniform(-amp,amp))*(0 if k in (0,n) else 1) for k in range(n+1)]
    tubePoly(pts,0.012*SPK_W,SPK_CORE,4); tubePoly(pts,0.04*SPK_W,SPK_HALO,4)
    light('POINT',tuple((a+b)/2),min(le,12)*SPK_W,(0.6,0.75,1.0),size=0.1)
def lerp(a,b,u): return tuple(a[i]+(b[i]-a[i])*u for i in range(len(a)))
def key_light(e=1.0):
    sb=light('AREA',(0,-6,40),700*e,(1.0,0.97,0.92),size=36); sb.data.shape='RECTANGLE'; sb.data.size_y=20; sb['keepgloss']=1
    k=light('AREA',(-22,-26,30),2000*e,(1.0,0.88,0.72),size=14); aim(k,(0,0,3)); k['keepgloss']=1
    f=light('AREA',(26,-14,16),600*e,(0.7,0.8,1.0),size=12); aim(f,(0,0,3))
def key_on(c,t,e=1.0):
    c=Vector(c); t=Vector(t); L=(t-c).length
    p=c+Vector((-0.4,0,0.6))*L+Vector((0,0,0.2*L))
    l=light('AREA',tuple(p),e*7*L*L,(1.0,0.93,0.84),size=max(1.0,L*0.4)); aim(l,tuple(t)); l['keepgloss']=1
def cam(c,t,lens=40,fstop=4.0,e=1.0):
    clipcam(camera(Vector(c),Vector(t),lens=lens,fstop=fstop)); key_on(c,t,e)
# ---- a real kitchen behind the hob: stone counter round it, tiled wall, wooden cabinets, a window; blurred by depth of field
def kitchen(counter=True):
    stone=mat("stone",(0.42,0.4,0.37),0.3,coat=0.4,noise=0.25,nscale=18)
    if counter:
        for (cx,cy,sx,sy) in [(-30,0,32,60),(30,0,32,60),(0,-24,28,24),(0,18,28,12)]:
            obox("ctr",(cx,cy,HZ/2+0.02),(sx,sy,HZ+0.04),stone,0.15)
        obox("ctrF",(0,-36.5,HZ/2),(92,1.0,HZ+0.3),stone,0.15)
    tiles=mat("tiles",(0.72,0.7,0.64),0.25,coat=0.6)
    m,nt,b=nodes_mat("tilesB"); tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(math.pi/2,0,0)
    nt.links.new(tc.outputs["Object"],mp.inputs["Vector"])
    bk=nt.nodes.new("ShaderNodeTexBrick"); bk.inputs["Scale"].default_value=0.22; bk.inputs["Mortar Size"].default_value=0.012
    bk.inputs["Color1"].default_value=(0.62,0.66,0.62,1); bk.inputs["Color2"].default_value=(0.58,0.62,0.58,1); bk.inputs["Mortar"].default_value=(0.35,0.35,0.33,1)
    nt.links.new(mp.outputs["Vector"],bk.inputs["Vector"]); nt.links.new(bk.outputs["Color"],b.inputs["Base Color"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.4; nt.links.new(bk.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.2; b.inputs["Coat Weight"].default_value=0.5
    obox("wall",(0,24.5,28),(96,1.0,60),m,0.0)
    wd=_wood("cab",(0.42,0.26,0.14),9,'X')
    for cx in (-34,-17,17,34): obox("cab",(cx,21.0,24),(16,6,10),wd,0.2); obox("knobC",(cx+(5 if cx<0 else -5),17.9,20.5),(1.6,0.3,0.4),inox,0.1)
    obox("hood",(0,21.5,25),(30,6,6),inox,0.3); obox("hoodC",(0,22.5,33),(10,4,10),inox,0.2)
    # window on the left with daylight
    obox("winF",(-34,24.0,10),(18,0.6,12),mat("winF",(0.85,0.85,0.82),0.4),0.15)
    obox("winG",(-34,23.6,10),(16,0.2,10),emit("day",(0.75,0.85,1.0),2.2),0.0)
    for x in (-34,): obox("mull",(x,23.4,10),(0.4,0.3,10),mat("winF2",(0.85,0.85,0.82),0.4),0.0)
    # things on the counter: jars, a cutting board, a plant
    for k,(x,y) in enumerate(((-22,14),(-19.5,15),(-17,14.2))):
        lathe("jar",[(0,0),(1.0,0),(1.1,0.3),(1.1,2.6+k*0.5),(0.9,2.9+k*0.5),(0,2.9+k*0.5)],glass("jarG",(0.88,0.9,0.85),0.04),(x,y,HZ),seg=32)
        lathe("jarL",[(0,2.9+k*0.5),(1.0,2.9+k*0.5),(1.0,3.3+k*0.5),(0,3.3+k*0.5)],woodD,(x,y,HZ),seg=32)
    obox("board",(20,14,HZ+0.3),(9,6,0.6),_wood("bd",(0.55,0.35,0.18),12,'X'),0.25,(0,0,0.15))
    lathe("pot2",[(0,0),(1.6,0),(1.9,2.6),(0,2.6)],mat("terra",(0.6,0.28,0.15),0.6,noise=0.2,nscale=40),(27,15,HZ),seg=32)
    for k in range(9): sph((27+math.cos(k)*1.2,15+math.sin(k)*1.2,HZ+3.4+(k%3)*0.6),(0.9,0.9,0.6),mat("leafP",(0.08,0.35,0.1),0.5,noise=0.3,nscale=30),12)
    light('AREA',(-34,18,12),900,(0.75,0.85,1.0),size=12)
    pl=mat("plasterK",(0.62,0.58,0.52),0.7,noise=0.15,nscale=20)
    for (cx,cy,sx,sy) in [(-48,-18,1,86),(48,-18,1,86),(0,-60,96,1)]: obox("roomW",(cx,cy,14),(sx,sy,30),pl,0.0)
HLW=mat("hlW",(0.55,0.8,1.0),0.3,emit=(0.4,0.7,1.0),es=2.5)
def glow_leads():
    for o in bpy.data.objects:
        if o.type=='CURVE' and o.data.materials and o.data.materials[0].name.split('.')[0]=='hvW': o.data.materials[0]=HLW
x,y,rb=BUR["FR"]; eF,aF=electrode_pos("FR"); tipF=Vector((x+math.cos(aF)*(rb+0.07),y+math.sin(aF)*(rb+0.07),HZ+1.05))
def soft_spark(a,b):
    for m in bpy.data.materials:
        n=m.name.split('.')[0]
        if n in ('spark','sparkC'): m.node_tree.nodes['Emission'].inputs[1].default_value=a if n=='spark' else b
if SC in (1,12):   # hook / ending: a big spark jumps from the white stick to the burner (ending: the gas is already lit)
    key_light(0.8); kitchen(); BIGSPARK=True
    soft_spark(12,22); hob(spk=("FR",),lit={"FR":1.0 if SC==12 else 0.0},turn={"FR":-math.radians(60)},grates=False)
    o=(tipF.x-2.7,tipF.y-2.9,HZ+3.0) if SC==1 else (tipF.x-3.0,tipF.y-3.2,HZ+3.2)
    o2=(tipF.x-2.1,tipF.y-2.3,HZ+2.5)
    tg=tipF.lerp(Vector((eF.x,eF.y,HZ+0.9)),0.6)
    cam(lerp(o,o2,U) if SC==1 else lerp(o2,o,U),tuple(tg),lens=40,fstop=3.5,e=0.6)
elif SC==2:        # "let's lift the hob": the top rises and tilts back, the inside shows
    key_light(); kitchen(); hob(lift=0.45+0.35*U)
    cam(lerp((-15,-38,11),(-13,-35,11),U),(0,0,9.5),lens=28,fstop=5.0,e=0.5)
elif SC==3:        # the white stick beside the burner, cut open: a metal wire runs through it
    key_light(0.8); kitchen(); hob(lift=1.0,cutE="FL")
    e,a=electrode_pos("FL")
    cam(lerp((e.x+2.6,e.y-2.9,HZ+2.0),(e.x+2.1,e.y-2.4,HZ+1.7),U),(e.x,e.y,HZ-0.45),lens=32,fstop=3.0,e=0.6)
elif SC==4:        # all the wires come from one small box, powered from the socket or a battery
    key_light(0.9); kitchen(); hob(lift=1.0); glow_leads()
    cam(lerp((-1,-6,16),(-0.5,-4,14.5),U),(0.5,5.5,1.0),lens=30,fstop=5.0,e=0.5)
elif SC==5:        # the knob turns (the cause)
    key_light(0.9); kitchen(); hob(turn={"FR":-math.radians(70)*U})
    kx=KX["FR"]
    am=mat("arrowM",(1.0,0.75,0.15),0.3,emit=(1.0,0.7,0.1),es=3)       # a curved arrow round the knob: it turns
    tubePoly([Vector((kx+1.55*math.cos(a),KY+1.55*math.sin(a),HZ+1.6)) for a in [math.radians(110-9*i) for i in range(16)]],0.07,am)
    a=math.radians(110-9*15); tip=Vector((kx+1.55*math.cos(a),KY+1.55*math.sin(a),HZ+1.6)); cone_at(tip,Vector((math.sin(a),-math.cos(a),0)),0.2,0.45,am)
    cam(lerp((kx-4.5,KY-8.5,HZ+8.5),(kx-3.8,KY-7.4,HZ+7.4),U),(kx-0.5,KY+1.5,HZ+1.0),lens=36,fstop=4.0,e=0.6)
elif SC==6:        # inside the box: it turns the power into very strong electricity, pulses run out on the wires
    M=Vector((0.0,8.2,1.0)); key_light(0.8); kitchen(); hob(lift=1.0,lid=1.0,pulses=T*2.0,turn={"FR":-math.radians(70)}); glow_leads()
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in ('lid','mod'): bpy.data.objects.remove(o,do_unlink=True)
    # open box: bottom and four walls, so the coil and the board inside show
    for (dx,dy,sx,sy,sz,dz) in [(0,0,4.6,2.8,0.15,0.08),(0,-1.33,4.6,0.14,1.6,0.8),(0,1.33,4.6,0.14,1.6,0.8),(-2.23,0,0.14,2.8,1.6,0.8),(2.23,0,0.14,2.8,1.6,0.8)]:
        obox("modW",(M.x+dx,M.y+dy,0.35+dz),(sx,sy,sz),plast,0.04)
    cam(lerp((M.x-1.8,M.y-5.0,M.z+8.5),(M.x-1.4,M.y-4.2,M.z+7.4),U),tuple(M),lens=42,fstop=4.0,e=0.5)
elif SC==7:        # follow card: calm wide of the lit hob in its kitchen
    key_light(0.8); kitchen(); hob(lit={"FR":1.0},turn={"FR":-math.radians(60)})
    cam(lerp((6,-38,26),(4,-36,25),U),(2,4,6),lens=34,fstop=5.0,e=0.4)
elif SC==8:        # macro: the strong electricity jumps through the air from the stick to the burner, the gas lights
    key_light(0.5); kitchen(); BIGSPARK=True; soft_spark(8,14); hob(spk=("FR",),lit={"FR":0.6},grates=False); S.view_settings.exposure=-1.35
    side=Vector((math.cos(aF+math.pi/2),math.sin(aF+math.pi/2),0))
    c=tipF-side*3.2+Vector((0,0,0.6)); cam(lerp(tuple(c-side*0.5),tuple(c),U),tuple(tipF+Vector((0,0,-0.1))),lens=55,fstop=3.0,e=0.5)
elif SC==9:        # one knob, every burner ticks at once
    key_light(0.7); kitchen(); BIGSPARK=True; SPK_W=7.0; hob(spk=tuple(BUR),lit={"FR":0.8},turn={"FR":-math.radians(70)},grates=False)
    cam(lerp((0,-21,27),(0,-19.5,25.5),U),(0,0.5,3.0),lens=28,fstop=5.0,e=0.4)
elif SC==10:       # the long lighter in the kitchen drawer
    key_light(); kitchen(counter=False); drawer((0,0,0)); obox("ctrB",(0,16,3.0),(96,17,6.0),mat("stone2",(0.42,0.4,0.37),0.3,coat=0.4,noise=0.25,nscale=18),0.15); lighter((-1.5,-0.5,0.4+2.5*sm(0.6+0.4*U)),0.18)
    cam(lerp((-1.5,-19,23),(-1.5,-17,21),U),(-2.0,-0.5,2.5),lens=32,fstop=4.5,e=0.5)
elif SC==11:       # inside the lighter: a small hammer hits a small special stone, and the hit makes electricity
    key_light(0.6); kitchen(counter=False)
    lighter((-1,0,0.0),0.0,cut=True,press=1.0,hit=1.0,spk=1.0)
    for o in list(bpy.data.objects):
        if o.name.split('.')[0]=='trig': bpy.data.objects.remove(o,do_unlink=True)   # the red trigger sat in front of the spring
    for o in bpy.data.objects:   # the stone is the one thing in gold, it is what the narrator names
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0]=='pzs':
            o.data.materials[0]=mat("stoneH",(1.0,0.7,0.2),0.3,coat=0.6,emit=(1.0,0.6,0.15),es=1.4)
    sph((0.95,-0.2,1.55),(0.12,0.3,0.3),emit("hitF",(0.8,0.9,1.0),12),16); light('POINT',(0.95,-0.8,1.55),8,(0.7,0.85,1.0),size=0.2)   # the hit: a bright flash where hammer meets stone
    cam(lerp((0.5,-10.5,5.0),(0.4,-9.5,4.6),U),(0.6,0.1,1.6),lens=34,fstop=4.5,e=0.5)
else: raise SystemExit("unknown SCN")
for _o in bpy.data.objects:
    if _o.type=='LIGHT': _o.visible_camera=False; _o.visible_glossy=False if (_o.data.type=='AREA' and not _o.get('keepgloss')) else _o.visible_glossy
    if _o.type=='LIGHT' and _o.data.type in ('POINT','SPOT'): _o.visible_glossy=False; _o.visible_transmission=False
exec('if os.environ.get("NORENDER"):'+post)
