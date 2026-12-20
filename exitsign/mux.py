# compose (exit sign): 15 fps render frames -> 30 fps video, slow 2D push per shot, hook title, labels that name what the
# narrator says, word captions, follow card + button, rule card, quiet crack SFX, -15 LUFS / TP <= -1.5.
import os, glob, json, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import film
FPS=30; W,H=1080,1920; YEL=(255,217,61); RED=(255,70,70); GRN=(60,210,110)
DUR=float(os.environ.get("DUR","60")); SP=film.SP
fr={int(os.path.basename(f)[1:6]):f for f in glob.glob('fr/f*.jpg')+glob.glob('fr/f*.jpg.png')+glob.glob('fr/f*.png')}
NOUT=min(int(DUR*FPS),2*film.TOTAL)
words=[[w,film.R(a)/SP,film.R(b)/SP] for w,a,b in json.load(open('words.json'))]
KEY={"חשמל","טריטיום","אלקטרונים","זוהר","זוהרת","שיזהור","שזוהרת","יציב","שנים","רדיואקטיבית","לזהור","אבקה"}
def font(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",sz,layout_engine=ImageFont.Layout.RAQM)
    except Exception: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",sz)
FC=font(78); FF=font(62); FT=font(104); FT2=font(88); FL_=font(84); FR=font(60)
CAPY=1400
_H=os.path.dirname(os.path.abspath(__file__)); sys.path[0:0]=[os.path.join(_H,"common"),os.path.join(_H,"..","common")]; import follow_pop
FP=follow_pop.FollowPop(); F0=film.POP_AT; F1=F0+follow_pop.DUR
DY=0
def ease(x): x=max(0.0,min(1.0,x)); return 1-(1-x)**3
def ss(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def curve(d,a,b,k,w=10,bend=-0.35):
    ax,ay=a; bx,by=b; mx,my=(ax+bx)/2-(by-ay)*bend,(ay+by)/2+(bx-ax)*bend
    pts=[((1-u)**2*ax+2*(1-u)*u*mx+u*u*bx,(1-u)**2*ay+2*(1-u)*u*my+u*u*by) for u in [i/60*k for i in range(61)]]
    for i in range(0,len(pts)-1,2): d.line([pts[i],pts[i+1]],fill=YEL,width=w)
    if k>0.95:
        p,q=pts[-1],pts[-3]; an=math.atan2(p[1]-q[1],p[0]-q[0])
        for s_ in (0.5,-0.5): d.line([p,(p[0]-40*math.cos(an+s_),p[1]-40*math.sin(an+s_))],fill=YEL,width=w)
def shot_t(name):       # (start, end) seconds of a shot in the output
    i=[s[0] for s in film.SHOTS].index(name); return film.START[i]/film.RFPS,(film.START[i]+film.NFR[i])/film.RFPS
def title(im,t,t0=0.15,t1=2.0):        # hook question, pops in, holds, fades (also used again at the very end)
    if not (t0<=t<t1): return im
    a=ease((t-t0)/0.25)*(1-ease((t-t1+0.25)/0.25)); ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    for txt,f,y,col in (("שלט בלי חשמל.",FT,250,(255,255,255)),("איך?",FT,380,YEL)):
        bb=d.textbbox((0,0),txt,font=f); d.text((540-(bb[2]-bb[0])/2,y),txt,font=f,fill=col+(int(255*a),),stroke_width=12,stroke_fill=(0,0,0,int(255*a)))
    return Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB")
def label(im,t,t0,t1,txt,y=300,col=(255,255,255),strike=None,f=None):
    """a word that names what is on screen; strike=(time) draws a red line through it at that moment"""
    if not (t0<=t<t1): return im
    f=f or FL_; a=ease((t-t0)/0.25)*(1-ease((t-t1+0.25)/0.25)); sc=0.8+0.2*ease((t-t0)/0.3)
    ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov); bb=d.textbbox((0,0),txt,font=f); w_=bb[2]-bb[0]; x=540-w_/2
    d.text((x,y),txt,font=f,fill=col+(int(255*a),),stroke_width=12,stroke_fill=(0,0,0,int(255*a)))
    if strike is not None and t>strike:
        k=ease((t-strike)/0.3); yy=y+(bb[3]+bb[1])/2; d.line([(x-20,yy+10),(x-20+(w_+40)*k,yy-10)],fill=RED+(int(255*a),),width=16)
    if sc<1:
        o2=ov.resize((int(W*sc),int(H*sc)),Image.LANCZOS); ov=Image.new("RGBA",im.size,(0,0,0,0)); ov.paste(o2,(int(W*(1-sc)/2),int((y+60)*(1-sc))))
    return Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB")
PUSH={}
def push(im,name,u):
    z0,z1=PUSH.get(name,(1.0,1.05)); z=z0+(z1-z0)*ss(u)
    big=im.resize((int(W*z),int(H*z)),Image.LANCZOS); x=int((W*z-W)/2); y=int((H*z-H)/2); return big.crop((x,y,x+W,y+H))
# labels: (shot, from u, to u, text, colour, strike at u)
LAB=[("pour2",0.35,1.0,"אבקה",YEL,None),("lamp",0.55,1.0,"זוהר",YEL,None),("gas",0.30,0.95,"טריטיום",(255,255,255),None),
     ("atoms",0.30,0.95,"אלקטרונים",YEL,None),("flash",0.15,0.9,"אור יציב",(255,255,255),None),("seal",0.25,0.95,"אטום",(255,255,255),None),
     ("panel",0.30,0.95,"עשרות",(255,255,255),None),("time",0.40,1.0,"אחרי שנתיים",YEL,None),("sign",0.30,1.0,"בלי חשמל",YEL,None)]
G=[];cur=[]
for i,(w,t0,t1) in enumerate(words):
    cur.append(i)
    if w[-1] in ".,:?" or len(cur)>=3: G.append(cur); cur=[]
if cur: G.append(cur)
pop="aevalsrc='0.7*exp(-t*30)*sin(2*PI*t*(300+2200*t))':s=48000:d=0.25"
whoosh="anoisesrc=c=pink:d=0.6:a=0.5,highpass=f=500,lowpass=f=4000,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.3"
thud="aevalsrc='0.9*exp(-t*25)*sin(2*PI*70*t)+0.3*exp(-t*60)*sin(2*PI*t*400)':s=48000:d=0.3"
bub="aevalsrc='0.5*exp(-t*45)*sin(2*PI*t*(500+2600*t))':s=48000:d=0.18"
SFX=[(whoosh,0.05,0.14)]
s0,_x=shot_t("pour"); _y,s1=shot_t("pour2"); SFX+=[(bub,s0+0.3+0.35*j,0.10) for j in range(8) if s0+0.3+0.35*j<s1]
g0,g1=shot_t("flash"); SFX+=[(pop,g0+0.3+0.4*j,0.10) for j in range(9) if g0+0.3+0.4*j<g1]
a0,a1=shot_t("atoms"); SFX+=[(pop,a0+0.5+0.7*j,0.08) for j in range(6) if a0+0.5+0.7*j<a1]
z0,z1=shot_t("sign"); SFX.append((thud,z0+0.1,0.22))
for nm in ("pour2","lamp","lamp2","gas","atoms","flash","seal","panel","time","sign"): SFX.append((whoosh,shot_t(nm)[0]-0.15,0.07))
SFX=[s for s in SFX if 0<s[1]<DUR]
# voice: edit list (raw pieces + follow line + silence), then the speed-up
cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voice.mp3"]
for s,_,_ in SFX: cmd+=["-f","lavfi","-i",s]
fc=""; parts=[]
for k,(kind,a,b,o) in enumerate(film.EDL):
    if kind=="silence": fc+=f"anullsrc=r=44100:cl=mono,atrim=0:{b-a:.3f}[e{k}];"
    else: fc+=f"[1:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono[e{k}];"
    parts.append(f"[e{k}]")
fc+=f"{''.join(parts)}concat=n={len(parts)}:v=0:a=1,atempo={SP},apad,atrim=0:{NOUT/FPS}[v];"
lab=[]
for k,(s,t,v) in enumerate(SFX): fc+=f"[{k+2}:a]adelay={int(t*1000)}:all=1,volume={v}[s{k}];"; lab.append(f"[s{k}]")
fc+=f"[v]{''.join(lab)}amix=inputs={1+len(SFX)}:duration=first:normalize=0,aresample=48000[a]"
cmd+=["-filter_complex",fc,"-map","0:v","-map","[a]","-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart","-c:a","aac","-b:a","192k","-ar","48000","-t",f"{NOUT/FPS:.3f}","raw.mp4"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
last=None; TEND=words[-1][2]+0.15; q0,q1=TEND,TEND+2.0
for n in range(NOUT):
    rf=min(n//2,film.TOTAL-1); src=fr.get(rf) or last; last=src
    i,(name,D,scn)=film.shot_of(rf)[:2]; u=(n/2-film.START[i])/max(1,film.NFR[i]); tv=n/FPS
    im=push(Image.open(src).convert('RGB'),name,u)
    im=title(im,tv); im=title(im,tv,q0,q1+1.0)
    for sh,ua,ub,txt,col,st in LAB:
        s0,s1=shot_t(sh); im=label(im,tv,s0+(s1-s0)*ua,s0+(s1-s0)*ub,txt,300,col,None if st is None else s0+(s1-s0)*st)
    im=FP.apply(im,tv-F0)
    if True:
        d=ImageDraw.Draw(im)
        for gi,g in enumerate(G):
            t0=words[g[0]][1]; t1=words[G[gi+1][0]][1] if gi+1<len(G) else words[g[-1]][2]+0.4
            if t0<2.0 or t0>=TEND or not (t0<=tv<t1): continue
            ws=[words[j][0].rstrip(".,:") for j in g]
            sp=d.textlength(" ",font=FC); wd=[d.textlength(x,font=FC) for x in ws]; x=(W+sum(wd)+sp*(len(ws)-1))/2
            for j,w0,l0 in zip(g,ws,wd):
                x-=l0; on=tv>=words[j][1]-0.03; col=YEL if words[j][0].rstrip(".,:?") in KEY else (255,255,255)
                d.text((x,CAPY),w0,font=FC,fill=col if on else (205,205,205),stroke_width=11,stroke_fill=(0,0,0)); x-=sp
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print("out frames",NOUT,"missing render frames",sum(1 for k in range(min(film.TOTAL,(NOUT+1)//2)) if k not in fr))
import re
m=subprocess.run(["ffmpeg","-hide_banner","-i","raw.mp4","-af","loudnorm=I=-15:TP=-1.8:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(m[m.rindex("{"):m.rindex("}")+1])
af=f"loudnorm=I=-15:TP=-1.8:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.82:level=false,aresample=48000"
subprocess.run(["ffmpeg","-y","-v","error","-i","raw.mp4","-c:v","copy","-af",af,"-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart","final.mp4"],check=True)
e=subprocess.run(["ffmpeg","-hide_banner","-i","final.mp4","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
print("LOUD",re.findall(r"I:\s+(-?[\d.]+) LUFS",e)[-1],"TP",re.findall(r"Peak:\s+(-?[\d.]+) dBFS",e)[-1])
