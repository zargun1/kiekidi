import cv2,numpy as np,subprocess
D=cv2.imread('/home/user/wijs-en-zeg-repo/proef/img/hond-tek1.jpg').astype(np.float32)
O=800;FPS=30;T=3.6;n=int(FPS*T)
Y0,X0=np.mgrid[0:O,0:O].astype(np.float32)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def puls(t,t0,op,neer): # snel open, rustig dicht
    return float(np.exp(-((t-t0)/(op if t<t0 else neer))**2))
B1,B2=1.26,1.66   # hier blaft het geluid (start op 1.2 s)
out=[]
for i in range(n):
    t=i/FPS
    env=float(ss(0,.25,t)*(1-ss(T-.55,T-.08,t)))
    bl=puls(t,B1+.02,.07,.13)+puls(t,B2+.02,.07,.15)
    voor=puls(t,B1-.17,.1,.09)*.8+puls(t,B2-.14,.07,.07)*.5   # even inhouden voor de blaf
    schuin=float(ss(.15,.5,t)*(1-ss(.75,1.08,t)))+.7*float(ss(2.1,2.45,t)*(1-ss(2.75,3.2,t)))*-1
    X,Y=X0.copy(),Y0.copy()
    # lijf veert mee
    s=1+.014*bl-.012*voor+.004*np.sin(t*5)*env
    Y=np.where(Y<735,735+(Y-735)/s,Y)
    # staart
    snel=2*np.pi*3.1
    th=np.deg2rad((-15+19*np.sin(snel*t))*env)
    ww=ss(583,632,X)*(1-ss(70,125,np.abs(Y-598)))*(1-ss(735,790,X))
    a=-th*ww;dx,dy=X-586,Y-602;X=586+dx*np.cos(a)-dy*np.sin(a);Y=602+dx*np.sin(a)+dy*np.cos(a)
    # kop: scheef, omhoog bij de blaf
    wh=1-ss(255,395,Y)
    ph=np.deg2rad(6*schuin+2.2*(puls(t,B1,.1,.2)-puls(t,B2,.1,.2)))
    a=-ph*wh;dx,dy=X-395,Y-345;X=395+dx*np.cos(a)-dy*np.sin(a);Y=345+dx*np.sin(a)+dy*np.cos(a)
    Y=Y+wh*(15*bl-9*voor)
    # oren wapperen na
    e=puls(t,B1+.07,.08,.14)+puls(t,B2+.07,.08,.16)
    for ex,sg in((302,-1),(490,1)):
        w=np.exp(-((X-ex)/30)**2-((Y-225)/42)**2);X=X-sg*11*e*w;Y=Y+13*e*w
    # bek open
    o=34*min(1,bl)-0*voor
    y=Y;m0,m1,m2=254.,301.,395.
    src=np.where(y<m0,y,np.where(y<m1+o,m0+(y-m0)*(m1-m0)/(m1-m0+o),m1+(y-m1-o)*(m2-m1)/(m2-m1-o)));src=np.where(y>m2,y,src)
    wx=1-ss(26,92,np.abs(X-392));Y=y+(src-y)*wx
    # ogen: knipperen, en even dichtknijpen bij de blaf
    kn=puls(t,.22,.06,.06)+puls(t,2.35,.06,.07)+.35*min(1,bl)
    for ex,ey in((357,170),(432,172)):
        w=np.exp(-(((X-ex)/17)**4)-((Y-ey)/15)**2);Y=Y+(Y-ey)*3.6*min(1,kn)*w
    im=cv2.remap(D,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(255,255,255))
    out.append(np.clip(im,0,255).astype(np.uint8))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','800x800','-r',str(FPS),'-i','-','-vf','scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','24','-preset','slow','-movflags','+faststart','-an','hond-lev.mp4'],stdin=subprocess.PIPE)
for q in out:p.stdin.write(q.tobytes())
p.stdin.close();p.wait()
ix=[0,7,14,18,33,38,40,44,50,52,76,n-1]
cv2.imwrite('hond-lev.jpg',np.vstack([np.hstack([cv2.resize(out[j],(400,400),interpolation=cv2.INTER_AREA) for j in ix[a:a+6]]) for a in (0,6)]))
