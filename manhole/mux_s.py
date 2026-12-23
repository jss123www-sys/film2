# 10 s SAMPLE compose for the manhole video: 15 fps frames (fr_s) -> 30 fps 1080x1920, slow push per shot, word captions
# (timed by character share inside each line's speech window: lines.json has no per-word times), one label pill, audio from full-take1.mp3.
import os, json, glob, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
os.environ["SAMPLE"]="1"; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import film
W,H=1080,1920; FPS=30; YEL=(255,217,61); DUR=10.0
LINES=["למה הכול עגול?","למה מכסה ביוב הוא עגול? יש כמה סיבות.","אחת: הוא לא יכול ליפול דרך החור.","שתיים: הוא מתיישב מושלם, לא משנה איך מניחים אותו."]
KEY={"עגול","ביוב","ליפול","מושלם","סיבות"}
L=json.load(open("narration/lines.json"))["lines"]
words=[]
for t,ln in zip(LINES,L):
    ws=t.split(); a,b=ln["speech_start"]+ln["start_in_full"],ln["speech_end"]+ln["start_in_full"]
    if "speech_start" in ln and ln["start_in_full"]>0 and ln["speech_start"]>ln["start_in_full"]: a=ln["speech_start"]; b=ln["speech_end"]   # absolute already
    tot=sum(len(w) for w in ws); c=a
    for w in ws: d=(b-a)*len(w)/tot; words.append((w,c,c+d)); c+=d
def font(sz): return ImageFont.truetype("fonts/DejaVuSans-Bold.ttf",sz,layout_engine=ImageFont.Layout.RAQM)
FC=font(110); FL=font(64)
def ss(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def caption(im,t):
    cur=[w for w in words if w[1]-0.03<=t<w[2]+0.05]
    if not cur: return im
    w=cur[-1][0].strip(".,:?"); col=YEL if w in KEY else (255,255,255)
    d=ImageDraw.Draw(im); bb=d.textbbox((0,0),w,font=FC); x=(W-(bb[2]-bb[0]))/2
    d.text((x,1380),w,font=FC,fill=col,stroke_width=14,stroke_fill=(0,0,0)); return im
def pill(im,t,t0,t1,txt):
    if not t0<=t<t1: return im
    d=ImageDraw.Draw(im,"RGBA"); bb=d.textbbox((0,0),txt,font=FL); w_=bb[2]-bb[0]; h_=bb[3]-bb[1]; x=(W-w_)/2-40; y=300
    d.rounded_rectangle([x,y,x+w_+80,y+h_+60],radius=40,fill=(0,0,0,235),outline=YEL,width=6); d.text((x+40,y+22),txt,font=FL,fill=YEL); return im
frames=sorted(glob.glob("fr_s/f*.png")); N=int(DUR*FPS)
os.makedirs("out_s",exist_ok=True)
for o in range(N):
    t=o/FPS; F=min(int(t*film.RFPS),film.TOTAL-1); i,(name,D,scn),u=film.shot_of(F)
    p="fr_s/f%05d.png"%F
    if not os.path.exists(p): p=frames[-1] if frames else p
    im=Image.open(p).convert("RGB").resize((W,H),Image.LANCZOS)
    z=1.0+0.05*ss((F-film.START[i])/max(1,film.NFR[i]))
    if z>1.0:
        big=im.resize((int(W*z),int(H*z)),Image.LANCZOS); x=int((W*z-W)/2); y=int((H*z-H)/2); im=big.crop((x,y,x+W,y+H))
    im=pill(im,t,2.2,4.6,"מכסה עגול") if False else im
    im=caption(im,t); im.save("out_s/o%05d.jpg"%o,quality=93)
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-i","out_s/o%05d.jpg","-t","10","-i","narration/full-take1.mp3","-af","loudnorm=I=-14:TP=-1:LRA=7","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-b:a","192k","-shortest","manhole_sample.mp4"],check=True)
print("done")
