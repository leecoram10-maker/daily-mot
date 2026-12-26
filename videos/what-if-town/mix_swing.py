from snd import *
P=[-.6,3.7,8.0,12.4,16.9,21.5,26.1,30.8,35.6,40.5,45.5,50.6];SN,CR=56.0,62.35;M=Mix(63);t=M.t;e=M.env
n1,n2=nz(63),nz(63)
air=lambda n:bp(n,170,650)*e((0,.12),(25,.4),(45,.9),(SN,1),(SN+.6,1.1),(58.7,.25),(60,1.3),(CR,4.2),(CR+.01,0),(63,0))+bp(n,700,2600)*e((0,.02),(45,.3),(SN,.6),(58.7,.05),(60.5,.8),(CR,3.4),(CR+.01,0),(63,0))
M.bed(air(n1),.1,air(n2));c=crowd(63,9);M.bed(c*e((0,1),(18,.8),(30,.25),(38,.04),(44,0),(63,0)),.055,np.roll(c,1100)*e((0,1),(18,.8),(30,.25),(38,.04),(44,0),(63,0)))
for a,s in((.8,1),(5.2,2),(10,3),(14.8,4),(19,5),(28,7)):M.add(bird(s),a,.05,(-1)**s*.5)
Q=P+[55.6]
for i in range(len(Q)-1):
    a,b=Q[i],Q[i+1];h=b-a;v=min(1,.22+i*.075)
    if a>0:
        M.add(boom(.3,110,60,12),a,.35+i*.035);M.add(bp(nz(.14),200,1500)*np.hanning(int(.14*SR)),a-.05,.35+i*.03)  # the push
        if i>4:M.add(metal(.5,i,120,1400),a,.06+i*.014)
    if i<11:
        M.add(whoosh(1.5,180+i*12,900+i*130),a+h*.25-.75,v*1.0,-.15);M.add(whoosh(1.5,180+i*12,900+i*130),a+h*.75-.75,v*1.0,.15)
        M.add(creak(.55+i*.03,420-i*24,i+1),a+h*.5-.3,.10+i*.008,.3);M.add(creak(.4+i*.03,520-i*28,i+40),a+h*.98-.25,.07+i*.007,-.3)
    for k in range(5):M.add(metal(.09,k+i*7,1800,6500),a+h*(.45+.03*k)+.02*r.random(),.05,r.uniform(-.6,.6))
# ice cream van: Greensleeves (traditional), cheap chimes, nearer when you are low
G=[(0,69,1),(1,72,2),(3,74,1),(4,76,1.5),(5.5,77,.5),(6,76,1),(7,74,2),(9,71,1),(10,67,1.5),(11.5,69,.5),(12,71,1),(13,72,2),(15,69,1),(16,69,1.5),(17.5,68,.5),(18,69,1),(19,71,2),(21,68,1),(22,64,2)]
def chime(m,d):x=T(d*.42+.35);f=hz(m+12);return bp((np.sin(2*np.pi*f*x+1.5*np.sin(2*np.pi*f*2.01*x)*np.exp(-x*4))+.3*np.sign(np.sin(2*np.pi*f*.5*x)))*np.exp(-x*3)*np.minimum(1,x/.004)*(1+.12*np.sin(2*np.pi*6*x)),600,4200)
def vol(q):return float(np.interp(q,[0,9,17,24,30,42,50,56,58.7,60.5,62.3],[.05,.06,.09,.11,.08,.05,.04,.03,.02,.07,.26]))
for at in(1.0,12.4,23.8,35.2,46.6,58.0):
    for a,m,d in G:
        q=at+a*.42
        if q<CR-.02:M.add(chime(m,d)[:int((CR-q)*SR)],q,vol(q),.25)
for i,q in enumerate(np.arange(16.9,21.5,.44)):M.add(bp(nz(.09),200,900)*np.hanning(int(.09*SR)),q,.28-i*.022,.2)
dr=sum(np.sin(2*np.pi*f*t+i)*(1+.4*np.sin(2*np.pi*(.11+.03*i)*t)) for i,f in enumerate((49,49.6,73.6,98.3)));M.bed(dr*e((0,0),(21,0),(26,.5),(40,.9),(50,1.4),(SN,1.6),(SN+.02,.2),(59,.3),(CR,1.8),(CR+.01,0),(63,0)),.045)
M.add(metal(.5,3,900,4000),35.6,.3,.4);M.add(creak(.8,170,6),35.9,.14,.4)
M.add(whoosh(2.4,150,2200),51.0,1.0);M.add(whoosh(2.2,150,2600),53.6,1.2);M.add(creak(1.5,95,8),53.0,.2)
x=T(.9);M.add(np.sin(2*np.pi*np.cumsum(260+2400*np.exp(-x*7))/SR)*np.exp(-x*5),SN-.02,.35);M.add(bp(nz(.12),900,None)*np.exp(-T(.12)*45),SN-.02,.9);M.add(metal(1.2,33),SN,.45)
for k in range(12):M.add(metal(.12,60+k,1600,6000),SN+.15+k*.09,.12*(1-k/14),r.uniform(-.7,.7))
x=T(2.6);M.add(np.sin(2*np.pi*np.cumsum(1500-350*x)/SR)*(x/2.6)**2,CR-2.6,.05)
x=T(.62);M.add(boom(.62,170,32,4.5),CR,1.2);M.add(bp(nz(.62),60,5000)*np.exp(-x*8),CR,.75);M.add(metal(.62,77),CR,.55)
M.out('mix-swing.wav')
