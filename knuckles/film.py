# film timeline (knuckles): shots cut on the narration. The audio is an edit list built from the raw v1 voice:
# pauses longer than GAPMAX are shortened, the follow line (escal/voice_v3, same voice) is inserted after "מזיק?",
# "וגם מחקרים על מאות אנשים..." is cut and replaced by HOLD s of silence over the X-ray wall. Voice sped up by SP in compose.
import os, json, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.12; FOLLOW=(21.15,24.3); FAT=26.80; CUT0,CUT1=41.30,45.20; HOLD=1.2; END=55.6; GAPMAX=0.26; KEEP=0.11
W=json.load(open(os.path.join(HERE,'words_v1.json')))
def _voice(a,b):
    ws=[w for w in W if w[1]>=a-1e-6 and w[2]<=b+1e-6]; iv=[]; cur=a
    for i in range(len(ws)-1):
        g0,g1=ws[i][2],ws[i+1][1]
        if g1-g0>GAPMAX: iv.append((cur,g0+KEEP)); cur=g1-KEEP
    iv.append((cur,b)); return iv
EDL=[]; t=0.0      # (kind, a, b, out_start) in raw seconds (before SP)
for kind,a,b in [("voice",0.0,FAT),("follow",*FOLLOW),("voice",FAT,CUT0),("silence",0,HOLD),("voice",CUT1,END)]:
    for (x,y) in (_voice(a,b) if kind=="voice" else [(a,b)]):
        EDL.append((kind,x,y,t)); t+=y-x
TOTAL_RAW=t
FOLLOW_AT=[e[3] for e in EDL if e[0]=="follow"][0]; HOLD_AT=[e[3] for e in EDL if e[0]=="silence"][0]
def R(tr):   # raw narration time -> timeline time (before SP)
    best=None
    for k,a,b,o in EDL:
        if k!="voice": continue
        if a-1e-6<=tr<=b+1e-6: return o+(tr-a)
        if tr<a and best is None: return o          # inside a removed pause: snap to the next kept piece
    return TOTAL_RAW
RAW=[("hook",0,R(3.6),1,0,1),("myth",R(3.6),R(8.5),13,0,1),("fluid",R(8.5),R(10.3),2,0,1),("gas",R(10.3),R(12.2),3,0,1),
     ("pull",R(12.2),R(17.95),4,0,1),("pop",R(17.95),R(22.9),5,0,1),("mom",R(22.9),FOLLOW_AT+FOLLOW[1]-FOLLOW[0]+0.2,6,0,1),
     ("doc",FOLLOW_AT+FOLLOW[1]-FOLLOW[0]+0.2,R(32.0),7,0,1),("docclose",R(32.0),R(34.7),15,0,1),
     ("momright",R(34.7),R(37.9),8,0,1),("xray",R(37.9),HOLD_AT,9,0,1),("wall",HOLD_AT,R(CUT1),10,0,1),
     ("rule",R(CUT1),R(49.6),12,0,1),("tell",R(49.6),R(53.85),11,0.05,0.75),("bubble",R(53.85),TOTAL_RAW,5,0.1,0.6)]
SHOTS=[(n,(b-a)/SP,s) for n,a,b,s,_,_ in RAW]; UR=[(u0,u1) for *_,u0,u1 in RAW]
SHOTS[-1]=(SHOTS[-1][0],SHOTS[-1][1]+0.35,SHOTS[-1][2])
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); u=(F-START[i])/max(1,NFR[i]-1); u0,u1=UR[i]; return i,SHOTS[i],u0+(u1-u0)*u
if __name__=="__main__":
    if os.environ.get("LIST"):
        for i,(n,d,s) in enumerate(SHOTS): print(i,n,s,round(d,2),START[i],NFR[i])
        print("TOTAL",TOTAL,round(TOTAL/RFPS,2),"follow at",round(FOLLOW_AT/SP,2)); raise SystemExit
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["CT"]=f"{u:.4f}"
    runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
