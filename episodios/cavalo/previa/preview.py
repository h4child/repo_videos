import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=540,960,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
import os
if not os.path.exists(FONT): FONT="/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
fS=ImageFont.truetype(FONT,34); fT=ImageFont.truetype(FONT,34)
# (duration, subtitle, speaker)
L=[(4.5,"Eu estou escondido DENTRO de um cavalo morto, no meio da guerra!","hero"),
(3.5,"\"Você é maluco! Os alemães vão te ver!\"","friend"),
(5.0,"As balas passam rente ao cavalo, a cem passos do inimigo!","hero"),
(5.5,"Tenho um fio de telefone ligado nos meus amigos. Cada soldado que eu vejo, eu aviso!","hero"),
(3.5,"\"Eles vão sentir o cheiro e te achar!\"","friend"),
(4.5,"Opa... um soldado inimigo vem devagar na minha direção!","hero"),
(5.0,"Ele cutuca o cavalo com a baioneta... eu seguro a respiração!","hero"),
(3.0,"E o segredo? Esse cavalo nunca foi de verdade!","hero"),
(5.0,"Ontem à noite trocamos o cavalo morto por um de papel, feito sob medida pra mim!","hero"),
(9.0,"Ele vira as costas, e eu aviso pelo fio... Da próxima vez que você vir um cavalo morto na guerra... talvez eu esteja DENTRO dele!","hero")]
T=sum(d for d,_,_ in L); N=int(T*FPS)
starts=[];a=0
for d,_,_ in L: starts.append(a); a+=d
def seg(t):
    for i,(d,s,sp) in enumerate(L):
        if t<starts[i]+d: return i
    return len(L)-1
def lerp(a,b,x): return a+(b-a)*x
def sm(x): x=max(0,min(1,x)); return x*x*(3-2*x)
KX=[-20,-280,-60,-200,-280,60,60,40,40,-20]
KZ=[1.35,0.8,1.3,1.1,0.8,1.1,1.35,1.35,1.1,1.35]
def cam(t):
    i=seg(t); p=(i-1)%len(L)
    x=sm((t-starts[i])/1.0)
    if i==0: x=1; p=0
    cx=lerp(KX[p],KX[i],x)+25*math.sin(t*0.9); z=lerp(KZ[p],KZ[i],x)
    if i==9 and t>T-1.0: 
        y=sm((t-(T-1.0))/1.0); cx=lerp(cx,KX[0],y); z=lerp(z,KZ[0],y)
    return cx+3*math.sin(t*37),-110+8*math.sin(t*1.3)+2*math.sin(t*29),z
def hash_(i): return (math.sin(i*127.1)*43758.5453)%1
def draw_frame(t):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im,"RGBA")
    i=seg(t); night = 1 if i==8 else 0
    cx,cy,z=cam(t)
    def P(x,y): return ((x-cx)*z+W/2,(y-cy)*z+H/2)
    # sky
    for y in range(0,H,8):
        k=y/H
        c=(int(lerp(120,200,k)),int(lerp(110,150,k)),int(lerp(100,120,k))) if not night else (int(lerp(15,50,k)),int(lerp(20,60,k)),int(lerp(50,90,k)))
        d.rectangle([0,y,W,y+8],fill=c)
    if night: d.ellipse([380,120,440,180],fill=(240,240,200))
    # parallax hills
    gy=P(0,0)[1]
    for lay,(par,col) in enumerate([(0.3,(95,90,80)),(0.6,(80,75,60))]):
        pts=[(0,gy)]
        for x in range(0,W+30,30):
            wx=(x-W/2)/z+cx*par
            pts.append((x,gy-60*z-20*z*lay-18*z*math.sin(wx/90+lay)))
        pts.append((W,gy)); d.polygon(pts,fill=col+(255,) if len(col)==3 else col)
    # ground
    d.rectangle([0,gy,W,H],fill=(88,66,44))
    for k in range(60):
        x=((hash_(k)*2000-1000)); y=hash_(k+99)*300+10
        px,py=P(x,y); d.ellipse([px-14*z,py-4*z,px+14*z,py+4*z],fill=(62,44,28,200))
        gx,gy2=P(x,0); d.line([gx,gy2,gx-3*z,gy2-14*z],fill=(70,100,40),width=2)
    # trench (left)
    tx,ty=P(-560,0)
    d.rectangle([tx-200*z,ty,tx+60*z,ty+30*z],fill=(40,30,20))
    # barbed wire posts
    for k in range(5):
        x=-330+k*0+ (k*70) -0; px,py=P(-300+k*60,0)
        d.line([px,py,px,py-40*z],fill=(40,30,20),width=3)
    pa=P(-300,-30);pb=P(-60,-30);d.line([pa,pb],fill=(30,30,30),width=2)
    # wire (telefone)
    h0=P(-30,-60); h1=P(-540,-8)
    d.line([h0,(lerp(h0[0],h1[0],.5),h1[1]+6*z),h1],fill=(255,220,60,255 if i in(3,9) else 120),width=3)
    if i in (3,9):
        for k in range(4):
            f=((t*0.9+k/4)%1); px=lerp(h0[0],h1[0],f); py=lerp(h0[1],h1[1],f)
            d.ellipse([px-6,py-6,px+6,py+6],fill=(255,255,150))
    # horse
    papier = i>=8
    body=(150,105,60) if not papier else (230,225,205)
    leg=(120,80,45) if not papier else (210,205,185)
    bx,by=0,-90
    def E(x0,y0,x1,y1,**k):
        a=P(bx+x0,by+y0);b=P(bx+x1,by+y1); d.ellipse([a,b],**k)
    # stiff legs up (dead horse)
    for lx in (-120,-60,70,130):
        a=P(bx+lx,by-40);b=P(bx+lx+15*math.sin(lx),by-130); d.line([a,b],fill=leg,width=int(14*z))
    E(-190,-60,190,60,fill=body,outline=(60,40,20),width=3)
    # head lying right
    hp=[P(bx+170,by-10),P(bx+270,by+20),P(bx+280,by+60),P(bx+170,by+50)]; d.polygon(hp,fill=body,outline=(60,40,20))
    ex,ey=P(bx+245,by+20); d.line([ex-5,ey-5,ex+5,ey+5],fill=(0,0,0),width=3);d.line([ex-5,ey+5,ex+5,ey-5],fill=(0,0,0),width=3)
    # ribs / newspaper
    if not papier:
        for k in range(-3,4):
            a=P(bx+k*40,by-30);b=P(bx+k*40+8,by+30); d.line([a,b],fill=(110,75,40),width=2)
    else:
        for k in range(14):
            x0=-170+hash_(k)*300;y0=-40+hash_(k+5)*70; a=P(bx+x0,by+y0);b=P(bx+x0+36,by+y0+16)
            d.rectangle([a,b],outline=(120,120,120),fill=(240,236,218)); d.line([a[0]+2,a[1]+4,b[0]-2,a[1]+4],fill=(90,90,90),width=1)
    # x-ray window with hero inside
    wx,wy=P(bx-30,by); r=62*z
    d.ellipse([wx-r,wy-r,wx+r,wy+r],fill=(20,40,30,235),outline=(120,255,160),width=3)
    hx,hy=wx,wy+10*z
    breathe= 0 if i==6 and (t%1.0)<0.0 else 1
    # helmet+head
    d.ellipse([hx-18*z,hy-26*z,hx+18*z,hy+10*z],fill=(235,215,180))
    d.pieslice([hx-22*z,hy-34*z,hx+22*z,hy+4*z],180,360,fill=(70,90,60))
    look=(math.sin(t*3)*5) if i!=6 else 0
    for sx in(-7,7): d.ellipse([hx+sx*z+look*z*.3-3,hy-12*z-3,hx+sx*z+look*z*.3+3,hy-12*z+3],fill=(0,0,0))
    sp=L[i][2]=="hero"; mo=abs(math.sin(t*14)) if sp and i!=6 else 0.1
    d.ellipse([hx-6*z,hy-2*z,hx+6*z,hy-2*z+(2+8*mo)*z],fill=(120,30,30))
    # rifle through belly
    a=P(bx-20,by+15);b=P(bx+140,by-20+ (6*math.sin(t*5) if i<6 else 0)); d.line([a,b],fill=(40,30,25),width=int(7*z))
    if i<8 and int(t*2)%2==0:
        d.text((wx-50*z,wy-r-34),"VOCÊ AQUI",font=ImageFont.truetype(FONT,22),fill=(150,255,170))
    # friend in trench
    fx,fy=P(-560,-2); mo2=abs(math.sin(t*15)) if L[i][2]=="friend" else 0
    bob=math.sin(t*3)*3
    d.ellipse([fx-18*z,fy-40*z+bob,fx+18*z,fy-4*z+bob],fill=(235,215,180))
    d.pieslice([fx-22*z,fy-48*z+bob,fx+22*z,fy-14*z+bob],180,360,fill=(40,70,140))  # french blue helmet
    d.ellipse([fx-6*z,fy-18*z+bob,fx+6*z,fy-18*z+(2+8*mo2)*z+bob],fill=(120,30,30))
    for sx in(-6,6): d.ellipse([fx+sx*z-2,fy-28*z+bob-2,fx+sx*z+2,fy-28*z+bob+2],fill=(0,0,0))
    if L[i][2]=="friend": d.line([fx+25*z,fy-35*z,fx+55*z,fy-50*z],fill=(235,215,180),width=4)
    # enemy soldier
    if i in (5,6,7,8,9):
        if i==5: ex_=lerp(650,300,sm((t-starts[5])/L[5][0]))
        elif i==6: ex_=300-90*sm((t-starts[6])/1.5)+0
        elif i==7: ex_=210
        elif i==8: ex_=210+260*sm((t-starts[8])/4)
        else: ex_=470+0
        if i==9: ex_=470
        px,py=P(ex_,0); st=math.sin(t*8)*8 if i in(5,8) else 0
        d.line([px,py-60*z,px,py-18*z],fill=(30,30,30),width=int(6*z))
        d.line([px,py-18*z,px-8*z+st,py],fill=(30,30,30),width=int(5*z));d.line([px,py-18*z,px+8*z-st,py],fill=(30,30,30),width=int(5*z))
        d.line([px,py-95*z,px,py-55*z],fill=(30,30,30),width=int(6*z))
        d.ellipse([px-16*z,py-130*z,px+16*z,py-96*z],fill=(235,215,180))
        d.pieslice([px-19*z,py-138*z,px+19*z,py-106*z],180,360,fill=(80,80,85)); d.polygon([(px-2*z,py-138*z),(px+2*z,py-138*z),(px,py-152*z)],fill=(120,120,125))
        poke = (math.sin((t-starts[6])*6)*0.5+0.5) if i==6 else 0
        tipx=px-110*z-poke*40*z; tipy=py-80*z+poke*20*z
        d.line([px,py-80*z,tipx,tipy],fill=(60,45,30),width=int(6*z)); d.line([tipx,tipy,tipx-30*z,tipy+6*z],fill=(220,220,230),width=int(4*z))
        if i==9 or i==8: pass
    # bullets + dirt
    for k in range(6):
        ph=(t*1.7+k*0.37)%1.0; by_=-30-hash_(k+int(t*1.7))*110
        x0=lerp(900,-700,ph); a=P(x0,by_);b=P(x0+90,by_)
        if i not in(8,): d.line([a,b],fill=(255,240,160,230),width=3)
        if ph>0.5 and ph<0.56:
            q=P(x0,0)
            for s in range(6):
                ang=hash_(k*7+s)*math.pi; rr=(ph-0.5)*900*hash_(s+3)
                d.ellipse([q[0]+math.cos(ang)*rr-3,q[1]-math.sin(ang)*rr-3,q[0]+math.cos(ang)*rr+3,q[1]-math.sin(ang)*rr+3],fill=(88,66,44))
    # on-screen question frame 1..
    if t<2.5: 
        s="DENTRO DO CAVALO?!"; tw=d.textlength(s,font=fT)
        d.rectangle([W/2-tw/2-12,70,W/2+tw/2+12,128],fill=(0,0,0,170)); d.text((W/2-tw/2,76),s,font=fT,fill=(255,230,60))
    # subtitle (word wrap)
    words=L[i][1].split(); lines=[];cur=""
    for w in words:
        if d.textlength(cur+" "+w,font=fS)>W-50: lines.append(cur);cur=w
        else: cur=(cur+" "+w).strip()
    lines.append(cur); yb=H-90-len(lines)*42
    d.rectangle([14,yb-8,W-14,H-80],fill=(0,0,0,150))
    for k,l in enumerate(lines):
        tw=d.textlength(l,font=fS); d.text((W/2-tw/2,yb+k*42),l,font=fS,fill=(255,255,255))
    return im
out=sys.argv[1]
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","24",out],stdin=subprocess.PIPE)
for f in range(N): p.stdin.write(draw_frame(f/FPS).tobytes())
p.stdin.close(); p.wait(); print("frames",N,"dur",T)
