import bpy, math, random, sys
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
SCN=int(args[0]); OUT=args[1]; RES=int(args[2]); SMP=int(args[3]); T=float(args[4]) if len(args)>4 else 0.5; DUR=float(args[5]) if len(args)>5 else 3.0
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.engine='CYCLES'
S.cycles.samples=SMP; S.cycles.use_denoising=True
try: S.cycles.device='CPU'
except: pass
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=RES
S.view_settings.view_transform='Standard'; S.view_settings.exposure=-0.9
S.render.filepath=OUT; S.render.image_settings.file_format='PNG'
W=bpy.data.worlds.new("w"); S.world=W; W.use_nodes=True
bg=W.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.0,0.30,0.34,1); bg.inputs[1].default_value=1.0
def clamp(x,a=0,b=1): return max(a,min(b,x))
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
def sandmat(name,col,rough,bump=0.35,scale=500):
    m=mat(name,col,rough); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=8
    v=nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=scale*0.6
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.inputs["Factor"].default_value=0.5
    nt.links.new(n.outputs["Fac"],mx.inputs[6]); nt.links.new(v.outputs["Distance"],mx.inputs[7])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump
    nt.links.new(mx.outputs[2],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    cr=nt.nodes.new("ShaderNodeMix"); cr.data_type='RGBA'; cr.inputs["Factor"].default_value=0.35
    cr.inputs[6].default_value=(*col,1); cr.inputs[7].default_value=(col[0]*0.55,col[1]*0.5,col[2]*0.45,1)
    nt.links.new(n.outputs["Fac"],cr.inputs[0]); nt.links.new(cr.outputs[2],b.inputs["Base Color"])
    return m
DRY=sandmat("dry",(0.80,0.55,0.26),0.85); WET=sandmat("wet",(0.34,0.19,0.08),0.35,0.3)
WET.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=0.15
GRAINS=[mat("g%d"%i,c,0.62,**{"Specular IOR Level":0.25}) for i,c in enumerate([(0.80,0.50,0.18),(0.88,0.64,0.30),(0.70,0.40,0.15),(0.92,0.74,0.46),(0.66,0.46,0.27),(0.84,0.55,0.24)])]
GRAIN=GRAINS[0]
WATER=mat("water",(0.20,0.50,1.0),0.12,**{"Transmission Weight":0.75,"IOR":1.33,"Emission Color":(0.1,0.4,1.0,1),"Emission Strength":0.12})
BLUE=mat("blue",(0.15,0.35,0.9),0.35); RED=mat("red",(0.95,0.25,0.12),0.4,**{"Emission Color":(1,0.2,0.05,1),"Emission Strength":1.5})
SUN=mat("sun",(1,0.7,0.3),0.5,**{"Emission Color":(1,0.62,0.2,1),"Emission Strength":14})
GROUND=sandmat("ground",(0.72,0.50,0.25),0.9,0.5,300)
def obj_mat(o,m): o.data.materials.clear(); o.data.materials.append(m); return o
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
    return o
def sphere(r,loc,m,seg=32,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object; o.scale=sc
    return smooth(obj_mat(o,m))
def grain(r,loc,seed):
    rnd=random.Random(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=r,location=loc); o=bpy.context.object
    for v in o.data.vertices:
        k=1+0.06*rnd.uniform(-1,1); v.co*=k
    o.scale=(rnd.uniform(0.85,1.15),rnd.uniform(0.85,1.1),rnd.uniform(0.8,1.05)); o.rotation_euler=(rnd.random()*6,rnd.random()*6,rnd.random()*6)
    md=o.modifiers.new("d","DISPLACE"); tx=bpy.data.textures.new("t%d"%seed,'CLOUDS'); tx.noise_scale=0.35; md.texture=tx; md.strength=0.06*r
    for p in o.data.polygons: p.use_smooth=rnd.random()<0.8
    return obj_mat(o,rnd.choice(GRAINS))
def box(sz,loc,m,bev=0.02,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.scale=sz; o.rotation_euler=rot
    bpy.ops.object.transform_apply(scale=True)
    md=o.modifiers.new("b","BEVEL"); md.width=bev; md.segments=4
    return smooth(obj_mat(o,m))
def cyl(r,h,loc,m,rot=(0,0,0),v=48,r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,vertices=v,rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=h,location=loc,vertices=v,rotation=rot)
    return smooth(obj_mat(bpy.context.object,m))
def castle(loc,m,s=1.0,slump=0.0,pile=False):
    x,y,z=loc; k=1-0.8*slump
    h=1.25*s*k; rb=0.78*s*(1+1.1*slump); rt=0.58*s*(1+1.6*slump)
    if pile: rb=0.78*s*(1+1.3*slump); rt=0.58*s*(1-0.85*slump); h=1.25*s*(1-0.45*slump)
    body=cyl(rb,h,(x,y,z+h/2),m,v=8,r2=rt,rot=(0,0,math.pi/8))
    if slump<0.55:
        for i in range(8):
            a=i*math.pi/4+math.pi/8; box((0.10*s,0.07*s,0.09*s),(x+rt*0.93*math.cos(a),y+rt*0.93*math.sin(a),z+h+0.045*s),m,0.012*s,(0,0,a))
        for a in (math.pi/4,3*math.pi/4,5*math.pi/4,7*math.pi/4):
            tx,ty=x+0.78*s*math.cos(a),y+0.78*s*math.sin(a); th=0.8*s*k
            cyl(0.2*s,th,(tx,ty,z+th/2),m,v=16,r2=0.16*s)
            for j in range(6):
                aa=j*math.pi/3; box((0.06*s,0.05*s,0.07*s),(tx+0.15*s*math.cos(aa),ty+0.15*s*math.sin(aa),z+th+0.035*s),m,0.01*s,(0,0,aa))
        door=box((0.14*s,0.05*s,0.26*s),(x-0.0,y-rb*0.88,z+0.14*s),mat("door",(0.05,0.03,0.02),0.9),0.03*s,(0,0,0))
        for i in range(2): bpy.ops.mesh.primitive_torus_add(major_radius=(rb+rt)/2*(0.82+0.12*i),minor_radius=0.012*s,location=(x,y,z+h*(0.35+0.3*i)),major_segments=8,minor_segments=6,rotation=(0,0,math.pi/8)); obj_mat(bpy.context.object,m)
    return body
def bucket(loc,rot,s=1.0):
    BK=mat("bk",(0.12,0.32,0.8),0.5)
    c=cyl(0.5*s,0.75*s,loc,BK,rot=rot,v=48,r2=0.38*s)
    return c
def ground(r=6,z=0,m=None):
    bpy.ops.mesh.primitive_circle_add(radius=r,fill_type='NGON',location=(0,0,z),vertices=96); return obj_mat(bpy.context.object,m or GROUND)
def lights(k=420,tilt=0):
    for n,loc,e,col,sz in [("key",(2.5,-3,4),k,(1,0.88,0.7),2.5),("rim",(-3,2.5,2.5),k*0.6,(0.6,0.85,1.0),2.5),("fill",(0,-4,1),k*0.12,(1,1,1),3)]:
        d=bpy.data.lights.new(n,'AREA'); d.energy=e; d.size=sz; d.color=col
        o=bpy.data.objects.new(n,d); S.collection.objects.link(o); o.location=loc
        o.rotation_euler=(Vector((0,0,0.5))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def cam(loc,tgt,lens=50,fstop=3.5,focus=None):
    d=bpy.data.cameras.new("c"); d.lens=lens; d.clip_start=0.01; d.clip_end=100; d.dof.use_dof=True; d.dof.aperture_fstop=fstop
    o=bpy.data.objects.new("c",d); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    d.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
def lattice(nx,nz,r,y,seed,jit=0.04,off=(0,0),skip=None,col=None):
    rnd=random.Random(seed); P=[]
    for j in range(nz):
        for i in range(nx):
            x=(i-(nx-1)/2)*2*r+(r if j%2 else 0)+off[0]; z=(j-(nz-1)/2)*1.74*r+off[1]
            if skip and skip(x,z): continue
            p=(x+rnd.uniform(-jit,jit)*r,y+rnd.uniform(-0.1,0.1)*r,z+rnd.uniform(-jit,jit)*r); P.append(p); grain(r*rnd.uniform(0.86,0.9),p,seed*100+j*50+i)
    return P
def bridge(p,q,neck,R,m=WATER,n=40):
    a=Vector(p); b=Vector(q); d=(b-a); L=d.length; mid=(a+b)/2
    import bmesh
    me=bpy.data.meshes.new("br"); bm=bmesh.new(); rings=[]
    for i in range(n+1):
        t=i/n*2-1; r=neck+(R-neck)*abs(t)**2.2
        ring=[bm.verts.new((r*math.cos(k*2*math.pi/32),r*math.sin(k*2*math.pi/32),t*L*0.5*1.02)) for k in range(32)]; rings.append(ring)
    for i in range(n):
        for k in range(32): bm.faces.new((rings[i][k],rings[i][(k+1)%32],rings[i+1][(k+1)%32],rings[i+1][k]))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("br",me); S.collection.objects.link(o)
    o.location=mid; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(m)
    return smooth(o)
def macro_cam(z=0,k=0):
    cam(lerpv((0.3,-4.6,0.2+z),(0.5,-4.0,0.1+z),k),(0,0,z),55,2.8,focus=4.6)
def a_pair(gap=0.0,R=0.62,y=0):
    grain(R,(-R+gap/2*-1,y,0),11); grain(R,(R+gap/2,y,0),12)
def bgl(y=1.4,seed=3):
    rnd=random.Random(seed)
    for j in range(5):
        for i in range(6):
            r=0.62; grain(r,((i-2.5)*1.25+(0.62 if j%2 else 0),y+rnd.uniform(0,0.4),(j-2)*1.1-0.1),seed*70+j*9+i)

def sc101():
    ground(); k=seg(T,0.1,0.85); castle((0,0,0),DRY,1.0,slump=sm(k),pile=True)
    rnd=random.Random(4)
    for i in range(70):
        a=rnd.uniform(0,6.28); v=rnd.uniform(0.3,1.1); ph=seg(T,0.1+rnd.uniform(0,0.2),1.0)
        r=0.5+v*1.4*ph; z=max(0.03,0.9*(1-ph)**2*rnd.uniform(0.4,1.1)+0.03)
        grain(0.032,(r*math.cos(a),r*math.sin(a),z),i)
    cam(lerpv((4.2,-5.0,2.2),(3.4,-4.4,1.4),sm(T)),(0,0,0.55),46,4)
def sc102():
    ground(); castle((0,0,0),WET,1.0); hit=seg(T,0,0.62)
    if T<0.64: sphere(0.08,(0.0,0.0,2.4-1.05*hit),WATER,16,(0.8,0.8,1.2+0.4*hit))
    else:
        k=seg(T,0.64,1.0)
        for i in range(8):
            a=i*0.785; sphere(0.025,(0.35*k*math.cos(a),0.35*k*math.sin(a),1.28+0.25*k*(1-k)*3),WATER,10)
    cam(lerpv((4.0,-4.8,2.0),(3.2,-4.0,1.6),sm(T)),(0,0,0.9),46,4)
def sc103():
    W2=mat("pud",(0.15,0.4,0.9),0.12,**{"Transmission Weight":0.5,"Emission Color":(0.1,0.3,0.9,1),"Emission Strength":0.1})
    ground(); sl=seg(T,0.3,0.95); castle((0,0,0),WET,1.0,slump=sm(sl))
    pl=cyl(0.3+1.6*sm(seg(T,0.35,1.0)),0.012,(0,0,0.01),W2,v=64)
    ang=lerp(0.9,2.3,sm(seg(T,0.0,0.45))); bucket((1.5,-0.1,2.4),(0.0,ang,0.0))
    if T>0.25:
        f=(T*DUR*1.6)
        for i in range(16):
            u=(i/16+f)%1.0; sphere(0.05,(1.15-1.0*u,-0.1,2.3-2.25*u*u-0.1*u),WATER,10)
    cam(lerpv((4.2,-5.2,2.2),(3.5,-4.4,1.6),sm(T)),(0.3,0,0.9),44,4)
def sc104():
    ground(r=4,m=GROUND); rnd=random.Random(2)
    for i in range(90): grain(rnd.uniform(0.05,0.09),(rnd.uniform(-1.3,1.3),rnd.uniform(-1.3,1.3),0.07),i+9)
    castle((0,1.6,0),DRY,0.5)
    k=sm(T); cam(lerpv((2.8,-3.6,1.7),(0.25,-0.9,0.28),k),lerpv((0,0.8,0.5),(0,0,0.05),k),lerp(40,60,k),lerp(4,2.4,k))
D3={101:sc101,102:sc102,103:sc103,104:sc104}
def scene():
    lights()
    if SCN in D3: D3[SCN](); return
    if SCN==1:  # dry sand won't hold
        ground(); k=sm(T)
        hh=1.5-0.7*k; b=cyl(1.1+0.8*k,hh,(0,0,hh/2),DRY,v=64,r2=0.12)
        rnd=random.Random(1)
        for i in range(140):
            a=rnd.uniform(0,6.28); r=rnd.uniform(0.2,1.5); z=max(0.02,0.5*(1-r/1.6))
            grain(0.035,(r*math.cos(a),r*math.sin(a),z),i)
        cam(lerpv((4.4,-5.2,2.0),(3.6,-4.6,1.6),sm(T)),(0,0,0.5),48,4)
    elif SCN==2:  # splash of water, castle stands
        ground(); castle((0,0,0),WET,1.0); sphere(0.08,(0.0,0.0,2.3-0.9*sm(T)),WATER,16,(0.8,0.8,1.2))
        cam((3.6,-4.4,2.0),(0,0,0.9),46,4)
    elif SCN==3:  # bucket: slump
        W2=mat("pud",(0.15,0.4,0.9),0.05,**{"Transmission Weight":0.5,"Emission Color":(0.1,0.3,0.9,1),"Emission Strength":0.1})
        ground(); sphere(1.0,(0,0,0.0),WET,48,(1.2,1.2,0.38)); pl=cyl(1.9,0.012,(0,0,0.01),W2,v=64)
        bk=bucket((1.3,-0.3,1.9),(0.0,2.2,0.0))
        for i in range(14): sphere(0.05,(0.7-0.04*i,-0.28,1.55-0.12*i*(1+0.1*i)),WATER,12)
        cam((3.8,-4.6,2.0),(0.2,0,0.6),44,4)
    elif SCN==4:  # zoom into grains (question)
        ground(r=3,m=DRY); rnd=random.Random(2)
        for i in range(60): grain(rnd.uniform(0.05,0.08),(rnd.uniform(-0.9,0.9),rnd.uniform(-0.9,0.9),0.07),i+9)
        cam((0.6,-1.2,0.55),(0,0,0.05),60,2.2)
    elif SCN==5: a_pair(0.0); bgl(); macro_cam(0,0.0)
    elif SCN==6:
        a_pair(0.06); bridge((-0.0,0,0),(0.0,0,0),0.0,0.0) if False else None
        bridge((-0.62,0,0),(0.62,0,0),0.12+0.18*sm(T),0.40); bgl(); macro_cam(0,0.0)
    elif SCN==7:  # skin stretched + pulls
        a_pair(0.06); bridge((-0.62,0,0),(0.62,0,0),0.16,0.40); bgl(seed=4)
        for s in (-1,1):
            for dz in (0.28,-0.28):
                cyl(0.03,0.45,(s*0.28,-0.32,dz),RED,rot=(0,math.pi/2,0)); cyl(0.08,0.14,(s*0.08,-0.32,dz),RED,rot=(0,s*math.pi/2,0),r2=0.0,v=24)
        macro_cam(0,0.4)
    elif SCN==8:  # millions of bridges lattice
        P=lattice(9,9,0.32,0,5)
        rnd=random.Random(5)
        for i,p in enumerate(P):
            for q in P[i+1:]:
                if (Vector(p)-Vector(q)).length<0.66: bridge(p,q,0.05,0.10)
        cam((0.2,-4.2,0.3),(0,0,0),55,3.0)
    elif SCN==9:  # the sweet spot 1%
        P=lattice(9,9,0.32,0,6)
        for i,p in enumerate(P):
            for q in P[i+1:]:
                if (Vector(p)-Vector(q)).length<0.66: bridge(p,q,0.035,0.065)
        cam((0.2,-3.6,0.2),(0,0,0),50,3.0)
    elif SCN==10: # flooded
        lattice(9,9,0.32,0,7)
        bpy.ops.mesh.primitive_cube_add(location=(0,0,-0.5)); o=bpy.context.object; o.scale=(3.4,1.6,0.9); o.location=(0,0,-0.35); obj_mat(o,WATER)
        cam((0.2,-4.4,0.5),(0,0,0.2),55,3.0)
    elif SCN==11: # grains slide
        rnd=random.Random(8); sh=sm(T)
        for j in range(8):
            for i in range(9):
                x=(i-4)*0.64+(0.32 if j%2 else 0)+sh*0.5*(j-4)*0.25; z=(j-3.5)*0.56-0.4*sh*(j>3)*0.5
                grain(0.32,(x+rnd.uniform(-0.02,0.02),rnd.uniform(-0.03,0.03),z),90+i+j*9)
        bpy.ops.mesh.primitive_cube_add(location=(0,0,-0.9)); o=bpy.context.object; o.scale=(3.8,1.4,0.4); obj_mat(o,WATER)
        cam((0.2,-4.4,0.3),(0,0,0),55,3.0)
    elif SCN==12: # dry castle in sun
        ground(); castle((0,0,0),DRY,1.0)
        s=sphere(0.4,(1.5,0.4,2.4),SUN,48)
        for i in range(10):
            a=i*math.pi/5; cyl(0.015,0.5,(1.5+0.62*math.cos(a),0.4,2.4+0.62*math.sin(a)),SUN,rot=(0,math.pi/2-a,0),v=8)
        rnd=random.Random(3)
        for i in range(30): grain(0.03,(0.35+rnd.uniform(0,0.5),rnd.uniform(-0.3,0.3),0.05+rnd.uniform(0,0.7)*(1-seg(T,0,1))),i)
        cam((3.6,-4.4,1.9),(0,0,0.65),46,4)
scene(); bpy.ops.render.render(write_still=True)
