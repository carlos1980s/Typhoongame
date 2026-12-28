"""Console panels for the control room, laid out after photographs of the real boat.
Every panel is drawn three times over the same layout: paint, relief and lamp light. big parts are returned as elements for real geometry."""
import numpy as np,cv2,os,math,json
from PIL import Image,ImageDraw,ImageFont
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex');N=2048;SS=3;PPM=900*SS;S=N*SS;R=np.random.default_rng(11)
rf=lambda a,b:float(R.uniform(a,b));ri=lambda a,b:int(R.integers(a,b))
im=Image.new('RGB',(S,S),(120,132,134));hm=Image.new('L',(S,S),90);em=Image.new('RGB',(S,S),0);rg=Image.new('L',(S,S),115)
d,h,e,r_=[ImageDraw.Draw(q) for q in(im,hm,em,rg)]
FC={}
class Fo:
    def __init__(s,mm):q=max(6,int(mm/1000*PPM*(2.0 if mm<4 else 1.35)));s.f=[ImageFont.truetype(D+f'/{n}.ttf',q) for n in('cyrillic','latin')]
    def runs(s,t):
        o=[]
        for c in t:
            k=0 if '\u0400'<=c<='\u04ff' else 1
            if o and o[-1][0]==k:o[-1][1]+=c
            else:o.append([k,c])
        return o
    def getlength(s,t):return sum(s.f[k].getlength(c) for k,c in s.runs(t))
F=lambda mm:FC.setdefault(mm,None) or FC.__setitem__(mm,Fo(mm)) or FC[mm]
def put(dr,q,t,f,c,an='mm'):
    x=q[0]-(f.getlength(t)/2 if an[0]=='m' else 0)
    for k,u in f.runs(t):dr.text((x,q[1]),u,font=f.f[k],fill=c,anchor='lm');x+=f.f[k].getlength(u)
INK=(26,32,36);GREY=(141,152,153);PALE=(176,180,172);DK=(96,107,110)
CAP=['ХОД','РУЛИ','ДИФФЕРЕНТ','ГЛУБИНА','ЦГБ','ВВД','ПОМПА','НАСОС','КЛАПАН','СЕТЬ','ПИТАНИЕ','СВЯЗЬ','ПЕРИСКОП','КОНТРОЛЬ','АВАРИЯ','ВЕНТ','УКАЗ','ТРЮМ','КУРС','КРЕН','СКОРОСТЬ','ДАВЛЕНИЕ','РЕЖИМ','ПУСК','СТОП','ГОТОВ']
class Pn:
    def __init__(s,name,x,y,w,hh,col=GREY):
        s.n=name;s.x=x;s.y=y;s.w=w;s.h=hh;s.el=[];s.box(0,0,w,hh,col);s.hb(0,0,w,hh,104);s.hb(.002,.002,w-.004,hh-.004,112)
        for cx in(.014,w-.014):
            for cy in(.014,hh-.014):s.screw(cx,cy)
    def P(s,x,y):return ((s.x+x)*PPM,(s.y+s.h-y)*PPM)
    def bb(s,x,y,w,hh):a=s.P(x,y+hh);b=s.P(x+w,y);return [a[0],a[1],b[0],b[1]]
    def box(s,x,y,w,hh,c,o=None,lw=.0006,rad=0):d.rounded_rectangle(s.bb(x,y,w,hh),rad*PPM,fill=c,outline=o,width=max(1,int(lw*PPM)))
    def hb(s,x,y,w,hh,v,rad=0):h.rounded_rectangle(s.bb(x,y,w,hh),rad*PPM,fill=v)
    def eb(s,x,y,w,hh,c):e.rectangle(s.bb(x,y,w,hh),fill=c)
    def line(s,pts,w=.0008,c=INK):d.line([s.P(*p) for p in pts],fill=c,width=max(1,int(w*PPM)),joint='curve')
    def circ(s,x,y,r,c,v=None,o=None):
        a=s.P(x-r,y+r);b=s.P(x+r,y-r);q=[a[0],a[1],b[0],b[1]]
        if c is not None:d.ellipse(q,fill=c,outline=o,width=2)
        if v is not None:h.ellipse(q,fill=v)
    def txt(s,x,y,t,mm=3,c=INK,an='mm'):put(d,s.P(x,y),t,F(mm),c,an)
    def screw(s,x,y,r=.0052):
        s.circ(x,y,r*1.5,tuple(int(q*.86) for q in GREY),96);s.circ(x,y,r,(150,152,148),124);a=rf(0,3.1);p=[(x-math.cos(a)*r*.8,y-math.sin(a)*r*.8),(x+math.cos(a)*r*.8,y+math.sin(a)*r*.8)];s.line(p,.0014,(48,50,50));h.line([s.P(*q) for q in p],fill=104,width=int(.0014*PPM))
    def frame(s,x,y,w,hh,t=None):
        s.line([(x,y),(x+w,y),(x+w,y+hh),(x,y+hh),(x,y)],.0007)
        if t:
            L=F(2.6).getlength(t)/PPM;s.box(x+w/2-L/2-.004,y+hh-.003,L+.008,.006,GREY);s.txt(x+w/2,y+hh,t,2.6)
    def lamp(s,x,y,w,hh,lit=0,kind=0):
        c=[(172,140,84),(96,74,40),(150,52,34),(214,206,176)][kind];on=[(255,150,40),(255,176,70),(255,64,30),(255,236,190)][kind]
        s.box(x-.0009,y-.0009,w+.0018,hh+.0018,(42,44,42));s.hb(x-.0009,y-.0009,w+.0018,hh+.0018,100);k=rf(.62,.86);s.box(x,y,w,hh,on if lit else tuple(int(q*k) for q in c));s.hb(x,y,w,hh,122)
        if lit:s.eb(x,y,w,hh,on)
        if w>.011:s.line([(x+w*.18,y+hh*.55),(x+w*rf(.5,.85),y+hh*.55)],.0009,(70,48,24) if not lit else (150,80,10))
    def lamps(s,x,y,nx,ny,w=.013,hh=.0065,gx=.0022,gy=.0035,p=.18,kinds=(0,),grp=0):
        for j in range(ny):
            q=x
            for i in range(nx):
                if grp and i and i%grp==0:q+=.008
                s.lamp(q,y+j*(hh+gy),w,hh,R.random()<p,int(R.choice(kinds)));q+=w+gx
    def btns(s,x,y,n,w=.0125,hh=.0085,gx=.0035,col='black',grp=0,ht=.010):
        q=x
        for i in range(n):
            if grp and i and i%grp==0:q+=.009
            c=dict(black=(24,26,27),red=(170,34,24),ivory=(206,186,160),green=(28,110,72),white=(205,205,196))[col];s.box(q-.001,y-.001,w+.002,hh+.002,(60,64,64));s.hb(q-.001,y-.001,w+.002,hh+.002,96);s.box(q,y,w,hh,c);s.hb(q,y,w,hh,150);s.el.append(['btn',round(q+w/2,4),round(y+hh/2,4),w,hh,ht,col]);q+=w+gx
    def lever(s,x,y,t='',a=None,sc=1,n=5):
        a=rf(-.6,.6) if a is None else a;r=.0215*sc
        for i in range(n):b=math.pi*(.12+.76*i/(n-1));s.line([(x+math.cos(b)*r*1.1,y+math.sin(b)*r*1.1),(x+math.cos(b)*r*1.32,y+math.sin(b)*r*1.32)],.0009);s.txt(x+math.cos(b)*r*1.60,y+math.sin(b)*r*1.60,str(i),2.0)
        s.circ(x,y,r*.85,(118,124,122),104)
        if t:s.txt(x,y-r*1.55,t,2.4)
        s.el.append(['lever',x,y,a,sc])
    def knob(s,x,y,r=.011,col='black',t='',mark=1):
        s.circ(x,y,r*1.35,(104,110,108),102)
        if mark:
            for i in range(9):b=-.7+4.54*i/8;s.line([(x+math.cos(b)*r*1.5,y+math.sin(b)*r*1.5),(x+math.cos(b)*r*1.8,y+math.sin(b)*r*1.8)],.0007)
        if t:s.txt(x,y-r*2.5,t,2.2)
        s.el.append(['knob',x,y,r,col])
    def tog(s,x,y,up=1):s.circ(x,y,.006,(160,160,154),120);s.circ(x,y,.0035,(60,60,60),104);s.el.append(['tog',x,y,up])
    def dial(s,x,y,r,face=(226,220,196),t='МПа',mx=100,sq=0,needle=None,geo=1):
        k=needle if needle is not None else rf(.12,.8);s.circ(x,y,r*1.10,(38,40,40),84);s.circ(x,y,r,face,88);n=5 if r>.02 else 4
        for i in range(n*5+1):
            b=math.radians(225-270*i/(n*5));q=i%5==0;s.line([(x+math.cos(b)*r*.90,y+math.sin(b)*r*.90),(x+math.cos(b)*r*(.74 if q else .82),y+math.sin(b)*r*(.74 if q else .82))],(.0016 if q else .0008)*max(.6,r/.05))
            if q and r>.022:s.txt(x+math.cos(b)*r*.58,y+math.sin(b)*r*.58,str(round(mx*i/(n*5))),max(2.0,r*78))
        if r>.03:
            a=s.P(x-r*.93,y+r*.93);b=s.P(x+r*.93,y-r*.93);d.arc([a[0],a[1],b[0],b[1]],-10,45,fill=(178,40,28),width=int(r*.055*PPM))
        s.txt(x,y-r*.42,t,max(2.0,r*82));b=math.radians(225-270*k);s.line([(x-math.cos(b)*r*.2,y-math.sin(b)*r*.2),(x+math.cos(b)*r*.8,y+math.sin(b)*r*.8)],max(.0014,r*.035),(20,22,24));s.circ(x,y,r*.10,(30,32,34),100)
        if geo:s.el.append(['ring',x,y,r])
    def sector(s,x,y,r):
        """round instrument with a fan-shaped window, as on the helm rack"""
        s.circ(x,y,r*1.25,(196,196,186),116);s.circ(x,y,r*1.22,(168,172,166),114)
        for i in range(36):
            b=2*math.pi*i/36;s.line([(x+math.cos(b)*r*1.10,y+math.sin(b)*r*1.10),(x+math.cos(b)*r*1.18,y+math.sin(b)*r*1.18)],.0007)
        pts=[(x+math.cos(b)*r,y+math.sin(b)*r) for b in np.linspace(math.radians(-28),math.radians(208),40)]+[(x-r*.34,y-r*.88),(x+r*.34,y-r*.88)];p=[s.P(*q) for q in pts];d.polygon(p,fill=(120,92,52));h.polygon(p,fill=70)
        for rr,c in((.94,(196,166,108)),(.62,(150,118,70))):p=[s.P(x+math.cos(b)*r*rr,y+math.sin(b)*r*rr) for b in np.linspace(math.radians(-20),math.radians(200),40)];d.polygon(p,fill=c)
        for i in range(23):
            b=math.radians(200-10*i);s.line([(x+math.cos(b)*r*.92,y+math.sin(b)*r*.92),(x+math.cos(b)*r*(.74 if i%2 else .66),y+math.sin(b)*r*(.74 if i%2 else .66))],.0011)
            if i%4==0 and r>.05:s.txt(x+math.cos(b)*r*.54,y+math.sin(b)*r*.54,str(abs(110-i*10)),3)
        b=rf(.7,2.3);s.line([(x,y),(x+math.cos(b)*r*.84,y+math.sin(b)*r*.84)],.0024,(196,54,26));s.circ(x,y,r*.16,(34,36,36),96);s.el.append(['sring',x,y,r*1.25])
    def digits(s,x,y,n=4,hh=.018,txt=None):
        w=n*hh*.72+.006;s.box(x,y,w,hh*1.5,(40,6,5));s.hb(x,y,w,hh*1.5,80);t=txt or ''.join(str(ri(0,10)) for _ in range(n));f=F(hh*1000*.9);q=s.P(x+w/2,y+hh*.75);put(d,q,t,f,(255,70,34));put(e,q,t,f,(255,58,24));return w
    def label(s,x,y,t,mm=2.6,dark=0):
        w=F(mm).getlength(t)/PPM+.008;s.box(x,y,w,mm*.0021,(30,34,36) if dark else (222,218,202));s.hb(x,y,w,mm*.0021,120);s.txt(x+w/2,y+mm*.00105,t,mm,(230,228,214) if dark else INK);return w
    def paper(s,x,y,w,hh,t='ИНСТРУКЦИЯ',red=0):
        s.box(x,y,w,hh,(232,229,214));s.hb(x,y,w,hh,117);s.txt(x+w/2,y+hh-.010,t,3.4,(170,40,30) if red else INK);q=y+hh-.020
        while q>y+.008:
            a=x+.008;b=a+(w-.016)*rf(.55,1);s.line([(a,q),(b,q)],.0009,(110,112,112));q-=.0052
def mimic(p,x0,y0,w,hh,rows,lit=.22,kinds=(0,0,1)):
    """circuit diagram: buses, drops, valves and indicator tabs"""
    ys=[y0+hh*(i+.5)/rows for i in range(rows)]
    for j,y in enumerate(ys):
        x=x0;ends=x0+w*rf(.82,1);p.line([(x0,y),(ends,y)],.0011 if j%2 else .0007)
        while x<ends-.03:
            x+=rf(.013,.030);k=R.random()
            if k<.44:
                p.lamp(x,y-.0045,.0085 if R.random()<.6 else .015,.009,R.random()<lit,int(R.choice(kinds)))
                if R.random()<.5:p.line([(x+.004,y+.006),(x+.004,y+hh/rows*.42)],.0007)
            elif k<.60:p.circ(x,y,.0042,GREY,None,INK);p.line([(x-.003,y-.003),(x+.003,y+.003)],.0007)
            elif k<.72:q=[p.P(x-.005,y+.004),p.P(x+.005,y-.004),p.P(x+.005,y+.004),p.P(x-.005,y-.004)];d.polygon(q,fill=INK)
            elif k<.88 and j<rows-1:p.line([(x,y),(x,ys[j+1])],.0008)
            else:p.box(x,y-.0045,.016,.009,GREY,INK);p.txt(x+.010,y,str(ri(1,40)),2.0)
def ledger(p,x0,x1,y,n,p1=.12):
    """a row of long inscribed windows with push-buttons under it, in blocks"""
    x=x0
    while x<x1-.075:
        k=ri(4,8);w=.0135;W=k*(w+.0018)
        if x+W>x1:break
        p.lamps(x,y+.0125,k,1,w,.0065,.0018,p=p1,kinds=(0,3));p.btns(x+.001,y,k,.0110,.0075,.0043,'black');x+=W+.012
W=.745;C=[.012,.765,1.518];PN={}
def new(n,c,y,hh,col=GREY,w=W):PN[n]=Pn(n,C[c] if c<3 else c,y,w,hh,col);return PN[n]
# ---- boards
p=new('A1',0,.012,.80);p.label(.29,.776,'СИСТЕМА ВВД',3.4,1);mimic(p,.035,.44,.67,.31,12,.26);p.frame(.03,.43,.685,.33);mimic(p,.035,.10,.45,.30,12,.2);p.frame(.03,.095,.46,.315,'НАСОСЫ');p.lamps(.52,.30,8,8,.018,.0075,.003,.0045,.35,(0,0,3));p.frame(.512,.29,.20,.12);p.lamps(.52,.12,8,10,.018,.0075,.003,.0055,.18,(0,1));p.lamps(.035,.045,34,2,.0165,.0075,.0022,.004,.12,(0,1),grp=7)
p=new('A2',0,.822,.80);p.label(.28,.776,'ГЛАВНЫЙ БАЛЛАСТ',3.4,1);p.lamps(.05,.70,14,4,.0165,.008,.0022,.0045,.45,(0,));mimic(p,.33,.655,.37,.105,4,.5)
for g in range(4):
    x=.04+g*.17;p.frame(x-.006,.27,.158,.35,CAP[g*3])
    for i in range(6):
        p.line([(x+.012+i*.024,.285),(x+.012+i*.024,.60)],.0008)
        for j in range(8):
            if R.random()<.78:p.lamp(x+.008+i*.024,.30+j*.036,.0085,.012,R.random()<.42,int(R.choice((0,0,0,3))))
p.lamps(.04,.225,38,2,.0150,.0075,.0022,.0045,.2,(0,1),grp=8)
for i in range(6):p.lever(.09+i*.113,.125,CAP[i+8],None,1.05)
p.lamps(.04,.035,38,1,.0150,.0075,.0022,.0045,.1,(0,3),grp=8)
# ---- rack plates
p=new('A3',1,.012,.80,PALE);p.label(.05,.765,'ИНДИКАТОР ОБСТАНОВКИ',3.2,1);p.lamps(.52,.752,9,2,.016,.0085,.003,.005,.3,(0,2,3));p.box(.112,.235,.52,.44,(70,74,74));p.hb(.112,.235,.52,.44,84);p.el.append(['mon',.3725,.455])
p.frame(.05,.045,.645,.145,'ЯРКОСТЬ                КОНТРАСТ                ФОКУС');[p.knob(.10+i*.075,.110,.0135,'black',CAP[i+10]) for i in range(4)];[p.tog(.42+i*.028,.13,i%3) for i in range(5)];p.btns(.415,.075,8,.0125,.010,.004,'ivory');p.digits(.585,.085,5,.017);[p.lever(.60,.151,'',.3,.6)];p.paper(.66,.30,.07,.30,'№ 4')
p=new('A4',1,.822,.80,PALE);p.sector(.185,.60,.098);p.sector(.52,.60,.098);p.sector(.185,.285,.075);p.dial(.41,.30,.048,t='УЗ',mx=30);p.dial(.56,.30,.048,(28,32,32),t='',mx=10) if 0 else p.dial(.56,.30,.048,t='М',mx=400);p.label(.13,.762,'КУРС',3,1);p.label(.47,.762,'ГЛУБИНА',3,1);p.label(.13,.425,'РУЛИ',3,1);p.lamps(.335,.405,18,1,.0145,.0085,.0032,p=.35,kinds=(0,2,3));p.digits(.655,.27,3,.018);[p.knob(.655+i*.045,.225,.010,'ivory') for i in range(2)]
p.btns(.06,.125,16,.013,.010,.0038,'black',8);p.lamps(.06,.142,16,1,.013,.0065,.0038,p=.3,kinds=(0,),grp=8);[p.tog(.40+i*.026,.135,i%2) for i in range(6)];[p.lever(.10+i*.085,.062,'',None,.7) for i in range(4)];p.btns(.45,.055,10,.0165,.012,.0055,'ivory');p.btns(.59,.128,3,.018,.012,.006,'red');p.paper(.655,.45,.075,.24,'КУРС')
# ---- upper boxes
p=new('U1',1,1.632,.30);[p.dial(.075+i*.115,.205,.044,t=t_,mx=m_) for i,(t_,m_) in enumerate((('МПа',40),('А',600),('В',400),('МПа',25)))]
for g in range(4):
    for j in range(4):
        for i in range(5):p.lamp(.035+g*.115+i*.0185,.045+j*.0165,.0155,.0115,R.random()<.6,1) if (g*7+i+j)%5 else None
p.lamps(.52,.165,9,5,.0185,.010,.0035,.007,.4,(0,2));p.lamps(.52,.05,9,3,.0185,.010,.0035,.007,.25,(3,0));p.btns(.52,.115,9,.0165,.011,.0055,'black');p.btns(.52,.13,0)
p=new('U2',1,1.942,.30);[p.digits(.045+(i%2)*.115,.175-(i//2)*.05,4,.022) for i in range(4)];p.frame(.03,.105,.25,.13,'ОБОРОТЫ  ЛБ / ПБ');[p.digits(.32+(i%2)*.115,.175-(i//2)*.05,4,.022) for i in range(4)];p.frame(.305,.105,.25,.13,'ДАВЛЕНИЕ');p.dial(.645,.17,.062,t='СЕК',mx=60);[p.lever(.075+i*.095,.05,'',None,.72) for i in range(5)];p.lamps(.53,.045,10,2,.0135,.008,.003,.005,.4,(0,2))
# ---- desks
for k,n in enumerate(('D1','D2','D3')):
    p=new(n,2,.012+k*.505,.495)
    if n=='D1':
        for j in range(8):ledger(p,.03,.585,.44-j*.052,0)
        for j in range(3):p.btns(.612,.445-j*.0165,3,.0165,.0115,.0055,'red' if j<2 else 'black')
        for j in range(9):p.btns(.612,.365-j*.026,3,.0165,.0115,.0055,'black') if j not in(3,7) else None
        p.btns(.05,.025,3,.028,.014,.012,'green')
    if n=='D2':
        for j in range(4):ledger(p,.03,.47,.44-j*.052,0)
        p.frame(.03,.03,.45,.215,'ДИСТАНЦИОННОЕ УПРАВЛЕНИЕ');[p.lever(.075+(i%5)*.09,.18-(i//5)*.095,CAP[(i+3)%26],None,1.15) for i in range(10)]
        for j in range(9):p.btns(.51+(j%2)*.008,.435-j*.0185,6,.0170,.0125,.0050,'ivory')
        p.frame(.50,.03,.215,.215,'РУЧНОЙ РЕЖИМ');[p.knob(.545+(i%3)*.062,.185-(i//3)*.075,.0165,'black',CAP[i+14]) for i in range(6)];p.btns(.53,.045,7,.015,.010,.007,'black')
    if n=='D3':
        for i in range(6):p.lever(.07+i*.075,.42,CAP[i+4],None,1.0)
        for i in range(4):p.lever(.07+i*.112,.315,CAP[i+12],None,1.45)
        p.frame(.03,.265,.46,.21);ledger(p,.03,.49,.205,0);ledger(p,.03,.49,.150,0);ledger(p,.03,.49,.095,0);ledger(p,.03,.49,.040,0);p.dial(.57,.41,.050,t='А',mx=60);p.dial(.68,.41,.050,t='В',mx=300)
        for j in range(5):p.lamps(.52,.31-j*.05,9,1,.0175,.0085,.0045,p=.4,kinds=(0,0,2));p.btns(.5215,.294-j*.05,9,.0150,.0095,.0070,'black')
        p.btns(.53,.035,2,.05,.022,.03,'red',ht=.012)
# ---- sixteen instrument faces and small prints
gx,gy=C[2],1.527;PN['G']=dict(x=gx,y=gy,c=.18,r=.080)
g=Pn('G_',gx,gy,W-.02,.727);g.el=[]
UN=['МПа','кгс/см²','А','В','кПа','об/мин','м','°С'];MX=[16,25,40,60,100,160,250,400,600]
for i in range(16):
    x,y=.09+(i%4)*.18,.727-.09-(i//4)*.18;a=g.bb(x-.09,y-.09,.18,.18);d.rectangle(a,fill=(30,33,34));h.rectangle(a,fill=88)
    g.dial(x,y,.080,[(228,224,204),(214,224,214),(224,214,184)][i%3],UN[i%8],MX[(i*5)%9],geo=0)
m=Pn('M',C[0],1.632,W,.63,(108,120,122));m.el=[];PN['M']=m
for i,t in enumerate(('РУЛЕВОЙ ПОСТ','ПОГРУЖЕНИЕ','АКУСТИКА','ОРУЖИЕ','РАКЕТЫ','ШТУРМАН')):
    c_=(24,58,70) if i not in(3,4) else (150,30,22);m.box(.01+(i%2)*.365,.575-(i//2)*.048,.36,.044,c_);m.txt(.19+(i%2)*.365,.597-(i//2)*.048,t,17,(232,228,212))
m.paper(.01,.255,.17,.215,'РАСПИСАНИЕ',1);m.paper(.19,.255,.17,.215,'ИНСТРУКЦИЯ');m.paper(.37,.255,.17,.215,'ТАБЛИЦА ПОПРАВОК')
for i in range(6):                                   # wall calendar
    X_=.55+(i%2)*.09;Y_=.400-(i//2)*.072;m.box(X_,Y_,.086,.068,(236,234,226));m.txt(X_+.043,Y_+.060,('ОКТЯБРЬ','НОЯБРЬ','ДЕКАБРЬ','ЯНВАРЬ','ФЕВРАЛЬ','МАРТ')[i],3.2,(170,40,30))
    for q in range(28):m.txt(X_+.008+(q%7)*.0117,Y_+.046-(q//7)*.0115,str(q+1),2.4,(170,40,30) if q%7>4 else INK)
b=m.bb(.01,.01,.24,.235);d.rectangle(b,fill=(206,206,196));h.rectangle(b,fill=112)   # perforated ceiling tile
for i in range(16):
    for j in range(16):m.circ(.0225+i*.0142,.022+j*.0142,.0036,(70,72,70),60)
b=m.bb(.26,.01,.24,.235);d.rectangle(b,fill=(170,176,172))                             # louvred door
for j in range(9):m.box(.29,.035+j*.021,.18,.012,(58,64,64));m.hb(.29,.035+j*.021,.18,.012,60);m.box(.29,.044+j*.021,.18,.004,(196,200,196));m.hb(.29,.044+j*.021,.18,.004,150)
m.box(.51,.10,.22,.145,(200,196,176));m.lamps(.53,.21,8,2,.0165,.0085,.004,.005,.5,(0,2,3));[m.dial(.565+i*.055,.16,.022,geo=0) for i in range(3)];m.lamps(.53,.112,8,1,.0165,.0085,.004,p=.4)
m.box(.51,.01,.22,.082,(38,42,42));m.digits(.525,.03,6,.030);m.lamps(.67,.03,3,3,.012,.010,.004,.006,.5,(0,2))
# ================================================================ finish: relief to normals, shaded paint, wear
A=np.asarray(im).astype(np.float32);H=np.asarray(hm).astype(np.float32);sz=(N*2,N*2)
A=cv2.resize(A,sz,interpolation=cv2.INTER_AREA);H=cv2.GaussianBlur(cv2.resize(H,sz,interpolation=cv2.INTER_AREA),(0,0),.9);n=N*2
ao=np.ones((n,n),np.float32)
for s_,k in((3,.010),(8,.012),(22,.009)):ao-=np.clip(cv2.GaussianBlur(H,(0,0),s_)-H,0,60)*k
sh=np.clip((cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3))*.0045,-.30,.34)        # light falls from above
def nz(c,o=3):
    q=np.zeros((n,n),np.float32)
    for i in range(o):q+=cv2.resize(R.standard_normal((c*2**i,c*2**i)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC)*.5**i
    return q
grime=np.clip(cv2.GaussianBlur(np.abs(cv2.Laplacian(H,cv2.CV_32F)),(0,0),5)*.030,0,.12)
mot=1+.016*nz(14)+.012*nz(120,2)+.010*R.standard_normal((n,n)).astype(np.float32)
A=A*(np.clip(ao,.42,1.05)*(1+sh)*mot*(1-grime))[...,None];sc=np.zeros((n,n),np.float32)
for _ in range(520):
    x,y=R.integers(0,n,2);a_=rf(0,6.3);L=rf(8,60);cv2.line(sc,(int(x),int(y)),(int(x+math.cos(a_)*L),int(y+math.sin(a_)*L)),rf(.2,.8),1,cv2.LINE_AA)
A=A*(1-.12*sc[...,None])+210*.12*sc[...,None];A=cv2.resize(np.clip(A,0,255),(N,N),interpolation=cv2.INTER_AREA);A=np.clip(A+.35*(A-cv2.GaussianBlur(A,(0,0),1.0)),0,255)
cv2.imwrite(D+'/cons_color.jpg',A[:,:,::-1].astype(np.uint8),[1,88])
gxn=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3)/8;gyn=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)/8;V=np.stack([-gxn*.16,gyn*.16,np.ones_like(H)],-1);V=cv2.resize(V,(N,N),interpolation=cv2.INTER_AREA);V/=np.linalg.norm(V,axis=2,keepdims=True);cv2.imwrite(D+'/cons_normal.jpg',((V[:,:,::-1]*.5+.5)*255).astype(np.uint8),[1,86,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
E=np.asarray(em.resize((N//2,N//2),Image.BOX)).astype(np.float32);E=np.clip(E*1.15+cv2.GaussianBlur(E,(0,0),2.2)*.55,0,255);cv2.imwrite(D+'/cons_emit.jpg',E[:,:,::-1].astype(np.uint8),[1,86])
T=N/900;uv=lambda x,y,w,hh:[x/T,1-(y+hh)/T,(x+w)/T,1-y/T]
out={k:dict(uv=uv(q.x,q.y,q.w,q.h),w=q.w,h=q.h,el=q.el) for k,q in PN.items() if k!='G'};out['G']=dict(x=gx/T,y=1-gy/T,c=.18/T,r=.080/T)
M_=lambda x,y,w,hh:uv(m.x+x,m.y+m.h-y-hh,w,hh)
out['sign']=[M_(.01+(i%2)*.365,.575-(i//2)*.048,.36,.044) for i in range(6)];out['paper']=[M_(.01+.18*i,.255,.17,.215) for i in range(3)];out['cal']=M_(.55,.256,.176,.212);out['perf']=M_(.01,.01,.24,.235);out['louv']=M_(.26,.01,.24,.235);out['jbox']=M_(.51,.10,.22,.145);out['dig']=M_(.51,.01,.22,.082)
json.dump(out,open(D+'/panels.json','w'));print('elements',sum(len(q.el) for k,q in PN.items() if k!='G'),{k:len(q.el) for k,q in PN.items() if k!='G'},[os.path.getsize(D+f'/cons_{q}.jpg')>>10 for q in('color','normal','emit')])
