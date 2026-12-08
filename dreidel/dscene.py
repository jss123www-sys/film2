import bpy, math, random, sys, bmesh
from mathutils import Vector, Euler, Matrix
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
SCN=int(args[0]); OUT=args[1]; RES=int(args[2]); SMP=int(args[3]); T=float(args[4]) if len(args)>4 else 0.5; DUR=float(args[5]) if len(args)>5 else 4.0
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
S.cycles.max_bounces=8; S.cycles.glossy_bounces=4; S.cycles.transmission_bounces=4
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Standard'; S.view_settings.exposure=0.0
S.render.filepath=OUT
if OUT.endswith(".jpg"): S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=93
else: S.render.image_settings.file_format='PNG'
W=bpy.data.worlds.new("w"); S.world=W; W.use_nodes=True
bg=W.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.020,0.012,0.010,1); bg.inputs[1].default_value=1.0
vn=W.node_tree.nodes.new('ShaderNodeVolumeScatter'); vn.inputs['Density'].default_value=0.0035; vn.inputs['Color'].default_value=(1.0,0.82,0.6,1); W.node_tree.links.new(vn.outputs[0],W.node_tree.nodes['World Output'].inputs['Volume'])
def clamp(x,a=0.0,b=1.0): return max(a,min(b,x))
def seg(t,a,b): return clamp((t-a)/(b-a))
def sm(x): x=clamp(x); return x*x*(3-2*x)
def lerp(a,b,k): return a+(b-a)*k
def lerpv(a,b,k): return tuple(lerp(a[i],b[i],k) for i in range(3))
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
    return o
def mat(name,col,rough=0.5,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough
    for k,v in kw.items():
        if k in b.inputs: b.inputs[k].default_value=v
    return m
def emis(name,col,st):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new("ShaderNodeOutputMaterial"); e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st
    nt.links.new(e.outputs[0],o.inputs[0]); return m
# ---------- wood table
def woodshader():
    m=bpy.data.materials.new("wood"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new
    out=N("ShaderNodeOutputMaterial"); pb=N("ShaderNodeBsdfPrincipled"); tc=N("ShaderNodeTexCoord"); mp=N("ShaderNodeMapping")
    mp.inputs["Scale"].default_value=(1.0,0.12,1.0)  # stretch grain along x
    nt.links.new(tc.outputs["Object"],mp.inputs["Vector"])
    nz=N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1.2; nz.inputs["Detail"].default_value=10; nt.links.new(mp.outputs[0],nz.inputs["Vector"])
    wv=N("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='Y'; wv.inputs["Scale"].default_value=9; wv.inputs["Distortion"].default_value=2.2; wv.inputs["Detail"].default_value=3
    nt.links.new(tc.outputs["Object"],wv.inputs["Vector"])
    cr=N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.26,0.11,0.04,1); cr.color_ramp.elements[1].color=(0.78,0.42,0.17,1)
    ad=N("ShaderNodeMath"); ad.operation='ADD'; nt.links.new(wv.outputs["Fac"],ad.inputs[0]); nt.links.new(nz.outputs["Fac"],ad.inputs[1])
    mu=N("ShaderNodeMath"); mu.operation='MULTIPLY'; mu.inputs[1].default_value=0.62; nt.links.new(ad.outputs[0],mu.inputs[0])
    nt.links.new(mu.outputs[0],cr.inputs["Fac"])
    # plank seams
    br=N("ShaderNodeTexBrick"); br.inputs["Scale"].default_value=1.0; br.inputs["Mortar Size"].default_value=0.012; br.inputs["Brick Width"].default_value=3.0; br.inputs["Row Height"].default_value=0.55
    br.offset=0.5; br.inputs["Mortar Smooth"].default_value=0.3
    nt.links.new(tc.outputs["Object"],br.inputs["Vector"])
    mx=N("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MIX'; nt.links.new(br.outputs["Fac"],mx.inputs["Factor"])
    mx.inputs["Factor"].default_value=1.0
    nt.links.new(br.outputs["Fac"],mx.inputs[0]) 
    mx.inputs[7].default_value=(0.02,0.01,0.005,1); nt.links.new(cr.outputs[0],mx.inputs[6])
    nt.links.new(mx.outputs[2],pb.inputs["Base Color"])
    bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.25; bp.inputs["Distance"].default_value=0.01; nt.links.new(nz.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs[0],pb.inputs["Normal"])
    pb.inputs["Roughness"].default_value=0.55; pb.inputs["Coat Weight"].default_value=0.08; pb.inputs["Coat Roughness"].default_value=0.3
    nt.links.new(pb.outputs[0],out.inputs[0]); return m
BLUE=mat("blue",(0.03,0.16,0.75),0.30,**{"Coat Weight":0.5,"Coat Roughness":0.12})
_nt=BLUE.node_tree; _tc=_nt.nodes.new("ShaderNodeTexCoord"); _nz=_nt.nodes.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value=140; _nz.inputs["Detail"].default_value=6
_bp=_nt.nodes.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value=0.05; _bp.inputs["Distance"].default_value=0.004
_nt.links.new(_tc.outputs["Object"],_nz.inputs["Vector"]); _nt.links.new(_nz.outputs["Fac"],_bp.inputs["Height"]); _nt.links.new(_bp.outputs[0],_nt.nodes["Principled BSDF"].inputs["Normal"])
WHITE=mat("white",(0.92,0.93,0.97),0.25,**{"Coat Weight":0.4})
GOLD=mat("gold",(1.0,0.72,0.25),0.22,Metallic=1.0)
BRASS=mat("brass",(0.85,0.62,0.2),0.28,Metallic=1.0)
WAX=mat("wax",(0.95,0.9,0.78),0.55,**{"Subsurface Weight":0.4,"Subsurface Radius":(0.6,0.4,0.2)})
FLAME=emis("flame",(1.0,0.55,0.15),30)
GLOW=emis("glow",(0.25,0.65,1.0),4)
GLOWG=emis("glowg",(1.0,0.55,0.08),6)
SPARK=emis("spark",(1.0,0.65,0.15),45)
WOODB=mat("woodb",(0.55,0.32,0.14),0.5)
# ---------- dreidel
def lathe_cone(r1,r2,h,z0,v=4,rot=math.pi/4,m=BLUE):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r1,radius2=r2,depth=h,location=(0,0,z0+h/2),rotation=(0,0,rot)); o=bpy.context.object; o.data.materials.append(m)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=0.02,segments=2,affect='EDGES'); bm.to_mesh(o.data); bm.free(); return o
def dreidel():
    pivot=bpy.data.objects.new("pv",None); tilt=bpy.data.objects.new("tl",None); spin=bpy.data.objects.new("sp",None)
    for o in (pivot,tilt,spin): S.collection.objects.link(o)
    tilt.parent=pivot; spin.parent=tilt
    parts=[]
    # tip pyramid (point down), body, shoulder pyramid, stem
    tipc=lathe_cone(0.7071,0.045,0.50,0.0,m=BLUE); tipc.rotation_euler=(math.pi,0,math.pi/4); tipc.location=(0,0,0.25); parts.append(tipc)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0.95)); bd=bpy.context.object; bd.scale=(1,1,0.9); bd.data.materials.append(BLUE)
    bm=bmesh.new(); bm.from_mesh(bd.data); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=0.02,segments=2,affect='EDGES'); bm.to_mesh(bd.data); bm.free(); parts.append(bd)
    sh=lathe_cone(0.7071,0.17,0.32,1.4,m=BLUE); parts.append(sh)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.085,depth=0.58,location=(0,0,1.72+0.29),vertices=24); st=bpy.context.object; st.data.materials.append(WHITE); smooth(st); parts.append(st)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11,location=(0,0,2.33),segments=24,ring_count=12); kn=bpy.context.object; kn.data.materials.append(WHITE); smooth(kn); parts.append(kn)
    # white band around body top/bottom
    for z in (0.56,1.34):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,z)); b=bpy.context.object; b.scale=(1.012,1.012,0.035); b.data.materials.append(GOLD); parts.append(b)
    # Hebrew letters nun gimel hey pe
    for k,ch in enumerate("נגהפ"):
        cu=bpy.data.curves.new("t","FONT"); cu.body=ch; cu.size=0.62; cu.extrude=0.02; cu.align_x='CENTER'; cu.align_y='CENTER'
        cu.font=bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        o=bpy.data.objects.new("l",cu); S.collection.objects.link(o); o.data.materials.append(GOLD)
        a=k*math.pi/2; o.rotation_euler=(math.pi/2,0,a); o.location=(math.sin(a)*0.505,-math.cos(a)*0.505,0.95)
        parts.append(o)
    for p in parts: p.parent=spin
    return pivot,tilt,spin
def place_dreidel(loc=(0,0,0),theta=0.0,phi=0.0,spin_a=0.0,spin_w=0.0,scale=1.0):
    pv,tl,sp=dreidel(); pv.location=loc; pv.scale=(scale,)*3
    pv.rotation_euler=(0,0,phi); tl.rotation_euler=(theta,0,0)
    sp.rotation_euler=(0,0,spin_a)
    if spin_w:  # motion blur: keyframe across frames 1..2
        S.render.use_motion_blur=True; S.render.motion_blur_shutter=0.5
        sp.keyframe_insert("rotation_euler",frame=1)
        sp.rotation_euler=(0,0,spin_a+spin_w); sp.keyframe_insert("rotation_euler",frame=2)
        sp.rotation_euler=(0,0,spin_a); S.frame_set(1)
    return pv,tl,sp
# ---------- set
def wall():
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,11,10),rotation=(math.pi/2,0,0)); w=bpy.context.object; w.data.materials.append(mat('wall',(0.10,0.055,0.04),0.7))
def table():
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0)); t=bpy.context.object; t.data.materials.append(woodshader()); return t
def candle(x,y,h=1.6,lit=True,r=0.11):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,y,h/2),vertices=24); c=bpy.context.object; c.data.materials.append(WAX); smooth(c)
    if lit:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r*0.55,location=(x,y,h+r*0.9),segments=16,ring_count=8); f=bpy.context.object; f.scale=(1,1,2.0+0.5*math.sin(T*DUR*11+x)); f.data.materials.append(FLAME); smooth(f)
        d=bpy.data.lights.new("cl",'POINT'); d.energy=300; d.color=(1.0,0.55,0.22); d.shadow_soft_size=0.08; o=bpy.data.objects.new("cl",d); S.collection.objects.link(o); o.location=(x,y,h+0.2)
def menorah(cx,cy,sc=1.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,0.12*sc)); b=bpy.context.object; b.scale=(5.0*sc,0.5*sc,0.24*sc); b.data.materials.append(BRASS)
    bm=bmesh.new(); bm.from_mesh(b.data); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=0.05,segments=2,affect='EDGES'); bm.to_mesh(b.data); bm.free(); smooth(b)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12*sc,depth=1.9*sc,location=(cx,cy,1.0*sc),vertices=20); s=bpy.context.object; s.data.materials.append(BRASS); smooth(s)
    for i in range(9):
        x=cx+(i-4)*0.56*sc; hh=(1.1 if i!=4 else 1.9)*sc
        bpy.ops.mesh.primitive_cylinder_add(radius=0.09*sc,depth=hh,location=(x,cy,0.12*sc+hh/2),vertices=16); p=bpy.context.object; p.data.materials.append(BRASS); smooth(p)
        top=0.12*sc+hh
        candle(x,cy,0.55*sc,lit=(i in (0,1,2,4,5,6,7,8)),r=0.07*sc) if False else None
        bpy.ops.mesh.primitive_cylinder_add(radius=0.065*sc,depth=0.5*sc,location=(x,cy,top+0.25*sc),vertices=16); c=bpy.context.object; c.data.materials.append(WAX); smooth(c)
        if i in (2,3,4,5,6):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04*sc,location=(x,cy,top+0.55*sc+0.03),segments=12,ring_count=6); f=bpy.context.object; f.scale=(1,1,2.0); f.data.materials.append(FLAME); smooth(f)
            d=bpy.data.lights.new("ml",'POINT'); d.energy=160*sc; d.color=(1.0,0.55,0.22); d.shadow_soft_size=0.05; o=bpy.data.objects.new("ml",d); S.collection.objects.link(o); o.location=(x,cy-0.2,top+0.6*sc)
def coins(cx,cy):
    rnd=random.Random(3)
    for k in range(6):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.2,depth=0.035,location=(cx+rnd.uniform(-0.5,0.5),cy+rnd.uniform(-0.3,0.3),0.02+(0.036 if k>3 else 0)),vertices=32,rotation=(rnd.uniform(-0.05,0.05),rnd.uniform(-0.05,0.05),rnd.random()*3)); o=bpy.context.object; o.data.materials.append(GOLD); smooth(o)
def sufganiyot(cx,cy):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.75,depth=0.04,location=(cx,cy,0.02),vertices=48); p=bpy.context.object; p.data.materials.append(mat("plate",(0.9,0.9,0.95),0.15,**{"Coat Weight":0.5})); smooth(p)
    for i,(dx,dy) in enumerate(((-0.28,-0.1),(0.28,-0.12),(0.0,0.26))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.27,location=(cx+dx,cy+dy,0.27),segments=32,ring_count=16); d=bpy.context.object; d.scale=(1,1,0.72); d.data.materials.append(mat("dough%d"%i,(0.55,0.28,0.09),0.6)); smooth(d)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2,location=(cx+dx,cy+dy,0.37),segments=24,ring_count=12); w=bpy.context.object; w.scale=(1,1,0.5); w.data.materials.append(mat("sugar%d"%i,(0.97,0.95,0.9),0.95)); smooth(w)
def bokeh():
    rnd=random.Random(8)
    for i in range(40):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07,location=(rnd.uniform(-9,9),10.0,rnd.uniform(1.5,7)),segments=8,ring_count=4); b=bpy.context.object; b.data.materials.append(emis("bk%d"%i,(1.0,0.72,0.35),25))
    for i in range(36):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.009,location=(rnd.uniform(-2.5,2.5),rnd.uniform(-1.5,2.0),rnd.uniform(0.4,3.0)),segments=6,ring_count=3); b=bpy.context.object; b.data.materials.append(emis("dm%d"%i,(1.0,0.8,0.5),14))
def lights():
    for n,loc,e,col,sz in [("fillR",(3.2,-3.0,2.2),90,(1.0,0.75,0.55),2.5),("rim",(-3,3.5,2.5),160,(0.45,0.6,1.0),2.0)]:
        d=bpy.data.lights.new(n,'AREA'); d.energy=e; d.size=sz; d.color=col
        o=bpy.data.objects.new(n,d); S.collection.objects.link(o); o.location=loc
        o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def cam(loc,tgt,lens=50,fstop=2.8):
    d=bpy.data.cameras.new("c"); d.lens=lens; d.clip_start=0.02; d.clip_end=200; d.dof.use_dof=True; d.dof.aperture_fstop=fstop
    o=bpy.data.objects.new("c",d); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    d.dof.focus_distance=(Vector(tgt)-Vector(loc)).length
def set_dressing(wide=False):
    table(); wall(); menorah(0.5,6.5,1.5 if not wide else 1.4); candle(-3.2,4.2,1.7); candle(3.4,3.8,1.3); candle(-1.6,5.0,1.0,lit=False); coins(2.0,1.2); coins(-2.3,2.6); sufganiyot(-3.0,1.4); bokeh()
def trail(points,r=0.018,m=None):
    cu=bpy.data.curves.new("tr",'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(points)-1)
    for i,p in enumerate(points): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new("tr",cu); S.collection.objects.link(o); o.data.materials.append(m or GLOW); return o
def top_point(theta,phi,z=2.33):
    v=Vector((0,0,z)); v=Matrix.Rotation(theta,3,'X')@v; v=Matrix.Rotation(phi,3,'Z')@v; return tuple(v)
# ---------- scenes
def sc1():
    set_dressing(); place_dreidel(spin_a=T*40,spin_w=1.2); a=lerp(-1.2,-0.1,sm(T)); d=lerp(8.6,6.6,T)
    cam((d*math.sin(a),-d*math.cos(a),lerp(2.6,1.7,T)),(0,0,1.15),62,3.2)
def sc2():
    set_dressing(); place_dreidel(spin_a=T*30,spin_w=1.0)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012,depth=4.2,location=(0,0,1.2)); a=bpy.context.object; a.data.materials.append(GLOW)
    bpy.ops.mesh.primitive_cone_add(radius1=0.06,radius2=0,depth=0.18,location=(0,0,3.4)); h=bpy.context.object; h.data.materials.append(GLOW)
    for i,z in enumerate((0.9,1.45,2.05)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.95+0.1*i,minor_radius=0.012,location=(0,0,z),rotation=(0.0,0.0,T*6+i)); r=bpy.context.object; r.data.materials.append(GLOW)
    cam((lerp(0.6,-0.5,T),-6.2,0.75),(0,0,1.5),48,3.2)
def sc3():
    set_dressing()
    th=0; 
    tc=0.45; k=T-tc
    if k>0: th=0.42*math.exp(-5.0*k)*math.cos(11*k)
    elif T>0.32: th=0.42*sm(seg(T,0.32,0.45))*0.6
    place_dreidel(theta=th,phi=0.5,spin_a=T*30,spin_w=1.0)
    bx=lerp(-2.8,-0.82,sm(seg(T,0.0,0.43))) if T<0.5 else lerp(-0.82,-2.6,sm(seg(T,0.5,1.0)))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3,location=(bx,-0.35,0.3+0.65),segments=32,ring_count=16); bl=bpy.context.object; bl.data.materials.append(WOODB); smooth(bl)
    cam((lerp(-0.6,0.0,T),-6.6,1.3),(-0.45,0,1.0),50,3.6)
def sc4():
    set_dressing(); w=lerp(1.2,0.3,T); place_dreidel(spin_a=T*10,spin_w=w)
    rnd=random.Random(2)
    for i in range(70):
        a=rnd.uniform(0,6.28); u=(T*2.6+rnd.random())%1; rr=0.03+0.45*u; z=0.015+0.16*u*(1-u)*3
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.010,location=(rr*math.cos(a),rr*math.sin(a),z),segments=8,ring_count=4); sp=bpy.context.object; sp.data.materials.append(SPARK)
    cam((lerp(0.4,-0.3,T),-2.2,0.20),(0,0,0.16),80,5.6)
def sc5():
    set_dressing(); th=0.36; phi=T*DUR*1.35+0.4
    place_dreidel(theta=th,phi=phi,spin_a=T*10,spin_w=0.4)
    pts=[top_point(th,0.4+i*(phi-0.4)/60) for i in range(61)] if phi>0.5 else [top_point(th,0.4),top_point(th,0.5)]
    trail(pts,0.035,GLOWG)
    a=lerp(-0.7,0.4,T); cam((6.2*math.sin(a),-6.2*math.cos(a),2.1),(0,0,1.35),48,3.2)
def sc6():
    set_dressing(); fall=0.6
    if T<fall:
        k=T/fall; th=0.45+1.0*k**2.2; phi=T*DUR*1.5+1.0; loc=(0,0,0)
        place_dreidel(loc,th,phi,T*8,0.35)
        pts=[top_point(0.45+0.5*(i/60),phi-1.5+1.5*i/60) for i in range(61)]; trail(pts,0.03,GLOWG)
    else:
        k=seg(T,fall,1.0); s=0.2+k*2.6*(1-0.4*k); hgt=0.5*(abs(math.cos(s))+abs(math.sin(s)))*1.0
        loc=(0.5*s,0,hgt); place_dreidel(loc,math.pi/2,0.0,s,0.0)
    cam((lerp(4.0,4.6,T),-4.8,lerp(1.9,1.3,T)),(0.4,0,0.7),48,3.2)
def sc7():
    set_dressing(True); place_dreidel(spin_a=T*30,spin_w=0.9)
    a=lerp(-0.45,0.25,sm(T)); d=lerp(5.2,8.8,sm(T)); cam((d*math.sin(a),-d*math.cos(a),lerp(1.5,2.4,T)),(0,1.0,1.3),42,2.2)
def sc8():  # slowing down: spin fades, wobble starts to grow (different angle)
    set_dressing(); th=lerp(0.05,0.30,sm(T)); phi=T*DUR*1.1
    place_dreidel(theta=th,phi=phi,spin_a=T*6,spin_w=lerp(0.9,0.2,T))
    a=lerp(0.9,0.2,T); cam((5.6*math.sin(a),-5.6*math.cos(a),lerp(0.9,1.5,T)),(0,0,1.25),52,3.0)
D={8:sc8,1:sc1,2:sc2,3:sc3,4:sc4,5:sc5,6:sc6,7:sc7}
lights(); D[SCN](); bpy.ops.render.render(write_still=True)

