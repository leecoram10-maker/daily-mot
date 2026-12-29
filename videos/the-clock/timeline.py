"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.2; END_LAST=58.9; TOTAL=63.0; SR=44100
Q=[(0.2, "A girl's just told the whole gym you were staring at her.", [0.082, 0.242, 0.642, 0.802, 1.082, 1.282, 1.682, 2.002, 2.082, 2.322, 2.802, 2.962]), (0.4, 'You were looking at the fucking clock.', [3.591, 3.682, 3.882, 4.042, 4.202, 4.362, 4.802]), (0.2, 'Music stops.', [6.109, 6.322]), (0.3, 'Everyone turns round.', [7.282, 7.762, 8.082]), (0.4, 'Some bloke drops a dumbbell for effect.', [8.962, 9.202, 9.602, 9.922, 10.042, 10.482, 10.802]), (0.2, 'I was looking at the clock.', [11.89, 12.082, 12.362, 12.522, 12.602, 12.722]), (0.3, 'What clock?', [13.662, 13.762]), (0.6, 'Behind you. Right fucking', [14.815, 14.962, 15.442, 15.762]), (0.4, "There's no clock.", [16.882, 17.122, 17.482]), (0.3, "There's a nail.", [18.322, 18.482, 18.642]), (0.4, "You've been caught staring at a fucking nail.", [19.442, 19.602, 19.762, 20.162, 20.522, 20.802, 20.855, 21.282]), (0.2, 'There was a clock.', [22.375, 22.482, 22.682, 22.802]), (0.3, "He's said there was a clock.", [23.57, 23.882, 24.042, 24.162, 24.402, 24.482]), (0.2, "Nobody's ever seen a fucking clock.", [25.549, 25.842, 26.162, 26.322, 26.482, 26.962]), (0.2, "Dave's been here nine years.", [27.442, 27.682, 27.842, 28.242, 28.482]), (0.2, 'Never been a clock, mate.', [29.271, 29.522, 29.642, 29.802, 30.002]), (0.4, 'Fuck off, Dave.', [30.772, 30.882, 31.322]), (0.3, 'What time was it, then?', [31.99, 32.082, 32.362, 32.482, 32.722]), (0.2, 'Good. Easy. You know this.', [33.328, 33.962, 34.442, 34.562, 34.802]), (0.5, "You've been staring at it for ten minutes...", [35.402, 35.522, 35.762, 36.082, 36.202, 36.322, 36.602, 36.802]), (0.5, "and you've got no fucking idea.", [37.602, 37.722, 37.922, 38.242, 38.802, 39.282]), (0.5, 'So you were staring for ten minutes.', [40.229, 40.282, 40.402, 40.642, 41.202, 41.442, 41.762]), (0.6, 'Fuck.', [42.722]), (0.2, "Now there's sides.", [43.762, 43.962, 44.242]), (0.2, 'The squat rack believes you.', [45.162, 45.282, 45.602, 45.842, 46.322]), (0.2, 'The treadmills want you dead.', [46.829, 46.922, 47.602, 47.842, 48.002]), (0.2, "An old boy's crying,", [48.802, 48.962, 49.122, 49.442]), (0.5, 'and he only came in for a piss.', [50.042, 50.122, 50.242, 50.482, 50.642, 50.802, 50.922, 51.042]), (0.2, 'Then you see him. Right at the back.', [51.922, 52.082, 52.322, 52.482, 53.202, 53.402, 53.522, 53.762]), (0.2, 'Little bloke. Stepladder.', [54.442, 54.642, 55.362]), (0.3, 'Carrying the fucking clock.', [56.442, 56.882, 57.202, 57.682]), (0.3, "THERE! HE'S GOT THE CLOCK!", [58.549, 59.082, 59.242, 59.402, 59.522]), (0.3, 'Everyone turns round.', [60.402, 60.882, 61.202]), (0.5, 'The door swings shut.', [62.059, 62.242, 62.482, 62.882]), (0.4, "He's pointing at the fucking toilets now.", [63.592, 63.882, 64.122, 64.282, 64.535, 64.882, 65.442]), (0.3, "So you're banned. For life.", [66.162, 66.282, 66.442, 67.095, 67.202]), (0.4, "You're stood outside in the rain, in your fucking shorts.", [67.975, 68.162, 68.562, 68.882, 69.042, 69.282, 69.522, 69.722, 69.922, 70.402]), (0.2, 'Bus is at six.', [71.339, 71.442, 71.602, 71.762]), (0.2, 'What time is it?', [72.362, 72.482, 72.722, 72.882]), (0.4, 'You look through the window.', [73.402, 73.522, 73.682, 73.882, 74.122]), (0.3, 'New battery. Back on the wall.', [74.882, 75.482, 76.002, 76.202, 76.322, 76.722]), (0.7, 'Right above her fucking head.', [77.202, 77.442, 77.842, 78.162, 78.642]), (0.2, 'She looks up.', [79.442, 79.722, 79.922])]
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
for i,(b,e) in {6:(13.45,None),34:(63.50,None)}.items():# quiet first or last sounds the loudness test misses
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
