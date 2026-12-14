# Five-second rule ("חוק 5 השניות"), line B, 14.12.2026. Units: 1 = 10 cm. Floor / bench top z=0.
# Starts from the library: caffeine set (studio, lights, finish pass, digits, hand rig via knuckles). New parts: kitchen floor,
# bread slice v2 (upgrade of bread/ score 6), bologna, bacteria v2 (upgrade of phone/ score 5), stopwatch, pipette, lab bench, carpet.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler
FD=os.path.dirname(os.path.abspath(__file__)); CD=os.path.join(FD,'..','caffeine')
_c=open(os.path.join(CD,'scenes.py')).read()
_head=_c.split("\n# ---------------- scenes ----------------")[0].replace("CD=os.path.dirname(os.path.abspath(__file__))","CD=%r"%CD)
exec(_head)
_fin=_c[_c.index("GLOSS_OK="):_c.index("if SCN in (1,11,4,14,9,10): beans")]
exec(_fin)
GLOSS_OK=GLOSS_OK+("micM","floorT","choc","bolo","germ","lcd","glassP","glove","bulb","drop","labtop","flask","dishg","grn")
S.view_settings.exposure=-0.5
random.seed(11)
U=T
# ---------------- helpers ----------------
def ss_(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
_IC={}
def _ico(sub):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.0)
    V=np.array([v.co[:] for v in bm.verts],np.float32); F=np.array([[v.index for v in f.verts] for f in bm.faces],np.int32); bm.free(); return V,F
def blobs(P,Rad,m,sub=2,sq=(1,1,1),name="blobs",rot=None):
    P=np.asarray(P,np.float32); Rad=np.asarray(Rad,np.float32)
    if len(P)==0: return None
    if sub not in _IC: _IC[sub]=_ico(sub)
    V,F=_IC[sub]; vv=(V*np.array(sq,np.float32))[None]*Rad[:,None,None]
    if rot is not None: vv=np.einsum('kij,kvj->kvi',rot,vv)
    vv=(vv+P[:,None,:]).reshape(-1,3); ff=(F[None]+(np.arange(len(P))*len(V))[:,None,None]).reshape(-1,3)
    me=bpy.data.meshes.new(name); me.vertices.add(len(vv)); me.vertices.foreach_set("co",vv.ravel())
    me.loops.add(len(ff)*3); me.loops.foreach_set("vertex_index",ff.ravel()); me.polygons.add(len(ff))
    me.polygons.foreach_set("loop_start",np.arange(0,len(ff)*3,3,dtype=np.int32)); me.polygons.foreach_set("loop_total",np.full(len(ff),3,dtype=np.int32))
    me.polygons.foreach_set("use_smooth",np.ones(len(ff),dtype=bool)); me.update(calc_edges=True)
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m); return o
def _rz(a):
    c,s=np.cos(a),np.sin(a); M=np.zeros((len(a),3,3),np.float32); M[:,0,0]=c; M[:,0,1]=-s; M[:,1,0]=s; M[:,1,1]=c; M[:,2,2]=1; return M
def flatpoly(name,pts,th,m_top,m_side,loc=(0,0,0),rot=(0,0,0),bev=0.0,disp=None):
    """extruded 2D outline; top/bottom faces get m_top (index 0), sides m_side (index 1)"""
    bm=bmesh.new(); vb=[bm.verts.new((x,y,-th/2)) for x,y in pts]; vt=[bm.verts.new((x,y,th/2)) for x,y in pts]
    fb=bm.faces.new(vb[::-1]); ft=bm.faces.new(vt); n=len(pts)
    for i in range(n):
        f=bm.faces.new((vb[i],vb[(i+1)%n],vt[(i+1)%n],vt[i])); f.material_index=1
    bmesh.ops.triangulate(bm,faces=[fb,ft])
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    me.materials.append(m_top); me.materials.append(m_side)
    for p in me.polygons: p.use_smooth=True
    if bev:
        b=o.modifiers.new("bv","BEVEL"); b.width=bev; b.segments=3; b.limit_method='ANGLE'
    rm=o.modifiers.new("rm","REMESH"); rm.mode='VOXEL'; rm.voxel_size=max(0.006,th/6) if disp else 1.0
    if not disp: o.modifiers.remove(rm)
    else:
        sm=o.modifiers.new("sm","SMOOTH"); sm.iterations=4; sm.factor=0.6
        tx=bpy.data.textures.new(name+"t",'CLOUDS'); tx.noise_scale=disp[0]; d=o.modifiers.new("d","DISPLACE"); d.texture=tx; d.strength=disp[1]; d.texture_coords='GLOBAL'
    o.location=loc; o.rotation_euler=rot; return o
# ---------------- materials ----------------
def floor_mat():
    m=bpy.data.materials.new("floorT"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); br=nt.nodes.new("ShaderNodeTexBrick"); br.offset=0.0; br.squash=1.0
    br.inputs["Color1"].default_value=(0.36,0.35,0.33,1); br.inputs["Color2"].default_value=(0.33,0.32,0.30,1); br.inputs["Mortar"].default_value=(0.16,0.15,0.14,1)
    br.inputs["Scale"].default_value=1.0/6.0; br.inputs["Mortar Size"].default_value=0.006; br.inputs["Brick Width"].default_value=1.0; br.inputs["Row Height"].default_value=1.0; br.inputs["Mortar Smooth"].default_value=0.3
    nt.links.new(tc.outputs["Object"],br.inputs["Vector"])
    # porcelain stone veining
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1.4; nz.inputs["Detail"].default_value=12; nz.inputs["Distortion"].default_value=1.5; nt.links.new(tc.outputs["Object"],nz.inputs[0])
    vr=nt.nodes.new("ShaderNodeValToRGB"); vr.color_ramp.elements[0].position=0.45; vr.color_ramp.elements[0].color=(1,1,1,1); vr.color_ramp.elements[1].position=0.7; vr.color_ramp.elements[1].color=(0.86,0.84,0.8,1); nt.links.new(nz.outputs["Fac"],vr.inputs[0])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0; nt.links.new(br.outputs["Color"],mx.inputs[6]); nt.links.new(vr.outputs[0],mx.inputs[7])
    sp=nt.nodes.new("ShaderNodeTexNoise"); sp.inputs["Scale"].default_value=900; sp.inputs["Detail"].default_value=4; nt.links.new(tc.outputs["Object"],sp.inputs[0])
    spr=nt.nodes.new("ShaderNodeMapRange"); spr.inputs["From Min"].default_value=0.62; spr.inputs["From Max"].default_value=0.7; spr.inputs["To Min"].default_value=1.0; spr.inputs["To Max"].default_value=0.75; nt.links.new(sp.outputs["Fac"],spr.inputs[0])
    mx2=nt.nodes.new("ShaderNodeMix"); mx2.data_type='RGBA'; mx2.blend_type='MULTIPLY'; mx2.inputs[0].default_value=1.0; nt.links.new(mx.outputs[2],mx2.inputs[6])
    cb=nt.nodes.new("ShaderNodeCombineXYZ"); [nt.links.new(spr.outputs[0],cb.inputs[k]) for k in range(3)]; nt.links.new(cb.outputs[0],mx2.inputs[7]); nt.links.new(mx2.outputs[2],b.inputs["Base Color"])
    rr=nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.62; rr.inputs["To Max"].default_value=0.28; nt.links.new(br.outputs["Fac"],rr.inputs[0]); nt.links.new(rr.outputs[0],b.inputs["Roughness"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.6; bp.inputs["Distance"].default_value=0.02; bp.invert=True; nt.links.new(br.outputs["Fac"],bp.inputs["Height"])
    sc=nt.nodes.new("ShaderNodeTexWave"); sc.wave_type='BANDS'; sc.inputs["Scale"].default_value=40; sc.inputs["Distortion"].default_value=30; nt.links.new(tc.outputs["Object"],sc.inputs[0])
    bp2=nt.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value=0.04; nt.links.new(sc.outputs["Fac"],bp2.inputs["Height"]); nt.links.new(bp2.outputs["Normal"],bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"],b.inputs["Normal"]); b.inputs["Specular IOR Level"].default_value=0.4
    return m
def crumb_mat():
    m=bpy.data.materials.new("crumb"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; tc=nt.nodes.new("ShaderNodeTexCoord")
    v=nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=70; v.feature='DISTANCE_TO_EDGE'; nt.links.new(tc.outputs["Object"],v.inputs[0])
    v2=nt.nodes.new("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value=26; nt.links.new(tc.outputs["Object"],v2.inputs[0])
    holes=nt.nodes.new("ShaderNodeMapRange"); holes.inputs["From Min"].default_value=0.12; holes.inputs["From Max"].default_value=0.3; nt.links.new(v2.outputs["Distance"],holes.inputs[0])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.80,0.67,0.45,1); cr.color_ramp.elements[1].color=(0.98,0.93,0.80,1); nt.links.new(holes.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs["Base Color"])
    ad=nt.nodes.new("ShaderNodeMath"); ad.operation='MULTIPLY'; nt.links.new(v.outputs["Distance"],ad.inputs[0]); nt.links.new(holes.outputs[0],ad.inputs[1])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.5; bp.inputs["Distance"].default_value=0.006; nt.links.new(ad.outputs[0],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.9; b.inputs["Subsurface Weight"].default_value=0.15; b.inputs["Subsurface Radius"].default_value=(1,0.7,0.4); b.inputs["Subsurface Scale"].default_value=0.02
    return m
CRUST=pm("crust",(0.30,0.13,0.05),0.75,bumps=(('noise',90,0.4,None),('voro',40,0.25,None)))
CRUMB=crumb_mat()
CHOC=pm("choc",(0.06,0.025,0.012),0.35,coat=0.4,bumps=(('noise',14,0.25,None),('wave',30,0.08,'X')))
def bolo_mat():
    m=bpy.data.materials.new("bolo"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; tc=nt.nodes.new("ShaderNodeTexCoord")
    v=nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=55; v.inputs["Randomness"].default_value=1.0; nt.links.new(tc.outputs["Object"],v.inputs[0])
    fat=nt.nodes.new("ShaderNodeMapRange"); fat.inputs["From Min"].default_value=0.05; fat.inputs["From Max"].default_value=0.12; fat.inputs["To Min"].default_value=1; fat.inputs["To Max"].default_value=0; nt.links.new(v.outputs["Distance"],fat.inputs[0])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=12; nz.inputs["Detail"].default_value=8; nt.links.new(tc.outputs["Object"],nz.inputs[0])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(0.62,0.20,0.17,1); cr.color_ramp.elements[1].color=(0.80,0.36,0.31,1); nt.links.new(nz.outputs["Fac"],cr.inputs[0])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; nt.links.new(fat.outputs[0],mx.inputs[0]); nt.links.new(cr.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(0.93,0.82,0.76,1); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.38; b.inputs["Subsurface Weight"].default_value=0.35; b.inputs["Subsurface Radius"].default_value=(1,0.35,0.25); b.inputs["Subsurface Scale"].default_value=0.03
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.15; nt.links.new(nz.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
BOLO=bolo_mat(); CASING=pm("bolo_c",(0.55,0.12,0.1),0.4)
GERM=pm("germ",(0.04,0.42,0.08),0.3,sss=0.5,sss_rad=(0.3,1,0.3),coat=0.6,emit=(0.1,0.8,0.15),es=0.7,bumps=(('noise',300,0.3,None),))
GERM2=pm("germ2",(0.30,0.55,0.04),0.3,sss=0.5,sss_rad=(0.6,1,0.3),coat=0.6,emit=(0.4,0.8,0.1),es=0.6,bumps=(('noise',300,0.3,None),))
# ---------------- objects ----------------
def floor(w=80,d=60):
    o=box("floor",(0,d/2-8,-0.05),(w,d,0.1),floor_mat()); return o
def bread_pts(w=1.05,h=1.15,n=48):
    """sandwich-loaf outline: squarish bottom part, wider domed top (mushroom), slightly uneven"""
    rr=random.Random(3); P=[]; hb=0.56*h; ht=0.44*h
    for i in range(n):
        t=i/n*2*math.pi; x=math.cos(t); y=math.sin(t)
        if y<0: px=w/2*math.copysign(abs(x)**0.4,x); py=-hb*abs(y)**0.4
        else:  px=w/2*1.1*x; py=ht*y
        P.append((px+rr.uniform(-0.006,0.006),py+0.06+rr.uniform(-0.006,0.006)))
    return P
def bread_slice(loc=(0,0,0),rot=(0,0,0),choc=True,th=0.12):
    root=bpy.data.objects.new("slice",None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=rot
    pts=bread_pts(); s=flatpoly("crumb",pts,th,CRUMB,CRUST,disp=(0.08,0.012)); s.parent=root
    # crust ring: slightly larger outline, thin, darker; shows as a real crust edge
    ring=flatpoly("crustR",[(x*1.035,y*1.03+0.004) for x,y in pts],th*1.02,CRUST,CRUST); ring.parent=root
    sd=ring.modifiers.new("sd","SOLIDIFY"); sd.thickness=0.002
    # cut the inside away: boolean difference with the crumb outline (leaves a ring)
    cutter=flatpoly("cut",[(x*0.995,y*0.995) for x,y in pts],th*1.3,CRUST,CRUST); cutter.hide_render=True; cutter.parent=root
    bo=ring.modifiers.new("b","BOOLEAN"); bo.operation='DIFFERENCE'; bo.object=cutter; bo.solver='EXACT'
    if choc:
        c=flatpoly("chocL",[(x*0.93,y*0.92) for x,y in pts],0.02,CHOC,CHOC,disp=(0.06,0.01)); c.location=(0,0,-th/2-0.008); c.parent=root
    return root
def bologna(loc=(0,0,0),rot=(0,0,0),r=0.5,wave=0.03):
    """flattened sphere (no fan artifacts) with a thin red casing at the rim and a gentle wave"""
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=96,v_segments=48,radius=1.0)
    for v in bm.verts:
        v.co.x*=r; v.co.y*=r; v.co.z*=0.014
    me=bpy.data.meshes.new("bolo"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("bolo",me); bpy.context.collection.objects.link(o); me.materials.append(BOLO)
    for p in me.polygons: p.use_smooth=True
    tx=bpy.data.textures.new("bw",'CLOUDS'); tx.noise_scale=0.6; d=o.modifiers.new("d","DISPLACE"); d.texture=tx; d.strength=wave; d.direction='Z'; d.mid_level=0.5
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=False,segments=96,radius1=r*0.995,radius2=r*0.995,depth=0.018)
    me2=bpy.data.meshes.new("cas"); bm.to_mesh(me2); bm.free(); c=bpy.data.objects.new("cas",me2); bpy.context.collection.objects.link(c); me2.materials.append(CASING)
    for p in me2.polygons: p.use_smooth=True
    dc=c.modifiers.new("d","DISPLACE"); dc.texture=tx; dc.strength=wave; dc.direction='Z'; dc.mid_level=0.5; c.parent=o
    o.location=loc; o.rotation_euler=rot
    return o
def germ_lawn(cx,cy,z,w,h,n=160,seed=1,sc=1.0,phase=0.0,name="g"):
    """bacteria v2: rods with rounded ends (bacilli), short chains and round cocci, wriggling with phase"""
    rr=np.random.default_rng(seed)
    x=cx+(rr.random(n)-0.5)*w; y=cy+(rr.random(n)-0.5)*h; a=rr.random(n)*6.283+0.6*np.sin(phase*6.283+rr.random(n)*6.283)
    x=x+0.02*sc*np.sin(phase*12.6+rr.random(n)*6.3); y=y+0.02*sc*np.cos(phase*11.0+rr.random(n)*6.3)
    L=rr.uniform(2.2,3.8,n); k=rr.random(n)<0.65
    o1=blobs(np.stack([x[k],y[k],np.full(k.sum(),z+0.012*sc)],1),np.full(k.sum(),0.012*sc),GERM,sub=2,sq=(2.8,1,0.9),rot=_rz(a[k]),name=name+"rods")
    m=(~k).sum(); P=[]
    for i in np.where(~k)[0]:
        for j in range(rr.integers(2,6)): P.append((x[i]+0.022*sc*j*np.cos(a[i]),y[i]+0.022*sc*j*np.sin(a[i]),z+0.011*sc))
    o2=blobs(P,np.full(len(P),0.011*sc),GERM2,sub=2,name=name+"cocci")
    return [o for o in (o1,o2) if o]
def stopwatch(loc,txt="0.0",s=1.0,rot=(math.radians(75),0,0)):
    root=bpy.data.objects.new("sw",None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=rot; root.scale=(s,s,s)
    chrome=pm("swc",(0.9,0.9,0.92),0.28); chrome.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=1.0
    body=cyl((0,0,0),0.55,0.18,chrome,rot=(0,0,0)); body.parent=root; bevel(body,0.04)
    face=cyl((0,0,0.092),0.47,0.01,pm("swf",(0.92,0.92,0.9),0.5)); face.parent=root
    lcd=box("lcd",(0,0,0.1),(0.62,0.26,0.01),pm("lcd",(0.70,0.76,0.62),0.3,emit=(0.70,0.78,0.6),es=0.25),0.01); lcd.parent=root
    t=digits(txt,(0,0,0.11),0.2,col=(0.03,0.04,0.03),rot=(0,0,0),es=0.0,name="lcdd"); t.parent=root
    for dx in (-0.22,0.22):
        b=cyl((dx,0,0),0.05,0.12,chrome,rot=(0,0,0)); b.parent=root; b.location=(dx*0.9,0.55,0.0); b.rotation_euler=(math.pi/2,0,0)
    cr=cyl((0,0.62,0),0.09,0.12,chrome,rot=(math.pi/2,0,0)); cr.parent=root
    ring=lathe_m("swr",[(0.0,0.13),(0.02,0.16),(0.06,0.16),(0.08,0.13)],chrome,ax='X'); ring.parent=root; ring.location=(0,0.74,0); ring.rotation_euler=(0,0,math.pi/2)
    return root
def chair(x,y,s=1.0):
    wood=pm("chw",(0.35,0.2,0.1),0.55,bumps=(('wave',20,0.2,'Z'),))
    for dx in (-2,2):
        for dy in (-2,2): cyl((x+dx*s,y+dy*s,2.3*s),0.13*s,4.6*s,wood)
    box("seat",(x,y,4.65*s),(4.6*s,4.6*s,0.25*s),wood,0.05)
    for dx in (-2,2): box("str",(x,y+dx*s,1.2*s),(4.0*s,0.12*s,0.18*s),wood,0.02)
def bin_can(x,y):
    st=pm("bin",(0.7,0.71,0.72),0.3); st.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=1.0
    cyl((x,y,2.5),1.3,5.0,st); cyl((x,y,5.05),1.33,0.12,st); box("pedal",(x,y-1.35,0.25),(0.9,0.4,0.12),pm("ped",(0.08,0.08,0.09),0.5),0.03)
def cabinets(y=9.0):
    door=pm("cabd",(0.28,0.36,0.40),0.45,bumps=(('noise',30,0.03,None),))
    for i in range(-4,5):
        box("cd%d"%i,(i*6.05,y,6.6),(5.95,0.4,11.6),door,0.06)
        box("hd%d"%i,(i*6.05+2.4,y-0.3,10.6),(0.18,0.2,1.6),pm("hnd",(0.12,0.12,0.13),0.4),0.06)
    box("kick",(0,y+0.2,0.4),(60,0.3,0.8),pm("kick",(0.18,0.17,0.16),0.6))
    box("ctop",(0,y-0.2,12.6),(60,1.6,0.5),pm("ctop",(0.32,0.3,0.28),0.4))
def kitchen_floor(cx=0,cy=0):
    floor(); cabinets(cy+9.0); chair(cx-9,cy+3.5,1.0); bin_can(cx+8.5,cy+5.5)
    box("mat",(cx+4.0,cy+6.5,0.01),(5,3.2,0.03),pm("matk",(0.45,0.18,0.12),0.95,bumps=(('voro',120,0.4,None),)),0.02)
    rr=random.Random(5)
    for k in range(14): sph((cx+rr.uniform(-2.5,2.5),cy+rr.uniform(-1.5,2.5),0.012),(0.02,0.016,0.012),CRUST,8)
def floor_lights(k=0.55,cx=0,cy=0):
    l=light('AREA',(cx-6,cy-7,8),3400*k,(1,0.9,0.78),size=6); aim(l,(cx,cy,0.2))
    l=light('AREA',(cx+8,cy-4,3),900*k,(0.72,0.86,1.0),size=6); aim(l,(cx,cy,0.3))
    l=light('AREA',(cx+1,cy+8,5),1600*k,(1,0.78,0.55),size=4); aim(l,(cx,cy,0.3))
def glove_mat():
    return pm("glove",(0.18,0.34,0.85),0.45,sss=0.2,sss_rad=(0.3,0.4,1.0),bumps=(('noise',400,0.1,None),))
def pipette(tip,ang=0.25):
    root=bpy.data.objects.new("pip",None); bpy.context.collection.objects.link(root); root.location=tip; root.rotation_euler=(ang,0,0)
    g=lathe_m("glassP",[(0.0,0.006),(0.25,0.018),(0.35,0.03),(1.3,0.03)],pm("glassP",(0.92,0.96,1.0),0.03,trans=1.0,ior=1.47),seg=32); g.parent=root
    liq=lathe_m("drop",[(0.02,0.0),(0.02,0.004),(0.3,0.022),(0.55,0.022),(0.55,0.0)],pm("drop",(0.55,0.85,0.4),0.05,trans=0.8,ior=1.34),seg=24); liq.parent=root
    b=lathe_m("bulb",[(1.25,0.035),(1.3,0.05),(1.45,0.07),(1.62,0.06),(1.7,0.0)],pm("bulb",(0.75,0.15,0.1),0.4,coat=0.5),seg=32); b.parent=root
    return root
def lab_bench():
    top=box("labtop",(0,0,-0.1),(40,16,0.2),pm("labtop",(0.88,0.89,0.9),0.35,bumps=(('noise',40,0.03,None),)),0.04)
    box("labwall",(0,8.5,6),(40,0.2,12),pm("lw",(0.78,0.82,0.83),0.6))
    glass=pm("flask",(0.93,0.97,1.0),0.03,trans=1.0,ior=1.47)
    lathe_m("flask",[(0,0.0),(0.02,0.9),(0.9,0.85),(1.5,0.22),(2.3,0.22),(2.35,0.26)],glass,loc=(-4.5,4.0,0),seg=48)
    cyl((-4.5,4.0,0.4),0.82,0.7,pm("grn",(0.3,0.75,0.4),0.1,trans=0.7))
    lathe_m("beaker",[(0,0.7),(1.6,0.7),(1.65,0.74)],glass,loc=(4.0,4.5,0),seg=48); cyl((4.0,4.5,0.35),0.68,0.6,pm("blu",(0.4,0.6,0.9),0.1,trans=0.7))
    for i in range(3):
        d=cyl((-1.5+1.6*i,2.6,0.05),0.6,0.1,pm("dishg",(0.92,0.97,1.0),0.1,trans=0.5,ior=1.45))
        cyl((-1.5+1.6*i,2.6,0.03),0.55,0.04,pm("agar",(0.85,0.72,0.35),0.3))
    rack=pm("rack",(0.9,0.9,0.88),0.5)
    box("rack",(6.5,2.0,0.6),(2.4,0.8,0.12),rack,0.02)
    for i in range(5): cyl((5.6+0.45*i,2.0,0.9),0.12,1.8,glass)
    box("note",(-6.5,0.5,0.03),(2.4,3.2,0.06),pm("paper",(0.92,0.91,0.86),0.8),0.01,rot=(0,0,0.2))
    # the test tile: a 10 cm floor tile on the bench
    box("ttile",(0,0,0.04),(1.0,1.0,0.08),pm("ttileM",(0.62,0.62,0.6),0.35,bumps=(("noise",200,0.05,None),)),0.01)
def carpet(cx,cy,w=4,d=3,density=1.0,col=(0.50,0.44,0.37)):
    base=box("carpb",(cx,cy,0.01),(w,d,0.02),pm("carpb",col,0.95),0.0)
    ps=base.modifiers.new("fib",'PARTICLE_SYSTEM'); st=ps.particle_system.settings
    st.type='HAIR'; st.count=int(2500*w*d*density); st.hair_length=0.09; st.emit_from='FACE'; st.use_emit_random=True; st.render_type='PATH'
    st.root_radius=1.0; st.tip_radius=0.4; st.radius_scale=0.004; st.use_advanced_hair=True; st.normal_factor=0.035; st.factor_random=0.006
    st.child_type='INTERPOLATED'; st.child_percent=6; st.rendered_child_count=6; st.child_radius=0.012; st.child_length=0.9; st.kink='CURL'; st.kink_amplitude=0.01; st.kink_frequency=3
    hm=bpy.data.materials.new("carpf"); hm.use_nodes=True; nt=hm.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=0.85
    base.data.materials.append(hm); st.material=len(base.data.materials)
    return base
def pinch_at(root,arm,pt,fingers=("thumb","index-finger")):
    bpy.context.view_layer.update(); tips=[]
    for f in fingers:
        for nm in (f+"-tip",f+"-phalanx-distal"):
            b=arm.pose.bones.get(nm)
            if b: tips.append(arm.matrix_world@b.head); break
    if not tips: return
    c=sum(tips,Vector())/len(tips); root.location=root.location+(Vector(pt)-c); bpy.context.view_layer.update()
# ---------------- scenes ----------------
FALL_Z=3.2
if SCN==1:     # hook: a chocolate slice falls in slow motion onto the kitchen floor, chocolate side down
    kitchen_floor(); floor_lights()
    t=eo(min(1,U/0.38)); land=U>=0.38
    z=0.07 if land else FALL_Z*(1-t)+0.07*t
    tilt=0.0 if land else math.radians(200-200*t)
    bread_slice((0,0.2,z),(tilt,math.radians(8),0.4+0.3*t))
    if land:   # a few crumbs pop up on impact
        k=min(1,(U-0.38)/0.25); rr=random.Random(2)
        for i in range(10):
            a=rr.uniform(0,6.3); d=0.4+0.6*k*rr.random(); h=0.25*math.sin(min(math.pi,k*math.pi))*rr.random()
            sph((0.6*math.cos(a)*d,0.2+0.5*math.sin(a)*d,0.015+h),(0.02,0.016,0.014),CRUMB,8)
    cp=lerp((-1.4,-3.3,0.95),(-1.1,-2.7,0.78),eo(U)); camera(cp,(0,0.2,0.2+0.6*(1-t)),lens=38,fstop=2.6)
elif SCN==2:   # a hand snatches the slice up; a stopwatch pops in and starts running
    kitchen_floor(); floor_lights()
    g=eo((U-0.2)/0.35); up=eo((U-0.45)/0.4)
    z=0.07+2.2*up
    sl=bread_slice((0,0.2,z),(math.radians(-160*up),0,0.7)); bpy.context.view_layer.update()
    edge=sl.matrix_world@Vector((0.52,0.05,0.0))
    FISTL={'index':(40,50,30),'middle':(42,52,30),'ring':(44,52,30),'pinky':(46,50,28)}
    root,arm,me=hand("h",'right',(0.6,-0.4,0),rot=FLAT,curl=FISTL,thumb=(40,30,20))
    root.location=(0.55,0.05,1.6); pinch_at(root,arm,tuple(edge+Vector((0,0,1.3*(1-g))))); arm_sleeve(arm,me,(0.12,0.16,0.26),L=4)
    sw_s=eo((U-0.05)/0.2); sw=stopwatch((-0.75,0.0,0.9),"%.1f"%max(0.0,(U-0.25)*3.0),0.4*max(0.01,sw_s))
    cp=lerp((-0.9,-4.0,1.3),(-0.6,-3.6,1.6),eo(U)); camera(cp,(0.3,0.2,0.75+0.6*up),lens=30,fstop=3.2)
elif SCN==3:   # lab: a gloved hand drips a green germ liquid onto a test tile
    lab_bench(); lights(0.55)
    pp=pipette((0.05,-0.1,0.35+0.05*math.sin(U*6)),ang=0.3)
    root,arm,me=hand("h",'right',(0,0,0),rot=(math.radians(70),math.radians(-80),math.radians(10)),curl={'index':(55,62,40),'middle':(62,70,45),'ring':(70,78,45),'pinky':(75,78,45)},thumb=(55,45,30),sk=glove_mat())
    tip=Vector((0.05,-0.1,0.35+0.05*math.sin(U*6))); bulb=tip+Euler((0.3,0,0)).to_matrix()@Vector((0,0,1.45)); pinch_at(root,arm,bulb); arm_sleeve(arm,me,(0.86,0.87,0.88),name="coat",L=4)
    dz=(U*2.2)%1.0
    sph((0.05,-0.18,max(0.08,0.32-0.3*dz)),(0.03,0.03,0.04),pm("drop",(0.4,0.85,0.35),0.05,trans=0.8,ior=1.34),16)
    for i,(px,py,r) in enumerate(((0.05,-0.15,0.12),(-0.2,0.1,0.08),(0.25,0.2,0.06))):
        sph((px,py,0.085),(r*min(1,U*1.5+0.3),r*min(1,U*1.5+0.3),0.012),pm("drop",(0.4,0.85,0.35),0.05,trans=0.8,ior=1.34),24)
    cp=lerp((2.2,-4.2,1.6),(1.7,-3.6,1.4),eo(U)); camera(cp,(0.15,-0.2,0.85),lens=34,fstop=4.0)
elif SCN in (4,5,6):   # floor macro: germs on the tile, the bologna lands (4), germs jump (5), percentage fills (6)
    if SCN!=4: floor()
    cabinets(9.0); floor_lights(0.8)
    if SCN!=4: germ_lawn(0,0.1,0.0,2.2,1.6,n=2000,seed=3,sc=0.45,phase=U)
    if SCN==4:
        # "Powers of Ten" dive: the bologna lands, then one continuous camera move falls onto the tile down to real microscopic
        # scale (1 unit = 10 cm, so 1 um = 1e-5). Cycles is unreliable below ~1e-4 units, so past D0 the world is scaled up by M
        # around the target and the camera stays at D0: the picture is identical to a camera at dist, with no precision loss.
        TG=Vector((0.0,0.05,0.0))
        t=eo(min(1,U/0.3)); k=ss_((U-0.3)/0.68) if U>0.3 else 0.0
        dist=2.2*(0.00045/2.2)**k; D0=0.2; M=max(1.0,D0/dist)
        def W_(v): return TG+(Vector(v)-TG)*M
        fl=box("floorM",tuple(W_((0,22,-0.05))),(80,60,0.1),floor_mat()); fl.scale=(M,M,M)
        bologna(tuple(W_((-0.58,0.1,0.03+1.8*(1-t)))),(math.radians(20*(1-t)),0,0.3)).scale=(M,M,M)
        rr=random.Random(8); grit=pm("grit",(0.13,0.11,0.09),0.9); grit2=pm("grit2",(0.42,0.38,0.33),0.9)
        for q in range(520):
            d_=10**rr.uniform(-3.3,-1.3); r_=min(10**rr.uniform(-4.2,-2.8),d_*0.25); a_=rr.uniform(0,6.28)
            g_=sph(tuple(W_((TG.x+d_*math.cos(a_),TG.y+d_*math.sin(a_),r_*0.3))),(r_*M*rr.uniform(0.6,1.2),r_*M*rr.uniform(0.5,1.0),r_*0.45*M),grit if q%3 else grit2,12)
            g_.rotation_euler=(rr.uniform(0,0.5),rr.uniform(0,0.5),rr.uniform(0,6.28))
        me=bpy.data.meshes.new("micro"); bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=220,y_segments=220,size=0.004*M)
        bm.to_mesh(me); bm.free(); mo=bpy.data.objects.new("micro",me); bpy.context.collection.objects.link(mo); mo.location=tuple(W_((TG.x,TG.y,0.000001)))
        for p_ in me.polygons: p_.use_smooth=True
        tx=bpy.data.textures.new("mic",'CLOUDS'); tx.noise_scale=0.00006*M; tx.noise_depth=4; dm=mo.modifiers.new("d","DISPLACE"); dm.texture=tx; dm.strength=0.000003*M; dm.texture_coords='GLOBAL'
        me.materials.append(pm("micM",(0.34,0.33,0.31),0.55))
        rq=np.random.default_rng(12); n=650; R_=0.0006
        P=np.stack([TG.x+(rq.random(n)-0.5)*R_*1.6,TG.y+(rq.random(n)-0.5)*R_*1.6,np.full(n,0.000009)],1)
        P[:,0]+=0.0000015*np.sin(U*30+rq.random(n)*6.3); P[:,1]+=0.0000015*np.cos(U*27+rq.random(n)*6.3)
        P=(P-np.array(TG,np.float32))*M+np.array(TG,np.float32)
        blobs(P,np.full(n,0.0000028*M),GERM,sub=2,sq=(3.6,1,0.9),rot=_rz(rq.random(n)*6.283+0.3*np.sin(U*8+rq.random(n)*6.3)),name="microgerms")
        m2=90; P2=np.stack([TG.x+(rq.random(m2)-0.5)*R_*1.6,TG.y+(rq.random(m2)-0.5)*R_*1.6,np.full(m2,0.0000085)],1)
        P2=(P2-np.array(TG,np.float32))*M+np.array(TG,np.float32)
        blobs(P2,np.full(m2,0.0000045*M),GERM2,sub=2,name="micrococci")
        el=math.radians(22+60*k); az=math.radians(-15+25*k)
        look=TG.lerp(Vector((-0.3,0.1,0.15)),(1-k)**3)
        look=W_(look); off=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*dist*M
        cam=camera(tuple(look+off),tuple(look+Vector((0,0,0.000009*k*M))),lens=40,fstop=2.8+6*k)
        cam.data.clip_start=max(dist*M*0.01,1e-4); cam.data.clip_end=400*M
    elif SCN==5:
        bologna((0.05,0.1,0.03),(0,0,0.3)); j=eo(U/0.6)
        rr=np.random.default_rng(8); n=90; a=rr.random(n)*6.28; d=np.sqrt(rr.random(n))*0.45
        P=np.stack([0.05+d*np.cos(a),0.1+d*np.sin(a),0.0+0.07*j+0.06*np.sin(np.clip(j,0,1)*np.pi)*rr.random(n)],1)
        blobs(P,np.full(n,0.012),GERM,sub=2,sq=(2.6,1,0.9),rot=_rz(rr.random(n)*6.28),name="jump")
        stopwatch((-0.9,0.5,0.35),"0.9" if U>0.55 else "%.1f"%(U/0.55*0.9),0.32)
        cp=lerp((0.5,-1.5,0.4),(0.3,-1.25,0.3),eo(U)); camera(cp,(0.0,0.1,0.06),lens=50,fstop=4.5)
    else:
        bologna((0.05,0.1,0.03),(0,0,0.3)); f=eo(U/0.7)
        rr=np.random.default_rng(9); n=int(30+900*f); a=rr.random(n)*6.28; d=np.sqrt(rr.random(n))*0.47
        blobs(np.stack([0.05+d*np.cos(a),0.1+d*np.sin(a),np.full(n,0.068)],1),np.full(n,0.011),GERM,sub=2,sq=(2.6,1,0.9),rot=_rz(rr.random(n)*6.28),name="cover")
        ang=0.9*U
        digits((">%d%%" if f>0.97 else "%d%%")%int(round(99*f)),(0.05,0.2,0.5),0.2,col=(0.85,0.03,0.02),rot=(math.radians(80),0,ang),es=0.8,name="num")
        ang=0.9*U; cp=(0.05+1.6*math.sin(ang),0.1-1.6*math.cos(ang),0.9-0.2*U); camera(cp,(0.05,0.15,0.2),lens=40,fstop=2.6)
elif SCN==7:   # calendar pages fly away; the germs on the tile are still moving
    floor(); cabinets(9.0); floor_lights(0.8)
    germ_lawn(0,0.1,0.0,2.2,1.6,n=2000,seed=3,sc=0.45,phase=U*3)
    paper=pm("paper",(0.94,0.93,0.9),0.7); red=pm("calr",(0.75,0.1,0.08),0.6)
    rr=random.Random(4); day=min(28,int(U*28)+1)
    box("calb",(-0.2,1.6,0.43),(0.75,0.12,0.85),paper,0.02); box("calt",(-0.2,1.58,0.89),(0.78,0.14,0.12),red,0.02)
    digits(str(day),(-0.2,1.53,0.38),0.36,col=(0.05,0.05,0.05),rot=(math.radians(90),0,0),name="calnum")
    for i in range(max(0,day-6),day-1):
        k=min(1.0,(U*28-i)/5.0)
        pg=bpy.data.objects.new("pgr",None); bpy.context.collection.objects.link(pg)
        pg.location=(-0.2+1.2*k+rr.uniform(-0.1,0.1),1.53+0.4*k,0.85+1.1*k); pg.rotation_euler=(math.radians(-80*k),math.radians(rr.uniform(-20,20)*k),math.radians(rr.uniform(-25,25)*k))
        b_=box("pg",(0,0,-0.42),(0.72,0.008,0.8),paper,0.0); b_.parent=pg
        nm=digits(str(i+1),(0,-0.01,-0.47),0.3,col=(0.08,0.08,0.08),rot=(math.radians(90),0,0),es=0.0,name="pgn"); nm.parent=pg
    cp=lerp((-0.5,-2.0,0.4),(-0.2,-1.7,0.55),eo(U)); camera(cp,(0.0,0.6,0.5),lens=36,fstop=2.6)
elif SCN in (8,10):   # carpet: the bologna (8) or the opening slice (10) lands on a carpet
    floor(); cabinets(9.0); floor_lights(0.8); carpet(0,0.3,5,4)
    t=eo(min(1,U/0.4)); z=0.12+2.0*(1-t)
    if SCN==8:
        bologna((0.05,0.1,z),(math.radians(25*(1-t)),0,0.3))
        germ_lawn(0,0.1,0.11,1.6,1.2,n=60,seed=5,sc=1.0,phase=U)
        cp=lerp((-0.7,-2.2,0.5),(-0.45,-1.7,0.32),eo(U)); camera(cp,(0,0.1,0.12+0.4*(1-t)),lens=46,fstop=2.2)
    else:
        bread_slice((0,0.2,z),(0.0,math.radians(4),0.7))
        cp=lerp((-1.0,-2.8,1.5),(-0.8,-2.3,1.2),eo(U)); camera(cp,(0,0.2,0.1),lens=36,fstop=3.0)
elif SCN==9:   # split: tile + bologna full of germs vs carpet + bologna almost clean
    floor(); cabinets(9.0); floor_lights(0.9)
    box("ttile",(-0.75,0.2,0.012),(1.3,1.3,0.024),pm("ttileM",(0.62,0.62,0.6),0.35,bumps=(("noise",200,0.05,None),)),0.01)
    bologna((-0.75,0.2,0.04),(0,0,0.2)); rr=np.random.default_rng(4); n=700; a=rr.random(n)*6.28; d=np.sqrt(rr.random(n))*0.47
    blobs(np.stack([-0.75+d*np.cos(a),0.2+d*np.sin(a),np.full(n,0.06)],1),np.full(n,0.008),GERM,sub=2,sq=(2.6,1,0.9),rot=_rz(rr.random(n)*6.28),name="cov")
    carpet(0.75,0.2,1.3,1.3)
    bologna((0.75,0.2,0.13),(0,0,0.5)); n=5; a=rr.random(n)*6.28; d=np.sqrt(rr.random(n))*0.45
    blobs(np.stack([0.75+d*np.cos(a),0.2+d*np.sin(a),np.full(n,0.168)],1),np.full(n,0.008),GERM,sub=2,sq=(2.6,1,0.9),rot=_rz(rr.random(n)*6.28),name="cov2")
    germ_lawn(0.75,0.2,0.04,1.25,1.25,n=260,seed=6,sc=0.45,phase=U)
    cp=lerp((0.0,-3.0,3.4),(0.0,-2.7,3.1),eo(U)); camera(cp,(0,0.25,0.05),lens=42,fstop=6.0)
finish()
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 35,fstop=8)
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=float(os.environ.get('AT','0.08'))
if os.environ.get('LITE','1')!='0':
    S.cycles.max_bounces=6; S.cycles.transmission_bounces=4; S.cycles.glossy_bounces=3; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
if OUT.lower().endswith((".jpg",".jpeg")): S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
