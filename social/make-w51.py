from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, subprocess, math
IMG='/home/user/dripburger-web/img/'; OUT='/home/user/dripburger-web/social/2026-w51/'
GOLD=(242,193,78); W,H=1080,1920
B=lambda s: ImageFont.truetype('/tmp/fonts/Bebas.ttf', s)
def M(s,w=600):
    f=ImageFont.truetype('/tmp/fonts/Manrope.ttf', s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
logo=Image.open(IMG+'logo.png').convert('RGBA')
def ctext(d,y,t,f,fill=(255,255,255)):
    w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=fill)
def shadowtext(base,y,t,f,fill):
    lay=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    w=d.textlength(t,font=f); d.text(((base.width-w)/2,y),t,font=f,fill=(0,0,0,200))
    lay=lay.filter(ImageFilter.GaussianBlur(10)); base.alpha_composite(lay)
    d=ImageDraw.Draw(base); d.text(((base.width-w)/2,y),t,font=f,fill=fill)
# --- reel ---
shots=[('a-og-close.jpg',['TAKO DOBRO,'],GOLD),('a-spicy-close.jpg',['DA SE'],(255,255,255)),('a-crispy-close.jpg',['POCEDI.'],GOLD),
       ('a-og-close2.jpg',['SLOVENSKA GOVEDINA','VSE OMAKE DOMA'],(255,255,255)),('a-logo-bun2.jpg',['CHEFOVSKA NATANČNOST','NA ULICI'],(255,255,255))]
fps=30; per=2.2; n=int(per*fps)
fr=0; os.makedirs('/tmp/drip/frames',exist_ok=True)
for name,lines,col in shots:
    src=Image.open(IMG+name).convert('RGB')
    for i in range(n):
        t=i/n; z=1.0+0.12*t
        h=int(H*z); w=int(src.width*h/src.height)
        im=src.resize((w,h),Image.LANCZOS)
        x=(w-W)//2; y=(h-H)//2
        fr_im=im.crop((x,y,x+W,y+H)).convert('RGBA')
        # bottom gradient
        g=Image.new('L',(1,H)); 
        for yy in range(H): g.putpixel((0,yy), int(max(0,(yy-H*0.45)/(H*0.55))*200))
        dark=Image.new('RGBA',(W,H),(0,0,0,255)); dark.putalpha(g.resize((W,H)))
        fr_im.alpha_composite(dark)
        a=min(1,i/8)
        f=B(170 if len(lines)==1 else 110)
        yy=1350 if len(lines)==1 else 1300
        for L in lines:
            shadowtext(fr_im,yy,L,f,col+(int(255*a),)); yy+= (180 if len(lines)==1 else 120)
        lg=logo.resize((300,int(300*logo.height/logo.width))); fr_im.alpha_composite(lg,((W-300)//2,90))
        fr_im.convert('RGB').save(f'/tmp/drip/frames/{fr:04d}.jpg',quality=90); fr+=1
# end card 2.5s
for i in range(int(2.5*fps)):
    c=Image.new('RGBA',(W,H),(0,0,0,255)); d=ImageDraw.Draw(c)
    lg=logo.resize((760,int(760*logo.height/logo.width))); c.alpha_composite(lg,((W-760)//2,560))
    d.rectangle(((W-200)//2,900,(W+200)//2,904),fill=GOLD)
    ctext(d,960,'FERRARSKA ULICA 3, KOPER',B(90))
    ctext(d,1075,'TOR–ČET 11–21  ·  PET 11–22  ·  SOB 12–22',M(40,700),(200,200,200))
    ctext(d,1180,'DRIPBURGER.SI',B(80),GOLD)
    c.convert('RGB').save(f'/tmp/drip/frames/{fr:04d}.jpg',quality=90); fr+=1
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(fps),'-i','/tmp/drip/frames/%04d.jpg','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest',
 '-c:v','libx264','-pix_fmt','yuv420p','-profile:v','high','-crf','20','-c:a','aac','-movflags','+faststart',OUT+'reel-pocedi.mp4'],check=True)
# --- wolt graphic 1080x1350 ---
c=Image.new('RGBA',(1080,1350),(0,0,0,255))
p=Image.open(IMG+'h-og.jpg').convert('RGBA'); p=p.resize((1080*1.0.__int__() if False else 1080, int(1080*p.height/p.width)))
c.alpha_composite(p,(0,60)); d=ImageDraw.Draw(c)
def ct(d,y,t,f,fill,W2=1080):
    w=d.textlength(t,font=f); d.text(((W2-w)/2,y),t,font=f,fill=fill)
ct(d,780,'9,6',B(300),GOLD)
ct(d,1075,'OCENA NA WOLTU',B(90),(255,255,255))
ct(d,1185,'Hvala, ker jeste pri nas. Pridi na Ferrarsko 3.',M(36,600),(200,200,200))
c.convert('RGB').save(OUT+'wolt-96.jpg',quality=92)
# --- chef 1080x1350 ---
p=Image.open(IMG+'o-chef.jpg').convert('RGBA'); s=1350/p.height; p=p.resize((int(p.width*s)+1,1350)); x=(p.width-1080)//2
c=p.crop((x,0,x+1080,1350)); 
g=Image.new('L',(1,1350))
for yy in range(1350): g.putpixel((0,yy),int(max(0,(yy-700)/650)*230))
dk=Image.new('RGBA',(1080,1350),(0,0,0,255)); dk.putalpha(g.resize((1080,1350))); c.alpha_composite(dk)
d=ImageDraw.Draw(c)
ct(d,1060,'CHEF JAKA MANKOČ',B(110),GOLD)
ct(d,1180,'MasterChef Slovenija 2018  ·  Michelin kuhinje  ·  Koper',M(34,600),(235,235,235))
c.convert('RGB').save(OUT+'chef.jpg',quality=92)
