# two-part sample compose (round 13): 30 fps frames (fr_s2) -> 1080x1920, easing push per shot, word captions (measured onsets for the four "כאן"),
# 2-frame temporal blend on fast moves, audio cut from full-take1.mp3. Outputs manhole_partA.mp4 (lines 1-4) and manhole_partB.mp4 (lines 6-7).
import os, json, glob, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
os.environ["S2"]="1"; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import film
W,H=1080,1920; FPS=30; YEL=(255,217,61)
words=json.load(open("narration/words_est.json"))
KEY={"עגול","ביוב","ליפול","מושלם","סיבות","כאן","וכאן","מרובע","בפינות","שווה","מתפזר"}
def font(sz): return ImageFont.truetype("fonts/DejaVuSans-Bold.ttf",sz,layout_engine=ImageFont.Layout.RAQM)
FC=font(110)
def ss(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def caption(im,t):
    cur=[w for w in words if w[1]-0.03<=t<w[2]+0.05]
    if not cur: return im
    w=cur[-1][0].strip(".,:?"); col=YEL if w in KEY else (255,255,255)
    d=ImageDraw.Draw(im); bb=d.textbbox((0,0),w,font=FC); x=(W-(bb[2]-bb[0]))/2
    d.text((x,1380),w,font=FC,fill=col,stroke_width=14,stroke_fill=(0,0,0)); return im
def load(F):
    F=max(0,min(film.TOTAL-1,F)); p="fr_s2/f%05d.png"%F
    return Image.open(p).convert("RGB") if os.path.exists(p) else None
os.makedirs("out_s2",exist_ok=True); n=0
for part,(a,b) in zip("AB",[(0,film.NA),(film.NA,film.TOTAL)]):
    for F in range(a,b):
        im=load(F); 
        if im is None: im=load(F-1) or load(F+1)
        prv=load(F-1) if F>a else None
        if prv is not None and film.shot_of(F)[0]==film.shot_of(F-1)[0]: im=Image.blend(im,prv,0.28)      # light temporal blur
        im=im.resize((W,H),Image.LANCZOS); i,(nm,D,sc),u=film.shot_of(F); t=film.t_of(F)
        z=1.0+0.04*ss(u)
        if z>1.0: big=im.resize((int(W*z),int(H*z)),Image.LANCZOS); x=int((W*z-W)/2); y=int((H*z-H)/2); im=big.crop((x,y,x+W,y+H))
        im=caption(im,t); im.save("out_s2/%s%05d.jpg"%(part,F-a),quality=93)
    t0=film.PARTS["AB".index(part)][1]; dur=(b-a)/FPS
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-i","out_s2/"+part+"%05d.jpg","-ss",f"{t0:.3f}","-t",f"{dur:.3f}","-i","narration/full-take1.mp3","-i","sfx_%s.wav"%part,"-filter_complex","[1:a]loudnorm=I=-15:TP=-1.5:LRA=7[n];[2:a]volume=0.6[s];[n][s]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]","-map","0:v","-map","[a]","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-b:a","192k","-t",f"{dur:.3f}","manhole_part%s.mp4"%part],check=True)
print("done")
