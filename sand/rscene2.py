import bpy, math, random, sys, bmesh
import numpy as np
from mathutils import Vector, noise as mnoise
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
SCN=int(args[0]); OUT=args[1]; RES=int(args[2]); SMP=int(args[3]); T=float(args[4]) if len(args)>4 else 0.5; DUR=float(args[5]) if len(args)>5 else 3.0
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=SMP; S.cycles.use_denoising=True
S.cycles.max_bounces=8; S.cycles.transmission_bounces=8; S.cycles.glossy_bounces=4
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Standard'; S.view_settings.exposure=-0.15
S.render.filepath=OUT
if OUT.endswith(".jpg"): S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=93
else: S.render.image_settings.file_format='PNG'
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
# ================= SAND SHADER (per-grain colour speckle, two scales, wet/dry)
def sandshader(wg=0.0,wc=(0,0),wr=0.0,tint=(1,1,1),s1=90,s2=330,bumpS=1.0,flat=False):
    m=bpy.data.materials.new("sand"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    N=lambda t:nt.nodes.new(t)
    out=N("ShaderNodeOutputMaterial"); mix=N("ShaderNodeMixShader")
    pd=N("ShaderNodeBsdfPrincipled"); pw=N("ShaderNodeBsdfPrincipled")
    tc=N("ShaderNodeTexCoord")
    v1=N("ShaderNodeTexVoronoi"); v1.inputs["Scale"].default_value=s1
    v2=N("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value=s2
    nz=N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=s1*0.9; nz.inputs["Detail"].default_value=8
    big=N("ShaderNodeTexNoise"); big.inputs["Scale"].default_value=3.5; big.inputs["Detail"].default_value=5
    for n in (v1,v2,nz,big): nt.links.new(tc.outputs["Object"],n.inputs["Vector"])
    # grain colour: random colour per cell -> ramp
    sepc=N("ShaderNodeSeparateColor"); nt.links.new(v2.outputs["Color"],sepc.inputs[0])
    cr=N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.0; cr.color_ramp.elements[0].color=(0.40,0.25,0.11,1)
    cr.color_ramp.elements[1].position=1.0; cr.color_ramp.elements[1].color=(0.98,0.82,0.55,1)
    e=cr.color_ramp.elements.new(0.45); e.color=(0.78,0.58,0.31,1)
    e2=cr.color_ramp.elements.new(0.8); e2.color=(0.90,0.72,0.46,1)
    mixr=N("ShaderNodeMath"); mixr.operation='ADD'; mixr.inputs[0].default_value=0.0
    a1=N("ShaderNodeMath"); a1.operation='MULTIPLY'; a1.inputs[1].default_value=0.62; nt.links.new(sepc.outputs[0],a1.inputs[0])
    a2=N("ShaderNodeMath"); a2.operation='MULTIPLY'; a2.inputs[1].default_value=0.28; nt.links.new(nz.outputs["Fac"],a2.inputs[0])
    a3=N("ShaderNodeMath"); a3.operation='ADD'; nt.links.new(a1.outputs[0],a3.inputs[0]); nt.links.new(a2.outputs[0],a3.inputs[1])
    a4=N("ShaderNodeMath"); a4.operation='MULTIPLY'; a4.inputs[1].default_value=0.18; nt.links.new(big.outputs["Fac"],a4.inputs[0])
    a5=N("ShaderNodeMath"); a5.operation='ADD'; nt.links.new(a3.outputs[0],a5.inputs[0]); nt.links.new(a4.outputs[0],a5.inputs[1])
    nt.links.new(a5.outputs[0],cr.inputs["Fac"])
    tm=N("ShaderNodeMix"); tm.data_type='RGBA'; tm.blend_type='MULTIPLY'; tm.inputs["Factor"].default_value=1.0
    nt.links.new(cr.outputs[0],tm.inputs[6]); tm.inputs[7].default_value=(*tint,1)
    # bump
    h1=N("ShaderNodeMath"); h1.operation='ADD'; nt.links.new(v1.outputs["Distance"],h1.inputs[0]); nt.links.new(v2.outputs["Distance"],h1.inputs[1])
    bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=bumpS; bp.inputs["Distance"].default_value=0.02
    nt.links.new(h1.outputs[0],bp.inputs["Height"])
    nt.links.new(tm.outputs[2],pd.inputs["Base Color"]); pd.inputs["Roughness"].default_value=0.88; pd.inputs["Specular IOR Level"].default_value=0.2
    nt.links.new(bp.outputs["Normal"],pd.inputs["Normal"]); nt.links.new(bp.outputs["Normal"],pw.inputs["Normal"])
    dk=N("ShaderNodeMix"); dk.data_type='RGBA'; dk.blend_type='MULTIPLY'; dk.inputs["Factor"].default_value=0.7
    nt.links.new(tm.outputs[2],dk.inputs[6]); dk.inputs[7].default_value=(0.45,0.33,0.22,1)
    nt.links.new(dk.outputs[2],pw.inputs["Base Color"]); pw.inputs["Roughness"].default_value=0.62; pw.inputs["Specular IOR Level"].default_value=0.3
    # wetness
    sep=N("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sep.inputs[0])
    cb=N("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs[0],cb.inputs[0]); nt.links.new(sep.outputs[1],cb.inputs[1])
    cs=N("ShaderNodeVectorMath"); cs.operation='SUBTRACT'; cs.inputs[1].default_value=(wc[0],wc[1],0); nt.links.new(cb.outputs[0],cs.inputs[0])
    ln=N("ShaderNodeVectorMath"); ln.operation='LENGTH'; nt.links.new(cs.outputs[0],ln.inputs[0])
    nz2=N("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value=6; nt.links.new(tc.outputs["Object"],nz2.inputs["Vector"])
    wr_=N("ShaderNodeMath"); wr_.operation='SUBTRACT'; wr_.inputs[0].default_value=wr; nt.links.new(ln.outputs["Value"],wr_.inputs[1])
    wm=N("ShaderNodeMath"); wm.operation='MULTIPLY'; wm.inputs[1].default_value=0.25; nt.links.new(nz2.outputs["Fac"],wm.inputs[0])
    wa=N("ShaderNodeMath"); wa.operation='ADD'; nt.links.new(wr_.outputs[0],wa.inputs[0]); nt.links.new(wm.outputs[0],wa.inputs[1])
    ws=N("ShaderNodeMapRange"); ws.inputs[1].default_value=-0.1; ws.inputs[2].default_value=0.12; ws.clamp=True; nt.links.new(wa.outputs[0],ws.inputs[0])
    gl=N("ShaderNodeMath"); gl.operation='ADD'; gl.use_clamp=True; nt.links.new(ws.outputs[0],gl.inputs[0]); gl.inputs[1].default_value=wg
    nt.links.new(gl.outputs[0],mix.inputs[0]); nt.links.new(pd.outputs[0],mix.inputs[1]); nt.links.new(pw.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],out.inputs[0])
    return m
# ================= HEIGHTFIELD
G=230; EXT=2.3; xs=np.linspace(-EXT,EXT,G); X,Y=np.meshgrid(xs,xs); CELL=xs[1]-xs[0]
def ground_noise():
    r=np.random.RandomState(3); h=np.zeros((G,G),np.float32)
    h+=0.012*np.sin(X*7+Y*3)+0.008*np.sin(X*13-Y*9)+0.003*r.rand(G,G)
    edge=np.clip((EXT-np.maximum(abs(X),abs(Y)))/0.4,0,1)
    return h*edge
def frustumH(cx,cy,s=1.0,mer=True):
    R=np.hypot(X-cx,Y-cy); A=np.arctan2(Y-cy,X-cx)
    r0,r1,hh=0.5*s,0.38*s,0.8*s
    h=np.where(R<r0,hh*np.clip((r0-R)/(r0-r1),0,1)*1.0,0)
    h=np.where(R<r0,np.minimum(h,hh),0)
    if mer:
        notch=(np.sin(A*10)>0.2)&(R>r1-0.1*s)&(R<r1+0.02*s)
        h=np.where(notch&(h>=hh*0.99),hh-0.07*s,h)
    return h.astype(np.float32)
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
    me=bpy.data.meshes.new("g")
    verts=np.stack([X.ravel(),Y.ravel(),H.ravel()],1).tolist()
    faces=[(j*G+i,j*G+i+1,(j+1)*G+i+1,(j+1)*G+i) for j in range(G-1) for i in range(G-1)]
    me.from_pydata(verts,[],faces); me.update(); o=bpy.data.objects.new("g",me); S.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    o.data.materials.append(sand)
    # infinite-ish apron
    bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-0.002)); a=bpy.context.object; a.data.materials.append(sand)
    return o
# ================= PROPS
PLASTIC=mat("pl",(0.05,0.28,0.85),0.28,**{"Coat Weight":0.35,"Coat Roughness":0.2})
ORANGE=mat("or",(0.95,0.38,0.08),0.35)
METAL=mat("me",(0.7,0.72,0.75),0.3,Metallic=1.0)
WATER=mat("water",(0.75,0.9,1.0),0.03,**{"Transmission Weight":1.0,"IOR":1.33})
def lathe(profile,seg_n=72,m=None):
    bm=bmesh.new(); rings=[]
    for (r,z) in profile:
        rings.append([bm.verts.new((r*math.cos(2*math.pi*k/seg_n),r*math.sin(2*math.pi*k/seg_n),z)) for k in range(seg_n)])
    for i in range(len(rings)-1):
        for k in range(seg_n):
            try: bm.faces.new((rings[i][k],rings[i][(k+1)%seg_n],rings[i+1][(k+1)%seg_n],rings[i+1][k]))
            except: pass
    me=bpy.data.meshes.new("lat"); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("lat",me); S.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    if m: o.data.materials.append(m)
    return o
def bucket_prof():
    P=[(0.0,-0.40),(0.30,-0.40),(0.345,-0.395),(0.365,-0.375),(0.372,-0.35)]
    n=24
    for i in range(n+1):
        z=-0.35+0.75*i/n; r=0.372+(0.49-0.372)*(i/n)
        bump=0.012*max(0,math.sin((z+0.4)*28)) if 0.0<z<0.35 else 0
        P.append((r+bump,z))
    P+= [(0.505,0.405),(0.522,0.415),(0.525,0.435),(0.512,0.448),(0.495,0.44),(0.485,0.41)]
    for i in range(10): z=0.40-0.74*i/9; P.append((0.485-(0.485-0.356)*(i/9),z))
    P+=[(0.30,-0.36),(0.0,-0.36)]
    return P
def bucket(loc,rot,s=1.0,handle=True):
    root=bpy.data.objects.new("bk",None); S.collection.objects.link(root); root.location=loc; root.rotation_euler=rot; root.scale=(s,s,s)
    b=lathe(bucket_prof(),72,PLASTIC); b.parent=root
    # rim ring colour stripe (orange band)
    band=lathe([(0.511,0.30),(0.514,0.37),(0.514,0.39),(0.511,0.40)],72,ORANGE); band.parent=root
    if handle:
        cu=bpy.data.curves.new("h",'CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.016; cu.bevel_resolution=4; cu.use_fill_caps=True
        sp=cu.splines.new('POLY'); sp.points.add(30)
        for i in range(31):
            a=math.pi*i/30; sp.points[i].co=(0.52*math.cos(a),0.0,0.43+0.55*math.sin(a),1)
        ho=bpy.data.objects.new("h",cu); S.collection.objects.link(ho); ho.data.materials.append(METAL); ho.parent=root
    return root
def shovel(loc,rot,s=1.0):
    root=bpy.data.objects.new("sh",None); S.collection.objects.link(root); root.location=loc; root.rotation_euler=rot; root.scale=(s,s,s)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.022,depth=0.55,location=(0,0,0.38),vertices=16); sh=bpy.context.object; sh.data.materials.append(ORANGE); sh.parent=root; smooth(sh)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.07,minor_radius=0.02,location=(0,0,0.68),rotation=(math.pi/2,0,0)); hd=bpy.context.object; hd.data.materials.append(ORANGE); hd.parent=root; smooth(hd)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0.04)); bl=bpy.context.object; bl.scale=(0.13,0.018,0.17); bl.data.materials.append(METAL); bl.parent=root
    bm=bmesh.new(); bm.from_mesh(bl.data); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=0.12,segments=2,affect='EDGES'); bm.to_mesh(bl.data); bm.free(); smooth(bl)
    return root
def sphere(r,loc,m,sg=16,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=sg,ring_count=sg//2); o=bpy.context.object; o.scale=sc; o.data.materials.append(m); return smooth(o)
def stream(p0,p1,r=0.035,sag=0.25,n=26,wob=0.0):
    cu=bpy.data.curves.new("st",'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(n-1)
    for i in range(n):
        u=i/(n-1); x=lerp(p0[0],p1[0],u); y=lerp(p0[1],p1[1],u); z=lerp(p0[2],p1[2],u)-sag*u*(1-u)*0+(-0.0)
        z=p0[2]+(p1[2]-p0[2])*(u**1.6)
        x+=wob*math.sin(u*14); sp.points[i].co=(x,y+wob*0.5*math.cos(u*11),z,1)
    o=bpy.data.objects.new("st",cu); S.collection.objects.link(o); o.data.materials.append(WATER); return o
def puddle(r,z,seed=1,loc=(0,0)):
    rnd=random.Random(seed); n=72; ph=[rnd.uniform(0,6.28) for _ in range(3)]
    bm=bmesh.new(); c=bm.verts.new((loc[0],loc[1],z)); ring=[]
    for k in range(n):
        a=2*math.pi*k/n; rr=r*(1+0.12*math.sin(3*a+ph[0])+0.07*math.sin(5*a+ph[1])+0.04*math.sin(9*a+ph[2]))
        ring.append(bm.verts.new((loc[0]+rr*math.cos(a),loc[1]+rr*math.sin(a),z)))
    for k in range(n): bm.faces.new((c,ring[k],ring[(k+1)%n]))
    me=bpy.data.meshes.new("pd"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("pd",me); S.collection.objects.link(o); o.data.materials.append(WATER); return smooth(o)
def lights(key=560,warm=(1,0.82,0.58),kloc=(3.0,-3.2,3.2)):
    for n,loc,e,col,sz in [("key",kloc,key,warm,1.6),("rim",(-3.2,2.8,2.4),110,(0.6,0.85,1.0),2.5),("fill",(0,-4,1.2),60,(1,1,1),3)]:
        d=bpy.data.lights.new(n,'AREA'); d.energy=e; d.size=sz; d.color=col
        o=bpy.data.objects.new(n,d); S.collection.objects.link(o); o.location=loc
        o.rotation_euler=(Vector((0,0,0.5))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def cam(loc,tgt,lens=50,fstop=3.5,focus=None):
    d=bpy.data.cameras.new("c"); d.lens=lens; d.clip_start=0.01; d.clip_end=200; d.dof.use_dof=True; d.dof.aperture_fstop=fstop
    o=bpy.data.objects.new("c",d); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    d.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
# ----- grains
TINTS=[(1,1,1),(1.05,0.95,0.85),(0.9,0.85,0.78),(1.1,1.0,0.9),(0.95,0.9,0.82),(1.0,0.92,0.75)]
_gm=[]
def gmats():
    if not _gm:
        for i,t in enumerate(TINTS): _gm.append(sandshader(tint=t,s1=14,s2=55,bumpS=1.2))
    return _gm
def mgrain(r,loc,seed,sub=4):
    rnd=random.Random(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1.0); o=bpy.context.object
    ox,oy,oz=rnd.uniform(0,50),rnd.uniform(0,50),rnd.uniform(0,50)
    for v in o.data.vertices:
        p=v.co; n=mnoise.noise((p.x*1.6+ox,p.y*1.6+oy,p.z*1.6+oz)); n2=mnoise.noise((p.x*4+oy,p.y*4+oz,p.z*4+ox))
        v.co=p*(1+0.13*n+0.035*n2)
    sc=(rnd.uniform(0.9,1.12),rnd.uniform(0.85,1.05),rnd.uniform(0.78,1.0))
    o.scale=(r*sc[0],r*sc[1],r*sc[2]); o.rotation_euler=(rnd.uniform(0,6.28),rnd.uniform(0,6.28),rnd.uniform(0,6.28)); o.location=loc
    o.data.materials.append(gmats()[seed%len(TINTS)]); smooth(o); return o
def inst_grains(points,rad,seed=1,sub=2):
    if not points: return
    me=bpy.data.meshes.new("gp"); me.from_pydata([tuple(p) for p in points],[],[]); o=bpy.data.objects.new("gp",me); S.collection.objects.link(o)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub+1,radius=rad); g=bpy.context.object
    rnd=random.Random(seed)
    for v in g.data.vertices: v.co=v.co*(1+0.22*mnoise.noise((v.co.x*90,v.co.y*90,v.co.z*90)))
    g.scale=(1.1,0.9,0.8); g.data.materials.append(sandshader(tint=tuple(0.88*c for c in TINTS[seed%6]),s1=14,s2=55,bumpS=0.6)); smooth(g)
    g.parent=o; o.instance_type='VERTS'
def drops(pts,r=0.03):
    for p in pts: sphere(r,p,WATER,12,(0.85,0.85,1.2))
def bridge(p,q,neck,Rr,n=30,m=None):
    a=Vector(p); b=Vector(q); d=(b-a); L=d.length; mid=(a+b)/2
    me=bpy.data.meshes.new("br"); bm=bmesh.new(); rings=[]
    for i in range(n+1):
        t=i/n*2-1; r=neck+(Rr-neck)*abs(t)**2.2
        rings.append([bm.verts.new((r*math.cos(k*2*math.pi/24),r*math.sin(k*2*math.pi/24),t*L*0.5*1.02)) for k in range(24)])
    for i in range(n):
        for k in range(24): bm.faces.new((rings[i][k],rings[i][(k+1)%24],rings[i+1][(k+1)%24],rings[i+1][k]))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("br",me); S.collection.objects.link(o)
    o.location=mid; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(m or WATER); return smooth(o)
def lattice(nx,nz,r,y,seed,jit=0.04,off=(0,0),sub=3,slip=None):
    rnd=random.Random(seed); P=[]
    for j in range(nz):
        for i in range(nx):
            x=(i-(nx-1)/2)*2*r+(r if j%2 else 0)+off[0]; z=(j-(nz-1)/2)*1.74*r+off[1]
            if slip: x+=slip(j,nz)
            p=(x+rnd.uniform(-jit,jit)*r,y+rnd.uniform(-0.1,0.1)*r,z+rnd.uniform(-jit,jit)*r); P.append(p); mgrain(r*rnd.uniform(0.86,0.9),p,seed*100+j*50+i,sub)
    return P
def bgl(y=1.6,seed=3,sub=3):
    rnd=random.Random(seed)
    for j in range(5):
        for i in range(7):
            mgrain(0.62,((i-3)*1.25+(0.62 if j%2 else 0),y+rnd.uniform(0,0.5),(j-2)*1.1-0.1),seed*70+j*9+i,sub)
def aquarium(level,xr=3.6,zlo=-3.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,(level+zlo)/2)); o=bpy.context.object
    o.scale=(xr*2,1.2,(level-zlo)); o.data.materials.append(mat("aq",(0.8,0.95,1.0),0.02,**{"Transmission Weight":1.0,"IOR":1.33})); return o
# ================= SCENES
def tall_cam(t,a=(3.0,-3.6,1.9),b=(2.3,-2.8,1.4)):
    cam(lerpv(a,b,sm(t)),(0,0,0.45),46,4.5)
BR=lambda t: t  # alias
def beach_common(Hn,sand): make_ground(Hn,sand)
def sc101():  # dry: bucket lifts, castle slumps into talus cone, grains avalanche
    base=ground_noise(); C=frustumH(0,0)
    H=np.maximum(base,C); k=seg(T,0.22,1.0); Hn=relax2(H,int(k*360),0.62,0.55)
    make_ground(Hn,sandshader())
    lift=sm(seg(T,0.0,0.22)); bucket((0.0,0.0,0.4+0.0+lift*3.0),(math.pi,0,0),1.0,handle=False)
    rnd=np.random.RandomState(5); pts=[]
    for i in range(500):
        a=rnd.uniform(0,6.28); rr=rnd.uniform(0.25,0.5); t0=rnd.uniform(0.2,0.8); ph=seg(T,t0,t0+0.45)
        if ph<=0 or ph>=1: continue
        d=rr+ph**0.8*rnd.uniform(0.2,0.75); x=d*math.cos(a); y=d*math.sin(a); z=max(0.012,0.75*(1-ph)**1.6*rr*1.3+0.012)
        pts.append((x,y,z))
    inst_grains(pts,0.014,2); tall_cam(T)
def sc102():  # shovel taps the inverted bucket, bucket lifts, firm castle stands, drop falls
    base=ground_noise(); C=frustumH(0,0); H=np.maximum(base,C)
    wet=seg(T,0.55,0.95)
    make_ground(H,sandshader(0.55,(0,0),0.6,tint=(0.95,0.9,0.85)))
    lift=sm(seg(T,0.30,0.52))
    bucket((0.0,0.0,0.4+lift*3.2),(math.pi,0,0),1.0,handle=False)
    # shovel tapping bucket base (visible while bucket down) then pulled away
    tap=abs(math.sin(T*DUR*2*math.pi*1.4))*0.12 if T<0.3 else 0
    away=sm(seg(T,0.30,0.45))
    shovel((0.15+away*1.4,-0.1,0.88+tap+away*0.8),(0.5,0.2,0),1.0)
    # drops
    rnd=np.random.RandomState(7); f=T*DUR*2.4; pts=[]
    if T>0.5:
        for i in range(5):
            u=(i/5+f)%1.0; pts.append((rnd.uniform(-0.12,0.12),rnd.uniform(-0.12,0.12),max(0.82,2.6-1.8*u*u)))
    drops(pts,0.028)
    tall_cam(T,(2.5,-3.0,1.6),(1.8,-2.1,1.2))
def sc103():  # bucket of water pours: castle slumps, puddle grows
    base=ground_noise(); C=frustumH(0,0); H=np.maximum(base,C)
    k=seg(T,0.28,1.0); Hn=relax2(H,int(k*560),0.045,0.5)
    wg=sm(seg(T,0.2,0.8)); make_ground(Hn,sandshader(wg,(0,0),9.0,tint=(0.95,0.9,0.85)))
    pl=seg(T,0.3,1.0); puddle(0.1+1.3*sm(pl),0.012,3)
    ang=lerp(0.4,2.3,sm(seg(T,0.0,0.25))); bk=bucket((1.55,0.0,2.4),(0,ang,0),1.0)
    tip=(1.05-0.35*seg(T,0.2,0.6),0.0,2.3)
    if T>0.18: stream(tip,(0.0,0.0,0.9*(1-sm(seg(T,0.3,1.0)))+0.1),0.04,wob=0.01)
    if T>0.22:
        rnd=random.Random(4)
        for i in range(10):
            a=rnd.uniform(0,6.28); u=rnd.random()*0.5; drops([(0.15*math.cos(a)*(1+u*3),0.15*math.sin(a)*(1+u*3),0.12+0.4*u*(1-u))],0.012)
    tall_cam(T,(3.2,-3.8,1.9),(2.4,-2.8,1.3))
def sc104():  # question + "come closer": dolly from beach to extreme macro over sand grains
    base=ground_noise(); make_ground(base,sandshader(s1=120,s2=420))
    rnd=np.random.RandomState(2); pts=[]
    for i in range(6500):
        r_=0.6*math.sqrt(rnd.rand()); a_=rnd.rand()*6.28; pts.append((r_*math.cos(a_)+0.0,r_*math.sin(a_)-0.05,0.006+0.012*rnd.rand()))
    inst_grains(pts,0.016,3,2)
    k=sm(T)
    cam(lerpv((3.0,-3.4,1.6),(0.08,-0.28,0.10),k),lerpv((0,0.3,0.4),(0.0,-0.05,0.0),k),lerp(40,60,k),lerp(4.5,2.4,k))
def pair_scene(gapfun,neckfun,Rend=0.40,drop=None):
    R=0.62; g=gapfun
    mgrain(R,(-R-g/2,0,0),11,4); mgrain(R,(R+g/2,0,0),12,4)
    if neckfun>0.005: bridge((-R,0,0),(R,0,0),neckfun,Rend,n=36)
    bgl()
def sc106():  # drop falls on contact; meniscus bridge grows
    gap=0.05; pair_scene(gap, 0.0 if T<0.28 else 0.03+0.15*sm(seg(T,0.28,0.7)))
    if T<0.3: drops([(0.0,-0.55,lerp(2.4,0.05,seg(T,0.0,0.28)**1.5))],0.1)
    d=lerp(5.6,4.4,sm(T)); cam((lerp(0.8,-0.5,T),-d,lerp(0.35,0.1,T)),(0,0,0),36,2.8,focus=d)
def sc107():  # skin stretched: red arrows pull grains together, grains drift closer
    gap=lerp(0.06,0.0,sm(T)); pair_scene(gap,0.17,0.40)
    RED=mat("red",(0.95,0.08,0.06),0.4,**{"Emission Color":(1,0.1,0.05,1),"Emission Strength":0.6})
    pul=0.07*math.sin(T*DUR*5)
    for s in (-1,1):
        for dz in (0.30,-0.30):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.03,depth=0.42,location=(s*(0.33+pul),-0.34,dz),rotation=(0,math.pi/2,0)); c=bpy.context.object; c.data.materials.append(RED); smooth(c)
            bpy.ops.mesh.primitive_cone_add(radius1=0.085,radius2=0.0,depth=0.16,location=(s*(0.10+pul),-0.34,dz),rotation=(0,-s*math.pi/2,0)); c=bpy.context.object; c.data.materials.append(RED); smooth(c)
    a=lerp(-0.5,0.55,T); d=5.0; cam((d*math.sin(a),-d*math.cos(a),0.2),(0,0,0),38,2.8,focus=d)
def sc108():  # millions of bridges: lattice, camera glides across
    P=lattice(9,9,0.32,0,5,sub=3)
    for i,p in enumerate(P):
        for q in P[i+1:]:
            if (Vector(p)-Vector(q)).length<0.66: bridge(p,q,0.055,0.11,n=14)
    cam((lerp(-1.2,1.2,sm(T)),-4.0,lerp(-0.4,0.4,T)),(lerp(-0.4,0.4,T),0,0),55,3.0,focus=4.0)
def sc109():  # 1%: tiny bridges only at contacts, a few drops
    P=lattice(9,9,0.32,0,6,sub=3)
    for i,p in enumerate(P):
        for q in P[i+1:]:
            if (Vector(p)-Vector(q)).length<0.66: bridge(p,q,0.03,0.07,n=12)
    cam(lerpv((0.3,-3.4,0.2),(-0.2,-2.7,0.0),sm(T)),(0,0,0),50,2.6,focus=3.2)
def sc110():  # flooded: water rises, bridges swallowed
    P=lattice(9,9,0.32,0,7,sub=3)
    lvl=lerp(-1.3,1.3,sm(seg(T,0.05,0.8)))
    for i,p in enumerate(P):
        for q in P[i+1:]:
            if (Vector(p)-Vector(q)).length<0.66 and p[2]>lvl+0.05: bridge(p,q,0.055,0.11,n=12)
    aquarium(lvl)
    cam(lerpv((0.2,-4.4,0.5),(0.1,-3.6,0.3),sm(T)),(0,0,0.1),55,3.0)
def sc111():  # grains slide over each other in water
    k=sm(seg(T,0.1,1.0))
    P=lattice(9,9,0.32,0,7,sub=3,slip=lambda j,nz:(j/(nz-1))*0.9*k)
    aquarium(2.0)
    cam(lerpv((-0.8,-4.2,0.2),(0.8,-3.8,0.1),sm(T)),(0,0,0.0),55,3.0)
def sc112():  # castle in sun, drying
    base=ground_noise(); C=frustumH(0,0); H=np.maximum(base,C)
    wg=1.0-sm(T)*0.95
    make_ground(H,sandshader(wg*0.9,(0,0),9.0,tint=(1.02,0.96,0.88)))
    bucket((1.35,0.6,0.4),(0.0,0.0,0.0),0.9,handle=False)  # upright bucket beside
    shovel((-1.0,0.7,0.0),(1.2,0.3,0.5),1.0)
    a=lerp(-0.9,0.0,T); d=lerp(5.8,4.6,T); cam((d*math.sin(a)+0.5,-d*math.cos(a),lerp(2.1,1.6,T)),(0,0,0.45),46,4.0)
def sc113():  # question: slow push in; grains tremble
    base=ground_noise(); C=frustumH(0,0); H=np.maximum(base,C)
    make_ground(H,sandshader(0.05,(0,0),9.0,tint=(1.04,0.98,0.9)))
    bucket((1.35,0.6,0.4),(0.0,0.0,0.0),0.9,handle=False); shovel((-1.0,0.7,0.0),(1.2,0.3,0.5),1.0)
    rnd=random.Random(9); pts=[]
    for i in range(9):
        u=(T*1.4+i*0.11)%1; a=rnd.uniform(-1.5,-0.8); pts.append((0.46*math.cos(a)+0.12*u,0.46*math.sin(a)-0.2*u,0.02+0.02*u))
    inst_grains(pts,0.014,4)
    k=sm(T); cam(lerpv((3.4,-3.0,1.4),(1.3,-1.5,0.7),k),(0,0,0.45),50,3.2)
D={101:sc101,102:sc102,103:sc103,104:sc104,106:sc106,107:sc107,108:sc108,109:sc109,110:sc110,111:sc111,112:sc112,113:sc113}
MACRO={106,107,108,109,110,111}
if SCN in MACRO: lights(900,(1,0.85,0.65),(2.5,-3.5,2.6))
else: lights()
D[SCN](); bpy.ops.render.render(write_still=True)
