# preview v2: bigger, real-proportion mall escalator between two mall floors, simple black tag on the side cladding
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'..','solar','scenes.py')).read().split("# ---------------- the roof ----------------")[0])
exec(open(os.path.join(HERE,'model.py')).read())
S.view_settings.exposure=-0.35
escalator(os.path.join(HERE,"tag.png")); mall()
decor()
xb=XA+5*0.82; bag(xb+0.3,1.0,zpath(xb+0.3)+0.02)
k=light('AREA',(-30,-34,34),3200,(1.0,0.88,0.72),size=16); aim(k,(0,0,6)); k['keepgloss']=1
f=light('AREA',(30,-20,18),700,(0.7,0.8,1.0),size=14); aim(f,(0,0,6))
sb=light('AREA',(0,-6,44),900,(1,0.97,0.92),size=34); sb['keepgloss']=1
CX=float(os.environ.get("CX","-26")); CY=float(os.environ.get("CY","-30")); CZ=float(os.environ.get("CZ","7"))
camera(Vector((CX,CY,CZ)),Vector((float(os.environ.get("TX","1")),0,float(os.environ.get("TZ","6.5")))),lens=float(os.environ.get("LENS","24")),fstop=8.0)
for _o in bpy.data.objects:
    if _o.type=='LIGHT': _o.visible_camera=False
S.cycles.samples=SMP
for _o in list(bpy.data.objects):
    if os.environ.get("HIDE") and _o.name.split(".")[0] in os.environ["HIDE"].split(","): bpy.data.objects.remove(_o,do_unlink=True)
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
