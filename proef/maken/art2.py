import cv2,numpy as np
R='/home/user/wijs-en-zeg-repo/';P=R+'proef/img/'
rng=np.random.default_rng(11)
def noise(h,w,c):
    a=rng.random((h//c+3,w//c+3)).astype(np.float32);return cv2.resize(a,(w+2*c,h+2*c),interpolation=cv2.INTER_CUBIC)[c:c+h,c:c+w]-.5
# ---------- kaftplaatjes: van de eigen foto's, als aquarel ----------
def verf(w,mens=False):
    im=cv2.imread(R+'img/%s-a.jpg'%w);m=np.full((480,480),cv2.GC_PR_BGD,np.uint8)
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(float);rand=np.concatenate([lab[:40].reshape(-1,3),lab[:,:25].reshape(-1,3),lab[:,-25:].reshape(-1,3)])
    d=np.linalg.norm((lab-np.median(rand,0))*np.array([.5,1.4,1.4]),axis=2)
    m[d>26]=cv2.GC_PR_FGD;m[d>48]=cv2.GC_FGD
    if not mens:m[:12]=m[:,:6]=m[:,-6:]=cv2.GC_BGD
    b=np.zeros((1,65));f=np.zeros((1,65));cv2.grabCut(im,m,None,b,f,5,cv2.GC_INIT_WITH_MASK)
    M=((m==1)|(m==3)).astype(np.uint8);k,l,st,_=cv2.connectedComponentsWithStats(M);M=np.isin(l,[i for i in range(1,k) if st[i,4]>900]).astype(np.uint8)
    big=cv2.resize(im,(960,960),interpolation=cv2.INTER_CUBIC);A=cv2.GaussianBlur(cv2.resize(M.astype(np.float32),(960,960)),(0,0),2.2);A=np.clip((A-.45)/.25,0,1)
    if mens:A[:]=1
    p=big
    for _ in range(4):p=cv2.bilateralFilter(p,13,38,11)
    p=p.astype(np.float32);g=cv2.cvtColor(p.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
    e=np.clip((cv2.GaussianBlur(g,(0,0),3.6)-cv2.GaussianBlur(g,(0,0),1.5)-1.6)/(7 if mens else 9),0,1)
    if mens:p=p*.8+255*.2
    p=255-(255-p)*((.9+.1*noise(960,960,140)) if mens else (.86+.34*noise(960,960,110)+.22*noise(960,960,26)))[...,None]
    ln=np.clip(e*.75+4*A*(1-A)*.8,0,1)[...,None]
    o=255*(1-A[...,None])+p*A[...,None];o=o*(1-ln*.8)+np.array([34,46,66])*ln*.8
    o=np.clip(o+noise(960,960,5)[...,None]*9*A[...,None],0,255).astype(np.uint8)
    o=cv2.resize(o,(320,320),interpolation=cv2.INTER_AREA);cv2.imwrite(P+'kaft-%s1.jpg'%w,o,[1,82]);return o
C=[verf(w,w in('hand','baby','zwaaien','ja')) for w in('bal','appel','stoel','bloem','hand','sok','baby','zwaaien','ja')]
# ---------- struiken ----------
def struik(naam,seed,bes=None,W=760,H=560):
    global rng;rng=np.random.default_rng(seed)
    sil=np.zeros((H,W),np.uint8);cx=W/2
    for _ in range(46):
        a=rng.random()*np.pi;q=rng.random()**.5;x=cx+np.cos(a)*q*W*.37;y=H-70-np.sin(a)*q*H*.62;cv2.circle(sil,(int(x),int(y)),int(48+rng.random()*36),255,-1)
    cv2.ellipse(sil,(int(cx),H-90),(int(W*.42),60),0,0,360,255,-1)
    im=np.full((H,W,3),(120,186,164),np.float32)
    im+=(noise(H,W,120)*np.float32(70)+noise(H,W,34)*28)[...,None]*np.array([.8,1,1])
    yy=np.linspace(0,1,H)[:,None];im-=(np.clip(yy-.35,0,1)*70)[...,None]*np.array([.7,.8,1.0])
    al=cv2.GaussianBlur(sil.astype(np.float32)/255,(0,0),1.5)
    pal=np.array([(96,160,132),(78,140,108),(110,186,160),(70,118,86),(128,200,182),(88,150,140)],float)
    ys,xs=np.where(sil>0);n=len(ys)
    def blad(x,y,L,a,kl,op,lijn):
        nonlocal im,al
        t=np.linspace(0,1,14);w=L*.27*np.sin(np.pi*t**.85);dx,dy=np.cos(a),np.sin(a)
        pts=np.concatenate([np.stack([x+dx*L*t-dy*w,y+dy*L*t+dx*w],1),np.stack([x+dx*L*t+dy*w,y+dy*L*t-dx*w],1)[::-1]])
        x0,y0=np.floor(pts.min(0)-3).astype(int);x1,y1=np.ceil(pts.max(0)+3).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W),min(y1,H)
        if x1-x0<3 or y1-y0<3:return
        m=np.zeros((y1-y0,x1-x0),np.uint8);q=((pts-[x0,y0])*16).astype(np.int32);cv2.fillPoly(m,[q],255,cv2.LINE_AA,4)
        k=(m/255.*op)[...,None];r=im[y0:y1,x0:x1];r[:]=r*(1-k)+kl*k
        r2=al[y0:y1,x0:x1];r2[:]=np.maximum(r2,m/255.*min(1,op*1.35))
        if lijn:
            m[:]=0;cv2.polylines(m,[q],True,255,1,cv2.LINE_AA,4);cv2.line(m,(int(x-x0),int(y-y0)),(int(x+dx*L*.8-x0),int(y+dy*L*.8-y0)),200,1,cv2.LINE_AA)
            k=(m/255.*.62)[...,None];r[:]=r*(1-k)+np.array([44,62,58])*k
    for laag,(aant,op,ln) in enumerate(((420,.5,.15),(420,.62,.4),(260,.78,.75))):
        ii=rng.integers(0,n,aant);ii=ii[np.argsort(ys[ii])]
        for j in ii:
            x,y=xs[j],ys[j];a=np.arctan2(y-(H-60),x-cx)+rng.normal(0,.7);L=30+rng.random()*30
            h=1-(y/H);kl=pal[rng.integers(6)]*(.72+.5*h)+rng.normal(0,7,3);blad(x,y,L,a,np.clip(kl,0,255),op,rng.random()<ln)
    if bes is not None:
        for _ in range(26):
            j=rng.integers(0,n);x,y=int(xs[j]),int(ys[j])
            if y>H-110:continue
            if len(bes)==2:
                for b in range(5):
                    an=b*1.257+rng.random()*.3;cv2.circle(im,(int(x+np.cos(an)*9),int(y+np.sin(an)*9)),8,bes[0],-1,cv2.LINE_AA);cv2.circle(im,(int(x+np.cos(an)*9),int(y+np.sin(an)*9)),8,(110,120,170),1,cv2.LINE_AA)
                cv2.circle(im,(x,y),5,bes[1],-1,cv2.LINE_AA)
            else:
                cv2.circle(im,(x,y),10,bes[0],-1,cv2.LINE_AA);cv2.circle(im,(x,y),10,(30,30,90),1,cv2.LINE_AA);cv2.circle(im,(x-3,y-3),3,(170,180,240),-1,cv2.LINE_AA)
    # onderkant: gras dat uitloopt
    for _ in range(170):
        x=cx+rng.normal(0,W*.19);x=np.clip(x,60,W-60);y=H-50+rng.random()*16;blad(x,y,34+rng.random()*52,-np.pi/2+rng.normal(0,.32),pal[rng.integers(6)]*(.85+rng.random()*.3),.85,rng.random()<.35)
    o=np.dstack([np.clip(im,0,255),np.clip(al,0,1)*255]).astype(np.uint8);o=cv2.resize(o,(W*2//3,H*2//3),interpolation=cv2.INTER_AREA)
    cv2.imwrite(P+naam+'.webp',o,[cv2.IMWRITE_WEBP_QUALITY,80]);return o
S=[struik('struik-a1',3),struik('struik-b1',8,((52,58,196),)),struik('struik-c1',15,((214,206,250),(70,190,240)))]
# ---------- weide: heel lichte aquarel achter de dieren ----------
rng=np.random.default_rng(4);H,W=1000,800;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);w=np.full((H,W,3),255,np.float32)
def was(mask,kl,k):
    global w
    v=np.clip(mask+noise(H,W,60)*.35+noise(H,W,18)*.12,0,1);rand=np.clip(1-np.abs(v-.5)*3.2,0,1)*.35
    w=w-(255-np.array(kl,np.float32))*((v*k*(.8+.5*noise(H,W,90))+rand*k*.6)[...,None])
wolk=np.exp(-((xx-560)/230)**2-((yy-130)/70)**2)+np.exp(-((xx-190)/170)**2-((yy-210)/50)**2);was(np.clip(wolk*1.4-.15,0,1),(238,214,176),.55)
h1=1/(1+np.exp(-(yy-(400+60*np.sin(xx/170+1)))/7));was(h1*np.clip(1-(yy-400)/330,0,1),(176,222,206),.6)
h2=1/(1+np.exp(-(yy-(560+38*np.sin(xx/140+3.4)))/7));was(h2*np.clip(1-(yy-560)/400,.12,1),(160,212,190),.62)
e=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy));w=255-(255-w)*np.clip((e+noise(H,W,40)*40)/70,0,1)[...,None]
cv2.imwrite(P+'weide1.jpg',np.clip(w,0,255).astype(np.uint8),[1,76])
# ---------- grijs linnen (kleur komt uit CSS), houten plank, behang ----------
rng=np.random.default_rng(5);n=240;y,x=np.mgrid[0:n,0:n]
t=226+np.sin(x*np.pi/2)*6+np.sin(y*np.pi/2)*6+rng.normal(0,7,(n,n))+np.repeat(rng.normal(0,4,(n,1)),n,1)+np.repeat(rng.normal(0,4,(1,n)),n,0)
cv2.imwrite(P+'weefsel1.jpg',np.clip(t,0,255).astype(np.uint8),[1,72])
Hh,Ww=110,900;g=cv2.resize(rng.random((Hh//2,14)).astype(np.float32),(Ww,Hh),interpolation=cv2.INTER_CUBIC)-.5;g2=cv2.resize(rng.random((Hh,40)).astype(np.float32),(Ww,Hh),interpolation=cv2.INTER_CUBIC)-.5
pl=np.array([118,164,206],np.float32)+(g*46+g2*22+noise(Hh,Ww,50)*26)[...,None]*np.array([1,1,.9]);pl[:3]*=.62;pl[-4:]*=.55;pl[62:65]*=.62;pl[65:]*=.84
cv2.imwrite(P+'plank1.jpg',np.clip(pl,0,255).astype(np.uint8),[1,78])
B=np.full((900,1100,3),(216,236,246),np.uint8);B2=B.copy()
for i,s in enumerate(S):
    q=s.shape;a=s[...,3:]/255.;B2[20:20+q[0],i*360-(0 if i==0 else 0):i*360+360]=(B2[20:20+q[0],i*360:i*360+360]*(1-a[:,70:430])+s[:,70:430,:3]*a[:,70:430])
B2[430:550,:]=cv2.resize(pl,(1100,120)).clip(0,255)
wd=cv2.resize(w,(260,325));B2[560:885,820:1080]=wd.clip(0,255)
row=np.hstack([cv2.resize(c,(160,160)) for c in C[:5]]);B2[565:725,0:800]=row;row=np.hstack([cv2.resize(c,(160,160)) for c in C[5:]]);B2[730:890,0:640]=row
cv2.imwrite('art2.jpg',B2)
