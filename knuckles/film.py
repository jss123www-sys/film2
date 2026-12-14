# film timeline (knuckles, round 2): shots cut on the v1 narration (raw word times).
# Audio edit list (raw voice seconds): follow line from escal/voice_v3 inserted at FAT; "וגם מחקרים על מאות אנשים..." cut (CUT0..CUT1)
# and replaced by HOLD s of silence over the X-ray wall. Voice sped up by SP in compose. 15 fps render.
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.12; FOLLOW=(21.15,24.3); FAT=26.80; CUT0,CUT1=41.30,45.20; HOLD=1.3
FL=FOLLOW[1]-FOLLOW[0]
EDL=[("voice",0.0,FAT),("follow",*FOLLOW),("voice",FAT,CUT0),("silence",0,HOLD),("voice",CUT1,55.6)]
def R(t):   # raw narration time -> timeline time (before the SP speed-up)
    if t>=CUT1: return t+FL-(CUT1-CUT0)+HOLD
    if t>=FAT: return t+FL
    return t
RAW=[("hook",0,R(3.6),1,0,1),("myth",R(3.6),R(8.5),13,0,1),("fluid",R(8.5),R(10.3),2,0,1),("gas",R(10.3),R(12.2),3,0,1),
     ("pull",R(12.2),R(17.95),4,0,1),("pop",R(17.95),R(22.9),5,0,1),("mom",R(22.9),R(27.0),6,0,1),("doc",R(27.0),R(34.7),7,0,1),
     ("momright",R(34.7),R(37.9),8,0,1),("xray",R(37.9),R(CUT0)+0.0,9,0,1),("wall",R(CUT0),R(CUT1),10,0,1),
     ("rule",R(CUT1),R(49.6),12,0,1),("tell",R(49.6),R(53.85),11,0.05,0.75),("bubble",R(53.85),R(55.6),5,0.1,0.6)]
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
