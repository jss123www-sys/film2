import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
# reuse the bread set: signature table, lights, materials, slice_obj, towel, plate, mold helpers
_src=open(os.path.join(HERE,'..','bread','scenes.py')).read()
exec(_src.replace("HERE=os.path.dirname(os.path.abspath(__file__))","HERE=os.path.join(%r,'..','bread')"%HERE).split("\nif SC==0:")[0])
import numpy as np
G=0.47                     # real centimetres -> table units (table is a giant set: a toilet is ~19 units wide)
R=random.Random(7)

# ---------------- materials ----------------
ceramic=mat("ceramic",(0.5,0.51,0.5),0.14,coat=1.0,noise=0.015,nscale=200)
try: ceramic.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.05
except Exception: pass
waterM=mat("waterM",(0.75,0.9,0.95),0.02,trans=1.0,ior=1.33)
chrome=mat("chromeP",(0.9,0.9,0.92),0.06,metal=1.0)
frameM=mat("frameP",(0.55,0.56,0.6),0.22,metal=1.0,noise=0.04,nscale=400)
glassB=mat("glassB",(0.01,0.012,0.016),0.03,coat=1.0)
seatM=mat("seatM",(0.6,0.6,0.58),0.2,coat=0.5)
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
_w=_nt.nodes.new("ShaderNodeTexWave"); _w.inputs["Scale"].default_value=9; _w.bands_direction='DIAGONAL'; _nt.links.new(_tc.outputs["Object"],_w.inputs["Vector"])
_n=_nt.nodes.new("ShaderNodeTexNoise"); _n.inputs["Scale"].default_value=8; _n.inputs["Detail"].default_value=6; _nt.links.new(_tc.outputs["Object"],_n.inputs["Vector"])
_cr=_nt.nodes.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].color=(0.05,0.09,0.22,1); _cr.color_ramp.elements[1].color=(0.28,0.38,0.6,1)
_mx=_nt.nodes.new("ShaderNodeMath"); _mx.operation='MULTIPLY'; _nt.links.new(_w.outputs["Fac"],_mx.inputs[0]); _nt.links.new(_n.outputs["Fac"],_mx.inputs[1]); _nt.links.new(_mx.outputs[0],_cr.inputs[0])
_nt.links.new(_cr.outputs["Color"],_b.inputs["Base Color"]); _b.inputs["Roughness"].default_value=0.85
_bp=_nt.nodes.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value=0.4; _nt.links.new(_w.outputs["Fac"],_bp.inputs["Height"]); _nt.links.new(_bp.outputs["Normal"],_b.inputs["Normal"])
stitch=mat("stitch",(0.85,0.5,0.15),0.6)
# bacteria: golden staph grapes, purple rods, green / cream colony domes
staphM=mat("staph",(0.95,0.72,0.15),0.35,coat=0.6,emit=(0.6,0.4,0.05),es=0.15)
rodM=mat("rod",(0.55,0.2,0.75),0.3,coat=0.7,emit=(0.3,0.08,0.45),es=0.15)
colG=mat("colG",(0.25,0.75,0.35),0.3,coat=0.6)
colC=mat("colC",(0.92,0.85,0.66),0.3,coat=0.6)
laser=mat("laser",(0.03,0.6,0.08),0.2,emit=(0.04,1.0,0.1),es=2.2)

def _ico(sub):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.0)
    V=np.array([v.co[:] for v in bm.verts],dtype=np.float32); F=np.array([[v.index for v in f.verts] for f in bm.faces],dtype=np.int32); bm.free(); return V,F
_IC={}
def blobs(P,Rad,m,sub=2,sq=(1,1,1),name="blobs",rot=None,hl=None):
    """many spheres in one mesh. sq = per-axis squash; rot = per-ball 3x3 matrices (rods)"""
    P=np.asarray(P,np.float32); Rad=np.asarray(Rad,np.float32)
    if len(P)==0: return None
    if sub not in _IC: _IC[sub]=_ico(sub)
    V,F=_IC[sub]; VV=V*np.array(sq,np.float32)
    vv=VV[None]*Rad[:,None,None]
    if hl is not None: vv=vv+np.sign(VV[None,:,0:1])*np.stack([np.asarray(hl,np.float32),np.zeros(len(P),np.float32),np.zeros(len(P),np.float32)],1)[:,None,:]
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
def phone(loc=(0,0,0),rz=0.0,s=1.0,on=1.0,germ=0.0,clean=0.0,seed=3,macro=True):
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
    if germ>0 and germ<0.0:
        pass
    if germ>0 and not macro:
        sm=bpy.data.materials.new("smudge"); sm.use_nodes=True; nt=sm.node_tree; b=nt.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value=(0.85,0.85,0.8,1); b.inputs["Roughness"].default_value=0.6
        tc=nt.nodes.new("ShaderNodeTexCoord"); w=nt.nodes.new("ShaderNodeTexWave"); w.wave_type='RINGS'; w.inputs["Scale"].default_value=6/s; w.inputs["Distortion"].default_value=4
        n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=1.2/s; n.inputs["Detail"].default_value=4
        nt.links.new(tc.outputs["Object"],w.inputs["Vector"]); nt.links.new(tc.outputs["Object"],n.inputs["Vector"])
        cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.56; cr.color_ramp.elements[1].position=0.66; nt.links.new(n.outputs["Fac"],cr.inputs[0])
        mu=nt.nodes.new("ShaderNodeMath"); mu.operation='MULTIPLY'; nt.links.new(cr.outputs["Color"],mu.inputs[0]); nt.links.new(w.outputs["Fac"],mu.inputs[1])
        mu2=nt.nodes.new("ShaderNodeMath"); mu2.operation='MULTIPLY'; mu2.inputs[1].default_value=0.3*germ; nt.links.new(mu.outputs[0],mu2.inputs[0]); nt.links.new(mu2.outputs[0],b.inputs["Alpha"])
        cw=(W_-0.6*s)*(1-clean); ov=slab("smudgeL",cw,H_-0.6*s,0.004*s,min(0.8*s,cw/2.1),sm); ov.location=((W_-0.6*s)/2-cw/2,0,T_+0.024*s); ov.parent=root
        rr_=np.random.default_rng(seed); k_=int(900*germ); Pd=np.stack([rr_.uniform(W_/2-0.4*s-cw,W_/2-0.4*s,k_),rr_.uniform(-H_/2+0.4*s,H_/2-0.4*s,k_),np.full(k_,T_+0.03*s)],1)
        d_=blobs(Pd,rr_.uniform(0.008,0.022,k_)*s,mat("speck",(0.75,0.72,0.6),0.5),sub=1,sq=(1,1,0.5)); d_.parent=root
    if germ>0 and macro:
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
    prof=[(10.0,0,5),(11.4,0.8,5),(10.6,2.5,4.8),(8.4,8,4.2),(8.6,16,3),(12.0,24,1.2),(16.0,31,0),(17.8,36.5,0),(18.3,38.8,0),(18.0,39.9,0),(17.0,40.2,0),
          (16.2,39.6,0),(15.4,37.5,0),(13.6,33.5,0),(11.0,29,0),(8.4,26.2,0),(6.6,25.0,0),(5.8,24.6,0)]
    P.append(lathe("bowl",prof,ceramic,sy=1.35,oy=0.0))
    wet=lathe("wet",[(15.0,37.0,0),(13.4,33.2,0),(10.8,28.8,0),(8.2,26.1,0)],mat("wetC",(0.5,0.52,0.5),0.05,coat=1.0),sy=1.35); wet.location=(0,0,0.06); P.append(wet)
    for bx,by in ((-9,-14),(9,-14),(-11,4),(11,4)): P.append(sph((bx,by,40.6),(1.0,1.0,0.5),mat("bump",(0.85,0.85,0.83),0.5),16))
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
    P.append(tubeP([(-14,23,44),(-14,24.5,30),(-14,26,10),(-14,28,2.5)],0.55,chrome))
    P.append(cyl((-14,23,45.5),1.0,2.6,chrome,seg=24)); P.append(box("valve",(-14,27.5,4.5),(2.2,2.2,2.2),chrome,0.5)); P.append(cyl((-14,27.5,6.5),0.9,1.4,chrome,seg=24)); P.append(cyl((-14,28,0.8),2.0,0.5,chrome,seg=32))
    P.append(box("seam",(0,21,75.3),(38.2,17.2,0.12),mat("seamD",(0.2,0.2,0.2),0.6),0.05))
    # floor flange bolts caps
    for sx in (-1,1): P.append(sph((sx*9.5,-2,1.0),(1.0,1.0,0.7),ceramic,24))
    for p in P: p.parent=root
    rugo=slab('rugO',56,62,1.2,22,mat('rugM',(0.5,0.58,0.68),1.0,noise=0.5,nscale=140),bev=0.5); rugo.location=(0,6,-0.6); rugo.parent=root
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
    # bath mat under the toilet and a toilet brush holder beside it
    rug=bpy.data.materials.new("rug"); rug.use_nodes=True; _t=rug.node_tree; _bb=_t.nodes["Principled BSDF"]; _bb.inputs["Base Color"].default_value=(0.55,0.62,0.7,1); _bb.inputs["Roughness"].default_value=1.0
    _nn=_t.nodes.new("ShaderNodeTexNoise"); _nn.inputs["Scale"].default_value=180; _bp=_t.nodes.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value=0.9; _t.links.new(_nn.outputs["Fac"],_bp.inputs["Height"]); _t.links.new(_bp.outputs["Normal"],_bb.inputs["Normal"])
    try: _bb.inputs["Sheen Weight"].default_value=1.0
    except Exception: pass
    globals()['_rugM']=rug
    hold=mat("bh",(0.8,0.8,0.82),0.2,metal=1.0,noise=0.05,nscale=200)
    cyl((-13*side,13,2.2),1.6,4.4,hold,seg=48); cyl((-13*side,13,4.5),1.7,0.25,hold,seg=48); cyl((-13*side,13,8.5),0.28,8,mat("bhh",(0.15,0.15,0.16),0.3,coat=0.5),seg=24)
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

# ---------- micro world + jeans helpers ----------
def _align(T):
    """rotation matrices whose local x axis points along each tangent"""
    T=T/np.linalg.norm(T,axis=1,keepdims=True); up=np.tile(np.array([0,0,1.0],np.float32),(len(T),1))
    up[np.abs(T[:,2])>0.9]=[0,1,0]; Y=np.cross(up,T); Y/=np.linalg.norm(Y,axis=1,keepdims=True); Z=np.cross(T,Y)
    return np.stack([T,Y,Z],2).astype(np.float32)
def dashes(pts,m,r=0.05,ln=0.35,gap=0.25,name="stitch",off=(0,0,0)):
    """stitching: little thread capsules along a polyline"""
    pts=np.asarray(pts,np.float64); seg=np.diff(pts,axis=0); L=np.linalg.norm(seg,axis=1); cum=np.concatenate([[0],np.cumsum(L)])
    t=np.arange(ln/2,cum[-1],ln+gap); P=[];Tn=[]
    for x in t:
        i=min(np.searchsorted(cum,x)-1,len(seg)-1); f=(x-cum[i])/max(L[i],1e-9); P.append(pts[i]+seg[i]*f+np.array(off)); Tn.append(seg[i])
    P=np.array(P,np.float32); return blobs(P,np.full(len(P),r,np.float32),m,sub=2,sq=(ln/(2*r),1,0.8),rot=_align(np.array(Tn,np.float32)),name=name)
def bump_mat(name,col,rough=0.4,coat=0.3,sc=8.0,st=0.5,emit=None,es=0.0,trans=0.0,sss=0.0):
    m=mat(name,col,rough,coat=coat,emit=emit,es=es,trans=trans); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=sc; n.inputs["Detail"].default_value=6
    nt.links.new(tc.outputs["Object"],n.inputs["Vector"]); bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=st
    nt.links.new(n.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    if sss:
        try: b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=(0.6,0.5,0.3)
        except Exception: pass
    return m
def subpixel_mat():
    from PIL import Image as _I
    import tempfile
    a=np.zeros((48,48,3),np.uint8)
    for i,c in enumerate(((255,40,40),(40,255,60),(50,80,255))): a[6:42,2+i*16:13+i*16]=c
    p=os.path.join(tempfile.gettempdir(),"subpx.png"); _I.fromarray(a).save(p)
    m=bpy.data.materials.new("subpx"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(0.09,0.09,1)
    nt.links.new(tc.outputs["Object"],mp.inputs["Vector"]); im=nt.nodes.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(p); im.interpolation='Closest'
    nt.links.new(mp.outputs["Vector"],im.inputs["Vector"]); nt.links.new(im.outputs["Color"],b.inputs["Emission Color"]); ln=nt.nodes.new("ShaderNodeVectorMath"); ln.operation='LENGTH'; nt.links.new(tc.outputs["Object"],ln.inputs[0])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=25; mr.inputs["From Max"].default_value=70; mr.inputs["To Min"].default_value=0.9; mr.inputs["To Max"].default_value=0.0
    nt.links.new(ln.outputs["Value"],mr.inputs["Value"]); nt.links.new(mr.outputs["Result"],b.inputs["Emission Strength"])
    b.inputs["Base Color"].default_value=(0,0,0,1); return m
def glass_top():
    """cover glass seen at micro scale: fingerprint ridges, scratches, oily sheen"""
    m=bpy.data.materials.new("cglass"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(0.9,0.92,0.95,1); b.inputs["Transmission Weight"].default_value=1.0; b.inputs["Roughness"].default_value=0.12; b.inputs["IOR"].default_value=1.5
    tc=nt.nodes.new("ShaderNodeTexCoord"); w=nt.nodes.new("ShaderNodeTexWave"); w.wave_type='RINGS'; w.inputs["Scale"].default_value=0.09; w.inputs["Distortion"].default_value=6; w.inputs["Detail"].default_value=3
    mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(-25,40,0); nt.links.new(tc.outputs["Object"],mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"],w.inputs["Vector"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.35; nt.links.new(w.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
def _sticks(B,T,r_,m):
    ang=np.array([0,2.094,4.189],dtype=np.float32); ring=np.stack([np.cos(ang),np.sin(ang),np.zeros(3)],1).astype(np.float32)*r_
    vv=np.concatenate([B[:,None,:]+ring[None],T[:,None,:]+ring[None]*0.4],1).reshape(-1,3)
    base=np.array([[0,1,4],[0,4,3],[1,2,5],[1,5,4],[2,0,3],[2,3,5]],dtype=np.int32); ff=(base[None]+(np.arange(len(B))*6)[:,None,None]).reshape(-1,3)
    me=bpy.data.meshes.new("pili"); me.vertices.add(len(vv)); me.vertices.foreach_set("co",vv.ravel()); me.loops.add(len(ff)*3); me.loops.foreach_set("vertex_index",ff.ravel()); me.polygons.add(len(ff))
    me.polygons.foreach_set("loop_start",np.arange(0,len(ff)*3,3,dtype=np.int32)); me.polygons.foreach_set("loop_total",np.full(len(ff),3,dtype=np.int32)); me.update(calc_edges=True)
    o=bpy.data.objects.new("pili",me); bpy.context.collection.objects.link(o); me.materials.append(m); return o
def bacteria_field(X,Y,n_rod=70,n_cl=26,n_chain=10,seed=5,z=0.0):
    rr=np.random.default_rng(seed)
    rodM2=bump_mat("rodB",(0.3,0.55,0.45),0.35,coat=0.4,sc=11.0,st=0.3,sss=0.6)
    piliM=mat("pili",(0.75,0.9,0.8),0.4)
    capM=mat("capsule",(0.7,0.9,0.85),0.08,trans=0.9,ior=1.33)
    cocM=bump_mat("coc",(0.92,0.6,0.12),0.4,coat=0.35,sc=14.0,st=0.45,sss=0.5)
    strM=bump_mat("strep",(0.55,0.3,0.7),0.4,coat=0.35,sc=14.0,st=0.45,sss=0.5)
    flaM=mat("flag",(0.8,0.7,0.95),0.4)
    slime=mat("slime",(0.6,0.75,0.7),0.05,trans=0.7,ior=1.35,coat=1.0)
    # rods (bacilli) with a translucent capsule and whip-like flagella
    P=np.stack([rr.uniform(*X,n_rod),rr.uniform(*Y,n_rod),np.full(n_rod,z+0.42)],1); a=rr.random(n_rod)*6.283; L=rr.uniform(2.2,3.4,n_rod)
    blobs(P,np.full(n_rod,0.42),rodM2,sub=3,sq=(1.0,1,1),name="rods0")  # placeholder replaced below
    bpy.data.objects.remove(bpy.data.objects["rods0"],do_unlink=True)
    for i in range(n_rod):
        hl_=L[i]/2-0.42
        blobs(P[i:i+1],np.array([0.42]),rodM2,sub=3,rot=_rz(np.array([a[i]])),hl=[hl_],name="rod")
        blobs(P[i:i+1],np.array([0.5]),capM,sub=3,rot=_rz(np.array([a[i]])),hl=[hl_],name="cap")
        # pili: short straight hairs all over the cell
        k=110; u_=rr.uniform(-1,1,k); ph_=rr.uniform(0,6.283,k); d=np.array([np.cos(a[i]),np.sin(a[i]),0]); nrm=np.array([-d[1],d[0],0]); up=np.array([0,0,1.0])
        base=[]; tip=[]
        for uu,pp in zip(u_,ph_):
            out=nrm*np.cos(pp)+up*np.sin(pp); ex=abs(uu)>0.85; o2=out*(1-0.5*ex)+d*np.sign(uu)*0.7*ex; o2=o2/np.linalg.norm(o2); bpt=P[i]+d*uu*hl_+o2*0.47; base.append(bpt); tip.append(bpt+o2*rr.uniform(0.18,0.4)+rr.normal(0,0.04,3))
        _sticks(np.array(base,np.float32),np.array(tip,np.float32),0.007,piliM)
        if i%5==0: blobs(P[i:i+1],np.array([0.3]),rodM2,sub=3,sq=(0.5,1.3,1.3),rot=_rz(np.array([a[i]])),name="septum")
        if i%2==0:
            d=np.array([np.cos(a[i]),np.sin(a[i]),0]); e=P[i]+d*(L[i]/2); nrm=np.array([-d[1],d[0],0]); ph=rr.random()*6
            pts=[tuple(e+d*k*0.55+nrm*0.3*math.sin(k*1.1+ph)+np.array([0,0,-0.3*k/12])) for k in range(13)]
            pts[-1]=(pts[-1][0],pts[-1][1],max(z+0.05,pts[-1][2])); tubeP(pts,0.03,flaM)
    # staph grape clusters
    Pc=[];Rc=[]
    for i in range(n_cl):
        c=np.array([rr.uniform(*X),rr.uniform(*Y),z+0.45]); k=rr.integers(3,8); pts_=[c]
        for j in range(k):
            b_=pts_[rr.integers(len(pts_))]; v=rr.normal(0,1,3); v[2]=abs(v[2])*0.4; v=v/np.linalg.norm(v)*0.82; pts_.append(b_+v)
        for q in pts_: Pc.append(q); Rc.append(0.45)
    blobs(Pc,Rc,cocM,sub=3,name="staphC")
    # strep chains
    Ps=[]
    for i in range(n_chain):
        c=np.array([rr.uniform(*X),rr.uniform(*Y),z+0.45]); d=rr.normal(0,1,3); d[2]=0; d/=np.linalg.norm(d)
        for j in range(rr.integers(6,14)): c=c+d*0.82; d=d+rr.normal(0,0.25,3)*[1,1,0]; d/=np.linalg.norm(d); Ps.append(c.copy())
    blobs(Ps,np.full(len(Ps),0.42),strM,sub=3,name="strep")
    # biofilm slime puddles
    Pm=np.stack([rr.uniform(*X,14),rr.uniform(*Y,14),np.full(14,z)],1); blobs(Pm,rr.uniform(1.5,4,14),slime,sub=4,sq=(1,0.8,0.12),name="slime")
# ---------------- scenes ----------------
if SC==0:      # the table: a phone lying face up, the toilet behind it
    toilet((6,10,0),lid_open=0.0); phone((3,-9,0),rz=math.radians(-20),s=0.95,on=1.0)
    bathroom_props(); pfill(); camera(Vector((-46,-60,30)),Vector((0,0,8)),lens=30,fstop=5.6)
elif SC==1:    # deep zoom: the glass of the screen at bacteria scale, pixels glowing underneath
    for o in list(bpy.data.objects):
        if o.type in ('MESH','CURVE') and o.name!='Sphere': bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-3.0)); put(bpy.context.object,subpixel_mat())
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,0)); g=bpy.context.object; put(g,glass_top())
    sd=g.modifiers.new("so","SOLIDIFY"); sd.thickness=0.6; sd.offset=-1
    rr_=np.random.default_rng(3)
    for k in range(9):   # scratches
        x0,y0=rr_.uniform(-30,30,2); ang=rr_.uniform(0,3.14); Ls=rr_.uniform(15,60)
        box("scr",(x0,y0,0.0),(Ls,0.08,0.03),mat("scrM",(0.95,0.97,1.0),0.2,coat=1.0),0.05,rot=(0,0,ang))
    dust=mat("dust",(0.7,0.65,0.55),0.8,noise=0.4,nscale=3)
    for k in range(18): sph((rr_.uniform(-30,30),rr_.uniform(-10,60),0.3),(rr_.uniform(0.3,1.2),rr_.uniform(0.3,1.0),0.25),dust,12).rotation_euler=(0,0,rr_.random()*3)
    bacteria_field((-14,14),(-6,40),seed=5)
    light('AREA',(-25,-30,40),700,(1.0,0.94,0.85),size=30); light('AREA',(8,45,10),1600,(0.55,0.8,1.0),size=20,rot=(math.radians(-80),0,0)); light('AREA',(30,10,15),300,(1.0,0.8,0.6),size=20)
    c=camera(Vector((-5.5,-12,9.5)),Vector((0.5,6,0.0)),lens=40,fstop=1.8); c.data.clip_start=0.01
elif SC==2:    # clean toilet seat vs dirty screen, side by side
    toilet((7,8,0),lid_open=1.0); phone((0,-9,0),rz=math.radians(15),s=1.0,on=0.9,germ=1.0); bathroom_props(); pfill()
    camera(Vector((-20,-42,26)),Vector((2,0,10)),lens=34,fstop=4.0)
elif SC==3:    # side view of a standing person's jeans: outseam, front pocket, phone peeking out
    for o in list(bpy.data.objects):
        if o.type in ('MESH','CURVE') and o.name!='Sphere': bpy.data.objects.remove(o,do_unlink=True)
    for o in list(bpy.data.objects):
        if o.type=='LIGHT': bpy.data.objects.remove(o,do_unlink=True)
    prof=[(7.6,-60),(7.8,-40),(8.4,-20),(9.3,0),(10.3,15),(11.2,30),(11.7,40),(11.8,48),(11.8,60)]
    leg=lathe("leg",prof,denim,sy=0.85,seg=160)
    for p_ in leg.data.polygons: p_.use_smooth=True
    for zz,k_ in ((22,0.8),(28,1.2),(33,1.0)): dashes([surf(thS+0.95-0.06*j,zz-0.0*j,0.0) for j in range(2)],denim,r=0.0001) if False else None
    sd=leg.modifiers.new("sub","SUBSURF"); sd.levels=2; sd.render_levels=2
    tx=bpy.data.textures.new("fold","CLOUDS"); tx.noise_scale=6.0; tx.noise_depth=3
    dm=leg.modifiers.new("disp","DISPLACE"); dm.texture=tx; dm.strength=0.55; dm.mid_level=0.5
    # waistband, belt, belt loop
    wb=lathe("waist",[(11.95,44),(12.15,44.4),(12.15,48.6),(11.95,49)],denim,sy=0.85,seg=160)
    leather=bump_mat("leather",(0.16,0.07,0.03),0.62,coat=0.05,sc=60,st=0.25)
    bl=lathe("belt",[(12.3,45.0),(12.55,45.2),(12.55,48.2),(12.3,48.4)],leather,sy=0.85,seg=160)
    def surf(th,z,d=0.0):
        r=np.interp(z,[p[1] for p in prof],[p[0] for p in prof])+d; return (r*math.cos(th),r*math.sin(th)*0.85,z)
    thS=math.radians(180)                 # outseam faces the camera (-x)
    box("loop",surf(thS-0.35,46.7,0.85),(0.35,1.3,5.2),denim,0.15,rot=(0,0,thS-0.35))
    # outseam: raised seam ridge + double orange stitch
    seam=[surf(thS,z,0.3) for z in np.linspace(-60,44,60)]; tubeP(seam,0.22,denim)
    dashes([surf(thS-0.03,z,0.48) for z in np.linspace(-60,44,60)],stitch,r=0.045,ln=0.32,gap=0.2)
    for zz in (44.3,48.7): dashes([surf(t,zz,0.42) for t in np.linspace(thS-0.9,thS+0.9,40)],stitch,r=0.045,ln=0.32,gap=0.2)
    # front pocket opening: curve from the waistband down to the outseam
    pc=[surf(thS+0.95-0.95*(k/20)**0.7,44-20*(k/20)**1.4,0.25) for k in range(21)]
    tubeP(pc,0.14,denim); tubeP([surf(thS+0.95-0.95*(k/20)**0.7,44-20*(k/20)**1.4,0.02) for k in range(21)],0.1,mat('slit',(0.01,0.015,0.03),0.9)); dashes([surf(thS+0.95-0.95*(k/20)**0.7,44-20*(k/20)**1.4,0.55) for k in range(21)],stitch,r=0.045,ln=0.32,gap=0.2)
    cyl(surf(thS-0.02,24.3,0.45),0.42,0.35,copper,rot=(0,math.pi/2,0),seg=32)
    for zz in (24.0,43.6): blobs([surf(thS+0.02+0.02*j,zz+0.15*(j%2),0.35) for j in range(10)],np.full(10,0.07),stitch,sub=1,sq=(1,1,0.6),name="bartack")
    # back pocket edge peeking at the rear
    bpk=[surf(thS-0.55-0.5*(k/14),38-1.2*math.sin(k/14*3.1),0.35) for k in range(15)]; tubeP(bpk,0.12,denim)
    dashes([surf(thS-0.55-0.5*(k/14),37.6-1.2*math.sin(k/14*3.1),0.42) for k in range(15)],stitch,r=0.045,ln=0.32,gap=0.2)

    # phone sliding out of the pocket, tilted
    ph=phone((0,0,0),s=1.0,on=0.5,germ=0.5,seed=11); ph.rotation_euler=(math.radians(112),0,thS+0.62+math.pi/2); ph.location=surf(thS+0.62,38.5,-1.9)
    # light: warm key front-left-high, cool rim behind, soft fill; warm glow out of the pocket
    light('AREA',(-60,-50,75),90000,(1.0,0.92,0.82),size=45); light('AREA',(-40,60,40),30000,(0.6,0.8,1.0),size=30); light('AREA',(-70,10,20),16000,(0.9,0.9,1.0),size=40)
    light('POINT',surf(thS+0.62,43,0.8),12,(1.0,0.5,0.2))
    c=camera(Vector((-58,-8,40)),Vector((-8,-3,36)),lens=55,fstop=2.8)
elif SC==4:    # flush with the lid up: the green cloud shoots up
    toilet((0,6,0),lid_open=1.0); plume(0,6/G-1.0,40,k=float(os.environ.get('PK','0.55'))); bathroom_props()
    light('AREA',(0,-6,60),90,(0.4,1.0,0.5),size=6); pfill()
    camera(Vector((-22,-40,22)),Vector((0,4,18)),lens=32,fstop=4.0)
elif SC==5:    # the cloud reaches 1.5 m: right where the phone sits on the tank
    toilet((0,6,0),lid_open=1.0,phone_on_tank=True,germ_phone=0.5); plume(0,6/G-1.0,40,k=float(os.environ.get('PK','1.0'))); bathroom_props()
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
    toilet((12,12,0),lid_open=0.0); CL=float(os.environ.get('CLEAN','0.55')); phone((2,-6,0),rz=math.radians(10),s=1.0,on=1.0,germ=1.0,clean=CL)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1.0,location=(0,0,0)); wo=bpy.context.object
    wo.scale=(1.6,2.6,0.55); bpy.ops.object.transform_apply(scale=True)
    tx=bpy.data.textures.new("crump","VORONOI"); tx.noise_scale=0.45
    dm=wo.modifiers.new("disp","DISPLACE"); dm.texture=tx; dm.strength=0.45
    tx2=bpy.data.textures.new("crump2","CLOUDS"); tx2.noise_scale=0.25; dm2=wo.modifiers.new("disp2","DISPLACE"); dm2.texture=tx2; dm2.strength=0.2
    for pp in wo.data.polygons: pp.use_smooth=True
    put(wo,mat("wipe",(0.92,0.93,0.95),0.25,coat=0.8,noise=0.35,nscale=40))
    import mathutils as _mu; ang=math.radians(10); rp=_mu.Vector((-3.0+6.2*CL,0,0)); rp.rotate(_mu.Euler((0,0,ang)))
    wo.location=(2+rp.x,-6+rp.y,1.25); wo.rotation_euler=(0.1,0.05,ang)
    for k_ in range(int(30*CL)): sph((2+rp.x-1.2-R.uniform(0,2.2*CL),-6+rp.y+R.uniform(-5,5),0.84),(R.uniform(.03,.08),)*2+(0.02,),mat("wet",(0.9,0.95,1.0),0.02,trans=1.0,ior=1.33),16)
    bathroom_props(); pfill()
    camera(Vector((-8,-24,15)),Vector((2,-4,1)),lens=38,fstop=3.0)
else: raise SystemExit("unknown SCN")
S.cycles.samples=SMP
if os.environ.get("NOREND"): raise SystemExit(0)
RP=os.path.splitext(OUT)[0]+'_raw.png'; S.render.image_settings.file_format='PNG'; S.render.filepath=RP
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
x=np.asarray(Image.open(RP).convert('RGB')).astype(np.float32)/255; os.remove(RP)
hh,ww,_=x.shape; yy,xx=np.mgrid[0:hh,0:ww]; r=np.hypot((xx-ww/2)/(ww/2),(yy-hh/2)/(hh/2))
x=x*(1-0.3*np.clip(r-0.4,0,1)**1.6)[...,None]
k=0.5; x=(x*(1-0.07*k))**(1+0.22*k); x=x+0.05*k*np.sin((x-0.5)*np.pi)
l=(x*np.array([0.2126,0.7152,0.0722],dtype=np.float32)).sum(-1,keepdims=True); x=l+(x-l)*(1+0.3*k)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.5,percent=35,threshold=2)).save(OUT)
