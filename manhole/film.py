# manhole film timeline (estimated until the voice take exists)
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__)); RFPS=15
SH=[("hero",1,3.6),("answer",2,3.8),("square",3,5.0),("circle",4,5.2),("roll",5,5.0),("align",6,4.0),("uk",7,4.2),("lip",8,4.6),("end",9,3.6)]
SHOTS=[(n,d,sc) for n,sc,d in SH]; NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); return i,SHOTS[i],(F-START[i])/max(1,NFR[i]-1)
if __name__=="__main__":
    if os.environ.get("LIST"):
        for i,(n,d,sc) in enumerate(SHOTS): print(i,n,sc,round(d,2),START[i],NFR[i])
        print("TOTAL",TOTAL,round(TOTAL/RFPS,2)); raise SystemExit
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["CT"]=f"{u:.4f}"
    runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
