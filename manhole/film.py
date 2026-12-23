# manhole film timeline v3 (estimated until the voice take exists): 12 shots, ~42 s
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__)); RFPS=15
SH=[("hook",10,1.9),("hero",1,3.4),("round",2,3.0),("any",6,4.2),("square",3,3.2),("tri",11,2.8),("stress_sq",12,5.2),("stress_c",13,3.2),("tank",14,4.2),("coin",15,5.4),("carts",16,2.8),("end",17,2.6)]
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
