# Mall escalator diorama on the signature table: a lower mall floor, an upper mall floor (mezzanine block),
# and a real-proportion escalator between them (30 deg incline, smooth transition curves, cleated steps with
# yellow demarcation, comb plates, glass balustrade with a continuous black handrail looping round the newels,
# brushed-steel side cladding carrying the black spray tag). Exec'd after the solar header (materials + helpers).
import math, os
# fast boxes: bmesh instead of bpy.ops (ops get slower with every object in the scene)
_MC={}
def cmat(name,col,*a,**k):
    key=(name.rstrip("0123456789"),tuple(round(c,2) for c in col),a,tuple(sorted(k.items())))
    if key not in _MC: _MC[key]=mat(name,col,*a,**k)
    return _MC[key]
def obox(name,loc,size,m,bw=0.04,rot=(0,0,0),parent=None):
    me=bpy.data.meshes.new(name); bm_=bmesh.new(); bmesh.ops.create_cube(bm_,size=1.0)
    for v in bm_.verts: v.co.x*=size[0]; v.co.y*=size[1]; v.co.z*=size[2]
    bm_.to_mesh(me); bm_.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    o.location=loc; o.rotation_euler=rot; o.data.materials.append(m)
    if bw: bv=o.modifiers.new("b","BEVEL"); bv.width=min(bw,min(size)*0.45); bv.segments=3; bv.limit_method='ANGLE'
    if parent: o.parent=parent
    return o
EA=math.radians(30); TA=math.tan(EA)
RISE=9.0; Z0=3.0; XA=-8.0; XB=XA+RISE/TA          # lower / upper transition centres
WTR=3.2                                            # length of each transition curve
XC0=XA-4.2; XC1=XB+4.2                             # comb plates (steps vanish under the floor here)
XN0=XC0-3.4; XN1=XC1+3.4                           # newel ends
SW=5.0; HY=SW/2+0.25                               # step width, inner face of the skirt
def zpath(x):
    """step-nosing height: flat Z0, smooth curve, 30 deg, smooth curve, flat Z0+RISE"""
    def ramp(t): # integral of smoothstep, so slope eases in and out
        t=max(0.0,min(1.0,t)); return t*t*t-0.5*t*t*t*t
    a=XA-WTR/2; b=XB-WTR/2
    return Z0+TA*(WTR*ramp((x-a)/WTR)+max(0.0,x-a-WTR)) - TA*(WTR*ramp((x-b)/WTR)+max(0.0,x-b-WTR))
def floor_top(x):
    return Z0 if x<XC1 else Z0+RISE
# ---------- materials ----------
clad=enamel("clad",(0.7,0.7,0.69),0.06)
dark=mat("dk",(0.025,0.025,0.03),0.5,metal=0.3)
stepM=brushed("step",(0.42,0.43,0.45),0.32,'X')
riserM=brushed("riser",(0.3,0.31,0.33),0.35,'Z')
yel=mat("yel",(0.95,0.68,0.03),0.38,coat=0.4)
railM=mat("rail",(0.012,0.012,0.014),0.28,coat=0.7)
glassB=glass("bal",(0.86,0.93,0.92),0.015)
alu=brushed("alu",(0.72,0.72,0.74),0.2,'Y')
def tile_mat(name,col):
    m,nt,b=nodes_mat(name); tc=nt.nodes.new("ShaderNodeTexCoord")
    bk=nt.nodes.new("ShaderNodeTexBrick"); bk.inputs["Scale"].default_value=0.26; bk.inputs["Mortar Size"].default_value=0.01
    bk.inputs["Color1"].default_value=(*col,1); bk.inputs["Color2"].default_value=(col[0]*0.93,col[1]*0.92,col[2]*0.9,1); bk.inputs["Mortar"].default_value=(col[0]*0.55,col[1]*0.55,col[2]*0.55,1)
    bk.offset=0.0; nt.links.new(tc.outputs["Object"],bk.inputs["Vector"])
    vn=nt.nodes.new("ShaderNodeTexNoise"); vn.inputs["Scale"].default_value=0.9; vn.inputs["Detail"].default_value=9; vn.inputs["Distortion"].default_value=2.5; nt.links.new(tc.outputs["Object"],vn.inputs["Vector"])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=0.25
    nt.links.new(bk.outputs["Color"],mx.inputs[6]); nt.links.new(vn.outputs["Color"],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=0.5; nt.links.new(bk.outputs["Fac"],bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.28; b.inputs["Coat Weight"].default_value=0.55; b.inputs["Coat Roughness"].default_value=0.06
    return m
floorM=tile_mat("mallfloor",(0.82,0.74,0.6))
wallM=enamel("plaster",(0.8,0.78,0.74),0.08)
slabM=mat("slabedge",(0.2,0.2,0.22),0.4,metal=0.6)
def prism(name,pts,y0,y1,m,bw=0.05):
    me=bpy.data.meshes.new(name); bm_=bmesh.new()
    f=[bm_.verts.new((x,y0,z)) for x,z in pts]; b=[bm_.verts.new((x,y1,z)) for x,z in pts]; n=len(pts)
    bm_.faces.new(f[::-1]); bm_.faces.new(b)
    for i in range(n): bm_.faces.new((f[i],f[(i+1)%n],b[(i+1)%n],b[i]))
    bmesh.ops.triangulate(bm_,faces=bm_.faces[:2])
    bm_.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    if bw>0: bv=o.modifiers.new("b","BEVEL"); bv.width=bw; bv.segments=3; bv.limit_method='ANGLE'
    return o
def strip(name,X,ztop,zbot,y0,y1,m,bw=0.0):
    me=bpy.data.meshes.new(name); bm_=bmesh.new(); F=[];B=[]
    for x in X:
        zt=ztop(x); zb=zbot(x)
        F.append((bm_.verts.new((x,y0,zt)),bm_.verts.new((x,y0,zb)))); B.append((bm_.verts.new((x,y1,zt)),bm_.verts.new((x,y1,zb))))
    for i in range(len(X)-1):
        bm_.faces.new((F[i][0],F[i][1],F[i+1][1],F[i+1][0])); bm_.faces.new((B[i][0],B[i+1][0],B[i+1][1],B[i][1]))
        bm_.faces.new((F[i][0],F[i+1][0],B[i+1][0],B[i][0])); bm_.faces.new((F[i][1],B[i][1],B[i+1][1],F[i+1][1]))
    for j in (0,len(X)-1): bm_.faces.new((F[j][0],B[j][0],B[j][1],F[j][1]))
    bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces)
    bm_.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=False
    if bw>0: bv=o.modifiers.new("b","BEVEL"); bv.width=bw; bv.segments=2; bv.limit_method='ANGLE'
    return o
def xs(a,b,st=0.2):
    n=max(2,int((b-a)/st)); return [a+(b-a)*i/n for i in range(n+1)]
# ---------- the two mall floors ----------
def floors():
    # lower floor with a pit where the escalator's lower end goes down into it
    PX0,PX1=XL-1.6,XA+6.0; PY=HY+0.45
    for (x0,x1,y0,y1) in ((-28,PX0,-20,13),(PX1,28,-20,13),(PX0,PX1,-20,-PY),(PX0,PX1,PY,13)):
        obox("lowfloor",((x0+x1)/2,(y0+y1)/2,Z0/2),(x1-x0,y1-y0,Z0),floorM,0.0)
    obox("lowedge",(0,-3.5,Z0-0.25),(56.06,33.06,0.3),slabM,0.02)
    inl=cmat("inlay",(0.35,0.3,0.26),0.25,coat=0.6)
    for yy in (-12.5,7.5): obox("band",(0,yy,Z0+0.005),(56,0.5,0.01),inl,0.0)
    obox("band",(-20,-2.5,Z0+0.005),(0.5,20,0.01),inl,0.0)
    cyl((-6,-11,Z0+0.006),1.6,0.012,cmat("brass",(0.8,0.55,0.25),0.25,metal=1.0)); cyl((-6,-11,Z0+0.012),1.2,0.012,inl)
    obox("pitbottom",((PX0+PX1)/2,0,0.06),(PX1-PX0,2*PY,0.12),dark,0.0)
    obox("upblock",((XC1+26)/2,0,(Z0+RISE)/2-0.3),(26-XC1,26,Z0+RISE-0.6),wallM,0.08)
    obox("upfloor",((XC1+26)/2,0,Z0+RISE-0.3),(26-XC1+0.3,26.3,0.6),floorM,0.06)
    obox("upband",(XC1-0.02,0,Z0+RISE-0.75),(0.12,26.3,0.5),slabM,0.02)
    # glass railing along the upper floor edge, either side of the escalator
    for y0,y1 in ((-13.0,-HY-1.3),(HY+1.3,13.0)):
        obox("edgeglass",(XC1+0.4,(y0+y1)/2,Z0+RISE+1.6),(0.12,y1-y0,2.6),glassB,0.02)
        tubePoly([(XC1+0.4,y0,Z0+RISE+3.0),(XC1+0.4,y1,Z0+RISE+3.0)],0.16,alu)
        for yy in xs(y0,y1,3.0): obox("post",(XC1+0.4,yy,Z0+RISE+1.5),(0.16,0.16,3.0),alu,0.03)
    # landing plates and comb plates
    for xa_,xb_,zz in ((XN0+0.6,XC0,Z0),(XC1,XN1-0.6,Z0+RISE)):
        obox("landing",((xa_+xb_)/2,0,zz+0.04),(xb_-xa_,2*HY,0.08),alu,0.02)
        for k in range(int((xb_-xa_)/0.8)): obox("lgroove",(xa_+0.4+k*0.8,0,zz+0.085),(0.05,SW,0.01),dark,0.0)
    for xc,zz,sgn in ((XC0,Z0,1),(XC1,Z0+RISE,-1)):
        obox("comb",(xc,0,zz+0.06),(0.5,SW+0.2,0.12),yel,0.02)
        for k in range(-49,49): obox("tooth",(xc+sgn*0.38,k*0.05+0.025,zz+0.02),(0.36,0.024,0.05),yel,0.0)
# ---------- truss, skirt, cladding ----------
def truss(tag_png=None):
    X=xs(XN0-0.4,XN1+0.4,0.15)
    zb=lambda x: max(zpath(x)-2.9,0.05)
    for y0,y1 in ((-HY-0.45,-HY-0.05),(HY+0.05,HY+0.45)): strip("clad",X,lambda x:zpath(x)+0.75,zb,y0,y1,clad,0.05)
    # inner skirt panels (the steel walls right beside the steps)
    for y0,y1 in ((-HY-0.05,-HY),(HY,HY+0.05)): strip("skirt",X,lambda x:zpath(x)+0.75,lambda x:zpath(x)-0.6,y0,y1,alu)
    # deck (top cap of the cladding, under the glass)
    for y in (-HY-0.25,HY+0.25):
        tubePoly([(x,y,zpath(x)+0.8) for x in X],0.24,dark,res=4)
    # dark underside between the claddings
    strip("belly",X,lambda x:zpath(x)-0.7,lambda x:max(zpath(x)-2.8,0.06),-HY,HY,dark) if not os.environ.get('NOBELLY') else None
    if tag_png:
        # the tag sprayed along the slope on the near cladding, sitting between the deck and the bottom edge
        xm=(XA+XB)/2+0.6; zm=zpath(xm)-0.95
        bpy.ops.mesh.primitive_plane_add(size=1,location=(xm,-HY-0.47,zm)); d=bpy.context.object
        w=11.5; d.scale=(w,w*900/2156,1); d.rotation_euler=(math.radians(90),-EA,0)
        m,nt,b=nodes_mat("tag"); im=nt.nodes.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(tag_png)
        nt.links.new(im.outputs["Color"],b.inputs["Base Color"]); nt.links.new(im.outputs["Alpha"],b.inputs["Alpha"])
        b.inputs["Roughness"].default_value=0.62; b.inputs["Metallic"].default_value=0.0
        d.data.materials.append(m)
# ---------- glass balustrade + handrail loop ----------
def balustrade():
    RN=1.35; HB=2.9
    for y in (-HY-0.25,HY+0.25):
        X=xs(XN0,XN1,0.15)
        topl=[(x,zpath(x)+0.85+HB) for x in X]
        # rounded newel ends: semicircles in the XZ plane
        def arc(xc,zc,a0,a1,n=18): return [(xc+RN*math.cos(a0+(a1-a0)*i/n),zc+RN*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
        z0=zpath(XN0)+0.85+HB-RN; z1=zpath(XN1)+0.85+HB-RN
        out=arc(XN0,z0,math.pi*1.5,math.pi*0.5)   # left newel: from the bottom, round the outside, to the top
        poly=out+topl+arc(XN1,z1,math.pi/2,-math.pi/2)
        strip("glassP",X,lambda x:zpath(x)+0.85+HB-0.18,lambda x:zpath(x)+0.85,y-0.05,y+0.05,glassB)
        for xc,zc,a0,a1 in ((XN0,z0,math.pi*0.5,math.pi*1.5),(XN1,z1,-math.pi*0.5,math.pi*0.5)):   # half-disc glass at each newel
            A=[a0+(a1-a0)*i/24 for i in range(25)]
            strip("glassN",A,lambda a:0,lambda a:0,0,0,glassB) if False else None
            me=bpy.data.meshes.new("gn"); bm_=bmesh.new()
            cf=bm_.verts.new((xc,y-0.05,zc)); cb=bm_.verts.new((xc,y+0.05,zc))
            P=[(bm_.verts.new((xc+(RN-0.18)*math.cos(a),y-0.05,zc+(RN-0.18)*math.sin(a))),bm_.verts.new((xc+(RN-0.18)*math.cos(a),y+0.05,zc+(RN-0.18)*math.sin(a)))) for a in A]
            for i in range(len(P)-1):
                bm_.faces.new((cf,P[i][0],P[i+1][0])); bm_.faces.new((cb,P[i+1][1],P[i][1])); bm_.faces.new((P[i][0],P[i][1],P[i+1][1],P[i+1][0]))
            bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces); bm_.to_mesh(me); o=bpy.data.objects.new("glassN",me); bpy.context.collection.objects.link(o); o.data.materials.append(glassB)
        tubePoly([(x,y,z) for x,z in poly],0.24,railM,res=8)
        for xx in (XN0,XN1): obox("newelfoot",(xx,y,zpath(xx)+0.86),(0.5,0.5,0.12),dark,0.03)
# ---------- steps ----------
def steps(shift=0.0, dvis=None):
    """shift in step pitches (0..1) moves the whole chain upward; dvis optional set of step indices to hide"""
    P=0.82; i0=int((XC0-0.6-XN0)/P)
    xsx=[XC0-0.35+(k+shift)*P for k in range(-1,int((XC1-XC0)/P)+2)]
    out=[]
    for k,x in enumerate(xsx):
        if x<XC0-0.3 or x>XC1-P+0.3: continue
        z=zpath(x); zn=zpath(x+P); rise=max(0.0,zpath(x)-zpath(x-P))
        g=[]
        g.append(obox("tread",(x+P/2,0,z-0.09),(P-0.04,SW,0.18),stepM,0.02))
        for c in range(-22,23,2): g.append(obox("cleat",(x+P/2,c*0.11,z+0.005),(P-0.1,0.045,0.02),dark,0.0))
        g.append(obox("yfront",(x+0.06,0,z+0.008),(0.1,SW,0.02),yel,0.0))
        for sy in (-1,1): g.append(obox("yside",(x+P/2,sy*(SW/2-0.05),z+0.009),(P-0.06,0.07,0.02),yel,0.0))
        if rise>0.04: g.append(obox("riser",(x+0.03,0,z-rise/2-0.09),(0.05,SW,rise),riserM,0.0))
        out.append(g)
    return out
def escalator(tag_png=None):
    floors(); truss(tag_png); balustrade(); return steps()
# ---------- the mall around the escalator: shops with real depth on both levels, a roof with skylights, decor ----------
def product_shelves(x0,x1,yb,zb,col,rr):
    for lev in range(3):
        zz=zb+0.9+lev*1.35
        obox("shelfb",((x0+x1)/2,yb-0.35,zz),(x1-x0,0.7,0.08),cmat("shw",(0.85,0.82,0.76),0.4),0.01)
        x=x0+0.25
        while x<x1-0.3:
            w=rr.uniform(0.22,0.45); h=rr.uniform(0.35,0.9); c=[col,(0.9,0.88,0.82),(0.2,0.22,0.25)][rr.randrange(3)]
            if rr.random()<0.4: cylb=lathe("bot",[(0,0),(w*0.45,0),(w*0.45,h*0.7),(w*0.18,h*0.85),(w*0.18,h),(0,h)],cmat("prb",c,0.3,coat=0.5),(x+w/2,yb-0.35,zz+0.04),seg=16)
            else: obox("pr",(x+w/2,yb-0.35,zz+0.04+h/2),(w*0.9,0.45,h),cmat("prx",c,0.45,coat=0.3),0.02)
            x+=w+rr.uniform(0.04,0.12)
LAMP=None
def shop(x0,zb,yw,k,col,rr,W=8.6,D=3.6,H=6.0):
    global LAMP
    if LAMP is None: LAMP=emit("lp",(1,0.9,0.75),6)
    xc=x0+W/2
    obox("shopfloor",(xc,yw+D/2,zb+0.03),(W,D,0.06),tile_mat("sf%d"%k,(0.62,0.58,0.52)),0.0)
    obox("shopceil",(xc,yw+D/2,zb+H),(W,D,0.12),cmat("sc",(0.9,0.89,0.86),0.6),0.0)
    obox("shopback",(xc,yw+D+0.05,zb+H/2),(W,0.1,H),mat("bw%d"%k,(col[0]*0.4+0.5,col[1]*0.4+0.5,col[2]*0.4+0.5),0.6),0.0)
    for sx in (x0,x0+W): obox("party",(sx,yw+D/2,zb+H/2),(0.3,D,H),wallM,0.0)
    product_shelves(x0+0.6,x0+W-0.6,yw+D,zb,col,rr)
    obox("counter",(xc+rr.uniform(-1.5,1.5),yw+1.4,zb+0.55),(2.2,0.9,1.1),cmat("cnt",(0.25,0.18,0.12),0.4,coat=0.5),0.06)
    for j in range(2): obox("lamp",(x0+W*(0.3+0.4*j),yw+D/2,zb+H-0.1),(1.6,0.4,0.06),LAMP,0.01)
    l=light('AREA',(xc,yw+D/2,zb+H-0.3),55,(1,0.86,0.68),size=4,rot=(0,0,0)); l['shop']=1
    # storefront: aluminium frame, glass, mullions, sign band with a simple shape (no words, no logos)
    for (cx,cz,sx,sz) in ((xc,zb+H-0.15,W,0.3),(xc,zb+0.12,W,0.24),(x0+0.12,zb+H/2,0.24,H),(x0+W-0.12,zb+H/2,0.24,H),(xc+1.4,zb+H/2,0.12,H)):
        obox("sfr",(cx,yw-0.05,cz),(sx,0.25,sz),slabM,0.02)
    obox("sglass",(xc-0.5,yw-0.05,zb+H/2),(W-3.2,0.05,H-0.5),glassB,0.0)
    obox("signbg",(xc,yw-0.25,zb+H+0.55),(W*0.8,0.18,0.9),mat("sb%d"%k,(0.06,0.06,0.07),0.4,coat=0.4),0.05)
    shapes=["circle","bar","tri"]
    sh=shapes[k%3]
    if sh=="circle": cyl((xc,yw-0.36,zb+H+0.55),0.32,0.06,emit("sgc%d"%k,col,4.0),rot=(math.radians(90),0,0))
    elif sh=="bar":
        for j in range(3): obox("sgb",(xc-0.9+j*0.9,yw-0.36,zb+H+0.55),(0.6,0.06,0.5),emit("sgc%d"%k,col,4.0),0.04)
    else: obox("sgt",(xc,yw-0.36,zb+H+0.55),(2.6,0.06,0.18),emit("sgc%d"%k,col,4.0),0.04)
def mall(yw=13.0):
    rr=random.Random(5)
    cols=[(0.9,0.3,0.12),(0.15,0.45,0.95),(0.15,0.7,0.35),(0.95,0.7,0.1),(0.8,0.2,0.6),(0.1,0.65,0.75)]
    k=0
    for zb in (Z0,Z0+RISE):
        for x0 in (-27.0,-18.0,-9.0,0.0,9.0,18.0):
            shop(x0,zb,yw,k,cols[k%6],rr); k+=1
    obox("backwall",(0,yw+4.2,13),(58,0.4,26),wallM,0.0)
    for sx in (-29.2,29.2): obox("sidewall",(sx,-3,13),(0.4,40,26),wallM,0.0)
    # upper walkway in front of the upper shops, glass balustrade on its edge
    obox("walk",(0,yw-2.2,Z0+RISE-0.3),(58,4.4,0.6),floorM,0.05)
    obox("walkedge",(0,yw-4.42,Z0+RISE-0.45),(58,0.1,0.9),slabM,0.02)
    obox("walkglass",(0,yw-4.3,Z0+RISE+1.6),(58,0.08,2.6),glassB,0.0)
    tubePoly([(-29,yw-4.3,Z0+RISE+3.0),(29,yw-4.3,Z0+RISE+3.0)],0.15,alu)
    for xx in (-24,-12,0,12,24): obox("col",(xx,yw-4.0,(Z0+RISE)/2),(0.9,0.9,Z0+RISE),wallM,0.08)
    # roof: slab with long skylights (sky glow) and recessed downlights
    RZ=Z0+RISE+9.0; SKY=emit('skyE',(0.72,0.84,0.95),0.9); DLE=emit('dlE',(1,0.93,0.82),8)
    for xa_,xb_ in ((-29,-20),(-15,-6),(-1,8),(13,22),(27,29)): obox("roof",((xa_+xb_)/2,-3,RZ),(xb_-xa_,40,0.6),cmat("roofM",(0.6,0.59,0.56),0.7),0.0)
    for xa_,xb_ in ((-20,-15),(-6,-1),(8,13),(22,27)):
        obox("sky",((xa_+xb_)/2,-3,RZ+0.4),(xb_-xa_,40,0.1),SKY,0.0)
        for yy in range(-22,17,3): obox("mull",((xa_+xb_)/2,yy,RZ),(xb_-xa_,0.15,0.4),slabM,0.0)
    for xx in range(-26,28,6):
        for yy in (-12,-4):
            obox("dl",(xx,yy,RZ-0.32),(0.7,0.7,0.04),DLE,0.0)
    l=light('AREA',(0,-4,RZ-1),2600,(0.95,0.95,1.0),size=40); l['shop']=1
    l=light('AREA',(-14,-14,RZ-1.5),2600,(1.0,0.82,0.6),size=14); aim(l,(0,0,4)); l['shop']=1
# ---------- decor on the lower floor ----------
def planter(x,y,z,big=False):
    lathe("pot",[(0,0),(1.1,0),(1.3,1.8),(1.4,1.9),(0,1.85)],mat("potw",(0.18,0.18,0.19),0.35,coat=0.5),(x,y,z),seg=40)
    rr=random.Random(int(x*7+y*3)); n=90 if big else 55; hh=5.5 if big else 3.6
    tubePoly([(x,y,z+1.8),(x+0.1,y,z+hh*0.7)],0.12,mat("trunk",(0.18,0.11,0.06),0.7))
    # leaves: thin pointed blades fanned out from the stem, each tilted down at its tip
    me=bpy.data.meshes.new("leaves"); bm_=bmesh.new(); mats=[]
    for k in range(n*2):
        a=rr.uniform(0,6.28); h=rr.uniform(1.9,hh); L=rr.uniform(0.9,1.6)*(1.2 if big else 1.0); w=L*0.22
        d=Vector((math.cos(a),math.sin(a),rr.uniform(0.1,0.6))).normalized(); side=Vector((-math.sin(a),math.cos(a),0))
        b0=Vector((x,y,z+h)); tip=b0+d*L+Vector((0,0,-0.35*L))
        mid=b0+d*L*0.5+Vector((0,0,0.05))
        vs=[bm_.verts.new(b0),bm_.verts.new(mid+side*w),bm_.verts.new(tip),bm_.verts.new(mid-side*w)]
        f=bm_.faces.new(vs); f.material_index=k%3
    bm_.to_mesh(me); o=bpy.data.objects.new("plant",me); bpy.context.collection.objects.link(o)
    for j in range(3): o.data.materials.append(cmat("leafm%d"%j,(0.03+0.015*j,0.2+0.06*j,0.05),0.45,coat=0.4))
    o.modifiers.new("s","SOLIDIFY").thickness=0.02
def bench(x,y,z,rot=0):
    for j in range(4): obox("slat",(x,y-0.6+j*0.4,z+1.2),(4.0,0.3,0.12),mat("benchW",(0.42,0.24,0.12),0.45,coat=0.4),0.03)
    for sx in (-1.6,1.6): obox("bleg",(x+sx,y,z+0.6),(0.15,1.5,1.2),alu,0.03)
def bin_(x,y,z):
    cyl((x,y,z+0.9),0.55,1.8,brushed("binM",(0.55,0.55,0.57),0.25,'Z')); cyl((x,y,z+1.82),0.58,0.08,dark)
def bag(x,y,z,col=(0.95,0.93,0.88)):
    obox("bagB",(x,y,z+0.7),(1.0,0.5,1.4),mat("bagP",col,0.75),0.03)
    obox("bagT",(x,y,z+1.42),(1.0,0.5,0.06),mat("bagT",(0.85,0.15,0.2),0.6),0.0)
    for dy in (-0.12,0.12): tubePoly(catmull([(x-0.25,y+dy,z+1.4),(x,y+dy,z+1.85),(x+0.25,y+dy,z+1.4)],6),0.035,mat("rope",(0.1,0.1,0.1),0.6))
def decor():
    planter(-12.5,-8.0,Z0,True); planter(-24,8.5,Z0); planter(XN1+2.5,-6.0,Z0+RISE); planter(7.5,-8.5,Z0)
    bench(1.5,-10.5,Z0); bench(-21,-7.5,Z0)
    bin_(-5.0,-11.0,Z0); bin_(XN1+1.0,-9.0,Z0+RISE)
    # info column (screen shows only colour blocks)
    obox("infoc",(-16,-12.5,Z0+2.6),(1.4,0.9,5.2),wallM,0.08); obox("infos",(-16,-12.98,Z0+3.4),(1.1,0.05,2.0),emit("infoE",(0.3,0.6,0.95),2.5),0.02)
    # pendant globes hanging from the roof
    RZ=Z0+RISE+9.0
    for xx,yy in ((-20,-8),(-6,-12),(6,-12),(18,-8)):
        tubePoly([(xx,yy,RZ-0.3),(xx,yy,RZ-4.0)],0.03,dark)
        rev_shell("shade",[(0.12,0.0),(0.45,-0.25),(0.85,-0.75),(0.95,-0.95)],(xx,yy,RZ-4.0),0,6.2832,cmat("shadeM",(0.08,0.08,0.085),0.35,metal=0.6),0.04,32) if False else lathe("shade",[(0.12,0.0),(0.45,-0.25),(0.85,-0.75),(0.95,-0.95),(0.9,-0.95),(0.4,-0.3),(0.1,-0.05)],cmat("shadeM",(0.08,0.08,0.085),0.35,metal=0.6),(xx,yy,RZ-4.0),seg=32)
        sph((xx,yy,RZ-4.75),(0.26,0.26,0.2),emit("bulb",(1,0.88,0.7),1.8),16)
# ---------- internals: step chain loop, tracks, sprockets, motor, handrail drive ----------
HC=0.55      # chain axle sits this far under the step nosing
RS=0.95      # sprocket radius
XL=XC0-0.8; XU=XC1+0.8     # chain turns round the bottom / top sprockets here
def chain_loop(n=900):
    """closed chain path, returns list of (x,z,run) points equally spaced by arc length; run 0=upper,1=top turn,2=return,3=bottom turn"""
    pts=[]
    for x in xs(XL,XU,0.05): pts.append((x,zpath(x)-HC,0))
    zt=zpath(XU)-HC-RS
    for i in range(1,24): a=math.pi/2-math.pi*i/24; pts.append((XU+RS*math.cos(a),zt+RS*math.sin(a),1))
    for x in xs(XL,XU,0.05)[::-1]: pts.append((x,zpath(x)-HC-2*RS,2))
    zb=zpath(XL)-HC-RS
    for i in range(1,24): a=-math.pi/2-math.pi*i/24; pts.append((XL+RS*math.cos(a),zb+RS*math.sin(a),3))
    L=[0.0]
    for i in range(1,len(pts)): L.append(L[-1]+math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]))
    tot=L[-1]+math.hypot(pts[0][0]-pts[-1][0],pts[0][1]-pts[-1][1])
    return pts,L,tot
CH_PTS,CH_L,CH_TOT=chain_loop()
def chain_at(s):
    s%=CH_TOT; import bisect
    i=bisect.bisect_right(CH_L,s)-1; i=min(i,len(CH_PTS)-2)
    a,b=CH_PTS[i],CH_PTS[i+1]; f=(s-CH_L[i])/max(1e-6,CH_L[i+1]-CH_L[i])
    x=a[0]+(b[0]-a[0])*f; z=a[1]+(b[1]-a[1])*f
    # orientation of the step: 0 upright on the working run, pi upside down on the return, turning with the sprocket
    if a[2]==0: ang=0.0
    elif a[2]==2: ang=math.pi
    elif a[2]==1: ang=math.atan2(z-(zpath(XU)-HC-RS),x-XU); ang=math.pi/2-ang
    else: ang=math.atan2(z-(zpath(XL)-HC-RS),x-XL); ang=math.pi+(-math.pi/2-ang)
    return x,z,ang
NST=max(10,round(CH_TOT/0.82)); PST=CH_TOT/NST          # whole number of steps round the loop, so the loop is seamless
RISE_STEP=PST*TA
wheelM=mat("wheelM",(0.03,0.03,0.035),0.55)
axleM=brushed("axle",(0.55,0.56,0.58),0.25,'Y')
def _add_box(bm_,c,s,mi):
    r=bmesh.ops.create_cube(bm_,size=1.0)
    for v in r['verts']: v.co=Vector((c[0]+v.co.x*s[0],c[1]+v.co.y*s[1],c[2]+v.co.z*s[2]))
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index=mi
def _add_cyl_y(bm_,c,r,w,mi,seg=20):
    res=bmesh.ops.create_cone(bm_,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=w)
    for v in res['verts']: v.co=Vector((c[0]+v.co.x,c[1]+v.co.z,c[2]+v.co.y))
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index=mi
def step_mesh():
    """one escalator step, origin on its front axle; tread top at z=HC, tread runs from x=0 to x=PST (up the slope)"""
    me=bpy.data.meshes.new("stepMesh"); bm_=bmesh.new(); P=PST
    _add_box(bm_,(P/2,0,HC-0.09),(P-0.04,SW,0.18),0)                         # tread plate
    for c in range(-49,50): _add_box(bm_,(P/2,c*0.05,HC+0.012),(P-0.08,0.022,0.03),1)   # fine cleats
    _add_box(bm_,(0.07,0,HC+0.012),(0.1,SW,0.03),2)                             # yellow front line
    for sy in (-1,1): _add_box(bm_,(P/2,sy*(SW/2-0.05),HC+0.013),(P-0.06,0.07,0.03),2)
    _add_box(bm_,(0.02,0,HC-RISE_STEP/2-0.09),(0.05,SW,RISE_STEP),3)             # riser hanging under the front edge
    for c in range(-49,50): _add_box(bm_,(-0.01,c*0.05,HC-RISE_STEP/2-0.09),(0.02,0.022,RISE_STEP-0.05),1)
    for sy in (-1,1):                                                             # side frames down to the wheels
        _add_box(bm_,(P*0.45,sy*(SW/2-0.12),HC*0.45),(P*0.9,0.06,HC*0.9),3)
        _add_cyl_y(bm_,(0,sy*(SW/2+0.18),0),0.2,0.16,4)                          # chain wheels on the front axle
        _add_cyl_y(bm_,(P*0.85,sy*(SW/2-0.4),0),0.18,0.14,4)                     # trailing wheels at the back
        _add_box(bm_,(P*0.85,sy*(SW/2-0.28),0.15),(0.08,0.16,0.35),3)
    _add_cyl_y(bm_,(0,0,0),0.07,SW+0.5,5,12)                                      # front axle
    bm_.to_mesh(me); bm_.free()
    for m in (stepM,dark,yel,riserM,wheelM,axleM): me.materials.append(m)
    return me
def moving_steps(shift, hide=lambda x,z,ang:False, flag=None):
    """shift = distance travelled along the chain; returns list of step objects (linked copies of one mesh)"""
    me=step_mesh(); out=[]
    for k in range(NST):
        x,z,ang=chain_at(k*PST+shift)
        if hide(x,z,ang): continue
        o=bpy.data.objects.new("step%d"%k,me); bpy.context.collection.objects.link(o)
        o.location=(x,0,z); o.rotation_euler=(0,ang,0); out.append(o)
        if flag and flag(k,x,z,ang): o['flag']=1
    return out
def chain_links(shift,m=None):
    """side plates of the step chain between neighbouring axles, both sides"""
    m=m or brushed("chainM",(0.35,0.35,0.37),0.3,'X')
    me=bpy.data.meshes.new("links"); bm_=bmesh.new()
    for k in range(NST):
        a=chain_at(k*PST+shift); b=chain_at((k+1)*PST+shift)
        for sy in (-1,1):
            for off in (-0.1,0.1):
                y=sy*(SW/2+0.18)+off
                p0=Vector((a[0],y,a[1])); p1=Vector((b[0],y,b[1])); d=p1-p0; L=d.length; n=Vector((-d.z,0,d.x)).normalized()*0.12
                vs=[bm_.verts.new(p0+n),bm_.verts.new(p1+n),bm_.verts.new(p1-n),bm_.verts.new(p0-n)]
                vs2=[bm_.verts.new(v.co+Vector((0,0.03,0))) for v in vs]
                bm_.faces.new(vs); bm_.faces.new(vs2[::-1])
                for i in range(4): bm_.faces.new((vs[i],vs[(i+1)%4],vs2[(i+1)%4],vs2[i]))
    bm_.to_mesh(me); bm_.free(); o=bpy.data.objects.new("chain",me); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o
def tracks():
    """the two pairs of rails: chain-wheel track and trailing-wheel track (separate on the slope, together on the flats)"""
    railC=brushed("railC",(0.5,0.5,0.52),0.3,'X')
    X=xs(XL,XU,0.1)
    for sy in (-1,1):
        yc=sy*(SW/2+0.18); yt=sy*(SW/2-0.4)
        tubePoly([(x,yc,zpath(x)-HC-0.22) for x in X],0.06,railC,res=6)            # under the chain wheels, upper run
        tubePoly([(x+PST*0.85,yt,zpath(x)-HC-0.2) for x in X],0.06,railC,res=6)     # under the trailing wheels
        tubePoly([(x,yc,zpath(x)-HC-2*RS+0.22) for x in X],0.06,railC,res=6)       # return run (wheels ride on top, step upside down)
def sprocket(xc,zc,ang,m=None,teeth=16):
    m=m or brushed("sprM",(0.32,0.33,0.35),0.28,'Y')
    for sy in (-1,1):
        me=bpy.data.meshes.new("spr"); bm_=bmesh.new(); y=sy*(SW/2+0.18)
        pts=[]
        for i in range(teeth*2):
            a=ang+math.pi*i/teeth; r=RS+0.12 if i%2==0 else RS-0.08
            pts.append((xc+r*math.cos(a),zc+r*math.sin(a)))
        f=[bm_.verts.new((p[0],y-0.07,p[1])) for p in pts]; b=[bm_.verts.new((p[0],y+0.07,p[1])) for p in pts]
        bm_.faces.new(f); bm_.faces.new(b[::-1])
        for i in range(len(pts)): bm_.faces.new((f[i],f[(i+1)%len(pts)],b[(i+1)%len(pts)],b[i]))
        bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces)
        bm_.to_mesh(me); o=bpy.data.objects.new("spr",me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
        cyl((xc,y,zc),0.3,0.3,dark,rot=(math.radians(90),0,0))
    cyl((xc,0,zc),0.12,SW+0.8,axleM,rot=(math.radians(90),0,0))
def drive_unit(ang):
    """motor + gearbox at the top, driving the top sprocket shaft with a short chain"""
    zt=zpath(XU)-HC-RS; mx=XU-3.2; mz=zt-0.6
    cyl((mx,-1.2,mz),0.65,2.2,brushed("motorM",(0.2,0.24,0.22),0.35,'Y'),rot=(math.radians(90),0,0))
    for i in range(10): cyl((mx,-1.2-1.0+i*0.22,mz),0.7,0.06,dark,rot=(math.radians(90),0,0))
    obox("gearbox",(mx,0.6,mz),(1.6,1.4,1.6),mat("gbM",(0.18,0.2,0.22),0.4,metal=0.5),0.1)
    cyl((mx,1.6,mz),0.45,0.2,axleM,rot=(math.radians(90),0,0))
    # drive chain loop from the gearbox wheel to the sprocket shaft
    tubePoly([(mx,1.6,mz+0.45),(XU,1.6,zt+0.5),(XU+0.5,1.6,zt),(XU,1.6,zt-0.5),(mx,1.6,mz-0.45),(mx-0.45,1.6,mz),(mx,1.6,mz+0.45)],0.05,dark)
    cyl((XU,1.6,zt),0.55,0.2,axleM,rot=(math.radians(90),0,ang))
def truss_frame():
    """steel lattice truss along both sides (visible once the cladding is off)"""
    tm=mat("trussM",(0.32,0.34,0.36),0.45,metal=0.6)
    X=xs(XN0,XN1,1.6)
    for sy in (-1,1):
        y=sy*(HY+0.3)
        tubePoly([(x,y,zpath(x)+0.2) for x in xs(XN0,XN1,0.2)],0.1,tm,res=4)
        tubePoly([(x,y,max(zpath(x)-2.75,0.1)) for x in xs(XN0,XN1,0.2)],0.1,tm,res=4)
        for i,x in enumerate(X):
            tubePoly([(x,y,zpath(x)+0.2),(x,y,max(zpath(x)-2.75,0.1))],0.07,tm,res=4)
            if i+1<len(X):
                x2=X[i+1]; tubePoly([(x,y,zpath(x)+0.2),(x2,y,max(zpath(x2)-2.75,0.1))],0.05,tm,res=4)
def handrail_drive():
    """the handrail is a loop too: it returns inside the balustrade base, pushed by a drive wheel on the same shaft"""
    zt=zpath(XU)-HC-RS
    for sy in (-1,1):
        y=sy*(HY+0.25)
        cyl((XU-1.2,y,zt+1.2),0.6,0.35,wheelM,rot=(math.radians(90),0,0))
        tubePoly([(XU,sy*(SW/2+0.6),zt),(XU-1.2,y,zt+1.2)],0.06,axleM)
