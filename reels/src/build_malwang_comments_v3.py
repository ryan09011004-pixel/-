import subprocess,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SRC="/root/.claude/uploads/b2e8154c-ebe9-5518-99ab-e277192c5856/47500da9-short3.mp4"
OUT="/home/user/-/reels/2026-12-07_말왕TV_03.mp4"
FP="/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"; F=lambda s:ImageFont.truetype(FP,s)
C=[(2.0,7.0,"와 어케 gta를 답답하게 하냐ㅋㅋㅋ 재능이다 이것도",538),
   (9.5,14.0,"말왕 나무위키 1739번째 논란 추가",452),
   (14.6,18.4,"여태 이 사람 컨셉인줄 알고 안봤는데 진짜였구나.. 나이에 비해 너무 귀엽고 순수하다 ㅠㅠ",74),
   (19.8,24.0,"와 생방시청자님들 이거 어떻게 봤습니까 편집본으로 봐도 어금니 나가는디",244),
   (24.3,28.1,"매니저가 말왕 쳐다보는 눈빛이 '와, 고양이를 발로차? 저게 사람새끼인가?' 이 눈빛임",115)]
def wrap(t,f,w):
    ls,cur=[],""
    for word in t.split(" "):
        tt=(cur+" "+word).strip()
        if f.getlength(tt)>w and cur: ls.append(cur);cur=word
        else: cur=tt
    return ls+[cur]
def thumb(d,x,y,col,flip=False):
    if not flip:
        d.rectangle((x,y+18,x+10,y+44),outline=col,width=3)
        d.polygon([(x+16,y+18),(x+26,y),(x+32,y+4),(x+28,y+16),(x+46,y+16),(x+46,y+44),(x+16,y+44)],outline=col,width=3)
    else:
        d.rectangle((x,y,x+10,y+26),outline=col,width=3)
        d.polygon([(x+16,y+26),(x+26,y+44),(x+32,y+40),(x+28,y+28),(x+46,y+28),(x+46,y),(x+16,y)],outline=col,width=3)
f=F(44); random.seed(7); cols=[(63,81,181),(0,150,136),(233,30,99),(255,152,0),(121,85,72)]
for i,(a,b,t,l) in enumerate(C):
    ls=wrap(t,f,720); h=130+len(ls)*58+110
    im=Image.new("RGBA",(1000,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,999,h-1),28,fill=(244,245,247,255),outline=(222,224,230,255),width=2)
    d.ellipse((30,28,106,104),fill=cols[i%5])
    nm=Image.new("RGBA",(190,34),(0,0,0,0)); nd=ImageDraw.Draw(nm)
    for k in range(5): nd.rounded_rectangle((k*34,4,k*34+random.randint(18,30),30),6,fill=(120,124,132,255))
    nm=nm.filter(ImageFilter.GaussianBlur(5)); im.paste(nm,(126,30),nm)
    d.text((340,46),"· 1년 전",font=F(28),fill=(110,116,130,255),anchor="lm")
    for n,line in enumerate(ls): d.text((126,92+n*58),line,font=f,fill=(20,20,24,255))
    y=92+len(ls)*58+22
    thumb(d,126,y,(60,64,72)); d.text((190,y+22),f"{l:,}",font=F(32),fill=(60,64,72,255),anchor="lm")
    thumb(d,330,y,(60,64,72),flip=True); d.text((430,y+22),"답글",font=F(32),fill=(60,64,72,255),anchor="lm")
    im.save(f"cards/m{i}.png")
# title like the reference: line1 white text on black box, line2 black text
L1,L2="GTA 처음 해보는 38세 말왕","하자마자 논란 한 줄 추가"
t=Image.new("RGBA",(1080,300),(0,0,0,0)); d=ImageDraw.Draw(t)
f1,f2=F(78),F(78); w1=int(f1.getlength(L1)); 
d.rectangle((540-w1//2-18,10,540+w1//2+18,110),fill=(0,0,0,255)); d.text((540,60),L1,font=f1,fill="white",anchor="mm",stroke_width=2,stroke_fill="white")
d.text((540,190),L2,font=f2,fill=(10,10,10,255),anchor="mm",stroke_width=2,stroke_fill=(10,10,10,255))
t.save("cards/t3.png")
s=Image.new("RGBA",(1080,60),(0,0,0,0)); ImageDraw.Draw(s).text((540,30),"출처: 말왕TV (CC BY)",font=F(34),fill=(130,134,144,255),anchor="mm",stroke_width=1,stroke_fill=(130,134,144,255)); s.save("cards/src3.png")
ins=["-i",SRC,"-f","lavfi","-i","color=c=white:s=1080x1920:r=60","-i","cards/t3.png","-i","cards/src3.png"]
for i in range(len(C)): ins+=["-i",f"cards/m{i}.png"]
fc="[0:v]crop=1080:606:0:557[g];[1:v][g]overlay=0:470:shortest=0[b0];[b0][2:v]overlay=0:130[b1];[b1][3:v]overlay=0:1100[v0];"
for i,(a,b,tx,l) in enumerate(C):
    fc+=f"[v{i}][{i+4}:v]overlay=40:1230:enable='between(t,{a},{b})'[v{i+1}];"
n=len(C)
fc+=f"[v{n}]trim=start=0.9:end=28.2,setpts=PTS-STARTPTS[vv];"
fc+="[0:a]atrim=start=0.9:end=28.2,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=27.2:d=0.1[aa]"
subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",fc,"-map","[vv]","-map","[aa]","-t","27.3","-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",OUT],check=True)
print("ok")
