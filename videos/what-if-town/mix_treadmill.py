import json
from snd import *
J=json.load(open('tread.json'));W=J['WIN'];RIP,STOP,CR,FL,D=31.2,51,61.6,43.3,62.6;M=Mix(D);t=M.t;e=M.env
mph=np.interp(t,np.arange(len(J['mph']))*.05,J['mph']);v=np.clip(mph/214,0,1);on=e((0,1),(STOP,1),(STOP+.35,0),(D,0));inn=e((0,1),(W,1),(W+.25,0),(D,0));out=e((0,0),(W,0),(W+.15,1),(D,1))
f=55+mph*1.9;ph=2*np.pi*np.cumsum(f)/SR;n1,n2=nz(D),nz(D)
hum=np.sin(ph)*.6+np.sin(ph*2)*.4+np.sin(ph*4.02)*.22+np.sin(ph*7.1)*.12;M.bed(hum*on*(.4+.9*v**.6),.075);M.bed(bp(n1,300,2600)*on*(.12+.9*v**.7),.11,bp(n2,300,2600)*on*(.12+.9*v**.7))
P=np.array(J['ph'])*2;k=0
for i in range(1,len(P)):
    if P[i]//1>P[i-1]//1 and i*.01<STOP:
        a=i*.01;k+=1;g=(.55+.3*min(1,np.interp(a,t[::4800],mph[::4800])/30))*(1 if a<W else .55);M.add(boom(.13,150,70,26),a,g,.12*(-1)**k);M.add(bp(nz(.05),400,2400)*np.exp(-T(.05)*70),a,g*.4)
# the room
c=crowd(D,5)*e((0,.8),(20,.8),(23,1.8),(RIP,2.2),(W,2.5),(W+.4,0),(D,0));M.bed(c,.075,np.roll(c,900))
for a in(2.2,7.4,13,19.5,25):M.add(metal(.5,int(a*10),220,1700),a,.13,(-1)**int(a)*.6);M.add(boom(.2,90,50,16),a,.18)
def beep(a,f,d=.1,g=.16):M.add(np.sin(2*np.pi*f*T(d))*np.minimum(1,np.minimum(T(d),d-T(d))/.006),a,g)
for a in(.4,3.9,7.9):beep(a,1320)
for q in range(3):
    a=8.3+(np.pi/2+q*2*np.pi)/7
    if a<10.9:beep(a,520,.12,.2);M.add(bp(nz(.04),800,4000)*np.exp(-T(.04)*90),a,.35)
M.add(metal(.35,8,700,4200),11.1,.45,.2);M.add(boom(.12,300,120,30),11.1,.4);M.add(metal(.3,18,900,5000),14.9,.2,.4)
M.add(bp(nz(.09),900,5000)*np.exp(-T(.09)*45),16.15,.5,-.2);beep(16.4,520,.12,.2);beep(16.6,390,.25,.2)
for i,a in enumerate(np.arange(18.9,20.6,.28)):beep(a,700*1.09**i,.1,.13)
for a in(22.9,23.5,24.0,24.9,25.8):M.add(bp(nz(.03),2000,7000)*np.exp(-T(.03)*120),a,.35,r.uniform(-.6,.6));M.add(bp(nz(.03),1500,6000)*np.exp(-T(.03)*120),a+.07,.25)
M.add(metal(.4,9,300,1600),26.2,.25,-.4)
M.bed(np.sign(np.sin(2*np.pi*19*t))*bp(n1,250,1500)*e((0,0),(27,0),(RIP,1),(RIP+.1,.2),(STOP,.5),(STOP+.05,0),(D,0)),.06)
for q in(0,.13,.3,.42):M.add(metal(.6,30+int(q*50),200,2600),RIP+q,.45,(-1)**int(q*10)*.4);M.add(boom(.2,140,60,14),RIP+q,.5)
M.add(creak(.6,260,3),RIP+.1,.2);M.add(whoosh(.9,150,2600),RIP+.15,1.2)
M.add(bp(nz(1.1),1800,None)*np.exp(-T(1.1)*5),W,1.0);M.add(boom(.4,170,50,8),W,1.1)
for q in range(34):M.add(metal(.28,100+q,2600,9500),W+.02+r.random()**1.7*1.2,.3*r.uniform(.3,1),r.uniform(-.8,.8))
w=lambda n:(bp(n,180,900)*(.25+.9*v)+bp(n,900,3400)*v**1.6*.8)*out;fly=e((0,1),(STOP,1),(STOP+.2,.55),(56,.45),(CR,1.7),(CR+.01,0),(D,0));M.bed(w(n1)*fly,.16,w(n2)*fly)
for c in J['TR']:
    a=c['T'];k=min(1,.3+np.interp(a,t[::4800],mph[::4800])/200);p=-.6 if c['o'] else .6;d=1.0-.5*k;M.add(whoosh(d,140,700+1600*k),a-d/2,(1.5 if c['big'] else 1)*k*.95,p)
    if c['c']%3==0:x=T(.9);fq=np.where(x<.45,1.1,.91)*[370,415][c['c']%2];p1=2*np.pi*np.cumsum(fq)/SR;M.add(bp(np.sign(np.sin(p1))+np.sign(np.sin(p1*1.26)),300,2400)*np.sin(np.pi*x/.9),a-.45,.06,p)
M.add(bp(nz(.05),1500,7000)*np.exp(-T(.05)*80),FL,.7,.4);x=T(.6);M.add(np.sin(2*np.pi*np.cumsum(2200+2600*x)/SR)*np.exp(-x*6),FL,.12,.4)
M.add(creak(.7,900,2),STOP-.05,.35);M.add(bp(nz(.6),1200,5000)*np.exp(-T(.6)*6),STOP,.7);M.add(boom(.5,150,40,7),STOP,1.0);M.add(metal(.9,51,200,2600),STOP,.5);beep(52.2,1320,.12,.14);beep(52.4,1760,.25,.14)
dr=sum(np.sin(2*np.pi*f_*t+i)*(1+.4*np.sin(2*np.pi*(.11+.03*i)*t)) for i,f_ in enumerate((49,49.6,73.6,98.3)));M.bed(dr*e((0,0),(17,0),(26,.5),(W,.9),(W+.1,.2),(STOP,1.1),(STOP+.2,.4),(CR,2),(CR+.01,0),(D,0)),.045)
x=T(.8);M.add(boom(.8,160,32,4.5),CR,1.25);M.add(bp(nz(.8),80,4500)*np.exp(-x*7),CR,1.0);M.add(metal(.8,77),CR,.4)
M.out('mix-treadmill.wav')
