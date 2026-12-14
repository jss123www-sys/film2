# Draws hand X-ray films from the real joint positions of the hand model (assets/joints.json). PIL only.
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter
D=os.path.dirname(os.path.abspath(__file__))
J=json.load(open(os.path.join(D,'assets','joints.json')))['right']
import numpy as np
def V(n): return np.array(J[n])
w=V('wrist'); mid=V('middle-finger-tip'); u=(mid-w); u/=np.linalg.norm(u)
v=V('index-finger-phalanx-proximal')-V('pinky-finger-phalanx-proximal'); v-=u*v.dot(u); v/=np.linalg.norm(v)
def P(n,W,H,mir):
    p=V(n)-w; x=p.dot(v)*(-1 if mir else 1); y=p.dot(u)
    s=H/0.215; return (W/2+x*s, H*0.92-y*s)
CH=[['wrist','thumb-metacarpal','thumb-phalanx-proximal','thumb-phalanx-distal','thumb-tip']]+[[f+'-finger-metacarpal',f+'-finger-phalanx-proximal',f+'-finger-phalanx-intermediate',f+'-finger-phalanx-distal',f+'-finger-tip'] for f in ('index','middle','ring','pinky')]
def film(path,W=480,H=600,seed=0,mir=False,tilt=0.0):
    r=random.Random(seed)
    im=Image.new('RGB',(W,H),(10,16,26)); d=ImageDraw.Draw(im)
    # soft tissue glow
    soft=Image.new('L',(W,H),0); ds=ImageDraw.Draw(soft)
    for ch in CH:
        pts=[P(n,W,H,mir) for n in ch]; ds.line(pts,fill=70,width=int(W*0.12),joint='curve')
        for p in pts: ds.ellipse([p[0]-W*0.06,p[1]-W*0.06,p[0]+W*0.06,p[1]+W*0.06],fill=70)
    pw=P('wrist',W,H,mir); ds.polygon([(pw[0]-W*0.17,H),(pw[0]+W*0.17,H),(pw[0]+W*0.2,pw[1]-H*0.12),(pw[0]-W*0.2,pw[1]-H*0.12)],fill=70)
    soft=soft.filter(ImageFilter.GaussianBlur(W*0.03))
    bones=Image.new('L',(W,H),0); db=ImageDraw.Draw(bones)
    def bone(a,b,wd,gap):
        ax,ay=a; bx,by=b; L=math.hypot(bx-ax,by-ay); ux,uy=(bx-ax)/L,(by-ay)/L
        a2=(ax+ux*gap,ay+uy*gap); b2=(bx-ux*gap,by-uy*gap)
        db.line([a2,b2],fill=200,width=int(wd)); 
        for (cx,cy),k in ((a2,1.25),(b2,1.2)): db.ellipse([cx-wd*0.5*k,cy-wd*0.5*k,cx+wd*0.5*k,cy+wd*0.5*k],fill=235)
        db.line([a2,b2],fill=170,width=max(1,int(wd*0.25)))   # marrow, darker core
    for ch in CH:
        pts=[P(n,W,H,mir) for n in ch]
        if ch[0]=='wrist': pts=pts[1:]; pts[0]=(pts[0][0]*0.75+pw[0]*0.25,pts[0][1]*0.75+pw[1]*0.25)
        else:
            # metacarpal starts in the carpals
            pts[0]=(pts[0][0]*0.6+pw[0]*0.4,pts[0][1]*0.6+pw[1]*0.4)
        for k in range(len(pts)-1):
            wd=W*(0.058 if k==0 else 0.05-0.006*k)
            bone(pts[k],pts[k+1],wd,W*0.011)
    # carpals: cluster of small rounded stones
    for k in range(8):
        cx=pw[0]+r.uniform(-W*0.11,W*0.11); cy=pw[1]+r.uniform(-H*0.06,H*0.01); rr=W*r.uniform(0.025,0.038)
        db.ellipse([cx-rr,cy-rr*0.85,cx+rr,cy+rr*0.85],fill=215)
    # radius and ulna
    for sx,wd in ((-0.07,0.075),(0.08,0.055)):
        x0=pw[0]+W*sx; bone((x0,pw[1]+H*0.06),(x0*0.98+W*0.01,H+20),W*wd,4)
    bones=bones.filter(ImageFilter.GaussianBlur(1.6))
    glow=bones.filter(ImageFilter.GaussianBlur(W*0.012))
    base=np.array(im).astype(float)
    s=np.array(soft).astype(float)[...,None]/255; b=np.array(bones).astype(float)[...,None]/255; g=np.array(glow).astype(float)[...,None]/255
    col=np.array([0.82,0.92,1.0])*255
    out=base+s*col*0.85+b*col*0.9+g*col*0.3
    # film grain + vignette + label strip
    out+=np.random.default_rng(seed).normal(0,5,out.shape)
    yy,xx=np.mgrid[0:H,0:W]; vg=1-0.45*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2); out*=vg[...,None]
    im=Image.fromarray(np.clip(out,0,255).astype('uint8'))
    if tilt: im=im.rotate(tilt,resample=Image.BICUBIC,fillcolor=(10,16,26))
    d=ImageDraw.Draw(im); d.rectangle([W*0.06,H*0.03,W*0.4,H*0.07],fill=(200,205,210)); d.text((W*0.75,H*0.04),"L" if mir else "R",fill=(230,240,250))
    im.save(path)
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else os.path.join(D,'assets')
    os.makedirs(out,exist_ok=True)
    film(os.path.join(out,'xray_L.png'),seed=1,mir=True)
    film(os.path.join(out,'xray_R.png'),seed=2)
    for i in range(12): film(os.path.join(out,'xray_%02d.png'%i),seed=10+i,mir=(i%2==0),tilt=random.Random(i).uniform(-6,6))
