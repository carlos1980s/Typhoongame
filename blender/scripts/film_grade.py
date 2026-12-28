import cv2,numpy as np,subprocess,math
W,H=1280,720;R=np.random.default_rng(1);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vg=1-.34*np.clip(np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2))-.45,0,1)**1.5
G=[R.normal(0,1,(H//2,W//2)).astype(np.float32) for _ in range(6)];G=[cv2.GaussianBlur(cv2.resize(g,(W,H)),(0,0),.8)*2.0 for g in G]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i','mix.wav','-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p','-profile:v','high','-level','4.0','-movflags','+faststart','-c:a','aac','-b:a','128k','-shortest','/home/claude/typhoongame/www/film/dive.mp4'],stdin=subprocess.PIPE)
shots=[('int',64,(1.02,1.0,.985),1.10),('sea',96,(1.03,1.0,.97),1.16),('under',84,(1.02,1.0,.98),1.12)];n=0;tot=244
for s,N,tint,con in shots:
    for i in range(N):
        a=cv2.resize(cv2.imread(f'{s}_{i:04d}.png'),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
        if s=='int':g_=a.mean(2,keepdims=True);a=g_+(a-g_)*.84
        if s=='under':                                              # sunlight shafts: smear the bright surface away from the sun
            m=np.clip(a.mean(2)-.52,0,1)*2;m=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA);c=(W//8+20,-60);acc=np.zeros_like(m);k=1.0
            for q in range(26):
                z=1+q*.055;M=np.float32([[z,0,c[0]*(1-z)],[0,z,c[1]*(1-z)]]);acc+=cv2.warpAffine(m,M,(W//4,H//4))*k;k*=.93
            acc=cv2.GaussianBlur(acc/9,(0,0),2.5);a+=cv2.resize(acc,(W,H))[...,None]*np.float32([.95,.90,.55])*.34
        b=cv2.GaussianBlur(cv2.resize(np.clip(a-.72,0,1),(W//4,H//4)),(0,0),7);a+=cv2.resize(b,(W,H))*.55
        a=np.clip(a,0,1);a=np.clip((a-.5)*con+.485,0,1)*np.float32(tint[::-1])*vg[...,None];f=1.0
        if n<8:f=n/8
        if n>tot-16:f=(tot-n)/16
        if s!='int' and i<2:f*=.75
        o=np.clip(a*255*f+G[n%6][...,None]*f,0,255).astype(np.uint8);b_=(H-int(W/2.0))//2;o[:b_]=0;o[-b_:]=0;p.stdin.write(o.tobytes());n+=1
        if n in(20,55,75,150,185,232):cv2.imwrite(f'g_{n}.jpg',cv2.resize(o,(640,360),interpolation=cv2.INTER_AREA))
p.stdin.close();p.wait();print(n)
