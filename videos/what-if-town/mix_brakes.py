import json
from snd import *
J=json.load(open('cars.json'));END,CR,SMASH,MIR=52.4,61.3,50.7,39.4;M=Mix(62.5);t=M.t;e=M.env;D=62.5
mph=np.interp(t,np.arange(len(J['mph']))*.05,J['mph']);v=mph/262;on=e((0,1),(END,1),(END+.12,0),(D,0))
# engine: four gears, then it just keeps climbing. It carries on after the ignition is off.
gear=np.interp(mph,[0,41.9,42,65.9,66,100.9,101,262],[52,96,64,104,74,118,84,232]);gear=np.convolve(gear,np.ones(4800)/4800,'same');ph=2*np.pi*np.cumsum(gear)/SR
eng=sum(np.sin(ph*k+k*k)*a for k,a in((.5,.7),(1,1),(1.5,.4),(2,.55),(3,.3),(4,.2),(6,.1)))*(1+.18*np.sin(ph*.25));M.bed(np.tanh(eng*.9)*on*(.62+.4*v),.14)
n1,n2=nz(D),nz(D);road=lambda n:bp(n,45,260)*on*(.35+1.1*v)+bp(n,260,900)*on*(.06+.5*v);M.bed(road(n1),.3,road(n2))
wind=lambda n:bp(n,500,3200)*(on*v**2*1.5+e((0,0),(END,0),(END+.4,.05),(56,.09),(59,.5),(CR,2.2),(CR+.01,0),(D,0)))+bp(n,170,650)*e((0,0),(END,0),(END+.5,.28),(57,.35),(CR,3.6),(CR+.01,0),(D,0));M.bed(wind(n1),.12,wind(n2))
for c in J['cars']:
    if c['T']>END:continue
    k=min(1,.25+np.interp(c['T'],t[::4800],mph[::4800])/230);d=1.1-.6*k;p=(c['l']>0)*1.2-.6;M.add(whoosh(d,140,700+1700*k),c['T']-d/2,(1.5 if c['big'] else .9)*k,p)
    if c['T']>9 and c['c']%3==0:x=T(1.0);f=np.where(x<.5,1.09,.92)*[370,415,330][c['c']%2];p1=np.cumsum(f)/SR*2*np.pi;M.add(bp(np.sign(np.sin(p1))+np.sign(np.sin(p1*1.26)),300,2400)*np.sin(np.pi*x),c['T']-.5,.055,p)
for q in np.arange(4.5,7.2,.449*2):M.add(boom(.16,120,70,22),q+.22,.55);M.add(metal(.12,int(q*9),200,1400),q+.22,.16)
for q in(13.95,14.85,15.75):
    for k in range(4):M.add(metal(.05,k+int(q),1200,5000),q+k*.06,.3,.3)
M.add(metal(.5,3,300,3000),16.45,.6,.3);M.add(boom(.2,160,80,18),16.45,.5)
for q in(22.3,23.2,24.1):M.add(np.sin(2*np.pi*1250*T(.05))*np.hanning(int(.05*SR)),q,.2,.2);M.add(boom(.08,300,200,40),q,.3)
x=t;sr=(t>27.6)&(t<34.8);sf_=np.where((t*3.2)%1<.5,640,860);M.bed(bp(np.sin(2*np.pi*np.cumsum(sf_+60*np.sin(2*np.pi*3.2*t))/SR),400,2600)*sr*e((0,0),(27.6,0),(30.6,1),(32.6,.8),(34.6,.0),(D,0)),.07)
def ding(at,f=(880,1175)):
    for i,g in enumerate(f):M.add(np.sin(2*np.pi*g*T(.35))*np.exp(-T(.35)*11),at+i*.13,.16,.25)
ding(34.6);ding(44,(660,880));ding(52.9,(660,880));ding(57,(880,1175,1480))
for i in range(2):M.add(metal(.7,20+i,400,4000),MIR+i*.55,.55,-.6+i*1.2);M.add(whoosh(.7,300,3000),MIR+i*.55,.8,-.6+i*1.2)
M.bed(sum(np.sign(np.sin(2*np.pi*(17+i*6)*t)) for i in(0,1))*bp(n1,500,2200)*e((0,0),(34,0),(39,.5),(48,1),(END,1.2),(END+.05,0),(D,0)),.06)
M.add(whoosh(.6,120,2600),47.4,2.2)
for i in range(7):M.add(boom(.1,200,90,30),49.35+i*.18,.45,-.1);
M.add(boom(.5,190,45,7),SMASH,1.1);M.add(bp(nz(.4),300,6000)*np.exp(-T(.4)*12),SMASH,.9);M.add(metal(.9,44,250,3500),SMASH,.7)
for k in range(9):M.add(metal(.14,60+k,500,3500),SMASH+.12+k*.1,.22*(1-k/11),r.uniform(-.7,.7))
M.add(boom(.3,140,60,10),END-.02,.7);M.add(creak(1.2,130,4),54.2,.05,.3)
for q in np.arange(56.9,60.6,2*np.pi/6):M.add(boom(.12,150,80,26),q+.2,.28)
dr=sum(np.sin(2*np.pi*f*t+i)*(1+.4*np.sin(2*np.pi*(.11+.03*i)*t)) for i,f in enumerate((49,49.6,73.6,98.3)));M.bed(dr*e((0,0),(12,0),(25,.4),(40,.9),(END,1.6),(END+.05,.15),(58,.3),(CR,1.6),(CR+.01,0),(D,0)),.045)
x=T(.9);M.add(boom(.9,150,30,4),CR,1.2);M.add(bp(nz(.9),90,4200)*np.exp(-x*5),CR,1.0)
M.out('mix-brakes.wav')
