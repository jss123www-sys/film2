# film timeline v3 (escalator): shots cut on the v3 narration (raw word times), voice sped up by SP in compose. 15 fps render.
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.07
RAW=[("hook",0,2.3,1,0,1),("hook2",2.3,4.4,2,0,1),("sides",4.4,6.0,3,0,1),("chain",6.0,10.0,4,0,1),("bike",10.0,14.0,5,0,1),
     ("motor",14.0,15.8,7,0,1),("gear",15.8,17.5,8,0,1),("loop",17.5,19.2,6,0,1),("follow",19.2,24.3,9,0,1),
     ("flat",24.3,31.1,13,0,1),("floor",31.1,35.2,10,0,1),("comb",35.2,40.4,15,0,1),("pov",40.4,44.0,1,0.4,1),
     ("shoe",44.0,49.4,16,0,1),("flip",49.4,57.2,14,0,1),("end",57.2,63.92,18,0,1)]      # (name, start s, end s in the raw narration, scene, u0, u1)
SHOTS=[(n,(b-a)/SP,s) for n,a,b,s,_,_ in RAW]; UR=[(u0,u1) for *_,u0,u1 in RAW]
SHOTS[-1]=(SHOTS[-1][0],SHOTS[-1][1]+0.4,SHOTS[-1][2])
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); u=(F-START[i])/max(1,NFR[i]-1); u0,u1=UR[i]; return i,SHOTS[i],u0+(u1-u0)*u
if __name__=="__main__":
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["TS"]=f"{u:.4f}"; os.environ["FR"]=str(F)
    try: runpy.run_path(os.path.join(HERE,"scenes2.py"),run_name="__main__")
    except SystemExit as e:
        if e.code not in (None,0): raise
