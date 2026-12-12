# Solar water heater film ("איך המים עולים לבד לדוד, בלי שום משאבה?") on the signature set (giant wooden table, pine backdrop).
# SCN selects the scene, TS (0..1) moves things inside it. A small concrete roof sits on the table; the heater stands on it.
# Thermosiphon: 2 flat collectors tilted 35 deg facing -Y, horizontal tank ABOVE their top edge (bottom of tank ~0.7 above collector top).
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'..','maglev','scenes_t.py')).read().split("\nZF0,ZF1=5.4,6.4")[0])
import numpy as np
from mathutils import Matrix
S.view_settings.exposure=-0.85
S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.03; S.cycles.sample_clamp_indirect=4.0
S.cycles.max_bounces=8; S.cycles.diffuse_bounces=3; S.cycles.glossy_bounces=4; S.cycles.transmission_bounces=6
SC=int(os.environ.get("SCN","1")); T=float(os.environ.get("TS","0.5")); FR=int(os.environ.get("FR","0"))
# keep the table props but move them away from the roof footprint
for _o in list(bpy.data.objects):
    if _o.type in ('MESH','CURVE') and _o.data.materials and _o.data.materials[0] and _o.data.materials[0].name.split('.')[0] in ('scr','scr2','pen','wd','coin','clip','eras','pp','rub','shav'): bpy.data.objects.remove(_o,do_unlink=True)   # loose scale props read as stray objects next to the roof
R=random.Random(7)
def sm(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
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
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=0.08; bm_.inputs["Distance"].default_value=0.01; nt.links.new(n.outputs["Fac"],bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],b.inputs["Normal"])
    return m
def enamel(name,col=(0.62,0.6,0.56),dirt=0.22):
    """painted steel with soft weathering: large blotches darker toward the bottom, fine orange-peel bump"""
    m,nt,b=nodes_mat(name); tc=nt.nodes.new("ShaderNodeTexCoord")
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=260; n.inputs["Detail"].default_value=3; nt.links.new(tc.outputs["Object"],n.inputs["Vector"])
    n2=nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=1.1; n2.inputs["Detail"].default_value=7; nt.links.new(tc.outputs["Object"],n2.inputs["Vector"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.38; cr.color_ramp.elements[0].color=(col[0]*(1-dirt),col[1]*(1-dirt*1.1),col[2]*(1-dirt*1.5),1); cr.color_ramp.elements[1].color=(*col,1); nt.links.new(n2.outputs["Fac"],cr.inputs[0])
    nt.links.new(cr.outputs["Color"],b.inputs["Base Color"])
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=0.05; nt.links.new(n.outputs["Fac"],bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.34; b.inputs["Coat Weight"].default_value=0.45; b.inputs["Coat Roughness"].default_value=0.18
    return m
def glass(name,col=(0.9,0.93,0.95),rough=0.03,ior=1.5):
    m,nt,b=nodes_mat(name); b.inputs["Base Color"].default_value=(*col,1); b.inputs["Transmission Weight"].default_value=1.0; b.inputs["Roughness"].default_value=rough; b.inputs["IOR"].default_value=ior; return m
def emit(name,col,es):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=es
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0],o.inputs[0]); return m
def emit_fade(name,col,es,alpha=0.85):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=es
    t=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value=alpha
    nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2])
    o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0],o.inputs[0]); return m
def concrete(name,col=(0.36,0.34,0.31),joints=False,cracks=False):
    """weathered roof concrete: big damp stains, fine aggregate, hairline cracks, optional expansion-joint grid"""
    m,nt,b=nodes_mat(name); tc=nt.nodes.new("ShaderNodeTexCoord")
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=0.35; n.inputs["Detail"].default_value=8; n.inputs["Roughness"].default_value=0.65; nt.links.new(tc.outputs["Object"],n.inputs["Vector"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.35; cr.color_ramp.elements[0].color=(col[0]*0.55,col[1]*0.55,col[2]*0.52,1); cr.color_ramp.elements[1].position=0.7; cr.color_ramp.elements[1].color=(*col,1)
    nt.links.new(n.outputs["Fac"],cr.inputs[0])
    ag=nt.nodes.new("ShaderNodeTexNoise"); ag.inputs["Scale"].default_value=60; ag.inputs["Detail"].default_value=4; nt.links.new(tc.outputs["Object"],ag.inputs["Vector"])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='OVERLAY'; mx.inputs[0].default_value=0.35; nt.links.new(cr.outputs["Color"],mx.inputs[6]); nt.links.new(ag.outputs["Color"],mx.inputs[7])
    out=mx.outputs[2]
    ck=nt.nodes.new("ShaderNodeTexVoronoi"); ck.feature='DISTANCE_TO_EDGE'; ck.inputs["Scale"].default_value=0.22; nt.links.new(tc.outputs["Object"],ck.inputs["Vector"])
    cm0=nt.nodes.new("ShaderNodeMath"); cm0.operation='LESS_THAN'; cm0.inputs[1].default_value=0.0035 if cracks else -1.0; nt.links.new(ck.outputs["Distance"],cm0.inputs[0])
    msk=nt.nodes.new("ShaderNodeTexNoise"); msk.inputs["Scale"].default_value=0.5; nt.links.new(tc.outputs["Object"],msk.inputs["Vector"])
    mg=nt.nodes.new("ShaderNodeMath"); mg.operation='GREATER_THAN'; mg.inputs[1].default_value=0.58; nt.links.new(msk.outputs["Fac"],mg.inputs[0])
    cm=nt.nodes.new("ShaderNodeMath"); cm.operation='MULTIPLY'; nt.links.new(cm0.outputs[0],cm.inputs[0]); nt.links.new(mg.outputs[0],cm.inputs[1])     # sparse hairline cracks only in a few areas
    hgt=nt.nodes.new("ShaderNodeMath"); hgt.operation='MULTIPLY_ADD'; hgt.inputs[1].default_value=-1.0; nt.links.new(cm.outputs[0],hgt.inputs[0]); nt.links.new(ag.outputs["Fac"],hgt.inputs[2])
    if joints:
        bk=nt.nodes.new("ShaderNodeTexBrick"); bk.inputs["Scale"].default_value=0.16; bk.inputs["Mortar Size"].default_value=0.012; bk.offset=0.0
        bk.inputs["Color1"].default_value=(1,1,1,1); bk.inputs["Color2"].default_value=(1,1,1,1); bk.inputs["Mortar"].default_value=(0,0,0,1); nt.links.new(tc.outputs["Object"],bk.inputs["Vector"])
        jm=nt.nodes.new("ShaderNodeMix"); jm.data_type='RGBA'; jm.blend_type='MULTIPLY'; jm.inputs[0].default_value=0.35; nt.links.new(out,jm.inputs[6]); nt.links.new(bk.outputs["Color"],jm.inputs[7]); out=jm.outputs[2]
        h2=nt.nodes.new("ShaderNodeMath"); h2.operation='ADD'; nt.links.new(hgt.outputs[0],h2.inputs[0]); nt.links.new(bk.outputs["Fac"],h2.inputs[1]); hgt=h2
    cm2=nt.nodes.new("ShaderNodeMix"); cm2.data_type='RGBA'; cm2.inputs[0].default_value=1.0; nt.links.new(cm.outputs[0],cm2.inputs[0]); nt.links.new(out,cm2.inputs[6]); cm2.inputs[7].default_value=(col[0]*0.45,col[1]*0.43,col[2]*0.4,1)
    nt.links.new(cm2.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.9
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=0.45; bm_.inputs["Distance"].default_value=0.05; nt.links.new(hgt.outputs[0],bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],b.inputs["Normal"])
    return m
alu=brushed("alu",(0.62,0.63,0.65),0.28,'Y')
tankM=enamel("tank",(0.6,0.59,0.56),0.16)
capM=enamel("cap",(0.6,0.15,0.02),0.22)
cutM=mat("cutedge",(0.85,0.32,0.07),0.45,coat=0.3,noise=0.05,nscale=80)      # orange cut face of the opened shell
insul=mat("insul",(0.93,0.86,0.5),0.9,noise=0.5,nscale=60)                    # yellow foam between shell and inner tank
def absorber_mat():
    """selective coating: deep blue-black, satin, faint fin lines along the slope, slight mottling"""
    m,nt,b=nodes_mat("absorb"); tc=nt.nodes.new("ShaderNodeTexCoord")
    wv=nt.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='X'; wv.inputs["Scale"].default_value=9.0; wv.inputs["Distortion"].default_value=0.3; nt.links.new(tc.outputs["Object"],wv.inputs["Vector"])
    mo=nt.nodes.new("ShaderNodeTexNoise"); mo.inputs["Scale"].default_value=3.0; nt.links.new(tc.outputs["Object"],mo.inputs["Vector"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.012,0.018,0.04,1); cr.color_ramp.elements[1].color=(0.03,0.05,0.1,1); nt.links.new(mo.outputs["Fac"],cr.inputs[0])
    nt.links.new(cr.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.38; b.inputs["Metallic"].default_value=0.4
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=0.15; nt.links.new(wv.outputs["Fac"],bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],b.inputs["Normal"])
    return m
absorb=absorber_mat()
backM=mat("backsheet",(0.24,0.24,0.25),0.5,metal=0.6,noise=0.06,nscale=90)
glassC=glass("cover",(0.9,0.95,0.97),0.006)
foam=mat("foam",(0.03,0.03,0.035),0.75,noise=0.25,nscale=110)                 # black pipe insulation
pipeG=glass("pipeG",(0.92,0.96,0.98),0.02)
copper=mat("cuP",(0.95,0.45,0.2),0.25,metal=1.0,noise=0.12,nscale=120)
roofM=concrete("roof",(0.4,0.35,0.28),True,True); capR=concrete("coping",(0.47,0.42,0.34)); plaster=concrete("plaster",(0.5,0.44,0.35))
orangeP=mat("orangeP",(0.55,0.13,0.015),0.42,coat=0.35,noise=0.06,nscale=220)
blackS=mat("blackS",(0.025,0.025,0.028),0.5,metal=0.35,coat=0.2,noise=0.12,nscale=160)
brass=mat("brass",(0.78,0.55,0.2),0.3,metal=1.0,noise=0.1,nscale=200)
pvc=mat("pvc",(0.62,0.61,0.58),0.35,coat=0.4,noise=0.02,nscale=300)
tarM=mat("tar",(0.06,0.055,0.05),0.8,noise=0.3,nscale=50)
whiteP=mat("wp",(0.46,0.44,0.4),0.4,coat=0.3,noise=0.03,nscale=200)
darkP=mat("dp",(0.05,0.05,0.055),0.45,coat=0.3)
potM=mat("pot",(0.45,0.16,0.06),0.75,noise=0.2,nscale=40)
leafM=[mat("lf%d"%i,c,0.55,coat=0.2,noise=0.1,nscale=60) for i,c in enumerate([(0.05,0.2,0.04),(0.08,0.28,0.05),(0.04,0.16,0.05)])]
soilM=mat("soil",(0.06,0.04,0.025),0.95,noise=0.4,nscale=80)
BLUE=(0.03,0.22,0.95); ORNG=(1.0,0.32,0.03); MIDW=(0.62,0.6,0.5)
def coll_mat():
    m,nt,b=nodes_mat("coll"); tc=nt.nodes.new("ShaderNodeTexCoord")
    wv=nt.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='X'; wv.inputs["Scale"].default_value=1.6; nt.links.new(tc.outputs["Object"],wv.inputs["Vector"])
    st=nt.nodes.new("ShaderNodeMath"); st.operation='GREATER_THAN'; st.inputs[1].default_value=0.8; nt.links.new(wv.outputs["Fac"],st.inputs[0])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; nt.links.new(st.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(0.015,0.022,0.05,1); mx.inputs[7].default_value=(0.03,0.045,0.09,1)
    nt.links.new(mx.outputs[2],b.inputs["Base Color"]); nt.links.new(st.outputs[0],b.inputs["Metallic"]); b.inputs["Roughness"].default_value=0.25; b.inputs["Coat Weight"].default_value=1.0; b.inputs["Coat Roughness"].default_value=0.03
    return m
COLL=coll_mat()
_wc={}
def water_col(h):
    q=int(round(max(0,min(1,h))*15))
    if q not in _wc:
        f=q/15.0; c=tuple((BLUE[i]+(MIDW[i]-BLUE[i])*f*2) if f<0.5 else (MIDW[i]+(ORNG[i]-MIDW[i])*(f*2-1)) for i in range(3))   # via a warm white, never purple
        _wc[q]=mat("wat%d"%q,c,0.2,coat=0.6,emit=c,es=0.14)
    return _wc[q]
dropH=mat("dropH",(1.0,0.42,0.08),0.1,coat=1.0,emit=(1.0,0.45,0.08),es=1.2); dropC=mat("dropC",(0.15,0.45,1.0),0.1,coat=1.0,emit=(0.15,0.45,1.0),es=1.2)
def strat_mat(name,level,soft=0.06):
    """water in the tank: hot (orange) on top, cold (blue) below; boundary at 'level' (0 bottom..1 top) in object Z"""
    m,nt,b=nodes_mat(name); tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sp.inputs[0])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=-TH2/2; mr.inputs["From Max"].default_value=TH2/2; nt.links.new(sp.outputs["Z"],mr.inputs["Value"])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=2.0; nt.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    ad=nt.nodes.new("ShaderNodeMath"); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=0.06; nt.links.new(nz.outputs["Fac"],ad.inputs[0]); nt.links.new(mr.outputs["Result"],ad.inputs[2])
    cr=nt.nodes.new("ShaderNodeValToRGB"); e0,e1=cr.color_ramp.elements; e0.position=max(0,min(1,level-soft)); e0.color=(*BLUE,1); e1.position=max(0,min(1,level+soft)); e1.color=(*ORNG,1)
    em=cr.color_ramp.elements.new(max(0,min(1,level))); em.color=(*MIDW,1)
    nt.links.new(ad.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs["Color"],b.inputs["Base Color"]); nt.links.new(cr.outputs["Color"],b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value=0.18; b.inputs["Roughness"].default_value=0.15; b.inputs["Coat Weight"].default_value=0.6
    return m
# ---------------- geometry helpers ----------------
def obox(name,loc,size,m,bw=0.04,rot=(0,0,0),parent=None):
    o=box(name,(0,0,0),size,m,bw); o.location=loc; o.rotation_euler=rot
    if parent: o.parent=parent
    return o
def catmull(pts,n=10):
    P=[Vector(p) for p in pts]; P=[P[0]+(P[0]-P[1])]+P+[P[-1]+(P[-1]-P[-2])]; out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for k in range(n):
            t=k/n; out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t))
    out.append(P[-2]); return out
def tubePoly(pts,rad,m,res=6):
    cu=bpy.data.curves.new("tp","CURVE"); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=res; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new("tp",cu); bpy.context.collection.objects.link(o); cu.materials.append(m)
    for p in []: pass
    return o
def along(path,u):
    """point at fraction u of the polyline length"""
    L=[0.0]
    for a,b in zip(path,path[1:]): L.append(L[-1]+(b-a).length)
    s=u*L[-1]
    for i in range(len(path)-1):
        if L[i+1]>=s: f=(s-L[i])/max(1e-6,L[i+1]-L[i]); return path[i].lerp(path[i+1],f)
    return path[-1]
def ring(c,r,thick,m,axis='X'):
    bpy.ops.mesh.primitive_torus_add(location=c,major_radius=r,minor_radius=thick,major_segments=48,minor_segments=12,rotation={'X':(0,math.pi/2,0),'Y':(math.pi/2,0,0),'Z':(0,0,0)}[axis])
    o=bpy.context.object
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
HALF={True:(0,math.pi),False:(math.pi,2*math.pi),"front":(-math.pi/2,math.pi/2),"back":(math.pi/2,1.5*math.pi)}
def half_cyl(name,c,r,L,m,top=True,thick=0.08,seg=48):
    """half of a horizontal cylinder shell along X (top/bottom/front/back half), solidified"""
    me=bpy.data.meshes.new(name); bm_=bmesh.new(); a0,a1=HALF[top]
    rows=[]
    for i in range(seg+1):
        a=a0+(a1-a0)*i/seg
        rows.append([bm_.verts.new((x,-r*math.cos(a),r*math.sin(a))) for x in (-L/2,L/2)])
    for i in range(seg): bm_.faces.new((rows[i][0],rows[i+1][0],rows[i+1][1],rows[i][1]))
    bm_.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.location=c
    for p in me.polygons: p.use_smooth=True
    sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=thick; sd.offset=-1; sd.material_offset_rim=1
    o.data.materials.append(m); o.data.materials.append(cutM); return o
def half_dome(name,c,r,depth,m,top=True,side=1,seg=32):
    """half of an elliptical end cap at the tank end (side=+1 right, -1 left)"""
    me=bpy.data.meshes.new(name); bm_=bmesh.new(); a0,a1=HALF[top]; rings=[]
    NR=8
    for j in range(NR+1):
        ph=(math.pi/2)*j/NR; rr=r*math.cos(ph); xx=side*depth*math.sin(ph)
        rings.append([bm_.verts.new((xx,-rr*math.cos(a0+(a1-a0)*i/seg),rr*math.sin(a0+(a1-a0)*i/seg))) for i in range(seg+1)])
    for j in range(NR):
        for i in range(seg):
            f=(rings[j][i],rings[j][i+1],rings[j+1][i+1],rings[j+1][i]); bm_.faces.new(f if side>0 else f[::-1])
    bmesh.ops.remove_doubles(bm_,verts=bm_.verts,dist=1e-5)
    bm_.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.location=c
    for p in me.polygons: p.use_smooth=True
    sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=0.08; sd.offset=-1; sd.material_offset_rim=1
    o.data.materials.append(m); o.data.materials.append(cutM); return o
# ---------------- the roof ----------------
R0=2.0                                   # roof top surface height above the table
RX,RY=15.0,11.0                          # roof half sizes
def roof():
    obox("slab",(0,0,R0/2),(2*RX,2*RY,R0),roofM,0.12)
    # bitumen membrane patches + drain + parapet with coping on 3 sides (front kept low so the camera sees the heater)
    obox("tarA",(-6,6,R0+0.02),(9,6,0.04),tarM,0.02,(0,0,0.08)); obox("tarB",(8,-6,R0+0.02),(6,5,0.04),tarM,0.02,(0,0,-0.12))
    for (x,y,sx,sy) in [(0,RY-0.35,2*RX,0.7),(-RX+0.35,0,0.7,2*RY),(RX-0.35,0,0.7,2*RY)]:
        obox("par",(x,y,R0+0.6),(sx,sy,1.2),plaster,0.08); obox("cop",(x,y,R0+1.27),(sx+0.25,sy+0.25,0.16),capR,0.05)
    obox("parF",(0,-RY+0.35,R0+0.25),(2*RX,0.7,0.5),plaster,0.08); obox("copF",(0,-RY+0.35,R0+0.56),(2*RX+0.25,0.95,0.14),capR,0.05)
    cyl((RX-1.2,-RY+1.6,R0+0.02),0.35,0.06,darkP,seg=24)
def roof_props():
    # stairwell head with a door, AC outdoor unit, TV antenna, potted plant, bucket, conduit
    obox("stair",(-10.5,6.8,R0+2.6),(6,5.4,5.2),plaster,0.1); obox("stairCap",(-10.5,6.8,R0+5.28),(6.4,5.8,0.2),capR,0.06)
    obox("door",(-10.5,4.07,R0+1.9),(2.1,0.12,3.8),mat("doorM",(0.14,0.2,0.24),0.35,metal=0.6,noise=0.08,nscale=60),0.03)
    sph((-9.75,3.98,R0+1.9),(0.12,0.12,0.12),alu,12)
    ac=obox("ac",(10.5,6.2,R0+1.55),(4.6,1.8,3.1),whiteP,0.12)
    cyl((10.0,5.28,R0+1.55),1.05,0.06,darkP,(math.pi/2,0,0),40); ring((10.0,5.24,R0+1.55),1.05,0.06,alu,'Y')
    for k in range(5):   # fan grille bars
        obox("gr",(10.0,5.22,R0+0.75+k*0.4),(2.1,0.05,0.04),alu,0.0)
    for k in range(4): obox("fin",(12.15,6.2,R0+0.4+k*0.7),(0.06,1.6,0.08),alu,0.0)
    for x in (9.0,12.0): obox("acft",(x,6.2,R0+0.0),(0.4,1.6,0.2),darkP,0.02)
    tubePoly(catmull([(12.4,6.6,R0+1.0),(13.6,6.9,R0+0.2),(14.2,8.0,R0+0.1)],8),0.08,foam)
    # antenna
    cyl((6.5,9.2,R0+3.5),0.09,7,alu);
    for k,(z,w) in enumerate([(6.2,3.0),(5.5,2.4),(4.8,1.8)]): obox("ant",(6.5,9.2,R0+z),(w,0.08,0.08),alu,0.0,(0,0,0.5))
    # plant in a terracotta pot
    lathe("pot",[(0,0),(0.9,0),(1.05,0.2),(1.25,1.6),(1.35,1.7),(1.3,1.8),(0,1.75)],potM,(-4.0,8.6,R0),seg=48)
    cyl((-4.0,8.6,R0+1.72),1.18,0.06,soilM,seg=32)
    rr=random.Random(4)
    for k in range(16):
        a=rr.uniform(0,6.28); d=rr.uniform(0,0.9); z=rr.uniform(2.2,3.6)
        sph((-4.0+d*math.cos(a),8.6+d*math.sin(a),R0+z),(rr.uniform(0.5,0.85),)*3,leafM[k%3],16)
    tubePoly([Vector((-14.3,-9.5,R0+0.12)),Vector((-14.3,9.8,R0+0.12))],0.1,pvc)
    # bucket + coiled hose near the drain
    lathe("bucket",[(0,0),(0.6,0),(0.75,1.2),(0.8,1.3),(0.72,1.25),(0.55,0.1),(0,0.1)],mat("bk",(0.05,0.25,0.55),0.4,coat=0.5),(12.6,-8.2,R0),seg=40)
    hose=mat("hose",(0.06,0.3,0.08),0.5,coat=0.4)
    for k in range(3): ring((9.8,-8.6,R0+0.12+k*0.2),1.0-k*0.05,0.1,hose,'Z')
    # electric conduit from the tank thermostat down to the stairwell (the heater wire)
    tubePoly(catmull([(-6.75,3.6,9.9),(-7.6,4.0,9.6),(-7.9,4.4,R0+5.5),(-7.6,4.4,R0+0.2),(-7.55,5.5,R0+0.12)],8),0.07,darkP)
# ---------------- the solar water heater ----------------
TH=math.radians(35); PL=9.0; PW=4.6; PXC=2.45; PY0=-5.5; PZ0=R0+0.8     # 1 unit = 0.22 m: collector 1.0 x 2.0 m
UD=Vector((0,math.cos(TH),math.sin(TH))); ND=Vector((0,-math.sin(TH),math.cos(TH)))
def pw(xl,yl,zl): return Vector((xl,PY0,PZ0))+UD*yl+ND*zl            # panel-local -> world
TY,TR,TH2,TD=3.6,1.35,5.6,0.42          # upright 200 L tank (as ~90% of Israeli installers recommend): 0.6 m wide, 1.25 m tall body, domed heads
TB=9.5                                  # bottom of the cylindrical body; bottom head reaches TB-TD, ~0.25 m above the collector top
TZ=TB+TH2/2; TL=2*TR                     # kept for older references (centre height, width)
NS=12
def collector(xc,heat=None,glass_off=0.0,cover=True):
    """one flat-plate collector, local frame: x across, y up the slope, z out of the glass"""
    E=bpy.data.objects.new("panel",None); bpy.context.collection.objects.link(E); E.location=(xc,PY0,PZ0); E.rotation_euler=(TH,0,0)
    for sx in (-1,1): obox("fr",(sx*(PW/2-0.12),PL/2,0.22),(0.24,PL,0.46),alu,0.05,parent=E)
    for sy in (0,1): obox("fr",(0,0.12 if sy==0 else PL-0.12,0.22),(PW,0.24,0.46),alu,0.05,parent=E)
    for sx in (-1,1):
        for yy in (0.12,PL-0.12): sph((0,0,0),(0.06,0.06,0.03),alu,10).parent=E; bpy.context.object.location=(sx*(PW/2-0.12),yy,0.46)
    for sx in (-1,1): obox("gask",(sx*(PW/2-0.27),PL/2,0.43),(0.06,PL-0.4,0.04),darkP,0.01,parent=E)
    obox("back",(0,PL/2,0.04),(PW-0.1,PL-0.1,0.08),backM,0.02,parent=E)
    obox("abs",(0,PL/2,0.2),(PW-0.5,PL-0.5,0.03),absorb,0.0,parent=E)
    nr=8
    for i in range(nr):
        x=-(PW-1.2)/2+(PW-1.2)*i/(nr-1)
        for s in range(NS):
            y0=0.5+(PL-1.0)*s/NS; y1=0.5+(PL-1.0)*(s+1)/NS
            hm=absorb if heat is None else water_col(heat(s/(NS-1)))
            c=cyl((0,0,0),0.075,(y1-y0)+0.01,hm,(math.pi/2,0,0),16); c.location=(x,(y0+y1)/2,0.29); c.parent=E
            if heat is None: break
        if heat is None: c.scale=(1,1,1); c.location=(x,PL/2,0.29); c.dimensions=(0.15,0.15,PL-1.0)
        obox("fin",(x,PL/2,0.23),(0.42,PL-1.1,0.02),absorb,0.0,parent=E)
    for y in (0.5,PL-0.5):
        h=cyl((0,0,0),0.16,PW+0.62,copper if heat is None else water_col(heat(0.0 if y<1 else 1.0)),(0,math.pi/2,0),24); h.location=(0,y,0.29); h.parent=E
    if cover:
        g=obox("glass",(0,PL/2+glass_off*2.5,0.44+glass_off*5.0),(PW-0.3,PL-0.3,0.05),glassC,0.01,parent=E)
    # brand plate at the bottom frame (blank, no text)
    obox("plate",(0,0.02,0.22),(1.2,0.04,0.25),whiteP,0.01,parent=E)
    return E
def angle(a,b,w=0.22,m=None):
    """steel L-angle between two points (two thin flanges)"""
    m=m or blackS; a=Vector(a); b=Vector(b); d=b-a; L=d.length; q=d.to_track_quat('Z','Y')
    for k,(sx,sy) in enumerate(((w,0.04),(0.04,w))):
        o=box("ang",(0,0,0),(sx,sy,L),m,0.012); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q
        off=Vector(((w/2-0.02) if k==0 else 0,0 if k==0 else (w/2-0.02),0)); off.rotate(q); o.location=(a+b)/2+off
def stand():
    top=pw(0,PL,0)
    for x in (-PXC-PW/2+0.3,-0.25,0.25,PXC+PW/2-0.3):         # collector feet with rubber pads
        bot=pw(x,0.3,0); angle((x,bot.y,R0),(x,bot.y,bot.z-0.05)); obox("pad",(x,bot.y,R0+0.05),(0.5,0.5,0.1),darkP,0.03)
    for x in (-PXC-PW/2+0.4,PXC+PW/2-0.4):                    # rear collector legs + diagonal struts
        angle((x,top.y-0.3,R0),(x,top.y-0.3,top.z-0.3)); obox("plate",(x,top.y-0.3,R0+0.04),(0.6,0.6,0.08),blackS,0.02)
        angle((x,PY0+1.2,R0),(x,top.y-0.3,top.z-1.6),0.16)
    a=1.55; zt=TB-TD-0.05                                     # tank tower: 4 legs, ring frame on top, X braces on every side
    for dx in (-a,a):
        for dy in (-a,a):
            angle((dx,TY+dy,R0),(dx,TY+dy,zt)); obox("plate",(dx,TY+dy,R0+0.04),(0.6,0.6,0.08),blackS,0.02)
    for (p0,p1) in [((-a,-a),(a,-a)),((-a,a),(a,a)),((-a,-a),(-a,a)),((a,-a),(a,a))]:
        A=Vector((p0[0],TY+p0[1],0)); B=Vector((p1[0],TY+p1[1],0))
        angle(A+Vector((0,0,zt)),B+Vector((0,0,zt)),0.22); angle(A+Vector((0,0,R0+2.5)),B+Vector((0,0,R0+2.5)),0.16)
        angle(A+Vector((0,0,R0+0.3)),B+Vector((0,0,R0+2.4)),0.14); angle(B+Vector((0,0,R0+0.3)),A+Vector((0,0,R0+2.4)),0.14)
        angle(A+Vector((0,0,R0+2.6)),B+Vector((0,0,zt-0.1)),0.14); angle(B+Vector((0,0,R0+2.6)),A+Vector((0,0,zt-0.1)),0.14)
    obox("deck",(0,TY,zt+0.06),(2*a+0.3,2*a+0.3,0.1),blackS,0.04)
    tubePoly([Vector((0,TY,zt+0.1)),Vector((0,TY,TB-TD+0.05))],0.5,blackS)            # cradle ring under the bottom head
TPROF=[(0.0,-TD),(0.45*TR,-TD*0.93),(0.75*TR,-TD*0.72),(0.93*TR,-TD*0.38),(TR,0.0),(TR,TH2),(0.93*TR,TH2+TD*0.38),(0.75*TR,TH2+TD*0.72),(0.45*TR,TH2+TD*0.93),(0.0,TH2+TD)]
def rev_shell(name,prof,c,a0,a1,m,thick=0.08,seg=48):
    """part of a surface of revolution about Z (a0..a1 in radians), solidified, cut faces get the orange cut colour"""
    me=bpy.data.meshes.new(name); bm_=bmesh.new(); rows=[]
    for i in range(seg+1):
        a=a0+(a1-a0)*i/seg; rows.append([bm_.verts.new((r*math.cos(a),r*math.sin(a),z)) for (r,z) in prof])
    for i in range(seg):
        for k in range(len(prof)-1): bm_.faces.new((rows[i][k],rows[i][k+1],rows[i+1][k+1],rows[i+1][k]))
    bmesh.ops.remove_doubles(bm_,verts=bm_.verts,dist=1e-5)
    bm_.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.location=c
    for p in me.polygons: p.use_smooth=True
    sd=o.modifiers.new("s","SOLIDIFY"); sd.thickness=thick; sd.offset=-1; sd.material_offset_rim=1
    sub=o.modifiers.new("ss","SUBSURF"); sub.levels=1; sub.render_levels=2
    o.data.materials.append(m); o.data.materials.append(cutM); return o
def tank(open_top=0.0,level=0.7,shell=True):
    """upright tank; open_top swings the FRONT half of the shell away and shows the water cut vertically: hot on top, cold below"""
    c=Vector((0,TY,TB))
    if open_top<0.999:
        up=Vector((0,-3.4,1.6))*sm(open_top)*2.0
        rev_shell("shF",TPROF,c+up,math.pi,2*math.pi,tankM)
    rev_shell("shK",TPROF,c,0,math.pi,tankM)
    for z in (0.12,TH2-0.12): ring((0,TY,TB+z),TR+0.01,0.05,capM,'Z')           # grey-white seam rings at the welds
    if open_top>0.02:
        rev_shell("ins",[(r-0.1,z) for r,z in TPROF],c,0,math.pi,insul,0.16)
        w=cyl((0,TY,TB+TH2/2),TR-0.3,TH2-0.1,strat_mat("strat",level),(0,0,0),64)
        cutter=box("cutter",(0,0,0),(TR*3,4,TH2+3),darkP); cutter.location=(0,TY-2.0,TB+TH2/2); cutter.hide_render=True
        bo=w.modifiers.new("b","BOOLEAN"); bo.object=cutter; bo.operation='DIFFERENCE'
    # fittings: hot inlet (right side, upper third), cold outlet (bottom), hot to house (top), relief valve, heater flange + thermostat (left, low)
    for (pos,rot) in [((TR+0.12,TY,TB+TH2*0.68),(0,math.pi/2,0)),((0,TY,TB+TH2+TD+0.1),(0,0,0))]:
        cyl(pos,0.13,0.32,brass,rot,20)
    cyl((0.55,TY-0.9,TB+TH2+0.25),0.09,0.45,brass,(0.6,0,0),16); sph((0.55,TY-1.05,TB+TH2+0.48),(0.14,0.14,0.14),brass,16)
    cyl((-TR-0.14,TY-0.2,TB+0.7),0.42,0.24,capM,(0,math.pi/2,0),32); obox("tstat",(-TR-0.32,TY-0.2,TB+0.7),(0.22,0.6,0.5),whiteP,0.05)
    tubePoly(catmull([(0,TY,TB+TH2+TD+0.25),(0.4,TY+0.6,TB+TH2+TD+0.4),(2.2,TY+1.4,TB+TH2+0.2),(2.6,TY+1.6,R0+1.0),(2.7,TY+1.8,R0+0.12),(3.5,8.6,R0+0.12)],8),0.12,pvc)
    return c
HOT=None; COLD=None
def pipes(cut=False,hot_h=1.0,cold_h=0.0):
    """hot pipe: collector top header (right) -> tank side, upper third. cold pipe: tank bottom -> collector bottom header (left)."""
    global HOT,COLD
    hs=pw(0,PL-0.5,0.29); cs=pw(0,0.5,0.29)
    hs=Vector((PXC+PW/2+0.3,hs.y,hs.z)); cs=Vector((-PXC-PW/2-0.3,cs.y,cs.z))
    HOT=catmull([hs,hs+Vector((0.6,0.2,0.2)),Vector((5.6,2.0,9.0)),Vector((3.6,TY-0.3,TB+TH2*0.62)),Vector((TR+0.25,TY,TB+TH2*0.68))],12)
    COLD=catmull([Vector((0,TY,TB-TD-0.05)),Vector((0,TY-0.4,TB-TD-0.9)),Vector((-2.6,1.4,7.6)),Vector((-5.9,-3.6,3.8)),cs+Vector((-0.6,-0.1,0)),cs],12)
    if cut:
        tubePoly(HOT,0.24,pipeG); tubePoly(HOT,0.15,water_col(hot_h))
        tubePoly(COLD,0.24,pipeG); tubePoly(COLD,0.15,water_col(cold_h))
    else:
        tubePoly(HOT,0.24,foam); tubePoly(COLD,0.24,foam)
    for p in (HOT[0],HOT[-1],COLD[-1]): sph(tuple(p),(0.3,0.3,0.3),alu,16)
    for (y,z) in ((PL-0.5,0.29),(0.5,0.29)):
        a=pw(0,y,z); obox("nut",(0,a.y,a.z),(0.7,0.5,0.5),alu,0.08)
HOT=None; COLD=None
def pipes(cut=False,hot_h=1.0,cold_h=0.0):
    """hot pipe: collector top header (right) -> upper right of the tank. cold pipe: bottom left of tank -> collector bottom header (left)."""
    global HOT,COLD
    hs=pw(PW+0.32,PL-0.5,0.29); cs=pw(-PW-0.32,0.5,0.29)
    hs=Vector((2.95+PW/2+0.3,hs.y,hs.z)); cs=Vector((-2.95-PW/2-0.3,cs.y,cs.z))
    HOT=catmull([hs,hs+Vector((0.8,0.2,0.2)),Vector((7.1,2.4,9.6)),Vector((7.0,TY,TZ+0.7)),Vector((TL/2+0.25,TY,TZ+0.7))],12)
    COLD=catmull([Vector((-TL/2-0.25,TY+0.2,TZ-0.9)),Vector((-7.0,TY,TZ-1.0)),Vector((-7.3,1.0,6.6)),Vector((-7.1,-4.2,3.7)),cs+Vector((-0.6,-0.1,0)),cs],12)
    if cut:
        tubePoly(HOT,0.24,pipeG); tubePoly(HOT,0.15,water_col(hot_h))
        tubePoly(COLD,0.24,pipeG); tubePoly(COLD,0.15,water_col(cold_h))
    else:
        tubePoly(HOT,0.24,foam); tubePoly(COLD,0.24,foam)
    for p in (HOT[0],HOT[-1],COLD[0],COLD[-1]): sph(tuple(p),(0.3,0.3,0.3),alu,16)   # unions
    # header link between the two collectors (top and bottom)
    for (y,z) in ((PL-0.5,0.29),(0.5,0.29)):
        a=pw(0,y,z); obox("nut",(0,a.y,a.z),(0.7,0.5,0.5),alu,0.08)
def droplets(path,u0,n,m,r=0.2,tail=True):
    for k in range(n):
        u=(u0+k/n)%1.0; p=along(path,u); sph(tuple(p),(r,r,r),m,16)
        if tail:
            for j in (1,2): q=along(path,(u-0.012*j)%1.0); sph(tuple(q),(r*(1-0.3*j),)*3,m,12)
def heater(full=True,heat=None,glass_off=0.0,cover=True,cut=False,open_top=0.0,level=0.7,hot_h=1.0,cold_h=0.0):
    E1=collector(-PXC,heat,glass_off,cover); E2=collector(PXC,heat,glass_off,cover)
    stand(); tank(open_top,level); pipes(cut,hot_h,cold_h)
def sun_light(e=3.2,az=-35,el=48,col=(1.0,0.86,0.66),sky=True):
    if sky:     # big soft sky panel overhead: cool fill + a blue reflection on the collector glass
        sk=light('AREA',(6,-30,34),420,(0.62,0.78,1.0),size=40,rot=(math.radians(40),0,math.radians(10))); sk['keepgloss']=1
    d=bpy.data.lights.new("sun",'SUN'); d.energy=e; d.color=col; d.angle=math.radians(3.5)
    o=bpy.data.objects.new("sun",d); bpy.context.collection.objects.link(o)
    o.rotation_euler=(math.radians(90-el),0,math.radians(az)); return o
def sun_disc(pos,r=2.2):
    sph(pos,(r,r,r),emit("sunD",(1.0,0.75,0.35),12),32); sph(pos,(r*1.9,)*3,emit_fade("sunH",(1.0,0.6,0.2),2.5,0.8),32)
def rays(n,target_c,src,spread=5.0,es=3.0,alpha=0.7,seed=3):
    """sunlight shown as small glowing photons flying from the sun onto the collector (no solid lines)"""
    rr=random.Random(seed%7); ph=emit("photon",(1.0,0.72,0.3),4)
    for k in range(n):
        t=Vector(target_c)+Vector((rr.uniform(-spread,spread),rr.uniform(-spread*0.6,spread*0.6),0)); s0=Vector(src)
        for j in range(3):
            u=(rr.random()+T*1.3+j*0.33)%1.0; u=0.55+0.45*u
            p=s0.lerp(t,u); sph(tuple(p),(0.16,0.16,0.16),ph,12); sph(tuple(s0.lerp(t,u-0.015)),(0.11,)*3,ph,10)
def night():
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.002,0.006,0.02,1)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name!='moon': o.data.energy*=0.28; o.data.color=(0.6,0.7,1.0)
    d=bpy.data.lights.new("moon",'SUN'); d.energy=0.9; d.color=(0.55,0.65,1.0)
    o=bpy.data.objects.new("moon",d); bpy.context.collection.objects.link(o); o.rotation_euler=(math.radians(40),0,math.radians(30))
def molecule(c,col,s=1.0,rot=0.0):
    O=mat("mO",col,0.2,coat=0.8,emit=col,es=0.6) if col not in _mol else _mol[col]; _mol[col]=O
    sph(c,(0.42*s,)*3,O,20)
    for a in (rot+0.92,rot-0.92):
        sph((c[0]+0.5*s*math.cos(a),c[1]+0.5*s*math.sin(a)*0.4,c[2]+0.5*s*math.sin(a)),(0.25*s,)*3,hydro,16)
_mol={}; hydro=mat("mH",(0.85,0.85,0.88),0.2,coat=0.8)
def house(x,y,s,grow=1.0,seed=1):
    """small house block with a solar heater on its roof (for the city shots)"""
    rr=random.Random(seed); h=rr.uniform(2.2,4.2)*s; w=rr.uniform(3.2,4.4)*s; d=rr.uniform(3.0,4.0)*s
    wall=concrete("hw%d"%(seed%4),[(0.5,0.44,0.35),(0.46,0.42,0.36),(0.52,0.46,0.37),(0.44,0.4,0.34)][seed%4])
    obox("h",(x,y,h/2),(w,d,h),wall,0.06); obox("hc",(x,y,h+0.06),(w+0.15,d+0.15,0.12),capR,0.03)
    win=mat("win",(0.04,0.06,0.09),0.05,coat=1.0)
    for k in range(int(w/1.1)):
        for j in range(max(1,int(h/1.3))): obox("wf",(x-w/2+0.7+k*1.1,y-d/2-0.02,0.9+j*1.3),(0.62,0.05,0.72),whiteP,0.01); obox("wi",(x-w/2+0.7+k*1.1,y-d/2-0.05,0.9+j*1.3),(0.5,0.05,0.6),win,0.0)
    g=sm(grow)
    if g>0.01:
        ts=0.3*s*g; zt=h+0.12
        E=bpy.data.objects.new("mini",None); bpy.context.collection.objects.link(E); E.location=(x,y,zt); E.scale=(ts,ts,ts)
        for xc in (-2.4,2.4):
            obox("mfr",(xc,-1.8,2.0),(4.6,6.8,0.35),alu,0.06,rot=(TH,0,0),parent=E)
            obox("mcol",(xc,-1.9,2.18),(4.0,6.2,0.1),COLL,0.0,rot=(TH,0,0),parent=E)
        t=cyl((0,0,0),1.35*1.4,5.6*1.3,tankM,(0,0,0),32); t.location=(0,3.0,8.3); t.parent=E
        tp=sph((0,0,0),(1.9,1.9,0.6),tankM,24); tp.location=(0,3.0,12.0); tp.parent=E
        for sx in (-1,1):
            for dy in (-1.4,1.4): obox("ml",(sx*1.4,3.0+dy,2.4),(0.3,0.3,4.8),blackS,0.04,parent=E)
        p_=cyl((0,0,0),0.22,3.4,foam,(0.5,0,0),12); p_.location=(4.9,0.9,4.6); p_.parent=E
# ================= scenes =================
cam_t=T
if SC==1:            # HOOK: the heater on its roof, glowing drops climb the hot pipe by themselves, sun rays on the collector
    roof(); roof_props(); sun_light(2.4,-30,50)
    heater(cut=True,hot_h=1.0,cold_h=0.05)
    droplets(HOT,T*0.9,6,dropH,0.21); droplets(COLD,1-T*0.9,5,dropC,0.2)
    sun_disc((-26,34,34))
    a=math.radians(-28+12*T); r=33-5*T
    camera(Vector((r*math.sin(a),-r*math.cos(a),13.5-1.5*T)),Vector((0.6,0.2,6.4)),lens=34,fstop=7.0)
elif SC==2:          # "let's take it apart": collector glass lifts off and slides away, the tank's upper shell rises
    roof(); roof_props(); sun_light(2.4,-30,50)
    heater(glass_off=sm(T*1.3),open_top=sm(T*1.2-0.15),level=0.75,cut=False)
    camera(Vector((-22,-34,22)),Vector((0,0,6.5)),lens=33,fstop=8.0)
elif SC==3:          # inside the collector: thin pipes over the black plate; the sun heats the water from the bottom row upward
    roof(); sun_light(2.8,-30,58)
    front=T*1.15
    collector(-PXC,lambda s: 1.0 if s<front-0.05 else (0.0 if s>front+0.05 else 0.5),0,False); collector(PXC,lambda s: 1.0 if s<front-0.12 else (0.0 if s>front else 0.5),0,False)
    stand(); tank(0.0)
    sun_disc((-18,30,40))
    p=pw(0,PL*0.45,0); camera(p+ND*15.5+Vector((-3.0+2.0*T,-1.0,1.0)),p+Vector((0.5,0,0)),lens=30,fstop=6.0)
elif SC==4:          # macro: a giant glass pipe of water - hot molecules spread apart and rise, cold ones pack together and sink
    R2=random.Random(11)
    lathe("bigpipe",[(0,0),(4.2,0),(4.2,15.0),(4.0,15.0),(4.0,0.25),(0,0.25)],glass("bp",(0.9,0.95,0.97),0.02),(0,0,0),seg=96)
    cyl((0,0,0.12),4.4,0.24,copper,seg=64); ring((0,0,15.0),4.2,0.12,copper,'Z')
    cyl((0,0,7.6),3.95,14.6,glass("wtr",(0.75,0.88,1.0),0.02,1.33),seg=64)
    for k in range(26):                      # hot: orange, far apart, upper part, moving up
        a=R2.uniform(0,6.28); d=R2.uniform(0,3.2); z=6.5+((R2.uniform(0,7.5)+T*3.5)%7.5)
        molecule((d*math.cos(a)+0.25*math.sin(T*9+k),d*math.sin(a),z),(1.0,0.32,0.04),1.0,R2.uniform(0,6.28)+T*4)
    for k in range(46):                      # cold: blue, packed, lower part, sinking
        a=R2.uniform(0,6.28); d=R2.uniform(0,3.4); z=0.9+((R2.uniform(0,5.2)-T*1.4)%5.2)
        molecule((d*math.cos(a),d*math.sin(a),z),(0.05,0.3,1.0),0.95,R2.uniform(0,6.28))
    light('AREA',(-10,-14,18),1600,(1,0.85,0.65),size=8,rot=(math.radians(55),0,math.radians(-35)))
    light('AREA',(12,-6,6),400,(0.6,0.75,1.0),size=8,rot=(math.radians(80),0,math.radians(60)))
    camera(Vector((5.0-3*T,-17.5,9.5+1.0*T)),Vector((0,0,7.2)),lens=30,fstop=5.0)
elif SC==6:          # the whole loop in a cutaway: hot water rises into the top of the tank, cold water sinks back to the collector
    roof(); roof_props(); sun_light(2.4,-30,52)
    heater(heat=lambda s: 0.35+0.65*s,cover=False,cut=True,open_top=1.0,level=0.45,hot_h=1.0,cold_h=0.0)
    droplets(HOT,T*1.2,7,dropH,0.22); droplets(COLD,-T*1.2,6,dropC,0.21)
    for k in range(6):   # glowing flow arrows on the risers
        u=(T*0.8+k/6)%1.0; x=-4.5+k*1.8; a=pw(x,0.8+u*(PL-2.5),0.6); arrow(tuple(a),tuple(UD),1.4,dropH,0.09)
    a=math.radians(62-14*T); r=30
    camera(Vector((r*math.sin(a),-r*math.cos(a)+2,16)),Vector((0,2.0,7.8)),lens=32,fstop=8.0)
elif SC==7:          # time-lapse of a day: the sun crosses the sky, the shadow swings, the tank fills with hot water from the top down
    roof(); roof_props()
    az=-80+160*T; el=20+40*math.sin(math.pi*T)
    sun_light(2.6,az,el); sun_disc((-34+68*T, 44, 30+12*math.sin(math.pi*T)),1.8)
    heater(heat=lambda s: 0.6+0.4*T,cover=True,cut=True,open_top=1.0,level=0.85-0.6*T)
    droplets(HOT,T*2.0,6,dropH,0.21)
    camera(Vector((-30,-28,20)),Vector((0,1.0,6.5)),lens=31,fstop=8.0)
elif SC in (8,9):    # night: the collector turns cold, water tries to run backwards ... (9) the height of the tank stops it
    roof(); roof_props(); night()
    heater(heat=lambda s: 0.0,cover=True,cut=True,open_top=1.0,level=0.35,hot_h=0.55,cold_h=0.0)
    if SC==8:
        droplets(HOT,1-T*0.7,6,dropC,0.21)          # pushed back down the hot pipe
        sph((-24,40,32),(1.6,)*3,emit("moonD",(0.7,0.8,1.0),6),32)
        a=math.radians(25+10*T); camera(Vector((30*math.sin(a),-30*math.cos(a),12)),Vector((0.5,0.8,7.0)),lens=33,fstop=8.0)
    else:
        stop=0.62; jig=0.008*math.sin(T*30)
        for k in range(5): p=along(HOT,stop+k*0.05+jig); sph(tuple(p),(0.21,)*3,dropC,16)
        yel=emit("yel",(1.0,0.78,0.12),8)
        ztop=pw(0,PL,0.46).z; ybt=pw(0,PL,0.46).y; zb=TB-TD; xa=3.4; g=sm(T*1.6)
        mid=Vector((xa,2.2,(ztop+zb)/2)); hl=(zb-ztop)/2
        arrow(tuple(mid),(0,0,1),hl*g+0.05,yel,0.1); arrow(tuple(mid),(0,0,-1),hl*g+0.05,yel,0.1)
        tubePoly([Vector((PXC+PW/2,ybt,ztop)),Vector((xa+0.5,2.2,ztop))],0.045,yel); tubePoly([Vector((0.3,TY-0.2,zb)),Vector((xa+0.5,2.2,zb))],0.045,yel)
        camera(Vector((22,-6,9.6)),Vector((2.2,2.0,8.7)),lens=40-6*T,fstop=5.0)
elif SC==10:         # cloudy day: the switch in the stairwell turns on the element inside the tank, which glows and heats the water
    roof(); roof_props(); sun_light(1.2,-30,50,(0.75,0.8,0.9))
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.01,0.015,0.025,1)
    on=sm(T*3.0); glow=sm(T*1.6-0.2)
    heater(heat=lambda s: 0.15,cover=True,cut=True,open_top=1.0,level=0.85-0.45*glow,hot_h=0.2,cold_h=0.0)
    elm=emit("elem",(1.0,0.1+0.12*glow,0.02),0.4+6*glow)
    tubePoly(catmull([(-TR,TY-0.5,TB+0.6),(0.5,TY-0.5,TB+0.6),(0.8,TY-0.2,TB+0.62),(0.5,TY+0.1,TB+0.6),(-TR,TY+0.1,TB+0.6)],10),0.09,elm)
    light('POINT',(0,TY-0.6,TB+0.8),0+180*glow,(1.0,0.4,0.1),size=0.4)
    # switch plate on the stairwell wall, rocker flips, red pilot light
    obox("swp",(-7.55,4.04,R0+2.4),(1.0,0.1,1.4),whiteP,0.05)
    obox("rock",(-7.55,3.96,R0+2.4),(0.5,0.14,0.7),whiteP,0.04,rot=(math.radians(-14+28*on),0,0))
    sph((-7.55,3.93,R0+2.95),(0.09,)*3,emit("pilot",(1.0,0.05,0.02),0.5+15*on),12)
    camera(Vector((-5-1.5*T,-8.5,11.5)),Vector((-1.0,TY,TB+1.6)),lens=30,fstop=4.5)
elif SC in (11,12):  # roofs pop up on the table one after another, each with a heater (12: the camera rises over the whole town)
    sun_light(1.3,-30,46); S.view_settings.exposure=-1.2
    rr=random.Random(21); k=0
    for gx in range(-3,4):
        for gy in range(-2,3):
            x=gx*8.6+rr.uniform(-0.8,0.8); y=gy*7.4+rr.uniform(-0.6,0.6)
            if SC==11: d=((gx+3)*5+(gy+2))/35.0; gr=sm((T*1.35-d)*4.0)
            else: gr=1.0
            if gr<0.02 and SC==11: k+=1; continue
            s=1.0 if SC==12 else max(0.05,gr)
            house(x,y,s,1.0 if SC==12 else sm((T*1.35-d)*4.0-0.4),k); k+=1
    if SC==11: camera(Vector((-30+6*T,-38,22)),Vector((0,0,2.5)),lens=34,fstop=9.0)
    else: camera(Vector((-24+8*T,-34-8*T,22+16*T)),Vector((0,1,1)),lens=33,fstop=10.0)
else: raise SystemExit("unknown SCN")
for _o in bpy.data.objects:
    if _o.type=='LIGHT': _o.visible_camera=False; _o.visible_glossy=False if (_o.data.type=='AREA' and not _o.get('keepgloss')) else _o.visible_glossy
    if _o.type=='LIGHT' and _o.data.type in ('POINT','SPOT'): _o.visible_glossy=False; _o.visible_transmission=False   # no lamp hot-spots on the collector glass
if os.environ.get("NORENDER"): print("BUILD OK",SC,len(bpy.data.objects)); raise SystemExit(0)
S.cycles.samples=SMP
RP=os.path.splitext(OUT)[0]+'_raw.png'; S.render.image_settings.file_format='PNG'; S.render.filepath=RP
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
x=np.asarray(Image.open(RP).convert('RGB')).astype(np.float32)/255; os.remove(RP)
br=np.clip((x.max(-1,keepdims=True)-0.93)/0.07,0,1)*x
gimg=Image.fromarray((br*255).astype(np.uint8)); hh,ww,_=x.shape
g1=np.asarray(gimg.filter(ImageFilter.GaussianBlur(ww*0.006))).astype(np.float32)/255; g2=np.asarray(gimg.filter(ImageFilter.GaussianBlur(ww*0.022))).astype(np.float32)/255
x=1-(1-x)*(1-np.clip(g1*0.4+g2*0.25,0,1))
yy,xx=np.mgrid[0:hh,0:ww]; r=np.hypot((xx-ww/2)/(ww/2),(yy-hh/2)/(hh/2))
x=x*(1-0.3*np.clip(r-0.4,0,1)**1.6)[...,None]
k=0.5; x=(x*(1-0.07*k))**(1+0.22*k); x=x+0.05*k*np.sin((x-0.5)*np.pi)
l=(x*np.array([0.2126,0.7152,0.0722],dtype=np.float32)).sum(-1,keepdims=True); x=l+(x-l)*(1+0.3*k)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.5,percent=35,threshold=2)).save(OUT)
