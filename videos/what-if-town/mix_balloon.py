from snd import *
POP,CR=51,61.4;M=Mix(62);t=M.t;e=M.env
n1,n2=nz(62),nz(62)
wind=lambda n:bp(n,160,620)*(.75+.25*np.sin(2*np.pi*.29*t)*np.sin(2*np.pi*.11*t+1))*e((0,.12),(9,.15),(20,.6),(35,1.1),(48,1.2),(POP,.8),(POP+.02,.05),(52.2,.1),(54,1),(58,2.6),(CR,4.2),(CR+.01,0),(62,0))+bp(n,700,2600)*e((0,.02),(20,.15),(45,.4),(POP,.3),(POP+.02,0),(53,.1),(57,1),(CR,3.4),(CR+.01,0),(62,0))
M.bed(wind(n1),.12,wind(n2))
c=crowd(62,4);M.bed(c*e((0,.8),(9,.8),(20,.25),(27,.03),(29,0),(62,0)),.05,np.roll(c,900)*e((0,.8),(9,.8),(20,.25),(27,.03),(29,0),(62,0)))
for a,s in((1.5,1),(4,2),(7.1,3),(12,4),(16.3,5),(22,6)):M.add(bird(s),a,.05,(-1)**s*.5)
# "Pop Goes the Weasel" (traditional) on a music box, slowing down so "Pop!" lands on the pop
W=[(0,67),(1,72),(3,72),(4,74),(6,74),(7,76),(8,79),(9,76),(10,72),(11,67),(13,72),(15,72),(16,74),(18,74),(19,76),(22,72),(23,67),(25,72),(27,72),(28,74),(30,74),(31,76),(32,79),(33,76),(34,72)]
W=[(max(0,a-1) if i else 0,m) for i,(a,m) in enumerate(W)][1:]
END=[(36,81),(39,74),(41,77),(42,76),(45,72)]
def cycle(at,u,last=False,dt=1):
    for a,m in W+([] if last else END):
        q=at+a*u
        if q>=0:M.add(box_(m,1.7,dt),q,.13,.12);M.add(box_(m-12,1.2,dt),q,.045,-.2)
    for k in range(6 if last else 8):
        for off,m in((0,48),(3,55)):
            q=at+(k*6+off)*u
            if q>=0:M.add(box_(m+12,1.4,dt),q,.06,-.15)
cycle(-5.1,.215);cycle(-5.1+48*.215,.215);cycle(15.6,.235);a2=15.6+48*.235;cycle(a2,.25,False,.995);a3=a2+48*.25;cycle(a3,(POP-a3)/36,True,.985)
dr=sum(np.sin(2*np.pi*f*t+i)*(1+.4*np.sin(2*np.pi*(.11+.03*i)*t)) for i,f in enumerate((55,55.6,82.6,110.3)));M.bed(dr*e((0,0),(17,0),(24,.4),(36,.8),(48,1.3),(POP-.01,1.5),(POP,0),(55,.5),(CR,1.8),(CR+.01,0),(62,0)),.045)
# rubber stretching as it grows
for a in(5.4,11.5,16.5,20.5,25.8,27.6,30.2,33.4,38.6,43.2,46.6,49.2):x=T(.8);M.add(bp(np.sign(np.sin(2*np.pi*np.cumsum(260+a*4+180*x+30*np.sin(2*np.pi*13*x))/SR)),500,3000)*np.sin(np.pi*x/.8)**2,a,.035+a*.0007,.2)
M.add(whoosh(.5,300,2500),34.95,.5);x=T(.45);M.add(bp(nz(.45),2200,7000)*np.exp(-x*6),35.0,.3);M.add(boom(.5,120,55,8),35.3,.4)
for i in range(9):M.add(bp(nz(.07),250,1600)*np.hanning(int(.07*SR)),42.9+i*.19,.3*(1-i*.04),-.7+i*.07)
M.add(caw(),44.9,.2,-.3);M.add(caw(.3),45.4,.17,-.3);M.add(caw(.42,520),48.2,.2,-.3)
x=T(.5);M.add(bp(nz(.5),500,9000)*np.exp(-x*38),POP,1.5);M.add(boom(.5,210,60,9),POP,.9);M.add(caw(.25,700),51.4,.14,-.5)
for i in range(10):M.add(bp(nz(.05),1500,5000)*np.hanning(int(.05*SR)),51.1+i*.1+r.random()*.05,.1,r.uniform(-.7,.7))
x=T(2.6);M.add(np.sin(2*np.pi*np.cumsum(1500-350*x)/SR)*(x/2.6)**2,CR-2.6,.05)
x=T(.55);M.add(boom(.55,170,34,5),CR,1.2);M.add(bp(nz(.55),60,4000)*np.exp(-x*9),CR,.7);M.add(metal(.55,5,900,5200),CR+.03,.35)
M.out('mix-balloon.wav')
