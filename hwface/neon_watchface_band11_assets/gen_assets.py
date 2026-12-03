from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
W,H=286,482; S=3
CX,CY=143,215; R=132
NEON=(70,215,255); NEON_D=(30,110,140); WHITE=(225,250,255)
CJK="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SERIF="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
def new(): return Image.new("RGBA",(W*S,H*S),(0,0,0,0))
def glow(layer,r=6,strength=1.0):
    b=layer.filter(ImageFilter.GaussianBlur(r*S/2))
    out=Image.new("RGBA",layer.size,(0,0,0,0))
    for _ in range(2): out=Image.alpha_composite(out,b)
    return Image.alpha_composite(out,layer)
def fin(img): return img.resize((W,H),Image.LANCZOS)
def P(x,y): return (x*S,y*S)
def pol(r,a): # a in degrees clockwise from 12
    t=math.radians(a); return CX+r*math.sin(t), CY-r*math.cos(t)

def dial(aod=False):
    col=NEON_D if aod else NEON
    L=new(); d=ImageDraw.Draw(L)
    # outer ring
    d.ellipse([P(CX-R,CY-R),P(CX+R,CY+R)],outline=col,width=(2 if aod else 7)*S)
    if not aod:
        d.ellipse([P(CX-R+11,CY-R+11),P(CX+R-11,CY+R-11)],outline=(*col,150),width=1*S)
        d.ellipse([P(CX-82,CY-82),P(CX+82,CY+82)],outline=(*NEON_D,200),width=1*S)
    # minute ticks
    for i in range(60):
        a=i*6
        if i%5==0: continue
        p1=pol(R-14,a); p2=pol(R-19,a)
        d.line([P(*p1),P(*p2)],fill=(*col,170),width=1*S)
    # numerals
    f=ImageFont.truetype(SERIF,19*S)
    rom=["XII","I","II","III","IIII","V","VI","VII","VIII","IX","X","XI"]
    rom=["XII","I","II","III","IV","V","VI","VII","VIII","IX","X","XI"]
    for i,t in enumerate(rom):
        x,y=pol(R-34,i*30)
        d.text(P(x,y),t,font=f,fill=(*col,255),anchor="mm")
    out=L if aod else glow(L,5)
    bg=Image.new("RGBA",L.size,(2,6,10,255) if not aod else (0,0,0,255))
    return fin(Image.alpha_composite(bg,out))

def hand(kind):
    L=new(); d=ImageDraw.Draw(L)
    if kind=="hour":
        d.rounded_rectangle([P(CX-3.5,CY-70),P(CX+3.5,CY+16)],radius=3*S,fill=NEON)
    if kind=="minute":
        d.rounded_rectangle([P(CX-3,CY-110),P(CX+3,CY+18)],radius=3*S,fill=NEON)
    if kind=="second":
        d.line([P(CX,CY+36),P(CX,CY-122)],fill=WHITE,width=int(1.6*S))
        d.ellipse([P(CX-6,CY-6),P(CX+6,CY+6)],fill=WHITE)
    if kind=="cap":
        d.ellipse([P(CX-9,CY-9),P(CX+9,CY+9)],fill=(2,6,10,255),outline=NEON,width=3*S)
    return fin(glow(L,4))
dial().convert("RGB").save("dial_bg.png")
dial(True).convert("RGB").save("dial_aod.png")
for k in ["hour","minute","second","cap"]: hand(k).save(f"hand_{k}.png")
# AOD hands (dim, outline)
for k in ["hour","minute"]:
    L=new(); d=ImageDraw.Draw(L)
    top={"hour":70,"minute":110}[k]; w={"hour":3.5,"minute":3}[k]
    d.rounded_rectangle([P(CX-w,CY-top),P(CX+w,CY+16)],radius=3*S,outline=NEON_D,width=2*S)
    d.ellipse([P(CX-6,CY-6),P(CX+6,CY+6)],outline=NEON_D,width=2*S)
    fin(L).save(f"aod_hand_{k}.png")

# preview
def hands_at(h,m,s):
    base=dial().convert("RGBA")
    def rot(img,a): return img.rotate(-a,center=(CX,CY),resample=Image.BICUBIC)
    base=Image.alpha_composite(base,rot(hand("hour"),(h%12)*30+m*0.5))
    base=Image.alpha_composite(base,rot(hand("minute"),m*6+s*0.1))
    base=Image.alpha_composite(base,rot(hand("second"),s*6))
    return Image.alpha_composite(base,hand("cap"))
def date_text(txt,lang):
    f=ImageFont.truetype(CJK,40 if lang!="en" else 40,index={"en":0,"ja":0,"ko":2}[lang]) if False else None
def render_date(img,txt,idx):
    L=Image.new("RGBA",(W*S,H*S),(0,0,0,0)); d=ImageDraw.Draw(L)
    f=ImageFont.truetype(CJK,34*S,index=idx)
    d.text(P(CX,408),txt,font=f,fill=NEON,anchor="mm")
    return Image.alpha_composite(img,fin(glow(L,3)) if False else fin(glow(L,3)))
imgs=[]
for txt,idx in [("DEC 3",0),("12月3日",0),("12월 3일",1)]:
    im=hands_at(10,10,32)
    imgs.append(render_date(im,txt,idx).convert("RGB"))
sheet=Image.new("RGB",(W*3+40,H),(20,20,24))
for i,im in enumerate(imgs): sheet.paste(im,(i*(W+20),0))
sheet.save("preview_en_ja_ko.png"); imgs[0].save("preview.png")
