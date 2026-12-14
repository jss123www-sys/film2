# compare_sheet.py DIR FRAMES_JSON A B OUT: rows = frames, columns = normal | saving, each labelled with its render time.
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
d,frames,a,b,out=sys.argv[1],json.loads(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5]
os.makedirs(os.path.dirname(out),exist_ok=True)
def f(sz):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    try: return ImageFont.truetype(p,sz,layout_engine=ImageFont.Layout.RAQM)
    except Exception: return ImageFont.truetype(p,sz)
W,H=540,960; rows=[]
tot={"a":0,"b":0}
for fr in frames:
    row=Image.new("RGB",(W*2+30,H+70),(24,24,26)); dr=ImageDraw.Draw(row)
    for i,v in enumerate("ab"):
        p=os.path.join(d,f"{fr}_{v}.png"); t=open(os.path.join(d,f"{fr}_{v}.txt")).read().strip() if os.path.exists(os.path.join(d,f"{fr}_{v}.txt")) else "?"
        if os.path.exists(p): row.paste(Image.open(p).convert("RGB").resize((W,H)),(i*(W+30),70))
        try: tot[v]+=int(t)
        except Exception: pass
        lab=("רגילה" if v=="a" else "חסכונית")+f"  {t} שנ'  (פריים {fr})"
        dr.text((i*(W+30)+12,16),lab,font=f(34),fill=(255,255,255) if v=="a" else (255,207,51))
    rows.append(row)
sheet=Image.new("RGB",(rows[0].width,sum(r.height for r in rows)+90),(24,24,26)); y=90
dr=ImageDraw.Draw(sheet)
sv=100-round(100*tot["b"]/max(1,tot["a"]))
dr.text((14,22),f"רגילה {a}  |  חסכונית {b}  |  חיסכון {sv}%",font=f(36),fill=(255,255,255))
for r in rows: sheet.paste(r,(0,y)); y+=r.height
sheet.save(out,quality=90); print("saved",out,tot)
