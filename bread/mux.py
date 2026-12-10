import subprocess, os, sys, math, json
from PIL import Image, ImageDraw, ImageFont, features
import numpy as np
W,H=1080,1920; FPS=30; HANDLE=1.2; GR=float(os.environ.get("GR","0.5"))
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; RAQM=features.check("raqm")
def heb(s): return s if RAQM else s[::-1]
SHOTS=[("wide",1.6),("cut",1.8),("bite",1.8),("push",3.6),("title",1.2),("macro",4.0),("roots",5.5),("holes",2.6),("creep",4.4),
       ("poison",4.6),("toaster",2.0),("fuzz",3.0),("bag",3.8),("follow",4.2),("trash",3.6),("end",2.2)]
NFR=[int(round(d*HANDLE*FPS)) for _,d in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]
# edit decision list: (shot index, frames used). Without narration: the nominal length of every shot.
GAPAT=7.04; GAP=1.0; AEND=49.6
NB={"wide":0,"cut":0.96,"bite":2.4,"push":3.573,"macro":7.04,"roots":10.64,"holes":16.56,"creep":19.72,"poison":23.68,"toaster":28.52,"fuzz":30.8,"bag":33.76,"follow":37.36,"trash":41.92,"end":46.88}
def V(a): return a+(GAP if a>=GAPAT-1e-6 else 0.0)
order=[n for n,_ in SHOTS]; VB=[]
for n in order: VB.append(GAPAT if n=="title" else V(NB[n]))
VB.append(V(AEND)); USE=[int(round(VB[i+1]*FPS))-int(round(VB[i]*FPS)) for i in range(len(SHOTS))]
WORDS=[(w,V(t)) for w,t in json.load(open("words.json"))] if os.path.exists("words.json") else []
def grade(im):
    k=GR; x=np.asarray(im).astype(np.float32)/255
    x=(x*(1-0.07*k))**(1+0.22*k); x=x+0.05*k*np.sin((x-0.5)*np.pi)
    l=(x*np.array([0.2126,0.7152,0.0722],dtype=np.float32)).sum(-1,keepdims=True); x=l+(x-l)*(1+0.3*k)
    return Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8))
def text_img(s,size,fill=(255,255,255,255),stroke=10,pad=40,bg=None,radius=40):
    f=ImageFont.truetype(FONT,size); d=ImageDraw.Draw(Image.new("RGBA",(4,4))); s2=heb(s)
    l,t,r,b=d.textbbox((0,0),s2,font=f,stroke_width=stroke)
    im=Image.new("RGBA",(r-l+2*pad,b-t+2*pad),(0,0,0,0)); d=ImageDraw.Draw(im)
    if bg: d.rounded_rectangle((0,0,im.width-1,im.height-1),radius=radius,fill=bg)
    d.text((pad-l,pad-t),s2,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0,255)); return im
def ease(x): x=max(0.0,min(1.0,x)); return 1-(1-x)**3
def paste_c(base,im,cx,cy,scale=1.0,alpha=1.0):
    if scale!=1.0: im=im.resize((max(2,int(im.width*scale)),max(2,int(im.height*scale))),Image.LANCZOS)
    if alpha<1.0:
        im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*alpha)))
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
T_title=text_img("מחוץ לקופסה",150,stroke=14); T_follow=text_img("עקוב  +",110,stroke=12); T_ch=text_img("מחוץ לקופסה",64,stroke=0,pad=34,bg=(20,60,45,235),radius=50)
PLAT=os.environ.get("PLAT","ig")   # ig/yt: follow button bottom-left, next to the name; tt: the + on the avatar, right rail
TGT={"ig":(300,1690),"yt":(300,1690),"tt":(985,1010)}[PLAT]
FL=["תעקוב: עובדה אחת ביום","שתגרום לך לראות את העולם אחרת"]; YEL=(255,217,61)
def curve(d,a,b,k,w=10,bend=-0.35):
    ax,ay=a; bx,by=b; mx,my=(ax+bx)/2-(by-ay)*bend,(ay+by)/2+(bx-ax)*bend
    pts=[((1-u)**2*ax+2*(1-u)*u*mx+u*u*bx,(1-u)**2*ay+2*(1-u)*u*my+u*u*by) for u in [i/60*k for i in range(61)]]
    for i in range(0,len(pts)-1,2): d.line([pts[i],pts[i+1]],fill=YEL+(255,),width=w)
    if k>0.95:
        p,q=pts[-1],pts[-3]; an=math.atan2(p[1]-q[1],p[0]-q[0])
        for s_ in (0.5,-0.5): d.line([p,(p[0]-40*math.cos(an+s_),p[1]-40*math.sin(an+s_))],fill=YEL+(255,),width=w)
def typewriter(fr,t):
    d=ImageDraw.Draw(fr); full=FL[0]+"\n"+FL[1]; n=int(max(0,t-0.15)/0.04); ls=full[:n].split("\n")
    a=ease(t/0.2); d.rounded_rectangle((60,1040,1020,1290),32,fill=(10,30,25,int(215*a)))
    f=ImageFont.truetype(FONT,60)
    for i,l in enumerate(ls):
        q=heb(l); bb=d.textbbox((0,0),q,font=f); d.text((540-(bb[2]-bb[0])/2,1075+i*100),q,font=f,fill=((255,255,255) if i==0 else YEL)+(255,))
    if n<len(full) and int(t*4)%2==0:
        q=heb(ls[-1]); bb=d.textbbox((0,0),q,font=f); x=540-(bb[2]-bb[0])/2-14; y=1080+(len(ls)-1)*100; d.rectangle((x,y,x+6,y+64),fill=(255,255,255,255))
    if n>=len(full): curve(d,(540,1300),TGT,ease((t-0.15-len(full)*0.04)/0.5))

LINES={"wide":"יש עובש על הלחם,","cut":"אז חותכים את הכתם","bite":"ואוכלים את השאר.","push":"רק שבביס הנקי הזה כנראה כבר יש עובש.",
"macro":"הכתם הירוק הוא רק הקצה. זה החלק שרואים.","roots":"מתחת, הוא שולח חוטים לבנים ודקים, כמו שורשים, עמוק לתוך הלחם.",
"holes":"ולחם מלא בחורים קטנים של אוויר.","creep":"אז החוטים פשוט זוחלים דרכם, ישר לחלק שנראה לך נקי.",
"poison":"ויש עובשים שגם מייצרים רעל, בדיוק שם, בתוך הביס שלך.","toaster":"וטוסטר לא מעלים אותו.",
"fuzz":"והפלומה הירוקה מלאה בזרעים זעירים.","bag":"מספיק להזיז את השקית, והם עפים לפרוסות האחרות.",
"trash":"אז כתם אחד קטן אומר שכל הכיכר הולכת לפח.","end":"גם הפרוסות שנראות מושלם."}
KEY={"עובש","הכתם","עובש.","הקצה.","שורשים,","אוויר.","נקי.","רעל,","טוסטר","זעירים.","לפח.","מושלם."}
FC=ImageFont.truetype(FONT,84)
def cap_chunks(line):
    w=line.split(); out=[]; cur=[]
    for x in w:
        cur.append(x)
        if len(cur)==3 or x[-1] in ".,": out.append(cur); cur=[]
    if cur: out.append(cur)
    return out
GROUPS=[]
cur=[]
for i,(w,t) in enumerate(WORDS):
    cur.append(i)
    if w[-1] in ".,:?" or len(cur)==3: GROUPS.append(cur); cur=[]
if cur: GROUPS.append(cur)
def draw_caption(fr,tv):
    for gi,g in enumerate(GROUPS):
        t0=WORDS[g[0]][1]; t1=WORDS[GROUPS[gi+1][0]][1] if gi+1<len(GROUPS) else t0+1.2
        if not (t0<=tv<t1): continue
        if WORDS[g[0]][0].startswith("תעקוב") or any(WORDS[j][1]>=V(37.36) and WORDS[j][1]<V(41.92) for j in g): return
        d=ImageDraw.Draw(fr); words=[WORDS[j][0] for j in g]; q=[heb(x) for x in words]; sp=d.textlength(" ",font=FC); wd=[d.textlength(x,font=FC) for x in q]; tot=sum(wd)+sp*(len(q)-1); x=(W+tot)/2
        for j,(w0,s0,l0) in zip(g,zip(words,q,wd)):
            x-=l0; on=tv>=WORDS[j][1]; col=YEL if w0 in KEY else (255,255,255); a=255 if on else 110
            k=ease((tv-WORDS[j][1])/0.1) if on else 0
            d.text((x+4,1508+6),s0,font=FC,fill=(0,0,0,int(a*0.55)),stroke_width=10,stroke_fill=(0,0,0,int(a*0.55)))
            d.text((x,1508+int(10*(1-k))),s0,font=FC,fill=col+(a,),stroke_width=10,stroke_fill=(0,0,0,a)); x-=sp
        return
FOCUS={"cut":(0.40,0.45),"bite":(0.55,0.45),"push":(0.6,0.5),"macro":(0.5,0.5),"roots":(0.38,0.55),"holes":(0.5,0.5),"creep":(0.62,0.55),
"poison":(0.6,0.5),"toaster":(0.5,0.45),"fuzz":(0.5,0.5),"bag":(0.45,0.5),"trash":(0.5,0.45)}
def punch(img,nm,lt,ln):
    """slow continuous push-in toward the action (no jump cuts: those read as flashing)"""
    if nm not in FOCUS: return img
    z=1.0+0.10*min(1.0,lt/max(ln,0.1)); fx,fy=FOCUS[nm]; cw,chh=int(W/z),int(H/z)
    x0=int(min(max(fx*W-cw/2,0),W-cw)); y0=int(min(max(fy*H-chh/2,0),H-chh))
    return img.crop((x0,y0,x0+cw,y0+chh)).resize((W,H),Image.BICUBIC)
SMOOTH={"macro":2,"fuzz":2,"roots":1,"holes":1,"creep":1,"poison":1,"bag":2}   # temporal average radius: kills shimmer on fine hairs and the bag jitter
_cache={}
def load(fi):
    if fi in _cache: return _cache[fi]
    fn=f"fr/f{fi:05d}.jpg"
    if not os.path.exists(fn): return None
    im=np.asarray(Image.open(fn).convert("RGB").resize((W,H),Image.BILINEAR)).astype(np.float32)
    if len(_cache)>8: _cache.pop(next(iter(_cache)))
    _cache[fi]=im; return im
def frame_at(fi,nm,lo,hi):
    r=SMOOTH.get(nm,0); acc=None; n=0
    for j in range(max(lo,fi-r),min(hi,fi+r)+1):
        x=load(j)
        if x is None: continue
        w=1.0 if j==fi else 0.6
        acc=x*w if acc is None else acc+x*w; n+=w
    if acc is None: return None
    return grade(Image.fromarray(np.clip(acc/n,0,255).astype(np.uint8)))
seq=[]   # (frame file index, shot name, local seconds, shot length seconds)
for i,(nm,d) in enumerate(SHOTS):
    n=USE[i]
    nom=int(round(d*FPS)); avail=nom if n<nom else min(NFR[i],n)
    for k in range(n):
        src=min(NFR[i]-1,int(k*(avail-1)/max(1,n-1)))
        seq.append((START[i]+src,nm,k/FPS,n/FPS))
N=len(seq); DUR=N/FPS
cuts=[sum(USE[:i])/FPS for i in range(len(SHOTS))]; cut=dict(zip([s for s,_ in SHOTS],cuts))
SF=[("aevalsrc=0.6*sin(2*PI*140*t)*exp(-t*18)+0.3*sin(2*PI*2600*t)*exp(-t*40):d=0.4:s=44100",cut["cut"]+1.8*0.44,0.22),
("anoisesrc=d=0.25:c=white:a=0.6:r=44100,bandpass=f=2400:w=1.2,afade=t=out:st=0.05:d=0.2",cut["bite"]+1.8*0.4,0.20),
("aevalsrc=0.5*sin(2*PI*660*t)*exp(-t*4)+0.3*sin(2*PI*990*t)*exp(-t*5):d=0.9:s=44100",cut["title"]+0.05,0.12),
("anoisesrc=d=2.5:c=pink:a=0.4:r=44100,bandpass=f=1800:w=1.0,afade=t=in:d=1.2,afade=t=out:st=1.6:d=0.9",cut["roots"]+0.5,0.05),
("aevalsrc=0.3*sin(2*PI*(180+60*t)*t):d=2.5:s=44100,afade=t=in:d=0.6,afade=t=out:st=1.8:d=0.7",cut["poison"]+0.6,0.06),
("aevalsrc=0.7*sin(2*PI*900*t)*exp(-t*25)+0.5*sin(2*PI*120*t)*exp(-t*12):d=0.5:s=44100",cut["toaster"]+2.0*0.42,0.24),
("anoisesrc=d=0.9:c=white:a=0.5:r=44100,bandpass=f=3000:w=1.5,tremolo=f=16:d=0.9,afade=t=out:st=0.5:d=0.4",cut["bag"]+0.1,0.14),
("aevalsrc=0.4*sin(2*PI*1320*t)*exp(-t*9)+0.3*sin(2*PI*1760*t)*exp(-t*9):d=0.5:s=44100",cut["follow"]+4.2*0.55,0.12),
("aevalsrc=0.8*sin(2*PI*80*t)*exp(-t*8)+0.3*sin(2*PI*700*t)*exp(-t*20):d=0.7:s=44100",cut["trash"]+3.6*0.5,0.22),
("aevalsrc=0.7*sin(2*PI*1500*t)*exp(-t*22)+0.5*sin(2*PI*300*t)*exp(-t*14):d=0.5:s=44100",cut["trash"]+3.6*0.84,0.20)]
cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voice.mp3"]
for e,at,v in SF: cmd+=["-f","lavfi","-i",e]
fc=f"[1:a]aresample=44100,asplit=2[p][q];[p]atrim=0:{GAPAT-0.03},apad[pa];[q]atrim=start={GAPAT-0.03},asetpts=PTS-STARTPTS,adelay={int((GAPAT-0.03+GAP)*1000)}:all=1[qa];"; labs="[pa][qa]"
for j,(e,at,v) in enumerate(SF):
    fc+=f"[{2+j}:a]volume={v},adelay={int(at*1000)}:all=1[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(SF)+2}:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-15:TP=-1.5[au]"
cmd+=["-filter_complex",fc,"-map","0:v","-map","[au]","-t",str(DUR),"-c:v","libx264","-preset","medium","-crf","17","-maxrate","15M","-bufsize","30M","-pix_fmt","yuv420p","-movflags","+faststart","-c:a","aac","-b:a","192k","-ar","48000","final.mp4"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE); missing=0; last=None; len_done=0
SR={nm:(START[i],START[i]+NFR[i]-1) for i,(nm,_) in enumerate(SHOTS)}
for (fi,nm,lt,ln) in seq:
    im=frame_at(fi,nm,*SR[nm])
    if im is None: missing+=1
    else: last=im
    if last is None: last=Image.new("RGB",(W,H),(10,60,45))
    fr=punch(last,nm,lt,ln).convert("RGBA")
    if nm!="title": draw_caption(fr,len_done/FPS)
    len_done+=1
    if nm=="title":
        k=ease(lt/0.2); o=ease((ln-lt)/0.2); paste_c(fr,T_title,W/2,430,0.6+0.4*k,min(k,o))
        d=ImageDraw.Draw(fr); wl=int(330*k*o); d.rounded_rectangle((W/2-wl,548,W/2+wl,564),radius=8,fill=(255,217,61,int(255*min(k,o))))
    if nm=="follow": typewriter(fr,lt)
    if nm=="end": paste_c(fr,T_ch,W/2,470,1.0,ease(lt/0.3))
    p.stdin.write(fr.convert("RGB").tobytes())
p.stdin.close(); rc=p.wait()
open("log.txt","w").write(f"raqm {RAQM} frames {N} missing {missing} rc {rc} dur {DUR}\n"); print(open("log.txt").read()); sys.exit(rc)
