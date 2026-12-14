# film timeline (Israeli tap water): shots cut on the narration. Same EDL scheme as caffeine/film.py (pauses > GAPMAX shortened,
# the follow line from escal/voice_v3 inserted after "פחות מאחת ממאה."). Voice sped up by SP in compose.
import os, json, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.1; FOLLOW=(21.15,24.3); FAT=30.55; END=49.9; GAPMAX=0.26; KEEP=0.11
W=json.load(open(os.path.join(HERE,'words_v1.json')))
def _voice(a,b):
    ws=[w for w in W if w[1]>=a-1e-6 and w[2]<=b+1e-6]; iv=[]; cur=a
    for i in range(len(ws)-1):
        g0,g1=ws[i][2],ws[i+1][1]
        if g1-g0>GAPMAX: iv.append((cur,g0+KEEP)); cur=g1-KEEP
    iv.append((cur,b)); return iv
EDL=[]; t=0.0
for kind,a,b in [("voice",0.0,FAT),("follow",*FOLLOW),("voice",FAT,END)]:
    for (x,y) in (_voice(a,b) if kind=="voice" else [(a,b)]):
        EDL.append((kind,x,y,t)); t+=y-x
TOTAL_RAW=t
FOLLOW_AT=[e[3] for e in EDL if e[0]=="follow"][0]
def R(tr):
    for k,a,b,o in EDL:
        if k!="voice": continue
        if a-1e-6<=tr<=b+1e-6: return o+(tr-a)
        if tr<a: return o
    return TOTAL_RAW
FE=FOLLOW_AT+FOLLOW[1]-FOLLOW[0]
RAW=[("tap",0,R(4.6),1,0,1),("sea",R(4.6),R(7.5),2,0,1),("hall",R(7.5),R(10.6),3,0,1),("net",R(10.6),R(14.65),4,0,1),
     ("good",R(14.65),R(17.4),5,0,1),("calc",R(17.4),R(19.85),6,0,1),("pipe",R(19.85),R(23.0),7,0,1),("lab",R(23.0),R(26.5),8,0,1),
     ("tray",R(26.5),FE+0.15,9,0,1),("scale",FE+0.15,R(35.45),10,0,1),("mg",R(35.45),R(38.9),11,0,1),("back",R(38.9),R(43.7),12,0,1),
     ("loop",R(43.7),TOTAL_RAW,13,0,1)]
SHOTS=[(n,(b-a)/SP,s) for n,a,b,s,_,_ in RAW]; UR=[(u0,u1) for *_,u0,u1 in RAW]
SHOTS[-1]=(SHOTS[-1][0],SHOTS[-1][1]+0.3,SHOTS[-1][2])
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
