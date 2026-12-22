import cv2,numpy as np,sys
R='/home/user/wijs-en-zeg-repo/';P=R+'proef/img/';rng=np.random.default_rng(21)
def noise(h,w,c):
    a=rng.random((h//c+3,w//c+3)).astype(np.float32);return cv2.resize(a,(w+2*c,h+2*c),interpolation=cv2.INTER_CUBIC)[c:c+h,c:c+w]-.5
hx=lambda s:np.array([int(s[i:i+2],16) for i in(5,3,1)],np.float32)
class Vel:
    def __init__(s,w,h):s.w,s.h=w,h;s.c=np.zeros((h,w,3),np.float32);s.a=np.zeros((h,w),np.float32);s.K=s.a.copy()
    def m(s,p,b=1.0):
        p=np.array(p,float);q=[]
        for a,z in zip(p,np.roll(p,-1,0)):
            n=max(2,int(np.linalg.norm(z-a)/14));t=np.arange(n)[:,None]/n;q.append(a+(z-a)*t)
        q=np.concatenate(q);j=rng.normal(0,1.5,q.shape);j=(j+np.roll(j,1,0)+np.roll(j,2,0))/3;q=q+j
        t=np.zeros((s.h,s.w),np.uint8);cv2.fillPoly(t,[(q*16).astype(np.int32)],255,cv2.LINE_AA,4);return cv2.GaussianBlur(t.astype(np.float32)/255,(0,0),b)
    def verf(s,m,kl,sch=0,lijn=.7,nat=1):
        kl=hx(kl) if isinstance(kl,str) else kl
        v=noise(s.h,s.w,90)*.22*nat+noise(s.h,s.w,24)*.12*nat+noise(s.h,s.w,5)*.05
        rand=np.clip(m-cv2.GaussianBlur(m,(0,0),7),0,1)*.35
        o=kl*(1-np.clip(v+rand+sch,-.25,.75))[...,None]
        ln=np.clip(4*m*(1-m),0,1);ln=cv2.GaussianBlur(ln,(0,0),.8)*1.35*lijn*(.8+noise(s.h,s.w,30)*.9);ln=np.clip(ln,0,.9)[...,None]
        o=o*(1-ln)+hx('#4A3426')*ln;s.c=s.c*(1-m[...,None])+o*m[...,None];s.a=np.maximum(s.a,m)
    def gat(s,m):s.a=s.a*(1-m);
    def lijn(s,p,d=2,k='#4A3426',op=.6):
        t=np.zeros((s.h,s.w),np.uint8);p=np.array(p,float)+rng.normal(0,.8,(len(p),2));cv2.polylines(t,[(p*16).astype(np.int32)],False,255,d,cv2.LINE_AA,4);k2=(cv2.GaussianBlur(t.astype(np.float32)/255,(0,0),.7)*op)[...,None]*(s.a>.5)[...,None];s.c=s.c*(1-k2)+hx(k)*k2
    def uit(s,n,br=None,q=82):
        o=np.dstack([s.c,s.a*255]);o=np.clip(o,0,255).astype(np.uint8)
        if br:o=cv2.resize(o,(br,s.h*br//s.w),interpolation=cv2.INTER_AREA)
        cv2.imwrite(P+n+'.webp',o,[cv2.IMWRITE_WEBP_QUALITY,q]);Vel.alle.append((n,o));return o
Vel.alle=[]
def rr(x0,y0,x1,y1,r=20):
    o=[]
    for cx,cy,a in((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):o+=[(cx+r*np.cos(np.radians(a+t)),cy+r*np.sin(np.radians(a+t))) for t in range(0,91,15)]
    return o
def el(cx,cy,rx,ry,a0=0,a1=360):return [(cx+rx*np.cos(np.radians(t)),cy+ry*np.sin(np.radians(t))) for t in range(a0,a1+1,8)]
def ster(cx,cy,r,k=.45):return [(cx+(r if i%2==0 else r*k)*np.sin(i*np.pi/5),cy-(r if i%2==0 else r*k)*np.cos(i*np.pi/5)) for i in range(10)]
def bol(s,cx,w):x=np.linspace(0,s.w-1,s.w)[None];u=(x-cx)/w;return np.repeat(np.clip(.5*u*u+.16*u-.12,-.14,.4),s.h,0)
def hout(s):
    a=cv2.resize(rng.random((s.h//3,8)).astype(np.float32),(s.w,s.h),interpolation=cv2.INTER_CUBIC)-.5;return a*.2
# ---- pannen
for i,(k,d) in enumerate((('#C8553D','#F3E3C0'),('#4E86A6','#F3E3C0'),('#D9A441','#FFF6E0')),1):
    s=Vel(560,360);b=bol(s,280,250)
    for x in(28,532):s.verf(s.m(rr(x-28,110,x+28,160,22)),k,.18);s.gat(s.m(rr(x-12,126,x+12,144,8)))
    s.verf(s.m([(56,62),(504,62),(496,270)]+el(280,270,214,66,0,180)+[(64,270)]),k,b)
    for x in range(110,480,85):s.verf(s.m(el(x,190+abs(x-280)*-.05,20,20)),d,0,.35)
    s.verf(s.m(rr(44,44,516,82,18)),k,b+.12);s.lijn([(70,56),(490,56)],3,'#FFFFFF',.45);s.uit(f'pan{i}',440)
    s=Vel(560,190);b=bol(s,280,250);s.verf(s.m(el(280,34,34,28)),'#5A4030');s.verf(s.m(el(280,150,236,100,180,360)),k,b);s.verf(s.m(rr(30,138,530,176,18)),k,b+.12);s.lijn([(120,112),(160,84),(214,68)],5,'#FFFFFF',.5);s.uit(f'deksel{i}',440)
# ---- speelgoedkisten
for i,(k,d) in enumerate((('#5D9BA8','#F6D66B'),('#D8705A','#FBEBD0'),('#8DA65A','#F6D66B')),1):
    s=Vel(560,370);h=hout(s);s.verf(s.m(rr(20,30,540,340,14)),k,h)
    for y in(108,186,264):s.lijn([(24,y),(200,y+2),(380,y-1),(536,y)],2,op=.45)
    s.verf(s.m(rr(8,16,552,62,12)),k,h-.1);s.verf(s.m(ster(280,192,86)),d,0,.6)
    for x in(66,494):s.verf(s.m(rr(x-20,62,x+20,340,6)),k,h+.14,.5)
    s.uit(f'kist{i}',440)
    s=Vel(560,250);h=hout(s);s.verf(s.m([(50,20),(510,20),(552,244),(8,244)]),k,h+.2);s.verf(s.m([(84,48),(476,48),(508,238),(52,238)]),k,h+.42,.5);s.uit(f'kistdeksel{i}',440)
# ---- wolken
for i,L in enumerate((((150,250,95),(250,170,120),(370,190,110),(450,260,80)),((130,240,80),(210,190,95),(320,160,125),(440,235,95)),((140,255,85),(240,200,105),(340,205,100),(440,250,85))),1):
    s=Vel(580,380);m=np.zeros((380,580),np.float32)
    for x,y,r in L:m=np.maximum(m,s.m(el(x,y,r,r),2))
    m=np.maximum(m,s.m(rr(50,230,530,345,56),2));m=cv2.GaussianBlur(m,(0,0),5);m=np.clip((m-.35)/.3,0,1);yy=np.linspace(0,1,380)[:,None]
    v=np.zeros((380,580),np.float32)
    for x,y,r in L:v=np.maximum(v,np.exp(-(((np.arange(580)[None]-x+r*.2)**2+(np.arange(380)[:,None]-y+r*.35)**2)/(r*r*.8))))
    t=np.clip(.75-v+(yy-.5)*.5,0,1)+noise(380,580,60)*.3;kl=hx('#FFFDF8')*(1-np.clip(t,0,1)*.62)[...,None]+hx('#A9C4D8')*(np.clip(t,0,1)*.62)[...,None]
    ln=np.clip(4*m*(1-m),0,1)[...,None]*.5;s.c=kl*(1-ln)+hx('#7F97AB')*ln;s.a=m;s.uit(f'wolk{i}',440)
# ---- ladekast: lade en kast
s=Vel(760,1010);h=hout(s)
s.verf(s.m([(70,950),(130,950),(118,1008),(84,1008)]),'#9A6B43');s.verf(s.m([(630,950),(690,950),(676,1008),(642,1008)]),'#9A6B43')
s.verf(s.m(rr(40,40,720,966,16)),'#E9DCC3',h);s.verf(s.m(rr(18,16,742,66,12)),'#C08A58',h)
for y in(110,395,680):s.verf(s.m(rr(76,y,684,y+250,8)),'#5B4638',noise(1010,760,60)*.3,.6)
s.uit('kast',560)
for i,k in enumerate(('#9CBDB4','#E3B7A0','#D8C27A'),1):
    s=Vel(640,270);h=hout(s);s.verf(s.m(rr(6,8,634,262,10)),k,h);s.verf(s.m(rr(36,38,604,232,8)),k,h-.08,.45)
    for x in(200,440):s.verf(s.m(el(x,132,25,25)),'#B07A45');s.lijn(el(x-6,124,8,8,180,280),3,'#FFFFFF',.7)
    s.uit(f'lade{i}',470)
# ---- lijsten met een opening van (60,70)-(460,470)
def opening(s,p):s.gat(s.m(p,.8))
for i,k in enumerate(('#8FB3A2','#D99A7C','#8E9CC2'),1):
    s=Vel(520,540);h=hout(s);s.verf(s.m(rr(14,16,506,524,12)),'#EADBBE',h);s.verf(s.m(rr(4,4,516,40,10)),'#C59562',h);s.verf(s.m(rr(4,500,516,536,10)),'#C59562',h);opening(s,rr(60,70,460,470,6));s.uit('keukenkast',440) if i==1 else 0
    s=Vel(400,400);h=hout(s);s.verf(s.m(rr(3,3,397,397,8)),k,h);s.verf(s.m(rr(48,48,352,352,8)),k,h-.1,.55);s.verf(s.m(el(368,205,14,14)),'#F0E2C4');s.verf(s.m([(200,262),(130,186),(136,146),(172,136),(200,164),(228,136),(264,146),(270,186)]),'#FFF4DC',0,.4);s.uit(f'kastdeur{i}',340)
for i,k in enumerate(('#C9614A','#5E8FB5','#7FA05B'),1):
    s=Vel(520,540);s.verf(s.m(rr(18,60,502,532,6)),'#D9B99A')
    for y in range(84,530,30):
        s.lijn([(20,y),(500,y)],1,'#8A5E46',.45)
        for x in range(20+((y//30)%2)*32,500,64):s.lijn([(x,y),(x,y+30)],1,'#8A5E46',.45)
    s.verf(s.m([(2,66),(44,8),(476,8),(518,66)]),k,hout(s));opening(s,rr(60,90,460,534,4));s.uit(f'garage{i}',440)
    s=Vel(400,450)
    s.verf(s.m(rr(1,1,399,449,4)),k,-.12)
    for y in range(56,440,56):s.lijn([(2,y),(398,y)],3,op=.5);s.lijn([(2,y+4),(398,y+4)],2,'#FFFFFF',.5)
    s.verf(s.m(rr(160,404,240,424,8)),'#F1E4CA');s.uit(f'garagedeur{i}',340)
for i,(k,d) in enumerate((('#5F9A8A','#C75F4E'),('#C8684F','#5E8FB5'),('#5B84AE','#D9A441')),1):
    s=Vel(520,560);h=hout(s);s.verf(s.m(rr(36,44,484,494,8)),'#FBF3E2',h*.6);opening(s,rr(60,70,460,470,4))
    s.verf(s.m(rr(20,484,500,520,8)),'#FBF3E2',h*.6);s.verf(s.m([(70,500),(450,500),(430,552),(90,552)]),'#B4754C')
    for x in range(92,440,34):
        b=.1*rng.random();s.verf(s.m(el(x,494-rng.random()*14,19,17)),['#6E9A55','#84AC62','#5D8748'][x%3],b,.5);
    for x in range(108,430,54):s.verf(s.m(el(x,478+rng.random()*8,14,13)),d,0,.6);s.verf(s.m(el(x,480,5,5)),'#F8DC7A',0,.3)
    s.uit(f'raam{i}',440)
    s=Vel(204,410);s.verf(s.m(rr(3,3,201,407,5)),k,hout(s));
    for y in range(44,370,30):s.lijn([(28,y),(176,y)],3,op=.45);s.lijn([(28,y+5),(176,y+5)],2,'#FFFFFF',.4)
    s.lijn([(24,28),(180,28),(180,384),(24,384),(24,28)],2,op=.5);s.uit(f'luik{i}',180)
s=Vel(520,580);h=hout(s);s.verf(s.m(rr(20,40,500,574,8)),'#C99A4B',h);opening(s,rr(60,84,460,484,4));s.verf(s.m(rr(4,496,516,574,8)),'#A9713F',h)
s.verf(s.m([(8,8),(512,8),(512,84)]+[(512-504*t/24,84+34*abs(np.sin(np.pi*t/24*6))) for t in range(25)]+[(8,84)]),'#A8323A',.18*np.sin(np.arange(520)[None]/9.)*np.ones((580,1)))
for x in range(60,480,80):s.verf(s.m(ster(x,532,20)),'#F4D272',0,.5)
s.uit('theater',440)
s=Vel(212,420);x=np.arange(212)[None];s.verf(s.m([(2,2),(210,2),(208,414)]+[(208-206*t/20,408+8*np.sin(t*1.9)) for t in range(21)]+[(3,414)]),'#B43B42',(.24*np.sin(x/8.2)+.08*np.sin(x/3.3))*np.ones((420,1)));s.uit('gordijn',190)
# ---- achtergronden (vermenigvuldigen met het papier)
H,W=1000,800;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);ink=hx
def grond(n,boven,onder,hor,extra=None):
    w=np.full((H,W,3),255,np.float32);v=1/(1+np.exp(-(yy-hor-noise(H,W,120)*26)/4))
    for m,k,d in((1-v,boven,.55),(v,onder,.7)):w=w-(255-ink(k))*(np.clip(m*(.8+noise(H,W,90)*.7+noise(H,W,20)*.16),0,1)*d)[...,None]
    if extra is not None:e,k=extra;w=w-(255-ink(k))*(np.clip(e*(.85+noise(H,W,60)*.7),0,1))[...,None]
    e=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy));w=255-(255-w)*np.clip((e+noise(H,W,40)*40)/70,0,1)[...,None]
    cv2.imwrite(P+n+'.jpg',np.clip(w,0,255).astype(np.uint8),[1,74])
ruit=((xx//50%2)*.5+(yy//50%2)*.5);v=lambda h:(yy>h)
grond('bg-eten','#F8E7B8','#F7D9CF',470,(ruit*v(470)*.5,'#D9705C'))
plank=(np.abs((yy-600)%80)<2.5)*v(600)+((np.abs((xx+((yy-600)//80)*170)%340)<2)*v(600))
grond('bg-spelen','#F6DCD0','#E9CFA6',600,(plank*.4,'#8A5E3A'))
stip=(((xx+((yy//70)%2)*35)%70-35)**2+((yy%70)-35)**2<60)*1.
grond('bg-thuis','#DDD6EE','#E3D3BC',930,(stip*(1-v(930))*.45,'#8877B0'))
grond('bg-buiten','#BFDCEE','#D9E8C4',900)
grond('bg-kleren','#DCEAD4','#E2CBA8',900,(((xx//40)%2)*(1-v(900))*.2,'#7FA08A'))
grond('bg-oppad','#D6E6EE','#CFC8C0',300)
grond('bg-doen','#FBE3C6','#E8C79A',900,((((xx-400)**2+(yy-520)**2)**.5//60%2)*.12*(1-v(900)),'#DB8438'))
grond('bg-woordjes','#F1D9C6','#D6E2C2',930,(((np.abs(yy%34)<2)|(np.abs((xx+((yy//34)%2)*38)%76)<2))*(1-v(930))*.3,'#A86A50'))
# overzicht
o=np.full((1500,2200,3),(216,236,246),np.uint8);x=y=0;rh=0
for n,i in Vel.alle:
    h=int(i.shape[0]*.55);w=int(i.shape[1]*.55);i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA)
    if x+w>2200:x=0;y+=rh+4;rh=0
    if y+h>1500:break
    a=i[...,3:]/255.;o[y:y+h,x:x+w]=o[y:y+h,x:x+w]*(1-a)+i[...,:3]*a;x+=w+4;rh=max(rh,h)
cv2.imwrite('art3.jpg',o)
