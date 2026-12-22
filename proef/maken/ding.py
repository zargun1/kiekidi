# dingen uitknippen en verven; kinderen en gezichten als aquarel, ook bewegend
import cv2,numpy as np,subprocess,sys
R='/home/user/wijs-en-zeg-repo/';P=R+'proef/img/';rng=np.random.default_rng(8)
def noise(h,w,c):
    a=rng.random((h//c+3,w//c+3)).astype(np.float32);return cv2.resize(a,(w+2*c,h+2*c),interpolation=cv2.INTER_CUBIC)[c:c+h,c:c+w]-.5
def verf(im,N,sterk=1.):
    p=cv2.resize(im,(N,N),interpolation=cv2.INTER_CUBIC)
    for _ in range(3):p=cv2.bilateralFilter(p,9,34,8)
    p=p.astype(np.float32);g=cv2.cvtColor(p.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32);z=N/960
    e=np.clip((cv2.GaussianBlur(g,(0,0),4*z)-cv2.GaussianBlur(g,(0,0),1.6*z)-1.5)/8,0,1)*.7
    p=255-(255-p)*(1+sterk*V[N])[...,None];return p*(1-e[...,None])+np.array([34,46,66])*e[...,None]
V={N:noise(N,N,N//8)*.22+noise(N,N,N//34)*.13+noise(N,N,4)*.05 for N in(720,480,640)}
def ding(w,rect=None,extra=None):
    im=cv2.imread(R+f'img/{w}-a.jpg');m=np.full((480,480),cv2.GC_PR_BGD,np.uint8);b=np.zeros((1,65));f=np.zeros((1,65))
    if rect:cv2.grabCut(im,m,rect,b,f,7,cv2.GC_INIT_WITH_RECT)
    else:
        lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(float);r=np.concatenate([lab[:40].reshape(-1,3),lab[:,:25].reshape(-1,3),lab[:,-25:].reshape(-1,3)])
        d=np.linalg.norm((lab-np.median(r,0))*np.array([.5,1.4,1.4]),axis=2);t=extra or 1
        m[d>26*t]=cv2.GC_PR_FGD;m[d>48*t]=cv2.GC_FGD;m[:8]=m[:,:5]=m[:,-5:]=cv2.GC_BGD;cv2.grabCut(im,m,None,b,f,5,cv2.GC_INIT_WITH_MASK)
    M=((m==1)|(m==3)).astype(np.uint8);k,l,st,_=cv2.connectedComponentsWithStats(M);M=np.isin(l,[i for i in range(1,k) if st[i,4]>700]).astype(np.uint8)
    A=cv2.GaussianBlur(cv2.resize(M.astype(np.float32),(720,720)),(0,0),2);A=np.clip((A-.5)/.25,0,1);p=verf(im,720)
    r=np.clip(4*A*(1-A),0,1)[...,None]*.7;p=p*(1-r)+np.array([38,52,74])*r;o=np.dstack([p,A*255])
    ys,xs=np.where(A>.3);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;o=o[y0:y1,x0:x1];h,b2=o.shape[:2];z=340/max(h,b2)
    o=cv2.resize(o,(int(b2*z),int(h*z)),interpolation=cv2.INTER_AREA);C=np.zeros((360,360,4),np.float32);h,b2=o.shape[:2];C[350-h:350,(360-b2)//2:(360-b2)//2+b2]=o
    C=np.clip(C,0,255).astype(np.uint8);cv2.imwrite(P+f'ding-{w}1.webp',C,[cv2.IMWRITE_WEBP_QUALITY,84]);return C
def film(w,x,y,s):
    c=cv2.VideoCapture(R+f'vid/{w}.mp4');Z=320;p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{Z}x{Z}','-r','24','-i','-','-vf','scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','25','-movflags','+faststart','-an',R+f'proef/vid/{w}-kind1.mp4'],stdin=subprocess.PIPE);n=0
    while 1:
        ok,f=c.read()
        if not ok:break
        q=np.clip(cv2.resize(verf(f[y:y+s,x:x+s],480,.6),(Z,Z),interpolation=cv2.INTER_AREA),0,255).astype(np.uint8);p.stdin.write(q.tobytes())
        if n==0:cv2.imwrite(P+f'kind-{w}1.jpg',q,[1,84])
        n+=1
    p.stdin.close();p.wait()
if sys.argv[1]=='film':film(sys.argv[2],*map(int,sys.argv[3:]))
else:
    C=[ding(w) for w in 'appel banaan aardbei bal beer blokken stoel lamp beker sok jas broek motor'.split()]
    C+=[ding('bus',(4,70,472,320)),ding('brandweerauto',(8,60,464,330)),ding('maan',(110,100,260,270))]
    # zon: eigen tekening
    Z=720;yy,xx=np.mgrid[0:Z,0:Z].astype(np.float32)-360;ro=np.hypot(xx,yy);h=np.arctan2(yy,xx);j=noise(Z,Z,40)*14
    kern=np.clip((190+j-ro)/3,0,1);st=np.clip((250+68*np.cos(h*12)+j-ro)/3,0,1)*np.clip((ro-206-j)/3,0,1);st*=np.clip((np.cos(h*12)+.35)*6,0,1);A=np.maximum(kern,st)
    k=np.array([92,206,250],np.float32)*(1-V[720]-.12*(ro/190)**2*kern)[...,None];k=k*(1-st[...,None])+np.array([70,168,242])*st[...,None]*(1+V[720][...,None])
    w=np.exp(-((xx+70)**2+(yy+80)**2)/9000)[...,None]*.5*kern[...,None];k=k*(1-w)+np.array([205,240,255])*w
    for s in(-1,1):
        e=np.exp(-(((xx-s*62)/11)**2+((yy+22)/15)**2)**3)[...,None];k=k*(1-e*.85)+np.array([40,56,80])*e*.85;e=np.exp(-(((xx-s*108)/34)**2+((yy-34)/24)**2))[...,None]*.5;k=k*(1-e)+np.array([96,130,240])*e
    mo=np.exp(-((np.hypot(xx,yy-6)-66)/4.5)**2)*(yy>38);k=k*(1-mo[...,None]*.85)+np.array([40,56,80])*mo[...,None]*.85
    r=np.clip(4*A*(1-A),0,1);r=cv2.GaussianBlur(r,(0,0),1.4)[...,None]*.8;k=k*(1-r)+np.array([40,84,130])*r
    o=np.clip(cv2.resize(np.dstack([k,A*255]),(360,360),interpolation=cv2.INTER_AREA),0,255).astype(np.uint8);cv2.imwrite(P+'ding-zon1.webp',o,[cv2.IMWRITE_WEBP_QUALITY,84]);C.append(o)
    for n,f in(('baby','baby-b'),('gezicht','mond-a'),('hoi','hoi-a')):
        q=np.clip(verf(cv2.imread(R+f'img/{f}.jpg'),640,.6),0,255).astype(np.uint8);q=cv2.resize(q,(320,320),interpolation=cv2.INTER_AREA) if n=='hoi' else q;cv2.imwrite(P+f'kind-{n}1.jpg',q,[1,84]);C.append(np.dstack([cv2.resize(q,(360,360)),np.full((360,360),255,np.uint8)]))
    G=np.full((3*300,7*300,3),(160,200,190),np.uint8)
    for i,c in enumerate(C):
        c=cv2.resize(c,(300,300),interpolation=cv2.INTER_AREA);a=c[...,3:]/255.;y,x=i//7*300,i%7*300;G[y:y+300,x:x+300]=G[y:y+300,x:x+300]*(1-a)+c[...,:3]*a
    cv2.imwrite('ding.jpg',G)
