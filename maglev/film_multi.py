"""Render several frames in ONE Blender session: static stage built once, only the moving parts rebuilt per frame.
env: F0 (first frame), NF (count), FPS (30), OUTDIR, RES, SMP.  Frames already on disk are skipped."""
import os, sys, time
HERE=os.path.dirname(os.path.abspath(__file__))
F0=int(os.environ["F0"]); NF=int(os.environ.get("NF","10")); FPS=float(os.environ.get("FPS","30")); OD=os.environ["OUTDIR"]; NMAX=int(os.environ.get("NMAX","1990"))
os.makedirs(OD,exist_ok=True)
src=open(os.path.join(HERE,'film.py')).read()
pre,rest=src.split("# =========================== TIMELINE",1); rest=rest.split("\n",1)[1]
i0=pre.index("SP=1.12; GAP=1.0"); i1=pre.index("def ss(")
timecalc=pre[i0:i1]
os.environ["TS"]=str(F0/FPS)
G=globals()
exec(compile(pre,"film_pre","exec"),G)
S.render.use_persistent_data=True
BASE=set(bpy.data.objects)
for m in bpy.data.materials: m.use_fake_user=True
code=compile(rest,"film_timeline","exec")
for f in range(F0,min(F0+NF,NMAX)):
    out=os.path.join(OD,"f%05d.jpg"%f)
    if os.path.exists(out): continue
    t0=time.time()
    for o in list(bpy.data.objects):
        if o not in BASE: bpy.data.objects.remove(o,do_unlink=True)
    try: bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    except Exception: pass
    os.environ["TS"]=str(f/FPS); OUT=out; G["OUT"]=out
    exec(timecalc,G)
    exec(code,G)
    print("frame",f,"%.1fs"%(time.time()-t0),flush=True)
