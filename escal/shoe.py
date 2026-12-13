# a realistic running sneaker built from code: lofted knit upper with an open collar, padded collar, tongue,
# leather toe cap and heel counter with stitching, white foam midsole with a sidewall groove, rubber outsole
# with tread, laces through eyelets. Length along +X (heel at x=0, toe at x=L), sole bottom at z=0.
import bpy, bmesh, math
from mathutils import Vector
def _nm(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes["Principled BSDF"]
def _bump(nt,b,tex,strength):
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=strength
    nt.links.new(tex,bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"]); return bp
def knit_mat(col,L=None):
    m,nt,b=_nm("knit"); tc=nt.nodes.new("ShaderNodeTexCoord")
    w1=nt.nodes.new("ShaderNodeTexWave"); w1.inputs["Scale"].default_value=70; w1.bands_direction='X'; w1.inputs["Distortion"].default_value=0.6
    w2=nt.nodes.new("ShaderNodeTexWave"); w2.inputs["Scale"].default_value=70; w2.bands_direction='Z'
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=400
    for t in (w1,w2,nz): nt.links.new(tc.outputs["Object"],t.inputs["Vector"])
    mx=nt.nodes.new("ShaderNodeMath"); mx.operation='MULTIPLY'; nt.links.new(w1.outputs["Fac"],mx.inputs[0]); nt.links.new(w2.outputs["Fac"],mx.inputs[1])
    ad=nt.nodes.new("ShaderNodeMath"); ad.operation='ADD'; nt.links.new(mx.outputs[0],ad.inputs[0]); nt.links.new(nz.outputs["Fac"],ad.inputs[1])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(col[0]*0.55,col[1]*0.55,col[2]*0.55,1); cr.color_ramp.elements[1].color=(*col,1)
    nt.links.new(ad.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs["Color"],b.inputs["Base Color"])
    _bump(nt,b,ad.outputs[0],0.8); b.inputs["Roughness"].default_value=0.9; b.inputs["Sheen Weight"].default_value=0.4
    if L:   # smooth white leather toe cap and heel counter painted by position
        sep=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sep.inputs[0])
        def mr(src,a0,a1):
            r=nt.nodes.new("ShaderNodeMapRange"); r.interpolation_type='SMOOTHSTEP'; r.inputs["From Min"].default_value=a0; r.inputs["From Max"].default_value=a1
            nt.links.new(src,r.inputs["Value"]); return r.outputs["Result"]
        def mul(a,b_):
            x=nt.nodes.new("ShaderNodeMath"); x.operation='MULTIPLY'; nt.links.new(a,x.inputs[0]); nt.links.new(b_,x.inputs[1]); return x.outputs[0]
        def mx_(a,b_):
            x=nt.nodes.new("ShaderNodeMath"); x.operation='MAXIMUM'; nt.links.new(a,x.inputs[0]); nt.links.new(b_,x.inputs[1]); return x.outputs[0]
        heel=mul(mr(sep.outputs["X"],L*0.2,L*0.17), mr(sep.outputs["Z"],L*0.3,L*0.26))   # back, below the collar
        toe=mr(sep.outputs["X"],L*0.84,L*0.87)
        mask=mx_(heel,toe)
        mc=nt.nodes.new("ShaderNodeMix"); mc.data_type='RGBA'; mc.inputs[7].default_value=(0.85,0.84,0.8,1)
        nt.links.new(mask,mc.inputs[0]); nt.links.new(cr.outputs["Color"],mc.inputs[6]); nt.links.new(mc.outputs[2],b.inputs["Base Color"])
        # stitching: dashed dark thread just inside the edge of each white panel
        sub=nt.nodes.new("ShaderNodeMath"); sub.operation='SUBTRACT'; nt.links.new(mask,sub.inputs[0]); sub.inputs[1].default_value=0.8
        ab=nt.nodes.new("ShaderNodeMath"); ab.operation='ABSOLUTE'; nt.links.new(sub.outputs[0],ab.inputs[0])
        band=nt.nodes.new("ShaderNodeMath"); band.operation='LESS_THAN'; nt.links.new(ab.outputs[0],band.inputs[0]); band.inputs[1].default_value=0.05
        dw=nt.nodes.new("ShaderNodeTexWave"); dw.inputs["Scale"].default_value=90; dw.bands_direction='X'; dw.wave_profile='SAW'
        dw2=nt.nodes.new("ShaderNodeTexWave"); dw2.inputs["Scale"].default_value=90; dw2.bands_direction='Z'; dw2.wave_profile='SAW'
        nt.links.new(tc.outputs["Object"],dw.inputs["Vector"]); nt.links.new(tc.outputs["Object"],dw2.inputs["Vector"])
        dmax=nt.nodes.new("ShaderNodeMath"); dmax.operation='MAXIMUM'; nt.links.new(dw.outputs["Fac"],dmax.inputs[0]); nt.links.new(dw2.outputs["Fac"],dmax.inputs[1])
        dash=nt.nodes.new("ShaderNodeMath"); dash.operation='GREATER_THAN'; nt.links.new(dmax.outputs[0],dash.inputs[0]); dash.inputs[1].default_value=0.55
        st=mul(band.outputs[0],dash.outputs[0])
        ms=nt.nodes.new("ShaderNodeMix"); ms.data_type='RGBA'; ms.inputs[7].default_value=(0.12,0.12,0.13,1)
        nt.links.new(st,ms.inputs[0]); nt.links.new(mc.outputs[2],ms.inputs[6]); nt.links.new(ms.outputs[2],b.inputs["Base Color"])
        _bump(nt,b,st,0.6)
        rg=nt.nodes.new("ShaderNodeMapRange"); rg.inputs["To Min"].default_value=0.9; rg.inputs["To Max"].default_value=0.4; nt.links.new(mask,rg.inputs["Value"]); nt.links.new(rg.outputs["Result"],b.inputs["Roughness"])
    return m
def leather_mat(col):
    m,nt,b=_nm("leather"); tc=nt.nodes.new("ShaderNodeTexCoord"); v=nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=260
    nt.links.new(tc.outputs["Object"],v.inputs["Vector"]); _bump(nt,b,v.outputs["Distance"],0.15)
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=0.42; b.inputs["Coat Weight"].default_value=0.25; return m
def foam_mat(L=1.45):
    """white foam midsole; the bottom band is dark rubber with notched tread showing on the side, and a groove line"""
    m,nt,b=_nm("foam"); tc=nt.nodes.new("ShaderNodeTexCoord"); n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=900
    nt.links.new(tc.outputs["Object"],n.inputs["Vector"])
    sep=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sep.inputs[0])
    wv=nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value=60; wv.bands_direction='X'; wv.wave_profile='SAW'; nt.links.new(tc.outputs["Object"],wv.inputs["Vector"])
    notch=nt.nodes.new("ShaderNodeMath"); notch.operation='MULTIPLY_ADD'; nt.links.new(wv.outputs["Fac"],notch.inputs[0]); notch.inputs[1].default_value=L*0.012; notch.inputs[2].default_value=L*0.022
    rub=nt.nodes.new("ShaderNodeMath"); rub.operation='LESS_THAN'; nt.links.new(sep.outputs["Z"],rub.inputs[0]); nt.links.new(notch.outputs[0],rub.inputs[1])
    gz=nt.nodes.new("ShaderNodeMath"); gz.operation='SUBTRACT'; nt.links.new(sep.outputs["Z"],gz.inputs[0]); gz.inputs[1].default_value=L*0.062
    ga=nt.nodes.new("ShaderNodeMath"); ga.operation='ABSOLUTE'; nt.links.new(gz.outputs[0],ga.inputs[0])
    gr=nt.nodes.new("ShaderNodeMath"); gr.operation='LESS_THAN'; nt.links.new(ga.outputs[0],gr.inputs[0]); gr.inputs[1].default_value=L*0.003
    mc=nt.nodes.new("ShaderNodeMix"); mc.data_type='RGBA'; mc.inputs[6].default_value=(0.86,0.85,0.82,1); mc.inputs[7].default_value=(0.04,0.04,0.045,1)
    mx=nt.nodes.new("ShaderNodeMath"); mx.operation='MAXIMUM'; nt.links.new(rub.outputs[0],mx.inputs[0]); nt.links.new(gr.outputs[0],mx.inputs[1])
    nt.links.new(mx.outputs[0],mc.inputs[0]); nt.links.new(mc.outputs[2],b.inputs["Base Color"])
    ad=nt.nodes.new("ShaderNodeMath"); ad.operation='ADD'; nt.links.new(n.outputs["Fac"],ad.inputs[0]); nt.links.new(mx.outputs[0],ad.inputs[1])
    _bump(nt,b,ad.outputs[0],0.25); b.inputs["Roughness"].default_value=0.7; return m
def rubber_mat():
    m,nt,b=_nm("rubber"); b.inputs["Base Color"].default_value=(0.05,0.05,0.055,1); b.inputs["Roughness"].default_value=0.75; return m
def lace_mat():
    m,nt,b=_nm("lace"); tc=nt.nodes.new("ShaderNodeTexCoord"); w=nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value=600; w.wave_type='BANDS'
    nt.links.new(tc.outputs["Object"],w.inputs["Vector"]); _bump(nt,b,w.outputs["Fac"],0.3)
    b.inputs["Base Color"].default_value=(0.9,0.9,0.88,1); b.inputs["Roughness"].default_value=0.85; return m
def _link(me,name,mats):
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    for m in mats: o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def _tube(pts,r,m,name="t",res=8):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(p[0],p[1],p[2],1)
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o
def make_shoe(L=1.45, col=(0.42,0.035,0.04), parent=None):
    """returns the root empty; everything is parented to it"""
    root=bpy.data.objects.new("shoe",None); bpy.context.collection.objects.link(root)
    def width(t):      # half-width of the footprint, heel t=0 to toe t=1, rounded at both ends
        t=max(0.0,min(1.0,t))
        w=L*(0.13+0.06*math.sin(min(1,t/0.7)*math.pi*0.5))
        if t>0.72: w*=math.sqrt(max(0.0,1-((t-0.72)/0.28)**2))*0.85+0.15
        if t<0.14: w*=math.sqrt(max(0.0,1-((0.14-t)/0.14)**2))*0.6+0.4
        return w
    def yoff(t): return L*0.025*math.sin(t*math.pi)     # slight curve of the last (inner side)
    HS=L*0.1                                            # stack height (midsole + outsole)
    def htop(t):       # height of the upper above the sole top
        if t<0.3: return L*(0.25-0.06*t)
        if t<0.55: return L*(0.232+0.01*math.sin((t-0.3)/0.25*math.pi))
        return L*(0.232-0.19*((t-0.55)/0.45)**0.85)
    NS=40; NR=28
    # ----- sole: rounded slab following the footprint, midsole groove line
    me=bpy.data.meshes.new("sole"); bm=bmesh.new(); rings=[]
    for i in range(NS+1):
        t=i/NS; x=t*L; w=width(t)*1.04; ring=[]
        for j in range(NR):
            a=2*math.pi*j/NR; y=yoff(t)+w*math.cos(a); z=HS*0.5+HS*0.5*max(-1,min(1,1.25*math.sin(a)))
            ring.append(bm.verts.new((x,y,z+L*0.06*max(0,(t-0.8)/0.2)**2)))
        rings.append(ring)
    for i in range(NS):
        for j in range(NR): bm.faces.new((rings[i][j],rings[i][(j+1)%NR],rings[i+1][(j+1)%NR],rings[i+1][j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bm.to_mesh(me); bm.free(); sole=_link(me,"sole",[foam_mat(L),rubber_mat()]); sole.parent=root
    sd=sole.modifiers.new("s","SUBSURF"); sd.levels=2; sd.render_levels=2
    # tread lugs on the bottom
    rub=sole.data.materials[1]
    for i in range(1,18):
        t=i/18; w=width(t)*0.85
        o=bpy.data.objects.new("lug",bpy.data.meshes.new("lug")); bpy.context.collection.objects.link(o)
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
        for v in bm.verts: v.co=Vector((t*L+v.co.x*L*0.025,yoff(t)+v.co.y*2*w,0.006+v.co.z*0.008))
        bm.to_mesh(o.data); bm.free(); o.data.materials.append(rub); o.parent=root
    # ----- upper: lofted shell with the collar opening at the back top
    knit=knit_mat(col,L); lining=leather_mat((0.08,0.08,0.09))
    me=bpy.data.meshes.new("upper"); bm=bmesh.new(); rings=[]; NU=24
    for i in range(NS+1):
        t=0.02+0.97*i/NS; x=t*L; w=width(t)*0.98; h=htop(t); ring=[]
        for j in range(NU+1):
            a=math.pi*j/NU                      # 0..pi: from one side, over the top, to the other side
            sa=math.sin(a); y=yoff(t)+w*math.cos(a)*(1-0.45*sa**3); z=HS+h*(sa**0.75)
            ring.append(bm.verts.new((x,y,z+L*0.06*max(0,(t-0.8)/0.2)**2)))
        rings.append(ring)
    for i in range(NS):
        t=0.02+0.97*(i+0.5)/NS
        for j in range(NU):
            top=abs(j+0.5-NU/2)<NU*0.18
            if top and t<0.4: continue        # collar opening
            if top and 0.4<=t<0.66 and abs(j+0.5-NU/2)<NU*0.06: continue   # lacing gap where the tongue shows
            bm.faces.new((rings[i][j],rings[i][j+1],rings[i+1][j+1],rings[i+1][j]))
    # close the toe end and the heel end
    bm.faces.new(rings[-1]); bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me); bm.free(); up=_link(me,"upper",[knit,lining]); up.parent=root
    so=up.modifiers.new("t","SOLIDIFY"); so.thickness=L*0.012; so.material_offset=1; so.use_rim=True
    sd=up.modifiers.new("s","SUBSURF"); sd.levels=2; sd.render_levels=2
    # ----- padded collar ring round the opening
    pts=[]
    for k in range(33):
        a=2*math.pi*k/32; t=0.21+0.19*math.cos(a); x=t*L
        y=yoff(t)+width(t)*0.98*math.cos(math.pi/2-0.18*math.pi*math.sin(a)*1.0)
        y=yoff(t)+math.sin(a)*width(t)*0.98*0.43
        pts.append((x,y,HS+htop(t)*0.88))
    _tube(pts,L*0.014,leather_mat((0.1,0.1,0.11)),"collar").parent=root
    # ----- tongue
    me=bpy.data.meshes.new("tongue"); bm=bmesh.new(); vs=[]
    for i in range(9):
        t=0.36+0.32*i/8; x=t*L; w=width(t)*0.32; z=HS+htop(t)*1.0+L*0.012+(L*0.05 if i==0 else 0)
        vs.append((bm.verts.new((x,yoff(t)-w,z-L*0.02)),bm.verts.new((x,yoff(t),z)),bm.verts.new((x,yoff(t)+w,z-L*0.02))))
    for i in range(8):
        for k in range(2): bm.faces.new((vs[i][k],vs[i][k+1],vs[i+1][k+1],vs[i+1][k]))
    bm.to_mesh(me); bm.free(); tg=_link(me,"tongue",[knit_mat((0.12,0.12,0.13))]); tg.parent=root
    tg.modifiers.new("t","SOLIDIFY").thickness=L*0.02; s2=tg.modifiers.new("s","SUBSURF"); s2.levels=2
    # ----- toe cap and heel counter: leather overlays a hair outside the upper, with stitch dashes
    # ----- eyelets on the upper surface and laces seated in them, criss-crossing over the tongue
    def surf(t,a,off=0.0):
        sa=math.sin(a); w=width(t)*0.98; h=htop(t)
        p=Vector((t*L,yoff(t)+w*math.cos(a)*(1-0.45*sa**3),HS+h*sa**0.75))
        n=Vector((0,math.cos(a),sa*1.3)).normalized(); return p+n*off,n
    lm=lace_mat(); metal=leather_mat((0.55,0.55,0.58)); metal.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=1.0
    EY=[0.44+0.042*k for k in range(6)]; AE=0.36
    for t in EY:
        for side in (-1,1):
            p,n=surf(t,math.pi/2-side*AE,L*0.004)
            bpy.ops.mesh.primitive_torus_add(location=p,major_radius=L*0.011,minor_radius=L*0.0035,major_segments=16,minor_segments=6)
            e=bpy.context.object; e.rotation_euler=n.to_track_quat('Z','X').to_euler(); e.data.materials.append(metal); e.parent=root
            for pp in e.data.polygons: pp.use_smooth=True
    tg_top=lambda t: HS+htop(t)+L*0.032
    for k in range(len(EY)-1):
        t0,t1=EY[k],EY[k+1]
        for side in (-1,1):
            p0,_=surf(t0,math.pi/2-side*AE,L*0.006); p1,_=surf(t1,math.pi/2+side*AE,L*0.006)
            mid=(p0+p1)/2; mid.z=tg_top((t0+t1)/2)
            q0=p0.lerp(mid,0.5); q0.z=max(q0.z,(p0.z+mid.z)/2+L*0.004); q1=p1.lerp(mid,0.5); q1.z=max(q1.z,(p1.z+mid.z)/2+L*0.004)
            pts=[tuple(p0),tuple(q0),tuple(mid),tuple(q1),tuple(p1)]
            _tube(pts,L*0.0075,lm,"lace").parent=root
    # bow sitting on the tongue at the top eyelet pair
    t=EY[0]; c=Vector((t*L-L*0.01,yoff(t),tg_top(t)+L*0.005))
    for side in (-1,1):
        loop=[tuple(c+Vector((-L*0.05*math.sin(a/2)**2*2, side*L*0.065*math.sin(a/2), L*0.012*math.sin(a)))) for a in [k*2*math.pi/16 for k in range(17)]]
        _tube(loop,L*0.0075,lm,"bow").parent=root
        _tube([tuple(c),tuple(c+Vector((-L*0.02,side*L*0.03,-L*0.015))),tuple(c+Vector((-L*0.035,side*L*0.06,-L*0.06))),tuple(c+Vector((-L*0.04,side*L*0.075,-L*0.1)))],L*0.0075,lm,"end").parent=root
    return root
