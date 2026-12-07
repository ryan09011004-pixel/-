import subprocess,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,DUR=1080,1920,30,31
FP="/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"; F=lambda s:ImageFont.truetype(FP,s)
BG=(14,16,28); PANEL=(26,30,50); LINE=(60,68,100); TXT=(230,235,250); DIM=(120,130,160); ACC=(255,215,0); RED=(255,70,90)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def cap(d,text,y=1330,size=62):
    ls=text.split("\n")
    for i,l in enumerate(ls):
        d.text((W//2,y+i*(size+14)),l,font=F(size),fill="white",anchor="mm",stroke_width=8,stroke_fill="black")
def badge(d,n,y=1180):
    d.ellipse((W//2-46,y-46,W//2+46,y+46),fill=ACC); d.text((W//2,y),str(n),font=F(60),fill="black",anchor="mm",stroke_width=2,stroke_fill="black")
def window(d,title):
    d.rounded_rectangle((60,330,1020,1110),36,fill=PANEL,outline=LINE,width=3)
    for i,c in enumerate([(255,95,86),(255,189,46),(39,201,63)]): d.ellipse((92+i*40,360,116+i*40,384),fill=c)
    d.rounded_rectangle((250,352,980,396),22,fill=(40,46,74)); d.text((280,374),title,font=F(28),fill=DIM,anchor="lm")
def cursor(d,x,y): d.polygon([(x,y),(x,y+46),(x+13,y+36),(x+24,y+58),(x+34,y+53),(x+23,y+32),(x+40,y+32)],fill="white",outline="black")
def cards(d,y0,hl=-1,n=3):
    for i in range(n):
        y=y0+i*130; d.rounded_rectangle((100,y,980,y+110),18,fill=(36,42,68),outline=ACC if i==hl else None,width=3)
        d.rounded_rectangle((116,y+12,300,y+98),12,fill=(70,80,120)); d.rounded_rectangle((322,y+24,760,y+44),8,fill=(90,100,140)); d.rounded_rectangle((322,y+62,600,y+80),8,fill=(60,68,100))
def scene(t):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    if t<4:
        k=ease(t/0.5); 
        d.text((W//2,560-30*(1-k)),"남의 영상,",font=F(120),fill="white",anchor="mm",stroke_width=8,stroke_fill="black")
        d.text((W//2,720),"써도 되는 영상이",font=F(120),fill=ACC,anchor="mm",stroke_width=8,stroke_fill="black")
        d.text((W//2,880),"유튜브에 따로 있음",font=F(120),fill="white",anchor="mm",stroke_width=8,stroke_fill="black")
        d.text((W//2,1180),"30초 요약 ↓",font=F(56),fill=DIM,anchor="mm")
    elif t<9:
        s=t-4; window(d,"youtube 검색"); txt="브이로그"; n=min(len(txt),int(s*2.2))
        d.rounded_rectangle((100,430,980,500),35,fill=(18,20,34),outline=LINE,width=2); d.text((140,465),txt[:n]+("|" if int(t*3)%2==0 and n<len(txt) else ""),font=F(40),fill=TXT,anchor="lm")
        if s>2.2: cards(d,540)
        cap(d,"유튜브에서 키워드 검색",1330); badge(d,1,1210); 
    elif t<15:
        s=t-9; window(d,"검색 결과 → 필터")
        d.rounded_rectangle((100,430,260,490),28,fill=(40,46,74),outline=LINE,width=2); d.text((180,460),"필터",font=F(34),fill=TXT,anchor="mm")
        cards(d,720,n=2)
        if s>0.8:
            d.rounded_rectangle((100,510,560,700+60),20,fill=(18,20,34),outline=LINE,width=3)
            d.text((130,540),"기능별",font=F(28),fill=DIM,anchor="lm")
            for i,it in enumerate(["라이브","4K","자막","Creative Commons"]):
                y=590+i*42 if False else 580+i*45
                hl=(it=="Creative Commons" and s>2.5)
                if hl: d.rounded_rectangle((112,y-22,548,y+22),12,fill=(60,50,0),outline=ACC,width=2)
                d.text((130,y),("✓ " if hl else "")+it,font=F(30),fill=ACC if hl else TXT,anchor="lm")
        cursor(d,300+int(60*min(1,s/2.5)) if s>0.8 else 180, 470+int(190*ease((s-0.8)/1.7)) if s>0.8 else 480)
        cap(d,"필터 → 기능별 →\nCreative Commons",1310); badge(d,2,1170)
    elif t<20:
        s=t-15; window(d,"영상 페이지")
        d.rounded_rectangle((100,430,980,720),20,fill=(40,46,74)); d.polygon([(500,520),(500,630),(590,575)],fill=(200,205,225))
        d.rounded_rectangle((100,750,980,800),12,fill=(60,68,100))
        d.text((100,860),"설명란 ▼ 더보기",font=F(32),fill=DIM,anchor="lm")
        bx=ease((s-0.8)/0.6)
        if s>0.8:
            d.rounded_rectangle((100,910,980,1010),16,fill=(50,44,0),outline=ACC,width=int(2+4*bx))
            d.text((130,960),"라이선스: Creative Commons 저작자 표시",font=F(34),fill=ACC,anchor="lm")
        cap(d,"설명란에서 '저작자 표시'\n라이선스인지 확인",1310); badge(d,3,1170)
    elif t<25:
        s=t-20; window(d,"편집 화면")
        d.rounded_rectangle((300,430,780,1060),24,fill=(40,46,74))
        d.rounded_rectangle((330,470,750,900),16,fill=(70,80,120))
        d.text((540,685),"영상",font=F(60),fill=(150,160,200),anchor="mm")
        d.rounded_rectangle((330,930,750,1020),14,fill=(0,0,0)); ch="출처: 채널명 (CC BY)"; n=min(len(ch),int(s*5))
        d.text((540,975),ch[:n],font=F(36),fill="white",anchor="mm")
        cap(d,"올릴 땐 출처(채널명)\n꼭 표기하기",1310); badge(d,4,1170)
    else:
        s=t-25; window(d,"주의")
        k=ease(s/0.5)
        d.ellipse((W//2-80,470,W//2+80,630),fill=RED); d.text((W//2,550),"!",font=F(130),fill="white",anchor="mm")
        d.text((W//2,730),"영상 속 음악·방송 클립은",font=F(54),fill=TXT,anchor="mm"); d.text((W//2,810),"별도 저작권일 수 있음",font=F(54),fill=RED,anchor="mm")
        d.text((W//2,950),"재사용 허용 ≠ 모든 요소 허용",font=F(40),fill=DIM,anchor="mm")
        cap(d,"5. 음악·클립은 따로 확인\n저장해 두고 써먹기",1310); 
    if t>=4:
        d.text((W//2,150),"유튜브에서",font=F(84),fill="white",anchor="mm",stroke_width=6,stroke_fill="black")
        d.text((W//2,250),"재사용 허용 영상 찾는 법",font=F(84),fill=ACC,anchor="mm",stroke_width=6,stroke_fill="black")
    a=min(1,t/0.3,(DUR-t)/0.4)
    if a<1: im=Image.blend(Image.new("RGB",(W,H),(0,0,0)),im,max(0,a))
    return im
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","video.mp4"],stdin=subprocess.PIPE)
for i in range(DUR*FPS): p.stdin.write(scene(i/FPS).tobytes())
p.stdin.close(); p.wait()
