import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
# reuse the bread set: signature table, lights, materials, slice_obj, towel, plate, mold helpers
_src=open(os.path.join(HERE,'..','bread','scenes.py')).read()
exec(_src.replace("HERE=os.path.dirname(os.path.abspath(__file__))","HERE=os.path.join(%r,'..','bread')"%HERE).split("\nif SC==0:")[0])
import numpy as np
G=0.47                     # real centimetres -> table units (table is a giant set: a toilet is ~19 units wide)
R=random.Random(7)

# ---------------- materials ----------------
ceramic=mat("ceramic",(0.58,0.59,0.58),0.12,coat=1.0,noise=0.015,nscale=200)
try: ceramic.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.05
except Exception: pass
waterM=mat("waterM",(0.75,0.9,0.95),0.02,trans=1.0,ior=1.33)
chrome=mat("chromeP",(0.9,0.9,0.92),0.06,metal=1.0)
frameM=mat("frameP",(0.55,0.56,0.6),0.22,metal=1.0,noise=0.04,nscale=400)
glassB=mat("glassB",(0.01,0.012,0.016),0.03,coat=1.0)
seatM=mat("seatM",(0.92,0.92,0.9),0.18,coat=0.6)
def screen_mat(on=1.0):
    m=bpy.data.materials.new("screen"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); gr=nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type='DIAGONAL'
    nt.links.new(tc.outputs["Generated"],gr.inputs["Vector"]); cr=nt.nodes.new("ShaderNodeValToRGB"); e=cr.color_ramp.elements
    e[0].color=(0.05,0.08,0.45,1); e[1].color=(0.55,0.12,0.55,1); nt.links.new(gr.outputs["Fac"],cr.inputs[0])
    nt.links.new(cr.outputs["Color"],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=1.1*on
    b.inputs["Base Color"].default_value=(0.01,0.01,0.015,1); b.inputs["Roughness"].default_value=0.55; b.inputs["Specular IOR Level"].default_value=0.15; b.inputs["Coat Weight"].default_value=0.0
    return m
def smudge_mat():
    m=mat("smudge",(0.8,0.8,0.8),0.35,trans=0.0); nt=m.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value=0.12; return m
denim=bpy.data.materials.new("denim"); denim.use_nodes=True
_nt=denim.node_tree; _b=_nt.nodes["Principled BSDF"]; _tc=_nt.nodes.new("ShaderNodeTexCoord")
_w=_nt.nodes.new("ShaderNodeTexWave"); _w.inputs["Scale"].default_value=60; _w.bands_direction='DIAGONAL'; _nt.links.new(_tc.outputs["Object"],_w.inputs["Vector"])
_n=_nt.nodes.new("ShaderNodeTexNoise"); _n.inputs["Scale"].default_value=8; _n.inputs["Detail"].default_value=6; _nt.links.new(_tc.outputs["Object"],_n.inputs["Vector"])
_cr=_nt.nodes.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].color=(0.03,0.06,0.16,1); _cr.color_ramp.elements[1].color=(0.16,0.25,0.45,1)
_mx=_nt.nodes.new("ShaderNodeMath"); _mx.operation='MULTIPLY'; _nt.links.new(_w.outputs["Fac"],_mx.inputs[0]); _nt.links.new(_n.outputs["Fac"],_mx.inputs[1]); _nt.links.new(_mx.outputs[0],_cr.inputs[0])
_nt.links.new(_cr.outputs["Color"],_b.inputs["Base Color"]); _b.inputs["Roughness"].default_value=0.85
_bp=_nt.nodes.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value=0.4; _nt.links.new(_w.outputs["Fac"],_bp.inputs["Height"]); _nt.links.new(_bp.outputs["Normal"],_b.inputs["Normal"])
stitch=mat("stitch",(0.85,0.5,0.15),0.6)
# bacteria: golden staph grapes, purple rods, green / cream colony domes
staphM=mat("staph",(0.95,0.72,0.15),0.35,coat=0.6,emit=(0.6,0.4,0.05),es=0.15)
rodM=mat("rod",(0.55,0.2,0.75),0.3,coat=0.7,emit=(0.3,0.08,0.45),es=0.15)
colG=mat("colG",(0.25,0.75,0.35),0.3,coat=0.6)
colC=mat("colC",(0.92,0.85,0.66),0.3,coat=0.6)
laser=mat("laser",(0.1,0.8,0.2),0.2,emit=(0.12,1.0,0.22),es=3.5)

def _ico(sub):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.0)
    V=np.array([v.co[:] for v in bm.verts],dtype=np.float32); F=np.array([[v.index for v in f.verts] for f in bm.faces],dtype=np.int32); bm.free(); return V,F
_IC={}
def blobs(P,Rad,m,sub=2,sq=(1,1,1),name="blobs",rot=None):
    """many spheres in one mesh. sq = per-axis squash; rot = per-ball 3x3 matrices (rods)"""
    P=np.asarray(P,np.float32); Rad=np.asarray(Rad,np.float32)
    if len(P)==0: return None
    if sub not in _IC: _IC[sub]=_ico(sub)
    V,F=_IC[sub]; VV=V*np.array(sq,np.float32)
    vv=VV[None]*Rad[:,None,None]
    if rot is not None: vv=np.einsum('kij,kvj->kvi',rot,vv)
    vv=(vv+P[:,None,:]).reshape(-1,3); ff=(F[None]+(np.arange(len(P))*len(V))[:,None,None]).reshape(-1,3)
    me=bpy.data.meshes.new(name); me.vertices.add(len(vv)); me.vertices.foreach_set("co",vv.ravel())
    me.loops.add(len(ff)*3); me.loops.foreach_set("vertex_index",ff.ravel()); me.polygons.add(len(ff))
    me.polygons.foreach_set("loop_start",np.arange(0,len(ff)*3,3,dtype=np.int32)); me.polygons.foreach_set("loop_total",np.full(len(ff),3,dtype=np.int32))
    me.polygons.foreach_set("use_smooth",np.ones(len(ff),dtype=bool)); me.update(calc_edges=True)
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m); return o
def _rz(a):
    c,s=np.cos(a),np.sin(a); M=np.zeros((len(a),3,3),np.float32); M[:,0,0]=c; M[:,0,1]=-s; M[:,1,0]=s; M[:,1,1]=c; M[:,2,2]=1; return M
def germs(cx,cy,z,w,h,n=60,seed=1,sc=1.0,grow=1.0,parent=None):
    """bacteria lawn on a flat surface: colony domes, staph grape clusters, purple rods"""
    rr=np.random.default_rng(seed); objs=[]
    nc=int(n*grow)
    if nc<1: return objs
    # colony domes
    x=cx+(rr.random(nc)-0.5)*w; y=cy+(rr.random(nc)-0.5)*h; r=(0.08+0.22*rr.random(nc)**2)*sc*np.clip(grow*1.3,0,1)
    k=rr.random(nc)<0.55
    objs.append(blobs(np.stack([x[k],y[k],np.full(k.sum(),z)],1),r[k],colG,sq=(1,1,0.45),name="colG"))
    objs.append(blobs(np.stack([x[~k],y[~k],np.full((~k).sum(),z)],1),r[~k],colC,sq=(1,1,0.45),name="colC"))
    # staph grapes: clusters of tiny balls
    P=[]; Rr=[]
    for i in range(int(nc*0.7)):
        gx=cx+(rr.random()-0.5)*w; gy=cy+(rr.random()-0.5)*h
        for j in range(rr.integers(5,14)):
            a=rr.random()*6.283; d=rr.random()*0.07*sc; P.append((gx+d*np.cos(a),gy+d*np.sin(a),z+0.02*sc+rr.random()*0.05*sc)); Rr.append(0.022*sc)
    objs.append(blobs(P,Rr,staphM,sub=1,name="staph"))
    # rods
    m=int(nc*1.6); P=np.stack([cx+(rr.random(m)-0.5)*w,cy+(rr.random(m)-0.5)*h,np.full(m,z+0.02*sc)],1)
    objs.append(blobs(P,np.full(m,0.02*sc),rodM,sub=1,sq=(3.2,1,1),rot=_rz(rr.random(m)*6.283),name="rods"))
    objs=[o for o in objs if o]
    if parent:
        for o in objs: o.parent=parent
    return objs

def rr_outline(w,h,r,n=10):
    pts=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts
def slab(name,w,h,th,r,m,bev=0.0):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[bm.verts.new((x,y,0)) for x,y in rr_outline(w,h,r)]; f=bm.faces.new(vs)
    ex=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,0,th),verts=[e for e in ex["geom"] if isinstance(e,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    if bev: md=o.modifiers.new("bv","BEVEL"); md.width=bev; md.segments=4; md.limit_method='ANGLE'
    for p in me.polygons: p.use_smooth=True
    return o
def phone(loc=(0,0,0),rz=0.0,s=1.0,on=1.0,germ=0.0,clean=0.0,seed=3):
    """modern phone, real size 7.2 x 14.7 x 0.8 cm times s. returns the root empty; screen top is at z=0.8*s"""
    root=bpy.data.objects.new("phone",None); bpy.context.collection.objects.link(root)
    W_,H_,T_=7.2*s,14.7*s,0.8*s
    parts=[slab("pbody",W_,H_,T_,1.05*s,frameM,bev=0.12*s),
           slab("pglass",W_-0.12*s,H_-0.12*s,0.02*s,1.0*s,mat("pgl",(0.01,0.012,0.016),0.25,coat=0.5)),
           slab("pscreen",W_-0.5*s,H_-0.5*s,0.022*s,0.85*s,screen_mat(on)),
           slab("pisland",1.9*s,0.55*s,0.03*s,0.27*s,glassB)]
    parts[1].location=(0,0,T_-0.005*s); parts[2].location=(0,0,T_); parts[3].location=(0,H_/2-0.9*s,T_+0.002*s)
    # side buttons, speaker grille, usb port, back camera bump
    for (x,y,l) in ((W_/2+0.02*s,2.6*s,1.6*s),(-W_/2-0.02*s,3.4*s,0.9*s),(-W_/2-0.02*s,2.0*s,0.9*s)):
        parts.append(box("btn",(x,y,T_*0.55),(0.1*s,l,0.25*s),frameM,0.04*s))
    for i in range(6): parts.append(cyl((-0.9*s+i*0.36*s,-H_/2+0.01*s,T_*0.5),0.07*s,0.1*s,glassB,rot=(math.pi/2,0,0),seg=12))
    parts.append(box("usb",(0.9*s,-H_/2+0.02*s,T_*0.5),(0.9*s,0.1*s,0.28*s),glassB,0.12*s))
    parts.append(slab("bump",3.0*s,3.0*s,0.18*s,0.7*s,frameM,bev=0.05*s)); parts[-1].location=(-W_/2+1.8*s,H_/2-1.8*s,-0.17*s)
    for p in parts: p.parent=root
    if germ>0:
        # a clean stripe where the wipe passed (clean = fraction of screen wiped from the left)
        x0=-W_/2+0.3*s+clean*(W_-0.6*s); ww=(W_/2-0.3*s)-x0
        if ww>0.2*s:
            for o in germs((x0+W_/2-0.3*s)/2,0,T_+0.03*s,ww,H_-0.8*s,n=int(260*germ*ww/W_),seed=seed,sc=s,grow=1.0): o.parent=root
    root.location=loc; root.rotation_euler=(0,0,rz); return root

def lathe(name,prof,m,sy=1.0,oy=0.0,seg=96):
    """surface of revolution from (r,z) profile; ellipse stretched by sy along y, centre shifted forward by oy*r"""
    th=np.linspace(0,2*np.pi,seg,endpoint=False); pr=np.array(prof,np.float32); n=len(pr)
    V=np.zeros((n,seg,3),np.float32)
    V[...,0]=pr[:,0,None]*np.cos(th)[None]; V[...,1]=pr[:,0,None]*np.sin(th)[None]*sy-oy*pr[:,0,None]+(pr[:,2,None] if pr.shape[1]>2 else 0); V[...,2]=pr[:,1,None]
    i=np.arange(n-1)[:,None]; j=np.arange(seg)[None]; a=i*seg+j; b=i*seg+(j+1)%seg; c=(i+1)*seg+(j+1)%seg; d=(i+1)*seg+j
    F=np.stack([a,b,c,d],-1).reshape(-1,4).astype(np.int32)
    me=bpy.data.meshes.new(name); me.vertices.add(n*seg); me.vertices.foreach_set("co",V.reshape(-1))
    me.loops.add(len(F)*4); me.loops.foreach_set("vertex_index",F.ravel()); me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start",np.arange(0,len(F)*4,4,dtype=np.int32)); me.polygons.foreach_set("loop_total",np.full(len(F),4,dtype=np.int32))
    me.polygons.foreach_set("use_smooth",np.ones(len(F),dtype=bool)); me.update(calc_edges=True)
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m); return o
def toilet(loc=(0,0,0),lid_open=1.0,flush=0.0,phone_on_tank=False,germ_phone=0.0):
    """realistic close-coupled toilet in cm, scaled by G. faces -y. returns root and key points in world units"""
    root=bpy.data.objects.new("toilet",None); bpy.context.collection.objects.link(root)
    P=[]
    # pedestal + bowl outer shell, rim, inner bowl down to the water (one continuous lathe so nothing has seams)
    prof=[(10.5,0,5),(12.0,0.8,5),(11.2,2.5,4.8),(9.2,8,4.2),(9.4,16,3),(12.4,24,1.2),(16.0,31,0),(17.8,36.5,0),(18.3,38.8,0),(18.0,39.9,0),(17.0,40.2,0),
          (16.2,39.6,0),(15.4,37.5,0),(13.6,33.5,0),(11.0,29,0),(8.4,26.2,0),(6.6,25.0,0),(5.8,24.6,0)]
    P.append(lathe("bowl",prof,ceramic,sy=1.3,oy=0.0))
    w=lathe("water",[(6.4,25.2),(0.01,25.2)],waterM,sy=1.3); P.append(w)
    P.append(lathe("trap",[(5.9,24.6),(4.2,20),(0.01,20)],mat("trapD",(0.25,0.27,0.27),0.3),sy=1.3))
    # back block joining bowl to tank
    P.append(box("neck",(0,15,20),(22,14,40),ceramic,3.0))
    # tank
    P.append(box("tank",(0,21,58),(38,17,36),ceramic,2.2)); P.append(box("tlid",(0,21,76.6),(39.5,18.5,2.4),ceramic,1.0))
    fb=cyl((0,21,77.9),2.2,0.4,chrome,seg=48); P.append(fb); P.append(cyl((0,21,78.0),1.9,0.3,mat("fbI",(0.75,0.76,0.8),0.1,metal=1.0),seg=48))
    P.append(box("fbSplit",(0,21,78.2),(0.12,3.8,0.12),glassB,0))
    # seat: elliptical ring + hinge posts; lid hinged at the back
    tor=bpy.ops.mesh.primitive_torus_add(major_radius=15.2,minor_radius=1.4,major_segments=96,minor_segments=24,location=(0,-1.0,41.2)); so=bpy.context.object
    so.scale=(1,1.27,0.55); bpy.ops.object.shade_smooth(); put(so,seatM); P.append(so)
    for hx in (-7,7): P.append(box("hp",(hx,10.5,41.2),(3,3.5,2),seatM,1.0)); P.append(cyl((hx,11.0,41.8),0.9,2.6,chrome,rot=(0,math.pi/2,0),seg=24))
    ang=math.radians(-93*lid_open)
    lid=slab("lid",31,39,1.6,13.5,seatM,bev=0.6); lid.data.transform(Matrix.Translation((0,-19.5,0)))
    lid.location=(0,11.0,42.2); lid.rotation_euler=(ang,0,0); P.append(lid)
    if phone_on_tank:
        ph=phone((0,0,0),rz=math.radians(8),s=1.0,on=0.6,germ=germ_phone,seed=9); ph.location=(-8,19,77.8); P.append(ph)
    P.append(tubeP([(-14,23,44),(-14,24.5,30),(-14,26,10),(-14,30,4),(-14,34,4)],0.55,chrome))
    P.append(cyl((-14,23,45.5),1.0,2.6,chrome,seg=24)); P.append(box("valve",(-14,30,4),(2.2,2.2,2.2),chrome,0.5)); P.append(cyl((-14,30,6.0),0.9,1.4,chrome,seg=24))
    P.append(box("seam",(0,21,75.3),(38.2,17.2,0.12),mat("seamD",(0.2,0.2,0.2),0.6),0.05))
    # floor flange bolts caps
    for sx in (-1,1): P.append(sph((sx*9.5,-2,1.0),(1.0,1.0,0.7),ceramic,24))
    for p in P: p.parent=root
    root.scale=(G,G,G); root.location=loc; return root
def plume(cx,cy,z0,k=1.0,n=5000,seed=2):
    """flush aerosol: a turbulent jet rising from the bowl, lit like the laser-sheet study (green)"""
    rr=np.random.default_rng(seed); n=int(n*1.8); t=rr.random(n)**0.8
    hmax=150*k; hh=t*hmax                    # cm above the rim
    rad=6+hh*0.35+8*np.sin(hh*0.06+rr.random(n)*6)*np.clip(hh/40,0,1)
    a=rr.random(n)*6.283; d=rad*np.sqrt(rr.random(n))
    x=cx+d*np.cos(a)+np.sin(hh*0.05)*6; y=cy+d*np.sin(a)*0.8; z=z0+hh
    sz=(0.06+0.2*rr.random(n)**3)*(1-0.4*t)
    return blobs(np.stack([x,y,z],1)*G,sz*G*1.6,laser,sub=1,name="plume")
def bathroom_props(side=1):
    # toilet roll on holder, soap pump, folded towel, toothbrush cup, small plant
    tp=mat("tp",(0.93,0.93,0.9),0.8,noise=0.2,nscale=90)
    cyl((-20*side,-8,2.6),2.6,5.2,tp,rot=(math.pi/2,0,0.3),seg=48); cyl((-20*side,-8,2.6),0.9,5.3,mat("core",(0.55,0.4,0.25),0.8),rot=(math.pi/2,0,0.3),seg=32)
    sb=mat("soap",(0.55,0.85,0.9),0.05,trans=0.6,ior=1.4); cyl((22*side,-9,2.4),1.3,4.8,sb,seg=48); cyl((22*side,-9,5.2),0.5,0.8,chrome,seg=24); box("nozzle",(22*side+0.7,-9,5.6),(1.6,0.35,0.35),chrome,0.1)
    towel(19*side,9,-0.3*side,w=9,d=6.5)
    cup=mat("cup",(0.25,0.55,0.75),0.2,coat=0.8); cyl((-21*side,9,2.0),1.3,4.0,cup,seg=48)
    for i,cc in enumerate(((0.9,0.2,0.2),(0.2,0.6,0.9))):
        box("brush",(-21*side+0.3*(i*2-1),9,5.0),(0.25,0.25,6),mat("br%d"%i,cc,0.3,coat=0.6),0.1,rot=(0.15*(i*2-1),0.1,0))
    pot=mat("pot",(0.75,0.4,0.25),0.7,noise=0.2,nscale=30); cyl((8,15,1.3),1.6,2.6,pot,seg=48)
    leaf=mat("leaf",(0.12,0.4,0.12),0.4,coat=0.3)
    for i in range(9): a=i*0.7; sph((8+0.9*math.cos(a),15+0.9*math.sin(a),3.4+0.25*i%3),(0.45,0.18,1.3),leaf,16).rotation_euler=(0.5*math.cos(a),0.5*math.sin(a),a)

def pfill(f=1.0):
    # bathroom light: soft ceiling panel above, weak window-side fill from the left; no light from below
    light('AREA',(0,4,70),420*f,(1.0,0.95,0.88),size=40)
    light('AREA',(-45,-10,32),160*f,(0.85,0.9,1.0),size=20,rot=(0,math.radians(-70),0))
for o in bpy.data.objects:          # tame the stage key so white ceramic does not blow out
    if o.type=='LIGHT' and o.data.type=='AREA': o.data.energy*=0.6
# ---------------- scenes ----------------
if SC==0:      # the table: a phone lying face up, the toilet behind it
    toilet((6,10,0),lid_open=0.0); phone((3,-9,0),rz=math.radians(-20),s=0.95,on=1.0)
    bathroom_props(); pfill(); camera(Vector((-46,-60,30)),Vector((0,0,8)),lens=30,fstop=5.6)
elif SC==1:    # macro: the screen covered in colonies
    phone((0,0,0),rz=0,s=1.0,on=0.9,germ=1.0); bathroom_props(); pfill()
    camera(Vector((-2.4,-6.2,2.6)),Vector((-0.4,-1.0,0.85)),lens=50,fstop=2.2)
elif SC==2:    # clean toilet seat vs dirty screen, side by side
    toilet((7,8,0),lid_open=1.0); phone((0,-9,0),rz=math.radians(15),s=1.0,on=0.9,germ=1.0); bathroom_props(); pfill()
    camera(Vector((-20,-42,26)),Vector((2,0,10)),lens=34,fstop=4.0)
elif SC==3:    # in the pocket: warm, dark, touched all day
    jeans=bpy.data.objects.new("jeans",None); bpy.context.collection.objects.link(jeans)
    leg=box("leg",(0,0,7),(20,6,14),denim,2.9); pk=box("pocket",(0,-4.3,8.5),(13,0.4,9.5),denim,0.5)
    for o_,st in ((leg,0.35),(pk,0.18)):
        sd=o_.modifiers.new("sub","SUBSURF"); sd.levels=3; sd.render_levels=3
        tx=bpy.data.textures.new("fold","WOOD"); tx.wood_type='BANDNOISE'; tx.noise_scale=0.9; tx.turbulence=6
        dm=o_.modifiers.new("disp","DISPLACE"); dm.texture=tx; dm.strength=st
        for pp in o_.data.polygons: pp.use_smooth=True
    for x0,z0,x1,z1 in ((-6.3,4,-6.3,13),(6.3,4,6.3,13),(-6.3,4,6.3,4)): tubeP([(x0,-4.55,z0),(x1,-4.55,z1)],0.06,stitch)
    for x in (-6.0,6.0): cyl((x,-4.55,13.0),0.35,0.2,copper,rot=(math.pi/2,0,0),seg=24)
    ph=phone((0,0,0),s=1.0,on=0.35,germ=0.6); ph.rotation_euler=(math.radians(88),0,0); ph.location=(0,-3.15,11.6)
    light('POINT',(0,-3.6,12),25,(1.0,0.45,0.15))
    bathroom_props(); pfill()
    camera(Vector((-7,-21,17)),Vector((0,-3,14.5)),lens=45,fstop=2.8)
elif SC==4:    # flush with the lid up: the green cloud shoots up
    toilet((0,6,0),lid_open=1.0); plume(0,6/G-1.0,40,k=0.55); bathroom_props()
    light('AREA',(0,-6,60),90,(0.4,1.0,0.5),size=6); pfill()
    camera(Vector((-22,-40,22)),Vector((0,4,18)),lens=32,fstop=4.0)
elif SC==5:    # the cloud reaches 1.5 m: right where the phone sits on the tank
    toilet((0,6,0),lid_open=1.0,phone_on_tank=True,germ_phone=0.5); plume(0,6/G-1.0,40,k=1.0); bathroom_props()
    light('AREA',(0,-6,70),90,(0.4,1.0,0.5),size=6); pfill()
    camera(Vector((-30,-14,54)),Vector((-3,13,36)),lens=36,fstop=3.5)
elif SC==7:    # back at the table: from the screen to your sandwich
    bt=cutting_board(0,2,22,17)
    s1=slice_obj("b1",(4,1,bt),TH,w=10,h=11)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80,y_subdivisions=80,size=1,location=(0,0,0)); lo=bpy.context.object; lo.scale=(11.4,12.2,1); bpy.ops.object.transform_apply(scale=True)
    for v in lo.data.vertices:
        x,y=v.co.x,v.co.y; e=max(abs(x)/5.7,abs(y)/6.1); a_=math.atan2(y,x); v.co.z=0.35*math.sin(a_*13)*max(0,e-0.75)*4+0.05*math.sin(x*3)*math.cos(y*3)
    for pp in lo.data.polygons: pp.use_smooth=True
    put(lo,mat("lett",(0.32,0.68,0.12),0.35,coat=0.5,noise=0.25,nscale=6)); lo.location=(4,6.6,bt+TH+0.18)
    for i,(x,y) in enumerate(((1.8,-1.5+5.5),(6.4,-1.0+5.5),(4.2,3.2+5.5))):
        cyl((x,y,bt+TH+0.5),2.1,0.32,mat("tom%d"%i,(0.8,0.08,0.04),0.2,coat=0.8),seg=48); cyl((x,y,bt+TH+0.67),1.4,0.04,mat("tomi%d"%i,(0.95,0.35,0.25),0.25,coat=0.8),seg=48)
    box("cheese",(4.2,6.4,bt+TH+0.82),(9.2,9.2,0.14),mat("chz",(0.98,0.68,0.12),0.35,coat=0.3),0.03,rot=(0,0,0.6))
    s2=slice_obj("b2",(4,1,bt+TH+0.9),TH,w=10,h=11)
    phone((-8,-3,bt),rz=math.radians(-25),s=1.0,on=0.9,germ=1.0)
    rr=np.random.default_rng(4); m=140; t=rr.random(m); P=np.stack([-6+t*8,-2+t*3+rr.normal(0,0.6,m),np.full(m,bt+0.03)],1)
    blobs(P,0.05+0.06*rr.random(m),staphM,sub=2); kitchen(); pfill()
    camera(Vector((-14,-20,13)),Vector((-1,0,2.5)),lens=36,fstop=3.2)
elif SC==8:    # the fix: alcohol wipe across the screen, lid down
    toilet((12,12,0),lid_open=0.0); phone((2,-6,0),rz=math.radians(10),s=1.0,on=1.0,germ=1.0,clean=0.55)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1.0,location=(0,0,0)); wo=bpy.context.object
    wo.scale=(1.6,2.6,0.55); bpy.ops.object.transform_apply(scale=True)
    tx=bpy.data.textures.new("crump","VORONOI"); tx.noise_scale=0.45
    dm=wo.modifiers.new("disp","DISPLACE"); dm.texture=tx; dm.strength=0.45
    tx2=bpy.data.textures.new("crump2","CLOUDS"); tx2.noise_scale=0.25; dm2=wo.modifiers.new("disp2","DISPLACE"); dm2.texture=tx2; dm2.strength=0.2
    for pp in wo.data.polygons: pp.use_smooth=True
    put(wo,mat("wipe",(0.92,0.93,0.95),0.25,coat=0.8,noise=0.35,nscale=40))
    import mathutils as _mu; ang=math.radians(10); rp=_mu.Vector((0.4,0,0)); rp.rotate(_mu.Euler((0,0,ang)))
    wo.location=(2+rp.x+0.9,-6+rp.y,1.25); wo.rotation_euler=(0.1,0.05,ang)
    for k_ in range(30): sph((2+rp.x-0.3-R.uniform(0,2.2),-6+rp.y+R.uniform(-5,5),0.84),(R.uniform(.03,.08),)*2+(0.02,),mat("wet",(0.9,0.95,1.0),0.02,trans=1.0,ior=1.33),16)
    bathroom_props(); pfill()
    camera(Vector((-8,-24,15)),Vector((2,-4,1)),lens=38,fstop=3.0)
else: raise SystemExit("unknown SCN")
S.cycles.samples=SMP
RP=os.path.splitext(OUT)[0]+'_raw.png'; S.render.image_settings.file_format='PNG'; S.render.filepath=RP
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
x=np.asarray(Image.open(RP).convert('RGB')).astype(np.float32)/255; os.remove(RP)
hh,ww,_=x.shape; yy,xx=np.mgrid[0:hh,0:ww]; r=np.hypot((xx-ww/2)/(ww/2),(yy-hh/2)/(hh/2))
x=x*(1-0.3*np.clip(r-0.4,0,1)**1.6)[...,None]
k=0.5; x=(x*(1-0.07*k))**(1+0.22*k); x=x+0.05*k*np.sin((x-0.5)*np.pi)
l=(x*np.array([0.2126,0.7152,0.0722],dtype=np.float32)).sum(-1,keepdims=True); x=l+(x-l)*(1+0.3*k)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.5,percent=35,threshold=2)).save(OUT)
