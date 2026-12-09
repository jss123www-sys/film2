import bpy, bmesh, math, os, random
from mathutils import Vector
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rice','lib.py')).read()
exec(src.split("# ---------- materials ----------")[0])
T=CT   # progress inside the scene, 0..1
# ---- world: deep turquoise studio (channel colour), warm key
W.node_tree.nodes["Background"].inputs[0].default_value=(0.005,0.10,0.12,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.5
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,9,0),rotation=(math.pi/2,0,0)); bk=bpy.context.object
put(bk,mat("bk",(0.01,0.25,0.28),0.7,noise=0.05,nscale=20))

wood=mat("wood",(0.42,0.22,0.09),0.45,noise=0.06,nscale=18)
steel=mat("steel",(0.78,0.8,0.84),0.18,metal=1.0,noise=0.01,nscale=300)
handle=mat("handle",(0.06,0.035,0.02),0.35,coat=0.4)
skinR=mat("skinR",(0.52,0.06,0.20),0.35,coat=0.55,noise=0.05,nscale=60)       # red onion skin
cream=mat("cream",(0.95,0.86,0.78),0.4,coat=0.3)
pink=mat("pink",(0.80,0.18,0.42),0.4,coat=0.3)
cellM=mat("cell",(0.9,0.35,0.55),0.1,trans=0.7,ior=1.25,coat=0.5)
enz=mat("enz",(1.0,0.45,0.05),0.2,emit=(1.0,0.4,0.02),es=2.5)
sulf=mat("sulf",(0.95,0.85,0.1),0.2,emit=(0.95,0.8,0.05),es=2.0)
frostM=mat("frost",(0.75,0.9,1.0),0.12,trans=0.6,ior=1.31,emit=(0.5,0.8,1.0),es=0.8)
soil=mat("soil",(0.22,0.10,0.045),0.9,noise=0.5,nscale=70)
gold=mat("gold",(1.0,0.78,0.15),0.2,emit=(1.0,0.7,0.05),es=0.8)
fridgeM=mat("fridge",(0.82,0.86,0.9),0.18,coat=0.5,noise=0.01,nscale=300)

def sph(loc,sc,m,seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object
    o.scale=sc
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def ico(loc,r,m):
    bpy.ops.mesh.primitive_ico_sphere_add(location=loc,radius=r,subdivisions=2); o=bpy.context.object
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def gas(loc,size,col=(0.7,1.0,0.3),dens=0.9,es=1.1,seed=0):
    """soft yellow-green cloud: several overlapping volume blobs with noisy density"""
    r=random.Random(seed)
    m=bpy.data.materials.new("gas"); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out=nt.nodes.new("ShaderNodeOutputMaterial"); v=nt.nodes.new("ShaderNodeVolumePrincipled")
    tc=nt.nodes.new("ShaderNodeTexCoord"); n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=5.5/max(size,0.05); n.inputs["Detail"].default_value=6
    cr=nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value=0.46; cr.inputs["From Max"].default_value=0.68; cr.inputs["To Max"].default_value=dens
    nt.links.new(tc.outputs["Object"],n.inputs["Vector"]); nt.links.new(n.outputs["Fac"],cr.inputs["Value"]); nt.links.new(cr.outputs["Result"],v.inputs["Density"])
    v.inputs["Color"].default_value=(*col,1)
    v.inputs["Emission Color"].default_value=(*col,1); v.inputs["Emission Strength"].default_value=es
    nt.links.new(v.outputs["Volume"],out.inputs["Volume"])
    for i in range(16):
        d=Vector((r.uniform(-1,1),r.uniform(-0.4,0.4),r.uniform(-0.1,1.4)))*size*0.7
        sph(Vector(loc)+d,(size*r.uniform(0.22,0.42),)*3,m,12)
    return m
def frost_crystals(center,rad,n,seed=1):
    r=random.Random(seed)
    for i in range(n):
        a=r.uniform(0,6.28); b=r.uniform(0.1,1.4)
        p=Vector(center)+Vector((rad*math.sin(b)*math.cos(a),rad*math.sin(b)*math.sin(a)*0.6-0.05,rad*math.cos(b)))
        ico(p,r.uniform(0.012,0.03),frostM)
def wood_mat(name="wood2",c1=(0.30,0.14,0.05),c2=(0.58,0.32,0.13)):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,9,1)
    w=nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value=5; w.inputs["Distortion"].default_value=5; w.inputs["Detail"].default_value=3
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(*c1,1); cr.color_ramp.elements[1].color=(*c2,1)
    bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=0.15
    nt.links.new(tc.outputs["Object"],mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"],w.inputs["Vector"])
    nt.links.new(w.outputs["Fac"],cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"],b.inputs["Base Color"])
    nt.links.new(w.outputs["Fac"],bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.42; b.inputs["Coat Weight"].default_value=0.2
    return m
woodB=wood_mat()
def frost_skin():
    m=bpy.data.materials.new("skinF"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=55; n.inputs["Detail"].default_value=8
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.48; cr.color_ramp.elements[0].color=(0.52,0.06,0.20,1); cr.color_ramp.elements[1].position=0.62; cr.color_ramp.elements[1].color=(0.88,0.96,1.0,1)
    nt.links.new(n.outputs["Fac"],cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.3; b.inputs["Coat Weight"].default_value=0.6
    return m
skinF=frost_skin()
def board(x=0,y=0,z=-0.06):
    return box("board",(x,y,z),(3.2,1.8,0.12),woodB,0.03)
def knife(loc,rot,L=0.9):
    me=bpy.data.meshes.new("bl"); P=[(-0.1,0,0.24),(0.82,0,0.24),(0.98,0,0.12),(0.86,0,0.0),(-0.1,0,0.0)]
    me.from_pydata([(p[0]*L/0.9,0,p[2]) for p in P],[],[(0,4,3,2,1)]); me.update()
    o=bpy.data.objects.new("bl",me); bpy.context.collection.objects.link(o)
    sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=0.014; sd.offset=0
    bv=o.modifiers.new("b","BEVEL"); bv.width=0.003; bv.segments=2
    for p in me.polygons: p.use_smooth=True
    put(o,steel)
    h=box("hd",(0,0,0.12),(0.40,0.05,0.10),handle,0.02); h.location=(-0.30*L/0.9,0,0.12)
    for xr in (-0.42,-0.30,-0.18):
        r=sph((xr,-0.027,0.12),(0.012,)*3,steel,8); r.parent=o
    h.parent=o
    o.location=loc; o.rotation_euler=rot
    return o
def props(shift=0.0):
    # bowl with onion skins, garlic, towel, loose skin strips
    lathe("bowl",[(0.0,0.0),(0.18,0.0),(0.30,0.06),(0.40,0.20),(0.42,0.26),(0.38,0.26),(0.27,0.10),(0.0,0.05)],mat("bowlm",(0.80,0.42,0.22),0.2,coat=0.8),loc=(-0.62+shift,1.05,0.0))
    for i in range(5): ico((-0.62+shift+0.06*i-0.12,1.05,0.18),0.1,skinR)
    g=sph((0.05+shift,0.75,0.11),(0.2,0.2,0.16),cream,24)
    bpy.ops.mesh.primitive_cone_add(radius1=0.04,radius2=0.0,depth=0.14,location=(0.05+shift,0.75,0.30)); put(bpy.context.object,cream)
    box("towel",(0.75+shift,0.35,-0.0),(0.7,0.5,0.025),mat("tow",(0.8,0.2,0.12),0.9,noise=0.2,nscale=300),0.01,rot=(0,0,0.25))
    r=random.Random(3)
    for i in range(4):
        box("peel",(r.uniform(-0.9,0.9)+shift,r.uniform(-0.55,-0.25),0.003),(0.12,0.05,0.004),skinR,0.002,rot=(0,0,r.uniform(0,3)))
def onion_dome_half(center,R=0.5,h=0.62,layers=7,ydir=-1,skin=None):
    """half onion, flat face toward the camera (-y): concentric domes, inner ones a hair closer to camera"""
    for k in range(layers):
        f=1.0-k*(0.85/layers)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32); o=bpy.context.object
        me=o.data; bm_=bmesh.new(); bm_.from_mesh(me)
        bmesh.ops.bisect_plane(bm_,geom=bm_.verts[:]+bm_.edges[:]+bm_.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True)
        be=[e for e in bm_.edges if e.is_boundary]
        if be: bmesh.ops.contextual_create(bm_,geom=be)
        bm_.to_mesh(me); bm_.free()
        for p in me.polygons: p.use_smooth=True
        o.scale=(R*f,R*f,h*f); o.location=(center[0],center[1]-0.004*k,center[2])
        put(o,cream if k%2==0 else pink)
    # outer red skin ring, slightly bigger shell behind the cut face (thin)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32); o=bpy.context.object
    me=o.data; bm_=bmesh.new(); bm_.from_mesh(me)
    bmesh.ops.bisect_plane(bm_,geom=bm_.verts[:]+bm_.edges[:]+bm_.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True)
    bm_.to_mesh(me); bm_.free()
    o.scale=(R*1.04,R*1.04,h*1.04); o.location=(center[0],center[1]+0.012,center[2])
    for p in me.polygons: p.use_smooth=True
    put(o,skin or skinR)
def onion_whole(loc,R=0.5,h=0.62,rotz=0.0):
    pv=bpy.data.objects.new("on",None); bpy.context.collection.objects.link(pv); pv.location=loc; pv.rotation_euler=(0,0,rotz)
    prof=[]
    for i in range(0,25):
        t=-math.pi/2+math.pi*0.92*i/24
        prof.append((R*math.cos(t)+0.0,h*math.sin(t)))
    top=prof[-1][1]
    for j in range(1,7):
        u=j/6; prof.append((max(0.012,R*0.35*(1-u)),top+0.34*u))
    prof[0]=(0.0,prof[0][1])
    o=lathe("onion",prof,skinR,loc=(0,0,h)); o.parent=pv
    return pv
def lights(warm=1.0,cool=1.0):
    light('AREA',(-3.0,-5,3.0),420*warm,(1,0.88,0.7),2.4,rot=(math.radians(55),0,math.radians(-32)))
    light('AREA',(3.5,-4,0.8),130*cool,(0.55,0.8,1.0),3.0,rot=(math.radians(80),0,math.radians(35)))
    light('AREA',(0,-6,-1.0),50,(1,0.9,0.8),5.0,rot=(math.radians(100),0,0))
    light('AREA',(0.5,4,3.0),140,(1.0,0.7,0.35),3.0,rot=(math.radians(-110),0,0))   # weak warm rim

enzB=mat("cenz",(0.3,0.5,1.0),0.2,emit=(0.2,0.45,1.0),es=2.5)
wallM=mat("wall",(0.85,0.25,0.48),0.12,trans=0.55,ior=1.2,coat=0.6)
cytoM=mat("cyto",(0.98,0.65,0.55),0.2,trans=0.3,emit=(0.9,0.3,0.25),es=0.12)
vacM=mat("vac",(0.95,0.8,0.15),0.1,trans=0.6,ior=1.2,emit=(1.0,0.75,0.05),es=0.35)
def plant_cell(x,z,mix=0.0,cold=False,seed=0,w=0.6,h=0.5):
    box("w",(x,0.2,z),(w,0.42,h),wallM if not cold else frostM,0.09)
    box("cy",(x,0.12,z),(w-0.07,0.3,h-0.07),cytoM,0.07)
    sph((x+w*0.2,0.0,z),(w*0.24,0.12,h*0.30),vacM,20)    # vacuole with sulfur compounds
    r=random.Random(seed)
    for k in range(6):
        ex=x-w*0.28+r.uniform(-0.05,0.05)+mix*w*0.38*r.random(); ez=z+r.uniform(-h*0.3,h*0.3)
        sph((ex,-0.02,ez),(0.026,)*3,enzB if cold else enz,10)
def onion_hero(x,cold,T,knife_z=None):
    onion_dome_half((x,0.0,0.36),0.36,0.42,skin=skinF if cold else skinR)
    if cold: frost_crystals((x,-0.22,0.36),0.38,110,seed=5)
    if knife_z is not None: knife((x-0.42,-0.14,knife_z),(0,math.radians(-5),0))
def wisp_dots(c,size,n,seed=0):
    r=random.Random(seed); m=mat("wd",(0.8,1.0,0.35),0.3,emit=(0.8,1.0,0.3),es=5)
    for i in range(n):
        d=Vector((r.uniform(-1,1),r.uniform(-0.5,0.5),r.uniform(0,1.3)))*size
        sph(Vector(c)+d,(0.012,)*3,m,6)
if SCN==1:    # HOOK
    board(0,0); props()
    onion_hero(-0.58,False,T,0.8-0.5*T); onion_hero(0.58,True,T,0.8-0.5*T)
    gas((-0.58,-0.28,0.8+0.6*T),0.38+0.45*T,seed=2); wisp_dots((-0.58,-0.28,0.8),0.5+0.4*T,40,2)
    gas((0.58,-0.28,0.85),0.06,dens=0.8,seed=3)
    camera(Vector((0.25*T-0.12,-2.9+0.4*T,0.85)),Vector((0,0,0.55)),lens=34,fstop=4.5)
    lights()
elif SCN==3:  # INSIDE the onion
    mix=sm(T*1.3-0.2)
    for ix in range(-1,2):
        for iz in range(0,4):
            plant_cell(ix*0.66,iz*0.58-0.1,mix if iz>=1 else 0.0,seed=ix*7+iz)
    knife((-0.5,-0.2,1.9-1.6*T),(0,math.radians(-4),0),0.9)
    if mix>0.2:
        for k in range(3): gas((-0.3+k*0.35,-0.3,0.2+0.5*k*mix),0.2+0.28*mix,seed=k)
        wisp_dots((0,-0.3,0.4),0.6,40,5)
    camera(Vector((0.4-0.5*T,-2.7,1.0)),Vector((0,0,0.9)),lens=40,fstop=3.4)
    lights()
elif SCN==4:  # COLD vs WARM (stacked)
    plant_cell(0,1.75,0.7,False,1,1.5,1.2); plant_cell(0,-0.15,0.05,True,2,1.5,1.2)
    frost_crystals((0,-0.2,-0.15),0.7,160,seed=4)
    gas((0,-0.4,2.5),0.7,seed=8); wisp_dots((0,-0.4,2.3),0.8,50,8); gas((0,-0.4,0.55),0.07,dens=0.8,seed=9)
    camera(Vector((0.3*T-0.15,-5.2,1.0)),Vector((0,0,0.85)),lens=36,fstop=5.0)
    lights()
elif SCN==5:  # SOIL
    for sx,rich in ((1.5,1),(-0.3,0)):
        box("sub",(0,0.1,sx-0.62),(2.0,1.2,0.45),mat("sub",(0.34,0.17,0.08),0.9,noise=0.5,nscale=60),0.04)
        box("top",(0,0.1,sx-0.18),(2.0,1.2,0.45),soil,0.04)
        r=random.Random(rich+11)
        for k in range(70 if rich else 6):
            ico((r.uniform(-0.9,0.9),-0.5,sx-0.8+r.uniform(0,0.65)),r.uniform(0.02,0.05),gold)
        for k in range(5): ico((r.uniform(-0.9,0.9),-0.52,sx-0.7+r.uniform(0,0.6)),r.uniform(0.05,0.09),mat("stone",(0.35,0.33,0.30),0.7,noise=0.3,nscale=80))
        for k in range(28):   # grass blades on the top edge
            gx=r.uniform(-0.95,0.95); bpy.ops.mesh.primitive_cone_add(radius1=0.025,radius2=0.0,depth=0.35*r.uniform(0.6,1.2),location=(gx,-0.5,sx+0.17),rotation=(0,r.uniform(-0.3,0.3),0)); put(bpy.context.object,mat("gr",(0.12,0.45,0.08),0.5))
        onion_dome_half((0,-0.55,sx+0.28),0.34,0.38,layers=6)
        for k in range(14):   # roots
            a=r.uniform(-0.9,0.9); bpy.ops.mesh.primitive_cylinder_add(radius=0.006,depth=0.28,location=(a*0.22,-0.55,sx-0.02),rotation=(0,a*0.4,0),vertices=6); put(bpy.context.object,cream)
        if rich: sph((0,-0.6,sx+0.28),(0.40,0.18,0.44),mat("gl",(1,0.9,0.2),0.5,emit=(1,0.85,0.1),es=0.7,trans=0.9),24)
    camera(Vector((0.2*T-0.2,-5.4,0.95)),Vector((0,0,0.8)),lens=34,fstop=5.0)
    lights()
elif SCN==6:  # PAYOFF
    fr=mat("fr",(0.88,0.9,0.94),0.2,coat=0.5); FX=0.0; FY=2.4
    box("back",(FX,FY+0.7,1.2),(2.0,0.1,2.8),fr,0.02); box("lw",(FX-1.0,FY,1.2),(0.1,1.5,2.8),fr,0.02); box("rw",(FX+1.0,FY,1.2),(0.1,1.5,2.8),fr,0.02)
    box("top",(FX,FY,2.6),(2.0,1.5,0.1),fr,0.02); box("bot",(FX,FY,-0.2),(2.0,1.5,0.1),fr,0.02)
    for zz in (0.55,1.3,2.0): box("sh",(FX,FY,zz),(1.9,1.4,0.04),mat("glass",(0.7,0.9,1.0),0.05,trans=0.8,coat=1.0),0.01)
    for k,(cx,cz,cc) in enumerate(((-0.6,0.8,(0.8,0.1,0.1)),(-0.1,0.8,(0.2,0.5,0.2)),(0.5,0.8,(0.9,0.8,0.2)),(-0.5,1.55,(0.3,0.3,0.8)),(0.3,1.55,(0.9,0.5,0.1)),(-0.2,2.3,(0.7,0.2,0.5)))):
        box("it%d"%k,(FX+cx,FY,cz),(0.34,0.34,0.36),mat("itm%d"%k,cc,0.35,coat=0.5),0.04)
    light('AREA',(FX,FY-1.0,1.4),160,(0.55,0.8,1.0),2.5,rot=(math.radians(90),0,0))
    for i in range(50):
        r=random.Random(i); sph((r.uniform(-0.9,0.9),r.uniform(0.4,2.0)-0.2*T*3,r.uniform(0.0,1.3)-0.3*T),(0.04,0.04,0.035),frostM,10)
    board(0,0); props(0.0)
    onion_hero(0.0,True,T,0.7-0.3*T)
    gas((0.0,-0.28,0.85),0.07,dens=0.8,seed=1)
    camera(Vector((0.4-0.5*T,-3.3,0.95)),Vector((0,0.6,0.85)),lens=36,fstop=4.0)
    lights(1.0,0.5)

S.render.use_motion_blur=False
bpy.ops.render.render(write_still=True)
