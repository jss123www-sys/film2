import bpy, bmesh, math, os, random
from mathutils import Vector, noise, Euler
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rice','lib.py')).read()
exec(src.split("# ---------- materials ----------")[0])
T=CT
W.node_tree.nodes["Background"].inputs[0].default_value=(0.02,0.05,0.06,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.35
OR,OH=0.36,0.40          # onion radius / half height

# ============================ node helpers ============================
def NM(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    return m,nt,nt.nodes["Principled BSDF"]
def N(nt,kind,**kw):
    n=nt.nodes.new(kind)
    for k,v in kw.items():
        if k in ("operation","data_type","blend_type","interpolation"): setattr(n,k,v)
        else: n.inputs[k].default_value=v
    return n
def L(nt,a,b): nt.links.new(a,b)
def ramp(nt,stops,interp='LINEAR'):
    r=nt.nodes.new("ShaderNodeValToRGB"); cr=r.color_ramp; cr.interpolation=interp
    while len(cr.elements)<len(stops): cr.elements.new(0.5)
    for e,(p,c) in zip(cr.elements,stops): e.position=p; e.color=(*c,1)
    return r
def math_(nt,op,a=None,b=None,va=None,vb=None):
    n=nt.nodes.new("ShaderNodeMath"); n.operation=op
    if a is not None: L(nt,a,n.inputs[0])
    elif va is not None: n.inputs[0].default_value=va
    if b is not None: L(nt,b,n.inputs[1])
    elif vb is not None: n.inputs[1].default_value=vb
    return n.outputs[0]

# ============================ materials ============================
def skin_mat(name,frost=0.0):
    """red-onion skin: satin, meridian streaks (noise in angle space), fine pores; optional frost coat"""
    m,nt,b=NM(name)
    tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    ang=math_(nt,'ARCTAN2',sx.outputs["Y"],sx.outputs["X"])
    cb=N(nt,"ShaderNodeCombineXYZ"); L(nt,math_(nt,'MULTIPLY',ang,vb=9.0),cb.inputs["X"]); L(nt,math_(nt,'MULTIPLY',sx.outputs["Z"],vb=1.3),cb.inputs["Y"])
    n=N(nt,"ShaderNodeTexNoise",Scale=5.0,Detail=10.0,Roughness=0.65); L(nt,cb.outputs[0],n.inputs["Vector"])
    cr=ramp(nt,[(0.25,(0.10,0.008,0.05)),(0.5,(0.30,0.025,0.13)),(0.68,(0.46,0.06,0.22)),(0.85,(0.62,0.22,0.34))])
    L(nt,n.outputs["Fac"],cr.inputs["Fac"])
    fine=N(nt,"ShaderNodeTexNoise",Scale=220.0,Detail=6.0); L(nt,tc.outputs["Object"],fine.inputs["Vector"])
    h=math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',fine.outputs["Fac"],vb=0.25))
    bm=N(nt,"ShaderNodeBump",Strength=0.5,Distance=0.012); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    col=cr.outputs["Color"]; b.inputs["Roughness"].default_value=0.32; b.inputs["Coat Weight"].default_value=0.5; b.inputs["Coat Roughness"].default_value=0.2
    if frost>0:
        fn=N(nt,"ShaderNodeTexNoise",Scale=38.0,Detail=12.0,Roughness=0.75); L(nt,tc.outputs["Object"],fn.inputs["Vector"])
        fr=ramp(nt,[(0.50,(0,0,0)),(0.66,(1,1,1))]); L(nt,fn.outputs["Fac"],fr.inputs["Fac"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,fr.outputs["Color"],mx.inputs[0]); L(nt,col,mx.inputs[6]); mx.inputs[7].default_value=(0.86,0.94,1.0,1)
        col=mx.outputs[2]
        rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.3; rr.inputs["To Max"].default_value=0.75
        L(nt,fr.outputs["Color"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    L(nt,col,b.inputs["Base Color"])
    return m
def cut_mat(name,frost=0.0):
    """wet cut face: thick pale fleshy layers separated by thin purple membranes that follow the bulb outline, green-yellow core"""
    m,nt,b=NM(name)
    tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    xn=math_(nt,'DIVIDE',sx.outputs["X"],vb=OR)
    zn=math_(nt,'DIVIDE',sx.outputs["Z"],vb=OH)
    zs=math_(nt,'DIVIDE',zn,math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',zn,vb=0.0),vb=0.55),vb=1.0))   # stretch top (neck side)
    d=math_(nt,'SQRT',math_(nt,'ADD',math_(nt,'POWER',xn,vb=2.0),math_(nt,'POWER',zs,vb=2.0)))
    wob=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=4.0); L(nt,tc.outputs["Object"],wob.inputs["Vector"])
    dd=math_(nt,'ADD',d,math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',wob.outputs["Fac"],vb=0.5),vb=0.07))
    band=math_(nt,'FRACT',math_(nt,'MULTIPLY',math_(nt,'POWER',dd,vb=0.85),vb=6.3))
    cr=ramp(nt,[(0.0,(0.36,0.02,0.20)),(0.07,(0.55,0.06,0.33)),(0.16,(0.93,0.74,0.84)),(0.55,(0.97,0.93,0.90)),(0.9,(0.95,0.84,0.88)),(1.0,(0.50,0.05,0.30))])
    L(nt,band,cr.inputs["Fac"])
    # radial fibres + cell speckle inside the flesh
    fib=N(nt,"ShaderNodeTexNoise",Scale=90.0,Detail=8.0); L(nt,tc.outputs["Object"],fib.inputs["Vector"])
    mul=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mul.inputs[0].default_value=0.35
    fr_=ramp(nt,[(0.3,(0.75,0.62,0.7)),(0.7,(1,1,1))]); L(nt,fib.outputs["Fac"],fr_.inputs["Fac"])
    L(nt,cr.outputs["Color"],mul.inputs[6]); L(nt,fr_.outputs["Color"],mul.inputs[7])
    # core + outer tint by distance
    dr=ramp(nt,[(0.0,(0.78,0.86,0.42)),(0.10,(0.90,0.90,0.62)),(0.17,(1,1,1)),(0.80,(1,1,1)),(0.97,(0.80,0.45,0.62)),(1.0,(0.25,0.02,0.12))]); L(nt,d,dr.inputs["Fac"])
    m2=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); m2.inputs[0].default_value=1.0
    L(nt,mul.outputs[2],m2.inputs[6]); L(nt,dr.outputs["Color"],m2.inputs[7]); col=m2.outputs[2]
    # relief: membranes are grooves
    gr=ramp(nt,[(0.0,(0,0,0)),(0.12,(1,1,1)),(0.92,(1,1,1)),(1.0,(0,0,0))]); L(nt,band,gr.inputs["Fac"])
    hh=math_(nt,'ADD',gr.outputs["Color"],math_(nt,'MULTIPLY',fib.outputs["Fac"],vb=0.15))
    bm=N(nt,"ShaderNodeBump",Strength=0.6,Distance=0.01); L(nt,hh,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.16; b.inputs["Coat Weight"].default_value=1.0; b.inputs["Coat Roughness"].default_value=0.05
    b.inputs["Subsurface Weight"].default_value=0.25; b.inputs["Subsurface Radius"].default_value=(0.05,0.02,0.03); b.inputs["Subsurface Scale"].default_value=0.05
    if frost>0:
        fn=N(nt,"ShaderNodeTexNoise",Scale=60.0,Detail=10.0,Roughness=0.8); L(nt,tc.outputs["Object"],fn.inputs["Vector"])
        fr=ramp(nt,[(0.45,(0,0,0)),(0.6,(1,1,1))]); L(nt,fn.outputs["Fac"],fr.inputs["Fac"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,math_(nt,'MULTIPLY',fr.outputs["Color"],vb=frost),mx.inputs[0]); L(nt,col,mx.inputs[6]); mx.inputs[7].default_value=(0.9,0.96,1.0,1)
        col=mx.outputs[2]; b.inputs["Roughness"].default_value=0.35
    L(nt,col,b.inputs["Base Color"])
    return m
def paper_mat():
    m,nt,b=NM("paper")
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(40,40,3)
    L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=10.0); L(nt,mp.outputs[0],n.inputs["Vector"])
    cr=ramp(nt,[(0.3,(0.30,0.13,0.05)),(0.55,(0.62,0.36,0.16)),(0.8,(0.80,0.58,0.32))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.8,Distance=0.01); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.7; return m
def wood_mat(name,dark=(0.16,0.07,0.03),mid=(0.42,0.21,0.09),lite=(0.62,0.36,0.17)):
    m,nt,b=NM(name)
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(0.5,9.0,9.0)
    L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=2.6,Detail=9.0,Roughness=0.62,Distortion=1.2); L(nt,mp.outputs[0],n.inputs["Vector"])
    mp2=N(nt,"ShaderNodeMapping"); mp2.inputs["Scale"].default_value=(2.0,90.0,90.0); L(nt,tc.outputs["Object"],mp2.inputs["Vector"])
    f=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=4.0); L(nt,mp2.outputs[0],f.inputs["Vector"])
    v=math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',f.outputs["Fac"],vb=0.5),vb=0.22))
    cr=ramp(nt,[(0.30,dark),(0.47,mid),(0.60,lite),(0.72,mid)]); L(nt,v,cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.006); L(nt,v,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.28; rr.inputs["To Max"].default_value=0.55; L(nt,v,rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value=0.15; return m
def stone_mat():
    m,nt,b=NM("stone")
    tc=N(nt,"ShaderNodeTexCoord")
    v=N(nt,"ShaderNodeTexVoronoi",Scale=120.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=10.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.0,(0.35,0.36,0.36)),(0.06,(0.035,0.045,0.05)),(1.0,(0.02,0.028,0.032))]); L(nt,v.outputs["Distance"],cr.inputs["Fac"])
    cr2=ramp(nt,[(0.35,(0.6,0.6,0.6)),(0.7,(1.4,1.4,1.4))]); L(nt,n.outputs["Fac"],cr2.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1.0; L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,cr2.outputs["Color"],mx.inputs[7])
    L(nt,mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.3; b.inputs["Coat Weight"].default_value=0.25; return m
def tile_mat(i):
    r=random.Random(i); k=r.uniform(0.75,1.2)
    m,nt,b=NM("tile%d"%i); b.inputs["Base Color"].default_value=(0.006*k,0.085*k,0.10*k,1); b.inputs["Roughness"].default_value=0.08; b.inputs["Coat Weight"].default_value=1.0
    tc=N(nt,"ShaderNodeTexCoord"); n=N(nt,"ShaderNodeTexNoise",Scale=4.0,Detail=3.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    bm=N(nt,"ShaderNodeBump",Strength=0.12,Distance=0.05); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); return m
def cloth_mat():
    m,nt,b=NM("cloth"); tc=N(nt,"ShaderNodeTexCoord")
    w=N(nt,"ShaderNodeTexWave",Scale=160.0,Distortion=0.0); L(nt,tc.outputs["Object"],w.inputs["Vector"])
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,1.5708); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    w2=N(nt,"ShaderNodeTexWave",Scale=160.0,Distortion=0.0); L(nt,mp.outputs[0],w2.inputs["Vector"])
    h=math_(nt,'MULTIPLY',w.outputs["Fac"],w2.outputs["Fac"])
    st=N(nt,"ShaderNodeTexWave",Scale=3.2,Distortion=0.0); L(nt,tc.outputs["Object"],st.inputs["Vector"])
    cr=ramp(nt,[(0.45,(0.80,0.74,0.62)),(0.55,(0.62,0.10,0.07))],'CONSTANT'); L(nt,st.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.9,Distance=0.004); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.9
    b.inputs["Sheen Weight"].default_value=0.5; return m
def simple(name,col,rough=0.4,bump=0.2,bscale=120.0,coat=0.0,metal=0.0,trans=0.0,ior=1.45,emit=None,es=0.0):
    m,nt,b=NM(name); b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat
    b.inputs["Metallic"].default_value=metal; b.inputs["Transmission Weight"].default_value=trans; b.inputs["IOR"].default_value=ior
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=es
    if bump>0:
        tc=N(nt,"ShaderNodeTexCoord"); n=N(nt,"ShaderNodeTexNoise",Scale=bscale,Detail=8.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
        bm=N(nt,"ShaderNodeBump",Strength=bump,Distance=0.01); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def steel_mat():
    m,nt,b=NM("steel"); b.inputs["Base Color"].default_value=(0.72,0.74,0.77,1); b.inputs["Metallic"].default_value=1.0
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,1.0,400.0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=2.0,Detail=3.0); L(nt,mp.outputs[0],n.inputs["Vector"])        # brushed along the blade
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.16; rr.inputs["To Max"].default_value=0.34; L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    bm=N(nt,"ShaderNodeBump",Strength=0.06,Distance=0.002); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); return m

SKIN=skin_mat("skin"); SKINF=skin_mat("skinF",1.0); CUT=cut_mat("cut"); CUTF=cut_mat("cutF",0.8); PAPER=paper_mat()
WOOD=wood_mat("wood"); HANDLE=wood_mat("handle",(0.03,0.015,0.01),(0.09,0.04,0.02),(0.16,0.08,0.04)); STONE=stone_mat(); STEEL=steel_mat(); CLOTH=cloth_mat()
ROOT=simple("root",(0.80,0.72,0.52),0.7,0.5,300); ICE=simple("ice",(0.85,0.95,1.0),0.06,0.3,25,coat=1.0,trans=0.95,ior=1.31)
JUICE=simple("juice",(1.0,0.97,0.95),0.02,0.0,trans=1.0,ior=1.34); GARLIC=simple("garlic",(0.90,0.86,0.78),0.45,0.5,60,coat=0.2)
CERAM=simple("ceram",(0.72,0.30,0.14),0.18,0.25,14,coat=0.9); GROUT=simple("grout",(0.30,0.32,0.30),0.9,0.6,200)
OILG=simple("oil",(0.42,0.50,0.06),0.03,0.0,trans=0.9,ior=1.47,coat=1.0); CORK=simple("cork",(0.55,0.38,0.2),0.8,0.9,150)
LEAF=simple("leaf",(0.06,0.30,0.05),0.4,0.5,60,coat=0.3); CHILI=simple("chili",(0.65,0.03,0.02),0.15,0.2,40,coat=0.9)

# ============================ geometry ============================
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
    return o
def bulb_mesh(R=OR,H=OH,seed=0,half=True,seg=96):
    """teardrop onion bulb (deformed sphere, slightly irregular). half=True → cut at local y=0, cap = material slot 1"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2); o=bpy.context.object; me=o.data
    bm_=bmesh.new(); bm_.from_mesh(me)
    for v in bm_.verts:
        x,y,z=v.co; t=max(0.0,z)
        g=1.0-0.86*(t**2.2)                       # taper to the neck
        zz=z*H+0.30*H*(t**3)                       # stretch the top
        if z<-0.75: zz=-0.75*H+(z+0.75)*H*0.55     # flatten the root end
        a=math.atan2(y,x); lobes=1.0+0.018*math.sin(3*a+seed)+0.012*math.sin(7*a+seed*2)
        nz=noise.noise(Vector((x*1.5+seed,y*1.5,z*1.5)))*0.025
        v.co=(x*R*g*lobes*(1+nz),y*R*g*lobes*(1+nz),zz)
    if half:
        bmesh.ops.bisect_plane(bm_,geom=bm_.verts[:]+bm_.edges[:]+bm_.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True)   # keep y>=0
        be=[e for e in bm_.edges if e.is_boundary]
        cv=bm_.verts.new((0,0,0))
        for e in be:
            try: f=bm_.faces.new((cv,e.verts[0],e.verts[1])); f.material_index=1
            except Exception: pass
        bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces[:])
    bm_.normal_update(); bm_.to_mesh(me); bm_.free()
    smooth(o)
    if half:
        for p in me.polygons:
            if p.material_index==1: p.use_smooth=False
    return o
def onion_half(loc,rot,frost=False,seed=0,roots=True):
    o=bulb_mesh(seed=seed); o.data.materials.append(SKINF if frost else SKIN); o.data.materials.append(CUTF if frost else CUT)
    o.location=loc; o.rotation_euler=rot
    # dry neck stub + root plate & hairs, parented so they follow the tilt
    kids=[]
    bpy.ops.mesh.primitive_cone_add(radius1=0.052,radius2=0.012,depth=0.16,location=(0,0.02,OH*1.30+0.05),vertices=20); c=smooth(bpy.context.object); put(c,PAPER); kids.append(c)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05,location=(0,0.02,-OH*0.89)); p=smooth(bpy.context.object); p.scale=(1,0.7,0.35); put(p,ROOT); kids.append(p)
    r=random.Random(seed)
    if roots:
        for i in range(22):
            a=r.uniform(0,math.pi); ln=r.uniform(0.04,0.10); s=Vector((0.03*math.cos(a),0.02+0.02*math.sin(a),-OH*0.90)); e=s+Vector((math.cos(a)*ln*0.7,math.sin(a)*ln*0.5,-ln*0.6))
            d=e-s; bpy.ops.mesh.primitive_cone_add(radius1=0.0035,radius2=0.001,depth=d.length,location=(s+e)/2,vertices=5); q=bpy.context.object; q.rotation_euler=d.to_track_quat('Z','Y').to_euler(); put(q,ROOT); kids.append(q)
    for k in kids: k.parent=o
    return o
def onion_whole(loc,s=1.0,rz=0.0,seed=0,tilt=0.0):
    o=bulb_mesh(seed=seed,half=False,seg=48); put(o,SKIN); o.location=loc; o.scale=(s,s,s); o.rotation_euler=(tilt,0,rz)
    bpy.ops.mesh.primitive_cone_add(radius1=0.05,radius2=0.01,depth=0.16,location=(0,0,OH*1.30+0.05),vertices=16); c=smooth(bpy.context.object); put(c,PAPER); c.parent=o
    return o
def peel(loc,rot,s=1.0,seed=0):
    """a curled flake of dry skin: patch of a sphere shell"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=0.2*s); o=bpy.context.object; me=o.data
    bm_=bmesh.new(); bm_.from_mesh(me)
    bmesh.ops.bisect_plane(bm_,geom=bm_.verts[:]+bm_.edges[:]+bm_.faces[:],plane_co=(0,0,-0.13*s),plane_no=(0,0,1),clear_outer=True)
    bmesh.ops.bisect_plane(bm_,geom=bm_.verts[:]+bm_.edges[:]+bm_.faces[:],plane_co=(0.03*s,0,0),plane_no=(1,0.3,0),clear_outer=True)
    bm_.to_mesh(me); bm_.free(); smooth(o)
    sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=0.004
    o.location=loc; o.rotation_euler=rot; put(o,SKIN if seed%2 else PAPER); return o
def ring(loc,rad,rot=(0,0,0),th=0.02):
    """a real onion ring: flat band with flesh look"""
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=rad,minor_radius=th,major_segments=64,minor_segments=12)
    o=smooth(bpy.context.object); o.scale=(1,1,0.9)
    m=simple("ringm%d"%int(rad*1000),(0.93,0.80,0.86),0.15,0.3,200,coat=1.0); m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.4
    put(o,m)
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=rad+th*0.75,minor_radius=th*0.55,major_segments=64,minor_segments=8)
    o2=smooth(bpy.context.object); put(o2,SKIN); return o
def droplet(loc,r):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=16,ring_count=8); o=smooth(bpy.context.object); o.scale=(1,1,0.45); put(o,JUICE)
def garlic(loc,s=1.0,seed=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24); o=bpy.context.object
    for v in o.data.vertices:
        x,y,z=v.co; a=math.atan2(y,x); t=max(0,z); lob=1+0.10*abs(math.sin(3*a+seed))*(1-abs(z)); g=1-0.9*t**1.6
        v.co=(x*0.17*s*g*lob,y*0.17*s*g*lob,(z*0.13+0.16*t**2.5)*s)
    smooth(o); o.location=loc; put(o,GARLIC); return o
def knife(loc,rot,L_=0.95):
    me=bpy.data.meshes.new("bl"); P=[(-0.08,0.26),(0.55,0.26),(0.80,0.20),(0.96,0.07),(0.99,0.0),(0.80,0.0),(-0.08,0.0)]
    me.from_pydata([(p[0]*L_,0,p[1]) for p in P],[],[tuple(range(len(P)))[::-1]]); me.update()
    o=bpy.data.objects.new("bl",me); bpy.context.collection.objects.link(o)
    sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=0.012; sd.offset=0
    bv=o.modifiers.new("b","BEVEL"); bv.width=0.0045; bv.segments=3
    put(o,STEEL)
    h=box("hd",(-0.30*L_,0,0.15),(0.44*L_,0.055,0.11),HANDLE,0.025); h.parent=o
    bo=box("bolster",(-0.085*L_,0,0.14),(0.035,0.06,0.20),STEEL,0.01); bo.parent=o
    for xr in (-0.42,-0.30,-0.18):
        for sy in (-1,1):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.014,depth=0.004,location=(xr*L_,sy*0.028,0.15),rotation=(math.pi/2,0,0)); r=bpy.context.object; put(r,STEEL); r.parent=o
    o.location=loc; o.rotation_euler=rot; return o
def frost_shards(parent_loc,rot,n,seed=1,face=True):
    """ice crystals growing out of the cold onion: thin 6-sided needles in clusters + flat flakes"""
    r=random.Random(seed); e=Euler(rot).to_matrix()
    for i in range(n):
        if face and r.random()<0.45:      # on the cut face (local y=0 plane)
            x=r.uniform(-0.9,0.9)*OR; z=r.uniform(-0.8,1.1)*OH
            if (x/OR)**2+(z/(OH*1.25))**2>0.9: continue
            p=Vector((x,0,z)); nrm=Vector((r.uniform(-0.4,0.4),-1,r.uniform(-0.4,0.4)))
        else:                               # on the skin
            a=r.uniform(0.1,math.pi-0.1); zz=r.uniform(-0.7,0.8); t=max(0,zz); g=1-0.86*t**2.2
            p=Vector((math.cos(a)*OR*g,math.sin(a)*OR*g,zz*OH+0.30*OH*t**3)); nrm=Vector((math.cos(a),math.sin(a),r.uniform(-0.3,0.5)))
        nrm.normalize(); ln=r.uniform(0.03,0.10)
        pw=Vector(parent_loc)+e@p; nw=e@nrm
        bpy.ops.mesh.primitive_cone_add(radius1=r.uniform(0.005,0.011),radius2=0.0005,depth=ln,location=pw+nw*ln*0.45,vertices=6)
        o=bpy.context.object; o.rotation_euler=nw.to_track_quat('Z','Y').to_euler(); put(o,ICE)
def ice_cube(loc,s=0.11,rz=0.0):
    o=box("icec",loc,(s,s,s),ICE,s*0.22,rot=(0.1,0.05,rz)); return o
def smoke(loc,w,h,col=(0.62,0.95,0.25),dens=3.0,es=0.6,seed=0.0):
    """one wispy rising plume: noise-shaped density inside a box domain, thin at the base, opening and curling upward"""
    bpy.ops.mesh.primitive_cube_add(size=2,location=(loc[0],loc[1],loc[2]+h/2)); o=bpy.context.object; o.scale=(w,w*0.6,h/2); o.name="smoke"
    m=bpy.data.materials.new("smoke"); m.use_nodes=True; nt=m.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    out=nt.nodes.new("ShaderNodeOutputMaterial"); v=nt.nodes.new("ShaderNodeVolumePrincipled")
    tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])       # -1..1 in the box
    z01=math_(nt,'ADD',math_(nt,'MULTIPLY',sx.outputs["Z"],vb=0.5),vb=0.5)
    # swaying centre line
    sway=math_(nt,'MULTIPLY',math_(nt,'SINE',math_(nt,'ADD',math_(nt,'MULTIPLY',z01,vb=5.0),vb=seed)),math_(nt,'MULTIPLY',z01,vb=0.35))
    dx=math_(nt,'SUBTRACT',sx.outputs["X"],sway)
    rad=math_(nt,'SQRT',math_(nt,'ADD',math_(nt,'POWER',dx,vb=2.0),math_(nt,'POWER',sx.outputs["Y"],vb=2.0)))
    width=math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'POWER',z01,vb=0.8),vb=0.42),vb=0.07)
    core=math_(nt,'SUBTRACT',va=1.0,b=math_(nt,'DIVIDE',rad,width)); core=math_(nt,'MAXIMUM',core,vb=0.0)
    fade=math_(nt,'MULTIPLY',math_(nt,'MINIMUM',math_(nt,'MULTIPLY',z01,vb=8.0),vb=1.0),math_(nt,'MINIMUM',math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',va=1.0,b=z01),vb=3.0),vb=1.0))
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,1.0,h/w*0.45); mp.inputs["Location"].default_value=(seed,0,0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=2.4,Detail=9.0,Roughness=0.62,Distortion=1.6); L(nt,mp.outputs[0],n.inputs["Vector"])
    nn=N(nt,"ShaderNodeMapRange"); nn.inputs["From Min"].default_value=0.47; nn.inputs["From Max"].default_value=0.62; L(nt,n.outputs["Fac"],nn.inputs["Value"])
    d=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',nn.outputs["Result"],core),fade),vb=dens)
    L(nt,d,v.inputs["Density"]); v.inputs["Color"].default_value=(*col,1); v.inputs["Emission Color"].default_value=(*col,1); v.inputs["Emission Strength"].default_value=es*0.5
    v.inputs["Anisotropy"].default_value=0.3
    L(nt,v.outputs["Volume"],out.inputs["Volume"]); o.data.materials.append(m); return o
def cold_mist(loc,sx_,sy_,h):
    bpy.ops.mesh.primitive_cube_add(size=2,location=(loc[0],loc[1],loc[2]+h/2)); o=bpy.context.object; o.scale=(sx_,sy_,h/2)
    m=bpy.data.materials.new("mist"); m.use_nodes=True; nt=m.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    out=nt.nodes.new("ShaderNodeOutputMaterial"); v=nt.nodes.new("ShaderNodeVolumePrincipled")
    tc=N(nt,"ShaderNodeTexCoord"); sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sx.inputs[0])
    n=N(nt,"ShaderNodeTexNoise",Scale=2.5,Detail=8.0,Distortion=1.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    nn=N(nt,"ShaderNodeMapRange"); nn.inputs["From Min"].default_value=0.45; nn.inputs["From Max"].default_value=0.75; L(nt,n.outputs["Fac"],nn.inputs["Value"])
    top=math_(nt,'POWER',math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',va=1.0,b=sx.outputs["Z"]),vb=0.5),vb=0.0),vb=2.5)
    rad=math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',va=1.0,b=math_(nt,'SQRT',math_(nt,'ADD',math_(nt,'POWER',sx.outputs["X"],vb=2.0),math_(nt,'POWER',sx.outputs["Y"],vb=2.0)))),vb=0.0)
    L(nt,math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',nn.outputs["Result"],top),rad),vb=1.3),v.inputs["Density"])
    v.inputs["Color"].default_value=(0.8,0.93,1.0,1); v.inputs["Emission Color"].default_value=(0.55,0.8,1.0,1); v.inputs["Emission Strength"].default_value=0.12
    L(nt,v.outputs["Volume"],out.inputs["Volume"]); o.data.materials.append(m)

# ============================ kitchen set ============================
def kitchen(wall_y=2.3):
    box("counter",(0,0.3,-0.22),(9,5.2,0.2),STONE,0.03)
    box("grout",(0,wall_y+0.06,1.6),(9,0.08,4.4),GROUT,0.0)
    tm=[tile_mat(i) for i in range(6)]; r=random.Random(2); ts=0.34
    for ix in range(-12,13):
        for iz in range(0,12):
            box("tl",(ix*ts+(ts/2 if iz%2 else 0),wall_y,-0.10+ts*0.5*0.5+iz*ts*0.5),(ts-0.012,0.05,ts*0.5-0.012),tm[r.randrange(6)],0.012)   # subway tiles
    # wooden shelf with jars, blurred in the back
    box("shelf",(0.2,wall_y-0.22,1.95),(3.2,0.36,0.06),WOOD,0.012)
    for k,(x,c) in enumerate(((-0.9,(0.8,0.5,0.1)),(-0.45,(0.5,0.1,0.08)),(0.1,(0.75,0.7,0.5)),(0.6,(0.2,0.35,0.1)),(1.1,(0.6,0.3,0.1)))):
        lathe("jar%d"%k,[(0.0,0.0),(0.12,0.0),(0.13,0.02),(0.13,0.26),(0.10,0.30),(0.10,0.34),(0.0,0.34)],simple("jg%d"%k,c,0.05,0.0,trans=0.55,coat=1.0),loc=(x,wall_y-0.22,1.98))
        lathe("lid%d"%k,[(0.0,0.0),(0.11,0.0),(0.11,0.04),(0.0,0.04)],CORK,loc=(x,wall_y-0.22,2.32))
def board(x=0,y=-0.1):
    b=box("board",(x,y,-0.07),(2.7,1.7,0.10),WOOD,0.03); return b
def decor(left=True):
    r=random.Random(4)
    # ceramic bowl with small onions
    lathe("bowl",[(0.0,0.0),(0.2,0.0),(0.34,0.07),(0.44,0.22),(0.46,0.30),(0.42,0.30),(0.30,0.11),(0.0,0.06)],CERAM,loc=(-0.95,1.15,-0.12))
    for i,(dx,dy,dz) in enumerate(((-0.12,0,0.14),(0.13,0.05,0.14),(0.0,-0.1,0.3))): onion_whole((-0.95+dx,1.15+dy,dz),0.5,r.uniform(0,3),i,r.uniform(-0.5,0.5))
    garlic((1.05,0.95,0.0),1.0,1); garlic((0.8,1.2,-0.02),0.8,3)
    for i in range(3):   # cloves
        bpy.ops.mesh.primitive_uv_sphere_add(location=(1.45+0.1*i,0.62-0.05*i,-0.09)); c=smooth(bpy.context.object); c.scale=(0.035,0.06,0.03); c.rotation_euler=(0,0,r.uniform(0,3)); put(c,GARLIC)
    lathe("oil",[(0.0,0.0),(0.085,0.0),(0.09,0.02),(0.09,0.36),(0.035,0.50),(0.032,0.66),(0.04,0.67),(0.0,0.67)],OILG,loc=(1.55,1.6,-0.12))
    lathe("oilcork",[(0.0,0.0),(0.03,0.0),(0.034,0.05),(0.0,0.05)],CORK,loc=(1.55,1.6,0.55))
    t=box("towel",(1.2,-0.15,-0.105),(0.75,1.0,0.03),CLOTH,0.012,rot=(0,0,0.3))
    # chili + herb sprigs
    for i in range(2):
        bpy.ops.mesh.primitive_cone_add(radius1=0.03,radius2=0.004,depth=0.26,location=(-1.35+0.1*i,0.35-0.12*i,-0.09),rotation=(math.pi/2,0,0.6+0.5*i),vertices=16); put(smooth(bpy.context.object),CHILI)
    for i in range(14):
        a=r.uniform(-0.6,0.6); bpy.ops.mesh.primitive_uv_sphere_add(location=(-1.2+r.uniform(-0.18,0.18),-0.45+r.uniform(-0.15,0.15),-0.105+0.004*i)); lf=smooth(bpy.context.object); lf.scale=(0.07,0.03,0.004); lf.rotation_euler=(r.uniform(-0.2,0.2),0,r.uniform(0,3)); put(lf,LEAF)
def lights(warm=1.0,cool=1.0):
    for loc,e,col,size,tg in (((-3.4,-2.6,3.4),620*warm,(1.0,0.80,0.58),1.6,(0,0,0.3)),      # key: warm window light, left
                              ((3.2,-3.0,1.2),130*cool,(0.55,0.78,1.0),3.5,(0,0,0.4)),         # weak cool fill, right
                              ((1.6,1.7,2.4),420,(1.0,0.72,0.42),1.2,(0,-0.2,0.4)),            # warm rim from behind
                              ((0,0.6,3.4),45,(0.6,0.9,1.0),4.0,(0,2.3,1.2))):                # wall wash so the tiles glow
        aim(light('AREA',loc,e,col,size),tg)
def post():
    try:
        from PIL import Image, ImageDraw, ImageFilter, ImageChops
        im=Image.open(OUT).convert('RGB'); w,h=im.size
        v=Image.new('L',(w,h),0); d=ImageDraw.Draw(v); d.ellipse((-w*0.35,-h*0.12,w*1.35,h*1.12),fill=255); v=v.filter(ImageFilter.GaussianBlur(w*0.16))
        dark=im.point(lambda p:int(p*0.42)); im=Image.composite(im,dark,v)
        gl=im.filter(ImageFilter.GaussianBlur(w*0.02)).point(lambda p:int(max(0,p-170)*0.9)); im=ImageChops.screen(im,gl)      # soft bloom on highlights
        im.save(OUT)
    except Exception as e: print("post skipped",e)

# ============================ SCENES ============================
if SCN==1:   # HOOK: same knife, two onions. the warm one pours gas, the frozen one barely breathes
    kitchen(); board(0,-0.1); decor()
    for cx,frost,sd in ((-0.56,False,1),(0.60,True,5)):
        back=onion_half((cx+0.05,0.30,OH*0.89),(0,0,math.radians(-22 if cx<0 else 18)),frost,sd)                       # standing half, face 3/4 to camera
        rot=(math.radians(-62),0,math.radians(14 if cx<0 else -12)); loc=(cx-0.02,-0.42,OR*0.93)
        onion_half(loc,rot,frost,sd+1)                                                                                  # fallen half, wet face up
        if frost:
            frost_shards(loc,rot,260,seed=3); frost_shards((cx+0.05,0.30,OH*0.89),(0,0,math.radians(18)),200,seed=4)
    # warm gas: three plumes that merge
    g=0.6+0.4*sm(T)
    smoke((-0.60,-0.40,0.42),0.42,1.9*g,dens=4.5,seed=0.0); smoke((-0.42,0.05,0.75),0.36,1.6*g,dens=3.5,seed=2.1); smoke((-0.74,-0.2,0.5),0.3,1.5*g,dens=3.0,seed=4.2)
    smoke((0.60,-0.40,0.42),0.12,0.42,dens=3.0,seed=1.3)                                                                # cold: a tiny puff
    cold_mist((0.62,-0.2,-0.02),0.95,0.9,0.5)
    for i,(x,y,rz) in enumerate(((1.02,-0.62,0.3),(1.12,-0.42,1.1),(0.92,-0.80,0.7),(0.25,-0.86,0.2))): ice_cube((x,y,0.035),0.10+0.01*i,rz)
    knife((-0.22,-0.05,1.02+0.25*T),(math.radians(8),math.radians(-24),math.radians(-18)))
    for i,(x,y,r_) in enumerate(((-0.28,-0.86,0.10),(-0.05,-0.80,0.075),(-0.72,-0.90,0.09))): ring((x,y,-0.005+0.0),r_,(0,0,0),0.016)
    peel((-1.05,-0.55,0.03),(2.6,0.3,0.5),0.8,1); peel((-0.15,0.55,0.03),(2.9,0.2,2.0),0.6,2); peel((0.15,-0.62,0.02),(3.0,0.1,1.2),0.5,3)
    rr=random.Random(8)
    for i in range(40): droplet((rr.uniform(-1.0,0.2),rr.uniform(-0.9,0.1),-0.02),rr.uniform(0.006,0.018))
    camera(Vector((0.10*T-0.05,-3.6+0.25*T,1.9)),Vector((0.0,-0.05,0.52)),lens=38,fstop=5.6,focus=3.35)
    lights()

S.render.use_motion_blur=False
S.cycles.volume_step_rate=1.0; S.cycles.volume_bounces=1
bpy.ops.render.render(write_still=True)
post()
