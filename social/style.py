from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import random, math
IMG='/home/user/dripburger-web/img/'; GOLD=(245,184,0)
A=lambda s: ImageFont.truetype('/tmp/fonts/Anton.ttf', s)
def M(s,w=800):
    f=ImageFont.truetype('/tmp/fonts/Manrope.ttf', s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
logo=Image.open(IMG+'logo.png').convert('RGBA')
def splatter(W,H,seed,n=260,region=None):
    random.seed(seed); L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
    for _ in range(n):
        if region: x=random.uniform(*region[0]); y=random.uniform(*region[1])
        else: x=random.uniform(0,W); y=random.uniform(0,H)
        r=random.choice([1,1,2,2,3,4,6,9]) 
        d.ellipse((x-r,y-r,x+r,y+r),fill=random.randint(120,255))
    # a few bigger blobs
    for _ in range(4):
        x=random.uniform(0,W); y=random.choice([random.uniform(0,H*0.18),random.uniform(H*0.82,H)])
        for k in range(6):
            r=random.uniform(3,12); cx=x+random.gauss(0,25); cy=y+random.gauss(0,18); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=255)
    return L.filter(ImageFilter.GaussianBlur(0.8))
def grunge(W,H,seed):
    random.seed(seed+7); L=Image.new('L',(W//4,H//4),0); d=ImageDraw.Draw(L)
    for _ in range(4000):
        x=random.uniform(0,W/4);y=random.uniform(0,H/4); d.point((x,y),fill=random.randint(0,40))
    return L.resize((W,H)).filter(ImageFilter.GaussianBlur(2))
def brush(W,h,seed,color=GOLD):
    random.seed(seed); im=Image.new('RGBA',(W,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    top=[(x, random.uniform(0,h*0.18)) for x in range(0,W+20,20)]
    bot=[(x, h-random.uniform(0,h*0.18)) for x in range(W,-20,-20)]
    d.polygon(top+bot,fill=color)
    for _ in range(40):  # dry brush streaks at ends
        y=random.uniform(h*0.1,h*0.9); side=random.choice([0,1]); x0=0 if side==0 else W
        d.line((x0,y,x0+(1 if side==0 else -1)*random.uniform(8,45),y),fill=(0,0,0,0),width=random.randint(2,6))
    return im
def burger(name,W,H,box,fade=0.62):
    src=Image.open(IMG+name).convert('RGB'); bw,bh=box[2]-box[0],box[3]-box[1]
    s=max(bw/src.width,bh/src.height); im=src.resize((int(src.width*s),int(src.height*s)),Image.LANCZOS)
    x=(im.width-bw)//2; y=(im.height-bh)//2; im=im.crop((x,y,x+bw,y+bh))
    m=Image.new('L',(bw,bh),0); md=ImageDraw.Draw(m)
    md.ellipse((bw*(1-fade*1.4)/2,bh*(1-fade*1.4)/2,bw-bw*(1-fade*1.4)/2,bh-bh*(1-fade*1.4)/2),fill=255)
    m=m.filter(ImageFilter.GaussianBlur(min(bw,bh)*0.12))
    out=Image.new('RGBA',(W,H),(0,0,0,0)); im=im.convert('RGBA'); im.putalpha(m); out.alpha_composite(im,(box[0],box[1])); return out
def ctext(d,W,y,t,f,fill,stroke=0):
    w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0))
def base(W,H,seed):
    c=Image.new('RGBA',(W,H),(8,8,8,255))
    g=grunge(W,H,seed); c=Image.composite(Image.new('RGBA',(W,H),(30,30,30,255)),c,g)
    sp=splatter(W,H,seed); gold=Image.new('RGBA',(W,H),GOLD+(255,)); c=Image.composite(gold,c,sp); return c
def stamp(text1,text2,size=230,rot=-14):
    im=Image.new('RGBA',(size,size),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse((6,6,size-6,size-6),fill=GOLD); d.ellipse((18,18,size-18,size-18),outline=(0,0,0),width=4)
    f=A(int(size*0.16)); 
    for i,t in enumerate([text1,text2]):
        w=d.textlength(t,font=f); d.text(((size-w)/2,size*0.28+i*size*0.24),t,font=f,fill=(0,0,0))
    return im.rotate(rot,resample=Image.BICUBIC,expand=True)

# ---- A: poster 1080x1350 ----
W,H=1080,1350; c=base(W,H,1)
c.alpha_composite(burger('h-spicy.jpg',W,H,(0,330,1080,1110)))
lg=logo.resize((330,int(330*logo.height/logo.width))); c.alpha_composite(lg,((W-330)//2,50))
d=ImageDraw.Draw(c)
ctext(d,W,175,'TAKO DOBRO,',A(150),(255,255,255))
b=brush(900,160,3); c.alpha_composite(b,(90,1085)); d=ImageDraw.Draw(c)
ctext(d,W,1100,'DA SE POCEDI!',A(96),(0,0,0))
ctext(d,W,1262,'FERRARSKA 3  ·  KOPER  ·  DRIPBURGER.SI',M(30,800),(255,255,255))
c.convert('RGB').save('/tmp/drip/styleA.jpg',quality=92)

# ---- B: story / reel cover 1080x1920 ----
W,H=1080,1920; c=base(W,H,5)
c.alpha_composite(burger('h-top.jpg',W,H,(-260,580,1340,1380),fade=0.6))
lg=logo.resize((380,int(380*logo.height/logo.width))); c.alpha_composite(lg,((W-380)//2,150))
d=ImageDraw.Draw(c)
ctext(d,W,330,'GET READY',A(190),(255,255,255))
ctext(d,W,1380,'TO DRIP!',A(260),GOLD)
st=stamp('100% SLO','GOVEDINA'); c.alpha_composite(st,(760,500))
b=brush(760,130,9); c.alpha_composite(b,(160,1690)); d=ImageDraw.Draw(c)
ctext(d,W,1707,'FERRARSKA 3 · KOPER',A(62),(0,0,0))
c.convert('RGB').save('/tmp/drip/styleB.jpg',quality=92)

# ---- C: minimal 1080x1350 ----
W,H=1080,1350; c=Image.new('RGBA',(W,H),(0,0,0,255))
c.alpha_composite(burger('a-logo-bun2.jpg',W,H,(0,0,1080,1350),fade=0.9))
sp=splatter(W,H,11,n=90,region=((0,W),(H*0.85,H))); c=Image.composite(Image.new('RGBA',(W,H),GOLD+(255,)),c,sp)
lg=logo.resize((220,int(220*logo.height/logo.width))); c.alpha_composite(lg,((W-220)//2,50))
b=brush(560,110,4); c.alpha_composite(b,((W-560)//2,1190)); d=ImageDraw.Draw(c)
ctext(d,W,1201,'MI NE GLUMIMO.',A(56),(0,0,0))
c.convert('RGB').save('/tmp/drip/styleC.jpg',quality=92)
