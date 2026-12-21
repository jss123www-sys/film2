# film timeline (handshakes: six degrees), same EDL scheme as exitsign/film.py
import os, json, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.0; END=67.45; GAPMAX=0.26; KEEP=0.11
W=json.load(open(os.path.join(HERE,'words_v1.json')))
def _voice(a,b):
    ws=[w for w in W if w[1]>=a-1e-6 and w[2]<=b+1e-6]; iv=[]; cur=a
    for i in range(len(ws)-1):
        g0,g1=ws[i][2],ws[i+1][1]
        if g1-g0>GAPMAX: iv.append((cur,g0+KEEP)); cur=g1-KEEP
    iv.append((cur,b)); return iv
EDL=[]; t=0.0
for kind,a,b in [("voice",0.0,END)]:
    for (x,y) in _voice(a,b):
        EDL.append((kind,x,y,t)); t+=y-x
TOTAL_RAW=t
def R(tr):
    for k,a,b,o in EDL:
        if a-1e-6<=tr<=b+1e-6: return o+(tr-a)
        if tr<a: return o
    return TOTAL_RAW
def V(te):
    for k,a,b,o in EDL:
        if o-1e-6<=te<=o+(b-a)+1e-6: return a+(te-o)
    return END
POP_RAW=36.9          # follow pop-up after line 6 (~55 % in)
POP_AT=R(POP_RAW)/SP
RAW=[("env",0,R(5.8),1),("map",R(5.8),R(11.7),2),("name",R(11.7),R(17.7),3),("mail",R(17.7),R(25.7),4),("chain",R(25.7),R(30.4),5),
     ("fade",R(30.4),R(37.0),6),("grow",R(37.0),R(44.4),7),("grow2",R(44.4),R(52.5),17),("net",R(52.5),R(60.4),8),("star",R(60.4),TOTAL_RAW,9)]
SHOTS=[(n,(b-a)/SP,sc) for n,a,b,sc in RAW]; RA=[a for _,a,_,_ in RAW]
SHOTS[-1]=(SHOTS[-1][0],SHOTS[-1][1]+0.3,SHOTS[-1][2])
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); u=(F-START[i])/max(1,NFR[i]-1); return i,SHOTS[i],u
if __name__=="__main__":
    if os.environ.get("LIST"):
        for i,(n,d,sc) in enumerate(SHOTS): print(i,n,sc,round(d,2),START[i],NFR[i])
        print("TOTAL",TOTAL,round(TOTAL/RFPS,2),"pop at",round(POP_AT,2))
        fs=[]
        for i,(n,d,sc) in enumerate(SHOTS):
            nv=max(1,round(d/3.5))
            for k in range(nv): fs.append(START[i]+int((k+0.5)/nv*(NFR[i]-1)))
        print("STILLS",len(fs),",".join(map(str,fs))); raise SystemExit
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    NV=max(1,round(D/3.5)); os.environ["NV"]=str(NV); os.environ["VAR"]=str(min(NV-1,int(u*NV)))
    te=RA[i]+(F-START[i])/RFPS*SP
    os.environ["SCN"]=str(scn); os.environ["CT"]=f"{u:.4f}"; os.environ["TV"]=f"{V(te):.3f}"
    runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
