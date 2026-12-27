# Paints the hull and plating textures (base colour, normal, roughness)
import numpy as np, cv2, os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')
rng=np.random.default_rng(941)
def noise(h,w,cy,cx,oct=4,tile=True):
    out=np.zeros((h,w),np.float32);a=1;t=0
    for o in range(oct):
        g=rng.random((max(2,cy*2**o),max(2,cx*2**o))).astype(np.float32)
        g=np.pad(g,2,mode='wrap')
        ys=(np.arange(h)+.5)/h*(g.shape[0]-4)+1.5; xs=(np.arange(w)+.5)/w*(g.shape[1]-4)+1.5
        mx,my=np.meshgrid(xs.astype(np.float32),ys.astype(np.float32))
        out+=a*cv2.remap(g,mx,my,cv2.INTER_CUBIC);t+=a;a*=.5
    return np.clip(out/t,0,1)
def normal(hgt,s):
    dx=(np.roll(hgt,-1,1)-np.roll(hgt,1,1))*s; dy=(np.roll(hgt,-1,0)-np.roll(hgt,1,0))*s
    n=np.dstack([-dx,dy,np.ones_like(hgt)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    return ((n*.5+.5)*255).astype(np.uint8)
def tiles(h,w,th,tw,gap=1):
    """offset brick pattern of rubber anechoic tiles -> seam mask, per-tile random"""
    y=np.arange(h)[:,None];x=np.arange(w)[None,:]
    r=(y//th);xx=x+(r%2)*(tw//2)
    seam=((y%th)<gap)|((xx%tw)<gap)
    c=(xx//tw)%(w//tw)
    R=rng.random((h//th+1,w//tw+1)).astype(np.float32)
    return seam.astype(np.float32),R[np.broadcast_to(r,(h,w)),np.broadcast_to(c,(h,w))]
def save(n,rgb,q=88): cv2.imwrite(f'{D}/{n}.jpg',rgb[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,q])
def orm(rough): return (np.dstack([np.ones_like(rough),rough,np.zeros_like(rough)]).clip(0,1)*255).astype(np.uint8)

# ---------- hull : u = bow->stern (175 m), v = deck centreline -> keel (half girth)
H,W=1024,4096
seam,r=tiles(H,W,32,32,1)
big=noise(H,W,3,10,5);fine=noise(H,W,64,256,3);streak=cv2.GaussianBlur(noise(H,W,6,700,2),(3,151),0)
v=np.linspace(0,1,H,dtype=np.float32)[:,None]*np.ones((1,W),np.float32)
wl=.36+.008*(big-.5)                         # waterline
top=np.array([35,36,37],np.float32);bot=np.array([62,30,25],np.float32)          # black rubber over red-brown antifouling, as in the photographs
k=1/(1+np.exp(-(v-wl)*160))[...,None]
col=top*(1-k)+bot*k
sheen=np.clip((noise(H,W,5,26,4)-.5)*2.2,0,1)[...,None]*(1-k);col=col*(1-.55*sheen)+np.array([66,58,48],np.float32)*.55*sheen
col*=(.90+.16*r+.45*(big-.5)+.22*(fine-.5))[...,None]
band=np.exp(-((v-wl)/.018)**2)*(.35+.65*fine)         # salt + weed at the waterline
col=col*(1-.55*band[...,None])+np.array([92,92,82],np.float32)*(.55*band[...,None])
salt=.45*np.clip((streak-.60)*7,0,1)*np.clip(1-np.abs(v-.24)/.14,0,1)
col=col*(1-.35*salt[...,None])+np.array([96,97,95],np.float32)*(.35*salt[...,None])
miss=((r>.994)&(v>.12)).astype(np.float32)            # lost tiles show the steel underneath
col=col*(1-miss[...,None]*.8)+np.array([96,74,60],np.float32)*miss[...,None]*.8
hgt=np.ones((H,W),np.float32)*.6+.12*(r-.5)+.1*(fine-.5)-.45*seam-.5*miss
dark=np.zeros((H,W),np.uint8);X=lambda m:int(m/175*W)
for row,(a,b,st,ln) in {.185:(26,146,1.55,.85)}.items():   # limber holes
    for m in np.arange(a,b,st): cv2.rectangle(dark,(X(m),int(row*H)),(X(m+ln),int(row*H)+7),255,-1)
for i in range(3):                                     # torpedo tube shutters
    y=int((.33+.055*i)*H); cv2.rectangle(dark,(X(6.5),y),(X(10.5),y+26),255,2)
for m in (18,46,80,112,136): cv2.line(dark,(X(m),0),(X(m),H),150,1)
for y in (.56,.8): cv2.line(dark,(X(16),int(y*H)),(X(142),int(y*H)),130,1)
d=dark.astype(np.float32)/255
rust=cv2.GaussianBlur(np.roll(d,22,0),(5,61),0)*np.clip(streak*1.8-.5,0,1)
col=col*(1-.8*rust[...,None])+np.array([112,68,42],np.float32)*(.8*rust[...,None])
col*=(1-.85*d)[...,None];hgt-=1.1*d
col*=(1-.17*seam)[...,None]
for y,th in((.352,3),(.372,2)):cv2.line(col,(X(7),int(y*H)),(X(150),int(y*H)),(158,158,150),th)      # painted waterlines
for m in(38,74,118):cv2.rectangle(col,(X(m),int(.12*H)),(X(m)+7,int(.34*H)),(186,186,178),-1)                 # white frame marks
for m in (30,132):                                     # draught marks
    for j in range(9):
        y=int((.33+.028*j)*H);cv2.rectangle(col,(X(m),y),(X(m)+(16 if j%2 else 26),y+4),(196,196,186),-1)
save('hull_color',col.clip(0,255).astype(np.uint8));save('hull_normal',normal(cv2.GaussianBlur(hgt,(3,3),0),2.2),90)
save('hull_orm',cv2.resize(orm(.62+.16*(r-.5)+.2*(big-.5)+.2*band+.15*rust-.12*salt),(2048,512)),82)

# ---------- plating : tiling 12 m square, for sail, casing, fins
S=1024;seam,r=tiles(S,S,64,64,2)
big=noise(S,S,4,4,5);fine=noise(S,S,64,64,3);streak=cv2.GaussianBlur(noise(S,S,4,128,2),(3,121),0,borderType=cv2.BORDER_REFLECT)
sh=np.clip((noise(S,S,3,3,4)-.5)*2,0,1)[...,None];col=(np.array([36,37,38],np.float32)*(1-.5*sh)+np.array([64,57,48],np.float32)*.5*sh)*(.90+.15*r+.42*(big-.5)+.22*(fine-.5))[...,None]
s=np.clip((streak-.6)*5,0,1)[...,None]*.13;col=col*(1-s)+np.array([96,96,92],np.float32)*s
col*=(1-.17*seam)[...,None]
save('plate_color',col.clip(0,255).astype(np.uint8))
save('plate_normal',normal(cv2.GaussianBlur(.6+.1*(r-.5)+.1*(fine-.5)-.45*seam,(3,3),0),2.0),90)
save('plate_orm',cv2.resize(orm(.6+.16*(r-.5)+.2*(big-.5)),(512,512)),82)

# ---------- missile deck : u = 143 m along, v = 18.4 m across (hatch diamonds, grooves and slots as on the real boats)
H,W=640,4096;px=W/143.;py=H/18.4;seam,r=tiles(H,W,36,58,1);big=noise(H,W,3,18,5);fine=noise(H,W,64,400,3);sh=np.clip((noise(H,W,3,20,4)-.5)*2.2,0,1)[...,None]
col=(np.array([34,35,36],np.float32)*(1-.5*sh)+np.array([70,62,51],np.float32)*.5*sh)*(.90+.16*r+.45*(big-.5)+.22*(fine-.5))[...,None]
hgt=np.ones((H,W),np.float32)*.6+.10*(r-.5)+.08*(fine-.5)-.30*seam
ln=np.zeros((H,W),np.uint8);wh=np.zeros((H,W),np.uint8);md=np.zeros((H,W),np.uint8);cy=H/2;U=lambda s:(s-9)*px;PT=lambda s,x:(int(U(s)),int(cy+x*py))
for x in(-3.05,3.05):cv2.line(ln,PT(22,x),PT(88,x),255,5);cv2.line(ln,PT(22,x+.16),PT(88,x+.16),190,2)
for x in(-6.9,6.9):
    for q in np.arange(16,146,1.35):cv2.rectangle(ln,PT(q,x-.10),PT(q+.72,x+.10),255,-1)
for i in range(11):                                    # double seams between the lids, swelling to a diamond at the centreline
    s=28.32+i*5.35
    for sg in(-1,1):
        P=[]
        for x in np.linspace(-8.4,8.4,90):
            d=1.55*max(0,1-abs(x)/2.9)**1.25+.34+.06*np.sin(x*2.2);P.append(PT(s+sg*d,x))
        cv2.polylines(ln,[np.array(P,np.int32)],False,235,3)
    cv2.line(ln,PT(s+1.9,0),PT(s+3.45,0),210,3)
    for x in(-.62,.62):cv2.rectangle(ln,PT(s-.22,x-.26),PT(s+.12,x+.26),255,-1);cv2.rectangle(wh,PT(s-.02,x-.03),PT(s+.02,x+.03),160,-1)
    for x,yy in((-1.75,.5),(1.75,-.5),(-1.6,-.55),(1.6,.55),(-5.1,0),(5.1,0)):cv2.ellipse(ln,PT(s+yy,x),(int(.42*px),int(.30*py)),0,0,360,200,2)
    for x in(-6.3,6.3):
        for q in range(4):cv2.rectangle(wh,PT(s-.3+q*.16,x-.10-.05*q),PT(s-.26+q*.16,x+.10),150,-1)
for q in(20.5,23.2,90,97,118,126,134):
    cv2.line(ln,PT(q,-8.4),PT(q,8.4),170,2)
for q,x in((24.4,1.9),(24.4,-1.9),(26,0),(129,2.4),(129,-2.4)):cv2.rectangle(wh,PT(q-.42,x-.34),PT(q+.42,x+.34),185,3)
cv2.circle(wh,PT(34.0,-6.0),int(.8*px),0,3)
for q in(47,81,120):
    for x0,x1 in((-8.6,-7.4),(7.4,8.6)):cv2.line(wh,PT(q,x0),PT(q,x1),190,4)
l=ln.astype(np.float32)/255;l=cv2.GaussianBlur(l,(3,3),0);w_=cv2.GaussianBlur(wh,(3,3),0).astype(np.float32)[...,None]/255*np.clip(.35+fine*1.1,0,1)[...,None]
rust=cv2.GaussianBlur(l,(31,31),0)*np.clip((noise(H,W,16,110,3)-.52)*6,0,1);col=col*(1-.7*rust[...,None])+np.array([96,60,38],np.float32)*.7*rust[...,None]
edge=np.clip(cv2.GaussianBlur(l,(9,9),0)-l,0,1)[...,None];col+=edge*34*fine[...,None]
col*=(1-.88*l)[...,None]*(1-.16*seam)[...,None];col=col*(1-w_)+np.array([190,190,182],np.float32)*w_;hgt-=.95*l
save('deck_color',col.clip(0,255).astype(np.uint8),90);save('deck_normal',normal(cv2.GaussianBlur(hgt,(3,3),0),2.2),90);save('deck_orm',cv2.resize(orm(.58+.16*(r-.5)+.22*(big-.5)+.2*l),(2048,320)),82)
