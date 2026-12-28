"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.05; END_LAST=59.9; TOTAL=63.0; SR=44100
Q=[(0.2, "You're benching alone.", [0.08, 0.32, 0.96]), (0.2, 'Four reps done.', [1.84, 2.08, 2.48]), (0.3, 'One more.', [3.12, 3.36]), (0.4, 'It goes down lovely.', [4.16, 4.4, 4.72, 5.28]), (0.35, 'It does not fucking move.', [6.4, 6.56, 6.88, 7.36, 7.92]), (0.3, 'You push.', [8.88, 9.12]), (0.3, 'Nothing.', [10.08]), (0.45, 'You push harder.', [10.88, 11.04, 11.36]), (0.5, 'You fart.', [12.32, 12.56]), (0.2, "There's a bloke right there.", [13.44, 13.64, 13.76, 14.24, 14.56]), (0.25, 'You could just ask for help.', [15.2, 15.36, 15.52, 15.68, 15.92, 16.2]), (0.4, "You'd rather die.", [16.76, 17.16, 17.44]), (0.2, 'So you close your eyes.', [18.4, 18.88, 19.2, 19.44, 19.6]), (0.35, "Like it's a long pause.", [20.48, 20.6, 20.8, 20.96, 21.56]), (0.25, 'You alright, mate?', [22.384, 22.48, 22.84]), (0.15, 'Yeah.', [23.4]), (0.35, 'Slow reps.', [24.24, 24.56]), (0.2, 'He nods.', [25.44, 25.6]), (0.2, 'Respect.', [26.549]), (0.4, 'And he leaves.', [27.493, 27.6, 27.72]), (0.2, 'You try tipping it.', [28.64, 28.84, 29.04, 29.44]), (0.25, 'You put the clips on.', [29.92, 30.08, 30.2, 30.32, 30.64]), (0.45, 'Of course you fucking did.', [31.326, 31.44, 31.84, 32.08, 32.6]), (0.25, 'An hour goes by.', [33.2, 33.36, 33.6, 33.92]), (0.3, "Someone asks how many sets you've got left.", [34.64, 35.04, 35.44, 35.6, 35.84, 36.12, 36.32, 36.48]), (0.45, 'You say one.', [37.32, 37.56, 37.92]), (0.25, 'The lights go off.', [38.627, 38.72, 39.12, 39.28]), (0.45, 'The door locks.', [40.04, 40.16, 40.56]), (0.2, 'Day two.', [41.52, 41.84]), (0.35, 'A cleaner hoovers round you.', [42.48, 42.64, 43.08, 43.44, 43.76]), (0.2, 'Day four.', [44.4, 44.72]), (0.25, "A personal trainer's using you to teach a class.", [45.4, 45.52, 46.0, 46.64, 46.88, 47.04, 47.16, 47.4, 47.52]), (0.15, 'See that?', [48.32, 48.56]), (0.35, 'Time under tension.', [49.2, 49.52, 49.84]), (0.2, 'Day nine.', [50.72, 50.96]), (0.25, "You've got a beard.", [51.72, 51.92, 52.053, 52.16]), (0.35, "You've got a plaque.", [52.933, 53.08, 53.2, 53.36]), (0.2, 'Your mum visits.', [54.24, 54.4, 54.64]), (0.3, 'Just ask someone, love.', [55.632, 55.76, 56.08, 56.48]), (0.15, 'Mum.', [57.12]), (0.5, "I've fucking got it.", [58.0, 58.24, 58.72, 59.04]), (0.3, 'Then you hear a voice.', [59.76, 60.24, 60.4, 60.56, 60.64]), (0.4, 'The next bench along.', [61.44, 61.6, 61.92, 62.36]), (0.4, 'Mate... are you stuck as well?', [63.024, 63.84, 64.0, 64.16, 64.4, 64.68]), (0.2, 'Nah.', [65.328]), (0.45, 'Slow reps.', [66.16, 66.48]), (0.0, 'Same.', [67.62])]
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
for i,(b,e) in {4:(6.41,0),40:(57.9,0),43:(62.93,0),27:(0,41.12),22:(31.27,0)}.items():# quiet first or last sounds the loudness test misses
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
