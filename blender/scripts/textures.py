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
top=np.array([74,80,84],np.float32);bot=np.array([66,58,54],np.float32)
k=1/(1+np.exp(-(v-wl)*160))[...,None]
col=top*(1-k)+bot*k
col*=(.93+.09*r+.38*(big-.5)+.16*(fine-.5))[...,None]
band=np.exp(-((v-wl)/.018)**2)*(.35+.65*fine)         # salt + weed at the waterline
col=col*(1-.55*band[...,None])+np.array([128,132,118],np.float32)*(.55*band[...,None])
salt=np.clip((streak-.52)*7,0,1)*np.clip(1-np.abs(v-.24)/.14,0,1)
col=col*(1-.35*salt[...,None])+np.array([150,154,152],np.float32)*(.35*salt[...,None])
miss=((r>.994)&(v>.12)).astype(np.float32)            # lost tiles show the steel underneath
col=col*(1-miss[...,None]*.8)+np.array([96,74,60],np.float32)*miss[...,None]*.8
hgt=np.ones((H,W),np.float32)*.6+.12*(r-.5)+.1*(fine-.5)-.45*seam-.5*miss
dark=np.zeros((H,W),np.uint8);X=lambda m:int(m/175*W)
for row,(a,b,st,ln) in {.265:(20,138,3.1,1.7),.30:(34,122,3.1,1.7)}.items():   # limber holes
    for m in np.arange(a,b,st): cv2.rectangle(dark,(X(m),int(row*H)),(X(m+ln),int(row*H)+9),255,-1)
for i in range(3):                                     # torpedo tube shutters
    y=int((.33+.055*i)*H); cv2.rectangle(dark,(X(6.5),y),(X(10.5),y+26),255,2)
for m in (18,46,80,112,136): cv2.line(dark,(X(m),0),(X(m),H),150,1)
for y in (.2,.56,.8): cv2.line(dark,(X(16),int(y*H)),(X(142),int(y*H)),130,1)
d=dark.astype(np.float32)/255
rust=cv2.GaussianBlur(np.roll(d,22,0),(5,61),0)*np.clip(streak*1.8-.5,0,1)
col=col*(1-.8*rust[...,None])+np.array([112,68,42],np.float32)*(.8*rust[...,None])
col*=(1-.85*d)[...,None];hgt-=1.1*d
col*=(1-.17*seam)[...,None]
for m in (30,132):                                     # draught marks
    for j in range(9):
        y=int((.33+.028*j)*H);cv2.rectangle(col,(X(m),y),(X(m)+(16 if j%2 else 26),y+4),(196,196,186),-1)
save('hull_color',col.clip(0,255).astype(np.uint8));save('hull_normal',normal(cv2.GaussianBlur(hgt,(3,3),0),2.2),90)
save('hull_orm',cv2.resize(orm(.62+.16*(r-.5)+.2*(big-.5)+.2*band+.15*rust-.12*salt),(2048,512)),82)

# ---------- plating : tiling 12 m square, for sail, casing, fins
S=1024;seam,r=tiles(S,S,64,64,2)
big=noise(S,S,4,4,5);fine=noise(S,S,64,64,3);streak=cv2.GaussianBlur(noise(S,S,4,128,2),(3,121),0,borderType=cv2.BORDER_REFLECT)
col=np.array([76,82,86],np.float32)*(.93+.08*r+.34*(big-.5)+.16*(fine-.5))[...,None]
s=np.clip((streak-.6)*5,0,1)[...,None]*.16;col=col*(1-s)+np.array([140,142,138],np.float32)*s
col*=(1-.17*seam)[...,None]
save('plate_color',col.clip(0,255).astype(np.uint8))
save('plate_normal',normal(cv2.GaussianBlur(.6+.1*(r-.5)+.1*(fine-.5)-.45*seam,(3,3),0),2.0),90)
save('plate_orm',cv2.resize(orm(.6+.16*(r-.5)+.2*(big-.5)),(512,512)),82)
