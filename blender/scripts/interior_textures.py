# Panel atlas (gauges, switchboards, labels) + tiling lino, paint, wood and fabric for the interior
import numpy as np,cv2,os
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')
R=np.random.default_rng(7);rf=lambda a,b:float(R.uniform(a,b));ri=lambda a,b:int(R.integers(a,b))
def F(s,cy=True):return ImageFont.truetype(f"{D}/{'cyrillic' if cy else 'latin'}.ttf",s)
SS=2;S=2048*SS
im=Image.new('RGB',(S,S),(150,165,150));em=Image.new('RGB',(S,S),(0,0,0));d=ImageDraw.Draw(im);e=ImageDraw.Draw(em)
INK=(24,32,34);IV=(233,227,205);RED=(186,42,26);GR=(142,166,150);DK=(48,58,58)
def txt(x,y,s,sz,c=INK,cy=True,dr=None):(dr or d).text((x,y),s,font=F(int(sz),cy),fill=c,anchor='mm')
def gauge(cx,cy,r,lab,val=None,red=.8,mx=None,face=IV):
    d.ellipse((cx-r*1.12,cy-r*1.12,cx+r*1.12,cy+r*1.12),fill=(22,26,27));d.ellipse((cx-r*1.04,cy-r*1.04,cx+r*1.04,cy+r*1.04),fill=(86,92,92));d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=face)
    e.ellipse((cx-r,cy-r,cx+r,cy+r),fill=tuple(int(q*.13) for q in face));A=lambda v:2.36+4.71*v
    d.arc((cx-r*.92,cy-r*.92,cx+r*.92,cy+r*.92),np.degrees(A(red)),np.degrees(A(1)),fill=RED,width=max(3,int(r*.08)))
    mx=mx or [6,10,16,25,40,60,100][ri(0,7)]
    for i in range(21):
        a=A(i/20);M=i%4==0;q=.74 if M else .82
        d.line((cx+cos(a)*r*.92,cy+sin(a)*r*.92,cx+cos(a)*r*q,cy+sin(a)*r*q),fill=INK,width=max(2,int(r*(.035 if M else .018))))
        if M and r>40:txt(cx+cos(a)*r*.56,cy+sin(a)*r*.56,f'{mx*i/20:g}',r*.24,cy=False)
    txt(cx,cy+r*.62,lab,r*.24);a=A(val if val is not None else rf(.2,.7));c,s=cos(a),sin(a)
    d.polygon([(cx+c*r*.84,cy+s*r*.84),(cx-s*r*.05-c*r*.2,cy+c*r*.05-s*r*.2),(cx+s*r*.05-c*r*.2,cy-c*r*.05-s*r*.2)],fill=(150,30,20));d.ellipse((cx-r*.1,cy-r*.1,cx+r*.1,cy+r*.1),fill=INK)
def lamp(cx,cy,r,c,on):
    d.ellipse((cx-r*1.35,cy-r*1.35,cx+r*1.35,cy+r*1.35),fill=(30,34,34));k=c if on else tuple(int(q*.35) for q in c);d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=k)
    d.ellipse((cx-r*.5,cy-r*.6,cx,cy-r*.1),fill=tuple(min(255,q+70) for q in k))
    if on:e.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
def toggle(cx,cy,r):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(170,172,166),outline=INK,width=3);y=r*1.5*(1 if R.random()<.35 else -1);d.line((cx,cy,cx,cy+y),fill=(30,30,30),width=int(r*.8));d.ellipse((cx-r*.5,cy+y-r*.5,cx+r*.5,cy+y+r*.5),fill=(214,214,206))
def plate(x,y,w,h,s,bg=(20,26,27),c=IV):d.rectangle((x-w/2,y-h/2,x+w/2,y+h/2),fill=bg,outline=(190,190,180),width=2);txt(x,y,s,h*.72,c)
def base(x,y,w,h,c=GR,t=None):
    d.rectangle((x,y,x+w,y+h),fill=(60,72,68));d.rounded_rectangle((x+8,y+8,x+w-8,y+h-8),14,fill=c)
    for a in(x+26,x+w-26):
        for b in(y+26,y+h-26):d.ellipse((a-8,b-8,a+8,b+8),fill=(104,112,106));d.line((a-5,b-3,a+5,b+3),fill=INK,width=3)
    if t:plate(x+w/2,y+36,min(w*.72,len(t)*26+40),40,t)
LAB='НАСОС КЛАПАН ДАВЛЕНИЕ ТЕМП УРОВЕНЬ ПИТАНИЕ НАСОС РЕЗЕРВ ГЛАВНЫЙ ВДУВ ОСУШЕНИЕ ТРЮМ СЕТЬ ВВД ЦГБ РУЛИ ТУРБИНА КОНТУР ПАР'.split()
COL=[(80,220,110),(255,176,60),(230,50,34),(240,236,214)];pick=lambda a:a[ri(0,len(a))]
def cell(i,j,w=1,h=1):q=S//4;return i*q,j*q,w*q,h*q
# row 0 : four switchboards (each 512 px)
for k in range(4):
    x,y,w,h=cell(k,0);base(x,y,w,h,[GR,(168,174,158),GR,(150,160,162)][k],['ПУЛЬТ ВВД','ЭЛЕКТРОСЕТЬ','ОСУШЕНИЕ','ВЕНТИЛЯЦИЯ'][k])
    for a in range(3):gauge(x+190+a*320,y+240,118,pick(['МПа','°C','В','А','м³']))
    for a in range(8):
        lamp(x+120+a*112,y+440,22,pick(COL),R.random()<.6);plate(x+120+a*112,y+494,92,26,pick(LAB)[:6],(205,205,190),INK)
        for b in range(3):toggle(x+120+a*112,y+590+b*140,24);txt(x+120+a*112,y+650+b*140,f'{a+1}{b+1}',24,cy=False)
# row 1 : mimic board (2 wide), breaker cabinet, valve manifold board
x,y,w,h=cell(0,1,2);base(x,y,w,h,(176,182,166),'ГЛАВНЫЙ ЩИТ УПРАВЛЕНИЯ')
P=[(120,300,900,300,(178,44,30)),(900,300,900,640,(178,44,30)),(900,640,1500,640,(178,44,30)),(120,820,1500,820,(38,92,150)),(120,300,120,820,(38,92,150)),(1500,300,1500,820,(60,120,80)),(900,460,1900,460,(60,120,80)),(1900,460,1900,860,(60,120,80)),(500,300,500,820,(178,44,30))]
for a,b,c,q,k in P:d.line((x+a,y+b,x+c,y+q),fill=k,width=20)
for a,b,t in((300,560,'РЕАКТОР 1'),(690,560,'РЕАКТОР 2'),(1220,640,'ТУРБИНА'),(1700,640,'ТГ'),(1220,300,'КОНДЕНС')):
    d.rounded_rectangle((x+a-130,y+b-88,x+a+130,y+b+88),12,fill=(214,214,196),outline=INK,width=6);txt(x+a,y+b-36,t,42);lamp(x+a-50,y+b+34,20,COL[0],1);lamp(x+a+50,y+b+34,20,COL[2],0)
for a in range(26):lamp(x+110+a*73,y+930,17,pick(COL),R.random()<.55)
for a in(1500,1700,1900):gauge(x+a,y+200,84,'МВт')
x,y,w,h=cell(2,1);base(x,y,w,h,(150,160,162),'АВТОМАТЫ')
for a in range(6):
    for b in range(4):
        X,Y=x+130+a*152,y+190+b*205;d.rectangle((X-55,Y-78,X+55,Y+78),fill=(34,38,38));d.rectangle((X-17,Y-50,X+17,Y+14),fill=(12,14,14));d.rectangle((X-13,Y-(46 if R.random()<.75 else 16),X+13,Y-(16 if R.random()<.75 else -12)),fill=(206,206,196));txt(X,Y+50,f'QF{a+b*6+1}',30,IV,False)
x,y,w,h=cell(3,1);base(x,y,w,h,GR,'ГЛАВНЫЙ БАЛЛАСТ')
for a in range(3):
    for b in range(3):gauge(x+190+a*322,y+215+b*285,112,pick(['ЦГБ 1','ЦГБ 2','ЦГБ 3','ВВД','ДИФФ']))
# row 2 : console desk tops x3, clock/gauges sheet
for k in range(3):
    x,y,w,h=cell(k,2);base(x,y,w,h,(72,84,82))
    for a in range(9):
        for b in range(7):
            X,Y=x+110+a*100,y+110+b*112;q=(a*7+b*3+k)%11
            if q<6:
                c=[(210,206,186),(210,206,186),(186,48,32),(96,150,120),(214,160,60),(210,206,186)][q];d.rounded_rectangle((X-38,Y-36,X+38,Y+36),8,fill=(24,28,28));d.rounded_rectangle((X-32,Y-32,X+32,Y+24),7,fill=c);txt(X,Y-3,pick(['ВКЛ','ОТКЛ','ПУСК','СТОП','РЕЖ','К1','К2','А','Б']),26)
                if R.random()<.35:e.rounded_rectangle((X-32,Y-32,X+32,Y+24),7,fill=tuple(int(v*.55) for v in c))
            elif q<9:toggle(X,Y,20)
            else:lamp(X,Y,20,pick(COL),R.random()<.7)
x,y,w,h=cell(3,2);d.rectangle((x,y,x+w,y+h),fill=(24,28,29))
for a in range(4):
    for b in range(4):gauge(x+128+a*256,y+128+b*256,104,['МПа','°C','м','об/мин','В','А','кПа','%'][(a+b*3)%8],red=[.7,.8,.9,.85][a])
# row 3 : station name plates (16 strips), warning signs, posters
x,y,w,h=cell(0,3)
N=['ЦЕНТРАЛЬНЫЙ ПОСТ','РАКЕТНЫЙ ОТСЕК','ЖИЛОЙ ОТСЕК','ТОРПЕДНЫЙ ОТСЕК','ПУЛЬТ ГЭУ','ТУРБИННЫЙ ОТСЕК','АКУСТИКА','РУЛЕВОЙ','ТОРПЕДЫ','РАКЕТЫ','ШТУРМАН','ВЫХОД']
for i,s in enumerate(N):
    Y=y+i*85;d.rectangle((x,Y,x+w,Y+85),fill=(168,34,24) if i in(8,9,11) else (24,58,66));d.rectangle((x+8,Y+8,x+w-8,Y+77),outline=IV,width=4);txt(x+w/2,Y+42,s,62,IV)
x,y,w,h=cell(1,3)                                    # numbers 1..20 for the tubes
for i in range(20):X,Y=x+(i%5)*205,y+(i//5)*256;d.rectangle((X,Y,X+205,Y+256),fill=(226,222,206));d.rectangle((X+8,Y+8,X+197,Y+248),outline=RED,width=7);txt(X+102,Y+128,str(i+1),170,RED,False)
x,y,w,h=cell(2,3)                                    # chart (table top) - invented coastline
d.rectangle((x,y,x+w,y+h),fill=(206,220,214));px=np.array(im.crop((x,y,x+w,y+h)));yy,xx=np.mgrid[0:h,0:w]/w
f=sum(np.sin(xx*a+yy*b+c)/n for n,(a,b,c) in enumerate(((5,3,1),(9,-7,2),(-13,11,.5),(23,17,4),(31,-29,3)),1))
for t,c in((.55,(188,208,206)),(.9,(170,196,198)),(1.35,(224,210,164))):px[f>t]=c
for t in(.2,.55,.9,1.35):px[np.abs(f-t)<.012]=(70,96,100)
im.paste(Image.fromarray(px.astype(np.uint8)),(x,y))
for i in range(1,8):d.line((x+i*128,y,x+i*128,y+h),fill=(120,140,140),width=2);d.line((x,y+i*128,x+w,y+i*128),fill=(120,140,140),width=2)
d.line((x+130,y+880,x+400,y+610,x+690,y+560,x+900,y+190),fill=RED,width=6)
for a,b in((130,880),(400,610),(690,560),(900,190)):d.ellipse((x+a-13,y+b-13,x+a+13,y+b+13),outline=RED,width=5)
x,y,w,h=cell(3,3);q=w//2                              # hazard stripes, tea poster, first aid, notices
d.rectangle((x,y,x+q,y+q),fill=(222,170,40))
for i in range(-4,8):d.polygon([(x+max(0,min(q,i*90)),y),(x+max(0,min(q,i*90+45)),y),(x+max(0,min(q,i*90+45+0)),y+q),(x+max(0,min(q,i*90)),y+q)],fill=INK)
d.rectangle((x+q,y,x+w,y+q),fill=(238,234,222));d.rectangle((x+q+206,y+90,x+q+306,y+422),fill=RED);d.rectangle((x+q+90,y+206,x+q+422,y+306),fill=RED)
d.rectangle((x,y+q,x+q,y+h),fill=(150,34,26));d.polygon([(x+q/2+cos(-pi/2+i*pi/5)*(190 if i%2==0 else 76),y+q*1.42+sin(-pi/2+i*pi/5)*(190 if i%2==0 else 76)) for i in range(10)],fill=(232,190,84));txt(x+q/2,y+h-60,'СЛАВА ФЛОТУ',72,IV)
d.rectangle((x+q,y+q,x+w,y+h),fill=(232,228,210));txt(x+q*1.5,y+q+60,'РАСПОРЯДОК ДНЯ',60,RED)
for i in range(9):d.line((x+q+50,y+q+130+i*40,x+w-50-ri(0,160),y+q+130+i*40),fill=(90,96,96),width=7)
im=im.resize((2048,2048),Image.LANCZOS);em=em.resize((2048,2048),Image.LANCZOS)
n=cv2.resize(R.random((256,256)).astype(np.float32),(2048,2048),interpolation=cv2.INTER_CUBIC)[...,None]
a=np.asarray(im).astype(np.float32)*(.97+.05*n);Image.fromarray(a.clip(0,255).astype(np.uint8)).save(D+'/panel_color.jpg',quality=88);em.resize((1024,1024)).save(D+'/panel_emit.jpg',quality=85)
# ---------- tiling surfaces
rng=R
def noise(N,c,o=4):
    out=np.zeros((N,N),np.float32);A=1;t=0
    for k in range(o):
        m=c*2**k;g=np.pad(rng.random((m,m)).astype(np.float32),2,mode='wrap');q=(np.arange(N)+.5)/N*m+1.5;mx,my=np.meshgrid(q.astype(np.float32),q.astype(np.float32));out+=A*cv2.remap(g,mx,my,cv2.INTER_CUBIC);t+=A;A*=.55
    return out/t
def normal(h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;n=np.dstack([-dx,dy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return ((n*.5+.5)*255).astype(np.uint8)
def sv(n,a,q=86):Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'{D}/{n}.jpg',quality=q)
N=512;b=noise(N,4);f=noise(N,64,3)
sv('paint_color',np.array([214,214,196],np.float32)*(.93+.14*(b-.5)+.08*(f-.5))[...,None]);sv('paint_normal',normal(noise(N,40,2),1.3),90)
y,x=np.mgrid[0:N,0:N]
chk=((x%64<2)|(y%64<2)).astype(np.float32);sv('floor_color',np.array([116,62,46],np.float32)*(.9+.3*(b-.5)+.24*(f-.5)-.32*chk)[...,None]);sv('floor_normal',normal(.5-.4*chk+.12*f,1.6),90)
# diamond tread plate
u=((x+y)%64-32)/32.;v=((x-y)%64-32)/32.;alt=(((x+y)//64+(x-y)//64)%2==0);dm=np.where(alt,(np.abs(u)<.22)&(np.abs(v)<.72),(np.abs(v)<.22)&(np.abs(u)<.72)).astype(np.float32);dm=cv2.GaussianBlur(dm,(5,5),0)
sv('tread_color',np.array([112,120,122],np.float32)*(.72+.34*dm+.4*(b-.5))[...,None]);sv('tread_normal',normal(dm,2.4),90)
g=noise(N,3,3);rings=np.sin((x/N*2*pi*7)+g*9+.6*np.sin(y/N*2*pi)) ;st=cv2.GaussianBlur(rng.random((N,N)).astype(np.float32),(1,41),0);sv('wood_color',np.array([142,86,46],np.float32)*(.86+.12*rings+1.6*(st-.5))[...,None])
w_=((x//4+y//4)%2).astype(np.float32);sv('cloth_color',np.array([150,150,150],np.float32)*(.86+.1*w_+.2*(f-.5))[...,None]);sv('cloth_normal',normal(cv2.GaussianBlur(w_,(3,3),0),1.0),90)
