import math,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,DUR=1080,1920,30,30
FP="/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
F=lambda s:ImageFont.truetype(FP,s)
f_title,f_big,f_card,f_small,f_num=F(78),F(300),F(66),F(44),F(210)
CY=(120,225,255); WHITE=(255,255,255)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def phase(t):
    # returns label, sub, radius(0..1), count, progress
    if t<3:   return "눈 감고 따라 해 보세요","편하게 앉거나 누워서",0.30,None,t/3
    if t<7:   p=(t-3)/4;  return "코로 들이마시기","4초",0.30+0.70*ease(p),4-int(t-3),p
    if t<14:  p=(t-7)/7;  return "숨 참기","7초",1.0,7-int(t-7),p
    if t<22:  p=(t-14)/8; return "입으로 천천히 내쉬기","8초",1.0-0.70*ease(p),8-int(t-14),p
    if t<28:  return "이걸 3~4번 반복하면 끝","보통 1~2분이면 충분해요",0.30,None,(t-22)/6
    return "저장해 두고 오늘 밤 해보기","끝까지 봐줘서 고마워요",0.30,None,1
def rrect(d,box,r,fill,outline=None,w=0): d.rounded_rectangle(box,r,fill=fill,outline=outline,width=w)
def text_c(d,x,y,s,font,fill,stroke=0,sf=None):
    d.text((x,y),s,font=font,fill=fill,anchor="mm",stroke_width=stroke,stroke_fill=sf or fill)
def frame(i):
    t=i/FPS; label,sub,r,cnt,prog=phase(t)
    # blurred background
    sm=Image.new("RGB",(W//6,H//6),(10,14,34)); d=ImageDraw.Draw(sm)
    for y in range(H//6):
        k=y/(H//6); d.line([(0,y),(W,y)],fill=(int(10+14*k),int(14+10*k),int(34+40*k)))
    rr=int((260+160*r)/6); cx,cy=W//12,int(920/6)
    for j in range(8,0,-1):
        a=j/8; d.ellipse([cx-rr*(1+a*.9),cy-rr*(1+a*.9),cx+rr*(1+a*.9),cy+rr*(1+a*.9)],fill=(int(10+60*(1-a)),int(40+110*(1-a)),int(80+150*(1-a))))
    from PIL import ImageFilter
    bg=sm.filter(ImageFilter.GaussianBlur(6)).resize((W,H),Image.BICUBIC)
    img=bg; d=ImageDraw.Draw(img)
    # title
    k=ease(t/0.6)
    ty=int(250-30*(1-k))
    text_c(d,W//2,ty-60,"자기 전 1분",f_title,WHITE,2)
    text_c(d,W//2,ty+50,"잠 빨리 드는 4-7-8 호흡법",f_title,CY,2)
    # middle panel
    px0,py0,px1,py1=60,480,1020,1340
    rrect(d,(px0,py0,px1,py1),48,(14,22,48),(60,90,150),3)
    cx,cy=W//2,(py0+py1)//2
    R=int(130+250*r)
    for g in range(6,0,-1):
        gr=R+g*18; c=(int(20+10*(6-g)),int(60+20*(6-g)),int(110+25*(6-g)))
        d.ellipse([cx-gr,cy-gr,cx+gr,cy+gr],outline=c,width=3)
    d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=(40,130,200),outline=CY,width=8)
    if cnt is not None: text_c(d,cx,cy-6,str(cnt),f_big,WHITE,4)
    else: text_c(d,cx,cy,"4·7·8" if t<3 else ("✓" if False else "4-7-8"),f_card,WHITE,2)
    # bottom card
    cy0,cy1=1440,1760
    rrect(d,(60,cy0,1020,cy1),44,(255,255,255))
    text_c(d,W//2,cy0+105,label,F(70),(20,24,40),2)
    text_c(d,W//2,cy0+190,sub,f_small,(90,100,125))
    rrect(d,(140,cy0+250,940,cy0+270),10,(225,230,240))
    rrect(d,(140,cy0+250,140+int(800*prog),cy0+270),10,(40,130,200))
    # fade in/out
    a=min(1,t/0.4,(DUR-t)/0.5)
    if a<1: img=Image.blend(Image.new("RGB",(W,H),(0,0,0)),img,max(0,a))
    return img
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","video.mp4"],stdin=subprocess.PIPE)
for i in range(DUR*FPS): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
