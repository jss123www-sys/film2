# film timeline v3 (solar heater): shots cut on the v3 narration (raw word times), voice sped up by SP in compose. 15 fps render.
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.085
RAW=[("hook",0,3.1,1,0,1),("hook2",3.1,7.1,13,0,1),("apart",7.1,10.0,2,0,1),("pipes",10.0,17.4,3,0,1),("how",17.4,21.1,6,0,0.45),
     ("rise",21.1,25.1,4,0,1),("above",25.1,28.2,5,0,0.4),("follow",28.2,31.2,5,0.4,1),("cold",31.2,35.4,6,0.45,1),
     ("allday",35.4,41.1,7,0,1),("cloud",41.1,46.9,10,0,1),("law",46.9,55.8,11,0,1),("city",55.8,64.64,12,0,1)]      # (name, start s, end s in the raw narration, scene, u0, u1)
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
