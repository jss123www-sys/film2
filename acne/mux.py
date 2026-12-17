# compose (acne, many voices): 15 fps render frames -> 30 fps video, slow 2D push per shot, hook title, labels that name what the
# narrator says, word captions, follow card + button, rule card, quiet crack SFX, -15 LUFS / TP <= -1.5.
import os, glob, json, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import film
FPS=30; W,H=1080,1920; YEL=(255,217,61); RED=(255,70,70); GRN=(60,210,110)
DUR=float(os.environ.get("DUR","60")); SP=film.SP; PART=film.PART
T0=float(os.environ.get("T0","0"))      # a sample window can start later than 0 (part 1's sample shows its new ending)
fr={int(os.path.basename(f)[1:6]):f for f in glob.glob('fr/f*.jpg')+glob.glob('fr/f*.jpg.png')+glob.glob('fr/f*.png')}
NOUT=min(int(DUR*FPS),2*film.TOTAL)
words=[[w,film.R(a)/SP,film.R(b)/SP] for w,a,b in json.load(open('words.json'))]
KEY={"השאר?","בפרופיל.","שלושה.","נמס,","הפצעונים.","הורמונים","ההתבגרות,","בגנים.","הרגלים","פעמיים","רחוקות","לוחצים,","עמוק","ציפית","הטלפון.","הורמונים,","בעדינות","ציפית,","הטלפון,","נוגעים","חיידקים","ומתרבים.","חיילים","מתנפח,","והמוגלה","לבן!","שחור.","אדום!","קטנטן...","ועמוק.","בשומן","מת.","לא.","המפורסם.","סליצילית.","נמסת.","חיידקים.","פרוקסיד.","נעלמו.","רטינול.","שבועות.","לרופא","עור.","לוחצים.","פתרון"}
def font(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",sz,layout_engine=ImageFont.Layout.RAQM)
    except Exception: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",sz)
FC=font(78); FF=font(62); FT=font(104); FT2=font(88); FL_=font(84); FR=font(60)
CAPY=1400
F0=film.FOLLOW_AT/SP; F1=F0+film.FOLLOW_LEN/SP
FL=["חלק ב' כבר בפרופיל","תעקבו"] if PART=="1" else ["כל יום משהו חדש","תעקבו"]; DY=0
def ease(x): x=max(0.0,min(1.0,x)); return 1-(1-x)**3
def ss(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def curve(d,a,b,k,w=10,bend=-0.35):
    ax,ay=a; bx,by=b; mx,my=(ax+bx)/2-(by-ay)*bend,(ay+by)/2+(bx-ax)*bend
    pts=[((1-u)**2*ax+2*(1-u)*u*mx+u*u*bx,(1-u)**2*ay+2*(1-u)*u*my+u*u*by) for u in [i/60*k for i in range(61)]]
    for i in range(0,len(pts)-1,2): d.line([pts[i],pts[i+1]],fill=YEL,width=w)
    if k>0.95:
        p,q=pts[-1],pts[-3]; an=math.atan2(p[1]-q[1],p[0]-q[0])
        for s_ in (0.5,-0.5): d.line([p,(p[0]-40*math.cos(an+s_),p[1]-40*math.sin(an+s_))],fill=YEL,width=w)
FB=font(56)
PRESS=film.PRESS_RAW/SP if film.PRESS_RAW is not None else (next(a for w,a,b in json.load(open('follow_words.json')) if w.startswith(("תאקבו","תעקבו")) and film.FOLLOW[0]<=a<film.FOLLOW[1])-film.FOLLOW[0])/SP      # the button is pressed on the spoken "follow"
def button(ov,t,a):
    """line A's follow button: red pill '+ עקבו' pops in (soft shadow, light sweep), is pressed on the spoken word,
    turns white with 'עוקבים' and a green check that draws itself. No arrow."""
    t0=max(0.25,PRESS-0.9); tb=t-t0
    if tb<0: return ov
    k=min(1.0,tb/0.4); sc=1.12*ease(k/0.6) if k<0.6 else 1.12-0.12*ss((k-0.6)/0.4)
    tp=t-PRESS; sc*=1-0.08*math.sin(math.pi*max(0,min(1,tp/0.16))) if tp>0 else 1
    pr=ss(tp/0.12) if tp>0 else 0.0
    red=(254,44,85); col=tuple(int(c*(1-pr)+255*pr) for c in red)
    w,h=int(380*sc),int(112*sc)
    if h<30: return ov
    cx,cy=540,1385
    from PIL import ImageFilter as _IF
    sh=Image.new("RGBA",ov.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((cx-w//2+4,cy-h//2+16,cx+w//2+4,cy+h//2+16),h//2,fill=(0,0,0,int(120*a)))
    ov=Image.alpha_composite(ov,sh.filter(_IF.GaussianBlur(16)))
    bt=Image.new("RGBA",ov.size,(0,0,0,0)); d=ImageDraw.Draw(bt); box=(cx-w//2,cy-h//2,cx+w//2,cy+h//2)
    d.rounded_rectangle(box,h//2,fill=col+(255,))
    sw=(tb-0.45)/0.5                                                     # light sweep across the red button
    if 0<sw<1 and pr<0.5:
        g=Image.new("RGBA",ov.size,(0,0,0,0)); gd=ImageDraw.Draw(g); x=cx-w//2-80+(w+160)*sw
        gd.polygon([(x,cy-h//2),(x+46,cy-h//2),(x+6,cy+h//2),(x-40,cy+h//2)],fill=(255,255,255,110))
        m=Image.new("L",ov.size,0); ImageDraw.Draw(m).rounded_rectangle(box,h//2,fill=255); g.putalpha(Image.composite(g.split()[3],Image.new("L",ov.size,0),m))
        bt=Image.alpha_composite(bt,g)
    d=ImageDraw.Draw(bt)
    if pr<0.5:
        txt="+ עקבו"; bb=d.textbbox((0,0),txt,font=FB); d.text((cx-(bb[2]-bb[0])/2,cy-(bb[3]-bb[1])/2-bb[1]),txt,font=FB,fill=(255,255,255,255))
    else:
        txt="עוקבים"; bb=d.textbbox((0,0),txt,font=FB); tw=bb[2]-bb[0]; tx=cx-(tw+66)/2+66
        d.text((tx,cy-(bb[3]-bb[1])/2-bb[1]),txt,font=FB,fill=(30,30,34,255))
        c2=ss((tp-0.15)/0.3); gx=tx-40
        p0,p1,p2=(gx-18,cy+1),(gx-4,cy+16),(gx+20,cy-14); L1=math.dist(p0,p1); L2=math.dist(p1,p2); u=c2*(L1+L2)
        GR=(34,197,94,255)
        if u>0:
            e=(p0[0]+(p1[0]-p0[0])*min(1,u/L1),p0[1]+(p1[1]-p0[1])*min(1,u/L1)); d.line([p0,e],fill=GR,width=9)
        if u>L1:
            f=(u-L1)/L2; e2=(p1[0]+(p2[0]-p1[0])*f,p1[1]+(p2[1]-p1[1])*f); d.line([p1,e2],fill=GR,width=9)
    bt.putalpha(bt.split()[3].point(lambda v:int(v*a)))
    return Image.alpha_composite(ov,bt)
def follow(im,t):
    ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov); full=FL[0]+"\n"+FL[1]; n=int(max(0,t-0.15)/0.045); ls=full[:n].split("\n")
    a=ease(t/0.2)*(1-ease((t-(F1-F0-0.2))/0.2)); d.rectangle((0,0,W,H),fill=(0,0,0,int(70*a))); d.rounded_rectangle((90,1040+DY,990,1290+DY),32,fill=(10,30,22,int(215*a)))
    for i,l in enumerate(ls):
        bb=d.textbbox((0,0),l,font=FF); d.text((540-(bb[2]-bb[0])/2,1072+DY+i*100),l,font=FF,fill=((255,255,255) if i==0 else YEL)+(int(255*min(1,a*1.5)),))
    if n<len(full) and int(t*4)%2==0:
        bb=d.textbbox((0,0),ls[-1],font=FF); x=540-(bb[2]-bb[0])/2-14; y=1078+DY+(len(ls)-1)*100; d.rectangle((x,y,x+6,y+64),fill=(255,255,255,255))
    if a>0.3: ov=button(ov,t,a)
    return Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB")

HAS=lambda n: n in [s[0] for s in film.SHOTS]
def shot_t(name):       # (start, end) seconds of a shot in the output
    i=[s[0] for s in film.SHOTS].index(name); return film.START[i]/film.RFPS,(film.START[i]+film.NFR[i])/film.RFPS
TT1=(("איזה פצעון",FT,250,(255,255,255)),("יש לך?",FT,380,YEL)); TT2=(("חלק ב'",FT,250,YEL),("איזה פצעון יש לך?",FT2,380,(255,255,255)))
def title(im,t,t0=0.15,t1=2.0,tt=None):        # hook question, pops in, holds, fades (also used again at the very end)
    if not (t0<=t<t1): return im
    a=ease((t-t0)/0.25)*(1-ease((t-t1+0.25)/0.25)); ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    for txt,f,y,col in (tt or TT1):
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
PUSH={"lineup":(1.0,1.02),"end":(1.0,1.02),"pore":(1.0,1.06)}
def push(im,name,u):
    z0,z1=PUSH.get(name,(1.0,1.05)); z=z0+(z1-z0)*ss(u)
    big=im.resize((int(W*z),int(H*z)),Image.LANCZOS); x=int((W*z-W)/2); y=int((H*z-H)/2); return big.crop((x,y,x+W,y+H))
# labels: (shot, from u, to u, text, colour, strike at u)
LAB=[("pore",0.30,1.0,"שומן + עור מת",YEL,None),("habits",0.06,0.19,"הורמונים",YEL,None),("habits",0.22,0.36,"גנים",YEL,None),("habits",0.48,0.62,"פעמיים ביום",YEL,None),("habits",0.78,0.86,"לא לוחצים",RED,None),("bact",0.1,0.55,"חיידקים",YEL,None),("fight",0.05,0.6,"חיילי הגוף",YEL,None),("fight",0.65,1.0,"מוגלה",YEL,None),("squeeze",0.80,1.0,"לא!",RED,None),("patch",0.0,0.62,"מדבקת פצעונים",YEL,None),
     ("sal",0.0,0.55,"חומצה סליצילית",YEL,None),("benz",0.28,0.85,"בנזואיל פרוקסיד",YEL,None),("ret",0.40,0.70,"רטינול",YEL,None),
     ("ret",0.72,1.0,"8 שבועות",(255,255,255),None),("deep",0.55,1.0,"רופא עור",YEL,None)]
LAB=[l for l in LAB if HAS(l[0])]
if PART=="2": LAB=[l if l[0]!="deep" else ("deep",0.38,0.66,"רופא עור",YEL,None) for l in LAB]   # the follow card now sits in the deep shot's tail
G=[];cur=[]
for i,(w,t0,t1) in enumerate(words):
    cur.append(i)
    if w[-1] in ".,:?" or len(cur)>=3: G.append(cur); cur=[]
if cur: G.append(cur)
pop="aevalsrc='0.7*exp(-t*30)*sin(2*PI*t*(300+2200*t))':s=48000:d=0.25"
whoosh="anoisesrc=c=pink:d=0.6:a=0.5,highpass=f=500,lowpass=f=4000,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.3"
tick="aevalsrc='0.6*exp(-t*60)*sin(2*PI*t*1400)':s=48000:d=0.1"
thud="aevalsrc='0.9*exp(-t*25)*sin(2*PI*70*t)+0.3*exp(-t*60)*sin(2*PI*t*400)':s=48000:d=0.3"
flip="anoisesrc=c=white:d=0.12:a=0.4,highpass=f=2500,afade=t=out:st=0.02:d=0.1"
wind="anoisesrc=c=pink:d=3.8:a=0.35,lowpass=f=900,highpass=f=120,afade=t=in:d=0.8,afade=t=out:st=2.8:d=1.0"
buzz="aevalsrc='0.35*sin(2*PI*620*t)*gte(sin(2*PI*4*t),0)':s=48000:d=1.6,afade=t=out:st=1.2:d=0.4"
boing="aevalsrc='0.6*exp(-t*9)*sin(2*PI*t*(220+180*exp(-t*12)))':s=48000:d=0.35"
CAST=json.load(open('cast.json')); TS={c["id"]:film.R(c["t0"])/SP for c in CAST}
SFX=[(pop,TS[k]-0.05,0.06) for k in ("W1","B1","R1","T1","D1") if k in TS]
if HAS("pore"):
    p0,p1=shot_t("pore"); SFX+=[(pop,p0+0.8+0.35*j,0.04) for j in range(8) if p0+0.8+0.35*j<p1-0.3]
if "N2" in TS: SFX.append((thud,TS["N2"]-0.02,0.12)); SFX.append((whoosh,TS["N2"]+0.1,0.07))
if HAS("patch"): a0_,a1_=shot_t("patch"); SFX+=[(whoosh,a0_+0.05,0.07),(flip,a0_+(a1_-a0_)*0.5,0.10)]
if HAS("sal") and PART!="1": s0_,s1_=shot_t("sal"); SFX+=[(tick,s0_+(s1_-s0_)*(0.47+0.06*j)/1.0+0.1,0.07) for j in range(5)]
if HAS("sal") and PART=="1": SFX+=[(tick,TS["S"]+0.2+0.32*j,0.07) for j in range(5)]
if "Z" in TS: SFX+=[(pop,TS["Z"]+2.2+0.15*j,0.06) for j in range(5)]
if "E" in TS: SFX.append((flip,TS["E"]+0.6,0.08))
if HAS("deep"): d0,d1=shot_t("deep"); dd=min(d1,F0) if PART=="2" else d1; SFX+=[(boing,d0+(dd-d0)*(0.12*j/1.6+0.35),0.06) for j in range(4)]
for nm in ("pore","patch","benz","ret","deep","end","rest"):
    if HAS(nm) and shot_t(nm)[0]>0.2: SFX.append((whoosh,shot_t(nm)[0]-0.15,0.06))
SFX=[(x,t-T0,v) for x,t,v in SFX if T0<t<T0+DUR]
N0=int(round(T0*FPS)); NOUT=min(NOUT+N0,2*film.TOTAL)
# voice: edit list (raw pieces + follow line + silence), then the speed-up
cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voice.mp3","-i","follow.mp3"]
for s,_,_ in SFX: cmd+=["-f","lavfi","-i",s]
fc=""; parts=[]
for k,(kind,a,b,o) in enumerate(film.EDL):
    if kind=="silence": fc+=f"anullsrc=r=44100:cl=mono,atrim=0:{b-a:.3f}[e{k}];"
    else: fc+=f"[{1 if kind=='voice' else 2}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono[e{k}];"
    parts.append(f"[e{k}]")
fc+=f"{''.join(parts)}concat=n={len(parts)}:v=0:a=1,atempo={SP},apad,atrim={N0/FPS}:{NOUT/FPS},asetpts=PTS-STARTPTS[v];"
lab=[]
for k,(s,t,v) in enumerate(SFX): fc+=f"[{k+3}:a]adelay={int(t*1000)}:all=1,volume={v}[s{k}];"; lab.append(f"[s{k}]")
fc+=f"[v]{''.join(lab)}amix=inputs={1+len(SFX)}:duration=first:normalize=0,aresample=48000[a]"
cmd+=["-filter_complex",fc,"-map","0:v","-map","[a]","-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart","-c:a","aac","-b:a","192k","-ar","48000","-t",f"{(NOUT-N0)/FPS:.3f}","raw.mp4"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
last=None; TEND=words[-1][2]+0.15; q0,q1=TEND,TEND+2.0
for n in range(N0,NOUT):
    rf=min(n//2,film.TOTAL-1); src=fr.get(rf) or last or fr[min(fr)]; last=src
    i,(name,D,scn)=film.shot_of(rf)[:2]; u=(n/2-film.START[i])/max(1,film.NFR[i]); tv=n/FPS
    im=push(Image.open(src).convert('RGB'),name,u)
    im=title(im,tv,tt=TT2 if PART=="2" else TT1)
    if PART!="1": im=title(im,tv,q0,q1+1.0)
    for sh,ua,ub,txt,col,st in LAB:
        s0,s1=shot_t(sh); im=label(im,tv,s0+(s1-s0)*ua,s0+(s1-s0)*ub,txt,300,col,None if st is None else s0+(s1-s0)*st)
    if F0<=tv<F1: im=follow(im,tv-F0)
    else:
        d=ImageDraw.Draw(im)
        for gi,g in enumerate(G):
            t0=words[g[0]][1]; t1=words[G[gi+1][0]][1] if gi+1<len(G) else words[g[-1]][2]+0.4
            if t0>=TEND or not (t0<=tv<t1): continue
            ws=[words[j][0].rstrip(".,:") for j in g]
            sp=d.textlength(" ",font=FC); wd=[d.textlength(x,font=FC) for x in ws]; x=(W+sum(wd)+sp*(len(ws)-1))/2
            for j,w0,l0 in zip(g,ws,wd):
                x-=l0; on=tv>=words[j][1]-0.03; col=YEL if words[j][0] in KEY else (255,255,255)
                d.text((x,CAPY),w0,font=FC,fill=col if on else (205,205,205),stroke_width=11,stroke_fill=(0,0,0)); x-=sp
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print("out frames",NOUT-N0,"missing render frames",sum(1 for k in range(N0//2,min(film.TOTAL,(NOUT+1)//2)) if k not in fr))
import re
m=subprocess.run(["ffmpeg","-hide_banner","-i","raw.mp4","-af","loudnorm=I=-15:TP=-1.8:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(m[m.rindex("{"):m.rindex("}")+1])
af=f"loudnorm=I=-15:TP=-1.8:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.82:level=false,aresample=48000"
subprocess.run(["ffmpeg","-y","-v","error","-i","raw.mp4","-c:v","copy","-af",af,"-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart","final.mp4"],check=True)
e=subprocess.run(["ffmpeg","-hide_banner","-i","final.mp4","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
print("LOUD",re.findall(r"I:\s+(-?[\d.]+) LUFS",e)[-1],"TP",re.findall(r"Peak:\s+(-?[\d.]+) dBFS",e)[-1])
