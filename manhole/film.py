# manhole film timeline v3 (estimated until the voice take exists): 12 shots, ~42 s
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__)); RFPS=15
SH=[("hook",21,2.4),("hero",22,2.6),("lift",23,3.0),("walk",37,3.0),("drop",24,2.8),("top",33,2.6),("square",25,3.0),("sqtop",34,2.6),("tri",26,2.4),("stress_sq",27,2.8),("stress_sq2",35,2.0),("stress_c",28,2.6),("tank",29,3.0),("coin",30,3.0),("vend",38,2.4),("carts",31,2.6),("wheels",39,2.0),("end",32,2.6)]
if os.environ.get("SAMPLE"):   # 10 s sample timed to narration lines 1-4 (full-take1.mp3)
    SH=[("hook",21,1.5),("hero",22,1.5),("lift",23,1.8),("drop",24,2.7),("top",33,1.3),("topB",34,1.2)]
SHOTS=[(n,d,sc) for n,sc,d in SH]; NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); return i,SHOTS[i],(F-START[i])/max(1,NFR[i]-1)

if os.environ.get("S2"):   # round 13: two-part sample driven by narration seconds (absolute in full-take1.mp3), 30 fps
    RFPS=int(os.environ.get("RFPS","30"))
    PARTS=[("A",0.0,11.26),("B",17.541,28.26)]
    SH2=[("hook",41,0.0,1.5),("hero",22,1.5,3.4),("reasons",21,3.4,4.88),("cant",42,4.88,7.5),("sits",43,7.5,11.26),
         ("square",44,17.541,24.841),("circle",45,24.841,28.26)]
    NA=int(round((PARTS[0][2]-PARTS[0][1])*RFPS)); NB=int(round((PARTS[1][2]-PARTS[1][1])*RFPS)); TOTAL=NA+NB
    def t_of(F): return PARTS[0][1]+F/RFPS if F<NA else PARTS[1][1]+(F-NA)/RFPS
    def shot_of(F):
        t=t_of(F)
        for i,(n,sc,a,b) in enumerate(SH2):
            if a-1e-6<=t<b-1e-6: return i,(n,b-a,sc),(t-a)/(b-a)
        i=len(SH2)-1; n,sc,a,b=SH2[i]; return i,(n,b-a,sc),1.0
    START=[0]*len(SH2); NFR=[0]*len(SH2)

if __name__=="__main__":
    if os.environ.get("LIST"):
        for i,(n,d,sc) in enumerate(SHOTS): print(i,n,sc,round(d,2),START[i],NFR[i])
        print("TOTAL",TOTAL,round(TOTAL/RFPS,2)); raise SystemExit
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["CT"]=f"{u:.4f}"; os.environ["DUR"]=f"{D:.3f}"
    runpy.run_path(os.path.join(HERE,os.environ.get("SCENES","scenes4.py")),run_name="__main__")
