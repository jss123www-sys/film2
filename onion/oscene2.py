import bpy, bmesh, math, os, random
from mathutils import Vector
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rice','lib.py')).read()
exec(src.split("# ---------- materials ----------")[0])
T=CT   # progress inside the scene, 0..1
W.node_tree.nodes["Background"].inputs[0].default_value=(0.004,0.07,0.09,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.5
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,9,0),rotation=(math.pi/2,0,0)); bk=bpy.context.object
put(bk,mat("bk",(0.008,0.22,0.25),0.7,noise=0.05,nscale=20))

# ---------------- procedural materials ----------------
def nodes_mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes["Principled BSDF"]
def streak_mat(name,base,rough=0.45,coat=0.4,sx=30,sz=2.0,bump=0.5,sss=0.0,var=0.15):
    """paper/skin with fibres stretched along z"""
    m,nt,b=nodes_mat(name)
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(sx,sx,sz)
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=6; n.inputs["Detail"].default_value=12
    mix=nt.nodes.new("ShaderNodeMix"); mix.data_type='RGBA'; mix.inputs[6].default_value=(*base,1)
    dark=(base[0]*(1-var*2),base[1]*(1-var*2),base[2]*(1-var*2),1); mix.inputs[7].default_value=dark
    bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=bump
    nt.links.new(tc.outputs["Object"],mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"],n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"],mix.inputs[0]); nt.links.new(mix.outputs[2],b.inputs["Base Color"])
    nt.links.new(n.outputs["Fac"],bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat
    if sss: b.inputs["Subsurface Weight"].default_value=sss
    return m
skinR=streak_mat("skinR",(0.30,0.035,0.11),rough=0.5,coat=0.5,sx=26,sz=1.6,bump=0.9,var=0.35)
fleshM=streak_mat("fleshM",(0.62,0.10,0.38),rough=0.2,coat=0.9,sx=40,sz=3.5,bump=0.25,sss=0.3,var=0.2)
fleshW=streak_mat("fleshW",(0.97,0.90,0.93),rough=0.25,coat=0.8,sx=40,sz=3.5,bump=0.2,sss=0.3,var=0.08)
paperM=streak_mat("paper",(0.52,0.30,0.13),rough=0.8,coat=0.0,sx=16,sz=1.2,bump=1.0,var=0.3)
rootM=mat("root",(0.88,0.82,0.65),0.6)
def wood_mat(name="wood2",c1=(0.26,0.11,0.04),c2=(0.58,0.31,0.12)):
    m,nt,b=nodes_mat(name)
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,9,1)
    w=nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value=5; w.inputs["Distortion"].default_value=6; w.inputs["Detail"].default_value=4
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(*c1,1); cr.color_ramp.elements[1].color=(*c2,1)
    bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=0.25
    nt.links.new(tc.outputs["Object"],mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"],w.inputs["Vector"])
    nt.links.new(w.outputs["Fac"],cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"],b.inputs["Base Color"])
    nt.links.new(w.outputs["Fac"],bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.4; b.inputs["Coat Weight"].default_value=0.25
    return m
woodB=wood_mat()
def frost_skin():
    m,nt,b=nodes_mat("skinF")
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=70; n.inputs["Detail"].default_value=10
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.42; cr.color_ramp.elements[0].color=(0.30,0.035,0.11,1); cr.color_ramp.elements[1].position=0.58; cr.color_ramp.elements[1].color=(0.9,0.97,1.0,1)
    bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=0.8
    nt.links.new(n.outputs["Fac"],cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"],b.inputs["Base Color"])
    nt.links.new(n.outputs["Fac"],bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.25; b.inputs["Coat Weight"].default_value=0.7
    return m
skinF=frost_skin()
steel=mat("steel",(0.78,0.8,0.84),0.16,metal=1.0,noise=0.01,nscale=300)
handle=mat("handle",(0.06,0.035,0.02),0.35,coat=0.4,noise=0.02,nscale=200)
cream=mat("cream",(0.95,0.86,0.78),0.4,coat=0.3,noise=0.05,nscale=60)
enz=mat("enz",(1.0,0.45,0.05),0.2,emit=(1.0,0.4,0.02),es=3.0)
enzB=mat("cenz",(0.3,0.5,1.0),0.2,emit=(0.2,0.45,1.0),es=3.0)
frostM=mat("frost",(0.8,0.93,1.0),0.1,trans=0.7,ior=1.31,emit=(0.5,0.8,1.0),es=1.0)
gold=mat("gold",(1.0,0.78,0.15),0.2,emit=(1.0,0.7,0.05),es=1.6)
wallM=mat("wall",(0.80,0.18,0.42),0.1,trans=0.6,ior=1.2,coat=0.8,emit=(0.5,0.05,0.2),es=0.25)
cytoM=mat("cyto",(0.98,0.7,0.6),0.2,trans=0.3,emit=(0.9,0.3,0.25),es=0.2,noise=0.04,nscale=90)
nucM=mat("nuc",(0.95,0.55,0.40),0.25,emit=(0.9,0.35,0.15),es=0.6)
vacM=mat("vac",(0.97,0.82,0.12),0.1,trans=0.6,ior=1.2,emit=(1.0,0.75,0.05),es=0.5)

# ---------------- helpers ----------------
def sph(loc,sc,m,seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object
    o.scale=sc
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def ico(loc,r,m,sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(location=loc,radius=r,subdivisions=sub); o=bpy.context.object
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def cyl(a,b,r,m,v=8):
    a=Vector(a); b=Vector(b); d=b-a
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,location=(a+b)/2,vertices=v); o=bpy.context.object
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return put(o,m)
def gas(loc,size,col=(0.7,1.0,0.3),dens=0.8,es=1.1,seed=0):
    r=random.Random(seed)
    m,nt,_=nodes_mat("gas")
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    out=nt.nodes.new("ShaderNodeOutputMaterial"); v=nt.nodes.new("ShaderNodeVolumePrincipled")
    tc=nt.nodes.new("ShaderNodeTexCoord"); n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=6.0/max(size,0.05); n.inputs["Detail"].default_value=8
    cr=nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value=0.46; cr.inputs["From Max"].default_value=0.66; cr.inputs["To Max"].default_value=dens
    nt.links.new(tc.outputs["Object"],n.inputs["Vector"]); nt.links.new(n.outputs["Fac"],cr.inputs["Value"]); nt.links.new(cr.outputs["Result"],v.inputs["Density"])
    v.inputs["Color"].default_value=(*col,1); v.inputs["Emission Color"].default_value=(*col,1); v.inputs["Emission Strength"].default_value=es
    nt.links.new(v.outputs["Volume"],out.inputs["Volume"])
    for i in range(18):
        a=r.uniform(0,6.28); rr=r.uniform(0,1)
        d=Vector((math.cos(a)*rr*0.8,r.uniform(-0.3,0.3),r.uniform(-0.1,1.5)))*size*0.7
        sph(Vector(loc)+d,(size*r.uniform(0.18,0.38),)*3,m,12)
    # flowing wisps: dots following a spiral path
    dm=mat("wd",(0.8,1.0,0.35),0.3,emit=(0.8,1.0,0.3),es=6)
    for i in range(46):
        u=i/46.0; a=u*9+seed
        p=Vector(loc)+Vector((math.sin(a)*size*0.55*(0.3+u),math.cos(a*0.7)*size*0.15,u*size*2.0))
        sph(p,(0.011*(1.2-u),)*3,dm,6)
def frost_needles(center,rad,n,seed=1,front=True):
    r=random.Random(seed)
    for i in range(n):
        a=r.uniform(-1.2,1.2) if front else r.uniform(0,6.28); b=r.uniform(0.05,1.5)
        d=Vector((rad*math.sin(b)*math.sin(a),-rad*math.sin(b)*math.cos(a)*0.55,rad*math.cos(b)))
        p=Vector(center)+d; ln=r.uniform(0.03,0.09)
        bpy.ops.mesh.primitive_cone_add(radius1=0.006,radius2=0.0,depth=ln,location=p+d.normalized()*ln*0.4,vertices=5)
        o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); put(o,frostM)
def board(x=0,y=0,z=-0.06):
    return box("board",(x,y,z),(3.4,2.0,0.14),woodB,0.035)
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
    h.parent=o; o.location=loc; o.rotation_euler=rot
    return o
def half_dome(R,h,k,cut=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=72,ring_count=36); o=bpy.context.object
    me=o.data; bm_=bmesh.new(); bm_.from_mesh(me)
    bmesh.ops.bisect_plane(bm_,geom=bm_.verts[:]+bm_.edges[:]+bm_.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True)
    if cut:
        be=[e for e in bm_.edges if e.is_boundary]
        if be: bmesh.ops.contextual_create(bm_,geom=be)
    bm_.to_mesh(me); bm_.free()
    for p in me.polygons: p.use_smooth=True
    o.scale=(R,R,h); return o
def onion_half(center,R=0.36,h=0.42,layers=9,skin=None,seed=0):
    """cut onion, flat wet face toward the camera: alternating magenta / pale rings of uneven thickness, root plate, papery neck"""
    r=random.Random(seed); f=1.0
    for k in range(layers):
        o=half_dome(R*f,h*f,k); o.location=(center[0],center[1]-0.0035*k,center[2])
        put(o,fleshM if k%2==0 else fleshW)
        f-=r.uniform(0.07,0.12)
        if f<0.12: break
    o=half_dome(R*1.045,h*1.045,0,cut=False); o.location=(center[0],center[1]+0.012,center[2]); put(o,skin or skinR)
    # root plate with hairs at the bottom, dry papery neck at the top
    ico((center[0],center[1]+0.01,center[2]-h*1.0),0.06,paperM)
    rr=random.Random(seed+9)
    for i in range(16):
        a=rr.uniform(0,6.28); ln=rr.uniform(0.05,0.11)
        cyl((center[0],center[1]+0.01,center[2]-h*1.0),(center[0]+math.cos(a)*ln,center[1]+0.01+math.sin(a)*ln*0.5,center[2]-h*1.0-ln*0.8),0.0035,rootM,5)
    bpy.ops.mesh.primitive_cone_add(radius1=0.045,radius2=0.008,depth=0.2,location=(center[0],center[1]+0.015,center[2]+h*1.04+0.06),vertices=14)
    put(bpy.context.object,paperM)
def onion_whole(loc,R=0.34,h=0.4,rotz=0.0,skin=None):
    o=sph(loc,(R,R,h),skin or skinR,64)
    o.rotation_euler=(0,0,rotz); ico((loc[0],loc[1],loc[2]-h*0.98),0.05,paperM)
    for i in range(12):
        a=i/12*6.28; cyl((loc[0],loc[1],loc[2]-h*0.98),(loc[0]+math.cos(a)*0.08,loc[1]+math.sin(a)*0.08,loc[2]-h*1.0-0.06),0.003,rootM,5)
    bpy.ops.mesh.primitive_cone_add(radius1=0.045,radius2=0.008,depth=0.2,location=(loc[0],loc[1],loc[2]+h*0.96+0.07),vertices=14); put(bpy.context.object,paperM)
def ring_slice(loc,rad,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=rad,minor_radius=0.012,major_segments=36,minor_segments=8)
    for p in bpy.context.object.data.polygons: p.use_smooth=True
    put(bpy.context.object,fleshM)
def props(shift=0.0):
    r=random.Random(3)
    lathe("bowl",[(0.0,0.0),(0.18,0.0),(0.30,0.06),(0.40,0.20),(0.42,0.26),(0.38,0.26),(0.27,0.10),(0.0,0.05)],mat("bowlm",(0.80,0.40,0.20),0.2,coat=0.8),loc=(-0.62+shift,1.1,0.0))
    for i in range(5): onion_whole((-0.62+shift+0.07*i-0.14,1.1,0.2),0.09,0.1,r.uniform(0,3))
    g=sph((0.18+shift,0.8,0.11),(0.2,0.2,0.16),cream,32)
    for k in range(7):
        a=k/7*6.28; cyl((0.18+shift,0.8,0.27),(0.18+shift+math.cos(a)*0.18,0.8+math.sin(a)*0.18,0.1),0.004,mat("gl",(0.7,0.6,0.5),0.6),5)
    bpy.ops.mesh.primitive_cone_add(radius1=0.04,radius2=0.0,depth=0.14,location=(0.18+shift,0.8,0.30)); put(bpy.context.object,cream)
    box("towel",(0.85+shift,0.35,0.0),(0.8,0.55,0.025),mat("tow",(0.75,0.15,0.10),0.9,noise=0.25,nscale=350),0.01,rot=(0,0,0.25))
    lathe("oil",[(0.0,0.0),(0.07,0.0),(0.07,0.30),(0.03,0.40),(0.03,0.52),(0.0,0.52)],mat("oilg",(0.35,0.5,0.1),0.05,trans=0.8,ior=1.45,coat=1.0),loc=(1.1+shift,1.0,0.0))
    ring_slice((-0.15+shift,-0.5,0.012),0.11,(0.1,0,0.0)); ring_slice((0.05+shift,-0.62,0.012),0.08,(0.05,0,0.0))
    for i in range(3): ring_slice((0.28+shift+0.03*i,-0.55-0.02*i,0.012+0.02*i),0.1-0.02*i,(0.08,0,0))
    for i in range(5):
        box("peel",(r.uniform(-0.9,0.9)+shift,r.uniform(-0.8,-0.3),0.003),(0.11,0.05,0.004),skinR,0.002,rot=(0,0,r.uniform(0,3)))
def lights(warm=1.0,cool=1.0):
    light('AREA',(-3.0,-5,3.0),520*warm,(1,0.82,0.6),2.4,rot=(math.radians(55),0,math.radians(-32)))
    light('AREA',(3.5,-4,0.8),120*cool,(0.5,0.78,1.0),3.0,rot=(math.radians(80),0,math.radians(35)))
    light('AREA',(0,-6,-1.0),45,(1,0.9,0.8),5.0,rot=(math.radians(100),0,0))
    light('AREA',(0.5,4,3.0),180,(1.0,0.65,0.3),3.0,rot=(math.radians(-110),0,0))   # warm rim
def plant_cell(x,z,mix=0.0,cold=False,seed=0,w=0.6,h=0.5,y=0.0):
    box("w",(x,0.2+y,z),(w,0.42,h),wallM if not cold else frostM,0.17)
    box("cy",(x,0.12+y,z),(w-0.1,0.3,h-0.1),cytoM,0.12)
    sph((x+w*0.2,y-0.0,z),(w*0.22,0.1,h*0.28),vacM,20)             # vacuole with sulfur compounds
    sph((x-w*0.18,y-0.02,z+h*0.12),(w*0.07,0.05,w*0.07),nucM,16)     # nucleus
    r=random.Random(seed)
    for k in range(7):
        ex=x-w*0.28+r.uniform(-0.05,0.05)+mix*w*0.38*r.random(); ez=z+r.uniform(-h*0.32,h*0.32)
        sph((ex,y-0.03,ez),(0.024,)*3,enzB if cold else enz,10)
def tissue(rows,cols,mixrow,mix,seed=0,y=0.0,scale=1.0,cold=False,x0=0.0,z0=0.0):
    r=random.Random(seed)
    for iz in range(rows):
        for ix in range(cols):
            w=r.uniform(0.52,0.68)*scale; h=r.uniform(0.44,0.58)*scale
            x=(ix-(cols-1)/2)*0.68*scale+(0.34*scale if iz%2 else 0)+x0
            plant_cell(x,z0+iz*0.56*scale,mix if iz>=mixrow else 0.0,cold,seed+ix*5+iz,w,h,y)
def bokeh_cells(y,n,seed=0,zr=(-0.5,3.0)):
    r=random.Random(seed); m=mat("bk",(0.9,0.3,0.5),0.3,emit=(0.8,0.2,0.4),es=0.6,trans=0.5)
    for i in range(n): sph((r.uniform(-2.2,2.2),y+r.uniform(0,1.5),r.uniform(*zr)),(r.uniform(0.25,0.5),0.1,r.uniform(0.2,0.4)),m,16)
def dust(n,seed=0,box_=(1.6,1.6,2.8)):
    r=random.Random(seed); m=mat("dm",(1,0.9,0.6),0.4,emit=(1,0.8,0.4),es=2.5)
    for i in range(n): sph((r.uniform(-box_[0],box_[0]),r.uniform(-1,box_[1]),r.uniform(0,box_[2])),(0.006,)*3,m,5)
def worm(p0,seed=0):
    m=mat("wm",(0.75,0.35,0.35),0.4,coat=0.6,sss=0.0)
    for i in range(18):
        u=i/17; sph((p0[0]+u*0.7,p0[1],p0[2]+0.06*math.sin(u*9)),(0.032*(1-0.4*u),)*3,m,10)

# ============================== SCENES ==============================
if SCN==1:    # HOOK: warm onion pours a cloud, cold frosted onion barely any
    board(0,0); props()
    onion_half((-0.58,0.0,0.4),skin=skinR,seed=1); onion_half((0.58,0.0,0.4),skin=skinF,seed=2)
    frost_needles((0.58,-0.18,0.4),0.37,120,seed=5)
    knife((-0.95,-0.14,0.62-0.2*T),(0,math.radians(-3),0)); knife((0.21,-0.14,0.62-0.2*T),(0,math.radians(-3),0))
    gas((-0.58,-0.3,0.85+0.5*T),0.4+0.5*T,seed=2)
    gas((0.58,-0.3,0.9),0.06,dens=0.8,seed=3)
    dust(60,1)
    camera(Vector((0.25*T-0.12,-2.9+0.4*T,0.85)),Vector((0,0,0.55)),lens=34,fstop=4.5)
    lights()
elif SCN==3:  # INSIDE the onion
    mix=sm(T*1.3-0.2)
    bokeh_cells(1.6,10,1,(-0.4,2.6))
    tissue(4,3,1,mix,seed=3,scale=1.0,x0=0.0,z0=-0.1)
    knife((-0.5,-0.25,1.9-1.6*T),(0,math.radians(-4),0))
    if mix>0.2:
        for k in range(3): gas((-0.3+k*0.35,-0.3,0.2+0.5*k*mix),0.2+0.28*mix,seed=k)
    dust(70,3)
    camera(Vector((0.4-0.5*T,-2.7,1.0)),Vector((0,0,0.9)),lens=40,fstop=3.4)
    lights()
elif SCN==4:  # COLD vs WARM (stacked)
    bokeh_cells(1.8,8,4,(-1.0,3.2))
    plant_cell(0,1.8,0.8,False,1,1.5,1.2); plant_cell(0,-0.1,0.05,True,2,1.5,1.2)
    frost_needles((0,-0.2,-0.1),0.75,150,seed=4,front=True)
    box("ice",(0,-0.1,-0.78),(1.9,0.9,0.18),frostM,0.06)
    gas((0,-0.45,2.55),0.75,seed=8); gas((0,-0.45,0.5),0.06,dens=0.8,seed=9)
    dust(60,4)
    camera(Vector((0.3*T-0.15,-5.2,1.0)),Vector((0,0,0.85)),lens=36,fstop=5.0)
    lights()
elif SCN==5:  # SOIL: rich dark sulfur soil + strong glowing bulb vs poor pale soil
    for sx,rich in ((1.55,1),(-0.3,0)):
        sc=mat("so%d"%rich,(0.20,0.085,0.035) if rich else (0.52,0.40,0.27),0.9,noise=0.9,nscale=90)
        sb=mat("su%d"%rich,(0.30,0.14,0.06) if rich else (0.60,0.50,0.36),0.9,noise=0.7,nscale=60)
        box("sub",(0,0.1,sx-0.62),(2.0,1.2,0.45),sb,0.04); box("top",(0,0.1,sx-0.18),(2.0,1.2,0.45),sc,0.04)
        r=random.Random(rich+11)
        for k in range(110 if rich else 5):
            ico((r.uniform(-0.9,0.9),-0.5,sx-0.8+r.uniform(0,0.65)),r.uniform(0.02,0.055),gold,1)
        for k in range(26): ico((r.uniform(-0.9,0.9),-0.52,sx-0.8+r.uniform(0,0.65)),r.uniform(0.025,0.07),mat("stone%d"%k,(0.3+0.1*r.random(),0.28+0.1*r.random(),0.25),0.75,noise=0.3,nscale=80),1)
        for k in range(46):
            gx=r.uniform(-0.95,0.95); bpy.ops.mesh.primitive_cone_add(radius1=0.02,radius2=0.0,depth=0.4*r.uniform(0.5,1.3),location=(gx,-0.5,sx+0.19),rotation=(r.uniform(-0.2,0.2),r.uniform(-0.45,0.45),0),vertices=5); put(bpy.context.object,mat("gr",(0.10+0.1*r.random(),0.45,0.07),0.5,noise=0.1,nscale=40))
        onion_half((0,-0.55,sx+0.3),0.34,0.38,layers=8,seed=rich)
        # branching roots
        for k in range(9):
            a=r.uniform(-1.0,1.0); p=Vector((0.28*a*0.5,-0.55,sx-0.02))
            for d in range(3):
                q=p+Vector((a*0.12*(d+1),0,-0.12))
                cyl(p,q,0.006*(3-d)/2,rootM,5); p=q
                if d==1: cyl(p,p+Vector((0.07*(1 if a>0 else -1),0,-0.07)),0.0035,rootM,5)
    worm((-0.8,-0.52,1.35-0.25)) if False else None
    dust(50,5)
    camera(Vector((0.2*T-0.2,-5.4,0.95)),Vector((0,0,0.8)),lens=34,fstop=5.0)
    lights()
elif SCN==6:  # PAYOFF: open fridge, frosted onion, tiny cloud
    fr=mat("fr",(0.30,0.42,0.55),0.18,coat=0.6,noise=0.02,nscale=250); FX=0.0; FY=2.5
    box("back",(FX,FY+0.7,1.2),(2.1,0.1,2.8),fr,0.02); box("lw",(FX-1.05,FY,1.2),(0.1,1.5,2.8),fr,0.02); box("rw",(FX+1.05,FY,1.2),(0.1,1.5,2.8),fr,0.02)
    box("top",(FX,FY,2.6),(2.1,1.5,0.1),fr,0.02); box("bot",(FX,FY,-0.2),(2.1,1.5,0.1),fr,0.02)
    box("led",(FX,FY-0.55,2.52),(1.6,0.06,0.05),mat("led",(0.5,0.9,1.0),0.1,emit=(0.5,0.9,1.0),es=12),0.01)
    gl=mat("glass",(0.7,0.9,1.0),0.05,trans=0.85,coat=1.0)
    for zz in (0.55,1.3,2.0): box("sh",(FX,FY,zz),(2.0,1.4,0.04),gl,0.01)
    r=random.Random(7)
    for k,(cx,cz,cc) in enumerate(((-0.7,0.8,(0.85,0.12,0.1)),(-0.35,0.8,(0.2,0.55,0.2)),(0.35,0.8,(0.95,0.8,0.2)),(0.7,0.8,(0.3,0.3,0.85)),(-0.5,1.55,(0.9,0.5,0.1)),(0.5,1.55,(0.6,0.2,0.5)),(-0.3,2.3,(0.7,0.2,0.5)))):
        if k%2==0: lathe("bt%d"%k,[(0.0,0.0),(0.08,0.0),(0.08,0.28),(0.035,0.38),(0.035,0.46),(0.0,0.46)],mat("bm%d"%k,cc,0.15,trans=0.2,coat=1.0),loc=(FX+cx,FY,cz-0.17))
        else: box("it%d"%k,(FX+cx,FY,cz),(0.3,0.3,0.34),mat("itm%d"%k,cc,0.35,coat=0.5),0.04)
    for k in range(6): sph((FX+r.uniform(-0.8,0.8),FY-0.5,1.4+0.02*k),(0.07,)*3,mat("tm%d"%k,(0.8,0.1,0.08),0.2,coat=0.7),20)
    light('AREA',(FX,FY-1.0,1.4),90,(0.55,0.8,1.0),2.5,rot=(math.radians(90),0,0))
    for i in range(60):
        rr=random.Random(i); sph((rr.uniform(-0.9,0.9),rr.uniform(0.2,2.0)-0.2*T*3,rr.uniform(-0.05,1.2)-0.3*T),(0.04,0.04,0.035),frostM,10)
    board(0,0); props(0.0)
    onion_half((0.0,0.0,0.4),skin=skinF,seed=7); frost_needles((0.0,-0.18,0.4),0.37,120,seed=6)
    knife((-0.42,-0.14,0.8-0.3*T),(0,math.radians(-5),0))
    gas((0.0,-0.3,0.9),0.06,dens=0.8,seed=1)
    dust(40,6)
    camera(Vector((0.4-0.5*T,-3.3,0.95)),Vector((0,0.6,0.85)),lens=36,fstop=4.0)
    lights(1.0,0.5)


# ---------------- universal detail pass: micro bump + colour variation on every surface, displacement on big meshes ----------------
def detail_pass():
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt=m.node_tree; b=nt.nodes.get("Principled BSDF")
        if not b: continue
        tc=nt.nodes.new("ShaderNodeTexCoord")
        n1=nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value=140; n1.inputs["Detail"].default_value=14; n1.inputs["Roughness"].default_value=0.7
        v=nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=55
        nt.links.new(tc.outputs["Object"],n1.inputs["Vector"]); nt.links.new(tc.outputs["Object"],v.inputs["Vector"])
        add_=nt.nodes.new("ShaderNodeMath"); add_.operation='ADD'
        nt.links.new(n1.outputs["Fac"],add_.inputs[0]); nt.links.new(v.outputs["Distance"],add_.inputs[1])
        bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=0.35; bm.inputs["Distance"].default_value=0.02
        nt.links.new(add_.outputs[0],bm.inputs["Height"])
        nl=b.inputs["Normal"]
        if nl.is_linked:
            src_=nl.links[0].from_socket; nt.links.new(src_,bm.inputs["Normal"])
        nt.links.new(bm.outputs["Normal"],nl)
        # roughness breakup
        rr=nt.nodes.new("ShaderNodeMapRange"); r0=b.inputs["Roughness"].default_value
        rr.inputs["To Min"].default_value=max(0.02,r0-0.12); rr.inputs["To Max"].default_value=min(1.0,r0+0.22)
        if not b.inputs["Roughness"].is_linked:
            nt.links.new(n1.outputs["Fac"],rr.inputs["Value"]); nt.links.new(rr.outputs["Result"],b.inputs["Roughness"])
    tex=bpy.data.textures.new("dsp",'CLOUDS'); tex.noise_scale=0.18; tex.noise_depth=3
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o is bk: continue
        d=max(o.dimensions)
        if d<0.25 or d>8 or len(o.data.polygons)>40000: continue
        if any(x in o.name for x in ("bl","hd","sh","led","Plane")): continue
        try:
            sb=o.modifiers.new("sd","SUBSURF"); sb.levels=1; sb.render_levels=2; sb.subdivision_type='SIMPLE' if len(o.data.polygons)<30 else 'CATMULL_CLARK'
            dm=o.modifiers.new("dp","DISPLACE"); dm.texture=tex; dm.texture_coords='GLOBAL'; dm.strength=min(0.03,d*0.02); dm.mid_level=0.5
        except Exception as e: pass
detail_pass()
S.cycles.use_denoising=True
S.render.use_motion_blur=False
bpy.ops.render.render(write_still=True)
