"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.13; END_LAST=58.9; TOTAL=63.0; SR=44100
Q=[(0.2, "You've left the gym, and this isn't your fucking bag.", [0.153, 0.242, 0.442, 0.642, 1.202, 1.522, 1.762, 2.122, 2.322, 2.722]), (0.2, 'Same bag. Same zip.', [3.794, 3.922, 4.642, 4.962]), (0.3, 'Not your fucking bag.', [5.602, 5.842, 6.042, 6.402]), (0.4, "There's four grand in it.", [7.111, 7.482, 7.682, 8.042, 8.162]), (0.2, "Right. It's your fucking bag.", [8.722, 9.442, 9.682, 9.962, 10.322]), (0.4, "Then there's a wig.", [11.175, 11.282, 11.442, 11.602]), (0.4, "Then there's a photo. Of you.", [12.669, 12.802, 13.042, 13.202, 14.162, 14.482]), (0.5, 'Fuck.', [15.362]), (0.4, 'You hold up the wig.', [16.322, 16.482, 16.642, 16.802, 17.042]), (0.2, "It's your fucking haircut.", [17.682, 17.922, 18.202, 18.562]), (0.4, "Phone rings. It's your own number.", [19.522, 19.762, 20.482, 20.682, 20.802, 21.162]), (0.2, 'Have you opened my bag?', [21.796, 21.882, 22.002, 22.322, 22.602]), (0.5, 'No.', [23.478]), (0.2, "What colour's the wig?", [23.975, 24.082, 24.362, 24.482]), (0.5, 'Brown.', [25.465]), (0.5, 'Fuck.', [26.082]), (0.2, "I've opened yours, mate.", [26.869, 27.082, 27.282, 27.602]), (0.3, 'And?', [28.495]), (0.2, "There's a shaker in here from March.", [28.935, 29.042, 29.282, 29.642, 29.762, 30.042, 30.242]), (0.2, "Don't open it.", [31.01, 31.202, 31.442]), (0.3, 'It fucking hissed at me.', [31.975, 32.162, 32.562, 32.882, 33.082]), (0.2, "Why've you got a photo of me?", [33.575, 33.722, 33.802, 33.922, 34.082, 34.402, 34.562]), (0.5, "He's gone quiet.", [35.189, 35.362, 35.522]), (0.2, 'Then you hear a woman.', [36.402, 36.642, 36.802, 36.962, 37.202]), (0.5, "Tea's ready, love!", [37.746, 38.122, 38.322]), (0.4, 'You know that voice.', [39.122, 39.482, 39.682, 39.922]), (0.2, "That's your fucking mum.", [40.722, 40.962, 41.282, 41.762]), (0.4, 'You run home.', [42.53, 42.682, 42.962]), (0.2, 'Look through the window.', [43.442, 43.602, 43.802, 43.922]), (0.3, "He's in your chair. In your slippers.", [44.629, 44.802, 44.962, 45.122, 45.815, 45.922, 46.162]), (0.2, 'Eating your fucking lasagne.', [46.962, 47.322, 47.522, 47.882]), (0.4, "He's been doing Tuesdays since April.", [48.709, 48.962, 49.162, 49.362, 50.042, 50.322]), (0.2, 'He got you that pay rise.', [51.042, 51.282, 51.402, 51.522, 51.802, 52.242]), (0.2, "That's what the fucking four grand is.", [52.669, 52.882, 53.042, 53.162, 53.522, 53.842, 54.082]), (0.2, 'You kick the door in.', [54.702, 54.802, 55.042, 55.242, 55.442]), (0.2, "MUM! THAT'S NOT ME!", [55.975, 56.482, 56.842, 57.042]), (0.5, 'She looks at him. She looks at you. She looks at him.', [57.762, 58.002, 58.162, 58.562, 58.989, 59.122, 59.282, 59.522, 60.162, 60.322, 60.562, 60.722]), (0.2, 'Which one of you does the washing up?', [61.474, 61.562, 61.682, 61.842, 62.002, 62.202, 62.322, 62.722]), (0.5, 'He puts his hand up.', [63.282, 63.522, 63.682, 63.842, 64.162]), (0.4, "You've never put your fucking hand up.", [64.642, 65.042, 65.362, 65.562, 65.722, 66.122, 66.322]), (0.5, "So now you're outside.", [66.93, 67.042, 67.282, 67.442]), (0.2, 'Four grand. No mum.', [68.642, 69.082, 69.522, 69.762]), (0.3, "And it's starting to rain.", [70.375, 70.482, 70.722, 71.122, 71.522]), (0.5, 'You look at the wig.', [71.922, 72.082, 72.202, 72.322, 72.562]), (0.7, 'You knock on next door.', [73.267, 73.322, 73.522, 73.682, 73.922])]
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
for i,(b,e) in {12:(23.02,23.52),17:(28.12,28.56)}.items():# quiet first or last sounds the loudness test misses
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
