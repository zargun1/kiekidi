import cv2,numpy as np
R='/home/user/wijs-en-zeg-repo/';rng=np.random.default_rng(3)
def noise(h,w,c):
    a=rng.random((h//c+3,w//c+3)).astype(np.float32);return cv2.resize(a,(w+2*c,h+2*c),interpolation=cv2.INTER_CUBIC)[c:c+h,c:c+w]-.5
im=cv2.imread(R+'img/hand-a.jpg');lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(float);bg=np.median(lab[:60,:200].reshape(-1,3),0)
d=lab[...,2]-bg[2];m=np.where(d>9,cv2.GC_PR_FGD,cv2.GC_PR_BGD).astype(np.uint8);m[d>17]=cv2.GC_FGD;m[d<3]=cv2.GC_BGD
b=np.zeros((1,65));f=np.zeros((1,65));cv2.grabCut(im,m,None,b,f,5,cv2.GC_INIT_WITH_MASK);M=((m==1)|(m==3)).astype(np.uint8)
k,l,st,_=cv2.connectedComponentsWithStats(M);M=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
S=1000;im=cv2.resize(im,(S,S),interpolation=cv2.INTER_CUBIC);A=cv2.GaussianBlur(cv2.resize(M.astype(np.float32),(S,S)),(0,0),4);A=(A>.5).astype(np.float32)
c=im.copy();c[A<.5]=(200,0,200)
for v in range(0,S,100):cv2.putText(c,str(v),(v,14),0,.5,(0,0,0),1);cv2.putText(c,str(v),(0,v+5),0,.5,(0,0,0),1);cv2.line(c,(v,0),(v,S),(150,90,0),1);cv2.line(c,(0,v),(S,v),(150,90,0),1)
cv2.imwrite('h.jpg',np.hstack([c,cv2.resize(cv2.imread(R+'img/mond-b.jpg'),(S,S)),cv2.resize(cv2.imread(R+'img/baby-b.jpg'),(S,S))])[::2,::2]);np.save('hand-m.npy',A)
# ---------- rug van de hand als aquarel, in vier huidtinten ----------
n=1-A.astype(np.uint8);k,l,st,_=cv2.connectedComponentsWithStats(n)
for i in range(1,k):
    if st[i,4]<4000:A[l==i]=1
A=cv2.GaussianBlur(A,(0,0),6);A=np.clip((A-.42)/.16,0,1)
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32);w=cv2.GaussianBlur(A,(0,0),30)+1e-3
licht=cv2.GaussianBlur(g*A,(0,0),30)/w;licht=(licht-licht[A>.9].mean())/60
dist=cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,5);rond=np.clip(dist/46,0,1)**.6   # vingers bol
V=[((285,480),(246,300)),((470,390),(534,138)),((565,400),(690,156)),((640,490),(752,250)),((705,560),(816,424))]
lijn=np.zeros((S,S),np.float32);nagel=np.zeros((S,S),np.float32);glans=np.zeros((S,S),np.float32);kuil=np.zeros((S,S),np.float32)
for i,(p,q) in enumerate(V):
    p,q=np.array(p,float),np.array(q,float);r=(q-p)/np.linalg.norm(q-p);h=np.degrees(np.arctan2(r[1],r[0]));nn=np.array([-r[1],r[0]])
    br=[27,25,26,24,20][i];c0=q-r*[34,30,30,28,24][i]
    t=np.zeros((S,S),np.uint8);cv2.ellipse(t,tuple(int(v) for v in c0),(int(br*1.05),int(br*.74)),h,0,360,255,-1,cv2.LINE_AA);nagel=np.maximum(nagel,t/255.)
    t[:]=0;cv2.ellipse(t,tuple(int(v) for v in c0),(int(br*1.05),int(br*.74)),h,60,300,255,2,cv2.LINE_AA);lijn=np.maximum(lijn,t/255.*.55)
    c1=c0+r*br*.35-nn*br*.25;t[:]=0;cv2.ellipse(t,tuple(int(v) for v in c1),(int(br*.35),int(br*.16)),h+90,0,360,255,-1,cv2.LINE_AA);glans=np.maximum(glans,t/255.)
    for frac,s in((.52,1),(.58,.7)) if i else ((.45,1),):
        c2=p+(q-p)*frac;t[:]=0;cv2.ellipse(t,tuple(int(v) for v in c2),(int(br*.62),int(br*.2)),h+90,200,340,255,2,cv2.LINE_AA);lijn=np.maximum(lijn,t/255.*.42*s)
for x,y in((452,440),(540,452),(618,498),(682,582)):kuil+=np.exp(-((np.arange(S)[None]-x)**2+(np.arange(S)[:,None]-y)**2)/(2*17**2))
lijn=cv2.GaussianBlur(lijn,(0,0),1)
rand=np.clip(4*A*(1-A),0,1);rand=cv2.GaussianBlur(rand,(0,0),1.6)*1.5*(.75+noise(S,S,40)*.9)
papier=noise(S,S,6)*.05+noise(S,S,120)*.16+noise(S,S,34)*.09
T={1:((196,216,246),(150,170,226),(60,74,120)),2:((132,170,220),(92,122,188),(40,56,98)),3:((92,130,186),(60,88,150),(28,42,78)),4:((58,80,122),(36,50,88),(18,26,48))}
for t,(basis,wang,ink) in T.items():
    basis,wang,ink=[np.array(v,np.float32) for v in(basis,wang,ink)]
    sch=np.clip(.55*(1-rond)+.30*np.clip(-licht,-.6,1)+kuil*.34+papier,0,1)[...,None]
    o=basis*(1-sch)+wang*sch;o*=(1+.16*np.clip(licht,-.5,.8)+papier*.35)[...,None]
    nk=basis*.55+np.array([222,216,250])*.45;o=o*(1-nagel[...,None]*.75)+nk*nagel[...,None]*.75;o=o*(1-glans[...,None]*.6)+255*glans[...,None]*.6
    k2=np.clip(lijn+rand,0,.85)[...,None];o=o*(1-k2)+ink*k2
    G=np.zeros((1500,1250,4),np.float32);G[:1000,250:1250,:3]=o;G[:1000,250:1250,3]=A*255
    def pl(p):
        q=np.zeros((1500,1250),np.uint8);cv2.fillPoly(q,[np.array(p,np.int32)],255,cv2.LINE_AA);return cv2.GaussianBlur(q.astype(np.float32)/255,(0,0),2.4)
    nz=cv2.resize(noise(750,625,30)*.10+noise(750,625,5)*.05,(1250,1500))
    for p,kl,rib in(([(392,860),(728,945),(640,1500),(40,1500)],(222,234,244),0),([(372,838),(752,934),(722,1040),(330,936)],(206,222,236),1)):
        q=pl(p);yy,xx=np.mgrid[0:1500,0:1250];u=(xx*.97+yy*.245);sh=nz-(.07*(np.sin(u/7.5)>.35) if rib else .05*np.clip(np.sin(u/33+1),0,1))
        kk=np.array(kl,np.float32)*(1+sh)[...,None];r=np.clip(4*q*(1-q),0,1)*.75;kk=kk*(1-r[...,None])+np.array([96,110,130])*r[...,None]
        G[...,:3]=G[...,:3]*(1-q[...,None])+kk*q[...,None];G[...,3]=np.maximum(G[...,3],q*255)
    im2=np.clip(G,0,255).astype(np.uint8)[90:1480,60:1120];im2=cv2.resize(im2,(424,556),interpolation=cv2.INTER_AREA);cv2.imwrite(R+f'proef/img/hand{t}.webp',im2,[cv2.IMWRITE_WEBP_QUALITY,84])
