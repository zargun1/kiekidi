from PIL import Image,ImageFilter,ImageDraw
import numpy as np
O='/home/user/wijs-en-zeg-repo/proef/img/'
rng=np.random.default_rng(7)
def noise(h,w,cell):
    a=rng.random((max(2,h//cell+2),max(2,w//cell+2)))
    im=Image.fromarray((a*255).astype('uint8')).resize((w,h),Image.BICUBIC)
    return np.asarray(im,float)/255-.5
# --- papier: 1 bladzijde, licht verouderd
W,H=800,1500
base=np.array([246,236,216],float)
L=noise(H,W,260)*9+noise(H,W,90)*6+noise(H,W,24)*3.5+noise(H,W,5)*4+rng.normal(0,2.4,(H,W))
f=Image.new('L',(W,H),0);d=ImageDraw.Draw(f)
for _ in range(1500):
    x,y=rng.random()*W,rng.random()*H;a=rng.random()*6.28;l=6+rng.random()*22;b=a+rng.normal(0,.5)
    d.line([(x,y),(x+np.cos(a)*l/2,y+np.sin(a)*l/2),(x+np.cos(a)*l/2+np.cos(b)*l/2,y+np.sin(a)*l/2+np.sin(b)*l/2)],fill=int(60+rng.random()*110))
L-=np.asarray(f.filter(ImageFilter.GaussianBlur(.6)),float)/255*13
yy,xx=np.mgrid[0:H,0:W]
e=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy)).astype(float)
e+=noise(H,W,120)*22+noise(H,W,30)*5
age=np.clip(1-e/130,0,1)**2.2*.62
sp=np.zeros((H,W))
for _ in range(26):
    x,y=rng.random()*W,rng.random()*H;r=1.5+rng.random()*3.5
    sp+=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r))*(.25+rng.random()*.35)
img=base+L[...,None]*np.array([1,1.02,1.1])
img-=age[...,None]*np.array([20,36,62])
img-=np.clip(sp,0,1)[...,None]*np.array([24,38,52])
Image.fromarray(np.clip(img,0,255).astype('uint8')).save(O+'papier.jpg',quality=68,progressive=True)
# --- linnen kaft (tegel)
n=240;y,x=np.mgrid[0:n,0:n]
t=np.sin(x*2*np.pi/4)*5+np.sin(y*2*np.pi/4)*5+rng.normal(0,5,(n,n))
t+=np.repeat(rng.normal(0,3,(n,1)),n,1)+np.repeat(rng.normal(0,3,(1,n)),n,0)
c=np.array([178,76,44],float)+t[...,None]
Image.fromarray(np.clip(c,0,255).astype('uint8')).save(O+'linnen.jpg',quality=70)
# --- ruwe verfrand om de foto
n=480;y,x=np.mgrid[0:n,0:n]
q=22;dx=np.maximum(np.abs(x-n/2)-(n/2-70),0);dy=np.maximum(np.abs(y-n/2)-(n/2-70),0)
dist=70-np.hypot(dx,dy)
dist+=noise(n,n,80)*22+noise(n,n,26)*8+noise(n,n,7)*4
a=np.clip((dist-q)/20,0,1);a=a*a*(3-2*a)
m=np.zeros((n,n,4),'uint8');m[...,3]=(a*255).astype('uint8')
Image.fromarray(m).save(O+'rand.png',optimize=True)
# --- tekeningen
for w in ('poes','hond','trein'):
    im=Image.open(w+'.png').convert('RGB')
    if w=='trein':
        s=1024/480;z=1.11;fx,fy=405*s,255*s
        im=im.transform((1024,1024),Image.AFFINE,(1/z,0,fx-fx/z,0,1/z,fy-fy/z),Image.BICUBIC,fillcolor=(255,255,255))
    v=np.asarray(im.resize((800,800),Image.LANCZOS),float)
    v=np.clip(v/247*255,0,255)
    g=np.mgrid[0:800,0:800];ed=np.minimum(np.minimum(g[0],799-g[0]),np.minimum(g[1],799-g[1]))
    k=np.clip(ed/50,0,1)[...,None];v=255-(255-v)*k
    Image.fromarray(v.astype('uint8')).save(O+w+'-tek1.jpg',quality=80,progressive=True)
d=Image.open(O+'trein-tek1.jpg').resize((480,480));p=Image.open('/home/user/wijs-en-zeg-repo/img/trein-a.jpg')
s=Image.new('RGB',(1440,560));s.paste(Image.blend(d,p,.5),(0,0));s.paste(Image.open(O+'papier.jpg').resize((299,560)),(490,0));s.paste(Image.open(O+'linnen.jpg'),(800,0))
r=Image.open(O+'rand.png').resize((380,380));b=Image.new('RGB',(380,380),(246,236,216));b.paste(p.resize((380,380)),(0,0),r.split()[3]);s.paste(b,(1050,0));s.save('art.jpg')
