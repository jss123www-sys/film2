# Solar heater v2 (hook "הלוחות האלה שעל הגג... הם בכלל לא פאנלים סולאריים"), Levi's 13.12 rules:
# a real rooftop in a real city (sky + neighbour roofs, blurred), no flat green, subject centred and close,
# the part the narrator names is the clear subject. SCN 1..12, TS 0..1.
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,'scenes.py')).read()
head,tail=src.split("# ================= scenes =================")
_before=None
exec(head)
exec(open(os.path.join(HERE,'..','common','fastprims.py')).read())   # fast bmesh primitives (build time)
post=tail.split('if os.environ.get("NORENDER"):')[1]
U=sm(T)
def lerp(a,b,u): return tuple(a[i]+(b[i]-a[i])*u for i in range(len(a)))
NIGHT=SC in (8,9)
# ---- swap the table set for a city: remove the table / floor / props, recolour the dome as sky
for o in list(bpy.data.objects):
    if o.type in ('MESH','CURVE'):
        bb=[o.matrix_world@Vector(v) for v in o.bound_box]
        if max(v.x for v in bb)-min(v.x for v in bb)>800 and max(v.z for v in bb)-min(v.z for v in bb)>800: continue      # the dome
        bpy.data.objects.remove(o,do_unlink=True)
for m in bpy.data.materials:
    if m.name.split('.')[0]=='dome':
        cr=[n for n in m.node_tree.nodes if n.type=='VALTORGB'][0]
        if NIGHT: cr.color_ramp.elements[0].color=(0.03,0.05,0.1,1); cr.color_ramp.elements[1].color=(0.004,0.008,0.025,1)
        else: cr.color_ramp.elements[0].color=(0.62,0.74,0.86,1); cr.color_ramp.elements[1].color=(0.16,0.36,0.72,1)
        for n in m.node_tree.nodes:
            if n.type=='EMISSION': n.inputs[1].default_value=0.9 if not NIGHT else 0.5
W.node_tree.nodes["Background"].inputs[0].default_value=(0.35,0.45,0.6,1) if not NIGHT else (0.01,0.015,0.03,1)
W.node_tree.nodes["Background"].inputs[1].default_value=0.35 if not NIGHT else 0.2
def building_body():
    wallB=concrete("bodyW",(0.5,0.46,0.4))
    obox("body",(0,0,-30+0.01),(2*RX,2*RY,60),wallB,0.0)
    win=mat("winB",(0.04,0.06,0.09),0.05,coat=1.0)
    for k in range(10):
        for j in range(1,6): obox("bw",(-RX+2+k*2.9,-RY-0.05,-j*3.2),(1.4,0.1,1.7),win,0.0)
def win_mat(col,seed):
    # facade with rows of real windows on every side: brick texture driven by (x+y, z), so it works on all four faces
    m,nt,b=nodes_mat("fac%d"%seed); tc=nt.nodes.new("ShaderNodeTexCoord")
    sp=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"],sp.inputs[0])
    ad=nt.nodes.new("ShaderNodeMath"); ad.operation='ADD'; nt.links.new(sp.outputs["X"],ad.inputs[0]); nt.links.new(sp.outputs["Y"],ad.inputs[1])
    cb=nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(ad.outputs[0],cb.inputs["X"]); nt.links.new(sp.outputs["Z"],cb.inputs["Y"])
    bk=nt.nodes.new("ShaderNodeTexBrick"); bk.offset=0.0; bk.inputs["Scale"].default_value=1.0; bk.inputs["Mortar Size"].default_value=0.75
    bk.inputs["Brick Width"].default_value=2.2; bk.inputs["Row Height"].default_value=2.6
    bk.inputs["Color1"].default_value=(0.05,0.08,0.11,1); bk.inputs["Color2"].default_value=(0.09,0.12,0.15,1); bk.inputs["Mortar"].default_value=(*col,1)
    nt.links.new(cb.outputs[0],bk.inputs["Vector"]); nt.links.new(bk.outputs["Color"],b.inputs["Base Color"])
    rg=nt.nodes.new("ShaderNodeMapRange"); rg.inputs["To Min"].default_value=0.05; rg.inputs["To Max"].default_value=0.75; nt.links.new(bk.outputs["Fac"],rg.inputs["Value"]); nt.links.new(rg.outputs["Result"],b.inputs["Roughness"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.3; nt.links.new(bk.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
def mini_heater(x,y,z,ts):
    E=bpy.data.objects.new("mini",None); bpy.context.collection.objects.link(E); E.location=(x,y,z); E.scale=(ts,ts,ts)
    for xc in (-2.4,2.4):
        obox("mfr",(xc,-1.8,2.0),(4.6,6.8,0.35),alu,0.06,rot=(TH,0,0),parent=E)
        obox("mcol",(xc,-1.9,2.18),(4.0,6.2,0.1),COLL,0.0,rot=(TH,0,0),parent=E)
    t=cyl((0,0,0),1.35*1.4,5.6*1.3,tankM,(0,0,0),24); t.location=(0,3.0,8.3); t.parent=E
    tp=sph((0,0,0),(1.9,1.9,0.6),tankM,16); tp.location=(0,3.0,12.0); tp.parent=E
    for sx in (-1,1):
        for dy in (-1.4,1.4): obox("ml",(sx*1.4,3.0+dy,2.4),(0.3,0.3,4.8),blackS,0.04,parent=E)
def city(n=70, seed=4, keep_out=24.0):
    rr=random.Random(seed); k=0; pts=[]
    cols=[(0.62,0.57,0.48),(0.7,0.66,0.58),(0.55,0.5,0.43),(0.66,0.6,0.5)]
    mats=[win_mat(c,i) for i,c in enumerate(cols)]; capm=capR
    while len(pts)<n and k<20000:
        k+=1; a=rr.uniform(0,2*math.pi); r=rr.uniform(keep_out,190)
        x=r*math.cos(a); y=r*math.sin(a)+15
        if y<6: continue                                    # only behind and beside our roof, never between it and the camera
        if all((x-px)**2+(y-py)**2>16**2 for px,py in pts): pts.append((x,y))
    for i,(x,y) in enumerate(pts):
        w=rr.uniform(11,16); d=rr.uniform(10,14); top=R0+rr.uniform(-6,7)
        obox("bld",(x,y,top-40),(w,d,80),mats[i%4],0.0)
        obox("par",(x,y,top+0.5),(w+0.3,d+0.3,1.0),capm,0.05)
        if rr.random()<0.85:
            for j in range(1 if w<13 else 2): mini_heater(x-2.8+j*5.6 if w>=13 else x,y,top+1.0,0.36)
        if rr.random()<0.4: cyl((x+w*0.3,y+d*0.3,top+2.0),1.2,3.0,whiteP,seg=16)       # a water tank
def trees(n=70,seed=3):
    rr=random.Random(seed); lv=[mat('leaf%d'%i,c,0.8) for i,c in enumerate(((0.12,0.32,0.08),(0.18,0.38,0.1),(0.1,0.27,0.07)))]; bark=mat('bark',(0.22,0.14,0.08),0.8)
    occ=[(o.location.x,o.location.y,max(o.dimensions.x,o.dimensions.y)/2+1.5) for o in bpy.data.objects if o.name.split('.')[0]=='bld']
    k=0
    while n>0 and k<6000:
        k+=1; x=rr.uniform(-140,140); y=rr.uniform(-20,190)
        if abs(x)<16 and y<20: continue
        if any((x-a)**2+(y-b)**2<r*r for a,b,r in occ): continue
        h=rr.uniform(2.5,4.5); cyl((x,y,-12+h/2),0.22,h,bark,seg=8)
        for q in range(3): sph((x+rr.uniform(-0.8,0.8),y+rr.uniform(-0.8,0.8),-12+h+rr.uniform(0,1.4)),(rr.uniform(1.4,2.1),)*3,lv[(q+n)%3],12)
        n-=1
def ground():
    obox("ground",(0,40,-12.5),(600,600,1),concrete("asph",(0.5,0.47,0.42)),0.0); trees()
def scene_base(sun=True,props=True):
    roof(); building_body(); city(); ground()
    if props: roof_props()
    if sun: sun_light(2.4,-30,50)
def cam(c,t,lens=34,fstop=4.0): camera(Vector(c),Vector(t),lens=lens,fstop=fstop)
if SC==1:            # hook: the black plates on the roof, the whole tank above them
    scene_base(); heater(cut=False,level=0.7)
    c=pw(0,PL*0.5,0.5)
    cam(lerp((c.x-7.0,c.y-22.0,c.z+5.0),(c.x-3.5,c.y-14.5,c.z+3.0),U),(c.x,c.y,c.z+2.6),lens=34,fstop=4.0)    # a real push in on the plates
elif SC==2:          # "let's take them apart": the black covers come off the plates; the tank stays closed for now
    scene_base(); heater(cover=False,open_top=0.0,level=0.7,cut=False)
    cam(lerp((-11,-20,13.5),(-9.5,-18,12.5),U),(0,1.0,6.5),lens=33,fstop=4.5)
elif SC==3:          # inside the black plates: thin pipes full of water, the sun heats them from the bottom row up
    roof(); building_body(); city(); ground(); sun_light(2.8,-30,58)
    front=0.3+0.5*U
    collector(-PXC,lambda s: 1.0 if s>1-front+0.05 else (0.0 if s<1-front-0.05 else 0.5),0,False); collector(PXC,lambda s: 1.0 if s>1-front+0.12 else (0.0 if s<1-front else 0.5),0,False)
    sun_disc((-6,26,34),2.6)
    p=pw(0,PL*0.45,0); cam(p+ND*14.0+Vector((-2.0+1.5*U,-1.0,1.0)),p+Vector((0.0,0,0)),lens=32,fstop=4.5)
elif SC==4:          # one pipe, giant: hot water (orange) spreads out and rises, cold water (blue) packs together and sinks
    roof(); building_body(); city(); ground(); sun_light(1.8,-30,50)
    R2=random.Random(11); Z=R0
    lathe("bigpipe",[(0,Z),(4.2,Z),(4.2,Z+15.0),(4.0,Z+15.0),(4.0,Z+0.25),(0,Z+0.25)],glass("bp",(0.9,0.95,0.97),0.02),(0,-3,0),seg=96)
    cyl((0,-3,Z+0.12),4.4,0.24,copper,seg=64); ring((0,-3,Z+15.0),4.2,0.12,copper,'Z')
    cyl((0,-3,Z+7.6),3.95,14.6,glass("wtr",(0.75,0.88,1.0),0.02,1.33),seg=64)
    for k in range(26):
        a=R2.uniform(0,6.28); d=R2.uniform(0,3.2); z=6.5+((R2.uniform(0,7.5)+T*3.5)%7.5)
        molecule((d*math.cos(a)+0.25*math.sin(T*9+k),-3+d*math.sin(a),Z+z),(1.0,0.32,0.04),1.0,R2.uniform(0,6.28)+T*4)
    for k in range(46):
        a=R2.uniform(0,6.28); d=R2.uniform(0,3.4); z=0.9+((R2.uniform(0,5.2)-T*1.4)%5.2)
        molecule((d*math.cos(a),-3+d*math.sin(a),Z+z),(0.05,0.3,1.0),0.95,R2.uniform(0,6.28))
    light('AREA',(-10,-17,Z+18),1300,(1,0.85,0.65),size=8,rot=(math.radians(55),0,math.radians(-35)))
    yel=emit("upA",(1.0,0.75,0.1),6)
    for k,(ax,ay) in enumerate(((-2.2,-6.6),(0.4,-7.2),(2.4,-6.6))):
        zz=Z+6.0+((T*3.0+k*0.33)%1.0)*4.5; arrow((ax,ay,zz),(0,0,1),1.6,yel,0.1)
    bx,bz=7.0,Z+9.0+3.5*U                       # a small hot-air balloon rises beside the pipe: the same idea
    bal=mat('balloon',(0.95,0.3,0.08),0.4); sph((bx,-3,bz),(1.9,1.9,2.2),bal,32)
    obox('basket',(bx,-3,bz-3.3),(0.9,0.9,0.7),mat('wick',(0.45,0.3,0.15),0.8),0.08)
    for dx,dy in ((-0.4,-0.4),(0.4,-0.4),(-0.4,0.4),(0.4,0.4)): tubePoly([(bx+dx,-3+dy,bz-2.95),(bx+dx*2.2,-3+dy*2.2,bz-1.3)],0.03,mat('rope',(0.3,0.25,0.2),0.8))
    sph((bx,-3,bz-2.6),(0.35,0.35,0.5),emit('flame',(1.0,0.55,0.1),8),16)
    cam(lerp((5.5,-25,Z+9.5),(2.5,-20.5,Z+10.0),U),(3.0,-3,Z+8.0),lens=30,fstop=4.0)
elif SC==5:          # the tank always sits above the plates: a yellow arrow shows the height; calm while the follow card shows
    scene_base(); heater(cut=True,open_top=1.0,level=0.7); sun_disc((-26,34,34))
    yel=emit("upA",(1.0,0.75,0.1),6); ztop=pw(0,PL,0.46).z; zb=TB-TD; xa=PXC+PW/2+0.8
    arrow((xa,TY-1.2,ztop),(0,0,1),zb-ztop+0.4,yel,0.24)
    a=math.radians(-30+6*U); r=25; cam((r*math.sin(a),-r*math.cos(a),12),(0,1.5,7.0),lens=32,fstop=5.0)
elif SC==6:          # the whole loop, cut open: hot water rises into the top of the tank, cold water sinks back to the plates
    scene_base(); heater(heat=lambda s: 0.35+0.65*s,cover=False,cut=True,open_top=1.0,level=0.45,hot_h=1.0,cold_h=0.0)
    droplets(HOT,T*1.2,7,dropH,0.22); droplets(COLD,-T*1.2,6,dropC,0.21)
    for k in range(6):
        u=(T*0.8+k/6)%1.0; x=-4.5+k*1.8; a=pw(x,0.8+u*(PL-2.5),0.6); arrow(tuple(a),tuple(UD),1.4,dropH,0.09)
    blu=emit('downA',(0.1,0.45,1.0),6)
    for k in range(3):
        u=0.15+0.25*k+0.1*U; p0=along(COLD,u); p1=along(COLD,u+0.06); arrow(tuple(p0),tuple(p1-p0),1.3,blu,0.1)
    a=math.radians(50-10*U); r=24; cam((r*math.sin(a),-r*math.cos(a)+2,13),(0,2.0,7.6),lens=32,fstop=5.0)
elif SC==7:          # all day by itself: the sun crosses, the tank fills with hot water from the top down
    roof(); building_body(); city(); ground(); roof_props()
    az=-80+160*T; el=20+40*math.sin(math.pi*T)
    sun_light(2.6,az,el); sun_disc((-34+68*T, 44, 30+12*math.sin(math.pi*T)),1.8)
    heater(heat=lambda s: 0.6+0.4*T,cover=True,cut=True,open_top=1.0,level=0.85-0.6*T)
    droplets(HOT,T*2.0,6,dropH,0.21)
    cam(lerp((17,-13,12.5),(15.5,-12,12),U),(0,2.0,7.2),lens=32,fstop=5.0)
elif SC in (8,9):    # night: the plates cool, water wants to run backwards (8); the light hot water stays up in the high tank (9)
    roof(); building_body(); city(); ground(); roof_props(); night()
    l=light('AREA',(-14,-22,22),900,(0.55,0.65,1.0),size=16); aim(l,(0,1,7))      # moonlight key: night, but every part readable
    heater(heat=lambda s: 0.0,cover=True,cut=True,open_top=1.0,level=0.35,hot_h=0.55,cold_h=0.0)
    S.view_settings.exposure=-0.6 if SC==8 else -0.15
    if SC==8:
        droplets(HOT,1-T*0.7,6,dropC,0.21)
        bk=emit('back',(0.3,0.6,1.0),6); p0=along(HOT,0.75); p1=along(HOT,0.55); arrow(tuple(p0),tuple(p1-p0),(p1-p0).length+0.6,bk,0.16)
        sph((-24,40,32),(1.6,)*3,emit("moonD",(0.7,0.8,1.0),6),32)
        a=math.radians(25+8*U); cam((22*math.sin(a),-22*math.cos(a),11),(0.5,1.0,7.2),lens=33,fstop=5.0)
    else:
        stop=0.62; jig=0.008*math.sin(T*30)
        for k in range(5): p=along(HOT,stop+k*0.05+jig); sph(tuple(p),(0.21,)*3,dropC,16)
        yel=emit("yel",(1.0,0.78,0.12),8)
        ztop=pw(0,PL,0.46).z; ybt=pw(0,PL,0.46).y; zb=TB-TD; xa=3.4; g=sm(0.4+0.5*U)
        mid=Vector((xa,2.2,(ztop+zb)/2)); hl=(zb-ztop)/2
        arrow(tuple(mid),(0,0,1),hl*g+0.05,yel,0.22); arrow(tuple(mid),(0,0,-1),hl*g+0.05,yel,0.22)
        tubePoly([Vector((PXC+PW/2,ybt,ztop)),Vector((xa+0.5,2.2,ztop))],0.09,yel); tubePoly([Vector((0.3,TY-0.2,zb)),Vector((xa+0.5,2.2,zb))],0.09,yel)
        cam(lerp((11,-9,9.6),(10,-8,9.3),U),(1.6,1.5,8.6),lens=36,fstop=4.5)
elif SC==10:         # cloudy day: the switch turns on the heating rod inside the tank, it glows and heats the water
    roof(); building_body(); city(); ground(); roof_props(); sun_light(1.0,-30,50,(0.75,0.8,0.9))
    for m in bpy.data.materials:
        if m.name.split('.')[0]=='dome':
            cr=[n for n in m.node_tree.nodes if n.type=='VALTORGB'][0]; cr.color_ramp.elements[0].color=(0.55,0.57,0.6,1); cr.color_ramp.elements[1].color=(0.38,0.4,0.44,1)
    for k in range(7): sph((-30+k*10,60+k%2*8,40+k%3*4),(9,5,3.5),mat('cloud',(0.75,0.76,0.78),0.9),24)
    on=sm(0.6+0.4*U); glow=sm(0.5+0.4*U)
    heater(heat=lambda s: 0.15,cover=True,cut=True,open_top=1.0,level=0.85-0.45*glow,hot_h=0.2,cold_h=0.0)
    elm=emit("elem",(1.0,0.12+0.15*glow,0.02),0.6+14*glow)
    tubePoly(catmull([(-TR,TY-0.5,TB+0.6),(0.5,TY-0.5,TB+0.6),(0.8,TY-0.2,TB+0.62),(0.5,TY+0.1,TB+0.6),(-TR,TY+0.1,TB+0.6)],10),0.09,elm)
    light('POINT',(0,TY-0.6,TB+0.8),180*glow,(1.0,0.4,0.1),size=0.4)
    obox('switch',(-TR-0.55,TY-0.9,TB+1.2),(0.55,0.2,0.8),mat('swb',(0.9,0.9,0.88),0.4),0.06)       # the tank's switch: its red light comes on
    sph((-TR-0.55,TY-1.02,TB+1.35),(0.12,0.06,0.12),emit('swl',(1.0,0.08,0.03),0.3+10*on),16)
    cam(lerp((-5.2,-9.5,TB+2.6),(-3.6,-6.6,TB+2.0),U),(-0.5,TY,TB+1.6),lens=34,fstop=4.0)
elif SC==11:         # since the 1980s the law asks for one on almost every new home: the camera rises, heaters on roof after roof
    scene_base(); heater(cut=False,level=0.7)
    cam(lerp((16,0,16),(18,-4,26),U),(40,40,-2),lens=30,fstop=6.0)
elif SC==12:         # 85% of homes: high over the city, heaters everywhere
    roof(); building_body(); city(n=80,seed=9); ground(); roof_props(); sun_light(2.4,-30,50); heater(cut=False,level=0.7)
    cam(lerp((-20,-60,48),(-16,-64,56),U),(0,20,0),lens=30,fstop=8.0)
elif SC==13:         # hook, second angle: the camera arcs round the side of the heater, plates big in front, tank above
    scene_base(); heater(cut=False,level=0.7); sun_disc((-26,34,34))
    c=pw(0,PL*0.5,0.5); a=math.radians(55-50*sm(U)); r=13.0
    cam((c.x+r*math.sin(a),c.y-r*math.cos(a),c.z+2.2+0.8*sm(U)),(c.x,c.y+0.5,c.z+2.0),lens=30,fstop=4.5)
else: raise SystemExit("unknown SCN")
bpy.context.scene.camera.data.clip_end=2500   # the far ground and the sky dome were cut off by the default 100 m clip (black wedge in 11)
for _o in bpy.data.objects:   # no white light-disc reflections on the collector glass, no lamp seen by the camera
    if _o.type=='LIGHT': _o.visible_camera=False; _o.visible_glossy=False; _o.visible_transmission=False
exec('if os.environ.get("NORENDER"):'+post)
