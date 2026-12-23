import sys
from PIL import Image
ns=sys.argv[2:]; ims=[Image.open(f"t/s{n}.png").convert("RGB") for n in ns]
c=Image.new("RGB",(sum(i.width for i in ims),max(i.height for i in ims))); x=0
for i in ims: c.paste(i,(x,0)); x+=i.width
c.save(sys.argv[1],quality=88)
