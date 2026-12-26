from snd import *
D=62.6;CR=61.4;FALL=46.0;d=[2.2,2.2,2.3,2.6,2.8,3,3.2,3.3,3.3,3.3,3.3,3.3,3.3,3.4];R=[1.0]
for k in d:R.append(R[-1]+k)
M=Mix(D);t=M.t;e=M.env;n1,n2=nz(D),nz(D)
c=crowd(D,5)*e((0,1),(20,1),(26,.4),(FALL,.25),(FALL+.5,0),(D,0));M.bed(c,.07,np.roll(c,900));M.bed(bp(n1,60,240)*e((0,1),(FALL,1),(FALL+.3,0),(D,0)),.06)
for i,a in enumerate((.3,2.6,6.1,9.2,12.4,15.8)):M.add(metal(.5,i+3,220,1700),a,.1,(-1)**i*.6)
def breath(at,dur,g,lo=500,hi=2200):x=T(dur);M.add(bp(nz(dur),lo,hi)*np.sin(np.pi*x/dur)**.7,at,g)
def grunt(at,dur,f,g):x=T(dur);p=np.cumsum(f*(1+.12*np.sin(np.pi*x/dur)+.02*np.interp(x,np.linspace(0,dur,30),r.standard_normal(30))))/SR;v=2*(p%1)-1;M.add((bp(v,250,800)+.5*bp(v,900,1500)+.12*bp(nz(dur),600,3000))*np.sin(np.pi*x/dur)**.6,at,g)
for i in range(15):
    a=R[i];k=i/14
    if i>0:  # the new weight lands
        M.add(boom(.25+.7*k,140-60*k,62-34*k,13-8*k),a,.6+.6*k);M.add(metal(.35+.5*k,200+i,240-120*k,4200-1700*k),a,.5+.1*k);M.add(bp(nz(.2+.6*k),80,1400+1500*k)*np.exp(-T(.2+.6*k)*(20-12*k)),a,.35+.5*k)
        for j in range(3):M.add(metal(.16,300+i*5+j,900,5200),a+.07+j*.06,.16,(-1)**j*.5)
    if i<14:
        dd=d[i];breath(a+dd*.08,.35,.22);up=a+dd*.24;M.add(metal(.2,500+i,700,3800),up,.16)
        if i>1:grunt(up,dd*(.2+.16*k),118-22*k,.12+.16*k)
        M.add(creak(dd*.36,300-190*k,i+2),up,.03+.11*k);breath(a+dd*.72,.4,.24,700,3200)
        if i>5:M.add(whoosh(dd*.36,70,300+500*k),up,.35*k+.1)
def sq(at,f,du,g,p=0,lo=300,hi=2400):x=T(du);M.add(bp(sum(np.sign(np.sin(2*np.pi*f*m*x)) for m in(1,1.26)),lo,hi)*np.minimum(1,x/.03)*np.minimum(1,(du-x)/.08),at,g,p)
for j in range(4):x=T(.2);M.add(bp(np.sign(np.sin(2*np.pi*np.cumsum(150+90*np.sin(np.pi*x/.2))/SR)),200,1100)*np.sin(np.pi*x/.2),R[4]+.35+j*.26,.22,(-1)**j*.5)
sq(R[6]+.3,415,.3,.07,.5);x=T(1);M.add(bp(np.sign(np.sin(2*np.pi*np.cumsum(78+20*np.sin(2*np.pi*3*x))/SR)),90,700)*np.sin(np.pi*x),R[7]+.4,.3,-.4)
x=T(1.1);p=2*np.pi*np.cumsum(430+330*np.sin(np.pi*np.minimum(1,x/.8))+18*np.sin(2*np.pi*34*x))/SR;M.add(bp(np.sin(p)+.6*np.sin(2*p)+.45*np.sin(3*p)+.2*nz(1.1),350,4500)*np.sin(np.pi*x/1.1)**.5,R[8]+.35,.15,.4)
sq(R[9]+.3,185,.6,.12,.4);sq(R[10]+.35,300,.35,.09,-.4);sq(R[10]+.8,300,.5,.09,-.4)
for q in np.arange(R[11]+.4,R[12]-.3,.09):M.add(boom(.07,90,60,40),q,.28)
sq(R[12]+.35,466,.55,.09);sq(R[12]+1.0,370,.7,.09)
sq(R[13]+.5,1250,.08,.05,0,600,5000);x=T(2.3);M.add((np.sin(2*np.pi*np.cumsum(150+70*np.sin(2*np.pi*.45*x))/SR)+.4*np.sin(2*np.pi*np.cumsum(300+150*np.sin(2*np.pi*.45*x))/SR))*np.sin(np.pi*x/2.3),R[14]+.35,.3)
grunt(R[14]+.9,2.2,92,.32);M.add(creak(2.4,85,31),R[14]+.8,.2)
for i in range(7,15):
    for j in range(3+i//2):M.add(bp(nz(.06),400,3200)*np.exp(-T(.06)*55),R[i]+.1+r.random()*.9,.12+.035*(i-6),r.uniform(-.7,.7))
for j in range(16):M.add(bp(nz(.08),200,2600)*np.exp(-T(.08)*40),44.2+1.8*(j/16)**.6,.2+.02*j,r.uniform(-.7,.7))
HIT=[46.0,47.88,49.78,51.58]
for i,a in enumerate(HIT):
    M.add(boom(.9,140,28,4),a,1.25);M.add(bp(nz(1.2),60,2600)*np.exp(-T(1.2)*3.6),a,.95)
    for j in range(16):M.add(bp(nz(.1),150,2200)*np.exp(-T(.1)*32),a+.08+r.random()*1.1,.35*r.random()+.1,r.uniform(-.8,.8))
x=T(2.2);M.add(sum(np.sin(2*np.pi*f*x)*np.exp(-x*k)*g for f,k,g in((196,1.5,1),(392.7,2,.6),(531,2.6,.45),(787,3.4,.3))),47.0,.12)
for q in(50.0,50.35):sq(q,420,.2,.06,.5)
sq(51.75,660,.25,.05);sq(52.05,520,.4,.05)
fl=e((0,0),(FALL,0),(FALL+.5,.5),(52,.8),(56,1.1),(CR,2.4),(CR+.01,0),(D,0));w=lambda n:bp(n,170,800)*fl+bp(n,800,3000)*fl**1.6*.45;M.bed(w(n1),.19,w(n2))
lv=e((0,0),(56,0),(59,.8),(CR,2),(CR+.01,0),(D,0));M.bed(bp(n2,35,160)*lv,.5)
for q in np.arange(57,CR-.1,.33):x=T(.22);M.add(np.sin(2*np.pi*np.cumsum(90+160*x/.22)/SR)*np.sin(np.pi*x/.22),q+r.random()*.2,.2*(q-55)/6,r.uniform(-.6,.6))
dr=sum(np.sin(2*np.pi*f*t+i)*(1+.4*np.sin(2*np.pi*(.11+.03*i)*t)) for i,f in enumerate((49,49.6,73.6,98.3)));M.bed(dr*e((0,0),(14,0),(24,.4),(42,1.2),(FALL,1.7),(FALL+.1,.4),(54,.8),(CR,2),(CR+.01,0),(D,0)),.045)
x=T(1.1);M.add(boom(1.1,120,28,3.4),CR,1.1);M.add(bp(nz(1.1),50,1500)*np.exp(-x*4.5),CR,1.2);M.add(bp(nz(1.1),2500,8000)*np.exp(-x*3),CR,.25)
M.out('mix-rep.wav')
