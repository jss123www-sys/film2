# Knuckle cracking ("קנאקים באצבעות"), line B, 14.12.2026. Units: 1 = 10 cm. Desk top surface z=0.
# Body set: real-size wooden desk on the channel's pine-green studio backdrop. Hands are metaball rigs converted to one smooth mesh.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Quaternion
D=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(D,'..','rice','lib.py')).read()
exec(src.split("# ---------- materials ----------")[0])
exec(open(os.path.join(D,'..','common','fastprims.py')).read())
st=open(os.path.join(D,'..','common','stage.py')).read()
exec(st.split("def _box(")[0])          # palette + _wood
T=CT; S.view_settings.exposure=-0.55
S.cycles.max_bounces=8; S.cycles.glossy_bounces=4; S.cycles.transmission_bounces=8; S.cycles.diffuse_bounces=3
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def eo(t): t=max(0,min(1,t)); return 1-(1-t)**3
# ---------------- set ----------------
def backdrop():
    W.node_tree.nodes["Background"].inputs[0].default_value=(*P_FL,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.35
    me=bpy.data.meshes.new("dome"); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=300); bm.to_mesh(me); bm.free()
    d=bpy.data.objects.new("dome",me); bpy.context.collection.objects.link(d)
    m=bpy.data.materials.new("dome"); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sp.inputs[0])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=-10; mr.inputs["From Max"].default_value=160; nt.links.new(sp.outputs["Z"],mr.inputs["Value"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(*P_HI,1); cr.color_ramp.elements[1].color=(*P_LO,1); nt.links.new(mr.outputs["Result"],cr.inputs[0])
    em=nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value=0.75; nt.links.new(cr.outputs["Color"],em.inputs[0])
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0],o.inputs[0]); d.data.materials.append(m)
    d.visible_diffuse=False; d.visible_transmission=False; d.visible_shadow=False; d.visible_glossy=False
def desk(w=40,dd=24):
    tints=[(0.60,0.31,0.14),(0.52,0.26,0.115),(0.68,0.35,0.16),(0.47,0.23,0.10),(0.58,0.29,0.13)]
    pl=2.4; n=int(dd/pl)
    for i in range(n):
        y=-dd/2+pl*(i+0.5)
        box("pl%d"%i,(0,y,-0.25+random.uniform(-0.006,0.006)),(w,pl-0.03,0.5),_wood("pl%d"%i,tints[i%5],i+3,'X',2.2),0.03)
    box("core",(0,0,-0.6),(w-0.2,dd-0.2,0.2),mat("core",(0.02,0.012,0.008),0.9))
def lights(k=1.0,cx=0,cy=0):
    l=light('AREA',(cx-7,cy-8,9),5200*k,(1,0.9,0.78),size=7); aim(l,(cx,cy,0.3))
    l=light('AREA',(cx+9,cy-5,4),1800*k,(0.72,0.86,1.0),size=8); aim(l,(cx,cy,0.5))
    l=light('AREA',(cx+2,cy+9,6),3500*k,(1,0.75,0.5),size=5); aim(l,(cx,cy,0.5))
# ---------------- materials ----------------
def pm(name,col,rough=0.5,sss=0.0,sss_rad=(1.0,0.4,0.25),coat=0.0,trans=0.0,ior=1.45,emit=None,es=0.0,bumps=(),spec=0.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Transmission Weight"].default_value=trans; b.inputs["IOR"].default_value=ior
    try:
        b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=sss_rad; b.inputs["Subsurface Scale"].default_value=0.05
    except Exception: pass
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=es
    tc=nt.nodes.new("ShaderNodeTexCoord"); last=None
    for (kind,scale,strength,extra) in bumps:
        if kind=='noise':
            t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=scale; t.inputs["Detail"].default_value=12
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"]); out=t.outputs["Fac"]
        elif kind=='voro':
            t=nt.nodes.new("ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value=scale
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"]); out=t.outputs["Distance"]
        else:
            t=nt.nodes.new("ShaderNodeTexWave"); t.wave_type='BANDS'; t.bands_direction=extra or 'X'; t.inputs["Scale"].default_value=scale; t.inputs["Distortion"].default_value=5; t.inputs["Detail"].default_value=2
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"]); out=t.outputs["Fac"]
        bm=nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value=strength; bm.inputs["Distance"].default_value=0.02
        nt.links.new(out,bm.inputs["Height"])
        if last is not None: nt.links.new(last,bm.inputs["Normal"])
        last=bm.outputs["Normal"]
    if last is not None: nt.links.new(last,b.inputs["Normal"])
    return m


def skin(name,col=(0.62,0.36,0.25),old=0.0,nail=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value=0.5-0.1*old
    b.inputs["Subsurface Weight"].default_value=0.35; b.inputs["Subsurface Radius"].default_value=(1.0,0.4,0.25); b.inputs["Subsurface Scale"].default_value=0.03
    b.inputs["Coat Weight"].default_value=0.04
    tc=nt.nodes.new("ShaderNodeTexCoord")
    n2=nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=6; n2.inputs["Detail"].default_value=4; nt.links.new(tc.outputs["Object"],n2.inputs["Vector"])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.inputs["A"].default_value=(*col,1); mx.inputs["B"].default_value=(col[0]*1.06,col[1]*0.74,col[2]*0.72,1)
    nt.links.new(n2.outputs["Fac"],mx.inputs["Factor"]); cout=mx.outputs[2]
    if old>0:   # age spots
        vo=nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=9; nt.links.new(tc.outputs["Object"],vo.inputs["Vector"])
        sp=nt.nodes.new("ShaderNodeMapRange"); sp.inputs["From Min"].default_value=0.0; sp.inputs["From Max"].default_value=0.12; sp.inputs["To Min"].default_value=old*0.7; sp.inputs["To Max"].default_value=0.0; sp.clamp=True
        nt.links.new(vo.outputs["Distance"],sp.inputs["Value"])
        m2=nt.nodes.new("ShaderNodeMix"); m2.data_type='RGBA'; m2.inputs["B"].default_value=(col[0]*0.55,col[1]*0.42,col[2]*0.33,1)
        nt.links.new(sp.outputs["Result"],m2.inputs["Factor"]); nt.links.new(cout,m2.inputs["A"]); cout=m2.outputs[2]
    nt.links.new(cout,b.inputs["Base Color"])
    vo=nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature='DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value=130; nt.links.new(tc.outputs["Object"],vo.inputs["Vector"])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=420; nz.inputs["Detail"].default_value=6; nt.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    wv=nt.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='Y'; wv.inputs["Scale"].default_value=26; wv.inputs["Distortion"].default_value=6; wv.inputs["Detail"].default_value=3
    nt.links.new(tc.outputs["Object"],wv.inputs["Vector"])
    ad=nt.nodes.new("ShaderNodeMath"); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=0.6; nt.links.new(vo.outputs["Distance"],ad.inputs[0]); nt.links.new(nz.outputs["Fac"],ad.inputs[2])
    ad2=nt.nodes.new("ShaderNodeMath"); ad2.operation='MULTIPLY_ADD'; ad2.inputs[1].default_value=0.25+0.5*old; nt.links.new(wv.outputs["Fac"],ad2.inputs[0]); nt.links.new(ad.outputs[0],ad2.inputs[2])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.35+0.25*old; bp.inputs["Distance"].default_value=0.004; nt.links.new(ad2.outputs[0],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
SKIN=skin("skin",(0.56,0.30,0.19))
NAIL=mat("nail",(0.88,0.60,0.56),0.12,coat=1.0)
# ---------------- hand: rigged generic hand (WebXR input profiles, MIT, assets/LICENSE-webxr-input-profiles.md) ----------------
FN=("index","middle","ring","pinky")
def hand(name,side='right',loc=(0,0,0),rot=(0,0,0),scale=10.0,curl=None,thumb=(0,0,0),spread=0.0,sk=None,nailm=None,axis='X',sub=2):
    """curl: dict finger->(mcp,pip,dip) degrees of flexion. Returns (root, armature, mesh)."""
    sk=sk or SKIN; nailm=nailm or NAIL; curl=curl or {}
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(D,'assets',side+'.glb'))
    new=[o for o in bpy.data.objects if o not in before]
    arm=[o for o in new if o.type=='ARMATURE'][0]; me=[o for o in new if o.type=='MESH' and 'hand' in o.name.lower()][0]
    for o in new:
        if o.type=='MESH' and o is not me: bpy.data.objects.remove(o)
    me.data.materials.clear(); me.data.materials.append(sk)
    for pg in me.data.polygons: pg.use_smooth=True
    if sub: 
        md=me.modifiers.new("sub","SUBSURF"); md.levels=sub; md.render_levels=sub
        bpy.ops.object.select_all(action='DESELECT')
        me.modifiers.move(len(me.modifiers)-1,0) if False else None
    pb=arm.pose.bones; bones=arm.data.bones
    H=lambda n: bones[n].head_local.copy()
    pn=(H("index-finger-phalanx-proximal")-H("wrist")).cross(H("pinky-finger-phalanx-proximal")-H("wrist")).normalized()
    if side=='left': pn=-pn
    # the generic hand's bones are NOT chained (all hang off the wrist), so the chain is composed here by hand
    FLEX=1.0
    def chain(names,angles,axis_fn,extra=None):
        C=Matrix.Identity(4)
        for k,(bn,ang) in enumerate(zip(names,angles)):
            if bn not in pb: continue
            nxt=names[k+1] if k+1<len(names) else None
            hk=H(bn)
            if abs(ang)>1e-6:
                d=((H(nxt) if nxt else hk+ (hk-H(names[k-1])))-hk).normalized()
                ax=axis_fn(d)
                Rk=Matrix.Translation(hk)@Quaternion(ax,math.radians(ang*FLEX)).to_matrix().to_4x4()@Matrix.Translation(-hk)
                C=C@Rk
            pb[bn].matrix=C@bones[bn].matrix_local
            bpy.context.view_layer.update()
    for i,f in enumerate(FN):
        mcp,pip,dip=curl.get(f,(0,0,0)); fb=f+"-finger-"
        names=[fb+"phalanx-proximal",fb+"phalanx-intermediate",fb+"phalanx-distal",fb+"tip"]
        sp=spread*(1.5-i)
        def axf(d,sp=sp):
            return d.cross(pn).normalized()
        C0=Matrix.Identity(4)
        if sp:
            hk=H(names[0]); C0=Matrix.Translation(hk)@Quaternion(pn,math.radians(sp)).to_matrix().to_4x4()@Matrix.Translation(-hk)
        Cc=C0
        for k,(bn,ang) in enumerate(zip(names,(mcp,pip,dip,0))):
            hk=H(bn); nxt=names[k+1] if k+1<len(names) else None
            d=((H(nxt)-hk) if nxt else (hk-H(names[k-1]))).normalized()
            if abs(ang)>1e-6:
                Cc=Cc@(Matrix.Translation(hk)@Quaternion(d.cross(pn).normalized(),math.radians(ang*FLEX)).to_matrix().to_4x4()@Matrix.Translation(-hk))
            pb[bn].matrix=Cc@bones[bn].matrix_local
    t0,t1,t2=thumb
    tn=["thumb-metacarpal","thumb-phalanx-proximal","thumb-phalanx-distal","thumb-tip"]
    Cc=Matrix.Identity(4)
    for k,(bn,ang) in enumerate(zip(tn,(t2,t0,t1,0))):
        hk=H(bn); nxt=tn[k+1] if k+1<len(tn) else None
        d=((H(nxt)-hk) if nxt else (hk-H(tn[k-1]))).normalized()
        if abs(ang)>1e-6:
            Cc=Cc@(Matrix.Translation(hk)@Quaternion(d.cross(pn).normalized(),math.radians(ang*FLEX)).to_matrix().to_4x4()@Matrix.Translation(-hk))
        pb[bn].matrix=Cc@bones[bn].matrix_local
    bpy.context.view_layer.update()
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root)
    arm.parent=root
    root.scale=(scale,)*3; root.rotation_euler=rot; root.location=loc
    bpy.context.view_layer.update()
    # nails: ray-cast onto the back of each fingertip, parented to the hand root
    dg=bpy.context.evaluated_depsgraph_get(); MW=arm.matrix_world; pnw=(MW.to_3x3()@pn).normalized()
    tips=[(f+"-finger-phalanx-distal",f+"-finger-tip",1.0) for f in FN]+[("thumb-phalanx-distal","thumb-tip",1.15)]
    for bn,tn,k in tips:
        a_=MW@pb[bn].head; b_=MW@pb[tn].head; P=a_+(b_-a_)*0.55; d=(b_-a_).normalized()
        # dorsal direction for this segment: perpendicular to d, away from the palm
        dors=(-pnw-d*(-pnw).dot(d)).normalized()
        hit,hp,hn,_,_,_=bpy.context.scene.ray_cast(dg,P+dors*0.3*scale/10,-dors)
        if not hit: continue
        r=(b_-a_).length*0.42*k
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=12,radius=1.0)
        for v in bm.verts:
            if v.co.z<0: v.co.z*=0.1
        nme=bpy.data.meshes.new("nail"); bm.to_mesh(nme); bm.free(); n=bpy.data.objects.new("nail",nme); bpy.context.collection.objects.link(n)
        for pg in nme.polygons: pg.use_smooth=True
        nme.materials.append(nailm)
        side=d.cross(hn).normalized(); fw=hn.cross(side).normalized()
        M=Matrix((side,fw,hn)).transposed().to_4x4()
        n.matrix_world=Matrix.Translation(hp-hn*r*0.12+d*r*0.15)@M@Matrix.Diagonal((r*0.62,r*0.95,r*0.22,1))
        mw=n.matrix_world.copy(); n.parent=root; n.matrix_world=mw
    return root,arm,me
def sleeve(loc,rot,col=(0.12,0.16,0.22),r=0.42,L=2.5,name="slv",cuff=True):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=0.85; b.inputs["Sheen Weight"].default_value=0.0
    tc=nt.nodes.new("ShaderNodeTexCoord"); wv=nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value=180; wv.inputs["Distortion"].default_value=1.5
    nt.links.new(tc.outputs["Object"],wv.inputs["Vector"]); nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=8; nz.inputs["Detail"].default_value=6; nt.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    ad=nt.nodes.new("ShaderNodeMath"); ad.operation='ADD'; nt.links.new(wv.outputs["Fac"],ad.inputs[0]); nt.links.new(nz.outputs["Fac"],ad.inputs[1])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.5; nt.links.new(ad.outputs[0],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    bm=bmesh.new(); prof=[]
    for i in range(40):
        t=i/39; rr=r*(1.0+0.08*math.sin(t*9)+0.12*t)
        if cuff and t<0.12: rr=r*0.98
        prof.append((t*L,rr))
    rings=[]
    for (yy,rr) in prof:
        ring=[]
        for k in range(48):
            a=2*math.pi*k/48; wob=1+0.03*math.sin(a*3+yy*7)
            ring.append(bm.verts.new((rr*wob*math.cos(a),-yy,rr*wob*math.sin(a)*0.85)))
        rings.append(ring)
    for i in range(len(rings)-1):
        for k in range(48): bm.faces.new((rings[i][k],rings[i][(k+1)%48],rings[i+1][(k+1)%48],rings[i+1][k]))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    for pg in me.polygons: pg.use_smooth=True
    sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=0.04; o.modifiers.new("ss","SUBSURF").levels=1
    me.materials.append(m); o.location=loc; o.rotation_euler=rot; return o
def pop_burst(c,size=0.25,a=1.0,col=(1,0.85,0.3),cam=(0,-5,1)):
    m=mat("pop%d"%random.randint(0,99999),col,0.3,emit=col,es=8*a)
    c=Vector(c); v=(Vector(cam)-c).normalized(); u1=v.cross(Vector((0,0,1))).normalized(); u2=u1.cross(v).normalized()
    for k in range(8):
        ang=k*math.pi/4+0.2; d=u1*math.cos(ang)+u2*math.sin(ang)
        p=c+d*size*(0.9+0.4*a)
        o=cyl(tuple(p),0.006+0.008*a,size*0.45,m,seg=10)
        o.rotation_euler=Vector((0,0,1)).rotation_difference(d).to_euler()
# ---------------- props ----------------
def lathe_m(name,prof,m,loc=(0,0,0),rot=(0,0,0),seg=64,ax='Z',a0=0.0,a1=2*math.pi,close=True):
    bm=bmesh.new(); rings=[]; full=abs(a1-a0-2*math.pi)<1e-6; n=seg if full else seg+1
    for (h,r) in prof:
        ring=[]
        for k in range(n):
            a=a0+(a1-a0)*k/seg
            if ax=='Z': p=(r*math.cos(a),r*math.sin(a),h)
            else: p=(h,r*math.cos(a),r*math.sin(a))
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(len(rings)-1):
        for k in range(seg): bm.faces.new((rings[i][k],rings[i][(k+1)%n],rings[i+1][(k+1)%n],rings[i+1][k]))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    for pg in me.polygons: pg.use_smooth=True
    me.materials.append(m); o.location=loc; o.rotation_euler=rot; return o
def desk_props(cx=0,cy=0,skip=()):
    if 'mug' not in skip:
        cer=mat("mug",(0.85,0.82,0.76),0.25,coat=0.6,noise=0.05,nscale=60)
        lathe_m("mug",[(0,0.0),(0,0.34),(0.02,0.36),(0.9,0.38),(0.92,0.34),(0.12,0.31),(0.12,0.0)],cer,loc=(cx-2.6,cy+1.6,0))
        cyl((cx-2.6,cy+1.6,0.8),0.31,0.02,mat("coffee",(0.08,0.035,0.015),0.1,coat=1.0))
        bpy.ops.mesh.primitive_torus_add(location=(cx-2.98,cy+1.6,0.48),major_radius=0.18,minor_radius=0.045,rotation=(math.pi/2,0,0)); t=bpy.context.object; put(t,cer)
    if 'phone' not in skip:
        box("phone",(cx+2.4,cy+1.9,0.04),(0.75,1.5,0.08),mat("ph",(0.03,0.03,0.035),0.25,coat=0.8),0.03,rot=(0,0,0.35))
        box("scr",(cx+2.4,cy+1.9,0.081),(0.68,1.42,0.002),mat("scr",(0.01,0.012,0.02),0.05,coat=1.0),rot=(0,0,0.35))
    if 'pencil' not in skip:
        cyl((cx+1.6,cy-0.9,0.04),0.04,1.6,mat("pen",(0.95,0.7,0.05),0.3,coat=0.8),rot=(0,math.pi/2,0.5),seg=6)
    if 'book' not in skip:
        box("nb",(cx-2.2,cy-1.2,0.06),(1.4,1.9,0.12),mat("nbk",(0.12,0.22,0.42),0.6,noise=0.1,nscale=30),0.02,rot=(0,0,-0.25))
        box("nbp",(cx-2.2,cy-1.2,0.06),(1.36,1.86,0.1),mat("pap",(0.92,0.9,0.84),0.8),rot=(0,0,-0.25))
        box("nbp2",(cx-2.2,cy-1.2,0.121),(1.42,1.92,0.004),mat("nbk2",(0.12,0.22,0.42),0.6),rot=(0,0,-0.25))
    if 'plant' not in skip:
        pot=mat("pot",(0.55,0.25,0.15),0.6,noise=0.15,nscale=40)
        lathe_m("pot",[(0,0.0),(0,0.28),(0.55,0.36),(0.58,0.38),(0.62,0.38),(0.62,0.33),(0.5,0.0)],pot,loc=(cx+3.2,cy+3.2,0))
        lf=mat("leaf",(0.08,0.35,0.08),0.4,coat=0.3)
        rr=random.Random(4)
        for k in range(14):
            a=rr.uniform(0,2*math.pi); el=rr.uniform(0.6,1.2)
            o=sph((cx+3.2+0.25*math.cos(a),cy+3.2+0.25*math.sin(a),0.55+el*0.5),(0.08,0.3,0.03),lf,16); o.rotation_euler=(rr.uniform(-0.6,0.6),rr.uniform(0.3,1.0),a)
def pop_ring(c,r,a,col=(1,0.9,0.5),axis=(0,1,0)):
    m=mat("ring%d"%random.randint(0,99999),col,0.3,emit=col,es=10*a)
    bpy.ops.mesh.primitive_torus_add(location=c,major_radius=r,minor_radius=0.012+0.02*a,major_segments=64,minor_segments=8)
    t=bpy.context.object; put(t,m); t.rotation_euler=Vector((0,0,1)).rotation_difference(Vector(axis)).to_euler(); return t
FIST={'index':(82,98,62),'middle':(86,100,62),'ring':(88,100,60),'pinky':(90,100,55)}
RELAX={'index':(14,22,10),'middle':(16,24,10),'ring':(18,26,12),'pinky':(20,28,14)}
FLAT=(math.radians(90),math.radians(-90),0)
# ---------------- joint cutaway (macro, its own scale) ----------------
def cutaway(sep=0.0,bubble=0.0,flow=0.0,gas=1.0,tilt=-32):
    before=set(bpy.data.objects)
    W.node_tree.nodes["Background"].inputs[1].default_value=0.5
    bone=pm("bone",(0.80,0.70,0.52),0.55,sss=0.25,bumps=(("noise",8,0.35,None),("voro",22,0.2,None),("noise",60,0.2,None)))
    cart=pm("cart",(0.78,0.86,0.94),0.15,sss=0.4,coat=0.8,bumps=(("noise",14,0.05,None),))
    skinO=skin("skinO",(0.56,0.30,0.19)); cutM=pm("cutM",(0.75,0.22,0.22),0.5,sss=0.4,bumps=(("noise",12,0.3,None),))
    fatM=pm("fatM",(0.92,0.70,0.26),0.4,sss=0.5,bumps=(("voro",9,0.4,None),))
    caps=bpy.data.materials.new("caps"); caps.use_nodes=True; nt=caps.node_tree; bp=nt.nodes["Principled BSDF"]
    bp.inputs["Base Color"].default_value=(0.95,0.62,0.6,1); bp.inputs["Roughness"].default_value=0.25; bp.inputs["Alpha"].default_value=0.45; bp.inputs["Coat Weight"].default_value=0.6
    fl=bpy.data.materials.new("fluid"); fl.use_nodes=True; nt=fl.node_tree; bf=nt.nodes["Principled BSDF"]
    bf.inputs["Base Color"].default_value=(1.0,0.86,0.45,1); bf.inputs["Roughness"].default_value=0.05; bf.inputs["Transmission Weight"].default_value=0.85; bf.inputs["IOR"].default_value=1.34
    bf.inputs["Emission Color"].default_value=(1.0,0.75,0.3,1); bf.inputs["Emission Strength"].default_value=0.25
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(flow*3,flow*1.3,0); nt.links.new(tc.outputs["Object"],mp.inputs["Vector"])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=3; nz.inputs["Detail"].default_value=4; nt.links.new(mp.outputs["Vector"],nz.inputs["Vector"])
    bb=nt.nodes.new("ShaderNodeBump"); bb.inputs["Strength"].default_value=0.4; nt.links.new(nz.outputs["Fac"],bb.inputs["Height"]); nt.links.new(bb.outputs["Normal"],bf.inputs["Normal"])
    gasM=mat("gas",(1,1,1),0.1,emit=(0.85,0.95,1.0),es=3.0)
    G=bpy.data.objects.new("grp",None); bpy.context.collection.objects.link(G)
    # metacarpal (left, ends at x=-0.08) and phalanx (right, starts at +0.08 + sep)
    mc=lathe_m("mc",[(-6,0.40),(-3,0.36),(-1.6,0.38),(-0.9,0.50),(-0.5,0.58),(-0.25,0.56),(-0.12,0.44),(-0.08,0.25),(-0.07,0.0)],bone,ax='X')
    ph=lathe_m("ph",[(0.08,0.0),(0.085,0.30),(0.12,0.47),(0.3,0.55),(0.7,0.46),(1.4,0.36),(3,0.33),(6,0.34)],bone,ax='X',loc=(sep,0,0))
    c1=lathe_m("c1",[(-0.36,0.55),(-0.2,0.5),(-0.1,0.40),(-0.055,0.22),(-0.045,0.0)],cart,ax='X')
    c2=lathe_m("c2",[(0.045,0.0),(0.055,0.24),(0.10,0.44),(0.18,0.52)],cart,ax='X',loc=(sep,0,0))
    # joint fluid: lens between the caps, stretched thin as the bones part
    g=0.06+sep*0.5
    lathe_m("fl",[(-0.05,0.0),(-0.05,0.25),(-0.08,0.42),(-0.02,0.62),(sep*0.5,0.66-0.12*min(1,sep*3)),(sep+0.02,0.62),(sep+0.08,0.42),(sep+0.05,0.25),(sep+0.05,0.0)],fl,ax='X')
    # capsule: half shell (cut toward the camera) so the inside shows
    cp=lathe_m("caps",[(-0.85,0.60),(-0.5,0.78),(-0.1,0.84),(sep*0.5,0.86),(sep+0.1,0.84),(sep+0.5,0.78),(sep+0.85,0.60)],caps,ax='X',a0=-math.pi/2,a1=math.pi/2,seg=48)
    caps.surface_render_method='BLENDED' if hasattr(caps,'surface_render_method') else None
    # gas specks dissolved in the fluid
    rr=random.Random(7)
    if gas>0:
        for k in range(46):
            x=rr.uniform(-0.04,sep+0.04); r_=rr.uniform(0.05,0.58); a=rr.uniform(0,2*math.pi)+flow*rr.uniform(-2,2)
            sph((x,r_*math.cos(a),r_*math.sin(a)),(0.012*gas,)*3,gasM,8)
    if bubble>0:
        bub=bpy.data.materials.new("bub"); bub.use_nodes=True; nt=bub.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=0.25
        em=nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=(0.75,0.92,1.0,1); em.inputs[1].default_value=6
        gl=nt.nodes.new("ShaderNodeBsdfGlass"); gl.inputs["IOR"].default_value=1.0; gl.inputs["Roughness"].default_value=0.0
        mx=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lw.outputs["Facing"],mx.inputs[0]); nt.links.new(gl.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2])
        out=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0],out.inputs[0])
        sph((sep*0.5,0,0.0),(max(0.02,sep*0.42*bubble),0.38*bubble+0.02,0.38*bubble+0.02),bub,48)
    # skin + tissue around: lower half-tube (cut open toward camera) with fat and flesh layers
    lathe_m("sk",[(-6,1.22),(-1,1.25),(0,1.32),(sep+1,1.25),(sep+6,1.18)],skinO,ax='X',a0=-math.pi*0.47,a1=math.pi*0.47,seg=48)
    lathe_m("fat",[(-6,1.12),(-1,1.15),(0,1.22),(sep+1,1.15),(sep+6,1.08)],fatM,ax='X',a0=-math.pi*0.47,a1=math.pi*0.47,seg=48)
    lathe_m("flesh",[(-6,1.0),(-1,1.02),(0,1.08),(sep+1,1.02),(sep+6,0.98)],cutM,ax='X',a0=-math.pi*0.47,a1=math.pi*0.47,seg=48)
    # tendon on top, vessel + nerve below (detail)
    ten=pm("ten",(0.92,0.9,0.86),0.3,coat=0.4,bumps=(("wave",40,0.5,'X'),))
    box("ten",(sep*0.5,0.0,0.93),(12+sep,0.38,0.07),ten,0.02)
    cyl((sep*0.5,0.3,-0.85),0.06,12+sep,pm("vein",(0.25,0.15,0.6),0.3,coat=0.5),rot=(0,math.pi/2,0),seg=16)
    cyl((sep*0.5,-0.25,-0.88),0.07,12+sep,pm("art",(0.8,0.08,0.08),0.3,coat=0.5),rot=(0,math.pi/2,0),seg=16)
    cyl((sep*0.5,0.0,-0.78),0.035,12+sep,pm("nrv",(0.95,0.8,0.2),0.35,coat=0.3),rot=(0,math.pi/2,0),seg=12)
    G.rotation_euler=(0,math.radians(tilt),0)
    for o in bpy.data.objects:
        if o not in before and o is not G: o.parent=G
    l=light('AREA',(-2.5,-4,3.5),900,(1,0.9,0.8),size=3); aim(l,(0,0,0))
    l=light('AREA',(3.5,-3,-1),300,(0.7,0.85,1),size=3); aim(l,(0,0,0))
    l=light('AREA',(0,3,2),500,(1,0.8,0.6),size=3); aim(l,(0,0,0))
    l=light('POINT',(sep*0.5,-0.3,0.0),18,(1,0.8,0.4),size=0.1)
def bbox(o):
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); mw=o.matrix_world
    vs=[mw@v.co for v in ev.to_mesh().vertices]; ev.to_mesh_clear()
    lo=Vector((min(v.x for v in vs),min(v.y for v in vs),min(v.z for v in vs))); hi=Vector((max(v.x for v in vs),max(v.y for v in vs),max(v.z for v in vs)))
    return lo,hi

from mathutils import Euler
RFLAT=Euler(FLAT).to_matrix().to_4x4()
def setM(root,loc,R,scale=10.0):
    root.matrix_world=Matrix.Translation(Vector(loc))@R@Matrix.Scale(scale,4); bpy.context.view_layer.update()
def arm_sleeve(arm,me,col,name="slv",k=1.15,L=3.0,back=0.12):
    MW=arm.matrix_world; pb=arm.pose.bones
    w=MW@pb['wrist'].head; mid=MW@pb['middle-finger-phalanx-proximal'].head; d=(w-mid).normalized()
    dg=bpy.context.evaluated_depsgraph_get(); ev=me.evaluated_get(dg); mw=me.matrix_world
    vs=[mw@v.co for v in ev.to_mesh().vertices]; ev.to_mesh_clear()
    near=[v for v in vs if (v-w).dot(d)>-0.12]
    r=max(((v-w)-d*(v-w).dot(d)).length for v in near) if near else 0.35
    rot=Vector((0,-1,0)).rotation_difference(d).to_euler()
    return sleeve(tuple(w-d*back),tuple(rot),col=col,r=r*k,L=L,name=name)
def img_mat(name,path,emit=0.0,rough=0.4):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tx=nt.nodes.new("ShaderNodeTexImage"); tx.image=bpy.data.images.load(path); nt.links.new(tx.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=rough
    if emit>0: nt.links.new(tx.outputs["Color"],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=emit
    return m
def plane_img(name,c,w,h,m,rot=(0,0,0)):
    bm=bmesh.new(); vs=[bm.verts.new((x*w/2,0,z*h/2)) for x,z in ((-1,-1),(1,-1),(1,1),(-1,1))]; f=bm.faces.new(vs)
    me_=bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    uv=me_.uv_layers.new(); 
    for i,l in enumerate(me_.loops): uv.data[i].uv=[(0,0),(1,0),(1,1),(0,1)][l.vertex_index]
    o=bpy.data.objects.new(name,me_); bpy.context.collection.objects.link(o); me_.materials.append(m); o.location=c; o.rotation_euler=rot; return o
def check3d(c,size,a,rot=(0,0,0)):
    if a<=0: return None
    cu=bpy.data.curves.new("chk",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); pts=[(-0.5,0,0.05),(-0.15,0,-0.35),(0.55,0,0.45)]
    sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    cu.bevel_depth=0.09; cu.bevel_resolution=4; cu.use_fill_caps=True
    o=bpy.data.objects.new("chk",cu); bpy.context.collection.objects.link(o)
    g=mat("chkm%d"%random.randint(0,99999),(0.15,0.85,0.3),0.25,coat=0.6,emit=(0.2,1.0,0.35),es=1.5)
    o.data.materials.append(g); k=size*(1+0.25*math.sin(min(1,a)*math.pi)); o.scale=(k,k,k); o.location=c; o.rotation_euler=rot
    return o
def wiggle(base,amt):
    return {k:(v[0]*amt,v[1]*amt,v[2]*amt) for k,v in base.items()}
MOMSK=skin("momsk",(0.64,0.38,0.27)); RED=mat("rednail",(0.55,0.015,0.03),0.12,coat=1.0)
OLDSK=skin("oldsk",(0.58,0.34,0.24),old=1.0)
# ---------------- scenes ----------------
random.seed(5)
backdrop()
U=T
if SCN in (1,11):     # hook: a fist on the desk squeezes; the knuckles crack (burst at the middle knuckle)
    desk(); lights(); desk_props(skip=('book',))
    sq=eo((U-0.1)/0.25)
    f={k:(v[0]*(0.88+0.12*sq),v[1]*(0.9+0.1*sq),v[2]) for k,v in FIST.items()}
    root,arm,me=hand("h",'right',(0.0,0.1,0.42),rot=FLAT,curl=f,thumb=(35,30,25))
    lo,hi=bbox(me); root.location.z+=-lo.z+0.005; bpy.context.view_layer.update(); lo,hi=bbox(me); print("FISTBB",tuple(lo),tuple(hi))
    dg=bpy.context.evaluated_depsgraph_get(); ev=me.evaluated_get(dg); mw=me.matrix_world
    wv=[mw@v.co for v in ev.to_mesh().vertices]; ev.to_mesh_clear(); wv=[v for v in wv if v.y<lo.y+0.12]
    wc=sum(wv,Vector())/len(wv); wr_=max(((v-wc).x**2+(v-wc).z**2)**0.5 for v in wv)
    sleeve((wc.x,wc.y+0.18,wc.z),(0,0,0),col=(0.10,0.13,0.20),r=wr_*1.12)
    pk=max(0,1-abs(U-0.38)/0.12)
    push=eo(U); cp=lerp((2.6,3.0,1.9),(2.1,2.5,1.6),push)
    if pk>0: pop_burst((0.15,0.5,1.0),0.12+0.08*pk,pk,cam=cp)
    camera(cp,(0.0,0.0,0.5),lens=42,fstop=6.0)
elif SCN in (2,3,4,5):
    if SCN==2:   # overview of the cut-open joint
        cutaway(flow=U*0.6)
        a=math.radians(-25+30*eo(U)); camera((5.2*math.sin(a),-5.2*math.cos(a),1.2),(0,0,0),lens=34,fstop=8)
    elif SCN==3: # close on the fluid with gas specks
        cutaway(flow=U*1.2,gas=1.4)
        camera(lerp((0.8,-2.2,0.9),(0.4,-1.7,0.6),eo(U)),(0,0,0.1),lens=40,fstop=3.5)
    elif SCN==4: # the bones pull apart, the fluid thins
        sep=0.45*eo((U-0.1)/0.7)
        cutaway(sep=sep,flow=U,gas=1.0)
        camera((sep*0.5+0.2,-3.4,0.35),(sep*0.5,0,0),lens=38,fstop=5)
    else:        # the bubble snaps open
        sep=0.45; b=eo((U-0.15)/0.12)
        cutaway(sep=sep,bubble=b,flow=U,gas=1.0-0.7*b)
        if b>0.05:
            for k in range(2):
                rr=0.2+0.9*eo((U-0.15-0.05*k)/0.5); aa=max(0,1-(U-0.15-0.05*k)/0.5)
                if aa>0: pop_ring((sep*0.5,0,0),rr,aa,axis=(1,0,0))
        camera(lerp((sep*0.5+0.9,-2.0,0.6),(sep*0.5+0.5,-1.6,0.35),eo(U)),(sep*0.5,0,0),lens=42,fstop=4)
elif SCN==6:   # mom's finger wags "no-no" (why does everyone say it's harmful?)
    W.node_tree.nodes["Background"].inputs[1].default_value=0.35
    desk(); lights(1.0,0,1.5)
    root,arm,me=hand("mom",'right',(0,0,0),curl=dict(FIST,index=(0,4,2)),thumb=(55,45,30),sk=MOMSK,nailm=RED)
    wag=math.radians(20)*math.sin(U*2*math.pi*2.6)
    setM(root,(0,1.0,0.9+0.25*eo(U*3)),Matrix.Rotation(wag,4,'Y')@Matrix.Rotation(math.radians(90),4,'X')@RFLAT)
    arm_sleeve(arm,me,(0.22,0.02,0.05),name="momslv",L=4)
    for n_ in [o for o in bpy.data.objects if o.parent is root and o.name.startswith('nail')]: n_.scale=n_.scale*1.5
    cp=lerp((-0.7,-2.7,2.5),(0.4,-2.4,2.3),eo(U)); camera(cp,(0,1.0,2.15),lens=40,fstop=5.0)
elif SCN in (7,71):   # the doctor: left hand cracks over and over, years fly off the calendar; the right hand stays still
    desk(); lights(1.1); desk_props(skip=('book','plant','phone','pencil'),cx=0,cy=1.5)
    beat=(U*7.0)%1.0; fl=eo(beat/0.35) if beat<0.35 else 1-eo((beat-0.35)/0.4)
    rl,al,ml=hand("dl",'left',(0,0,0),curl=wiggle(FIST,0.15+0.75*fl),thumb=(20*fl,20*fl,10),sk=OLDSK)
    setM(rl,(-1.35,-0.6,0.42),Matrix.Rotation(math.pi,4,'Y')@RFLAT)
    lo,hi=bbox(ml); rl.location.z+=-lo.z+0.004; bpy.context.view_layer.update()
    rr_,ar,mr=hand("dr",'right',(0,0,0),curl=RELAX,thumb=(10,8,5),sk=OLDSK)
    setM(rr_,(1.35,-0.6,0.42),RFLAT); lo,hi=bbox(mr); rr_.location.z+=-lo.z+0.004; bpy.context.view_layer.update()
    arm_sleeve(al,ml,(0.9,0.9,0.88),name="coatL",L=5); arm_sleeve(ar,mr,(0.9,0.9,0.88),name="coatR",L=5)
    pk=max(0,1-abs(beat-0.33)/0.1)
    # desk calendar with years flying off
    cal=mat("calp",(0.93,0.92,0.88),0.7); red=mat("calr",(0.7,0.05,0.05),0.4)
    box("calb",(0,2.6,0.35),(1.5,0.5,0.7),mat("calbase",(0.15,0.15,0.17),0.4,coat=0.5),0.05,rot=(math.radians(-15),0,0))
    yr=1950+int(U*60)
    for k in range(4):
        ph=(U*7.0+k*0.25)%1.0
        if k==0: ph=0.0
        p=Vector((0,2.5,1.05)); 
        if ph>0: p=p+Vector((ph*1.6*(1 if k%2 else -1),-ph*0.6,ph*2.2-ph*ph*1.0))
        rot=(math.radians(-15)+ph*2.5,ph*1.5*(1 if k%2 else -1),ph*0.8)
        pg=box("pg%d"%k,tuple(p),(1.3,0.02,0.9),cal,0.01,rot=rot)
        tb=box("pr%d"%k,(0,0.0,0.36),(1.3,0.03,0.18),red,0.005); tb.parent=pg
        t=bpy.data.curves.new("y%d"%k,'FONT'); t.body=str(yr-(0 if k==0 else int(ph*3)+1)); t.align_x='CENTER'; t.align_y='CENTER'; t.size=0.42; t.extrude=0.004
        to=bpy.data.objects.new("yt%d"%k,t); bpy.context.collection.objects.link(to); to.data.materials.append(mat("ink%d"%k,(0.08,0.08,0.1),0.5))
        to.parent=pg; to.location=(0,-0.02,-0.08); to.rotation_euler=(math.pi/2,0,0)
    MW=al.matrix_world
    if pk>0: pop_burst(tuple(MW@al.pose.bones['middle-finger-phalanx-proximal'].head+Vector((0,0,0.25))),0.1+0.06*pk,pk,cam=(-1.35,-4.5,2.4))
    x=lerp((-1.5,),(1.5,),eo((U-0.35)/0.5))[0]
    camera((x*0.7,-4.4,4.4),(x*0.6,0.7,0.2),lens=34,fstop=7)
elif SCN==8:   # "...to check if his mom was right": mom's wagging finger comes in over the doctor's hands
    desk(); lights(1.1); desk_props(skip=('book','plant','phone','pencil'),cx=0,cy=1.5)
    for nm,sd,x,R in (("dl",'left',-1.1,Matrix.Rotation(math.pi,4,'Y')@RFLAT),("dr",'right',1.1,RFLAT)):
        r_,a_,m_=hand(nm,sd,(0,0,0),curl=RELAX,thumb=(10,8,5),sk=OLDSK)
        setM(r_,(x,-0.6,0.42),R); lo,hi=bbox(m_); r_.location.z+=-lo.z+0.004; bpy.context.view_layer.update()
        arm_sleeve(a_,m_,(0.9,0.9,0.88),name="coat"+nm,L=5)
    ent=eo(U/0.3); wag=math.radians(20)*math.sin(U*2*math.pi*2.4)
    root,arm,me=hand("mom",'right',(0,0,0),curl=dict(FIST,index=(0,4,2)),thumb=(55,45,30),sk=MOMSK,nailm=RED)
    for n_ in [o for o in bpy.data.objects if o.parent is root and o.name.startswith('nail')]: n_.scale=n_.scale*1.5
    setM(root,(lerp((3.6,),(1.3,),ent)[0],2.6,1.5),Matrix.Rotation(math.radians(-25),4,'Y')@Matrix.Rotation(wag,4,'Y')@Matrix.Rotation(math.radians(90),4,'X')@RFLAT)
    arm_sleeve(arm,me,(0.22,0.02,0.05),name="momslv",L=5)
    cp=lerp((-0.6,-4.4,4.0),(0.2,-3.8,3.6),eo(U)); camera(cp,(0.2,0.6,1.1),lens=34,fstop=7)
elif SCN in (9,10):   # X-rays on a lightbox: both hands fine (9); then many people's X-rays all get checks (10)
    W.node_tree.nodes["Background"].inputs[1].default_value=0.3
    desk(); lights(0.8)
    lb=mat("lbox",(0.2,0.2,0.22),0.35,coat=0.5)
    if SCN==9:
        box("lb",(0,1.2,1.5),(4.4,0.3,3.0),lb,0.06); box("lbs",(0,1.35,0.2),(1.2,0.6,0.4),lb,0.05)
        plane_img("xl",(-1.05,1.04,1.5),1.9,2.4,img_mat("xlm",os.path.join(D,'assets','xray_L.png'),2.2,0.2))
        plane_img("xr",(1.05,1.04,1.5),1.9,2.4,img_mat("xrm",os.path.join(D,'assets','xray_R.png'),2.2,0.2))
        for i,(x,t0) in enumerate(((-1.05,0.3),(1.05,0.5))):
            a=eo((U-t0)/0.15); check3d((x+0.55,0.9,0.75),0.55*a,a)
        cp=lerp((-1.0,-6.4,1.7),(0.3,-5.6,1.6),eo(U)); camera(cp,(0,1.0,1.45),lens=36,fstop=8)
    else:
        n=0
        for row in range(4):
            for col in range(6):
                x=(col-2.5)*1.7; z=0.9+row*2.2; y=1.5+abs(col-2.5)*0.25
                plane_img("xg%d"%n,(x,y,z),1.5,1.9,img_mat("xgm%d"%n,os.path.join(D,'assets','xray_%02d.png'%(n%12)),1.8,0.2),rot=(0,0,-(col-2.5)*0.08))
                t0=0.15+0.03*n; a=eo((U-t0)/0.12); check3d((x+0.45,y-0.15,z-0.55),0.42*a,a)
                n+=1
        cp=lerp((0,-3.2,3.6),(0,-9.5,4.4),eo(U)); camera(cp,(0,1.5,4.0),lens=32,fstop=9)
elif SCN==12:  # rule moment: a relaxed hand stretches its fingers, calm (rule card is drawn in compose)
    desk(); lights(); desk_props(skip=('book',))
    o_=0.5+0.5*math.sin(U*2*math.pi*1.5)
    root,arm,me=hand("h",'right',(0,0,0),curl=wiggle(RELAX,0.3+1.6*o_),thumb=(5,5,5),spread=6*(1-o_))
    setM(root,(0,0.2,0.42),RFLAT); lo,hi=bbox(me); root.location.z+=-lo.z+0.004; bpy.context.view_layer.update()
    arm_sleeve(arm,me,(0.10,0.13,0.20),L=4)
    cp=lerp((2.8,1.6,1.9),(2.2,2.3,1.6),eo(U)); camera(cp,(0,0.5,0.35),lens=40,fstop=6)
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 35,fstop=8)
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.05
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
