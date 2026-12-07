import subprocess
from PIL import Image,ImageDraw,ImageFont
SRC="/root/.claude/uploads/b2e8154c-ebe9-5518-99ab-e277192c5856/47500da9-short3.mp4"
OUT="/home/user/-/reels/2026-12-07_말왕TV_01.mp4"
FP="/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"; F=lambda s:ImageFont.truetype(FP,s)
# (start,end,text,likes)  -- original-clip time; comment timestamps removed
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
f=F(46)
for i,(a,b,t,l) in enumerate(C):
    ls=wrap(t,f,700); h=70+len(ls)*62+80
    im=Image.new("RGBA",(1000,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,999,h-1),36,fill=(255,255,255,240))
    d.ellipse((36,36,116,116),fill=(190,196,208,255)); d.ellipse((60,48,92,80),fill=(150,156,170,255)); d.ellipse((46,84,106,130),fill=(150,156,170,255))
    for n,line in enumerate(ls): d.text((140,48+n*62),line,font=f,fill=(25,25,30,255))
    d.text((140,48+len(ls)*62+12),f"좋아요 {l:,}",font=F(34),fill=(110,116,130,255))
    im.save(f"cards/c{i}.png")
ins=["-i",SRC]; 
for i in range(len(C)): ins+=["-loop","1","-i",f"cards/c{i}.png"]
fc="[0:v]null[v0];"
for i,(a,b,t,l) in enumerate(C):
    fc+=f"[{i+1}:v]format=rgba,fade=t=in:st={a}:d=0.25:alpha=1,fade=t=out:st={b-0.25}:d=0.25:alpha=1[k{i}];"
    fc+=f"[v{i}][k{i}]overlay=40:1235:enable='between(t,{a},{b})':shortest=1[v{i+1}];"
n=len(C)
fc+=f"[v{n}]trim=start=0.9:end=28.2,setpts=PTS-STARTPTS,fade=t=in:d=0.3,fade=t=out:st=26.9:d=0.4[vv];"
fc+="[0:a]atrim=start=0.9:end=28.2,asetpts=PTS-STARTPTS,afade=t=in:d=0.2,afade=t=out:st=27.0:d=0.3[aa]"
subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",fc,"-map","[vv]","-map","[aa]","-t","27.4","-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",OUT],check=True)
print("ok")
