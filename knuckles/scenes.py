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
    nzb=nt.nodes.new("ShaderNodeTexNoise"); nzb.inputs["Scale"].default_value=0.04; nzb.inputs["Detail"].default_value=8; nt.links.new(tc.outputs["Object"],nzb.inputs["Vector"])
    mb=nt.nodes.new("ShaderNodeMix"); mb.data_type='RGBA'; mb.blend_type='MULTIPLY'; mb.inputs["Factor"].default_value=1.0
    rb=nt.nodes.new("ShaderNodeMapRange"); rb.inputs["To Min"].default_value=0.82; rb.inputs["To Max"].default_value=1.12; nt.links.new(nzb.outputs["Fac"],rb.inputs["Value"])
    cm=nt.nodes.new("ShaderNodeCombineXYZ"); [nt.links.new(rb.outputs["Result"],cm.inputs[k]) for k in range(3)]
    nt.links.new(cr.outputs["Color"],mb.inputs["A"]); nt.links.new(cm.outputs[0],mb.inputs["B"])
    em=nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value=0.75; nt.links.new(mb.outputs[2],em.inputs[0])
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0],o.inputs[0]); d.data.materials.append(m)
    d.visible_diffuse=False; d.visible_transmission=False; d.visible_shadow=False; d.visible_glossy=False
def desk(w=40,dd=24):
    tints=[(0.80,0.42,0.19),(0.70,0.36,0.16),(0.88,0.47,0.22),(0.64,0.32,0.14),(0.76,0.40,0.18)]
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


import json as _json
_JJ=_json.load(open(os.path.join(D,'assets','joints.json')))
_FAX=(Vector(_JJ['right']['middle-finger-tip'])-Vector(_JJ['right']['wrist'])).normalized()   # finger axis in mesh space (rest pose)
def _n(nt,t,**kw):
    n=nt.nodes.new(t)
    for k,v in kw.items(): n.inputs[k].default_value=v
    return n
def skin(name,col=(0.62,0.36,0.25),old=0.0,nail=False):
    """Real skin: tone mottling, redder joints and creases (vertex attribute 'jnt'), knuckle wrinkles across the finger axis,
    cell pattern, pores, fine lines. Mesh space: the hand mesh is ~0.2 units long before the x10 root scale."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value=0.48-0.06*old
    b.inputs["Subsurface Weight"].default_value=0.3; b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2); b.inputs["Subsurface Scale"].default_value=0.025
    b.inputs["Coat Weight"].default_value=0.05; b.inputs["Coat Roughness"].default_value=0.35
    L=nt.links.new; tc=nt.nodes.new("ShaderNodeTexCoord"); oc=tc.outputs["Object"]
    # colour: two-scale mottling + joint redness + creases darker
    n1=_n(nt,"ShaderNodeTexNoise",Scale=18.0,Detail=6.0); L(oc,n1.inputs["Vector"])
    n2=_n(nt,"ShaderNodeTexNoise",Scale=160.0,Detail=4.0); L(oc,n2.inputs["Vector"])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.inputs["A"].default_value=(*col,1); mx.inputs["B"].default_value=(col[0]*1.05,col[1]*0.78,col[2]*0.74,1)
    L(n1.outputs["Fac"],mx.inputs["Factor"])
    mx2=nt.nodes.new("ShaderNodeMix"); mx2.data_type='RGBA'; mx2.blend_type='MULTIPLY'; mx2.inputs["Factor"].default_value=0.18
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.85,0.85,0.85,1); cr.color_ramp.elements[1].color=(1.05,1.0,0.98,1); L(n2.outputs["Fac"],cr.inputs[0])
    L(mx.outputs[2],mx2.inputs["A"]); L(cr.outputs["Color"],mx2.inputs["B"]); cout=mx2.outputs[2]
    at=nt.nodes.new("ShaderNodeAttribute"); at.attribute_name="jnt"
    jr=nt.nodes.new("ShaderNodeMix"); jr.data_type='RGBA'; jr.inputs["B"].default_value=(col[0]*1.02,col[1]*0.62,col[2]*0.6,1)
    jf=_n(nt,"ShaderNodeMath"); jf.operation='MULTIPLY'; jf.inputs[1].default_value=0.45; L(at.outputs["Fac"],jf.inputs[0]); L(jf.outputs[0],jr.inputs["Factor"])
    L(cout,jr.inputs["A"]); cout=jr.outputs[2]
    a2=nt.nodes.new("ShaderNodeAttribute"); a2.attribute_name="sw"
    swm=nt.nodes.new("ShaderNodeMix"); swm.data_type='RGBA'; swm.inputs["B"].default_value=(min(1,col[0]*1.1),col[1]*0.3,col[2]*0.28,1)
    sf_=nt.nodes.new("ShaderNodeMath"); sf_.operation="MULTIPLY"; sf_.use_clamp=True; sf_.inputs[1].default_value=2.4; L(a2.outputs["Fac"],sf_.inputs[0]); L(sf_.outputs[0],swm.inputs["Factor"]); L(cout,swm.inputs["A"]); cout=swm.outputs[2]
    if old>0:   # age spots
        vo=_n(nt,"ShaderNodeTexVoronoi",Scale=45.0); L(oc,vo.inputs["Vector"])
        sp=nt.nodes.new("ShaderNodeMapRange"); sp.inputs["From Min"].default_value=0.0; sp.inputs["From Max"].default_value=0.14; sp.inputs["To Min"].default_value=old*0.6; sp.inputs["To Max"].default_value=0.0; sp.clamp=True
        L(vo.outputs["Distance"],sp.inputs["Value"])
        m2=nt.nodes.new("ShaderNodeMix"); m2.data_type='RGBA'; m2.inputs["B"].default_value=(col[0]*0.6,col[1]*0.45,col[2]*0.35,1)
        L(sp.outputs["Result"],m2.inputs["Factor"]); L(cout,m2.inputs["A"]); cout=m2.outputs[2]
    L(cout,b.inputs["Base Color"])
    # height: knuckle wrinkles (sine across the finger axis, masked to the joints), cell edges, pores, fine lines
    dp=nt.nodes.new("ShaderNodeVectorMath"); dp.operation='DOT_PRODUCT'; dp.inputs[1].default_value=tuple(_FAX); L(oc,dp.inputs[0])
    wn=_n(nt,"ShaderNodeTexNoise",Scale=90.0,Detail=3.0); L(oc,wn.inputs["Vector"])
    ad=_n(nt,"ShaderNodeMath"); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=0.004; L(wn.outputs["Fac"],ad.inputs[0]); L(dp.outputs["Value"],ad.inputs[2])
    sn=_n(nt,"ShaderNodeMath"); sn.operation='MULTIPLY'; sn.inputs[1].default_value=2200.0; L(ad.outputs[0],sn.inputs[0])
    si=_n(nt,"ShaderNodeMath"); si.operation='SINE'; L(sn.outputs[0],si.inputs[0])
    ac=nt.nodes.new("ShaderNodeAttribute"); ac.attribute_name="crs"
    wk=_n(nt,"ShaderNodeMath"); wk.operation='MULTIPLY'; L(si.outputs[0],wk.inputs[0]); L(ac.outputs["Fac"],wk.inputs[1])
    vo=nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature='DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value=1100; L(oc,vo.inputs["Vector"])
    po=_n(nt,"ShaderNodeTexNoise",Scale=4200.0,Detail=2.0); L(oc,po.inputs["Vector"])
    fl=nt.nodes.new("ShaderNodeTexWave"); fl.wave_type='BANDS'; fl.bands_direction='Y'; fl.inputs["Scale"].default_value=180; fl.inputs["Distortion"].default_value=8; fl.inputs["Detail"].default_value=3; L(oc,fl.inputs["Vector"])
    h1=_n(nt,"ShaderNodeMath"); h1.operation='MULTIPLY_ADD'; h1.inputs[1].default_value=0.35; L(vo.outputs["Distance"],h1.inputs[0]); L(po.outputs["Fac"],h1.inputs[2])
    h2=_n(nt,"ShaderNodeMath"); h2.operation='MULTIPLY_ADD'; h2.inputs[1].default_value=0.12+0.3*old; L(fl.outputs["Fac"],h2.inputs[0]); L(h1.outputs[0],h2.inputs[2])
    h3=_n(nt,"ShaderNodeMath"); h3.operation='MULTIPLY_ADD'; h3.inputs[1].default_value=2.2+1.2*old; L(wk.outputs[0],h3.inputs[0]); L(h2.outputs[0],h3.inputs[2])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.32+0.2*old; bp.inputs["Distance"].default_value=0.008; L(h3.outputs[0],bp.inputs["Height"]); L(bp.outputs["Normal"],b.inputs["Normal"])
    # pore roughness variation
    rr=nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.38; rr.inputs["To Max"].default_value=0.6; L(po.outputs["Fac"],rr.inputs["Value"]); L(rr.outputs["Result"],b.inputs["Roughness"])
    return m
def nail_mat(name,bed=(0.72,0.40,0.36)):
    """Nail: pale lunula at the back, pink bed, white free edge at the tip, fine lengthwise ridges. Nail object local y runs back(-1) to tip(+1)."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; L=nt.links.new
    b.inputs["Roughness"].default_value=0.22; b.inputs["Coat Weight"].default_value=0.7; b.inputs["Coat Roughness"].default_value=0.08
    b.inputs["Subsurface Weight"].default_value=0.2; b.inputs["Subsurface Radius"].default_value=(1.0,0.5,0.4); b.inputs["Subsurface Scale"].default_value=0.01
    tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"],sp.inputs[0])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=0; mr.inputs["From Max"].default_value=1; L(sp.outputs["Y"],mr.inputs["Value"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); e=cr.color_ramp.elements
    e[0].position=0.12; e[0].color=(0.96,0.88,0.85,1); e[1].position=0.3; e[1].color=(*bed,1)
    e3=e.new(0.8); e3.color=(bed[0]*1.03,bed[1]*1.05,bed[2]*1.05,1); e4=e.new(0.88); e4.color=(0.96,0.94,0.9,1)
    L(mr.outputs["Result"],cr.inputs[0]); L(cr.outputs["Color"],b.inputs["Base Color"])
    rg=nt.nodes.new("ShaderNodeTexWave"); rg.wave_type='BANDS'; rg.bands_direction='X'; rg.inputs["Scale"].default_value=9; rg.inputs["Distortion"].default_value=2; L(tc.outputs["Object"],rg.inputs["Vector"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.25; bp.inputs["Distance"].default_value=0.002; L(rg.outputs["Fac"],bp.inputs["Height"]); L(bp.outputs["Normal"],b.inputs["Normal"])
    return m
SKIN=skin("skin",(0.56,0.30,0.19))
NAIL=nail_mat("nail")
# ---------------- hand: rigged generic hand (WebXR input profiles, MIT, assets/LICENSE-webxr-input-profiles.md) ----------------
FN=("index","middle","ring","pinky")
_SWN=[0]
def hand(name,side='right',loc=(0,0,0),rot=(0,0,0),scale=10.0,curl=None,thumb=(0,0,0),spread=0.0,sk=None,nailm=None,axis='X',sub=2,hair=0,hair_mel=0.55,swell=0.0,swell_joint='index-finger-phalanx-intermediate'):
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
    # vertex attribute 'jnt': 1 at the finger joints, 0 away from them (redder skin and wrinkles there); vertex group 'dors' for hair
    J=[H(f+"-finger-phalanx-"+p) for f in FN for p in ("proximal","intermediate","distal")]+[H("thumb-phalanx-proximal"),H("thumb-phalanx-distal")]
    md_=me.data; ac_=md_.attributes.new("crs",'FLOAT','POINT'); at_=md_.attributes.new("jnt",'FLOAT','POINT'); vg=me.vertex_groups.new(name="dors"); as_=md_.attributes.new("sw",'FLOAT','POINT'); SJ=H(swell_joint)
    for v in md_.vertices:
        d_=min((v.co-j).length for j in J); at_.data[v.index].value=max(0.0,1-d_/0.014)**1.3
        if swell>0:
            ws=max(0.0,1-(v.co-SJ).length/0.02)**1.5; as_.data[v.index].value=max(0.0,1-(v.co-SJ).length/0.03)*swell; v.co=v.co+v.normal*ws*0.016*swell
            if ws>0: _SWN[0]+=1
        w_=max(0.0,(-v.normal).dot(pn)) if side=='right' else max(0.0,v.normal.dot(-pn))
        dw_=min(1,max(0,(w_-0.25)*3)); push=0.0; cr_=0.0
        for f_ in FN:
            mcp=H(f_+"-finger-phalanx-proximal")
            for jn,rad,amt in ((f_+"-finger-phalanx-proximal",0.015,0.0032),(f_+"-finger-phalanx-intermediate",0.009,0.0005)):
                dd=(v.co-H(jn)).length
                if dd<rad: push=max(push,amt*(0.5+0.5*math.cos(math.pi*dd/rad)))
            for jn in (f_+"-finger-phalanx-intermediate",f_+"-finger-phalanx-distal"):
                dd=(v.co-H(jn)).length; cr_=max(cr_,max(0.0,1-dd/0.008))
            a0=H("wrist")+(mcp-H("wrist"))*0.2; seg=mcp-a0; t_=max(0,min(1,(v.co-a0).dot(seg)/seg.length_squared)); dd=(v.co-(a0+seg*t_)).length
            if dd<0.005: push=max(push,0.0017*(1-dd/0.005)**2*(0.4+0.6*t_))
        v.co=v.co+v.normal*push*dw_; ac_.data[v.index].value=cr_*dw_
        if w_>0.2: vg.add([v.index],min(1,(w_-0.2)*2),'REPLACE')
    if hair:
        ps=me.modifiers.new("hair",'PARTICLE_SYSTEM'); st_=ps.particle_system.settings; ps.particle_system.vertex_group_density="dors"
        st_.type='HAIR'; st_.count=hair; st_.hair_length=0.0035; st_.emit_from='FACE'; st_.use_emit_random=True; st_.render_type='PATH'
        st_.root_radius=1.0; st_.tip_radius=0.2; st_.radius_scale=0.00005; st_.use_advanced_hair=True; st_.normal_factor=0.4; st_.factor_random=0.6
        hm=bpy.data.materials.new("hairm"); hm.use_nodes=True; hn_=hm.node_tree
        for n in list(hn_.nodes): hn_.nodes.remove(n)
        hb=hn_.nodes.new("ShaderNodeBsdfHairPrincipled"); hb.parametrization="MELANIN"; [i for i in hb.inputs if i.name=="Melanin"][0].default_value=hair_mel; hb.inputs["Roughness"].default_value=0.3
        ho=hn_.nodes.new("ShaderNodeOutputMaterial"); hn_.links.new(hb.outputs[0],ho.inputs[0])
        md_.materials.append(hm); st_.material=len(md_.materials)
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
        hit,hp,hn,_,hob,_=bpy.context.scene.ray_cast(dg,P+dors*0.3*scale/10,-dors,distance=0.45*scale/10)
        if not hit or hob is not me: continue
        r=(b_-a_).length*0.42*k
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=12,radius=1.0)
        for v in bm.verts:
            if v.co.z<0: v.co.z*=0.1
        nme=bpy.data.meshes.new("nail"); bm.to_mesh(nme); bm.free(); n=bpy.data.objects.new("nail",nme); bpy.context.collection.objects.link(n)
        for pg in nme.polygons: pg.use_smooth=True
        nme.materials.append(nailm)
        side=d.cross(hn).normalized(); fw=hn.cross(side).normalized()
        M=Matrix((side,fw,hn)).transposed().to_4x4()
        n.matrix_world=Matrix.Translation(hp-hn*r*0.1+d*r*0.15)@M@Matrix.Diagonal((r*0.64,r*0.95,r*0.14,1))
        mw=n.matrix_world.copy(); n.parent=root; n.matrix_world=mw
        cu=sph((0,0,0),(1,1,1),sk,16); cu.name="cuticle"
        cu.matrix_world=Matrix.Translation(hp-d*r*0.78-hn*r*0.03)@M@Matrix.Diagonal((r*0.7,r*0.16,r*0.1,1))
        mw=cu.matrix_world.copy(); cu.parent=root; cu.matrix_world=mw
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
def lathe_m(name,prof,m,loc=(0,0,0),rot=(0,0,0),seg=64,ax='Z',a0=0.0,a1=2*math.pi,close=True,cap=False):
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
    if cap and not full:
        for k in (0,seg):
            try: bm.faces.new([rg[k] for rg in rings])
            except Exception: pass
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
    m=mat("ring%d"%random.randint(0,99999),col,0.3,emit=col,es=3.5*a)
    bpy.ops.mesh.primitive_torus_add(location=c,major_radius=r,minor_radius=0.012+0.02*a,major_segments=64,minor_segments=8)
    t=bpy.context.object; put(t,m); t.rotation_euler=Vector((0,0,1)).rotation_difference(Vector(axis)).to_euler(); return t
FIST={'index':(82,98,62),'middle':(86,100,62),'ring':(88,100,60),'pinky':(90,100,55)}
RELAX={'index':(14,22,10),'middle':(16,24,10),'ring':(18,26,12),'pinky':(20,28,14)}
FLAT=(math.radians(90),math.radians(-90),0)
# ---------------- joint cutaway (macro, its own scale) ----------------
def cutaway(sep=0.0,bubble=0.0,flow=0.0,gas=1.0,tilt=-32):
    before=set(bpy.data.objects)
    W.node_tree.nodes["Background"].inputs[1].default_value=0.5
    bone=pm("bone",(0.78,0.66,0.48),0.62,sss=0.2,bumps=(("noise",5,0.35,None),("voro",38,0.25,None),("noise",140,0.3,None),("voro",260,0.22,None)))
    cart=pm("cart",(0.74,0.82,0.86),0.38,sss=0.45,coat=0.25,bumps=(("noise",30,0.12,None),("noise",200,0.08,None)))
    skinO=skin("skinO",(0.56,0.30,0.19)); cutM=pm("cutM",(0.62,0.12,0.12),0.42,sss=0.35,bumps=(("wave",60,0.6,'X'),("noise",40,0.35,None),("noise",220,0.2,None)))
    fatM=pm("fatM",(0.90,0.66,0.22),0.35,sss=0.5,coat=0.3,bumps=(("voro",16,0.8,None),("noise",90,0.2,None)))
    caps=bpy.data.materials.new("caps"); caps.use_nodes=True; nt=caps.node_tree; bp=nt.nodes["Principled BSDF"]
    bp.inputs["Base Color"].default_value=(0.95,0.62,0.6,1); bp.inputs["Roughness"].default_value=0.25; bp.inputs["Alpha"].default_value=0.45; bp.inputs["Coat Weight"].default_value=0.6
    fl=bpy.data.materials.new("fluid"); fl.use_nodes=True; nt=fl.node_tree; bf=nt.nodes["Principled BSDF"]
    bf.inputs["Base Color"].default_value=(0.88,0.58,0.18,1); bf.inputs["Roughness"].default_value=0.2; bf.inputs["Transmission Weight"].default_value=0.25; bf.inputs["IOR"].default_value=1.34
    bf.inputs["Emission Color"].default_value=(1.0,0.75,0.3,1); bf.inputs["Emission Strength"].default_value=0.04
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(flow*3,flow*1.3,0); nt.links.new(tc.outputs["Object"],mp.inputs["Vector"])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=3; nz.inputs["Detail"].default_value=4; nt.links.new(mp.outputs["Vector"],nz.inputs["Vector"])
    bb=nt.nodes.new("ShaderNodeBump"); bb.inputs["Strength"].default_value=0.4; nt.links.new(nz.outputs["Fac"],bb.inputs["Height"]); nt.links.new(bb.outputs["Normal"],bf.inputs["Normal"])
    gasM=mat("gas",(1,1,1),0.1,emit=(0.85,0.95,1.0),es=3.0)
    tis=bpy.data.materials.new("tissueBG"); tis.use_nodes=True; tn=tis.node_tree
    for n_ in list(tn.nodes): tn.nodes.remove(n_)
    tcb=tn.nodes.new("ShaderNodeTexCoord"); nzt=tn.nodes.new("ShaderNodeTexNoise"); nzt.inputs["Scale"].default_value=0.6; nzt.inputs["Detail"].default_value=8; tn.links.new(tcb.outputs["Object"],nzt.inputs["Vector"])
    crt=tn.nodes.new("ShaderNodeValToRGB"); crt.color_ramp.elements[0].color=(0.16,0.025,0.03,1); crt.color_ramp.elements[1].color=(0.42,0.09,0.08,1); tn.links.new(nzt.outputs["Fac"],crt.inputs[0])
    emt=tn.nodes.new("ShaderNodeEmission"); emt.inputs[1].default_value=0.7; tn.links.new(crt.outputs["Color"],emt.inputs[0]); ot=tn.nodes.new("ShaderNodeOutputMaterial"); tn.links.new(emt.outputs[0],ot.inputs[0])
    bgs=sph((0,0,0),(16,16,16),tis,48); bgs.visible_diffuse=False; bgs.visible_glossy=False; bgs.visible_shadow=False; bgs.visible_transmission=False
    G=bpy.data.objects.new("grp",None); bpy.context.collection.objects.link(G)
    # metacarpal (left, ends at x=-0.08) and phalanx (right, starts at +0.08 + sep)
    mc=lathe_m("mc",[(-6,0.40),(-3,0.36),(-1.6,0.38),(-0.9,0.50),(-0.5,0.58),(-0.25,0.56),(-0.12,0.44),(-0.08,0.25),(-0.07,0.0)],bone,ax='X')
    ph=lathe_m("ph",[(0.08,0.0),(0.085,0.30),(0.12,0.47),(0.3,0.55),(0.7,0.46),(1.4,0.36),(3,0.33),(6,0.34)],bone,ax='X',loc=(sep,0,0))
    c1=lathe_m("c1",[(-0.36,0.55),(-0.2,0.5),(-0.1,0.40),(-0.055,0.22),(-0.045,0.0)],cart,ax='X')
    c2=lathe_m("c2",[(0.045,0.0),(0.055,0.24),(0.10,0.44),(0.18,0.52)],cart,ax='X',loc=(sep,0,0))
    # joint fluid: lens between the caps, stretched thin as the bones part
    g=0.06+sep*0.5
    lathe_m("fl",[(-0.05,0.0),(-0.05,0.25),(-0.07,0.40),(-0.02,0.50),(sep*0.5,0.53-0.08*min(1,sep*3)),(sep+0.02,0.50),(sep+0.07,0.40),(sep+0.05,0.25),(sep+0.05,0.0)],fl,ax='X',a0=-math.pi/2,a1=math.pi/2,seg=48,cap=True)
    # capsule: half shell (cut toward the camera) so the inside shows
    cp=lathe_m("caps",[(-0.85,0.60),(-0.5,0.78),(-0.1,0.84),(sep*0.5,0.86),(sep+0.1,0.84),(sep+0.5,0.78),(sep+0.85,0.60)],caps,ax='X',a0=-math.pi/2,a1=math.pi/2,seg=48)
    caps.surface_render_method='BLENDED' if hasattr(caps,'surface_render_method') else None
    # gas specks dissolved in the fluid
    rr=random.Random(7)
    if gas>0:
        for k in range(46):
            x=rr.uniform(-0.03,sep+0.03); r_=rr.uniform(0.04,0.46); a=rr.uniform(-1.45,1.45)+flow*rr.uniform(-0.5,0.5)
            sph((x,max(0.01,r_*math.cos(a)*0.15),r_*math.sin(a)),(0.016*gas,)*3,gasM,8)
    if bubble>0:
        bub=bpy.data.materials.new("bub"); bub.use_nodes=True; nt=bub.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=0.45
        em=nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=(0.75,0.92,1.0,1); em.inputs[1].default_value=2.2
        gl=nt.nodes.new("ShaderNodeBsdfGlass"); gl.inputs["IOR"].default_value=1.0; gl.inputs["Roughness"].default_value=0.0
        mx=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lw.outputs["Facing"],mx.inputs[0]); nt.links.new(gl.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2])
        out=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0],out.inputs[0])
        sph((sep*0.5,0,0.0),(max(0.02,sep*0.46*bubble),0.27*bubble+0.02,0.27*bubble+0.02),bub,48)
    # skin + tissue around: lower half-tube (cut open toward camera) with fat and flesh layers
    lathe_m("sk",[(-6,1.22),(-1,1.25),(0,1.32),(sep+1,1.25),(sep+6,1.18)],skinO,ax='X',a0=-math.pi*0.47,a1=math.pi*0.47,seg=48)
    lathe_m("fat",[(-6,1.12),(-1,1.15),(0,1.22),(sep+1,1.15),(sep+6,1.08)],fatM,ax='X',a0=-math.pi*0.47,a1=math.pi*0.47,seg=48)
    lathe_m("flesh",[(-6,1.0),(-1,1.02),(0,1.08),(sep+1,1.02),(sep+6,0.98)],cutM,ax='X',a0=-math.pi*0.47,a1=math.pi*0.47,seg=48)
    # tendon on top, vessel + nerve below (detail)
    ten=pm("ten",(0.88,0.85,0.78),0.35,coat=0.35,bumps=(("wave",120,0.7,'X'),("noise",60,0.2,None)))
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
    l=light('POINT',(sep*0.5,-0.3,0.0),4,(1,0.8,0.4),size=0.1)
def bbox(o):
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); mw=o.matrix_world
    vs=[mw@v.co for v in ev.to_mesh().vertices]; ev.to_mesh_clear()
    lo=Vector((min(v.x for v in vs),min(v.y for v in vs),min(v.z for v in vs))); hi=Vector((max(v.x for v in vs),max(v.y for v in vs),max(v.z for v in vs)))
    return lo,hi

from mathutils import Euler
RFLAT=Euler(FLAT).to_matrix().to_4x4()
def setM(root,loc,R,scale=10.0):
    root.matrix_world=Matrix.Translation(Vector(loc))@R@Matrix.Scale(scale,4); bpy.context.view_layer.update()
def scratches(me,n=8,seed=1):
    dg=bpy.context.evaluated_depsgraph_get(); ev=me.evaluated_get(dg); m_=ev.to_mesh(); mw=me.matrix_world; nm=mw.to_3x3().inverted().transposed()
    r=random.Random(seed); vs=[(mw@v.co,(nm@v.normal).normalized()) for v in m_.vertices]; ev.to_mesh_clear()
    attr=None
    cm=mat("cut%d"%seed,(0.45,0.04,0.03),0.3,coat=0.5); sm=mat("scr%d"%seed,(0.6,0.22,0.15),0.55)
    for k in range(n):
        p,nv=vs[r.randrange(len(vs))]
        t=nv.cross(Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1)))).normalized(); L_=r.uniform(0.035,0.09)
        cu=bpy.data.curves.new("scr",'CURVE'); cu.dimensions='3D'; sp_=cu.splines.new('POLY'); sp_.points.add(4)
        for i in range(5):
            q=p+t*L_*(i/4-0.5)+nv*(0.0015-0.004*(i/4-0.5)**2)+nv.cross(t)*0.006*math.sin(i*1.3+k)
            sp_.points[i].co=(*q,1)
        cu.bevel_depth=r.uniform(0.0022,0.0035); cu.bevel_resolution=2
        o=bpy.data.objects.new("scr",cu); bpy.context.collection.objects.link(o); o.data.materials.append(cm if k%3==0 else sm)
def arm_sleeve(arm,me,col,name="slv",k=1.15,L=3.0,back=0.12):
    MW=arm.matrix_world; pb=arm.pose.bones
    w=MW@pb['wrist'].head; mid=MW@pb['middle-finger-phalanx-proximal'].head; d=(w-mid).normalized()
    dg=bpy.context.evaluated_depsgraph_get(); ev=me.evaluated_get(dg); mw=me.matrix_world
    vs=[mw@v.co for v in ev.to_mesh().vertices]; ev.to_mesh_clear()
    near=[v for v in vs if (v-w).dot(d)>-0.12]
    r=max(((v-w)-d*(v-w).dot(d)).length for v in near) if near else 0.35
    rot=Vector((0,-1,0)).rotation_difference(d).to_euler()
    scratches(me,4,seed=len(name)+int(abs(w.x)*10))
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
def ring_on(arm,bone,nxt,r=0.095,col=(1.0,0.76,0.33)):
    MW=arm.matrix_world; a=MW@arm.pose.bones[bone].head; b=MW@arm.pose.bones[nxt].head; c=a+(b-a)*0.38; d=(b-a).normalized()
    bpy.ops.mesh.primitive_torus_add(location=c,major_radius=r,minor_radius=r*0.22,major_segments=64,minor_segments=16)
    t=bpy.context.object; t.rotation_euler=Vector((0,0,1)).rotation_difference(d).to_euler()
    bpy.ops.object.shade_smooth(); t.data.materials.append(mat("gold",col,0.18,metal=1.0)); return t
def wiggle(base,amt):
    return {k:(v[0]*amt,v[1]*amt,v[2]*amt) for k,v in base.items()}
MOMSK=skin("momsk",(0.62,0.38,0.29),old=0.9)
OLDSK=skin("oldsk",(0.58,0.34,0.24),old=1.0)
# ---------------- scenes ----------------
random.seed(5)
backdrop()
U=T
THX,THY,THZ=[float(v) for v in os.environ.get('THB','45,35,10').split(',')]
if SCN in (1,11):     # hook: the fingers crack one after another (index, middle, ring, pinky), a burst on each knuckle
    desk(); lights(); desk_props(skip=('book',))
    sq=eo((U-0.02)/0.15)
    POPS=[0.20,0.36,0.52,0.68]
    f={}
    for i_,fn in enumerate(FN):
        b_=FIST[fn]; pl=max(0,1-abs(U-POPS[i_])/0.07)
        f[fn]=(b_[0]*(0.85+0.15*sq)+10*pl,b_[1]*(0.9+0.1*sq)+6*pl,b_[2])
    root,arm,me=hand("h",'right',(0.0,0.1,0.42),rot=FLAT,curl=f,thumb=(THX,THY,THZ))
    lo,hi=bbox(me); root.location.z+=-lo.z+0.005; bpy.context.view_layer.update()
    arm_sleeve(arm,me,(0.10,0.13,0.20),L=4)
    push=eo(U); cp=lerp((2.6,3.0,1.9),(2.1,2.5,1.6),push)
    for i_,fn in enumerate(FN):
        pk=max(0,1-abs(U-POPS[i_]-0.015)/0.06)
        if pk>0:
            kn=arm.matrix_world@arm.pose.bones[fn+'-finger-phalanx-proximal'].head
            pop_burst(tuple(kn+Vector((0,0,0.12))),0.1+0.06*pk,pk,cam=cp)
    if SCN==11: cp=lerp((1.3,1.9,0.75),(0.95,1.5,0.62),eo(U)); camera(cp,(0.1,0.25,0.55),lens=55,fstop=4.0)
    else: camera(cp,(0.0,0.0,0.5),lens=42,fstop=6.0)
elif SCN==13:  # x-ray vision: the skin turns see-through, the bones inside the fist show; a crack runs over one bone, then heals (myth busted)
    desk(); lights(); desk_props(skip=('book',))
    root,arm,me=hand("h",'right',(0.0,0.1,0.42),rot=FLAT,curl=FIST,thumb=(THX,THY,THZ))
    lo,hi=bbox(me); root.location.z+=-lo.z+0.005; bpy.context.view_layer.update()
    arm_sleeve(arm,me,(0.10,0.13,0.20),L=4)
    xv=eo(U/0.25)
    # glassy skin: mix the skin with a clear glass shader by xv
    gm=bpy.data.materials.new("xskin"); gm.use_nodes=True; nt=gm.node_tree; bp_=nt.nodes["Principled BSDF"]
    bp_.inputs["Base Color"].default_value=(0.62,0.34,0.23,1); bp_.inputs["Roughness"].default_value=0.3; bp_.inputs["Subsurface Weight"].default_value=0.3; bp_.inputs["IOR"].default_value=1.05
    tcx=nt.nodes.new("ShaderNodeTexCoord"); dpx=nt.nodes.new("ShaderNodeVectorMath"); dpx.operation='DOT_PRODUCT'; dpx.inputs[1].default_value=tuple(_FAX); nt.links.new(tcx.outputs["Object"],dpx.inputs[0])
    w0=Vector(_JJ['right']['wrist']).dot(_FAX); mrx=nt.nodes.new("ShaderNodeMapRange"); mrx.inputs["From Min"].default_value=w0+0.035; mrx.inputs["From Max"].default_value=w0+0.075
    mrx.inputs["To Min"].default_value=1.0; mrx.inputs["To Max"].default_value=1-0.85*xv; mrx.clamp=True; nt.links.new(dpx.outputs["Value"],mrx.inputs["Value"]); nt.links.new(mrx.outputs["Result"],bp_.inputs["Alpha"])
    ivx=nt.nodes.new("ShaderNodeMath"); ivx.operation='SUBTRACT'; ivx.use_clamp=True; ivx.inputs[0].default_value=1.0; nt.links.new(mrx.outputs["Result"],ivx.inputs[1])
    mlx=nt.nodes.new("ShaderNodeMath"); mlx.operation='MULTIPLY'; mlx.use_clamp=True; mlx.inputs[1].default_value=1.2; nt.links.new(ivx.outputs[0],mlx.inputs[0]); nt.links.new(mlx.outputs[0],bp_.inputs["Transmission Weight"])
    bp_.inputs["Emission Color"].default_value=(1,0.55,0.4,1); bp_.inputs["Emission Strength"].default_value=0.05
    lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=0.35; nt.links.new(lw.outputs["Facing"],bp_.inputs["Coat Weight"])
    if xv>0.02: me.data.materials.clear(); me.data.materials.append(gm)
    for o in list(bpy.data.objects):
        if o.parent is root and (o.name.startswith('nail') or o.name.startswith('cuticle')): o.hide_render=xv>0.5
    bone=pm("xbone",(0.85,0.8,0.7),0.45,emit=(0.75,0.88,1.0),es=0.25*xv,bumps=(("voro",38,0.4,None),("noise",140,0.3,None)))
    MW=arm.matrix_world; pbs=arm.pose.bones
    CH=[['wrist','thumb-metacarpal','thumb-phalanx-proximal','thumb-phalanx-distal','thumb-tip']]+[[fn+'-finger-metacarpal',fn+'-finger-phalanx-proximal',fn+'-finger-phalanx-intermediate',fn+'-finger-phalanx-distal',fn+'-finger-tip'] for fn in FN]
    crk=None
    for ch in CH:
        pts=[MW@pbs[n].head for n in ch]
        if ch[0]=='wrist': pts=pts[1:]
        pts[-1]=pts[-2]+(pts[-1]-pts[-2])*0.6
        for k in range(len(pts)-1):
            a_,b_=pts[k],pts[k+1]; L_=(b_-a_).length; d_=(b_-a_).normalized(); gap=0.03
            rr_=0.04 if k==0 else 0.034-0.004*k
            c_=cyl(tuple((a_+b_)/2),rr_,max(0.02,L_-2*gap),bone,seg=16); c_.rotation_euler=Vector((0,0,1)).rotation_difference(d_).to_euler()
            for e_ in (a_+d_*gap,b_-d_*gap): sph(tuple(e_),(rr_*1.25,)*3,bone,16)
            if ch[0]=='middle-finger-metacarpal' and k==1: crk=(a_,b_,d_,rr_)
    # the crack: a dark jagged line growing along the middle proximal bone, then fading (it never happens)
    g=max(0,min(1,(U-0.3)/0.2)); hl=1-eo((U-0.72)/0.15)
    if crk and g>0 and hl>0:
        a_,b_,d_,rr_=crk; cc_=Vector(lerp((2.2,2.9,2.3),(1.4,2.0,1.9),eo(U)))-(a_+b_)/2; up=(cc_-d_*cc_.dot(d_)).normalized(); sd=d_.cross(up)
        cu=bpy.data.curves.new("crk",'CURVE'); cu.dimensions='3D'; sp_=cu.splines.new('POLY'); n_=9; sp_.points.add(n_-1)
        r_=random.Random(3)
        for k in range(n_):
            t_=0.05+0.9*g*k/(n_-1); p_=a_+(b_-a_)*t_+up*rr_*1.02+sd*rr_*r_.uniform(-0.35,0.35)
            sp_.points[k].co=(*p_,1)
        cu.bevel_depth=0.018*hl; o_=bpy.data.objects.new("crk",cu); bpy.context.collection.objects.link(o_); o_.data.materials.append(mat("crkm",(0.6,0.02,0.02),0.4,emit=(1,0.1,0.05),es=3*hl))
    cp=lerp((2.2,2.9,2.3),(1.4,2.0,1.9),eo(U)); camera(cp,(0.1,0.1,0.6),lens=44,fstop=6.0)
elif SCN in (2,3,4,5):
    if SCN==2:   # overview of the cut-open joint
        cutaway(flow=U*0.6)
        a=math.radians(-25+30*eo(U)); camera((5.2*math.sin(a),-5.2*math.cos(a),1.2),(0,0,0),lens=34,fstop=8)
    elif SCN==3: # close on the fluid with gas specks
        cutaway(sep=0.16,flow=U*1.2,gas=1.4)
        camera(lerp((0.35,-2.5,0.45),(0.2,-2.0,0.3),eo(U)),(0.08,0,0),lens=40,fstop=4.5)
    elif SCN==4: # the bones pull apart, the fluid thins
        sep=0.45*eo((U-0.1)/0.7)
        cutaway(sep=sep,flow=U,gas=1.0)
        camera((sep*0.5+0.2,-3.4,0.35),(sep*0.5,0,0),lens=38,fstop=5)
    else:        # the bubble snaps open
        sep=0.45; b=eo((U-0.15)/0.12)
        cutaway(sep=sep,bubble=b,flow=U,gas=1.0-0.7*b)
        if False:
            for k in range(2):
                rr=0.25+0.55*eo((U-0.15-0.05*k)/0.5); aa=max(0,1-(U-0.15-0.05*k)/0.35)
                if aa>0: pop_ring((sep*0.5,0,0),rr,aa,axis=(1,0,0))
        camera(lerp((sep*0.5+0.3,-3.4,0.4),(sep*0.5+0.15,-2.7,0.3),eo(U)),(sep*0.5,0,0),lens=38,fstop=5)
elif SCN in (6,8):   # mom's finger wags (8: callback, 'to check if his mom was right', other side) "no-no" (why does everyone say it's harmful?)
    W.node_tree.nodes["Background"].inputs[1].default_value=0.35
    desk(); lights(1.0,0,1.5)
    root,arm,me=hand("mom",'right',(0,0,0),curl=dict(FIST,index=(0,4,2)),thumb=(55,45,30),sk=MOMSK)
    wag=math.radians(20)*math.sin(U*2*math.pi*2.6)
    setM(root,(0,1.0,0.9+0.25*eo(U*3)),Matrix.Rotation(wag,4,'Y')@Matrix.Rotation(math.radians(90),4,'X')@RFLAT)
    ring_on(arm,'ring-finger-phalanx-proximal','ring-finger-phalanx-intermediate',r=0.1).scale=(1,1,2.0)
    rg=ring_on(arm,'index-finger-phalanx-proximal','index-finger-phalanx-intermediate',r=0.1); rg.scale=(1,1,2.4)
    MWr=arm.matrix_world; a_=MWr@arm.pose.bones['index-finger-phalanx-proximal'].head; b_=MWr@arm.pose.bones['index-finger-phalanx-intermediate'].head
    c_=a_+(b_-a_)*0.38; dn=(b_-a_).normalized(); cam_=Vector((0,-2.6,2.0)); dd_=(cam_-c_); dd_=(dd_-dn*dd_.dot(dn)).normalized()
    sph(tuple(c_+dd_*0.135),(0.085,0.085,0.085),mat("gem",(0.55,0.03,0.1),0.02,trans=0.5,ior=1.76,coat=1.0),24)
    o_=sph(tuple(c_+dd_*0.11),(0.1,0.1,0.04),mat("gold2",(1.0,0.76,0.33),0.18,metal=1.0),20); o_.rotation_euler=Vector((0,0,1)).rotation_difference(dd_).to_euler()
    arm_sleeve(arm,me,(0.30,0.05,0.08),name="momslv",L=4)
    cp=lerp((-0.6,-2.4,2.0),(0.3,-2.15,1.85),eo(U)) if SCN==6 else lerp((1.4,-2.6,1.7),(0.8,-2.3,1.8),eo(U)); camera(cp,(0,1.0,1.85) if SCN==6 else (0,1.0,1.95),lens=40,fstop=5.0)
elif SCN in (7,15):   # the doctor: left hand cracks over and over, years fly off the calendar; the right hand stays still
    desk(); lights(1.1); desk_props(skip=('book','plant','phone','pencil'),cx=-0.8,cy=-4.6)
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
    box("calb",(0,-2.9,0.35),(1.5,0.5,0.7),mat("calbase",(0.15,0.15,0.17),0.4,coat=0.5),0.05,rot=(math.radians(15),0,0))
    yr=1950+int(U*60)
    for k in range(4):
        ph=(U*7.0+k*0.25)%1.0
        if k==0: ph=0.0
        elif ph<0.06: continue
        p=Vector((0,-3.0,1.05)); 
        if ph>0: p=p+Vector((ph*1.6*(1 if k%2 else -1),ph*0.6,ph*2.2-ph*ph*1.0))
        rot=(math.radians(15)-ph*2.5,ph*1.5*(1 if k%2 else -1),math.pi+ph*0.8)
        pg=box("pg%d"%k,tuple(p),(1.3,0.02,0.9),cal,0.01,rot=rot)
        tb=box("pr%d"%k,(0,0.0,0.36),(1.3,0.03,0.18),red,0.005); tb.parent=pg
        t=bpy.data.curves.new("y%d"%k,'FONT'); t.body=str(yr-(0 if k==0 else int(ph*3)+1)); t.align_x='CENTER'; t.align_y='CENTER'; t.size=0.42; t.extrude=0.004
        to=bpy.data.objects.new("yt%d"%k,t); bpy.context.collection.objects.link(to); to.data.materials.append(mat("ink%d"%k,(0.08,0.08,0.1),0.5))
        to.parent=pg; to.location=(0,-0.02,-0.08); to.rotation_euler=(math.pi/2,0,0)
    MW=al.matrix_world
    if pk>0: pop_burst(tuple(MW@al.pose.bones['middle-finger-phalanx-intermediate'].head+Vector((0,0,0.1))),0.1+0.06*pk,pk,cam=((lerp((-1.5,),(1.5,),eo((U-0.35)/0.5))[0])*0.9,3.0,1.5))
    x=lerp((-1.5,),(1.5,),eo((U-0.35)/0.5))[0]
    if SCN==15: camera(lerp((-0.4,1.7,1.0),(-0.75,1.4,0.85),eo(U)),(-1.3,-0.5,0.45),lens=52,fstop=3.5)
    else: camera((x*0.9,3.0,1.5),(x*0.85,-0.5,0.4),lens=36,fstop=6)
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
                t0=0.05+0.035*(abs(col-2.5)+abs(row-1)*1.5); a=eo((U-t0)/0.12); check3d((x+0.45,y-0.15,z-0.55),0.42*a,a)
                n+=1
        cp=lerp((0,-1.0,3.1),(0,-9.5,4.4),eo(U*1.1)); camera(cp,lerp((0,1.5,3.1),(0,1.5,4.0),eo(U)),lens=32,fstop=9)
elif SCN==12:  # rule moment: a relaxed hand stretches its fingers, calm (rule card is drawn in compose)
    desk(); lights(); desk_props(skip=('book',))
    o_=0.5+0.5*math.sin(U*2*math.pi*1.5)
    sw=eo((U-0.45)/0.2)*(0.85+0.15*math.sin(U*2*math.pi*3))
    root,arm,me=hand("h",'right',(0,0,0),curl=wiggle(RELAX,0.3+1.6*o_),thumb=(5,5,5),spread=6*(1-o_),swell=sw)
    setM(root,(0,0.2,0.42),RFLAT); lo,hi=bbox(me); root.location.z+=-lo.z+0.004; bpy.context.view_layer.update()
    arm_sleeve(arm,me,(0.10,0.13,0.20),L=4)
    cp=lerp((-2.6,2.2,1.5),(-2.0,2.7,1.3),eo(U)); camera(cp,(-0.1,0.9,0.4),lens=40,fstop=6)
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 35,fstop=8)
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.05
if OUT.lower().endswith((".jpg",".jpeg")): S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK","swellverts",_SWN[0])
else: bpy.ops.render.render(write_still=True)
