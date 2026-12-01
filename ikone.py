from PIL import Image, ImageDraw, ImageFont
import sys
out=sys.argv[1]; T=sys.argv[2] if len(sys.argv)>2 else "F"
def make(size,maskable=False):
    im=Image.new("RGB",(size,size),"#0B0B14")
    g=Image.new("RGB",(size,size)); gd=ImageDraw.Draw(g)
    for i in range(size):
        t=i/size; gd.line([(i,0),(i,size)],fill=(int(108+(255-108)*t),int(75+(79-75)*t),int(255+(180-255)*t)))
    m=Image.new("L",(size,size),0); md=ImageDraw.Draw(m)
    pad=size*(0.2 if maskable else 0.1); md.rounded_rectangle([pad,pad,size-pad,size-pad],radius=size*0.18,fill=255)
    im.paste(g,(0,0),m); d=ImageDraw.Draw(im)
    f=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",int(size*(0.36 if maskable else 0.46)))
    b=d.textbbox((0,0),T,font=f)
    d.text(((size-(b[2]-b[0]))/2-b[0],(size-(b[3]-b[1]))/2-b[1]),T,font=f,fill="#FFFFFF")
    return im
make(192).save(out+"/icon-192.png"); make(512).save(out+"/icon-512.png"); make(512,True).save(out+"/maskable-512.png"); make(180).save(out+"/apple-180.png")
