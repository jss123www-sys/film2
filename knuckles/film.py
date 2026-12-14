# film timeline (knuckles): shots cut on the v1 narration (raw word times); the follow line from escal/voice_v3 is spliced after "מזיק?" (26.56 s).
# Voice sped up by SP in compose. 15 fps render.
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.12; FOLLOW=(21.15,24.3); FAT=26.80    # follow line cut from escal/voice_v3.mp3, inserted at FAT (raw time)
FL=FOLLOW[1]-FOLLOW[0]
# (name, start s, end s in the raw timeline WITH the follow insert, scene, u0, u1)
def R(t): return t if t<FAT else t+FL     # raw narration time -> timeline time
RAW=[("hook",0,R(3.6),1,0,1),
     ("myth",R(3.6),R(8.5),2,0,1),
     ("fluid",R(8.5),R(12.2),3,0,1),
     ("pull",R(12.2),R(17.95),4,0,1),
     ("pop",R(17.95),R(22.9),5,0,1),
     ("mom",R(22.9),R(27.0),6,0,1),        # the question + follow card (keeps the question open) over the wagging finger
     ("doc",R(27.0),R(34.7),7,0,1),
     ("momright",R(34.7),R(37.9),8,0,1),
     ("xray",R(37.9),R(41.45),9,0,1),
     ("many",R(41.45),R(45.1),10,0,1),
     ("rule",R(45.1),R(49.6),12,0,1),
     ("tell",R(49.6),R(53.85),11,0.05,0.75),
     ("bubble",R(53.85),R(55.6),5,0.1,0.6)]
SHOTS=[(n,(b-a)/SP,s) for n,a,b,s,_,_ in RAW]; UR=[(u0,u1) for *_,u0,u1 in RAW]
SHOTS[-1]=(SHOTS[-1][0],SHOTS[-1][1]+0.35,SHOTS[-1][2])
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); u=(F-START[i])/max(1,NFR[i]-1); u0,u1=UR[i]; return i,SHOTS[i],u0+(u1-u0)*u
if __name__=="__main__":
    if os.environ.get("LIST"):
        for i,(n,d,s) in enumerate(SHOTS): print(i,n,s,round(d,2),START[i],NFR[i])
        print("TOTAL",TOTAL,round(TOTAL/RFPS,2)); raise SystemExit
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["CT"]=f"{u:.4f}"
    runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
