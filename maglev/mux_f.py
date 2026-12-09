import subprocess, json, os, sys, math, glob
from PIL import Image, ImageDraw, ImageFont, features
W,H=1080,1920; FPS=30; SP=1.12; GAP=1.0; CUT=8.12
N=int(os.environ.get("NFR","1990"))
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
RAQM=features.check("raqm")
import numpy as np
GR=float(os.environ.get("GR","0.5"))
def grade(im):
    # Levi 9.12: raw render too bright/pale, full grade too much -> balanced middle (GR 0..1)
    k=GR; x=np.asarray(im).astype(np.float32)/255
    x=(x*(1-0.07*k))**(1+0.22*k)
    x=x+0.05*k*np.sin((x-0.5)*np.pi)
    l=(x*np.array([0.2126,0.7152,0.0722],dtype=np.float32)).sum(-1,keepdims=True)
    x=l+(x-l)*(1+0.3*k)
    return Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8))
def heb(s): return s if RAQM else s[::-1]
def V(a): return a/SP+(GAP if a>=CUT else 0.0)
ws=json.load(open("words_f.json"))
# ---- caption groups: up to 3 words, break on punctuation
groups=[]; cur=[]
for i,(wd,a,b) in enumerate(ws):
    cur.append(i)
    if wd[-1] in ".,?:!" or len(cur)==3 or sum(len(ws[j][0]) for j in cur)>13: groups.append(cur); cur=[]
if cur: groups.append(cur)
ENDCARD=V(69.2)
F=ImageFont.truetype(FONT,88)
def cap_img(g,hi):
    im=Image.new("RGBA",(W,170),(0,0,0,0)); d=ImageDraw.Draw(im)
    f=F; txt=[heb(ws[i][0]) for i in g]
    sp=d.textlength(" ",font=f); wd=[d.textlength(x,font=f) for x in txt]; tot=sum(wd)+sp*(len(g)-1)
    if tot>W-90:
        f=ImageFont.truetype(FONT,int(88*(W-90)/tot)); sp=d.textlength(" ",font=f); wd=[d.textlength(x,font=f) for x in txt]; tot=sum(wd)+sp*(len(g)-1)
    x=(W+tot)/2
    for k,(s,l) in enumerate(zip(txt,wd)):
        x-=l
        d.text((x+4,34),s,font=f,fill=(0,0,0,150),stroke_width=9,stroke_fill=(0,0,0,150))
        d.text((x,28),s,font=f,fill=(255,255,255,255) if k==hi else (175,175,175,255),stroke_width=9,stroke_fill=(0,0,0,255)); x-=sp
    return im
caps=[]   # (t0,t1,img)
for gi,g in enumerate(groups):
    for k,i in enumerate(g):
        t0=V(ws[i][1])
        if k+1<len(g): t1=V(ws[g[k+1]][1])
        else:
            t1=V(ws[i][2])+0.3
            if gi+1<len(groups): t1=min(t1,V(ws[groups[gi+1][0]][1])-0.01)
        if t0>=ENDCARD-0.01: continue
        caps.append((t0,t1,cap_img(g,k)))
def text_img(s,size,fill=(255,255,255,255),stroke=10,pad=40,bg=None,radius=40):
    f=ImageFont.truetype(FONT,size); d=ImageDraw.Draw(Image.new("RGBA",(4,4))); s2=heb(s)
    l,t,r,b=d.textbbox((0,0),s2,font=f,stroke_width=stroke)
    im=Image.new("RGBA",(r-l+2*pad,b-t+2*pad),(0,0,0,0)); d=ImageDraw.Draw(im)
    if bg: d.rounded_rectangle((0,0,im.width-1,im.height-1),radius=radius,fill=bg)
    d.text((pad-l,pad-t),s2,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0,255))
    return im
def ease(x): x=max(0.0,min(1.0,x)); return 1-(1-x)**3
def paste_c(base,im,cx,cy,scale=1.0,alpha=1.0):
    if scale!=1.0: im=im.resize((max(2,int(im.width*scale)),max(2,int(im.height*scale))),Image.LANCZOS)
    if alpha<1.0:
        im=im.copy(); al=im.getchannel("A").point(lambda v:int(v*alpha)); im.putalpha(al)
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
T_title=text_img("מחוץ לקופסה",150,stroke=14)
T_follow=text_img("עקוב  +",84,stroke=0,pad=44,bg=(225,40,45,255),radius=70)
T_cm=text_img("1 ס״מ",120,fill=(255,217,61,255),stroke=12)
T_kmh=text_img("קמ״ש",80,stroke=9)
T_next=text_img("בסרטון הבא",70,fill=(255,217,61,255),stroke=8)
T_q=text_img("למה מעלית לא נופלת?",92,stroke=10)
T_ch=text_img("מחוץ לקופסה",64,stroke=0,pad=34,bg=(20,60,45,235),radius=50)
tt=CUT/SP
def overlays(fr,t):
    if tt-0.05<=t<tt+GAP+0.25:
        k=ease((t-(tt-0.05))/0.25); out=ease(((tt+GAP+0.25)-t)/0.2)
        paste_c(fr,T_title,W/2,430,0.6+0.4*k,min(k,out))
        d=ImageDraw.Draw(fr); wl=int(330*k*out); d.rounded_rectangle((W/2-wl,548,W/2+wl,564),radius=8,fill=(255,217,61,int(255*min(k,out))))
    a0,a1=V(31.3),V(33.8)
    if a0<=t<a1:
        k=ease((t-a0)/0.25); out=ease((a1-t)/0.25); pul=1+0.04*math.sin((t-a0)*9)
        paste_c(fr,T_follow,W/2,1290,(0.5+0.5*k)*pul,min(k,out))
    a0,a1=V(38.84),V(40.25)
    if a0<=t<a1:
        k=ease((t-a0)/0.2); out=ease((a1-t)/0.2); paste_c(fr,T_cm,W/2,400,0.6+0.4*k,min(k,out))
    a0,a1,a2=V(66.72),V(67.9),V(69.15)
    if a0<=t<a2:
        v=int(round(430*ease((t-a0)/(a1-a0)))) if t<a1 else 430
        k=ease((t-a0)/0.2); out=ease((a2-t)/0.2); pop=1+0.18*math.exp(-(t-a1)*8) if t>=a1 else 1.0
        num=text_img(str(v),230,fill=(255,217,61,255),stroke=16)
        paste_c(fr,num,W/2,380,pop,min(k,out)); paste_c(fr,T_kmh,W/2,560,1.0,min(k,out))
    if t>=ENDCARD:
        k=ease((t-ENDCARD)/0.3)
        paste_c(fr,T_next,W/2,330,1.0,k); paste_c(fr,T_q,W/2,470,0.7+0.3*k,k); paste_c(fr,T_ch,W/2,1560,1.0,ease((t-ENDCARD-0.4)/0.3))
# ---- audio
D=int((CUT/SP+GAP)*1000)
def sfx(expr,at,vol): return (expr,V(at) if at>=0 else -at,vol)
SF=[sfx("anoisesrc=d=0.7:c=pink:a=0.5:r=44100,bandpass=f=1200:w=1.5,afade=t=in:d=0.15,afade=t=out:st=0.25:d=0.45",2.45,0.15),
sfx("aevalsrc=0.5*sin(2*PI*110*t)*(0.6+0.4*sin(2*PI*5*t)):d=1.6:s=44100,afade=t=in:d=0.5,afade=t=out:st=1.0:d=0.6",6.3,0.06),
sfx("aevalsrc=0.5*sin(2*PI*660*t)*exp(-t*4)+0.3*sin(2*PI*990*t)*exp(-t*5):d=0.9:s=44100",-(CUT/SP+0.05),0.12),
sfx("anoisesrc=d=0.6:c=pink:a=0.5:r=44100,bandpass=f=900:w=1.5,afade=t=in:d=0.2,afade=t=out:st=0.3:d=0.3",10.45,0.13),
sfx("aevalsrc=0.8*sin(2*PI*85*t)*exp(-t*9)+0.3*sin(2*PI*1900*t)*exp(-t*30):d=0.8:s=44100",11.85,0.26),
sfx("aevalsrc=0.8*sin(2*PI*85*t)*exp(-t*9)+0.3*sin(2*PI*1900*t)*exp(-t*30):d=0.8:s=44100",13.42,0.22),
sfx("anoisesrc=d=1.6:c=pink:a=0.5:r=44100,bandpass=f=500:w=1.5,afade=t=in:d=0.8,afade=t=out:st=1.0:d=0.6",14.1,0.10),
sfx("aevalsrc=0.4*sin(2*PI*140*t)*(1-exp(-t*3)):d=0.9:s=44100,afade=t=out:st=0.6:d=0.3",17.7,0.08),
sfx("aevalsrc=0.8*sin(2*PI*95*t)*exp(-t*8)+0.4*sin(2*PI*2400*t)*exp(-t*18)+0.2*sin(2*PI*3300*t)*exp(-t*14):d=0.9:s=44100",25.15,0.26),
sfx("aevalsrc=0.9*sin(2*PI*70*t)*exp(-t*7)+0.2*sin(2*PI*900*t)*exp(-t*25):d=0.9:s=44100",28.0,0.26),
sfx("aevalsrc=0.4*sin(2*PI*1320*t)*exp(-t*9)+0.3*sin(2*PI*1760*t)*exp(-t*9):d=0.5:s=44100",31.5,0.10),
sfx("aevalsrc=0.4*sin(2*PI*1760*t)*exp(-t*12):d=0.4:s=44100",34.7,0.10),
sfx("aevalsrc=0.3*sin(2*PI*2200*t)*(lt(mod(t\\,0.09)\\,0.03)):d=2.3:s=44100,afade=t=out:st=1.8:d=0.5",35.3,0.05),
sfx("aevalsrc=0.4*sin(2*PI*880*t)*exp(-t*5)+0.3*sin(2*PI*1320*t)*exp(-t*5):d=0.8:s=44100",39.0,0.10),
sfx("aevalsrc=0.4*sin(2*PI*600*t)*(lt(mod(t\\,0.075)\\,0.02)):d=1.7:s=44100,afade=t=out:st=1.3:d=0.4",47.05,0.08),
sfx("aevalsrc=0.35*sin(2*PI*(90+28*t)*t):d=5.0:s=44100,afade=t=in:d=1.2,afade=t=out:st=4.5:d=0.5",56.8,0.07),
sfx("anoisesrc=d=1.6:c=pink:a=0.5:r=44100,bandpass=f=700:w=1.5,afade=t=in:d=0.7,afade=t=out:st=0.8:d=0.8",63.75,0.20),
sfx("aevalsrc=0.3*sin(2*PI*(300+500*t)*t):d=1.1:s=44100,afade=t=in:d=0.2,afade=t=out:st=0.9:d=0.2",66.72,0.07),
sfx("aevalsrc=0.5*sin(2*PI*1046*t)*exp(-t*4)+0.3*sin(2*PI*1568*t)*exp(-t*4):d=1.0:s=44100",67.95,0.12)]
DUR=N/FPS
cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voice.mp3"]
for e,at,v in SF: cmd+=["-f","lavfi","-i",e]
fc=f"[1:a]aresample=44100,asplit=2[p][q];[p]atrim=0:{CUT},atempo={SP}[pa];[q]atrim=start={CUT},asetpts=PTS-STARTPTS,atempo={SP},adelay={D}:all=1[qa];[pa]apad[pap];"
labs="[pap][qa]"
for j,(e,at,v) in enumerate(SF):
    fc+=f"[{2+j}:a]volume={v},adelay={int(at*1000)}:all=1[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(SF)+2}:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-15:TP=-1.5[au]"
cmd+=["-filter_complex",fc,"-map","0:v","-map","[au]","-t",str(DUR),"-c:v","libx264","-preset","medium","-crf","17","-maxrate","15M","-bufsize","30M","-pix_fmt","yuv420p","-movflags","+faststart","-c:a","aac","-b:a","192k","-ar","48000","final.mp4"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
missing=0; last=None
for f in range(N):
    fn=f"fr/f{f:05d}.jpg"; t=f/FPS
    if os.path.exists(fn):
        try: last=grade(Image.open(fn).convert("RGB").resize((W,H),Image.LANCZOS))
        except Exception: missing+=1
    else: missing+=1
    if last is None: last=Image.new("RGB",(W,H),(10,60,45))
    fr=last.convert("RGBA")
    for (t0,t1,im) in caps:
        if t0<=t<t1: fr.alpha_composite(im,(0,1500)); break
    overlays(fr,t)
    p.stdin.write(fr.convert("RGB").tobytes())
p.stdin.close(); rc=p.wait()
print("raqm",RAQM,"frames",N,"missing",missing,"rc",rc)
open("log.txt","w").write(f"raqm {RAQM} frames {N} missing {missing} rc {rc}\n")
sys.exit(rc)
