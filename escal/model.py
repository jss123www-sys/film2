# Mall escalator diorama on the signature table: a lower mall floor, an upper mall floor (mezzanine block),
# and a real-proportion escalator between them (30 deg incline, smooth transition curves, cleated steps with
# yellow demarcation, comb plates, glass balustrade with a continuous black handrail looping round the newels,
# brushed-steel side cladding carrying the black spray tag). Exec'd after the solar header (materials + helpers).
import math, os
EA=math.radians(30); TA=math.tan(EA)
RISE=9.0; Z0=0.9; XA=-8.0; XB=XA+RISE/TA          # lower / upper transition centres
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
    return Z0 if x<=XC0 else (Z0+RISE if x>=XC1 else 0.0)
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
    bk=nt.nodes.new("ShaderNodeTexBrick"); bk.inputs["Scale"].default_value=0.32; bk.inputs["Mortar Size"].default_value=0.012
    bk.inputs["Color1"].default_value=(*col,1); bk.inputs["Color2"].default_value=(col[0]*0.93,col[1]*0.92,col[2]*0.9,1); bk.inputs["Mortar"].default_value=(col[0]*0.55,col[1]*0.55,col[2]*0.55,1)
    bk.offset=0.0; nt.links.new(tc.outputs["Object"],bk.inputs["Vector"])
    vn=nt.nodes.new("ShaderNodeTexNoise"); vn.inputs["Scale"].default_value=0.9; vn.inputs["Detail"].default_value=9; vn.inputs["Distortion"].default_value=2.5; nt.links.new(tc.outputs["Object"],vn.inputs["Vector"])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=0.25
    nt.links.new(bk.outputs["Color"],mx.inputs[6]); nt.links.new(vn.outputs["Color"],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    bm_=nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value=0.25; nt.links.new(bk.outputs["Fac"],bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.22; b.inputs["Coat Weight"].default_value=0.5; b.inputs["Coat Roughness"].default_value=0.08
    return m
floorM=tile_mat("mallfloor",(0.74,0.69,0.6))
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
    obox("lowfloor",((XC0-26)/2,0,Z0/2),(XC0+26,26,Z0),floorM,0.06)
    obox("lowedge",((XC0-26)/2,0,Z0-0.04),(XC0+26+0.06,26.06,0.1),slabM,0.02)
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
        obox("landing",((xa_+xb_)/2,0,zz+0.04),(xb_-xa_,SW+0.2,0.08),alu,0.02)
        for k in range(int((xb_-xa_)/0.8)): obox("lgroove",(xa_+0.4+k*0.8,0,zz+0.085),(0.05,SW,0.01),dark,0.0)
    for xc,zz,sgn in ((XC0,Z0,1),(XC1,Z0+RISE,-1)):
        obox("comb",(xc,0,zz+0.06),(0.5,SW+0.2,0.12),yel,0.02)
        for k in range(-24,25): obox("tooth",(xc+sgn*0.42,k*0.1,zz+0.03),(0.4,0.035,0.05),yel,0.0)
# ---------- truss, skirt, cladding ----------
def truss(tag_png=None):
    X=xs(XN0-0.4,XN1+0.4,0.15)
    zb=lambda x: max(zpath(x)-2.9,floor_top(x) if (x<XC0 or x>XC1) else 0.0)
    for y0,y1 in ((-HY-0.45,-HY-0.05),(HY+0.05,HY+0.45)): strip("clad",X,lambda x:zpath(x)+0.75,zb,y0,y1,clad,0.05)
    # inner skirt panels (the steel walls right beside the steps)
    for y0,y1 in ((-HY-0.05,-HY),(HY,HY+0.05)): strip("skirt",X,lambda x:zpath(x)+0.75,lambda x:zpath(x)-0.6,y0,y1,alu)
    # deck (top cap of the cladding, under the glass)
    for y in (-HY-0.25,HY+0.25):
        tubePoly([(x,y,zpath(x)+0.8) for x in X],0.24,dark,res=4)
    # dark underside between the claddings
    strip("belly",X,lambda x:zpath(x)-0.7,lambda x:max(zpath(x)-2.8,0.02),-HY,HY,dark)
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
# ---------- a mall back wall with shopfronts on both levels (no brand names, colour sign bands only) ----------
def mall_wall(yw=12.5):
    obox("mallwall",(0,yw+0.6,12),(56,1.2,24),wallM,0.05)
    obox("upperslab",(0,yw-1.6,Z0+RISE-0.3),(56,4.4,0.6),floorM,0.05)
    obox("slabband",(0,yw-3.82,Z0+RISE-0.5),(56,0.12,0.8),slabM,0.02)
    obox("upglass",(0,yw-3.7,Z0+RISE+1.6),(56,0.1,2.6),glassB,0.0)
    tubePoly([(-28,yw-3.7,Z0+RISE+3.0),(28,yw-3.7,Z0+RISE+3.0)],0.15,alu)
    cols=[(0.85,0.25,0.1),(0.1,0.35,0.75),(0.12,0.55,0.3),(0.75,0.55,0.08),(0.6,0.15,0.45),(0.1,0.5,0.6)]
    rr=random.Random(5); k=0
    for zb in (Z0,Z0+RISE):
        for x0 in range(-27,27,9):
            c=cols[k%len(cols)]; k+=1
            for (cx,cz,sx,sz) in ((x0+4.5,zb+6.2,8.2,0.3),(x0+4.5,zb+0.15,8.2,0.3),(x0+0.55,zb+3.2,0.3,6.2),(x0+8.45,zb+3.2,0.3,6.2)):
                obox("shopframe",(cx,yw-1.0,cz),(sx,0.3,sz),slabM,0.03)
            obox("shopback",(x0+4.5,yw-0.08,zb+3.2),(8.0,0.1,6.0),emit("in%d"%k,(1.0,0.84,0.62),1.6),0.0)
            obox("mullion",(x0+4.5,yw-1.0,zb+2.9),(0.12,0.12,5.2),slabM,0.0)
            pass
            for j in range(3): obox("shelf",(x0+2.2+j*2.3,yw-0.45,zb+1.2+rr.random()*2.5),(1.6,0.5,0.9),mat("gd%d"%k,c,0.5,coat=0.3),0.05)
            obox("signband",(x0+4.5,yw-1.2,zb+6.75),(6.0,0.25,0.9),emit("sg%d"%k,c,2.2),0.06)
