import subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,DUR=1080,1920,30,26
FP="/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
F=lambda s:ImageFont.truetype(FP,s)
# (time, who, text)   who: B=boss(left) M=me(right)
MSG=[(1.0,"B","잠깐 시간 돼요?"),
     (3.0,"M","네! 무슨 일이세요?"),
     (5.0,"B","별건 아닌데 내일 오전까지 가능할까요?"),
     (7.8,"M","네? 뭐를요...?"),
     (9.8,"B","아 그거 있잖아요 그거 ㅎㅎ"),
     (12.3,"M","그게 뭔지 잘 모르겠는데요..."),
     (14.8,"B","아시잖아요~ 알아서 잘^^"),
     (19.6,"M","알겠습니다 ^^")]
TYPING=(17.0,19.6)
INNER=[(0,"월요일 오후 5시 55분","퇴근 5분 전"),(2.9,"겉으로는","\"네! 무슨 일이세요?\""),(7.7,"속마음","뭘 달라는 거지…?"),
       (12.2,"속마음","'그거'가 뭔데요…"),(14.7,"속마음","알아서 = 정답 없음"),(19.5,"겉으로는","\"알겠습니다 ^^\""),(21.8,"속마음","…뭘?")]
SFX=[(m[0],"recv" if m[1]=="B" else "send") for m in MSG]
BG=(180,205,225); YEL=(254,229,0); WH=(255,255,255)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def bubble_lines(text,font,maxw):
    lines,cur=[],""
    for w in text.split(" "):
        t=(cur+" "+w).strip()
        if font.getlength(t)>maxw and cur: lines.append(cur);cur=w
        else: cur=t
    return lines+[cur]
fm=F(52)
# precompute layout
lay=[];y=0
for t,w,s in MSG:
    ls=bubble_lines(s,fm,600); bw=int(max(fm.getlength(l) for l in ls))+70; bh=len(ls)*66+44
    lay.append((t,w,ls,bw,bh,y)); y+=bh+34
PW,PH=960,880
def panel(t):
    im=Image.new("RGB",(PW,PH),BG); d=ImageDraw.Draw(im)
    vis=[l for l in lay if t>=l[0]]
    typing = TYPING[0]<=t<TYPING[1]
    bottom=(vis[-1][5]+vis[-1][4]) if vis else 0
    if typing: bottom=lay[-1][5]+lay[-1][4]
    target=max(0,bottom-(PH-60))
    # smooth scroll
    off=target
    for (ti,w,ls,bw,bh,y0) in vis:
        k=ease((t-ti)/0.25); yy=y0-off+40+(1-k)*30
        if w=="B": x0=30; col=WH
        else: x0=PW-30-bw; col=YEL
        if k<1: col=tuple(int(BG[i]+(col[i]-BG[i])*k) for i in range(3))
        d.rounded_rectangle((x0,yy,x0+bw,yy+bh),34,fill=col)
        for n,l in enumerate(ls): d.text((x0+35,yy+22+n*66),l,font=fm,fill=(30,30,30))
        if w=="B": d.text((x0+4,yy-34),"팀장님",font=F(30),fill=(70,80,100)) if False else None
    if typing:
        yy=lay[-1][5]-off+40; d.rounded_rectangle((PW-30-190,yy,PW-30,yy+90),34,fill=YEL)
        for j in range(3):
            a=0.5+0.5*((int(t*3)+j)%3==0); r=12+4*a
            cx=PW-30-190+55+j*40; d.ellipse([cx-r,yy+45-r,cx+r,yy+45+r],fill=(120,100,0))
    return im
def frame(i):
    t=i/FPS
    p=panel(t)
    img=Image.new("RGB",(W,H),(255,255,255)); d=ImageDraw.Draw(img)
    # blurred background from panel
    bgp=p.resize((int(PW*2.2),int(PH*2.2))).filter(ImageFilter.GaussianBlur(28))
    bg=Image.new("RGB",(W,H),(40,50,70)); bg.paste(bgp,(W//2-bgp.width//2,H//2-bgp.height//2-60))
    dark=Image.new("RGB",(W,H),(0,0,0)); bg=Image.blend(bg,dark,0.35)
    img=bg; d=ImageDraw.Draw(img)
    # white title band
    d.rectangle((0,0,W,330),fill=WH)
    d.text((W//2,125),"퇴근 5분 전",font=F(92),fill=(20,20,20),anchor="mm",stroke_width=3,stroke_fill=(20,20,20))
    d.text((W//2,240),"팀장님의 카톡",font=F(92),fill=(20,110,230),anchor="mm",stroke_width=3,stroke_fill=(20,110,230))
    # chat panel
    img.paste(p,(60,400))
    d.rectangle((60,400,1020,1280),outline=(255,255,255),width=0)
    # bottom card
    d.rectangle((0,1380,W,H),fill=WH)
    lab,a,b=INNER[0][1],INNER[0][1],INNER[0][2]
    cur=[x for x in INNER if t>=x[0]][-1]
    tag,txt=cur[1],cur[2]
    inner=tag=="속마음"
    col=(220,40,70) if inner else (20,110,230)
    k=ease((t-cur[0])/0.2)
    d.rounded_rectangle((90,1480,990,1560),40,fill=col)
    d.text((W//2,1520),tag,font=F(46),fill=WH,anchor="mm")
    d.text((W//2,int(1680+20*(1-k))),txt,font=F(78 if len(txt)<14 else 66),fill=(20,20,20),anchor="mm",stroke_width=2,stroke_fill=(20,20,20))
    if t>=22.5:
        d.text((W//2,1850),"'알아서 잘'은 세상에서 제일 무서운 말",font=F(44),fill=(90,90,100),anchor="mm")
    a=min(1,t/0.3,(DUR-t)/0.4)
    if a<1: img=Image.blend(Image.new("RGB",(W,H),(0,0,0)),img,max(0,a))
    return img
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","video.mp4"],stdin=subprocess.PIPE)
for i in range(DUR*FPS): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
import json; json.dump(SFX,open("sfx.json","w"))
