# Caffeine ("כמה כוסות קפה יהרגו אתכם?"), line B, 14.12.2026. Units: 1 = 10 cm. Desk top z=0.
# Reuses the knuckles set (pine-green studio, wooden desk, lights, hand rig, materials) and adds mugs, steam, spoon, heart, kitchen, monitor, cans.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
CD=os.path.dirname(os.path.abspath(__file__)); KD=os.path.join(CD,'..','knuckles')
_src=open(os.path.join(KD,'scenes.py')).read().split("\n# ---------------- scenes ----------------")[0]
_src=_src.replace("D=os.path.dirname(os.path.abspath(__file__))","D=KD")
exec(_src)
S.view_settings.exposure=-0.6
random.seed(7)
backdrop()
def glossy_world(col=(0.5,0.42,0.34),st=0.3):
    # reflections see a soft warm studio instead of the dark world (the desk went black at grazing angles)
    nt=W.node_tree; bg=nt.nodes["Background"]; out=nt.nodes["World Output"]
    lp=nt.nodes.new("ShaderNodeLightPath"); b2=nt.nodes.new("ShaderNodeBackground"); b2.inputs[0].default_value=(*col,1); b2.inputs[1].default_value=st
    mx=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Glossy Ray"],mx.inputs[0]); nt.links.new(bg.outputs[0],mx.inputs[1]); nt.links.new(b2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs["Surface"])
if SCN!=5 and os.environ.get("GW"): glossy_world()
U=T
_desk0=desk
def desk(*a,**k):
    _desk0(*a,**k)
    for o in bpy.data.objects:
        if o.name.startswith('pl') and o.type=='MESH':
            wn=o.modifiers.new("wn","WEIGHTED_NORMAL"); wn.keep_sharp=True   # flat plank tops (smooth-shaded bevel tilted the normals and darkened the planks)
    for m in bpy.data.materials:
        if m.name.startswith('pl') and m.use_nodes:
            b=m.node_tree.nodes.get("Principled BSDF")
            if b: b.inputs["Coat Weight"].default_value=0.0; b.inputs["Specular IOR Level"].default_value=0.25
            for n in m.node_tree.nodes:
                if n.type=='BUMP': n.inputs["Strength"].default_value*=0.4   # strong fine grain bump went black at grazing camera angles
                if n.type=='TEX_WAVE': n.inputs["Scale"].default_value*=0.35   # wider grain that reads at table distance
                if n.type=='VALTORGB':
                    k_=int(m.name[2:]) if m.name[2:].isdigit() else 0; v_=1+0.08*((k_%3)-1)
                    n.color_ramp.elements[0].color=(0.13*v_,0.055*v_,0.02*v_,1); n.color_ramp.elements[1].color=(0.40*v_,0.19*v_,0.075*v_,1)
_lights0=lights
def lights(k=1.0,cx=0,cy=0):
    _lights0(k,cx,cy)
    l=light("AREA",(cx+0.5,cy-9,2.5),450*k,(1,0.93,0.85),size=9); aim(l,(cx,cy-1,0))   # soft front fill so the near desk isn't black
# ---------------- materials ----------------
def ceramic(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value=0.18; b.inputs["Coat Weight"].default_value=0.7; b.inputs["Coat Roughness"].default_value=0.05
    oi=nt.nodes.new("ShaderNodeObjectInfo"); cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation='CONSTANT'
    cols=[(0.86,0.82,0.74),(0.80,0.36,0.20),(0.92,0.90,0.86),(0.20,0.34,0.52),(0.95,0.78,0.42),(0.88,0.86,0.80)]
    els=cr.color_ramp.elements; els[0].color=(*cols[0],1); els[1].position=1/len(cols); els[1].color=(*cols[1],1)
    for i in range(2,len(cols)): e=els.new(i/len(cols)); e.color=(*cols[i],1)
    nt.links.new(oi.outputs["Random"],cr.inputs[0])
    tc=nt.nodes.new("ShaderNodeTexCoord"); nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=6; nz.inputs["Detail"].default_value=6
    nt.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs["Factor"].default_value=0.12
    nt.links.new(cr.outputs["Color"],mx.inputs["A"]); nt.links.new(nz.outputs["Color"],mx.inputs["B"]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    n2=nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=90; n2.inputs["Detail"].default_value=10
    nt.links.new(tc.outputs["Object"],n2.inputs["Vector"]); bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.04
    nt.links.new(n2.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
def coffee_mat():
    m=bpy.data.materials.new("coffee"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value=0.06; b.inputs["Coat Weight"].default_value=1.0
    tc=nt.nodes.new("ShaderNodeTexCoord"); gr=nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type='SPHERICAL'
    mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(3.0,3.0,3.0)
    nt.links.new(tc.outputs["Object"],mp.inputs[0]); nt.links.new(mp.outputs[0],gr.inputs[0])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.28,0.13,0.05,1); cr.color_ramp.elements[0].position=0.0
    cr.color_ramp.elements[1].position=0.25; cr.color_ramp.elements[1].color=(0.035,0.015,0.006,1)
    nt.links.new(gr.outputs["Fac"],cr.inputs[0]); nt.links.new(cr.outputs["Color"],b.inputs["Base Color"])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=30; nt.links.new(tc.outputs["Object"],nz.inputs[0])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.05; nt.links.new(nz.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
CER=ceramic("cer"); COF=coffee_mat()
STEEL=pm("steel",(0.62,0.63,0.65),0.18,bumps=(('noise',400,0.03,None),)); STEEL.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=1.0
POWDER=pm("powder",(0.9,0.88,0.84),0.95,bumps=(('voro',420,0.9,None),('noise',1400,0.5,None),('noise',60,0.3,None)))
# ---------------- mug template (collection instances) ----------------
MCOL=bpy.data.collections.new("mugT"); bpy.context.scene.collection.children.link(MCOL)
def _tolink(o):
    for c in o.users_collection: c.objects.unlink(o)
    MCOL.objects.link(o); return o
def _mug_template(full=True):
    b=lathe_m("mugb",[(0,0.0),(0,0.33),(0.015,0.355),(0.04,0.37),(0.9,0.385),(0.925,0.37),(0.93,0.345),(0.12,0.315),(0.11,0.0)],CER); _tolink(b)
    b.modifiers.new("s","SUBSURF").levels=1
    cu=bpy.data.curves.new("hnd",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY')
    pts=[(-0.36,0,0.76),(-0.5,0,0.76),(-0.6,0,0.66),(-0.62,0,0.5),(-0.6,0,0.36),(-0.52,0,0.26),(-0.36,0,0.24)]
    sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    cu.bevel_depth=0.045; cu.bevel_resolution=6; cu.use_fill_caps=True; h=bpy.data.objects.new("hnd",cu); MCOL.objects.link(h); h.data.materials.append(CER)
    h.modifiers.new("s","SUBSURF").levels=1 if False else 0
    if full:
        c=cyl((0,0,0.82),0.322,0.01,COF,seg=64); _tolink(c)
    return MCOL
_mug_template()
def mug(loc,rz=0.0,rot=None,name="mug"):
    e=bpy.data.objects.new(name,None); e.instance_type='COLLECTION'; e.instance_collection=MCOL
    bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=rot if rot else (0,0,rz); return e
for o in MCOL.objects: o.hide_render=False
bpy.context.view_layer.layer_collection.children["mugT"].exclude=True
def steam(c,h=1.6,r=0.32,phase=0.0,dens=1.0):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=r,radius2=r*1.8,depth=h)
    me=bpy.data.meshes.new("steam"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("steam",me); bpy.context.collection.objects.link(o)
    o.location=(c[0],c[1],c[2]+h/2)
    m=bpy.data.materials.new("steamm"); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out=nt.nodes.new("ShaderNodeOutputMaterial"); vol=nt.nodes.new("ShaderNodeVolumePrincipled"); vol.inputs["Color"].default_value=(0.95,0.95,0.97,1)
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(0,0,-phase*1.5); mp.inputs["Scale"].default_value=(1.6,1.6,0.9)
    nt.links.new(tc.outputs["Object"],mp.inputs[0])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions='4D'; nz.inputs["W"].default_value=phase*2; nz.inputs["Scale"].default_value=2.2; nz.inputs["Detail"].default_value=6; nz.inputs["Distortion"].default_value=1.2
    nt.links.new(mp.outputs[0],nz.inputs["Vector"])
    cr=nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value=0.52; cr.inputs["From Max"].default_value=0.78; nt.links.new(nz.outputs["Fac"],cr.inputs["Value"])
    sep=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sep.inputs[0])
    hz=nt.nodes.new("ShaderNodeMapRange"); hz.inputs["From Min"].default_value=h/2; hz.inputs["From Max"].default_value=-h/2; nt.links.new(sep.outputs["Z"],hz.inputs["Value"])
    ln=nt.nodes.new("ShaderNodeVectorMath"); ln.operation='LENGTH'; cxy=nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["X"],cxy.inputs[0]); nt.links.new(sep.outputs["Y"],cxy.inputs[1]); nt.links.new(cxy.outputs[0],ln.inputs[0])
    rf=nt.nodes.new("ShaderNodeMapRange"); rf.inputs["From Min"].default_value=r*1.4; rf.inputs["From Max"].default_value=0.0; nt.links.new(ln.outputs["Value"],rf.inputs["Value"])
    m1=nt.nodes.new("ShaderNodeMath"); m1.operation='MULTIPLY'; nt.links.new(cr.outputs["Result"],m1.inputs[0]); nt.links.new(hz.outputs["Result"],m1.inputs[1])
    m2=nt.nodes.new("ShaderNodeMath"); m2.operation='MULTIPLY'; nt.links.new(m1.outputs[0],m2.inputs[0]); nt.links.new(rf.outputs["Result"],m2.inputs[1])
    m3=nt.nodes.new("ShaderNodeMath"); m3.operation='MULTIPLY'; m3.inputs[1].default_value=9.0*dens; nt.links.new(m2.outputs[0],m3.inputs[0]); nt.links.new(m3.outputs[0],vol.inputs["Density"])
    nt.links.new(vol.outputs[0],out.inputs["Volume"]); me.materials.append(m); o.visible_shadow=False; return o
def digits(txt,loc,size,col=(1.0,0.38,0.0),rot=(math.radians(80),0,0),es=0.0,name="num"):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=txt; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=size; cu.extrude=size*0.12; cu.bevel_depth=size*0.025; cu.bevel_resolution=3
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    o.data.materials.append(mat(name+"m",col,0.25,coat=0.8,emit=col,es=es if es else 0.8)); return o
def spoon(loc,rz=0.0,fill=1.0,tilt=0.0):
    root=bpy.data.objects.new("spoon",None); bpy.context.collection.objects.link(root)
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=1.0)
    for v in bm.verts:
        if v.co.z>0: v.co.z*=0.08
    me=bpy.data.meshes.new("bowl"); bm.to_mesh(me); bm.free(); bw=bpy.data.objects.new("bowl",me); bpy.context.collection.objects.link(bw)
    for p in me.polygons: p.use_smooth=True
    bw.scale=(0.26,0.19,0.07); bw.location=(0,0,0.07); me.materials.append(STEEL); bw.parent=root
    sd=bw.modifiers.new("so","SOLIDIFY"); sd.thickness=0.08
    cu=bpy.data.curves.new("hd",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); pts=[(0.24,0,0.1),(0.5,0,0.16),(0.9,0,0.22),(1.35,0,0.26)]
    sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    cu.bevel_depth=0.022; cu.bevel_resolution=4; cu.use_fill_caps=True
    hd=bpy.data.objects.new("hd",cu); bpy.context.collection.objects.link(hd); hd.data.materials.append(STEEL); hd.scale=(1,1.9,0.55); hd.parent=root
    if fill>0:
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=20,radius=1.0); rr=random.Random(3)
        for v in bm.verts:
            if v.co.z<0: v.co.z*=0.05
            else: v.co.z*=(0.9*fill+0.05)*(1+0.12*math.sin(v.co.x*9)*math.cos(v.co.y*7))
        me=bpy.data.meshes.new("pw"); bm.to_mesh(me); bm.free(); pw=bpy.data.objects.new("pw",me); bpy.context.collection.objects.link(pw)
        for p in me.polygons: p.use_smooth=True
        dsp=pw.modifiers.new("sub","SUBSURF"); dsp.levels=2; dsp.render_levels=3
        tx=bpy.data.textures.new("pwt",'CLOUDS'); tx.noise_scale=0.25; tx.noise_depth=4; d2=pw.modifiers.new("d","DISPLACE"); d2.texture=tx; d2.strength=0.35; d2.mid_level=0.5
        pw.scale=(0.215*(0.78+0.22*fill),0.155*(0.78+0.22*fill),0.03+0.1*fill); pw.location=(0,0,0.068)   # sits inside the bowl; me.materials.append(POWDER); pw.parent=root
        for k in range(int(0*fill)):
            a=rr.uniform(0,2*math.pi); d=rr.uniform(0,0.22)
            g=sph((d*math.cos(a)*1.05,d*math.sin(a)*0.75,0.07+0.1*fill*(1-d/0.25)),(0.012,0.012,0.012),POWDER,8); g.parent=root
    root.location=loc; root.rotation_euler=(0,tilt,rz); return root
def grains(c,n,spread,m,seed=1,zr=(0,0.3),size=0.012):
    rr=random.Random(seed)
    for k in range(n):
        p=(c[0]+rr.gauss(0,spread),c[1]+rr.gauss(0,spread),c[2]+rr.uniform(*zr)); sph(p,(size,size,size),m,8)
# ---------------- heart (metaballs -> mesh) ----------------
def tube(name,pts,r,m,taper=None,parent=None,caps=True):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for i,(bp_,q) in enumerate(zip(sp.bezier_points,pts)):
        bp_.co=q; bp_.handle_left_type=bp_.handle_right_type='AUTO'
        if taper: bp_.radius=taper[i]
    cu.bevel_depth=r; cu.bevel_resolution=6; cu.resolution_u=16; cu.use_fill_caps=caps
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def _groove_mask(nt,tc,A,B,w0,w1):
    # 1 near the segment A-B (measured in the x-z plane of Object coords), 0 beyond w1
    A=Vector(A); B=Vector(B); d=B-A
    sub=nt.nodes.new("ShaderNodeVectorMath"); sub.operation='SUBTRACT'; sub.inputs[1].default_value=A; nt.links.new(tc.outputs["Object"],sub.inputs[0])
    flat=nt.nodes.new("ShaderNodeVectorMath"); flat.operation='MULTIPLY'; flat.inputs[1].default_value=(1,0,1); nt.links.new(sub.outputs[0],flat.inputs[0])
    dd=Vector((d.x,0,d.z)); dot=nt.nodes.new("ShaderNodeVectorMath"); dot.operation='DOT_PRODUCT'; dot.inputs[1].default_value=dd/dd.length_squared; nt.links.new(flat.outputs[0],dot.inputs[0])
    cl=nt.nodes.new("ShaderNodeClamp"); nt.links.new(dot.outputs["Value"],cl.inputs[0])
    sc=nt.nodes.new("ShaderNodeVectorMath"); sc.operation='SCALE'; sc.inputs[0].default_value=dd; nt.links.new(cl.outputs[0],sc.inputs["Scale"])
    df=nt.nodes.new("ShaderNodeVectorMath"); df.operation='DISTANCE'; nt.links.new(flat.outputs[0],df.inputs[0]); nt.links.new(sc.outputs[0],df.inputs[1])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=w0; mr.inputs["From Max"].default_value=w1; mr.inputs["To Min"].default_value=1; mr.inputs["To Max"].default_value=0; nt.links.new(df.outputs["Value"],mr.inputs[0])
    return mr.outputs[0]
LAD=((0.02,-0.4,0.42),(0.36,-0.3,-0.55))
def heart_mat():
    # myocardium: dark red-brown, mottled, fine fibre relief, moist (roughness 0.45, no coat); yellow lobulated fat in the AV groove, the front groove and at the base
    m=bpy.data.materials.new("heartm"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value=0.45; b.inputs["Specular IOR Level"].default_value=0.4
    b.inputs["Subsurface Weight"].default_value=0.2; b.inputs["Subsurface Radius"].default_value=(1.0,0.2,0.1); b.inputs["Subsurface Scale"].default_value=0.04
    tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sep.inputs[0])
    lob=nt.nodes.new("ShaderNodeTexVoronoi"); lob.inputs["Scale"].default_value=14; nt.links.new(tc.outputs["Object"],lob.inputs[0])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=4; nz.inputs["Detail"].default_value=10; nt.links.new(tc.outputs["Object"],nz.inputs[0])
    up=nt.nodes.new("ShaderNodeMapRange"); up.inputs["From Min"].default_value=0.33; up.inputs["From Max"].default_value=0.38; zw=nt.nodes.new("ShaderNodeMath"); zw.operation='MULTIPLY_ADD'; zw.inputs[1].default_value=0.22; nt.links.new(nz.outputs["Fac"],zw.inputs[0]); nt.links.new(sep.outputs["Z"],zw.inputs[2])
    nt.links.new(zw.outputs[0],up.inputs[0])
    dn=nt.nodes.new("ShaderNodeMapRange"); dn.inputs["From Min"].default_value=0.4; dn.inputs["From Max"].default_value=0.45; dn.inputs["To Min"].default_value=1; dn.inputs["To Max"].default_value=0; nt.links.new(zw.outputs[0],dn.inputs[0])
    av=nt.nodes.new("ShaderNodeMath"); av.operation='MULTIPLY'; nt.links.new(up.outputs[0],av.inputs[0]); nt.links.new(dn.outputs[0],av.inputs[1])   # fat band in the AV groove only
    gr=_groove_mask(nt,tc,(LAD[0][0],0,LAD[0][2]),(LAD[1][0],0,LAD[1][2]+0.25),0.03,0.08)
    mx=nt.nodes.new("ShaderNodeMath"); mx.operation='MAXIMUM'; nt.links.new(av.outputs[0],mx.inputs[0]); nt.links.new(gr,mx.inputs[1])
    pt=nt.nodes.new("ShaderNodeMapRange"); pt.inputs["From Min"].default_value=0.72; pt.inputs["From Max"].default_value=0.76; nt.links.new(nz.outputs["Fac"],pt.inputs[0])   # odd patches
    mx2=nt.nodes.new("ShaderNodeMath"); mx2.operation='MAXIMUM'; nt.links.new(mx.outputs[0],mx2.inputs[0]); nt.links.new(pt.outputs[0],mx2.inputs[1])
    edge=nt.nodes.new("ShaderNodeMath"); edge.operation='MULTIPLY'; nt.links.new(mx2.outputs[0],edge.inputs[0]); nt.links.new(nz.outputs["Fac"],edge.inputs[1])
    fm=nt.nodes.new("ShaderNodeMapRange"); fm.inputs["From Min"].default_value=0.22; fm.inputs["From Max"].default_value=0.34; nt.links.new(edge.outputs[0],fm.inputs[0])
    mus=nt.nodes.new("ShaderNodeValToRGB"); mus.color_ramp.elements[0].color=(0.13,0.016,0.014,1); mus.color_ramp.elements[1].color=(0.34,0.05,0.04,1); nt.links.new(nz.outputs["Fac"],mus.inputs[0])
    fat=nt.nodes.new("ShaderNodeValToRGB"); fat.color_ramp.elements[0].color=(0.55,0.32,0.07,1); fat.color_ramp.elements[1].color=(0.86,0.64,0.24,1); nt.links.new(lob.outputs["Distance"],fat.inputs[0])
    cm=nt.nodes.new("ShaderNodeMix"); cm.data_type='RGBA'; nt.links.new(fm.outputs[0],cm.inputs[0]); nt.links.new(mus.outputs[0],cm.inputs[6]); nt.links.new(fat.outputs[0],cm.inputs[7]); nt.links.new(cm.outputs[2],b.inputs["Base Color"])
    wv=nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value=45; wv.inputs["Distortion"].default_value=9; wv.inputs["Detail"].default_value=6; wv.bands_direction='DIAGONAL'; nt.links.new(tc.outputs["Object"],wv.inputs[0])
    n3=nt.nodes.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value=60; n3.inputs["Detail"].default_value=12; nt.links.new(tc.outputs["Object"],n3.inputs[0])
    lm=nt.nodes.new("ShaderNodeMath"); lm.operation='MULTIPLY'; lm.inputs[1].default_value=0.6; nt.links.new(lob.outputs["Distance"],lm.inputs[0])
    hmix=nt.nodes.new("ShaderNodeMix"); hmix.data_type='FLOAT'; nt.links.new(fm.outputs[0],hmix.inputs[0]); nt.links.new(wv.outputs["Fac"],hmix.inputs[2]); nt.links.new(lm.outputs[0],hmix.inputs[3])
    ad=nt.nodes.new("ShaderNodeMath"); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=0.4; nt.links.new(n3.outputs["Fac"],ad.inputs[0]); nt.links.new(hmix.outputs[0],ad.inputs[2])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.25; bp.inputs["Distance"].default_value=0.01; nt.links.new(ad.outputs[0],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    fr=nt.nodes.new("ShaderNodeMapRange"); fr.inputs["To Min"].default_value=0.42; fr.inputs["To Max"].default_value=0.6; nt.links.new(fm.outputs[0],fr.inputs[0]); nt.links.new(fr.outputs[0],b.inputs["Roughness"])
    return m
def tube(name,pts,r,m,taper=None,parent=None,caps=True):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for i,(bp_,q) in enumerate(zip(sp.bezier_points,pts)):
        bp_.co=q; bp_.handle_left_type=bp_.handle_right_type='AUTO'
        if taper: bp_.radius=taper[i]
    cu.bevel_depth=r; cu.bevel_resolution=8; cu.resolution_u=16; cu.use_fill_caps=caps
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def heart(loc,scale=1.0,beat=0.0):
    # anterior view, built from anatomy references (Gray's Anatomy fig. 490 layout): apex down-left (+x,-z,-y), right ventricle forms most of the front,
    # right atrium + auricle on the viewer's left, aorta rising centrally and arching back to the left with 3 branches, pulmonary trunk in front of it.
    mb=bpy.data.metaballs.new("hb"); mb.resolution=0.03; mb.render_resolution=0.022; mb.threshold=0.6
    s=1+0.05*beat
    def el(co,r,sz,rot=None):
        e=mb.elements.new(); e.type='ELLIPSOID'; e.co=co; e.radius=r; e.size_x,e.size_y,e.size_z=sz
        if rot is not None: e.rotation=rot
        return e
    from mathutils import Quaternion
    base=Vector((-0.12,0.08,0.38)); apex=Vector((0.42,-0.18,-0.72)); ax=(apex-base); q=Vector((0,0,1)).rotation_difference(ax.normalized())
    for i in range(7):
        t=i/6; c=base+ax*t; r=0.64*(1-0.6*t**1.6)*s
        el(tuple(c),1.0,(r,r*0.85,r*0.9),q)
    el((-0.16,-0.3,0.02),1.0,(0.46*s,0.28*s,0.52*s),q)        # right ventricle bulge in front
    el((0.34,0.06,-0.12),1.0,(0.42*s,0.4*s,0.5*s),q)          # left ventricle, left border
    el((0.05,-0.32,0.48),1.0,(0.2,0.16,0.18))                 # RV outflow (conus) under the pulmonary trunk
    el((-0.62,0.02,0.42),1.0,(0.34,0.36,0.4))                 # right atrium
    el((-0.36,-0.3,0.6),1.0,(0.22,0.11,0.13),Quaternion((0,1,0),0.4))   # right auricle flap over the aortic root
    el((0.46,-0.06,0.58),1.0,(0.17,0.1,0.11),Quaternion((0,1,0),-0.5))  # left auricle beside the pulmonary trunk
    el((0.2,0.32,0.45),1.0,(0.4,0.3,0.28))                    # left atrium (back)
    o=bpy.data.objects.new("hbm",mb); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    h=bpy.data.objects.new("heart",me); bpy.context.collection.objects.link(h)
    for p in me.polygons: p.use_smooth=True
    sm=h.modifiers.new("sm","SMOOTH"); sm.iterations=10; sm.factor=0.9
    me.materials.append(heart_mat())
    art=pm("artm",(0.50,0.34,0.26),0.5,sss=0.35,sss_rad=(1.0,0.55,0.35),bumps=(('noise',30,0.12,None),('voro',90,0.05,None)))   # great-artery wall: cream with a pink cast
    ven=pm("venm",(0.13,0.07,0.17),0.45,sss=0.25,bumps=(('noise',30,0.1,None),))
    vas=pm("vasa",(0.45,0.06,0.05),0.45)
    AO=[(-0.05,0.05,0.42),(-0.02,0.04,0.8),(0.02,0.08,1.12),(0.16,0.2,1.32),(0.36,0.34,1.3),(0.5,0.45,1.05),(0.52,0.5,0.55)]
    ao=tube("ao",AO,0.15,art,taper=[1.18,1.05,1.0,0.97,0.93,0.88,0.84],parent=h)
    for i,(x,y,r) in enumerate(((0.02,0.12,0.075),(0.17,0.22,0.055),(0.31,0.3,0.06))):
        tube("br%d"%i,[(x,y,1.3),(x-0.03-0.02*i,y-0.01,1.55),(x-0.1+0.05*i,y,1.8),(x-0.16+0.1*i,y+0.02,2.05)],r,art,taper=[1.35,1.0,0.92,0.85],parent=h)
    tube("pt",[(0.05,-0.34,0.5),(0.12,-0.33,0.78),(0.24,-0.26,0.98),(0.32,-0.18,1.06)],0.13,art,taper=[1.15,1.0,1.0,0.95],parent=h)
    tube("lpa",[(0.32,-0.18,1.06),(0.5,-0.06,1.1),(0.68,0.08,1.04),(0.8,0.18,0.92)],0.085,art,taper=[1.0,0.95,0.9,0.85],parent=h)
    tube("rpa",[(0.3,-0.16,1.06),(0.12,0.08,1.1),(-0.22,0.22,1.06),(-0.5,0.26,1.0)],0.085,art,taper=[1.0,0.95,0.9,0.85],parent=h)
    tube("svc",[(-0.62,0.1,0.68),(-0.63,0.12,1.0),(-0.6,0.15,1.35),(-0.54,0.18,1.75)],0.12,ven,taper=[1.1,1.0,0.95,0.9],parent=h)
    rr2=random.Random(21)
    for k in range(7):      # tiny vessels on the aorta and pulmonary trunk walls
        t0=rr2.uniform(0.1,0.85); base=Vector(AO[1]).lerp(Vector(AO[3]),t0); ang=rr2.uniform(-1.2,1.2)
        pts=[tuple(base+Vector((math.sin(ang)*0.155,-math.cos(ang)*0.155,0))+Vector((0.012*j*math.cos(ang),0,0.05*j))) for j in range(5)]
        tube("vv",pts,0.006,vas,parent=h)
    bpy.context.view_layer.update()
    car=pm("cora",(0.42,0.05,0.04),0.45,sss=0.2); cvn=pm("corv",(0.17,0.07,0.24),0.45,sss=0.2)
    def on_surface(path,r,m,front=True,taper=True):
        pts=[]
        for q_ in path:
            ok,co,nr,_=h.closest_point_on_mesh(Vector(q_))
            if ok: pts.append(tuple(co+nr*r*0.6))
        if len(pts)>2: tube("cv",pts,r,m,taper=[1.0-0.55*i/len(pts) for i in range(len(pts))] if taper else None,parent=h)
    A=Vector(LAD[0]); B=Vector(LAD[1]); N=16
    lad=[tuple(A+(B-A)*(i/N)+Vector((0.02*math.sin(i*0.9),0,0))) for i in range(N+1)]
    on_surface(lad,0.024,car)                                                      # left anterior descending artery
    on_surface([tuple(Vector(p_)+Vector((0.06,0,0.01))) for p_ in lad[:13]],0.02,cvn)   # great cardiac vein beside it
    for i0,ang in ((4,0.5),(8,0.6),(11,0.7)):                                       # diagonal branches to the left ventricle
        P=Vector(lad[i0]); on_surface([tuple(P+Vector((0.07*k*math.cos(ang),0,-0.07*k*math.sin(ang)))) for k in range(7)],0.013,car)
    for i0 in (5,10):                                                               # small branches over the right ventricle
        P=Vector(lad[i0]); on_surface([tuple(P+Vector((-0.06*k,0,-0.03*k))) for k in range(6)],0.011,car)
    rca=[(-0.32+0.0*k,-0.5,0.34-0.06*k) if k<3 else (-0.32-0.07*(k-2),-0.45,0.16-0.05*(k-2)) for k in range(10)]
    on_surface(rca,0.022,car)                                                       # right coronary artery in the AV groove
    on_surface([(-0.55+0.08*k,-0.6,0.05-0.11*k) for k in range(7)],0.016,cvn)      # anterior cardiac vein over the right ventricle
    fmb=bpy.data.metaballs.new("fat"); fmb.resolution=0.025; fmb.render_resolution=0.018; fmb.threshold=0.6; rr3=random.Random(31)
    def lob(p,r):
        ok,co,nr,_=h.closest_point_on_mesh(Vector(p))
        if ok:
            e=fmb.elements.new(); e.co=tuple(co-nr*r*0.15); e.radius=r
    for k in range(120):     # AV groove ring, front half
        a_=math.pi*(0.15+0.7*k/120)+rr3.uniform(-0.02,0.02); lob((1.2*math.cos(a_)*-1,-1.2*math.sin(a_),0.37+rr3.uniform(-0.03,0.03)),rr3.uniform(0.045,0.075))
    for k in range(70):     # along the front groove, thinning toward the apex
        t_=k/70; P=Vector(LAD[0]).lerp(Vector(LAD[1]),t_*0.8); lob(tuple(P+Vector((rr3.uniform(-0.03,0.03),0,rr3.uniform(-0.02,0.02)))),rr3.uniform(0.04,0.065)*(1-0.45*t_))
    for k in range(0):     # around the roots of the great vessels
        a_=rr3.uniform(0,2*math.pi); lob((0.05+0.35*math.cos(a_),-0.2+0.25*math.sin(a_),0.55),rr3.uniform(0.06,0.1))
    fo=bpy.data.objects.new("fatm",fmb); bpy.context.collection.objects.link(fo); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    fme=bpy.data.meshes.new_from_object(fo.evaluated_get(dg)); bpy.data.objects.remove(fo)
    fat_=bpy.data.objects.new("fat",fme); bpy.context.collection.objects.link(fat_); fat_.parent=h
    for p_ in fme.polygons: p_.use_smooth=True
    fme.materials.append(pm("fatl",(0.78,0.50,0.10),0.5,sss=0.45,sss_rad=(1.0,0.7,0.3),bumps=(('voro',60,0.35,None),('noise',140,0.15,None))))
    h.location=loc; h.scale=(scale,scale,scale); h.rotation_euler=(0.05,0.0,0.12); return h
def chest():
    # inside the chest: lungs at both sides, ribs and the diaphragm, all soft and out of focus behind the heart
    lung=pm("lung",(0.42,0.17,0.17),0.65,sss=0.35,sss_rad=(1.0,0.4,0.3),bumps=(('voro',40,0.5,None),('noise',120,0.3,None)))
    for sx in (-1,1):
        mb=bpy.data.metaballs.new("lg"); mb.resolution=0.08
        for (x,y,z,r) in ((1.45,0.7,0.6,0.9),(1.4,0.9,-0.3,0.85),(1.25,0.8,1.3,0.6)):
            e=mb.elements.new(); e.co=(sx*x,y,z); e.radius=r
        o=bpy.data.objects.new("lgm",mb); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); L=bpy.data.objects.new("lung",me); bpy.context.collection.objects.link(L)
        for p in me.polygons: p.use_smooth=True
        me.materials.append(lung)
    bone=pm("rib",(0.2,0.12,0.09),0.6,bumps=(('noise',50,0.2,None),))
    for k in range(5):
        z=1.9-k*0.62
        tube("rib",[(-2.8,2.6,z+0.25),(-1.5,3.1,z),(0,3.3,z-0.1),(1.5,3.1,z),(2.8,2.6,z+0.25)],0.11,bone)
    dia=pm("dia",(0.36,0.06,0.05),0.6,bumps=(('noise',8,0.3,None),('voro',30,0.1,None)))
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=3.2); me=bpy.data.meshes.new("dia"); bm.to_mesh(me); bm.free()
    d=bpy.data.objects.new("dia",me); bpy.context.collection.objects.link(d); d.location=(0,0.6,-4.15); d.scale=(1.2,0.9,1.0)
    for p in me.polygons: p.use_smooth=True
    me.materials.append(dia)
def heart_nih_mat():
    # one scanned mesh, so regions come from shape: concave grooves -> yellow fat lobules, raised ridges -> coronary vessels,
    # the top (great vessels, local +Y) -> pale artery wall, the bottom tube (IVC) -> dark vein; muscle elsewhere
    m=heart_mat(); m.name="heartm_nih"; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    mus_=[n for n in nt.nodes if n.type=='VALTORGB' and abs(n.color_ramp.elements[0].color[0]-0.13)<1e-3][0]
    mus_.color_ramp.elements[0].color=(0.09,0.008,0.008,1); mus_.color_ramp.elements[1].color=(0.26,0.025,0.022,1)
    base=mus_.outputs[0]      # plain muscle (the sculpted heart's position-based fat bands don't fit this mesh)
    geo=nt.nodes.new("ShaderNodeNewGeometry"); tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sep.inputs[0])
    lob=nt.nodes.new("ShaderNodeTexVoronoi"); lob.inputs["Scale"].default_value=60; nt.links.new(tc.outputs["Object"],lob.inputs[0])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=18; nz.inputs["Detail"].default_value=8; nt.links.new(tc.outputs["Object"],nz.inputs[0])
    cav=nt.nodes.new("ShaderNodeMapRange"); cav.inputs["From Min"].default_value=float(os.environ.get("PC0","0.476")); cav.inputs["From Max"].default_value=float(os.environ.get("PC1","0.503")); cav.inputs["To Min"].default_value=1; cav.inputs["To Max"].default_value=0; nt.links.new(geo.outputs["Pointiness"],cav.inputs[0])
    fm=nt.nodes.new("ShaderNodeMath"); fm.operation='MULTIPLY'; nt.links.new(cav.outputs[0],fm.inputs[0])
    nm=nt.nodes.new("ShaderNodeMapRange"); nm.inputs["From Min"].default_value=0.3; nm.inputs["From Max"].default_value=0.55; nt.links.new(nz.outputs["Fac"],nm.inputs[0]); nt.links.new(nm.outputs[0],fm.inputs[1])
    rid=nt.nodes.new("ShaderNodeMapRange"); rid.inputs["From Min"].default_value=float(os.environ.get("PR0","0.53")); rid.inputs["From Max"].default_value=float(os.environ.get("PR1","0.57")); nt.links.new(geo.outputs["Pointiness"],rid.inputs[0])
    fat=nt.nodes.new("ShaderNodeValToRGB"); fat.color_ramp.elements[0].color=(0.40,0.24,0.07,1); fat.color_ramp.elements[1].color=(0.60,0.42,0.16,1); nt.links.new(lob.outputs["Distance"],fat.inputs[0])
    m1=nt.nodes.new("ShaderNodeMix"); m1.data_type='RGBA'; nt.links.new(fm.outputs[0],m1.inputs[0]); nt.links.new(base,m1.inputs[6]); nt.links.new(fat.outputs[0],m1.inputs[7])
    m2=nt.nodes.new("ShaderNodeMix"); m2.data_type='RGBA'; nt.links.new(rid.outputs[0],m2.inputs[0]); nt.links.new(m1.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(0.40,0.04,0.035,1)
    vy=nt.nodes.new("ShaderNodeMapRange"); vy.inputs["From Min"].default_value=0.2; vy.inputs["From Max"].default_value=0.3; nt.links.new(sep.outputs["Y"],vy.inputs[0])
    m3=nt.nodes.new("ShaderNodeMix"); m3.data_type='RGBA'; nt.links.new(vy.outputs[0],m3.inputs[0]); nt.links.new(m2.outputs[2],m3.inputs[6]); m3.inputs[7].default_value=(0.56,0.38,0.31,1)
    iv=nt.nodes.new("ShaderNodeMapRange"); iv.inputs["From Min"].default_value=-0.4; iv.inputs["From Max"].default_value=-0.45; nt.links.new(sep.outputs["Y"],iv.inputs[0])
    m4=nt.nodes.new("ShaderNodeMix"); m4.data_type='RGBA'; nt.links.new(iv.outputs[0],m4.inputs[0]); nt.links.new(m3.outputs[2],m4.inputs[6]); m4.inputs[7].default_value=(0.14,0.07,0.18,1)
    # superior vena cava (viewer's left of the aorta, local +Z) darker blue-purple
    zz=nt.nodes.new("ShaderNodeMapRange"); zz.inputs["From Min"].default_value=float(os.environ.get("SVZ0","0.1")); zz.inputs["From Max"].default_value=float(os.environ.get("SVZ1","0.14")); nt.links.new(sep.outputs["Z"],zz.inputs[0])
    sv=nt.nodes.new("ShaderNodeMath"); sv.operation='MULTIPLY'; nt.links.new(zz.outputs[0],sv.inputs[0]); nt.links.new(vy.outputs[0],sv.inputs[1])
    m5=nt.nodes.new("ShaderNodeMix"); m5.data_type='RGBA'; nt.links.new(sv.outputs[0],m5.inputs[0]); nt.links.new(m4.outputs[2],m5.inputs[6]); m5.inputs[7].default_value=(0.16,0.08,0.20,1)
    rn=nt.nodes.new("ShaderNodeTexNoise"); rn.inputs["Scale"].default_value=40; rn.inputs["Detail"].default_value=10; nt.links.new(tc.outputs["Object"],rn.inputs[0])
    rr_=nt.nodes.new("ShaderNodeMapRange"); rr_.inputs["To Min"].default_value=0.88; rr_.inputs["To Max"].default_value=1.08; nt.links.new(rn.outputs["Fac"],rr_.inputs[0])
    cx=nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(rr_.outputs[0],cx.inputs[0]); cx.inputs[1].default_value=0.92; cx.inputs[2].default_value=0.92
    m6=nt.nodes.new("ShaderNodeMix"); m6.data_type='RGBA'; m6.blend_type='MULTIPLY'; m6.inputs[0].default_value=1.0; nt.links.new(m5.outputs[2],m6.inputs[6]); nt.links.new(cx.outputs[0],m6.inputs[7])
    nt.links.new(m6.outputs[2],b.inputs["Base Color"])
    for n_ in nt.nodes:     # finer, irregular muscle-fibre relief instead of regular waves
        if n_.type=='TEX_WAVE': n_.inputs["Scale"].default_value=140; n_.inputs["Distortion"].default_value=18; n_.inputs["Detail"].default_value=12; n_.inputs["Detail Roughness"].default_value=0.7
        if n_.type=='BUMP': n_.inputs["Strength"].default_value=0.14
    b.inputs["Specular IOR Level"].default_value=0.3
    return m
def heart_nih(loc,scale=2.5,beat=0.0):
    # NIH 3D Print Exchange 3DPX-022787 "Human Heart 3d Model" (CC0, public domain). STL: local +Y = up (superior), local +X faces the viewer (anterior).
    bpy.ops.wm.stl_import(filepath=os.path.join(CD,'assets','heart_nih_22787.stl'))
    h=bpy.context.selected_objects[0]; h.name="heart"
    for p_ in h.data.polygons: p_.use_smooth=True
    h.data.materials.append(heart_nih_mat())
    k=scale*(1+0.04*beat); h.scale=(k,k,k); h.rotation_euler=(math.radians(90),0,math.radians(-90)+0.25); h.location=loc
    return h
def tissue_bg(r=16):
    o=sph((0,0,0),(r,r,r),None,48) if False else None
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=r); me=bpy.data.meshes.new("tis"); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("tis",me); bpy.context.collection.objects.link(o)
    m=bpy.data.materials.new("tism"); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tc=nt.nodes.new("ShaderNodeTexCoord"); nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=0.35; nz.inputs["Detail"].default_value=10; nz.inputs["Distortion"].default_value=2.0
    nt.links.new(tc.outputs["Object"],nz.inputs[0]); cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.05,0.004,0.004,1); cr.color_ramp.elements[1].color=(0.42,0.05,0.04,1)
    nt.links.new(nz.outputs["Fac"],cr.inputs[0]); em=nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value=0.6; nt.links.new(cr.outputs[0],em.inputs[0])
    out=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0],out.inputs[0]); me.materials.append(m)
    o.visible_shadow=False; return o
# ---------------- props ----------------
def fixn(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def shaker(loc,fill=0.6,cloud=0.0,lid=True):
    pl=pm("shk",(0.18,0.45,0.85),0.15,trans=0.55,ior=1.45,coat=0.7)
    b=fixn(lathe_m("shkb",[(0,0.0),(0,0.36),(0.03,0.39),(1.6,0.42),(1.62,0.39),(0.06,0.355),(0.05,0.0)],pl,loc=loc))
    if lid: fixn(lathe_m("shkl",[(1.58,0.0),(1.58,0.44),(1.9,0.45),(1.95,0.4),(2.05,0.18),(2.25,0.15),(2.27,0.0)],pm("lid",(0.08,0.09,0.1),0.35,coat=0.4),loc=loc))
    liq=pm("shkliq",(0.82,0.70,0.52),0.2,coat=0.5)
    cyl((loc[0],loc[1],loc[2]+0.06+fill*0.7),0.35,fill*1.4,liq)
    for k in range(9): box("tick%d"%k,(loc[0],loc[1]-0.415,loc[2]+0.2+k*0.15),(0.12 if k%2 else 0.2,0.004,0.012),mat("tk",(0.2,0.2,0.22),0.5))
    if cloud>0: grains((loc[0],loc[1],loc[2]+1.4),int(60*cloud),0.08,POWDER,seed=5,zr=(0,0.5),size=0.008)
def kitchen(cx=0,cy=0):
    stone=pm("stone",(0.78,0.76,0.72),0.35,coat=0.3,bumps=(('noise',8,0.05,None),('voro',30,0.04,None)))
    box("ctr",(cx,cy,-0.25),(40,14,0.5),stone,0.03)
    box("ctrf",(cx,cy-7.05,-2.5),(40,0.1,4.4),pm("cab",(0.30,0.42,0.38),0.45,coat=0.3),0.02)
    tile=bpy.data.materials.new("tile"); tile.use_nodes=True; nt=tile.node_tree; b=nt.nodes["Principled BSDF"]
    br=nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Color1"].default_value=(0.9,0.88,0.84,1); br.inputs["Color2"].default_value=(0.82,0.86,0.86,1); br.inputs["Mortar"].default_value=(0.55,0.53,0.5,1)
    br.inputs["Scale"].default_value=1.0; br.inputs["Mortar Size"].default_value=0.012; br.inputs["Brick Width"].default_value=0.6; br.inputs["Row Height"].default_value=0.3; br.offset=0.0
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(math.pi/2,0,0); mp.inputs["Scale"].default_value=(0.9,0.9,0.9)
    nt.links.new(tc.outputs["Object"],mp.inputs[0]); nt.links.new(mp.outputs[0],br.inputs[0]); nt.links.new(br.outputs["Color"],b.inputs["Base Color"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.3; nt.links.new(br.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.15; b.inputs["Coat Weight"].default_value=0.5
    w=box("wall",(cx,cy+6.0,6),(40,0.2,12),tile); return stone
def monitor(loc,u):
    body=pm("monb",(0.86,0.87,0.85),0.4,coat=0.3,bumps=(('noise',60,0.03,None),))
    box("mon",(loc[0],loc[1],loc[2]+1.3),(3.0,1.0,2.4),body,0.12)
    box("bez",(loc[0],loc[1]-0.5,loc[2]+1.42),(2.6,0.04,1.9),pm("bez",(0.03,0.035,0.04),0.3,coat=0.6),0.05)
    box("scr",(loc[0],loc[1]-0.525,loc[2]+1.42),(2.44,0.01,1.74),mat("scrm",(0.0,0.015,0.02),0.1,coat=1.0),0.0)
    box("foot",(loc[0],loc[1],loc[2]+0.06),(2.2,1.2,0.12),body,0.05)
    for k,(c,dx) in enumerate((((0.9,0.2,0.1),-0.9),((0.2,0.8,0.3),-0.6),((0.95,0.75,0.1),-0.3))):
        cyl((loc[0]+dx,loc[1]-0.52,loc[2]+0.3),0.07,0.04,mat("knb%d"%k,c,0.3,emit=c,es=1.5),rot=(math.pi/2,0,0))
    # ECG trace: fast beats, then flat (u>0.62)
    pts=[]; N=140; flat=eo((u-0.745)/0.08)   # flat from "והוא", red 0 on "לא שרד" (Levi: in sync with the words)
    for i in range(N):
        x=-1.1+2.2*i/N; ph=(i/N*6+u*8)%1.0
        y=0
        if 0.40<ph<0.44: y=0.35
        elif 0.44<ph<0.48: y=-0.22
        elif 0.55<ph<0.65: y=0.08*math.sin((ph-0.55)/0.1*math.pi)
        pts.append((loc[0]+x,loc[1]-0.535,loc[2]+1.55+y*(1-flat)))
    cu=bpy.data.curves.new("ecg",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    cu.bevel_depth=0.014; col=(0.15,1.0,0.35) if flat<0.5 else (1.0,0.25,0.2)
    o=bpy.data.objects.new("ecg",cu); bpy.context.collection.objects.link(o); o.data.materials.append(mat("ecgm",col,0.3,emit=col,es=6))
    bpm="0" if flat>0.5 else str(int(120+90*min(1,u/0.55)))
    digits(bpm,(loc[0]+0.55,loc[1]-0.54,loc[2]+1.06),0.34,col=col,rot=(math.pi/2,0,0),es=5,name="bpm")
    digits("♥" if False else "BPM",(loc[0]+0.55,loc[1]-0.54,loc[2]+0.81),0.14,col=col,rot=(math.pi/2,0,0),es=3,name="bpml")
    cu=bpy.data.curves.new("cab",'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    for bp_,q in zip(sp.bezier_points,[(loc[0]+1.4,loc[1]+0.2,loc[2]+0.5),(loc[0]+2.4,loc[1]-0.5,0.03),(loc[0]+3.5,loc[1]-1.8,0.03)]):
        bp_.co=q; bp_.handle_left_type=bp_.handle_right_type='AUTO'
    cu.bevel_depth=0.03; o=bpy.data.objects.new("cab",cu); bpy.context.collection.objects.link(o); o.data.materials.append(mat("cabm",(0.85,0.85,0.82),0.5))
def can(loc,rz=0.0,col=(0.1,0.35,0.85)):
    al=pm("al",(0.85,0.86,0.88),0.2,bumps=(('noise',300,0.02,None),)); al.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=1.0
    lathe_m("canb",[(0,0.0),(0,0.26),(0.06,0.32),(0.12,0.33),(1.5,0.33),(1.6,0.29),(1.66,0.28),(1.67,0.25),(1.64,0.24)],al,loc=loc,rot=(0,0,rz))
    sl=bpy.data.materials.new("sleeve"); sl.use_nodes=True; nt=sl.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value=0.6; b.inputs["Roughness"].default_value=0.25; b.inputs["Coat Weight"].default_value=0.7
    tc=nt.nodes.new("ShaderNodeTexCoord"); wv=nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value=1.2; wv.inputs["Distortion"].default_value=6; wv.wave_profile='SAW'
    nt.links.new(tc.outputs["Object"],wv.inputs[0]); cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(*col,1); cr.color_ramp.elements[1].color=(0.9,0.92,0.95,1); cr.color_ramp.elements[1].position=0.75
    nt.links.new(wv.outputs["Fac"],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs["Base Color"])
    lathe_m("canl",[(0.2,0.334),(1.42,0.334)],sl,loc=loc,rot=(0,0,rz))
    box("tab",(loc[0]+0.06,loc[1],loc[2]+1.665),(0.22,0.1,0.01),al,0.004)
# ---------------- scenes ----------------
if SCN in (1,11):     # hook: a steaming mug on the desk; 5 / 50 / 100 pop up one after another (11: loop, closer)
    desk(); lights(); desk_props(skip=('mug',))
    mug((0,0,0),rz=0.5); steam((0,0,0.85),phase=U,dens=1.7)
    if SCN==1:
        NT=[float(v) for v in os.environ.get('NUMT','0.12,0.32,0.52').split(',')]
        for i,(t,x) in enumerate(((NT[0],-0.8),(NT[1],-0.05),(NT[2],0.82))):
            a=eo((U-t+0.02)/0.08)
            if a>0: digits(("5","50","100")[i],(x,-0.3,2.05+0.12*math.sin(a*math.pi)+(0.18 if i==1 else 0)),0.34*a,rot=(math.radians(78),0,0))
        cp=lerp((0.0,-4.9,2.3),(0.0,-4.2,2.0),eo(U)); camera(cp,(0,0,1.15),lens=34,fstop=6)
    else:
        cp=lerp((1.8,-2.6,1.6),(1.2,-2.0,1.35),eo(U)); camera(cp,(0,0,0.7),lens=40,fstop=3.5)
elif SCN==2:          # a pyramid of ~100 mugs builds up, camera rises with it
    desk(w=48,dd=30); lights(1.2)
    n_on=int(105*min(1,0.15+U)); k=0; rows=14
    for r in range(rows):
        cnt=rows-r
        for c_ in range(cnt):
            if k<n_on: mug(((c_-(cnt-1)/2)*0.8,0.0,r*0.94),rz=random.uniform(-0.6,0.6))
            k+=1
    top=min(rows,int(n_on/7)+1)*0.94
    cp=lerp((2.5,-12.0,2.0),(2.5,-14.5,9.0),eo(U)); camera(cp,(0,0,lerp((2.0,),(6.5,),eo(U))[0]),lens=32,fstop=11)
elif SCN==3:          # the pyramid falls: mugs tumble through the air, some already on the desk
    desk(w=48,dd=30); lights(1.2); rr=random.Random(9); k=0
    for r in range(14):
        cnt=14-r
        for c_ in range(cnt):
            x0=(c_-(cnt-1)/2)*0.8; z0=r*0.94; fall=eo(U*1.2-r*0.02)
            z=max(0,z0*(1-fall*fall)+rr.uniform(-0.2,0.2)*fall); x=x0+rr.uniform(-2.5,2.5)*fall; y=rr.uniform(-2.0,1.5)*fall
            ang=(rr.uniform(-2.5,2.5)*fall,rr.uniform(-2.5,2.5)*fall,rr.uniform(-1,1))
            if z<0.4 and fall>0.6: z=0.0; ang=(math.pi/2 if rr.random()<0.5 else 0,0,rr.uniform(-3,3)); z=0.385 if ang[0] else 0.0
            mug((x,y,z),rot=ang)
    cp=lerp((3.5,-13.0,4.5),(2.0,-10.0,3.0),eo(U)); camera(cp,(0,0,2.8),lens=32,fstop=11)
elif SCN in (4,14,12):   # a teaspoon of caffeine powder; it bursts into 28 mugs around it (14: half teaspoon, 12: the full spoon, slow mysterious push-in)
    desk(); lights(); desk_props(skip=('mug','book'))
    if SCN==4:
        sp_=spoon((-0.3,0.3,0),rz=0.2,fill=1.0); sp_.scale=(2.6,2.6,2.6)
        a=eo((U-0.25)/0.35)
        for k in range(28):
            ang=k/28*2*math.pi+0.1; rad=1.0+1.9*a+(0.5 if k%2 else 0)*a
            if a>0.02: mug((rad*math.cos(ang),rad*math.sin(ang)+0.4,0),rz=ang+math.pi)
        if 0.1<a<0.9: grains((0,0,0.2),int(160*(1-a)),0.4+1.2*a,POWDER,seed=2,zr=(0,0.8),size=0.016)
        cp=lerp((0,-1.8,2.2),(0,-4.2,6.0),eo(U)); camera(cp,(0,0.45,0.1),lens=30,fstop=8)
    elif SCN==12:
        W.node_tree.nodes["Background"].inputs[1].default_value=0.2
        spoon((0.0,0,0),rz=0.2,fill=1.0)
        cp=lerp((-0.6,-1.9,1.3),(0.05,-1.3,0.8),eo(U)); camera(cp,(0.25,0,0.1),lens=46,fstop=3.0)
    else:
        spoon((0.0,0,0),rz=0.2,fill=0.45)
        cp=lerp((0.25,-1.7,0.95),(0.1,-1.35,0.75),eo(U)); camera(cp,(0.25,0,0.08),lens=44,fstop=3.5)
elif SCN==5:          # inside the body: the heart beats faster and faster
    W.node_tree.nodes["Background"].inputs[1].default_value=0.0
    tissue_bg(); beat=abs(math.sin(U*math.pi*(3+10*U)))
    for o_ in bpy.data.objects:
        if o_.name.startswith("tis"):
            for m_ in o_.data.materials: m_.node_tree.nodes["Emission"].inputs[1].default_value=0.32
    dia=pm("dia",(0.36,0.06,0.05),0.6,sss=0.2,bumps=(('noise',8,0.3,None),('voro',30,0.1,None)))
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=32,radius=3.2); me_=bpy.data.meshes.new("dia"); bm.to_mesh(me_); bm.free()
    d_=bpy.data.objects.new("dia",me_); bpy.context.collection.objects.link(d_); d_.location=(0.2,0.6,-3.96); d_.scale=(1.3,1.0,1.0)
    for p_ in me_.polygons: p_.use_smooth=True
    me_.materials.append(dia)
    (heart_nih((0.0,0.0,0.15),2.5,beat) if os.environ.get('HEARTV','nih')=='nih' else heart((0,0,0),1.0,beat))
    l=light('AREA',(-3,-4,3),900,(1,0.85,0.75),size=3); aim(l,(0,0,0.3))
    l=light('AREA',(3,-2,1),350,(0.7,0.8,1.0),size=3); aim(l,(0,0,0.3))
    l=light("POINT",(0,1.6,0.9),150,(1,0.5,0.4)); 
    ang=math.radians(-38+70*eo(U)); rad=5.2-0.6*eo(U); cp=(math.sin(ang)*rad,-math.cos(ang)*rad,0.3+0.8*eo(U)); camera(cp,(0.05,0,0.55),lens=44,fstop=2.8)
elif SCN==6:          # kitchen: an oversized scoop of powder tips into an open shaker; dumbbells and a powder tub tell "fitness coach"
    kitchen(); lights(1.0)
    shaker((0,0.5,0),fill=0.55,lid=False)
    fixn(lathe_m("shkl2",[(0.0,0.0),(0.0,0.44),(0.32,0.45),(0.37,0.4),(0.47,0.18),(0.67,0.15),(0.69,0.0)],pm("lid",(0.08,0.09,0.1),0.35,coat=0.4),loc=(1.15,-0.1,0)))
    tilt=lerp((-0.1,),(-0.6,),eo((U-0.05)/0.45))[0]
    sp_=spoon((0,0,0),fill=1.0); sp_.scale=(1.35,1.35,1.35)
    for c_ in sp_.children:
        if c_.type=='CURVE': c_.data.bevel_depth=0.045; sp_.location=(-0.05,0.5,1.72); sp_.rotation_euler=(0,tilt,0.0)
    pc=eo((U-0.25)/0.3)
    if pc>0: grains((0,0.5,1.25),int(220*pc),0.06,POWDER,seed=6,zr=(0.0,0.55),size=0.011)
    tub=pm("tub",(0.93,0.93,0.92),0.3,coat=0.5); lathe_m("tubb",[(0,0.0),(0,0.55),(1.15,0.55),(1.15,0.0)],tub,loc=(-1.5,1.4,0)); lathe_m("tubl",[(1.12,0.0),(1.12,0.58),(1.3,0.58),(1.3,0.0)],pm("tubl",(0.06,0.06,0.07),0.4),loc=(-1.5,1.4,0))
    iron=pm("iron",(0.08,0.085,0.09),0.35,coat=0.3,bumps=(('noise',80,0.08,None),)); chrome=STEEL
    for k,(x,y) in enumerate(((1.6,1.2),(2.4,1.6))):
        cyl((x,y,0.2),0.035,0.9,chrome,rot=(0,math.pi/2,0.3))
        for dx in (-0.36,0.36): cyl((x+dx*math.cos(0.3),y+dx*math.sin(0.3),0.2),0.2,0.16,iron,rot=(0,math.pi/2,0.3),seg=6)
    cp=lerp((-1.5,-4.8,2.6),(-1.0,-4.1,2.3),eo(U)); camera(cp,(0.3,0.6,1.05),lens=34,fstop=6)
elif SCN==7:          # behind the shaker, shelves fill with 200 mugs
    kitchen(); lights(1.3)
    shaker((0,-2.5,0),fill=0.85)
    wood=_wood("shelf",(0.70,0.40,0.18),3,'X',2.0)
    n_on=int(200*eo(U*1.3)); k=0
    for r in range(10):
        z=0.4+r*1.12; box("shf%d"%r,(0,5.4,z-0.05),(17.0,1.0,0.1),wood,0.02)
        for c_ in range(20):
            if k<n_on: mug(((c_-9.5)*0.82,5.4,z),rz=-0.3+random.uniform(-0.3,0.3))
            k+=1
    for x in (-8.6,8.6): box("sup",(x,5.4,5.6),(0.15,1.0,11.4),wood,0.02)
    cp=lerp((0.4,-6.0,1.4),(0.0,-11.0,4.2),eo(U)); camera(cp,lerp((0,-2.5,1.0),(0,2.0,5.2),eo(U)),lens=34,fstop=6)
elif SCN==8:          # heart-rate monitor: the line races, then goes flat
    desk(); lights(0.9); monitor((0,0.6,0),U)
    cp=lerp((-0.8,-4.4,1.9),(-0.1,-3.6,1.6),eo(U)); camera(cp,(0.12,0.1,1.4),lens=38,fstop=6)
elif SCN==9:          # 4 mugs in a row, each gets a green check
    desk(); lights(); desk_props(skip=('mug','book'))
    for i in range(4):
        x=(i-1.5)*1.05; mug((x,0,0),rz=0.6); a=eo((U-0.15-0.12*i)/0.12); check3d((x,-0.1,1.4),0.36*a,a)
    cp=lerp((0.6,-6.8,2.2),(0,-6.0,1.9),eo(U)); camera(cp,(0,0,0.85),lens=30,fstop=8)
elif SCN==10:         # a big energy can next to two mugs; then three cans and a meter that passes the red line
    desk(); lights(); desk_props(skip=('mug','book'))
    if U<0.5:
        can((-0.75,0,0)); mug((0.35,0.1,0),rz=0.4); mug((1.25,0.1,0),rz=0.7)
        cp=lerp((0.2,-5.6,1.6),(0.25,-4.9,1.4),eo(U*2)); camera(cp,(0.25,0,0.85),lens=32,fstop=7)
    else:
        u2=(U-0.5)*2
        for i,x in enumerate((-1.6,-0.85,-0.1)):
            if u2>i*0.2: can((x,0,0),rz=i,col=((0.1,0.35,0.85),(0.85,0.2,0.1),(0.1,0.6,0.3))[i])
        box("plate",(1.3,0.1,1.35),(0.8,0.12,2.7),mat("plt",(0.92,0.92,0.9),0.5,coat=0.3),0.04)
        box("tbase",(1.3,0.1,0.06),(1.0,0.6,0.12),mat("tb",(0.15,0.15,0.17),0.4,coat=0.4),0.04)
        box("slot",(1.3,0.035,1.35),(0.34,0.01,2.4),mat("slt",(0.12,0.12,0.13),0.4),0.0)
        for k in range(11): box("tk%d"%k,(1.3+0.3,0.03,0.18+k*0.24),(0.1,0.01,0.02),mat("tkm",(0.15,0.15,0.17),0.5))
        lvl=min(1.0,0.15+u2*1.0); hh=2.36*lvl
        box("bar",(1.3,0.025,0.17+hh/2),(0.3,0.02,hh),mat("lv",(1.0,0.7,0.1) if lvl<0.84 else (1.0,0.15,0.08),0.3,emit=(1.0,0.6,0.1) if lvl<0.84 else (1.0,0.15,0.08),es=2.0),0.0)
        box("redline",(1.3,0.0,0.17+2.36*0.84),(0.9,0.04,0.05),mat("rl",(1,0.1,0.08),0.3,emit=(1,0.1,0.08),es=4))
        cp=lerp((0.3,-7.2,1.9),(0.1,-6.4,1.7),eo(u2)); camera(cp,(-0.15,0,1.15),lens=30,fstop=8)
GLOSS_OK=("heartm","heartm_nih","coffee","steamm","shk","shkliq","ecgm","bpmm","bpmlm","lv","rl","scrm","bez","dome","tism","knb","chk","num","pop","tube","plt","slt","tkm")
def finish():
    # Levi 14.12 (skill round E): no smooth shiny CG. Rough, no coat, low specular, colour/dirt/roughness variation and a fine bump in Generated coords.
    for m in list(bpy.data.materials):
        if not m.use_nodes or any(m.name.startswith(g) for g in GLOSS_OK) or m.name.startswith("pl"): continue
        nt=m.node_tree; b=nt.nodes.get("Principled BSDF")
        if b is None: continue
        if b.inputs["Transmission Weight"].default_value>0.3 or b.inputs["Emission Strength"].default_value>0.5: continue
        met=b.inputs["Metallic"].default_value>0.5; rmin=0.38 if met else 0.6
        b.inputs["Coat Weight"].default_value=0.0; b.inputs["Specular IOR Level"].default_value=0.28
        tc=nt.nodes.new("ShaderNodeTexCoord")
        if b.inputs["Roughness"].is_linked:
            src=b.inputs["Roughness"].links[0].from_socket; mxn=nt.nodes.new("ShaderNodeMath"); mxn.operation='MAXIMUM'; mxn.inputs[1].default_value=rmin
            nt.links.new(src,mxn.inputs[0]); nt.links.new(mxn.outputs[0],b.inputs["Roughness"])
        else:
            r0=max(rmin,b.inputs["Roughness"].default_value); rn=nt.nodes.new("ShaderNodeTexNoise"); rn.inputs["Scale"].default_value=9; rn.inputs["Detail"].default_value=8
            nt.links.new(tc.outputs["Generated"],rn.inputs[0]); rm=nt.nodes.new("ShaderNodeMapRange"); rm.inputs["To Min"].default_value=r0*0.9; rm.inputs["To Max"].default_value=min(1.0,r0*1.25)
            nt.links.new(rn.outputs["Fac"],rm.inputs[0]); nt.links.new(rm.outputs[0],b.inputs["Roughness"])
        bc=b.inputs["Base Color"]; src=bc.links[0].from_socket if bc.is_linked else None
        cv=nt.nodes.new("ShaderNodeTexNoise"); cv.inputs["Scale"].default_value=4; cv.inputs["Detail"].default_value=8; nt.links.new(tc.outputs["Generated"],cv.inputs[0])
        cvr=nt.nodes.new("ShaderNodeMapRange"); cvr.inputs["To Min"].default_value=0.86; cvr.inputs["To Max"].default_value=1.06; nt.links.new(cv.outputs["Fac"],cvr.inputs[0])
        dn=nt.nodes.new("ShaderNodeTexNoise"); dn.inputs["Scale"].default_value=22; dn.inputs["Detail"].default_value=12; nt.links.new(tc.outputs["Generated"],dn.inputs[0])
        dr=nt.nodes.new("ShaderNodeMapRange"); dr.inputs["From Min"].default_value=0.58; dr.inputs["From Max"].default_value=0.75; dr.inputs["To Min"].default_value=1.0; dr.inputs["To Max"].default_value=0.8; nt.links.new(dn.outputs["Fac"],dr.inputs[0])
        f=nt.nodes.new("ShaderNodeMath"); f.operation='MULTIPLY'; nt.links.new(cvr.outputs[0],f.inputs[0]); nt.links.new(dr.outputs[0],f.inputs[1])
        mxc=nt.nodes.new("ShaderNodeMix"); mxc.data_type='RGBA'; mxc.blend_type='MULTIPLY'; mxc.inputs[0].default_value=1.0
        if src: nt.links.new(src,mxc.inputs[6])
        else: mxc.inputs[6].default_value=bc.default_value
        cf=nt.nodes.new("ShaderNodeCombineXYZ"); [nt.links.new(f.outputs[0],cf.inputs[k]) for k in range(3)]; nt.links.new(cf.outputs[0],mxc.inputs[7]); nt.links.new(mxc.outputs[2],bc)
        bn=b.inputs["Normal"]; nsrc=bn.links[0].from_socket if bn.is_linked else None
        bz=nt.nodes.new("ShaderNodeTexNoise"); bz.inputs["Scale"].default_value=60; bz.inputs["Detail"].default_value=10; nt.links.new(tc.outputs["Generated"],bz.inputs[0])
        bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.12; bp.inputs["Distance"].default_value=0.01; nt.links.new(bz.outputs["Fac"],bp.inputs["Height"])
        if nsrc: nt.links.new(nsrc,bp.inputs["Normal"])
        nt.links.new(bp.outputs["Normal"],bn)
def beans(n,cx=0,cy=0,rmin=1.3,rmax=3.2,seed=3):
    rr=random.Random(seed); bm_=pm("bean",(0.16,0.07,0.03),0.55,bumps=(('noise',80,0.2,None),)); cr_=mat("crease",(0.03,0.015,0.008),0.8)
    for k in range(n):
        a=rr.uniform(0,2*math.pi); d=rr.uniform(rmin,rmax); x=cx+d*math.cos(a); y=cy+d*math.sin(a)*0.8; rz=rr.uniform(0,6.3)
        o=sph((x,y,0.035),(0.06,0.045,0.035),bm_,16); o.rotation_euler=(0,0,rz)
        c=box("cr",(x,y,0.069),(0.1,0.006,0.004),cr_,0.0,rot=(0,0,rz))
def sugar(n,cx,cy,seed=5):
    rr=random.Random(seed); sm_=pm("sugar",(0.93,0.92,0.9),0.9,bumps=(('voro',300,0.6,None),('noise',900,0.4,None)))
    for k in range(n): box("sg",(cx+rr.uniform(-0.25,0.25),cy+rr.uniform(-0.2,0.2),0.08 if k<3 else 0.24),(0.16,0.16,0.16),sm_,0.012,rot=(0,0,rr.uniform(0,1.5)))
if SCN in (1,11,4,14,9,10): beans(26,0.3,0.4,seed=SCN); sugar(4,-1.6,0.9)
if SCN in (6,7):
    box("towel",(1.8,-0.8,0.04),(1.2,0.7,0.08),pm("towel",(0.75,0.3,0.25),0.9,bumps=(('voro',90,0.4,None),('noise',200,0.3,None))),0.03,rot=(0,0,0.2))
finish()
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 35,fstop=8)
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=float(os.environ.get('AT','0.08'))
if os.environ.get('LITE','1')!='0':   # Levi approved 14.12: saving render by default (LITE=0, AT=0.05 for the old look)
    S.cycles.max_bounces=6; S.cycles.transmission_bounces=4; S.cycles.glossy_bounces=3; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
if OUT.lower().endswith((".jpg",".jpeg")): S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
