# sample compose: frames + narration + word captions (same caption look as the bread film)
import os, glob, json, subprocess, math
from PIL import Image, ImageDraw, ImageFont
FPS=30; W,H=1080,1920
fr=sorted(glob.glob('fr/f*.jpg')); N=len(fr)
words=json.load(open('words.json')); KEY={"מלוכלך","אסלה.","חיידקים","עשרה","האסלה.","חם,","מנקה","ענן","מטר","וחצי,","תעקוב:","בלחי,","מכסה","אלכוהול","שלך?"}
try: FC=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",76,layout_engine=ImageFont.Layout.RAQM)
except Exception: FC=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",76)
PLAT=os.environ.get("PLAT","ig"); TGT={"ig":(300,1690),"tt":(985,1010)}[PLAT]; DY=0 if PLAT=="ig" else 300; SRC=(540,1300) if PLAT=="ig" else (900,1335); YEL=(255,217,61)
F0,F1=29.35,34.05                       # follow window: card + typewriter + arrow to the real follow button
FL=["תעקוב: עובדה אחת ביום","שתגרום לך לראות את העולם אחרת"]
def ease(x): x=max(0.0,min(1.0,x)); return 1-(1-x)**3
def font(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",sz,layout_engine=ImageFont.Layout.RAQM)
    except Exception: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",sz)
FF=font(60)
def curve(d,a,b,k,w=10,bend=-0.35):
    ax,ay=a; bx,by=b; mx,my=(ax+bx)/2-(by-ay)*bend,(ay+by)/2+(bx-ax)*bend
    pts=[((1-u)**2*ax+2*(1-u)*u*mx+u*u*bx,(1-u)**2*ay+2*(1-u)*u*my+u*u*by) for u in [i/60*k for i in range(61)]]
    for i in range(0,len(pts)-1,2): d.line([pts[i],pts[i+1]],fill=YEL,width=w)
    if k>0.95:
        p,q=pts[-1],pts[-3]; an=math.atan2(p[1]-q[1],p[0]-q[0])
        for s_ in (0.5,-0.5): d.line([p,(p[0]-40*math.cos(an+s_),p[1]-40*math.sin(an+s_))],fill=YEL,width=w)
def typewriter(im,t):
    ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov); full=FL[0]+"\n"+FL[1]; n=int(max(0,t-0.15)/0.04); ls=full[:n].split("\n")
    a=ease(t/0.2); d.rectangle((0,0,W,H),fill=(0,0,0,int(70*a))); d.rounded_rectangle((60,1040+DY,1020,1290+DY),32,fill=(10,30,25,int(215*a)))
    for i,l in enumerate(ls):
        bb=d.textbbox((0,0),l,font=FF); d.text((540-(bb[2]-bb[0])/2,1075+DY+i*100),l,font=FF,fill=((255,255,255) if i==0 else YEL)+(255,))
    if n<len(full) and int(t*4)%2==0:
        bb=d.textbbox((0,0),ls[-1],font=FF); x=540-(bb[2]-bb[0])/2-14; y=1080+DY+(len(ls)-1)*100; d.rectangle((x,y,x+6,y+64),fill=(255,255,255,255))
    if n>=len(full): curve(d,SRC,TGT,ease((t-0.15-len(full)*0.04)/0.5))
    return Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB")
G=[];cur=[]
for i,(w,t) in enumerate(words):
    cur.append(i)
    if w[-1] in ".,:?" or len(cur)==3: G.append(cur); cur=[]
if cur: G.append(cur)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voice.mp3",
  "-f","lavfi","-i","anoisesrc=c=pink:d=0.7:a=0.5,highpass=f=500,lowpass=f=4000,afade=t=in:d=0.35,afade=t=out:st=0.35:d=0.35","-f","lavfi","-i","anoisesrc=c=brown:d=2.5:a=0.6,lowpass=f=600,afade=t=in:d=0.2,afade=t=out:st=0.8:d=1.7","-f","lavfi","-i","sine=f=900:d=0.12,afade=t=out:d=0.12",
  "-filter_complex",f"[2:a]adelay=3700:all=1,volume=0.18[w];[3:a]adelay=18400:all=1,volume=0.22[r];[4:a]adelay=29400:all=1,volume=0.15[p];[1:a]atrim=0:{N/FPS}[v];[v][w][r][p]amix=inputs=4:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]","-map","0:v","-map","[a]","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","final.mp4"],stdin=subprocess.PIPE)
for n,f in enumerate(fr):
    im=Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS); tv=n/FPS
    if F0<=tv<F1: im=typewriter(im,tv-F0)
    d=ImageDraw.Draw(im)
    for gi,g in enumerate(G):
        if F0<=tv<F1: break
        t0=words[g[0]][1]; t1=words[G[gi+1][0]][1] if gi+1<len(G) else t0+1.2
        if not (t0<=tv<t1): continue
        ws=[words[j][0] for j in g]; sp=d.textlength(" ",font=FC); wd=[d.textlength(x,font=FC) for x in ws]; x=(W+sum(wd)+sp*(len(ws)-1))/2
        for j,w0,l0 in zip(g,ws,wd):
            x-=l0; on=tv>=words[j][1]; col=(255,207,51) if w0 in KEY else (255,255,255)
            d.text((x,1508),w0,font=FC,fill=col if on else (200,200,200),stroke_width=10,stroke_fill=(0,0,0)); x-=sp
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print("frames",N)
