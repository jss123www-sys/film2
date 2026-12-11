# Microwave film ("מזלג במיקרוגל: מסוכן או לא?") - scenes on the signature set (giant wooden table, pine backdrop).
# SCN selects the scene, TS (0..1) moves things inside it. Microwave origin = table centre, top surface z=0, front toward -Y.
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'..','maglev','scenes_t.py')).read().split("\nZF0,ZF1=5.4,6.4")[0])
import numpy as np
S.view_settings.exposure=-0.85
S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.03; S.cycles.sample_clamp_indirect=4.0
S.cycles.max_bounces=8; S.cycles.diffuse_bounces=3; S.cycles.glossy_bounces=4; S.cycles.transmission_bounces=6
SC=int(os.environ.get("SCN","1")); T=float(os.environ.get("TS","0.5")); FR=int(os.environ.get("FR","0"))   # FR = film frame, changes spark shapes so arcs flicker
for _o in list(bpy.data.objects):
    if _o.type=='MESH' and _o.data.materials and _o.data.materials[0].name.split('.')[0] in ('pen','wd'):
        _o.location.y-=7.0; _o.location.x-=4.0
        if _o.data.materials[0].name.split('.')[0]=='pen': _o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.2,0.1,0.006,1)
# screws at the far table edge read as sticks floating in the air from low cameras -> drop them in this film
for _o in list(bpy.data.objects):
    if _o.type=='MESH' and _o.data.materials and _o.data.materials[0].name.split('.')[0] in ('scr','scr2'): bpy.data.objects.remove(_o,do_unlink=True)
R=random.Random(7)
from mathutils import Matrix
# ---------------- materials ----------------
def nodes_mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes["Principled BSDF"]
def brushed(name,col,rough=0.22,ax='X'):
    m,nt,b=nodes_mat(name); b.inputs["Base Color"].default_value=(*col,1); b.inputs["Metallic"].default_value=1.0
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value={'X':(0.02,1,1),'Y':(1,0.02,1),'Z':(1,1,0.02)}[ax]
    nt.links.new(tc.outputs["Object"],mp.inputs["Vector"])
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=180; n.inputs["Detail"].default_value=6; nt.links.new(mp.outputs["Vector"],n.inputs["Vector"])
    rr=nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value=rough*0.7; rr.inputs["To Max"].default_value=rough*1.5; nt.links.new(n.outputs["Fac"],rr.inputs["Value"]); nt.links.new(rr.outputs["Result"],b.inputs["Roughness"])
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=0.08; bm_.inputs["Distance"].default_value=0.01; nt.links.new(n.outputs["Fac"],bm_.inputs["Height"])
    sm_=nt.nodes.new("ShaderNodeTexNoise"); sm_.inputs["Scale"].default_value=6; sm_.inputs["Detail"].default_value=4; nt.links.new(tc.outputs["Object"],sm_.inputs["Vector"])
    bm2=nt.nodes.new("ShaderNodeBump"); bm2.inputs["Strength"].default_value=0.04; nt.links.new(sm_.outputs["Fac"],bm2.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],bm2.inputs["Normal"]); nt.links.new(bm2.outputs["Normal"],b.inputs["Normal"])
    return m
def perforated(name,pitch=0.16,hole=0.055,col=(0.05,0.05,0.055),plane='XZ'):
    """metal sheet with round holes (real see-through via alpha)"""
    m,nt,b=nodes_mat(name); b.inputs["Base Color"].default_value=(*col,1); b.inputs["Metallic"].default_value=0.85; b.inputs["Roughness"].default_value=0.35
    tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sp.inputs[0])
    a,c=('X','Z') if plane=='XZ' else ('X','Y')
    def frac(sock,off):
        m1=nt.nodes.new("ShaderNodeMath"); m1.operation='MULTIPLY_ADD'; m1.inputs[1].default_value=1.0/pitch; m1.inputs[2].default_value=off; nt.links.new(sock,m1.inputs[0])
        f=nt.nodes.new("ShaderNodeMath"); f.operation='FRACT'; nt.links.new(m1.outputs[0],f.inputs[0])
        s=nt.nodes.new("ShaderNodeMath"); s.operation='SUBTRACT'; s.inputs[1].default_value=0.5; nt.links.new(f.outputs[0],s.inputs[0]); return s
    dx=frac(sp.outputs[a],0.0); dz=frac(sp.outputs[c],0.0)
    cm=nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(dx.outputs[0],cm.inputs[0]); nt.links.new(dz.outputs[0],cm.inputs[1])
    ln=nt.nodes.new("ShaderNodeVectorMath"); ln.operation='LENGTH'; nt.links.new(cm.outputs[0],ln.inputs[0])
    st=nt.nodes.new("ShaderNodeMath"); st.operation='GREATER_THAN'; st.inputs[1].default_value=hole/pitch; nt.links.new(ln.outputs["Value"],st.inputs[0])
    nt.links.new(st.outputs[0],b.inputs["Alpha"])
    return m
def enamel(name,col=(0.62,0.6,0.56)):
    m,nt,b=nodes_mat(name); tc=nt.nodes.new("ShaderNodeTexCoord")
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=400; n.inputs["Detail"].default_value=3; nt.links.new(tc.outputs["Object"],n.inputs["Vector"])
    n2=nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=1.4; n2.inputs["Detail"].default_value=6; nt.links.new(tc.outputs["Object"],n2.inputs["Vector"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.35; cr.color_ramp.elements[0].color=(col[0]*0.78,col[1]*0.72,col[2]*0.62,1); cr.color_ramp.elements[1].color=(*col,1); nt.links.new(n2.outputs["Fac"],cr.inputs[0])
    nt.links.new(cr.outputs["Color"],b.inputs["Base Color"])
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=0.06; nt.links.new(n.outputs["Fac"],bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.32; b.inputs["Coat Weight"].default_value=0.5; b.inputs["Coat Roughness"].default_value=0.2
    return m
def glass(name,col=(0.9,0.93,0.95),rough=0.03,ior=1.5):
    m,nt,b=nodes_mat(name); b.inputs["Base Color"].default_value=(*col,1); b.inputs["Transmission Weight"].default_value=1.0; b.inputs["Roughness"].default_value=rough; b.inputs["IOR"].default_value=ior; return m
def emit(name,col,es):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=es
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0],o.inputs[0]); return m
def emit_fade(name,col,es,alpha=0.85):
    """emission mixed with transparency so waves read as light, not as solid strips"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=es
    t=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value=alpha
    nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2])
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0],o.inputs[0]); return m

body=brushed("body",(0.55,0.55,0.57),0.25,'X')          # stainless outer case
bodyD=mat("bodyD",(0.025,0.025,0.03),0.35,coat=0.6,noise=0.03,nscale=300)   # black front frame / panel
cav=enamel("cav",(0.66,0.6,0.5))                         # warm light enamel cavity
cut=mat("cutedge",(0.85,0.3,0.06),0.45,coat=0.3,noise=0.05,nscale=80)       # orange cut face of the sliced shell
glassD=glass("glassD",(0.55,0.6,0.62),0.04)
meshDoor=perforated("doorMesh",0.16,0.055)
plateG=glass("turn",(0.85,0.95,0.92),0.02)
rub=mat("rub",(0.02,0.02,0.02),0.8)
steel2=brushed("steel2",(0.72,0.72,0.74),0.18,'X')
alu=brushed("alu",(0.75,0.76,0.78),0.3,'Z')
copperW=mat("cuw",(0.75,0.32,0.1),0.3,metal=1.0,noise=0.2,nscale=400)
iron=mat("iron",(0.12,0.12,0.13),0.45,metal=1.0,noise=0.2,nscale=90)
mica=mat("mica",(0.46,0.38,0.27),0.55,coat=0.1,noise=0.35,nscale=90)
pcb=mat("pcb",(0.02,0.2,0.08),0.4,coat=0.5,noise=0.05,nscale=300)
wireR=mat("wr",(0.7,0.04,0.03),0.4,coat=0.5); wireB=mat("wb",(0.02,0.02,0.02),0.4,coat=0.5); wireY=mat("wy",(0.8,0.6,0.05),0.4,coat=0.5)
ceram=mat("ceram",(0.8,0.78,0.72),0.2,coat=1.0,noise=0.02,nscale=300)
ceramD=mat("ceramD",(0.5,0.48,0.44),0.25,coat=0.8,noise=0.02,nscale=300)   # plate seen inside the lit cavity: lower albedo so it does not burn white
mugM=mat("mug",(0.6,0.07,0.04),0.25,coat=1.0,noise=0.02,nscale=300)
coffee=mat("coffee",(0.07,0.03,0.012),0.08,coat=1.0)
potato=mat("pot",(0.75,0.45,0.12),0.5,coat=0.3,noise=0.6,nscale=9)
dispM=emit("disp",(1.0,0.45,0.05),6)
btnM=mat("btn",(0.07,0.07,0.08),0.4,coat=0.5,noise=0.05,nscale=200)
btnT=mat("btnt",(0.85,0.85,0.85),0.4)
sparkC=emit("spark",(0.75,0.6,1.0),38)          # white-violet arc core
sparkH=emit_fade("sparkH",(0.45,0.25,1.0),2.0,0.4)  # violet halo
def plasma_mat(name,col,es):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=0.5
    inv=nt.nodes.new("ShaderNodeMath"); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1.0; nt.links.new(lw.outputs["Facing"],inv.inputs[1])
    pw=nt.nodes.new("ShaderNodeMath"); pw.operation='POWER'; pw.inputs[1].default_value=2.2; nt.links.new(inv.outputs[0],pw.inputs[0])
    tc=nt.nodes.new("ShaderNodeTexCoord"); nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=2.5; nz.inputs["Detail"].default_value=8; nz.noise_dimensions='4D'; nz.inputs["W"].default_value=FR*0.37
    nt.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    mul=nt.nodes.new("ShaderNodeMath"); mul.operation='MULTIPLY'; nt.links.new(pw.outputs[0],mul.inputs[0]); nt.links.new(nz.outputs["Fac"],mul.inputs[1])
    st=nt.nodes.new("ShaderNodeMath"); st.operation='MULTIPLY'; st.inputs[1].default_value=es; nt.links.new(mul.outputs[0],st.inputs[0])
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); nt.links.new(st.outputs[0],e.inputs[1])
    t=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader")
    cl=nt.nodes.new("ShaderNodeMath"); cl.operation='MULTIPLY'; cl.inputs[1].default_value=1.6; cl.use_clamp=True; nt.links.new(mul.outputs[0],cl.inputs[0])
    nt.links.new(cl.outputs[0],mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2])
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0],o.inputs[0]); return m
plasma=plasma_mat("plasma",(0.55,0.15,1.0),9.0)
waveM=emit_fade("wave",(1.0,0.45,0.04),3.2,0.9)    # microwaves = warm amber light ribbons
waveW=emit_fade("waveW",(1.0,0.62,0.15),5.0,0.95)
chargeM=emit("charge",(1.0,0.7,0.15),9)
chargeM2=emit("charge2",(1.0,0.72,0.2),4.5)
lamp=emit("lamp",(1.0,0.8,0.5),7)
H2O_O=mat("oxy",(0.75,0.06,0.04),0.25,coat=1.0); H2O_H=mat("hyd",(0.85,0.85,0.88),0.25,coat=1.0)
foilM=mat("foil",(0.8,0.8,0.82),0.18,metal=1.0)

def join(objs,name):
    objs=[o for o in objs if o]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o=bpy.context.object; o.name=name; return o
def xform(o,loc=(0,0,0),rot=(0,0,0),sc=1.0):
    o.location=loc; o.rotation_euler=rot; o.scale=(sc,sc,sc); return o
# ---------------- props ----------------
def fork(name="fork",L=4.6):
    """flat stainless fork built along +X in XY, thickness in Z; tines at +X"""
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    th=0.09*max(1,(L/4.6))**0.5
    def poly(pts,th=0.09):
        vs=[bm.verts.new((x,y,0)) for x,y in pts]; f=bm.faces.new(vs)
        ex=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,0,th),verts=[e for e in ex["geom"] if isinstance(e,bmesh.types.BMVert)])
    s=L/4.6
    handle=[(0.05,-0.2),(2.3,-0.12),(2.75,-0.07),(3.0,-0.1),(3.2,-0.24),(3.25,0.24),(3.0,0.1),(2.75,0.07),(2.3,0.12),(0.05,0.21),(-0.1,0.19),(-0.2,0.12),(-0.24,0.0),(-0.2,-0.11),(-0.1,-0.18)]
    poly([(x*s,y*s) for x,y in handle],th)
    for k in range(4):
        y0=-0.235+k*0.124
        poly([(3.18*s,(y0)*s),(4.55*s,(y0+0.012)*s),(4.62*s,(y0+0.045)*s),(4.55*s,(y0+0.085)*s),(3.18*s,(y0+0.097)*s)],th)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=0.002); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    bv=o.modifiers.new("b","BEVEL"); bv.width=min(0.03*s,th*0.42); bv.segments=3; bv.limit_method='ANGLE'
    for p in me.polygons: p.use_smooth=True
    # curve it slightly like a real fork (bend up the tines)
    return put(o,steel2)
def spoon(name="spoon",L=4.4):
    k=L/4.4
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(L*0.82,0,0)); bw=bpy.context.object; bw.scale=(0.62*k,0.42*k,0.2*k)
    bpy.ops.object.transform_apply(scale=True)
    me=bw.data; bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>0.02*k],context='VERTS'); bm.to_mesh(me); bm.free()
    so=bw.modifiers.new("s","SOLIDIFY"); so.thickness=0.06*k
    cu=bpy.data.curves.new("sh","CURVE"); cu.dimensions='3D'; cu.bevel_depth=0.11*k; cu.bevel_resolution=4
    sp=cu.splines.new('NURBS'); pts=[(L*0.71,0,-0.02*k),(L*0.5,0,0.1*k),(L*0.2,0,0.2*k),(-L*0.1,0,0.26*k)]; sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    sp.order_u=4; sp.use_endpoint_u=True
    ho=bpy.data.objects.new("sh",cu); bpy.context.collection.objects.link(ho); ho.scale=(1,1.6,0.5)
    o=join([bw,ho],name)
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.clear(); return put(o,steel2)
def bolt(a,b,seg=14,jit=0.25,core=0.018,seed=1,branch=True):
    rr=random.Random(seed*7919+FR*104729); A=Vector(a); B=Vector(b); d=B-A; pts=[]; off=Vector((0,0,0))
    side=d.cross(Vector((0,0,1))); side=side.normalized() if side.length>1e-6 else Vector((1,0,0)); up=d.cross(side).normalized()
    for i in range(seg+1):
        u=i/seg; env=math.sin(math.pi*u)
        off=off*0.55+side*rr.uniform(-jit,jit)+up*rr.uniform(-jit,jit)
        pts.append(A+d*u+off*env)
    tubeP([tuple(p) for p in pts],core,sparkC); tubeP([tuple(p) for p in pts],core*2.6,sparkH)
    if branch:
        for k in range(2):
            i=rr.randint(3,seg-3); p=pts[i]; q=p+(side*rr.uniform(-1,1)+up*rr.uniform(0.2,1)).normalized()*d.length*0.35
            bolt(tuple(p),tuple(q),6,jit*0.7,core*0.6,seed+10+k,False)
def glow_ball(c,r,m=plasma,seg=24): return sph(c,(r,r,r),m,seg)
def wave_ribbon(path,amp=0.28,wl=0.9,width=0.06,m=waveM,phase=0.0,plane_n=None):
    """sinusoidal glowing ribbon along a polyline; plane_n = normal of the plane the wiggle lives in"""
    P=[Vector(p) for p in path]; dense=[]
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]; n=max(2,int((b-a).length/0.05))
        for k in range(n): dense.append(a.lerp(b,k/n))
    dense.append(P[-1]); me=bpy.data.meshes.new("wave"); bm=bmesh.new(); s=0.0; prev=None; ring=[]
    N=Vector(plane_n) if plane_n else Vector((0,-1,0))
    for i,p in enumerate(dense):
        if i>0: s+=(p-dense[i-1]).length
        t_=(dense[min(i+1,len(dense)-1)]-dense[max(i-1,0)]).normalized(); side=N.cross(t_).normalized()
        if side.length<0.5: side=Vector((0,0,1))
        c=p+side*amp*math.sin(2*math.pi*s/wl+phase); w=N*width
        ring.append((bm.verts.new(c-w),bm.verts.new(c+w)))
    for i in range(len(ring)-1): bm.faces.new((ring[i][0],ring[i+1][0],ring[i+1][1],ring[i][1]))
    bm.to_mesh(me); o=bpy.data.objects.new("wave",me); bpy.context.collection.objects.link(o); me.materials.append(m)
    # thin bright core along the same curve
    return o
def wave_tube(path,amp=0.28,wl=0.9,r=0.035,m=waveW,phase=0.0,plane_n=(0,-1,0)):
    P=[Vector(p) for p in path]; pts=[]; s=0.0; N=Vector(plane_n)
    dense=[]
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]; n=max(2,int((b-a).length/0.06))
        for k in range(n): dense.append(a.lerp(b,k/n))
    dense.append(P[-1])
    for i,p in enumerate(dense):
        if i>0: s+=(p-dense[i-1]).length
        t_=(dense[min(i+1,len(dense)-1)]-dense[max(i-1,0)]).normalized(); side=N.cross(t_).normalized()
        pts.append(tuple(p+side*amp*math.sin(2*math.pi*s/wl+phase)))
    cu=bpy.data.curves.new("wt","CURVE"); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new("wt",cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
def molecule(c,s=1.0,rot=0.0,tilt=0.0):
    O=Vector(c); sph(tuple(O),(0.42*s,)*3,H2O_O,24)
    for sg in (-1,1):
        a=rot+sg*math.radians(52); d=Vector((math.cos(a),math.sin(a)*math.cos(tilt),math.sin(a)*math.sin(tilt)))
        sph(tuple(O+d*0.48*s),(0.27*s,)*3,H2O_H,20)
def crumple_ball(c,r,seed=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=r,location=c); o=bpy.context.object
    # lumps (hard noise) + sharp crease ridges (voronoi crackle) + fine wrinkles: reads as crushed foil, not cells
    for nm,basis,sc,st,hard in (("cr","BLENDER_ORIGINAL",0.5,0.24,True),("cr2","VORONOI_CRACKLE",0.22,0.07,False),("cr3","ORIGINAL_PERLIN",0.09,0.025,True)):
        tx=bpy.data.textures.new(nm,"CLOUDS"); tx.noise_basis=basis; tx.noise_scale=r*sc; tx.noise_depth=2
        if hard: tx.noise_type='HARD_NOISE'
        d=o.modifiers.new(nm,"DISPLACE"); d.texture=tx; d.strength=r*st
    for p in o.data.polygons: p.use_smooth=True
    m,nt,b=nodes_mat("foilB"); b.inputs["Base Color"].default_value=(0.62,0.62,0.65,1); b.inputs["Metallic"].default_value=0.92; b.inputs["Roughness"].default_value=0.26
    # irregular crinkles (no regular cell pattern): fine noise creases + a few sharp chebychev folds
    tc=nt.nodes.new("ShaderNodeTexCoord"); n_=nt.nodes.new("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value=9/r; n_.inputs["Detail"].default_value=12; n_.inputs["Roughness"].default_value=0.72; n_.inputs["Distortion"].default_value=1.2
    nt.links.new(tc.outputs["Object"],n_.inputs["Vector"])
    v=nt.nodes.new("ShaderNodeTexVoronoi"); v.distance='CHEBYCHEV'; v.feature='DISTANCE_TO_EDGE'; v.inputs["Scale"].default_value=4.5/r; v.inputs["Randomness"].default_value=1.0; nt.links.new(tc.outputs["Object"],v.inputs["Vector"])
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=0.45; nt.links.new(n_.outputs["Fac"],bm_.inputs["Height"])
    bm2=nt.nodes.new("ShaderNodeBump"); bm2.inputs["Strength"].default_value=0.18; nt.links.new(v.outputs["Distance"],bm2.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],bm2.inputs["Normal"]); nt.links.new(bm2.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.3
    o.data.materials.append(m); return o

# ---------------- the microwave ----------------
MW_W,MW_D,MW_H=20.0,15.0,12.0
X0,X1=-MW_W/2,MW_W/2; Y0,Y1=-MW_D/2,MW_D/2; Z0,Z1=0.45,0.45+MW_H
CX0,CX1=X0+0.8,3.4            # cavity x range
CY0,CY1=Y0+1.1,Y1-0.8
CZ0,CZ1=Z0+1.0,Z1-1.0
def microwave(open_side=False,slide=0.0,door=True,no_back=False,cage_glow=0.0):
    sh=0.32   # shell thickness
    # outer case: top, left, right, back, bottom (as separate thick panels so a cutaway shows the wall thickness)
    if not open_side: box("left",(X0+sh/2,0.0,(Z0+Z1)/2),(sh,MW_D-0.2,MW_H),body,0.12)
    else:
        e_=slide*slide*(3-2*slide)
        if e_<0.985:   # the side panel pulls straight out to the left, turning a little, then it is gone
            L=box("left",(0,0,0),(sh,MW_D-0.2,MW_H),body,0.12); L.location=(X0+sh/2-e_*13,-e_*2.5,(Z0+Z1)/2+e_*1.2); L.rotation_euler=(0,0,e_*0.3)
    box("right",(X1-sh/2,0.0,(Z0+Z1)/2),(sh,MW_D-0.2,MW_H),body,0.12)
    top=box("top",(0,0.1 if not open_side else 0.1,Z1-sh/2),(MW_W,MW_D-0.0,sh),body,0.14)
    if open_side and slide>0.6: top.location.x+=0.0
    if not no_back: box("back",(0,Y1-sh/2,(Z0+Z1)/2),(MW_W-0.2,sh,MW_H),body,0.08)
    box("bottom",(0,0,Z0+0.12),(MW_W-0.1,MW_D-0.1,0.24),bodyD,0.06)
    for sx in (X0+1.2,X1-1.2):
        for sy in (Y0+1.2,Y1-1.2): cyl((sx,sy,Z0/2),0.55,Z0,rub,seg=24)
    # vents on the right side and on top
    for k in range(9): box("vent",(X1+0.005,Y1-2.0-k*0.55,Z1-2.4),(0.05,0.32,2.6),bodyD,0.04)
    for k in range(10): box("tvent",(X1-2.0-k*0.42,Y1-2.8,Z1+0.005),(0.22,3.0,0.04),bodyD,0.02)
    # cavity: floor, ceiling, back, side walls (enamel), slightly inside the case
    box("cfloor",((CX0+CX1)/2,(CY0+CY1)/2,CZ0-0.1),(CX1-CX0,CY1-CY0,0.2),cav,0.02)
    box("cceil",((CX0+CX1)/2,(CY0+CY1)/2,CZ1+0.1),(CX1-CX0,CY1-CY0,0.2),cav,0.02)
    if not no_back: box("cback",((CX0+CX1)/2,CY1+0.1,(CZ0+CZ1)/2),(CX1-CX0,0.2,CZ1-CZ0),cav,0.02)
    if not open_side: box("cleft",(CX0-0.1,(CY0+CY1)/2,(CZ0+CZ1)/2),(0.2,CY1-CY0,CZ1-CZ0),cav,0.02)
    box("cright",(CX1+0.1,(CY0+CY1)/2,(CZ0+CZ1)/2),(0.2,CY1-CY0,CZ1-CZ0),cav,0.02)
    # waveguide cover (mica) on the right cavity wall, upper middle
    box("mica",(CX1-0.03,(CY0+CY1)/2+0.5,CZ1-2.2),(0.06,3.0,2.4),mica,0.08)
    # interior lamp behind a small grille at top-right corner of the cavity
    box("lampg",(CX1-1.4,CY1-1.6,CZ1+0.02),(1.6,1.4,0.05),perforated("lg",0.12,0.045,(0.5,0.5,0.5),'XY'),0.02)
    sph((CX1-1.4,CY1-1.6,CZ1+0.35),(0.4,0.4,0.25),lamp,16)
    light('POINT',(CX1-1.4,CY1-1.6,CZ1-0.4),70,(1.0,0.78,0.48),size=0.5)
    # turntable: roller ring + glass plate + hub
    cyl(((CX0+CX1)/2,(CY0+CY1)/2,CZ0+0.15),0.55,0.3,mat("hub",(0.9,0.9,0.9),0.4),seg=32)
    bpy.ops.mesh.primitive_torus_add(location=((CX0+CX1)/2,(CY0+CY1)/2,CZ0+0.22),major_radius=3.4,minor_radius=0.08,major_segments=64,minor_segments=8); put(bpy.context.object,mat("ring",(0.1,0.1,0.1),0.5))
    for k in range(3):
        a=k*2*math.pi/3; cyl(((CX0+CX1)/2+3.4*math.cos(a),(CY0+CY1)/2+3.4*math.sin(a),CZ0+0.24),0.28,0.22,mat("whl",(0.12,0.12,0.12),0.5),(0,math.pi/2,a),20)
    cyl(((CX0+CX1)/2,(CY0+CY1)/2,CZ0+0.45),5.4,0.14,plateG,seg=96)
    bpy.ops.mesh.primitive_torus_add(location=((CX0+CX1)/2,(CY0+CY1)/2,CZ0+0.53),major_radius=5.35,minor_radius=0.09,major_segments=96,minor_segments=8); put(bpy.context.object,plateG)
    # electronics bay (right of the cavity): magnetron with fins + antenna into waveguide, transformer, capacitor, fan, wires
    mx,my,mz=(CX1+X1)/2+0.2,(CY0+CY1)/2+0.5,CZ1-3.6
    for k in range(9): box("fin",(mx,my,mz-1.3+k*0.32),(3.0,3.0,0.06),alu,0.02)
    cyl((mx,my,mz),1.05,3.2,steel2,seg=48)
    box("mplate",(mx,my,mz+1.75),(3.4,3.4,0.25),iron,0.08)
    for sy_ in (-1,1): cyl((mx,my+sy_*1.8,mz),0.6,0.6,iron,(math.pi/2,0,0),32)
    cyl((mx-1.1,my,mz+2.25),0.55,0.7,steel2,(0,math.pi/2,0),32)                     # antenna dome into the guide
    sph((mx-1.5,my,mz+2.25),(0.45,0.55,0.55),steel2,24)
    box("guide",((CX1+mx)/2+0.1,my,mz+2.25),(mx-CX1-0.2,3.0,1.6),steel2,0.06)       # rectangular waveguide duct
    box("trafo",(mx+0.2,Y1-4.2,CZ0+1.6),(3.4,3.0,3.0),iron,0.1)
    for k in range(5): cyl((mx+0.2,Y1-4.2,CZ0+0.7+k*0.45),1.25,0.36,copperW,(0,math.pi/2,0),32)
    cyl((mx+0.8,Y0+2.8,CZ0+1.0),0.7,2.4,mat("cap",(0.12,0.2,0.55),0.4,coat=0.6),(math.pi/2,0,0),32)
    box("pcb",(X1-0.5,Y0+3.4,CZ0+5.2),(0.1,3.6,4.0),pcb,0.03)
    for k in range(8): box("chip",(X1-0.6,Y0+2.2+(k%4)*0.8,CZ0+4.0+(k//4)*1.6),(0.15,0.5,0.4),bodyD,0.02)
    for k in range(5):
        a=k*2*math.pi/5; b_=box("blade",(0,0,0),(0.18,0.1,1.2),mat("fan",(0.05,0.05,0.06),0.5),0.05)
        b_.rotation_euler=(0,a,0); b_.location=(mx-0.2+0.7*math.sin(a),Y1-1.2,CZ0+4.8+0.7*math.cos(a))
    cyl((mx-0.2,Y1-1.2,CZ0+4.8),0.35,0.3,mat("fhub",(0.1,0.1,0.11),0.5),(math.pi/2,0,0),24)
    tubeP([(mx+0.9,my-1.0,mz-0.6),(mx+1.6,my-2.2,CZ0+3),(mx+1.0,Y0+2.8,CZ0+1.8)],0.07,wireR)
    tubeP([(mx-0.8,Y1-4.2,CZ0+3.1),(mx-0.6,Y1-2.5,CZ0+4.0),(mx,my+1.3,mz-1.4)],0.07,wireY)
    tubeP([(X1-0.6,Y0+3.0,CZ0+3.2),(mx+1.2,Y0+3.5,CZ0+1.4),(mx+1.0,Y1-4.8,CZ0+0.6)],0.06,wireB)
    # front: control panel (right), door (left)
    box("panel",((CX1+0.2+X1)/2,Y0+0.18,(Z0+Z1)/2),(X1-CX1-0.2,0.36,MW_H-0.1),bodyD,0.1)
    px=(CX1+0.2+X1)/2
    box("dispbg",(px,Y0-0.02,Z1-2.0),(4.2,0.06,1.5),mat("dbg",(0.005,0.005,0.008),0.1,coat=1.0),0.08)
    t_=letter("0:30",(px,Y0-0.07,Z1-2.0),size=0.95,rot=(math.pi/2,0,0))
    if t_: t_.data.materials.clear(); t_.data.materials.append(dispM)
    labels=["1","2","3","4","5","6","7","8","9","+30","0","START"]
    for i,lb in enumerate(labels):
        r_,c_=i//3,i%3; bx=px-1.45+c_*1.45; bz=Z1-4.0-r_*1.15
        box("b",(bx,Y0-0.05,bz),(1.2,0.2,0.85),btnM if lb!="START" else mat("st",(0.55,0.05,0.03),0.35,coat=0.8),0.15)
        t2=letter(lb,(bx,Y0-0.16,bz),size=0.38 if len(lb)<3 else 0.26,rot=(math.pi/2,0,0))
    cyl((px,Y0-0.25,Z0+1.6),1.1,0.5,mat("knob",(0.3,0.3,0.32),0.3,metal=1.0,noise=0.1,nscale=200),(math.pi/2,0,0),48)
    box("knobmark",(px,Y0-0.52,Z0+2.35),(0.12,0.05,0.5),btnT,0.02)
    if door:
        dx0,dx1=X0+0.1,CX1+0.15; dw=dx1-dx0; dcx=(dx0+dx1)/2; dz=(Z0+Z1)/2
        # frame: four bars so the window is a real hole
        for (cx_,cz_,w_,h_) in ((dcx,Z1-0.6,dw,1.1),(dcx,Z0+0.6,dw,1.1),(dx0+0.7,dz,1.4,MW_H-0.1),(dx1-1.3,dz,2.6,MW_H-0.1)):
            box("dframe",(cx_,Y0-0.25,cz_),(w_,0.5,h_),bodyD,0.12)
        box("gasket",(dcx,Y0+0.05,dz),(dw-0.2,0.12,MW_H-0.3),rub,0.05)
        wx0,wx1=dx0+1.4,dx1-2.6; wz0,wz1=Z0+1.15,Z1-1.15
        box("glassOut",((wx0+wx1)/2,Y0-0.42,(wz0+wz1)/2),(wx1-wx0+0.3,0.06,wz1-wz0+0.3),glassD,0.02)
        bpy.ops.mesh.primitive_plane_add(size=1,location=((wx0+wx1)/2,Y0-0.2,(wz0+wz1)/2),rotation=(math.pi/2,0,0)); dm=bpy.context.object; dm.scale=(wx1-wx0,wz1-wz0,1); bpy.ops.object.transform_apply(scale=True); put(dm,meshDoor)
        if cage_glow>0:
            bpy.ops.mesh.primitive_plane_add(size=1,location=((wx0+wx1)/2,Y0-0.19,(wz0+wz1)/2),rotation=(math.pi/2,0,0)); g=bpy.context.object; g.scale=(wx1-wx0,wz1-wz0,1); put(g,emit_fade("cageg",(1.0,0.6,0.15),2.5*cage_glow,0.25))
        # handle: vertical bar on the right edge of the door
        box("hdl",(dx1-1.3,Y0-0.9,dz),(0.45,0.5,MW_H*0.62),steel2,0.18)
        for zz in (dz-MW_H*0.27,dz+MW_H*0.27): box("hdlp",(dx1-1.3,Y0-0.6,zz),(0.45,0.4,0.5),steel2,0.1)
        # logo
        t3=letter("CHEF",(dcx-1.0,Y0-0.51,Z0+0.6),size=0.42,rot=(math.pi/2,0,0))
    # power cord to the table
    tubeP([(X1-2,Y1+0.1,Z0+1.0),(X1-1.5,Y1+2.5,0.3),(X1+3,Y1+4,0.15),(X1+8,Y1+9,0.15),(X1+12,Y1+16,0.15)],0.18,wireB)
    if cage_glow>0:
        for o in [o for o in bpy.data.objects if o.name.startswith(("cfloor","cceil","cback","cright","cleft"))]:
            o.data.materials.clear(); o.data.materials.append(emit_fade("cg2",(1.0,0.55,0.12),0.9*cage_glow,0.35))
def plate_with_food(c):
    x,y,z=c
    lathe("plate",[(0,0.2),(1.5,0.2),(1.72,0.23),(2.2,0.4),(2.55,0.53),(2.7,0.55),(2.77,0.51),(2.71,0.45),(2.5,0.4),(2.1,0.27),(1.72,0.13),(1.56,0.03),(1.46,0.0),(1.36,0.04),(0,0.07)],ceram,(x,y,z),seg=96)
    # mashed potato mound + peas + carrot coins
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(x-0.5,y+0.5,z+0.3)); mo=bpy.context.object; mo.scale=(1.35,1.15,0.75)
    tx=bpy.data.textures.new("mash","CLOUDS"); tx.noise_scale=0.35; dsp=mo.modifiers.new("d","DISPLACE"); dsp.texture=tx; dsp.strength=0.22
    for p_ in mo.data.polygons: p_.use_smooth=True
    put(mo,mat("mash",(0.85,0.68,0.32),0.45,coat=0.4,noise=0.4,nscale=25))
    sph((x-0.6,y+0.4,z+1.0),(0.32,0.32,0.08),mat("butter",(0.95,0.75,0.2),0.2,coat=1.0),24)
    pea=mat("pea",(0.12,0.45,0.04),0.3,coat=0.6,noise=0.1,nscale=60); car=mat("car",(0.9,0.28,0.02),0.35,coat=0.5,noise=0.2,nscale=50)
    for k in range(14):
        a=R.uniform(0,6.28); rr_=R.uniform(1.4,2.0); sph((x+0.6+rr_*0.55*math.cos(a),y-0.4+rr_*0.45*math.sin(a),z+0.4),(0.2,)*3,pea,16)
    for k in range(5):
        a=R.uniform(0,6.28); cyl((x+0.9+0.8*math.cos(a),y-0.6+0.6*math.sin(a),z+0.42),0.32,0.12,car,(R.uniform(-0.3,0.3),R.uniform(-0.3,0.3),0),24)
    return z+0.3
def mug_with_spoon(c,spoon_t=0.0):
    x,y,z=c
    lathe("mug",[(0.0,0.0),(1.25,0.0),(1.35,0.15),(1.4,2.6),(1.32,2.75),(1.22,2.6),(1.18,0.3),(0.0,0.3)],mugM,(x,y,z),seg=64)
    bpy.ops.mesh.primitive_torus_add(location=(x+1.6,y,z+1.4),rotation=(math.pi/2,0,0),major_radius=0.65,minor_radius=0.15,major_segments=40,minor_segments=10); o=bpy.context.object; o.scale=(0.7,1,1); put(o,mugM)
    cyl((x,y,z+2.1),1.19,0.05,coffee,seg=64)
    s=spoon(); s.location=(x+0.15,y-0.1,z+1.75); s.rotation_euler=(0,math.radians(62),math.radians(-30)); return s

def kitchen_props():
    # tea towel, salt shaker, wooden spoon, a second mug -> life around the microwave (all on the table top)
    m,nt,b=nodes_mat("towel"); tc=nt.nodes.new("ShaderNodeTexCoord"); ck=nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value=0.42
    ck.inputs["Color1"].default_value=(0.5,0.06,0.03,1); ck.inputs["Color2"].default_value=(0.5,0.46,0.38,1); nt.links.new(tc.outputs["Object"],ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"],b.inputs["Base Color"])
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=220; bmp=nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value=0.5; nt.links.new(n.outputs["Fac"],bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.95
    box("towel",(-19,-6,0.09),(9,7,0.18),m,0.06,rot=(0,0,0.3)); box("towel2",(-18.4,-5.6,0.26),(5,6.3,0.16),m,0.06,rot=(0,0,0.55))
    lathe("salt",[(0,0),(0.7,0),(0.75,0.2),(0.62,1.8),(0.5,2.3),(0.3,2.5),(0,2.55)],mat("saltg",(0.55,0.54,0.5),0.25,coat=0.8),(15,-9,0),seg=48)
    lathe("pep",[(0,0),(0.7,0),(0.75,0.2),(0.62,1.8),(0.5,2.3),(0.3,2.5),(0,2.55)],mat("pepm",(0.06,0.05,0.05),0.3,coat=0.8),(16.8,-8.2,0),seg=48)
    w=mat("ws",(0.55,0.32,0.15),0.6,noise=0.3,nscale=30)
    tubeP([(13,-13,0.2),(17,-14.2,0.2),(21,-15.4,0.2)],0.22,w); sph((22.2,-15.8,0.32),(1.3,0.85,0.25),w,24)
    lathe("mug2",[(0.0,0.0),(1.25,0.0),(1.35,0.15),(1.4,2.6),(1.32,2.75),(1.22,2.6),(1.18,0.3),(0.0,0.3)],mat("mug2",(0.05,0.18,0.45),0.25,coat=1.0),(-15,8,0),seg=48)
def fill(loc=(-8,-30,6),e=700,sz=16,rz=-20): light('AREA',loc,e,(1,0.92,0.8),size=sz,rot=(math.radians(80),0,math.radians(rz)))
def bolt_fan(origin,n,L,seed,spread=1.0,up=1.0):
    rr=random.Random(seed*31+FR*977)
    for k in range(n):
        d=Vector((rr.uniform(-1,1)*spread,rr.uniform(-1,1)*spread*0.6,rr.uniform(0.2,1.0)*up)).normalized()
        bolt(origin,tuple(Vector(origin)+d*L*rr.uniform(0.6,1.0)),10,L*0.07,0.014,seed*10+k)
def tine_tips(f):
    """world coordinates of the 4 tine tips of a fork object (after its transform)"""
    import bpy as _b
    dg=bpy.context.evaluated_depsgraph_get(); ev=f.evaluated_get(dg); me=ev.to_mesh()
    vs=[f.matrix_world@v.co for v in me.vertices]; ev.to_mesh_clear()
    vs.sort(key=lambda v:-(f.matrix_world.inverted()@v).x); tips=[]
    for v in vs:
        if all((v-t).length>0.12 for t in tips): tips.append(v)
        if len(tips)==4: break
    return tips

# ================= scenes =================
CC=Vector(((CX0+CX1)/2,(CY0+CY1)/2,CZ0+0.55))     # turntable top centre
SPX,SPY=float(os.environ.get("SPX","2.9")),float(os.environ.get("SPY","0.4"))
def inside_set(spark=1.0,spoon_glow=0.0):
    pz=plate_with_food((CC.x-1.2,CC.y-1.0,CC.z))
    f=fork(); f.location=(CC.x-0.9,CC.y-5.1,pz+0.36); f.rotation_euler=(0,math.radians(5),math.radians(84))
    sx,sy=CC.x+SPX,CC.y+SPY
    lathe("saucer",[(0,0.12),(1.2,0.12),(1.6,0.22),(1.9,0.3),(1.95,0.27),(1.6,0.17),(1.2,0.05),(1.1,0.0),(0,0.03)],ceram,(sx,sy,CC.z),seg=96)
    s=spoon("spoon",3.8); a=math.radians(-55); s.location=(sx-0.82*3.8*math.cos(a)*0.85,sy-0.82*3.8*math.sin(a)*0.85,CC.z+0.31); s.rotation_euler=(0,0,a)
    return f,s
if SC==1:            # HOOK: inside the microwave - fork throws sparks, spoon in the mug stays calm
    microwave()
    f,s=inside_set()
    bpy.context.view_layer.update(); tips=tine_tips(f)
    for i,tp in enumerate(tips): bolt_fan(tuple(tp),3,1.6,i+1,1.0,1.2); glow_ball(tuple(tp),0.09,sparkC,12)
    glow_ball(tuple(tips[1]+Vector((0.05,0,0.25))),0.22,plasma,24)
    light('POINT',tuple(tips[1]+Vector((0,0,0.5))),60,(0.6,0.45,1.0),size=0.3)
    light('AREA',(CC.x,CC.y-2,CZ1-0.3),620,(1,0.8,0.55),size=5,rot=(0,0,0)); light('POINT',(CX0+1.2,CC.y-2.6,CC.z+2.6),45,(1,0.75,0.45),size=0.6)
    cv=os.environ.get("CAMV","b")
    if cv=="a": camera(Vector((CC.x+0.4,CY0+0.45,CC.z+4.4)),Vector((CC.x+0.4,CC.y+0.9,CC.z+0.3)),lens=19,fstop=8.0)
    else: camera(Vector((CC.x-0.6,CY0+0.35,CC.z+3.0)),Vector((CC.x+0.5,CC.y+0.8,CC.z+0.6)),lens=20,fstop=8.0)
elif SC==2:          # "let's cut it in half": the whole table, tiny microwave, its side panel slides away
    microwave(open_side=True,slide=min(1.0,T*1.15))
    kitchen_props(); f,s=inside_set()
    fill((-30,-40,14),450,22,-35)
    camera(Vector((-40,-44,19)),Vector((-1,0,5.5)),lens=38,fstop=8.0)
elif SC in (3,10):   # cutaway: magnetron fires waves that bounce off the metal walls (10: the whole box glows as a closed cage)
    microwave(open_side=True,slide=1.0,cage_glow=1.0 if SC==10 else 0.0)
    f,s=inside_set()
    mx,my,mz=(CX1+X1)/2+0.2,(CY0+CY1)/2+0.5,CZ1-3.6
    path=[(mx-1.2,my,mz+2.25),(CX1-0.1,my,mz+2.25),(CX0+0.3,my-1.5,CZ1-0.5),(CX0+4.5,my-2.5,CZ0+0.8),(CX0+8.0,my-3.0,CZ1-0.3),(CX1-0.2,my-3.2,CZ0+3.0),(CX0+1.0,my-3.8,CZ0+4.8)]
    ph=T*6.28
    wave_ribbon(path,0.32,1.1,0.05,waveM,ph,(0,1,0)); wave_tube(path,0.32,1.1,0.03,waveW,ph,(0,1,0))
    path2=[(CX1-0.1,my+1.2,mz+2.0),(CX0+1.5,my+2.5,CZ0+0.6),(CX1-1.5,my+3.0,CZ1-0.4)]
    wave_ribbon(path2,0.25,1.0,0.04,waveM,ph+1.5,(0,1,0))
    light('POINT',(CX1-1.0,my,mz+2.25),40,(1.0,0.6,0.2),size=0.5)
    fill((-28,-30,18),260,16,-30); S.view_settings.exposure=-1.15
    for _o in bpy.data.objects:
        if _o.type=='MESH' and _o.data.materials and _o.data.materials[0].name.split('.')[0]=='ceram': _o.data.materials[0]=ceramD
    
    if SC==10:
        for _o in list(bpy.data.objects):
            if _o.type=='MESH' and _o.data.materials and _o.data.materials[0].name.split('.')[0] in ('pen','wd'): bpy.data.objects.remove(_o,do_unlink=True)
        camera(Vector((-30,-26,14)),Vector((-1.5,0.0,6.0)),lens=34,fstop=6.0)
    else: camera(Vector((-24,-14,12)),Vector((-0.5,0.5,6.4)),lens=30,fstop=6.0)
elif SC==4:          # waves shake the water in the food -> it heats
    S.view_settings.exposure=-1.5
    # macro: a giant potato chunk cut open on the table, water molecules inside, waves passing, steam
    m,nt,b=nodes_mat("potin"); tc=nt.nodes.new("ShaderNodeTexCoord"); v=nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=3.0; nt.links.new(tc.outputs["Object"],v.inputs["Vector"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.22,0.12,0.03,1); cr.color_ramp.elements[1].color=(0.4,0.24,0.06,1); nt.links.new(v.outputs["Distance"],cr.inputs[0]); nt.links.new(cr.outputs["Color"],b.inputs["Base Color"])
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=0.6; nt.links.new(v.outputs["Distance"],bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.55
    try: b.inputs["Subsurface Weight"].default_value=0.2; b.inputs["Subsurface Radius"].default_value=(0.8,0.5,0.2)
    except Exception: pass
    blk=box("chunk",(0,0,3.0),(14,8,6),m,1.2)
    crust_=box("crustP",(0,0.4,3.0),(14.3,8.0,6.3),potato,1.4); crust_.scale=(1,1,1)
    bpy.ops.mesh.primitive_cube_add(location=(0,-4.4,3),scale=(8,4.4,4)); c_=bpy.context.object
    md=crust_.modifiers.new("b","BOOLEAN"); md.operation='DIFFERENCE'; md.object=c_; md.solver='EXACT'
    bpy.ops.object.select_all(action='DESELECT'); crust_.select_set(True); bpy.context.view_layer.objects.active=crust_; bpy.ops.object.modifier_apply(modifier=md.name); bpy.data.objects.remove(c_,do_unlink=True)
    rr=random.Random(3)
    for k in range(16):
        molecule((rr.uniform(-5.0,5.0),-4.45,rr.uniform(1.1,5.2)),0.85,rr.uniform(0,6.28)+T*3,rr.uniform(-0.5,0.5))
    for k in range(12):   # motion arcs: tiny glowing strokes beside molecules
        x=rr.uniform(-5,5); z=rr.uniform(1,5.2); tubeP([(x-0.3,-4.45,z-0.2),(x,-4.5,z+0.15),(x+0.3,-4.45,z-0.2)],0.025,chargeM)
    for k in range(3): wave_tube([(-12,-6.5,1.5+k*1.8),(12,-6.5,1.5+k*1.8)],0.4,2.0,0.04,waveW,T*6+k,(0,1,0))
    for k in range(6):
        x=rr.uniform(-5,5); pts=[(x,0,6.2+i*0.9) for i in range(6)]; pts=[(p[0]+0.6*math.sin(i*1.3+k),p[1]+0.3*math.cos(i),p[2]) for i,p in enumerate(pts)]
        tubeP(pts,0.28,emit_fade("steam",(1.0,0.97,0.92),1.1,0.07))
    plate_with_food((-17,6,0)); kitchen_props()
    light('AREA',(-14,-16,12),300,(1,0.85,0.65),size=8,rot=(math.radians(60),0,math.radians(-40)))
    camera(Vector((-3,-19,6.0)),Vector((0,-4.3,3.2)),lens=40,fstop=4.0)
elif SC in (5,6):    # metal: waves can't enter, they push the charge on its surface. 5: smooth spoon -> charge spreads evenly
    s=spoon("bigspoon",14); s.location=(0.0,9.5,0.68); s.rotation_euler=(0,0,math.radians(-90))
    bpy.context.view_layer.update()
    rr=random.Random(5); dg=bpy.context.evaluated_depsgraph_get(); ev=s.evaluated_get(dg); me=ev.to_mesh()
    pts=[s.matrix_world@v.co for v in me.vertices if v.normal.z>0.3]; ev.to_mesh_clear()
    yc=8.0-11.0*T
    band=[p for p in pts if abs(p.y-yc)<2.6] or pts
    for k in range(260 if SC==6 else 170):
        p=rr.choice(pts if SC==6 else band); sph(tuple(p+Vector((0,0,0.06))),(0.07,)*3,chargeM,8)
    for k in range(3): wave_tube([(-12,-1+k*2.2,10),(-1.5,-1+k*2.2,1.6)],0.4,1.8,0.045,waveW,T*6+k,(0,1,0))
    for k in range(3): wave_tube([(1.5,-1+k*2.2,1.6),(12,-1+k*2.2,10)],0.3,1.8,0.035,waveM,T*6+k,(0,1,0))
    kitchen_props()
    light('AREA',(-10,-18,14),900,(1,0.85,0.65),size=10,rot=(math.radians(55),0,math.radians(-30)))
    if SC==6: camera(Vector((-9.5,-7.5,5.5)),Vector((0,-1.2,0.8)),lens=36,fstop=5.0)
    else: camera(Vector((5,-12,7.5)),Vector((0,1.5,0.8)),lens=30,fstop=6.0)
elif SC in (7,8):    # fork: charge is pushed into the thin tine tips, piles up, tears the air -> spark (8: spark swallows waves and grows)
    f=fork("bigfork",24); f.location=(-20,-3,0.3); f.rotation_euler=(0,0,math.radians(10))
    bpy.context.view_layer.update(); tips=tine_tips(f)
    rr=random.Random(6)
    for tp in tips:
        for k in range(16): sph(tuple(tp+Vector((-0.15-0.9*abs(rr.gauss(0,0.45)),rr.gauss(0,0.08),0.22+abs(rr.gauss(0,0.03))))),(0.05,)*3,chargeM2,10)
    if SC==7:
        for i,tp in enumerate(tips[:2]): bolt(tuple(tp+Vector((0.15,0,0.25))),tuple(tp+Vector((1.8,0.3*(i-0.5),2.4))),22,0.2,0.022,i+3)
        glow_ball(tuple(tips[0]+Vector((0.25,0,0.35))),0.35,plasma,24)
    else:
        c=tips[1]+Vector((1.6,0.2,1.8)); glow_ball(tuple(c),1.1+0.5*T,plasma,32); glow_ball(tuple(c),0.55+0.3*T,plasma,32); glow_ball(tuple(c),0.18,sparkC,16)
        for i,tp in enumerate(tips): bolt(tuple(tp+Vector((0.15,0,0.25))),tuple(c),18,0.2,0.022,i+7)
        for k in range(4):
            a=k*1.57; st=c+Vector((math.cos(a)*9,math.sin(a)*4-3,4+k))
            wave_tube([tuple(st),tuple(c.lerp(st,0.5)+Vector((0,0,1))),tuple(c)],0.35,1.6,0.04,waveW,T*6+k,(0,-1,0.3))
        light('POINT',tuple(c),400,(0.9,0.5,1.0),size=0.6)
    light('POINT',tuple(tips[1]+Vector((0.5,0,1.0))),120,(0.7,0.5,1.0),size=0.4)
    kitchen_props()
    light('AREA',(-14,-16,12),800,(1,0.85,0.65),size=10,rot=(math.radians(55),0,math.radians(-30)))
    tc_=sum(tips,Vector())/4; camera(tc_+Vector((-3.6,-9.0,7.0)),tc_+Vector((-0.6,0.4,1.3)),lens=32,fstop=5.0)
elif SC==9:          # crumpled foil: full of edges, full of sparks
    box("slate",(0,0,0.18),(13,11,0.36),mat("slate",(0.035,0.035,0.04),0.6,noise=0.4,nscale=30),0.12)
    o=crumple_ball((0,0,3.5),3.2)
    rr=random.Random(9)
    for k in range(7):
        a=rr.uniform(0,6.28); e=rr.uniform(0.1,1.0); c=Vector((3.2*math.cos(a)*math.cos(e),3.2*math.sin(a)*math.cos(e),3.2+3.2*math.sin(e)))
        bolt(tuple(c),tuple(c+(c-Vector((0,0,3.2))).normalized()*rr.uniform(1.0,2.2)+Vector((0,0,0.6))),10,0.25,0.025,30+k)
    light('POINT',(0,-3,6),150,(0.7,0.5,1.0),size=0.5)
    for _L in (light('AREA',(6,-6,9),220,(1,0.9,0.8),size=6,rot=(math.radians(50),0,math.radians(40))),light('AREA',(-7,4,8),120,(0.8,0.9,1.0),size=6,rot=(math.radians(-40),0,math.radians(-140))),light('AREA',(0,-2,14),300,(1,1,1),size=10,rot=(0,0,0))): _L['keepgloss']=1
    plate_with_food((9,6,0)); kitchen_props()
    light('AREA',(-12,-16,12),380,(1,0.85,0.65),size=10,rot=(math.radians(55),0,math.radians(-30)))
    camera(Vector((-3,-17,8)),Vector((0,0,3.2)),lens=38,fstop=4.0)
elif SC==11:         # door mesh macro: 1 mm holes vs a 12 cm wave -> it bounces back, light goes through
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,6),rotation=(math.pi/2,0,0)); sh_=bpy.context.object; sh_.scale=(30,14,1); bpy.ops.object.transform_apply(scale=True); put(sh_,perforated("bigmesh",0.9,0.3,(0.06,0.06,0.065)))
    so=sh_.modifiers.new("s","SOLIDIFY"); so.thickness=0.12
    box("frameL",(0,0,-0.5),(30,1.2,1.0),bodyD,0.1); box("frameT",(0,0,13.2),(30,1.2,1.0),bodyD,0.1)
    # behind the sheet: warm cavity light; the big wave comes from behind and bounces back
    light('AREA',(0,6,7),1200,(1,0.75,0.45),size=10,rot=(math.radians(90),0,0))
    wave_ribbon([(-9,5.5,9),(-1.0,0.6,6.5),(-9,5.5,3.5)],1.6,9.0,0.12,waveM,T*6,(0,0,1)); wave_tube([(-9,5.5,9),(-1.0,0.6,6.5),(-9,5.5,3.5)],1.6,9.0,0.07,waveW,T*6,(0,0,1))
    for k in range(9):   # thin light rays passing through holes toward the camera
        x=-2+k*0.9*1.5; z=4.5+(k%3)*1.8; tubeP([(x,0.2,z),(x-1.2,-9,z+1.0)],0.025,emit_fade("ray",(1.0,0.85,0.5),4,0.6))
    camera(Vector((19,10,10)),Vector((-1.5,0.5,6.2)),lens=34,fstop=4.0)
elif SC==12:         # wide: the closed microwave on the table with the fork outside next to it (manufacturers: no metal at all)
    microwave(); kitchen_props()
    f=fork(); f.location=(-3.5,-13.5,0.08); f.rotation_euler=(0,0,math.radians(8))
    s=spoon(); s.location=(-3.2,-15.6,0.25); s.rotation_euler=(0,0,math.radians(12))
    fill((-30,-40,14),450,22,-35)
    camera(Vector((-26,-44,16)),Vector((1,-2,5.5)),lens=34,fstop=6.0)
else: raise SystemExit("unknown SCN")
for _o in bpy.data.objects:
    if _o.type=='LIGHT': _o.visible_camera=False; _o.visible_glossy=False if (_o.data.type=='AREA' and not _o.get('keepgloss')) else _o.visible_glossy
    if _o.type=='LIGHT' and SC==1 and _o.data.type=='POINT': _o.visible_glossy=False
if os.environ.get("NORENDER"): print("BUILD OK",SC,len(bpy.data.objects)); raise SystemExit(0)
S.cycles.samples=SMP
RP=os.path.splitext(OUT)[0]+'_raw.png'; S.render.image_settings.file_format='PNG'; S.render.filepath=RP
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
x=np.asarray(Image.open(RP).convert('RGB')).astype(np.float32)/255; os.remove(RP)
# glow on sparks / waves: blur the brightest pixels and add them back, tinted by their own colour
im=Image.fromarray((x*255).astype(np.uint8)); br=np.clip((x.max(-1,keepdims=True)-0.82)/0.18,0,1)*x
gimg=Image.fromarray((br*255).astype(np.uint8)); hh,ww,_=x.shape
g1=np.asarray(gimg.filter(ImageFilter.GaussianBlur(ww*0.006))).astype(np.float32)/255; g2=np.asarray(gimg.filter(ImageFilter.GaussianBlur(ww*0.022))).astype(np.float32)/255
x=1-(1-x)*(1-np.clip(g1*0.9+g2*0.7,0,1))
yy,xx=np.mgrid[0:hh,0:ww]; r=np.hypot((xx-ww/2)/(ww/2),(yy-hh/2)/(hh/2))
x=x*(1-0.3*np.clip(r-0.4,0,1)**1.6)[...,None]
k=0.5; x=(x*(1-0.07*k))**(1+0.22*k); x=x+0.05*k*np.sin((x-0.5)*np.pi)
l=(x*np.array([0.2126,0.7152,0.0722],dtype=np.float32)).sum(-1,keepdims=True); x=l+(x-l)*(1+0.3*k)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.5,percent=35,threshold=2)).save(OUT)
