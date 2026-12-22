# uitgeknipte dieren voor de kiekeboe-bladzijde: filmpje met boven de kleur en onder het masker
import cv2,numpy as np,subprocess,sys
R='/home/user/wijs-en-zeg-repo/proef/';w=sys.argv[1];Z=448
def knip(im):
    im=im.astype(np.float32);d=255-im.min(2)
    vast=(d>16).astype(np.uint8);vast=cv2.morphologyEx(vast,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    v=np.zeros((802,802),np.uint8);v[1:-1,1:-1]=vast;ff=v.copy();cv2.floodFill(ff,None,(0,0),2);dicht=(ff!=2)[1:-1,1:-1].astype(np.uint8)
    k,l,st,_=cv2.connectedComponentsWithStats(dicht);dicht=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    kern=cv2.morphologyEx(dicht,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))  # snorharen eruit, die worden half doorzichtig
    a=cv2.GaussianBlur(cv2.erode(kern,np.ones((3,3))).astype(np.float32),(0,0),1.1);a=np.maximum(a,np.clip((d-6)/110,0,1)*dicht)
    A=np.clip(a,.08,1)[...,None];kl=np.clip(255-(255-im)/A,0,255)
    m=(a>.5).astype(np.float32);vul=cv2.GaussianBlur(kl*m[...,None],(0,0),9)/(cv2.GaussianBlur(m,(0,0),9)[...,None]+1e-3)
    kl=np.where(a[...,None]>.12,kl,np.clip(vul,0,255));return kl,a
kl,a=knip(cv2.imread(R+f'img/{w}-tek1.jpg'))
s=cv2.resize(np.dstack([kl,a*255]),(560,560),interpolation=cv2.INTER_AREA);cv2.imwrite(R+f'img/{w}-los1.webp',np.clip(s,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
c=cv2.VideoCapture(R+f'vid/{w}-lev1.mp4');fps=c.get(5)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{Z}x{2*Z}','-r',str(fps),'-i','-','-vf','scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','24','-preset','medium','-movflags','+faststart','-an',R+f'vid/{w}-kiek1.mp4'],stdin=subprocess.PIPE)
n=0
while 1:
    ok,f=c.read()
    if not ok:break
    kl,a=knip(f);q=np.dstack([a*255]*3);p.stdin.write(np.clip(np.vstack([cv2.resize(x,(Z,Z),interpolation=cv2.INTER_AREA) for x in(kl,q)]),0,255).astype(np.uint8).tobytes())
    if n==44:g=np.array([60,130,80]);cv2.imwrite(f'{w}-kn.jpg',kl*a[...,None]+g*(1-a[...,None]))
    n+=1
p.stdin.close();p.wait()
