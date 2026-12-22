import cv2,numpy as np,subprocess
D=cv2.imread('/home/user/wijs-en-zeg-repo/proef/img/trein-tek1.jpg').astype(np.float32)
M=cv2.imread('trein-mask.png',0);A=cv2.GaussianBlur(cv2.erode(M,np.ones((3,3))).astype(np.float32)/255,(0,0),.8)
O=800;FPS=24;T=3.7;n=int(FPS*T);VX,VY=735.,478.
Y0,X0=np.mgrid[0:O,0:O].astype(np.float32)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# trein met lampen aan
L=D.copy()
def glow(cx,cy,r,k,col):
    global L
    g=(np.exp(-((X0-cx)**2+(Y0-cy)**2)/(2*r*r))*k)[...,None];L=L*(1-g)+np.array(col,np.float32)*g
for cx,cy,r in((206,468,17),(450,470,17),(340,215,12)):glow(cx,cy,r*2.1,.55,(120,232,255));glow(cx,cy,r*.75,1,(225,252,255))
out=[]
for i in range(n):
    t=i/FPS
    env=float(ss(.1,.6,t)*(1-ss(T-.7,T-.1,t)))
    s=1+.135*float(ss(.15,2.1,t)*(1-ss(2.45,T-.06,t)))
    f=2*np.pi*3.6
    rot=np.deg2rad(.45*np.sin(f*t*.5)*env);dy=2.6*abs(np.sin(f*t*.5))*env
    # achtergrond met gras dat meewaait
    gx=np.zeros_like(X0)
    for cx,cy,rx,ry in((90,650,70,45),(720,560,55,45),(690,640,60,30),(650,700,55,35),(570,755,45,30)):
        gx+=np.exp(-((X0-cx)/rx)**2-((Y0-cy)/ry)**2)*ss(cy+ry*.8,cy-ry,Y0)
    B=cv2.remap(D,(X0-gx*(7*np.sin(t*5.2)+6)*env).astype(np.float32),Y0,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(255,255,255))
    X=VX+(X0-VX)/s;Y=VY+(Y0-VY)/s+dy
    cx,cy=335.,640.;dx,dyy=X-cx,Y-cy;X=cx+dx*np.cos(rot)+dyy*np.sin(rot);Y=cy-dx*np.sin(rot)+dyy*np.cos(rot)
    X=X.astype(np.float32);Y=Y.astype(np.float32)
    lamp=env
    Tn=cv2.remap(D*(1-lamp)+L*lamp,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(255,255,255))
    a=cv2.remap(A,X,Y,cv2.INTER_LINEAR)[...,None]
    k=min(1,env*4+ (s-1)*40)
    im=B*(1-a*k)+Tn*a*k
    # wegwaaiend randje van de tekening houden
    ed=np.minimum(np.minimum(X0,799-X0),np.minimum(Y0,799-Y0));e=np.clip(ed/50,0,1)[...,None];im=255-(255-im)*e
    out.append(np.clip(im,0,255).astype(np.uint8))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','800x800','-r',str(FPS),'-i','-','-vf','scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','25','-preset','slow','-movflags','+faststart','-an','trein-lev.mp4'],stdin=subprocess.PIPE)
for q in out:p.stdin.write(q.tobytes())
p.stdin.close();p.wait()
ix=[0,6,14,24,36,50,62,70,78,n-1]
cv2.imwrite('trein-lev.jpg',np.vstack([np.hstack([cv2.resize(out[j],(400,400),interpolation=cv2.INTER_AREA) for j in ix[a:a+5]]) for a in (0,5)]))
