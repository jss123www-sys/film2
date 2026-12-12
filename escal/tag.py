# simple black spray tag "the.dan.studio" as a transparent PNG: hand-sprayed letters (wobbly baseline, uneven stroke),
# soft overspray haze, a few thin drips. One colour only, black.
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import random, math, sys
W,H=2600,900; R=random.Random(9)
F=ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf",300)
txt="the.dan.studio"
ink=Image.new("L",(W,H),0); x=120
for i,ch in enumerate(txt):
    g=Image.new("L",(420,560),0); d=ImageDraw.Draw(g)
    d.text((60,60),ch,font=F,fill=255,stroke_width=R.randint(2,7),stroke_fill=255)
    g=g.rotate(R.uniform(-6,6),resample=Image.BICUBIC,center=(200,320))
    dy=int(18*math.sin(i*0.9)+R.uniform(-10,10))+ (40 if ch=='.' else 0)*0
    ink.paste(Image.new("L",g.size,255),(x-60,140+dy),g)
    x+=int(F.getlength(ch)*R.uniform(0.9,1.02))
ink=ink.crop((0,0,x+80,H)); W=ink.size[0]
# spray texture: edges slightly soft and eaten
ink=ink.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v:255 if v>120 else int(v*1.6))
grain=Image.effect_noise((W,H),70).point(lambda v:255 if v>22 else 175)
ink=ImageChops.multiply(ink,grain)
haze=ink.filter(ImageFilter.GaussianBlur(22)).point(lambda v:int(v*0.33))
speck=Image.effect_noise((W,H),120).point(lambda v:255 if v>235 else 0)
speck=ImageChops.multiply(speck,ink.filter(ImageFilter.GaussianBlur(40)).point(lambda v:255 if v>20 else 0))
a=ImageChops.lighter(ImageChops.lighter(ink,haze),speck.point(lambda v:int(v*0.5)))
# thin drips running down from a few letter bottoms
d=ImageDraw.Draw(a); px=ink.load()
for xx in range(150,W-100,9):
    col=[y for y in range(150,H-80) if px[xx,y]>200]
    if col and R.random()<0.022:
        y0=max(col); L=R.uniform(40,170); w=R.uniform(7,11)
        for k in range(int(L)):
            ww=w*(1-0.4*k/L); d.ellipse((xx-ww/2,y0-6+k-ww/2,xx+ww/2,y0-6+k+ww/2),fill=255)
        d.ellipse((xx-w*0.7,y0-6+L-w*0.5,xx+w*0.7,y0-6+L+w*0.9),fill=255)
out=Image.new("RGBA",(W,H),(14,13,15,0)); out.putalpha(a)
out.save(sys.argv[1] if len(sys.argv)>1 else "tag.png"); print(out.size)
