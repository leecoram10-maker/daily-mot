"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.07; END_LAST=60.0; TOTAL=63.0; SR=44100
Q=[(0.3, "You've finally got the fucking squat rack.", [0.08, 0.4, 0.88, 1.04, 1.36, 1.84, 2.24]), (0.35, "Twenty fucking minutes you've waited.", [3.234, 3.6, 4.0, 4.36, 4.56]), (0.25, 'Then you hear it.', [5.72, 5.84, 6.04, 6.24]), (0.35, 'Mind if I work in, mate?', [7.004, 7.12, 7.28, 7.36, 7.6, 7.76]), (0.35, "Oh, for fuck's sake.", [8.56, 8.8, 9.2, 9.68]), (0.2, 'You turn round.', [10.693, 10.84, 11.16]), (0.3, "He's the size of a fucking shed.", [11.827, 12.0, 12.24, 12.52, 12.64, 12.88, 13.36]), (0.2, 'Course, mate.', [14.469, 14.64]), (0.35, 'Why the fuck did you say that?', [15.413, 15.56, 15.76, 16.0, 16.16, 16.32, 16.56]), (0.2, 'You squat sixty.', [17.36, 17.52, 17.84]), (0.35, 'You sound like a dying fucking goat.', [18.72, 19.0, 19.2, 19.52, 19.627, 20.04, 20.56]), (0.3, 'Nice warm-up, he says.', [21.43, 21.8, 22.537, 22.72]), (0.4, 'Fuck off.', [23.456, 23.68]), (0.2, 'He wants two hundred.', [24.467, 24.56, 24.88, 25.12]), (0.2, 'So you help load it.', [26.0, 26.4, 26.56, 26.8, 27.04]), (0.15, 'Plate.', [27.68]), (0.15, 'Plate.', [28.48]), (0.2, 'Plate.', [29.36]), (0.35, 'Fucking plate.', [30.24, 30.8]), (0.25, 'He does ten.', [31.827, 31.92, 32.16]), (0.4, "He's on the phone to his fucking nan.", [32.88, 33.04, 33.2, 33.4, 33.6, 33.8, 34.0, 34.4]), (0.15, 'Your turn.', [35.28, 35.52]), (0.2, 'So you take it all off again.', [36.24, 36.72, 36.92, 37.16, 37.36, 37.6, 37.88]), (0.15, 'Plate.', [38.916]), (0.2, 'Plate.', [39.6]), (0.2, 'Fuck this.', [40.48, 40.8]), (0.35, 'Plate.', [41.876]), (0.2, "Six sets later, you've squatted fuck all.", [42.56, 42.8, 43.24, 43.68, 43.92, 44.56, 44.8]), (0.3, "You're just staff.", [45.48, 45.68, 46.12]), (0.25, 'Someone hands you a uniform.', [46.92, 47.24, 47.4, 47.52, 47.88]), (0.25, 'A woman asks you where the toilets are.', [48.52, 48.64, 48.96, 49.24, 49.36, 49.52, 49.64, 50.08]), (0.4, 'And you fucking know.', [50.64, 50.88, 51.28, 51.84]), (0.3, "By Friday, you're employee of the month.", [52.64, 52.8, 53.52, 53.92, 54.2, 54.32, 54.4]), (0.3, 'By Christmas, you run the fucking place.', [55.2, 55.56, 56.2, 56.44, 56.64, 56.773, 57.24]), (0.4, 'Your legs are still fucked.', [57.92, 58.08, 58.56, 58.88, 59.44]), (0.2, "Then one night, it's empty.", [60.4, 60.64, 60.8, 61.52, 61.76]), (0.2, 'One rack.', [62.64, 62.88]), (0.3, 'All fucking yours.', [63.68, 64.16, 64.64]), (0.35, 'You get under the bar.', [65.657, 65.76, 65.92, 66.12, 66.24]), (0.4, 'Mind if I work in, mate?', [66.96, 67.28, 67.44, 67.6, 67.92, 68.24]), (0.0, 'Oh, fuck off, Nan.', [69.171, 69.6, 69.92, 70.24])]
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/vo.mp3','-ar','16000','-ac','1','v16.wav'],check=True)
v16,_=sf.read('v16.wav',dtype='float32'); en=np.array([np.sqrt((v16[i:i+160]**2).mean()) for i in range(0,len(v16)-160,160)]); en=np.convolve(en,np.ones(3)/3,'same'); TH=np.percentile(en,95)*.045
P=[]
for i,(g,tx,w) in enumerate(Q):# true edges of each phrase from the loudness of the take
    q=en>TH; k=int((w[0]+.12)*100)
    while k<len(en)-1 and not q[k]:k+=1
    b0=int((Q[i-1][2][-1]+.15)*100) if i else 0
    while k>b0 and q[max(0,k-6):k].any():k-=1
    if i and k<=b0:# no silence between the lines: cut at the quietest point
        h=max(b0+2,int((w[0]+.1)*100)); k=b0+int(np.argmin(en[b0:h])); P[-1]=(P[-1][0],min(P[-1][1],k/100),*P[-1][2:]); print('joined',i,tx,k/100)
    s0=k; k=int((w[-1]+.12)*100)
    while k<len(en)-1 and q[k:k+9].any():k+=1
    if i+1<len(Q):k=min(k,int((Q[i+1][2][0]+.05)*100))
    e0=k
    P.append((s0/100,e0/100+.02,g,tx))
for i,(b,e) in {}.items():# quiet first or last sounds the loudness test misses
    p=P[i];P[i]=(b or p[0],e or p[1],*p[2:])
for p in P: print('%.2f %.2f %s'%(p[0],p[1],p[3]))
TX=[p[3] for p in P]; P=[p[:3] for p in P]
import re
ST=[q[2] for q in Q]
words=[]
for (s,e,_g),tx,st in zip(P,TX,ST):
    ws=tx.split(); assert len(ws)==len(st),tx
    st=[s]+st[1:]+[e]; words+=[(w,st[k],st[k+1]-.02) for k,w in enumerate(ws)]
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/vo.mp3','-ar',str(SR),'-ac','1','b44.wav'],check=True)
a,_=sf.read('b44.wav',dtype='float32')
pre,post=.05,.10
sp=sum((e-s) for s,e,_ in P)/R; g=sum(x[2] for x in P); k=(END_LAST-.06-sp)/g
print('speech %.2f gaps %.2f gap scale %.3f'%(sp,g,k))
out=np.zeros(int(TOTAL*SR),'f'); t=.06; ph=[]
for i,(s,e,gap) in enumerate(P):
    lo=P[i-1][1] if i else 0; s0=max(0,s-pre,(lo+s)/2 if i else 0); hi=P[i+1][0] if i+1<len(P) else 99; e0=min(e+post,(e+hi)/2 if hi<90 else e+.3,len(a)/SR)
    x=a[int(s0*SR):int(e0*SR)].copy(); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
    sf.write('seg.wav',x,SR); subprocess.run(['ffmpeg','-v','error','-y','-i','seg.wav','-af',f'atempo={R}','seg2.wav'],check=True)
    y,_=sf.read('seg2.wav',dtype='float32'); st=max(0,int((t-(s-s0)/R)*SR)); n=min(len(y),len(out)-st); out[st:st+n]+=y[:n]
    ph.append(dict(s=t,e=t+(e-s)/R,src=s)); t+=(e-s)/R+gap*k
sf.write('vo.wav',out,SR)
wo=[];seen=set()
for w,s,e in words:
    i=max([j for j in range(len(P)) if P[j][0]<=s+.02] or [0]); f=lambda q:ph[i]['s']+(q-P[i][0])/R
    st=ph[i]['s'] if i not in seen else f(s); seen.add(i)
    wo.append(dict(w=w,s=round(max(st,ph[i]['s']-.03),3),e=round(min(max(f(e),st+.06),ph[i]['e']+.12),3),p=i))
assert len(seen)==len(P)
env=[float(np.sqrt((out[int(n/30*SR):int((n+1)/30*SR)]**2).mean())) for n in range(int(TOTAL*30))]
m=np.percentile(env,97); env=[round(min(1,x/m),3) for x in env]
json.dump(dict(total=TOTAL,phrases=ph,words=wo,env=env),open('timeline.json','w'))
for i,p in enumerate(ph): print(i,'%.2f-%.2f'%(p['s'],p['e']),' '.join(w['w'] for w in wo if w['p']==i))
