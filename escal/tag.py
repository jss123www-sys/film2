# makes the spray-paint tag "the.dan.studio" as a transparent PNG (overspray, black outline, two-tone fill, highlight, drips)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math, sys
W,H=2400,900; R=random.Random(4)
F=ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf",330)
txt="the.dan.studio"
def layer(fill,stroke,sw,off=(0,0)):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((110+off[0],220+off[1]),txt,font=F,fill=fill,stroke_width=sw,stroke_fill=stroke); return im
mask=layer((255,255,255,255),(255,255,255,255),34).split()[3]
over=Image.new("RGBA",(W,H),(255,60,150,0)); over.putalpha(mask.filter(ImageFilter.GaussianBlur(28)).point(lambda v:int(v*0.55)))   # pink overspray halo
out=Image.alpha_composite(Image.new("RGBA",(W,H),(0,0,0,0)),over)
out=Image.alpha_composite(out,layer((0,0,0,0),(18,16,20,255),26))                     # thick black outline
# fill: yellow top -> orange bottom, with sprayed speckle
grad=Image.new("RGBA",(W,H)); gd=ImageDraw.Draw(grad)
for y in range(H): t=max(0,min(1,(y-230)/330)); gd.line([(0,y),(W,y)],fill=(255,int(225-120*t),int(40-30*t),255))
fm=layer((255,255,255,255),None,0).split()[3]
sp=Image.effect_noise((W,H),60).point(lambda v:255 if v>70 else 180); fm=Image.composite(fm,Image.new("L",(W,H),0),sp)
grad.putalpha(fm); out=Image.alpha_composite(out,grad)
# white highlight streaks on the upper edge of each letter
hl=layer((255,255,255,255),None,0,(-6,-9)).split()[3]; base=layer((255,255,255,255),None,0).split()[3]
from PIL import ImageChops
edge=ImageChops.subtract(base,hl).filter(ImageFilter.GaussianBlur(1.5))
hi=Image.new("RGBA",(W,H),(255,255,240,0)); hi.putalpha(edge.point(lambda v:int(v*0.8))); out=Image.alpha_composite(out,hi)
# drips: from the bottom edge of some letters
d=ImageDraw.Draw(out); ys=[]
px=mask.load()
for x in range(150,W-150,7):
    col=[y for y in range(200,H-40) if px[x,y]>200]
    if col and R.random()<0.035:
        y0=max(col); L=R.uniform(25,110); w=R.uniform(11,17)
        for k in range(int(L)):                                    # tapering run of the black outline paint
            ww=w*(1-0.45*k/L); d.ellipse((x-ww/2,y0-10+k-ww/2,x+ww/2,y0-10+k+ww/2),fill=(18,16,20,255))
        d.ellipse((x-w*0.62,y0-10+L-w*0.5,x+w*0.62,y0-10+L+w*0.75),fill=(18,16,20,255))
out=out.rotate(10,resample=Image.BICUBIC,expand=False)
out.save(sys.argv[1] if len(sys.argv)>1 else "tag.png"); print(out.size)
