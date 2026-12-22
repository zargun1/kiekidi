import cv2,numpy as np,sys,subprocess
w=sys.argv[1];R='/home/user/wijs-en-zeg-repo/'
N=int(sys.argv[2]) if len(sys.argv)>2 else 999
raw='../vid2/raw_%s.mp4'%w
import os
c=cv2.VideoCapture(R+'vid/%s.mp4'%w);F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
F=F[:N];n=len(F);S=480;O=800
D=cv2.imread(R+'proef/img/%s-tek1.jpg'%w).astype(np.float32)
g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in F]
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);dis.setFinestScale(0);dis.setVariationalRefinementIterations(5)
yy,xx=np.mgrid[0:S,0:S].astype(np.float32);YY,XX=np.mgrid[0:O,0:O].astype(np.float32)
bgc=lambda f:cv2.GaussianBlur(f,(0,0),1)
def fgmask(f):
    lab=cv2.cvtColor(cv2.GaussianBlur(f,(3,3),0),cv2.COLOR_BGR2LAB).astype(np.float32)
    # achtergrond: groenig (a laag) en licht
    a=128-lab[...,1];L=lab[...,0]
    bg=((a>4)&(L>120)).astype(np.uint8)
    bg=cv2.morphologyEx(bg,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    k,l,st,_=cv2.connectedComponentsWithStats(bg);big=1+np.argmax(st[1:,4]);bg=(l==big)
    return 1-bg.astype(np.float32)
flows=[np.zeros((S,S,2),np.float32)];cur=None
for i in range(1,n):
    cur=dis.calc(g[i],g[0],cur);
    flows.append(cv2.GaussianBlur(cur,(0,0),1.5))
fl=np.stack(flows)
# in de tijd gladstrijken
fs=fl.copy();
for i in range(1,n-1): fs[i]=(fl[i-1]+2*fl[i]+fl[i+1])/4
out=[];f0=F[0].astype(np.float32);m0=fgmask(F[0]);pk=None;T0=float(sys.argv[3]) if len(sys.argv)>3 else 26
rng=np.random.default_rng(1);grain=cv2.GaussianBlur(rng.normal(0,1,(O,O)).astype(np.float32),(0,0),2.2)[...,None]*4
for i in range(n):
    f=fs[i];r=min(1,i/4,(n-1-i)/10);r=max(0,r)
    ft=F[i].astype(np.float32);w0=cv2.remap(f0,xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    res=ft-w0
    mt=fgmask(F[i]) if w!='trein' else np.ones((S,S),np.float32)
    mag=cv2.GaussianBlur(np.abs(res).mean(2),(0,0),2.0)
    big=lambda q:cv2.resize(q,(O,O),interpolation=cv2.INTER_CUBIC)
    F8=big(f*r)*O/S
    im=cv2.remap(D,XX+F8[...,0],YY+F8[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(255,255,255))
    # klein verschil (ooglid, schaduw): kleur bijtinten. groot verschil (open bek): opnieuw schilderen
    em=cv2.erode(mt,np.ones((7,7)))
    soft=cv2.GaussianBlur(np.clip((mag-9)/14,0,1)*em,(0,0),1.6)[...,None]
    dark=cv2.GaussianBlur(np.clip(-res.mean(2),0,255),(0,0),1.4)*em
    if pk is not None: dark=.65*dark+.35*pk
    pk=dark
    dk=cv2.morphologyEx(dark,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)));dark=np.where(dark>8,dk,dark)
    K=big(dark);K=np.clip((K-T0)/12,0,1)*r;K=K*K*(3-2*K)
    im+=big(cv2.bilateralFilter(res,7,28,5)*soft)*r*(1-K[...,None])*.8
    P=big(ft);P=cv2.bilateralFilter(P,11,35,7)
    sharp=P+(P-cv2.GaussianBlur(P,(0,0),4))*.8
    P=sharp*np.array([.98,1.04,1.32],np.float32)+np.array([20,22,34],np.float32)
    P+=grain*7
    if w!='trein':
        mw=cv2.remap(m0,xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR)
        el=np.ones((5,5),np.uint8)
        weg=cv2.erode(cv2.dilate(mw,el)*(1-cv2.dilate(mt,el)),np.ones((2,2)))   # hier zat eerst iets, nu achtergrond
        nieuw=cv2.erode(mt*(1-mw),el);nieuw=cv2.dilate(nieuw,el)          # hier is iets bijgekomen
        wg=np.clip(big(cv2.GaussianBlur(cv2.dilate(weg,el),(0,0),1.5)),0,1)*r;nw=np.clip(big(cv2.GaussianBlur(nieuw,(0,0),1.3)),0,1)*r
        im=im*(1-wg[...,None])+255*wg[...,None]
        K=np.maximum(K,nw)
    im=im*(1-K[...,None])+P*K[...,None]
    ln=4*K*(1-K);ln=cv2.GaussianBlur(ln,(0,0),.8)*np.clip(big(cv2.GaussianBlur(dark,(0,0),4))/18,0,1)
    im=im*(1-.75*ln[...,None])+np.array([38,48,72],np.float32)*.75*ln[...,None]
    out.append(np.clip(im,0,255).astype(np.uint8))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','800x800','-r','24','-i','-','-vf','scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','24','-preset','slow','-movflags','+faststart','-an',w+'-lev.mp4'],stdin=subprocess.PIPE)
for o in out:p.stdin.write(o.tobytes())
p.stdin.close();p.wait()
ix=[int(v*(n-1)) for v in np.linspace(0,1,12)];ix[6:9]=[43,48,54]
sh=np.vstack([np.hstack([cv2.resize(out[j],(400,400),interpolation=cv2.INTER_AREA) for j in ix[a:a+6]]) for a in (0,6)])
cv2.imwrite(w+'-lev.jpg',sh);print(w,n,ix)
