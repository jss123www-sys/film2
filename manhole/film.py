# manhole film timeline v3 (estimated until the voice take exists): 12 shots, ~42 s
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__)); RFPS=15
SH=[("hook",21,2.4),("hero",22,2.6),("lift",23,3.0),("walk",37,3.0),("drop",24,2.8),("top",33,2.6),("square",25,3.0),("sqtop",34,2.6),("tri",26,2.4),("stress_sq",27,2.8),("stress_sq2",35,2.0),("stress_c",28,2.6),("tank",29,3.0),("coin",30,3.0),("vend",38,2.4),("carts",31,2.6),("wheels",39,2.0),("end",32,2.6)]
if os.environ.get("SAMPLE"):   # 10 s sample timed to narration lines 1-4 (full-take1.mp3)
    SH=[("hook",21,1.5),("hero",22,1.5),("lift",23,1.8),("drop",24,2.7),("top",33,1.3),("topB",34,1.2)]
SHOTS=[(n,d,sc) for n,sc,d in SH]; NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); return i,SHOTS[i],(F-START[i])/max(1,NFR[i]-1)
if __name__=="__main__":
    if os.environ.get("LIST"):
        for i,(n,d,sc) in enumerate(SHOTS): print(i,n,sc,round(d,2),START[i],NFR[i])
        print("TOTAL",TOTAL,round(TOTAL/RFPS,2)); raise SystemExit
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["CT"]=f"{u:.4f}"
    runpy.run_path(os.path.join(HERE,os.environ.get("SCENES","scenes4.py")),run_name="__main__")
