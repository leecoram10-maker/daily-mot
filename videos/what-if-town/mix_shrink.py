from snd import *
import json
J=json.load(open('shrink.json'))  # npx esbuild shrink.mjs --bundle --platform=node | node
D=62.6;CR=61.4;M=Mix(D);t=M.t;e=M.env;n1,n2=nz(D),nz(D);tt=np.arange(len(J))/60;DI=np.array([a for a,_ in J]);H=np.array([b for _,b in J])
# room: fridge hum gets closer and huge, clock slows down as you shrink
hp=e((0,.12),(20,.2),(28,.45),(34,1.3),(42,1.4),(46,.75),(61.2,.7),(CR,.7),(CR+.01,0),(D,0));hum=sum(np.sin(2*np.pi*f*t+i)*g for i,(f,g) in enumerate(((50,1),(100,.7),(150,.25),(200,.2),(49.4,.5))));M.bed(hum*hp,.05);M.bed(bp(n1,60,420)*hp,.05,bp(n2,60,420)*hp);M.bed(bp(n2,300,2500)*e((0,1),(30,.6),(CR,.3),(CR+.01,0),(D,0)),.012)
q=.4;i=0
while q<60.5:
    k=q/60;x=T(.09+.3*k);f=2300*(1-.72*k);M.add((np.sin(2*np.pi*f*x)+.5*bp(r.standard_normal(len(x)),f*.6,f*1.8))*np.exp(-x*(70-52*k)),q,.05+.05*k,.5);q+=1.0;i+=1
for a in(1.6,5.2):M.add(bird(3,3300),a,.07,-.7)
# steps, heavier sounding room as you get smaller
last=0
for a,d in zip(tt,DI):
    n=int(d*2.1/np.pi)
    if n>last:
        last=n;k=min(1,a/50);M.add(bp(nz(.08),220+500*k,1500+2600*k)*np.exp(-T(.08)*60),a,.3-.12*k,(-1)**n*.25);M.add(boom(.07,130,80,45),a,.16*(1-k))
# shrink wobble
for a in(1.3,4.6,8.0,12.6,18.3):x=T(.9);M.add(np.sin(2*np.pi*np.cumsum(620*np.exp(-x*1.6)+30*np.sin(2*np.pi*9*x))/SR)*np.sin(np.pi*x/.9)**1.5,a,.09)
def meow(at,du,f,g,p=0,lo=1.0):
    x=T(du);c=np.sin(np.pi*x/du)**.7;ph=2*np.pi*np.cumsum(f*(1+.45*np.sin(np.pi*(x/du)**.7)-.12*x/du)+9*np.sin(2*np.pi*7*x))/SR;v=sum(np.sin(m*ph)/m**.7 for m in range(1,9));s=np.sin(np.pi*x/du);y=bp(v,300,1100)*(1-s)+bp(v,900,2600)*s+.05*nz(du);M.add(y*c,at,g*lo,p)
def purr(at,du,g,f=25,lo=60,hi=700):x=T(du);M.add(bp(nz(du),lo,hi)*(.25+.75*np.maximum(0,np.sin(2*np.pi*f*x))**2)*(.75+.25*np.sin(2*np.pi*.4*x))*np.minimum(1,x/.4)*np.minimum(1,(du-x)/.4),at,g)
meow(19.0,.75,520,.12);purr(21.4,3.0,.3)
x=T(1.5);M.add(bp(nz(1.5),200,1800)*(np.sin(2*np.pi*4*x)>.2)*.6,22.9,.12)
for i,a in enumerate(np.arange(25.0,33.3,.21)):
    k=(a-25)/8;M.add(boom(.22,110-30*k,48-12*k,16),a,.35+.4*k,.3*(-1)**i);M.add(bp(nz(.1),150,1400)*np.exp(-T(.1)*40),a,.14+.1*k)
meow(27.4,.8,400,.22,-.2)
for a in(29.9,31.5):M.add(whoosh(.45,120,1200),a-.4,.8);M.add(boom(.9,130,30,5),a,1.2);M.add(bp(nz(.5),80,2000)*np.exp(-T(.5)*9),a,.8);[M.add(bp(nz(.05),600,5000)*np.exp(-T(.05)*60),a+.06+r.random()*.5,.2,r.uniform(-.7,.7)) for _ in range(9)]
M.add(whoosh(.8,150,900),33.7,.5)
purr(34.8,6.2,.55,22,45,500)
for i,a in enumerate((36.4,37.9,39.3,40.5)):M.add(whoosh(.55,120,900),a-.35,.9);M.add(boom(.5,95,36,7),a,.8);M.add(bp(nz(.75),180,1500)*np.sin(np.pi*T(.75)/.75)*(.6+.4*np.sin(2*np.pi*23*T(.75))),a,.32,-.3+.2*i)
for a in np.arange(41.1,43.8,.24):M.add(boom(.2,85,40,17),a,.4*(1-(a-41)/3.4),-.4)
M.add(metal(1.4,12,900,5200),41.5,.4)
for a in np.arange(45.6,49.6,.045):u=abs(a-46.9);M.add(bp(nz(.02),1800,6500)*np.exp(-T(.02)*200),a,.22/(1+u*1.3),np.clip(-.6+(a-45.6)*.2,-.6,.1))
for i in range(7):M.add(bp(nz(.22),400,2600)*np.sin(np.pi*T(.22)/.22),50.6+i*.31,.26,(-1)**i*.3);M.add(bp(nz(.05),900,5000)*np.exp(-T(.05)*50),50.75+i*.31,.24)
for i,a in enumerate(np.arange(54.3,56.9,.42)):M.add(boom(.7,60,24,6),a,.35+.11*i,-.3+.1*i);M.add(bp(nz(.4),40,300)*np.exp(-T(.4)*10),a,.25+.08*i)
meow(57.1,1.9,165,.5);purr(57.6,3.6,.75,17,35,420)
for a,g in((59.0,.4),(59.6,.5)):M.add(whoosh(.5,300,2600),a,g)
x=T(1.4);M.add(bp(nz(1.4),70,1100)*np.sin(np.pi*x/1.4)**.6*(x/1.4),60.0,1.0);M.add(whoosh(1.2,40,300),60.3,1.2)
dr=sum(np.sin(2*np.pi*f*t+i)*(1+.4*np.sin(2*np.pi*(.1+.03*i)*t)) for i,f in enumerate((46,46.7,69.2)));M.bed(dr*e((0,0),(24,0),(27,1),(33,1.2),(35,.7),(42,.3),(55,.4),(61,2),(CR,2),(CR+.01,0),(D,0)),.05)
x=T(.5);M.add(bp(nz(.5),150,3800)*np.exp(-x*11)+boom(.5,150,42,9),CR,1.3)
for a in(CR+.36,CR+.72):
    M.add(bp(nz(.3),300,4200)*np.exp(-T(.3)*17),a,.8)
    for _ in range(7):M.add(bp(nz(.03),900,6000)*np.exp(-T(.03)*90),a+r.random()*.16,.4,r.uniform(-.5,.5))
M.out('mix-shrink.wav')
