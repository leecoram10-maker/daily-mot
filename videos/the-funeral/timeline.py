"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.12; END_LAST=58.9; TOTAL=63.0; SR=44100
Q=[(0.2, 'You just said yeah.', [0.231, 0.32, 0.52, 0.88]), (0.4, 'to a speech at a funeral.', [1.52, 1.68, 1.84, 2.2, 2.32, 2.48]), (0.5, "You don't know who died.", [3.52, 3.6, 3.84, 4.0, 4.16]), (0.2, 'You only came in because it was raining.', [5.12, 5.32, 5.56, 5.76, 5.92, 6.16, 6.24, 6.44]), (0.2, 'A man whispered something.', [7.36, 7.52, 7.84, 8.44]), (0.6, 'You thought he said sandwich.', [9.2, 9.44, 9.6, 9.8, 10.08]), (0.2, 'So you wing it.', [11.12, 11.6, 11.76, 11.92]), (0.3, 'He was a very generous man.', [12.56, 12.8, 12.96, 13.12, 13.56, 13.92]), (0.5, 'Somebody laughs.', [14.64, 15.04]), (0.2, 'He never forgot a face.', [15.973, 16.08, 16.4, 16.68, 16.8]), (0.5, 'Forty people look at the floor.', [17.68, 18.08, 18.48, 18.6, 18.72, 19.12]), (0.2, 'And he always paid his way.', [19.58, 19.68, 20.0, 20.56, 20.72, 21.0]), (0.7, 'A man at the back has to leave the room.', [21.6, 21.76, 21.88, 22.0, 22.16, 22.48, 22.68, 22.8, 23.0, 23.12]), (0.2, "Now you're panicking. So you go bigger.", [23.92, 24.2, 24.4, 25.28, 25.68, 25.84, 26.0]), (0.4, 'He was like a brother to me.', [26.78, 26.88, 27.04, 27.28, 27.36, 27.84, 28.04]), (0.7, 'The whole room sits up.', [28.693, 28.84, 29.04, 29.4, 29.68]), (0.2, 'Were you close?', [30.304, 30.44, 30.56]), (0.5, 'Yeah.', [31.44]), (0.2, 'Did he leave you anything?', [32.213, 32.32, 32.48, 32.6, 32.72]), (0.2, "You don't want to look unloved.", [33.52, 33.64, 33.84, 33.96, 34.08, 34.24]), (0.5, 'Yeah. Loads.', [35.2, 35.84]), (0.8, 'Everyone starts writing.', [36.8, 37.36, 37.68]), (0.2, "Afterwards, they're all lovely.", [38.56, 39.2, 39.44, 39.76]), (0.2, 'They shake your hand.', [40.507, 40.64, 40.8, 40.96]), (0.5, 'They ask what car you drive.', [41.6, 41.76, 42.0, 42.2, 42.36, 42.48]), (0.2, 'Someone passes you the book of condolence.', [43.28, 43.76, 44.0, 44.16, 44.32, 44.44, 44.56]), (0.2, 'Name. Address.', [45.6, 46.24]), (0.5, 'Sort code.', [47.2, 47.52]), (0.7, 'Bit odd. You sign it anyway.', [48.3, 48.4, 49.04, 49.2, 49.4, 49.52]), (0.2, 'Then you ask the man next to you how he knew him.', [50.373, 50.44, 50.56, 50.76, 50.88, 51.12, 51.36, 51.56, 51.76, 52.0, 52.133, 52.32]), (0.5, 'He owed me nine grand.', [52.944, 53.04, 53.2, 53.36, 53.6]), (0.2, 'You ask the woman behind.', [54.467, 54.56, 54.76, 54.88, 55.24]), (0.8, 'Twelve.', [55.989]), (0.4, 'You look round the room.', [56.88, 57.04, 57.2, 57.44, 57.88]), (0.7, 'Nobody here is family.', [58.48, 58.96, 59.2, 59.36]), (0.5, 'Except you.', [60.24, 60.8]), (0.9, 'You just put it in writing.', [61.52, 61.76, 61.92, 62.04, 62.16, 62.76]), (0.6, 'Outside, your car goes past on the back of a truck.', [63.28, 64.0, 64.24, 64.48, 65.04, 65.413, 65.52, 65.68, 65.8, 66.0, 66.08]), (0.2, 'The man leans in and whispers again.', [66.86, 67.0, 67.28, 67.52, 67.84, 67.96, 68.4]), (0.6, 'This time, you hear him properly.', [69.12, 69.36, 69.84, 70.0, 70.16, 70.4]), (0.5, 'Are you good for the money?', [71.2, 71.36, 71.6, 71.76, 71.88, 72.0]), (0.2, 'And you go, yeah.', [72.78, 72.88, 73.04, 74.24])]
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
