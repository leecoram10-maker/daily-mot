from snd import *
D=63;CR=62.1;ds=[1.1,1.1,1.1,1.5,1.7,2,2.2,2.4,2.5,2.7,2.8,3,2.4,2.3,2.2,2.2,2.1,2,2,1.9,1.8,1.7,1.7];ST=[];q=.9
for i,d in enumerate(ds):
    if i==7:q+=2.8
    ST.append(q);q+=d
LAST=q;OFF=LAST+1.05;M=Mix(D);t=M.t;e=M.env
# height curve drives the wind
h=np.zeros_like(t)
for i,(a,d) in enumerate(zip(ST,ds)):
    c=0 if i<3 else .1 if i<5 else .17;f=np.clip(((t-a)/d-c)/(1-c),0,1);k=min(1,(i/11)**1.4);h+=np.where((t>=a)&(t<a+d),np.sin(np.pi*f)**1.2*k,0)
h+=np.clip((t-LAST)/1.0,0,1)*(t>=LAST)*(t<OFF)
n1,n2=nz(D),nz(D);w=lambda n:bp(n,180,800)*(.13+h*.88)+bp(n,800,3000)*h**2*.45
ga=e((0,1),(OFF,1),(OFF+.35,0),(D,0));M.bed(w(n1)*ga,.2,w(n2)*ga)
c=crowd(D,9)*e((0,1.5),(10,1),(17,0),(D,0));M.bed(c,.09,np.roll(c,1100))
for a,s in((.6,1),(2.9,2),(6,3),(9.8,4),(12.2,5),(14,7)):M.add(bird(s),a,.13,(-1)**s*.5)
for i,(a,d) in enumerate(zip(ST,ds)):
    b=a+d;k=min(1,(i+1)/14)  # landing at b
    M.add(boom(.18+.5*k,130-45*k,60-28*k,16-10*k),b,.95+.35*k);M.add(bp(nz(.12+.5*k),90,900+1800*k)*np.exp(-T(.12+.5*k)*(22-13*k)),b,.65+.15*k)
    if i>=4:
        for j in range(3+i//4):M.add(bp(nz(.05),300,2600)*np.exp(-T(.05)*60),b+.05+j*.06+r.random()*.04,.3*k,r.uniform(-.6,.6))
    if i>=2:M.add(whoosh(min(.9,d*.45),140+i*10,700+i*110),a+.12*d,.35+.9*k,-.2);M.add(whoosh(min(.9,d*.4),120,600+i*120),b-min(.9,d*.4)*.8,.35+.9*k,.2)
M.add(bp(nz(.16),900,5000)*np.exp(-T(.16)*26),ST[2],.35)  # puddle
def horn(at,f,d,g,p=0):x=T(d);M.add(bp(sum(np.sign(np.sin(2*np.pi*f*m*x)) for m in(1,1.26)),200,2400)*np.minimum(1,x/.03)*np.minimum(1,(d-x)/.08),at,g,p)
L=lambda i:ST[i]+ds[i]
horn(L(11)-.25,392,.35,.06,-.4);horn(L(11)+.2,440,.4,.06,.4);M.add(whoosh(1.1,500,4500),L(12)-.4,.5);M.add(whoosh(1.0,1200,5000),L(13)-.4,.3)
horn(L(15)-.2,87,.95,.13);M.add(boom(1.1,60,34,2.2),L(16)-.2,.7);[M.add(bird(s,2300),L(16)-.2+s*.13,.09,.3) for s in(1,3,4)]
for j in range(9):
    x=T(.13);M.add(bp(2*((np.cumsum(420+90*np.sin(np.pi*x/.13)*np.ones_like(x))/SR)%1)-1,500,2600)*np.sin(np.pi*x/.13),L(17)-.35+j*.085,.13,r.uniform(-.7,.7))
horn(L(18)-.2,370,.3,.06,.5);horn(L(18)+.1,415,.4,.06,-.5);M.add(whoosh(1.1,400,4200),L(20)-.4,.5)
sc=ST[6]+ds[6];M.add(creak(.9,150,4),sc+1.6,.10);M.add(creak(.5,210,6),sc+2.35,.14)
for j in range(9):M.add(bp(nz(.05),200,1200)*np.hanning(int(.05*SR)),sc+1.35+j*.13,.12+.015*j)
dr=sum(np.sin(2*np.pi*f*t+i)*(1+.4*np.sin(2*np.pi*(.11+.03*i)*t)) for i,f in enumerate((49,49.6,73.6,98.3)))
M.bed(dr*e((0,0),(13,0),(20,.3),(35,.8),(LAST,1.3),(OFF,1.2),(OFF+.5,.75),(55,.8),(58,.9),(CR,3),(CR+.01,0),(D,0)),.05)
hum=sum(np.sin(2*np.pi*f*t)*(1+.5*np.sin(2*np.pi*g*t)) for f,g in((196,.13),(294.5,.17),(441,.09)));M.bed(hum*e((0,0),(OFF,0),(OFF+1,1),(60,1),(CR,.2),(CR+.01,0),(D,0)),.012)
for q in np.arange(OFF+.4,CR-.2,2.9):M.add(whoosh(1.2,300,1300),q,.13);M.add(whoosh(1.2,220,900),q+1.4,.10)  # breath
for q,g in zip(np.arange(56.5,CR-.1,.62),np.linspace(.2,.75,20)):M.add(boom(.16,75,45,18),q,g);M.add(boom(.14,65,42,20),q+.17,g*.7)
M.add(bp(nz(3),60,700)*(T(3)/3)**3,CR-3,.55)
x=T(.85);M.add(boom(.85,140,30,4),CR,1.25);M.add(bp(nz(.85),60,2600)*np.exp(-x*6),CR,1.0)
M.out('mix-steps.wav')
