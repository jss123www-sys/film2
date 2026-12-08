import bpy, math, random, sys
import numpy as np
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
SCN=int(args[0]); OUT=args[1]; RES=int(args[2]); SMP=int(args[3]); T=float(args[4]) if len(args)>4 else 0.5; DUR=float(args[5]) if len(args)>5 else 3.0
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Standard'; S.view_settings.exposure=-0.15
S.render.filepath=OUT; S.render.image_settings.file_format='PNG'
W=bpy.data.worlds.new("w"); S.world=W; W.use_nodes=True
bg=W.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.0,0.30,0.34,1); bg.inputs[1].default_value=0.45
def clamp(x,a=0.0,b=1.0): return max(a,min(b,x))
def seg(t,a,b): return clamp((t-a)/(b-a))
def sm(x): x=clamp(x); return x*x*(3-2*x)
def lerp(a,b,k): return a+(b-a)*k
def lerpv(a,b,k): return tuple(lerp(a[i],b[i],k) for i in range(3))
def mat(name,col,rough=0.5,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough
    for k,v in kw.items():
        if k in b.inputs: b.inputs[k].default_value=v
    return m
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
    return o
# ---------- sand shader: dry/wet mix by global wetness + radial wet zone
def sandshader(wg=0.0,wc=(0,0),wr=0.0,wsoft=0.5):
    m=bpy.data.materials.new("sand"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    N=lambda t:nt.nodes.new(t)
    out=N("ShaderNodeOutputMaterial"); mix=N("ShaderNodeMixShader")
    pd=N("ShaderNodeBsdfPrincipled"); pw=N("ShaderNodeBsdfPrincipled")
    tc=N("ShaderNodeTexCoord"); mp=N("ShaderNodeMapping")
    nz=N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=140; nz.inputs["Detail"].default_value=12; nz.inputs["Roughness"].default_value=0.7
    vo=N("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=130
    vo2=N("ShaderNodeTexVoronoi"); vo2.inputs["Scale"].default_value=38
    big=N("ShaderNodeTexNoise"); big.inputs["Scale"].default_value=6; big.inputs["Detail"].default_value=6
    for n in (nz,vo,vo2,big): nt.links.new(tc.outputs["Object"],n.inputs["Vector"])
    cr=N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.42,0.27,0.12,1); cr.color_ramp.elements[1].color=(0.95,0.78,0.5,1)
    e=cr.color_ramp.elements.new(0.5); e.color=(0.78,0.58,0.32,1)
    mx=N("ShaderNodeMath"); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=0.55; mx.inputs[2].default_value=0.0
    nt.links.new(nz.outputs["Fac"],mx.inputs[0])
    ad=N("ShaderNodeMath"); ad.operation='ADD'; nt.links.new(mx.outputs[0],ad.inputs[0]); nt.links.new(vo.outputs["Distance"],ad.inputs[1])
    nt.links.new(ad.outputs[0],cr.inputs["Fac"])
    sp=N("ShaderNodeMath"); sp.operation='LESS_THAN'; sp.inputs[1].default_value=0.05; nt.links.new(vo.outputs["Distance"],sp.inputs[0])  # dark specks
    cm=N("ShaderNodeMix"); cm.data_type='RGBA'; cm.blend_type='MULTIPLY'; cm.inputs["Factor"].default_value=0.0
    nt.links.new(big.outputs["Fac"],cm.inputs["Factor"]); cm.inputs[6].default_value=(1,1,1,1); nt.links.new(cr.outputs[0],cm.inputs[6]); cm.inputs[7].default_value=(0.75,0.7,0.65,1)
    bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=1.0; bp.inputs["Distance"].default_value=0.03
    ha=N("ShaderNodeMath"); ha.operation='ADD'; nt.links.new(vo.outputs["Distance"],ha.inputs[0]); nt.links.new(nz.outputs["Fac"],ha.inputs[1])
    hb=N("ShaderNodeMath"); hb.operation='ADD'; nt.links.new(ha.outputs[0],hb.inputs[0]); nt.links.new(vo2.outputs["Distance"],hb.inputs[1]); hb.inputs[1].default_value=0
    nt.links.new(vo2.outputs["Distance"],hb.inputs[1])
    nt.links.new(hb.outputs[0],bp.inputs["Height"])
    nt.links.new(cm.outputs[2],pd.inputs["Base Color"]); pd.inputs["Roughness"].default_value=0.92; pd.inputs["Specular IOR Level"].default_value=0.2
    nt.links.new(bp.outputs["Normal"],pd.inputs["Normal"]); nt.links.new(bp.outputs["Normal"],pw.inputs["Normal"])
    dk=N("ShaderNodeMix"); dk.data_type='RGBA'; dk.blend_type='MULTIPLY'; dk.inputs["Factor"].default_value=0.62
    nt.links.new(cm.outputs[2],dk.inputs[6]); dk.inputs[7].default_value=(0.42,0.30,0.20,1)
    nt.links.new(dk.outputs[2],pw.inputs["Base Color"]); pw.inputs["Roughness"].default_value=0.62; pw.inputs["Coat Weight"].default_value=0.0
    # wetness factor
    sep=N("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sep.inputs[0])
    dx=N("ShaderNodeMath"); dx.operation='SUBTRACT'; dx.inputs[1].default_value=wc[0]; nt.links.new(sep.outputs[0],dx.inputs[0])
    dy=N("ShaderNodeMath"); dy.operation='SUBTRACT'; dy.inputs[1].default_value=wc[1]; nt.links.new(sep.outputs[1],dy.inputs[0])
    ln=N("ShaderNodeVectorMath"); ln.operation='LENGTH'
    cb=N("ShaderNodeCombineXYZ"); nt.links.new(dx.outputs[0],cb.inputs[0]); nt.links.new(dy.outputs[0],cb.inputs[1]); nt.links.new(cb.outputs[0],ln.inputs[0])
    nz2=N("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value=7; nt.links.new(tc.outputs["Object"],nz2.inputs["Vector"])
    wr_=N("ShaderNodeMath"); wr_.operation='SUBTRACT'; wr_.inputs[0].default_value=wr; nt.links.new(ln.outputs["Value"],wr_.inputs[1])
    wn=N("ShaderNodeMath"); wn.operation='ADD'; nt.links.new(wr_.outputs[0],wn.inputs[0]); wn.inputs[1].default_value=0.0
    wm=N("ShaderNodeMath"); wm.operation='MULTIPLY_ADD'; wm.inputs[1].default_value=0.3; nt.links.new(nz2.outputs["Fac"],wm.inputs[0]); wm.inputs[2].default_value=0.0
    wa=N("ShaderNodeMath"); wa.operation='ADD'; nt.links.new(wr_.outputs[0],wa.inputs[0]); nt.links.new(wm.outputs[0],wa.inputs[1])
    ws=N("ShaderNodeMapRange"); ws.inputs[1].default_value=-0.15; ws.inputs[2].default_value=wsoft*0.5+0.05
    nt.links.new(wa.outputs[0],ws.inputs[0]); ws.clamp=True
    gl=N("ShaderNodeMath"); gl.operation='ADD'; gl.use_clamp=True; nt.links.new(ws.outputs[0],gl.inputs[0]); gl.inputs[1].default_value=wg
    nt.links.new(gl.outputs[0],mix.inputs[0]); nt.links.new(pd.outputs[0],mix.inputs[1]); nt.links.new(pw.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],out.inputs[0])
    return m
# ---------- heightfield
G=240; EXT=2.4; xs=np.linspace(-EXT,EXT,G); X,Y=np.meshgrid(xs,xs); CELL=xs[1]-xs[0]
def ground_noise():
    r=np.random.RandomState(3); h=np.zeros((G,G),np.float32)
    h+=0.012*np.sin(X*7+Y*3)+0.008*np.sin(X*13-Y*9)+0.004*r.rand(G,G)
    return h
def castleH(cx,cy,s=1.0,towers=True):
    R=np.hypot(X-cx,Y-cy); A=np.arctan2(Y-cy,X-cx)
    h=np.zeros((G,G),np.float32)
    rb,rt,hh=0.80*s,0.62*s,1.15*s
    prof=np.clip((rb-R)/(rb-rt+1e-6),0,1)
    inside=R<rb; body=np.where(inside,hh*np.clip(1.15-R/(rb)*0.15,0.0,1.0),0)
    body=np.where(R<rb,hh*np.minimum(1.0,(rb-R)/0.03),0)  # steep wall
    mer=np.where((np.sin(A*8)>0.1)&(R>rt-0.12*s),0.0,-0.12*s)
    body=np.where(R<rb,body+mer*(R>rt-0.2*s),0)
    body=np.maximum(body,0)
    h=np.maximum(h,body*(R<rb))
    if towers:
        for k in range(4):
            a=k*math.pi/2+math.pi/4; tx=cx+0.78*s*math.cos(a); ty=cy+0.78*s*math.sin(a)
            Rt=np.hypot(X-tx,Y-ty); At=np.arctan2(Y-ty,X-tx); th=0.85*s
            t=np.where(Rt<0.2*s,th*np.minimum(1,(0.2*s-Rt)/0.025),0)
            t=t+np.where((np.sin(At*6)>0.0)&(Rt>0.1*s)&(Rt<0.2*s),0.0,-0.08*s)*(Rt<0.2*s)
            h=np.maximum(h,np.maximum(t,0))
    return h
def relax(H,iters,talus,rate=0.45):
    H=H.copy(); mx=talus*CELL
    for _ in range(int(iters)):
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n=np.roll(H,(dy,dx),(0,1)); d=H-n
            mv=np.clip(d-mx,0,None)*rate*0.25; H-=mv; np.add.at(H,(slice(None),slice(None)),0)
            H+=np.roll(mv,(-dy,-dx),(0,1))*0
            # move to neighbor
            tmp=np.roll(mv,(dy,dx),(0,1)); 
            H+=tmp*0
        # proper conservation: do second pass
    return H
def relax2(H,iters,talus,rate=0.5):
    H=H.copy(); mx=talus*CELL
    for _ in range(int(iters)):
        dH=np.zeros_like(H)
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n=np.roll(H,(dy,dx),(0,1)); d=H-n
            mv=np.clip(d-mx,0,None)*rate*0.25
            dH-=mv; dH+=np.roll(mv,(-dy,-dx),(0,1))
        H+=dH
    return H
def make_ground(H,sand):
    me=bpy.data.meshes.new("g"); verts=[(X[j,i],Y[j,i],float(H[j,i])) for j in range(G) for i in range(G)]
    faces=[(j*G+i,j*G+i+1,(j+1)*G+i+1,(j+1)*G+i) for j in range(G-1) for i in range(G-1)]
    me.from_pydata(verts,[],faces); me.update(); o=bpy.data.objects.new("g",me); S.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    o.data.materials.append(sand); return o
# ---------- props
def cyl(r,h,loc,m,rot=(0,0,0),v=48,r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,vertices=v,rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=h,location=loc,vertices=v,rotation=rot)
    o=bpy.context.object; o.data.materials.append(m); return smooth(o)
def sphere(r,loc,m,seg=16,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object; o.scale=sc; o.data.materials.append(m); return smooth(o)
PLASTIC=mat("pl",(0.08,0.30,0.85),0.32,**{"Coat Weight":0.3,"Coat Roughness":0.15})
PLASTIC2=mat("pl2",(0.95,0.35,0.12),0.35)
WATER=mat("water",(0.55,0.75,0.9),0.04,**{"Transmission Weight":1.0,"IOR":1.33})
def bucket(loc,rot,s=1.0):
    root=bpy.data.objects.new("bk",None); S.collection.objects.link(root); root.location=loc; root.rotation_euler=rot
    body=cyl(0.5*s,0.8*s,(0,0,0),PLASTIC,v=64,r2=0.38*s); body.parent=root
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5*s,minor_radius=0.03*s,location=(0,0,-0.4*s) if False else (0,0,0.4*s*-1+0.8*s*0)); r=bpy.context.object
    r.location=(0,0,0.4*s); r.data.materials.append(PLASTIC2); r.parent=root; smooth(r)
    # cone: radius1 at -z? primitive_cone radius1 is bottom (z-), so rim (bigger) is bottom: flip
    body.rotation_euler=(math.pi,0,0); r.location=(0,0,-0.4*s)
    for k in (-0.1,0.12,0.28):
        bpy.ops.mesh.primitive_torus_add(major_radius=(0.44+0.06*(-k/0.4))*s,minor_radius=0.012*s,location=(0,0,k*s)); t=bpy.context.object; t.data.materials.append(PLASTIC); t.parent=root; smooth(t)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5*s,minor_radius=0.014*s,location=(0,0,-0.4*s),rotation=(math.pi/2,0,0),major_segments=48); h=bpy.context.object
    h.scale=(1,1,1); h.data.materials.append(PLASTIC2); h.parent=root
    return root
def lights():
    for n,loc,e,col,sz in [("key",(3.0,-3.2,3.2),760,(1,0.82,0.58),1.6),("rim",(-3.2,2.8,2.4),300,(0.6,0.85,1.0),2.5),("fill",(0,-4,1.2),60,(1,1,1),3)]:
        d=bpy.data.lights.new(n,'AREA'); d.energy=e; d.size=sz; d.color=col
        o=bpy.data.objects.new(n,d); S.collection.objects.link(o); o.location=loc
        o.rotation_euler=(Vector((0,0,0.5))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def cam(loc,tgt,lens=50,fstop=3.5,focus=None):
    d=bpy.data.cameras.new("c"); d.lens=lens; d.clip_start=0.01; d.clip_end=100; d.dof.use_dof=True; d.dof.aperture_fstop=fstop
    o=bpy.data.objects.new("c",d); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    d.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
GRAINM=[mat("g%d"%i,c,0.8) for i,c in enumerate([(0.80,0.55,0.25),(0.9,0.7,0.4),(0.65,0.42,0.2),(0.55,0.38,0.22),(0.95,0.8,0.55)])]
def grains(points,rad,seed=1):
    """instanced grains: points list of (x,y,z)"""
    if not points: return
    me=bpy.data.meshes.new("gp"); me.from_pydata([tuple(p) for p in points],[],[]); o=bpy.data.objects.new("gp",me); S.collection.objects.link(o)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=rad); g=bpy.context.object
    rnd=random.Random(seed)
    for v in g.data.vertices: v.co*=1+0.18*rnd.uniform(-1,1)
    g.scale=(1.1,0.9,0.8); g.data.materials.append(GRAINM[seed%5])
    g.parent=o; o.instance_type='VERTS'; g.hide_render=False
    return o
def drops(pts,r=0.035):
    for p in pts: sphere(r,p,WATER,12,(0.85,0.85,1.2))
# ---------- scenes
def tall_cam(t):
    return cam(lerpv((4.0,-4.8,2.3),(3.2,-3.9,1.7),sm(t)),(0,0,0.55),46,4.5)
def scene101():  # dry: mold lifts, castle collapses into pile
    base=ground_noise(); C=castleH(0,0,1.0,False)
    H=np.maximum(base,C)
    k=seg(T,0.3,1.0); it=int(k*320); Hn=relax2(H,it,0.62,0.55)  # dry talus ~32deg
    make_ground(Hn,sandshader())
    # mold bucket lifting off at start
    lift=sm(seg(T,0.0,0.3)); bucket((0.0,0.0,1.25+lift*2.4),(0,0,0),1.0)
    rnd=np.random.RandomState(5)
    pts=[]
    for i in range(260):
        a=rnd.uniform(0,6.28); rr=rnd.uniform(0.3,0.78); t0=rnd.uniform(0.3,0.85); ph=seg(T,t0,t0+0.35)
        if ph<=0 or ph>=1: continue
        x0=rr*math.cos(a); y0=rr*math.sin(a); v=rnd.uniform(0.3,0.9); 
        x=x0+v*math.cos(a)*ph*0.8; y=y0+v*math.sin(a)*ph*0.8; z=(1.0*(1-ph)*(1-ph)*rnd.uniform(0.5,1.0))+0.03
        pts.append((x,y,z))
    grains(pts,0.014,2); tall_cam(T)
def scene102():  # sprinkle water: wet zone grows, castle stands, mold lifts
    base=ground_noise(); C=castleH(0,0,1.0,False); H=np.maximum(base,C)
    wet=seg(T,0.1,0.65)
    make_ground(H,sandshader(0.0,(0,0),0.1+wet*1.05,0.5))
    lift=sm(seg(T,0.55,0.95)); (bucket((0.0,0.0,1.25+lift*2.4),(0,0,0),1.0) if T>0.5 else None)
    rnd=np.random.RandomState(7); pts=[]
    f=T*DUR*3.0
    for i in range(40):
        u=(i/40+f)%1.0; x=rnd.uniform(-0.6,0.6); y=rnd.uniform(-0.6,0.6)
        z=2.6-2.5*u*u
        if T<0.7: pts.append((x,y,max(0.03,z)))
    drops(pts,0.03)
    cyl(0.28,0.22,(0.0,0.0,2.9),PLASTIC2,v=32,r2=0.2) if T<0.7 else None
    tall_cam(T)
def scene103():  # bucket of water pours over castle: slumps, puddle
    base=ground_noise(); C=castleH(0,0,1.0,False); H=np.maximum(base,C)
    k=seg(T,0.3,1.0); Hn=relax2(H,int(k*520),0.05,0.5)
    make_ground(Hn,sandshader(0.0,(0,0),0.5+1.4*seg(T,0.2,1.0),0.5))
    pl=seg(T,0.35,1.0)
    cyl(0.25+1.5*sm(pl),0.012,(0,0,0.014),WATER,v=64)
    ang=lerp(0.7,2.2,sm(seg(T,0.0,0.4))); bucket((1.55,0.0,2.5),(0,ang,0),1.0)
    pts=[]
    f=T*DUR*1.8
    for i in range(48):
        u=(i/48+f)%1.0; pts.append((1.2-1.15*u,0.0,2.45-2.4*u*u))
    if T>0.2: drops(pts,0.04)
    tall_cam(T)
def scene104():  # question: dolly down into sand grains
    base=ground_noise(); H=base+0*X
    make_ground(H,sandshader())
    rnd=np.random.RandomState(2); pts=[]
    for i in range(5200):
        r_=0.55*math.sqrt(rnd.rand()); a_=rnd.rand()*6.28; pts.append((r_*math.cos(a_),r_*math.sin(a_)-0.1,0.006+0.012*rnd.rand()))
    grains(pts,0.017,3)
    k=sm(T); cam(lerpv((3.2,-3.6,1.7),(0.3,-0.6,0.22),k),lerpv((0,0.8,0.5),(0,0,0.0),k),lerp(40,58,k),lerp(4.5,5.6,k))
D={101:scene101,102:scene102,103:scene103,104:scene104}
lights(); D[SCN](); bpy.ops.render.render(write_still=True)
