# film timeline (caffeine): shots cut on the narration. Audio edit list from the raw v1 voice: pauses longer than GAPMAX are
# shortened, the follow line (escal/voice_v3, same voice) is inserted after "ומישהו באמת טעה במדידה." Voice sped up by SP in compose.
import os, json, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.1; FOLLOW=(21.15,24.3); FAT=27.40; END=52.4; GAPMAX=0.26; KEEP=0.11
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
RAW=[("hook",0,R(4.3),1,0,1),("tower",R(4.3),R(7.35),2,0,1),("fall",R(7.35),R(10.85),3,0,1),("tease",R(10.85),R(14.0),12,0,1),
     ("ring",R(14.0),R(19.8),4,0,1),("half",R(19.8),R(21.9),14,0,1),("heart",R(21.9),R(24.9),5,0,1),
     ("kitchen0",R(24.9),FE+0.2,6,0.0,0.3),("kitchen",FE+0.2,R(30.95),6,0.3,1.0),("wall",R(30.95),R(34.9),7,0,1),
     ("monitor",R(34.9),R(38.4),8,0,1),("safe",R(38.4),R(42.25),9,0,1),("can",R(42.25),R(46.7),10,0,0.49),
     ("cans",R(46.7),R(49.8),10,0.5,1.0),("loop",R(49.8),TOTAL_RAW,11,0,1)]
SHOTS=[(n,(b-a)/SP,s) for n,a,b,s,_,_ in RAW]; UR=[(u0,u1) for *_,u0,u1 in RAW]
SHOTS[-1]=(SHOTS[-1][0],SHOTS[-1][1]+0.3,SHOTS[-1][2])
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
NUMT=",".join(f"{R(x)/R(4.3):.3f}" for x in (1.92,2.8,3.84))      # when 5 / 50 / 100 pop, as a fraction of the hook shot
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); u=(F-START[i])/max(1,NFR[i]-1); u0,u1=UR[i]; return i,SHOTS[i],u0+(u1-u0)*u
if __name__=="__main__":
    if os.environ.get("LIST"):
        for i,(n,d,s) in enumerate(SHOTS): print(i,n,s,round(d,2),START[i],NFR[i])
        print("TOTAL",TOTAL,round(TOTAL/RFPS,2),"follow at",round(FOLLOW_AT/SP,2),"numt",NUMT); raise SystemExit
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["CT"]=f"{u:.4f}"; os.environ["NUMT"]=NUMT
    runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
