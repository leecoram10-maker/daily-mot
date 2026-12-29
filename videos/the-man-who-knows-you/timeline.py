"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.13; END_LAST=58.9; TOTAL=63.0; SR=44100
Q=[(0.2, 'A man just hugged you in the street.', [0.161, 0.321, 0.641, 0.961, 1.241, 1.361, 1.441, 1.601]), (0.4, 'You have no idea who he is.', [2.401, 2.641, 2.881, 3.121, 3.601, 3.761, 3.921]), (0.3, "You remember me, don't you?", [4.791, 4.881, 5.361, 5.681, 6.001]), (0.5, 'Course you do.', [6.641, 6.961, 7.161]), (0.6, "You don't.", [7.894, 8.001]), (0.2, 'He asks how your back is.', [8.868, 8.961, 9.361, 9.521, 9.801, 10.001]), (0.6, 'You never told anyone about your back.', [10.801, 11.001, 11.201, 11.561, 11.841, 12.081, 12.401]), (0.2, 'He says you look tired.', [13.254, 13.401, 13.561, 13.681, 13.921]), (0.4, 'You were up at three again.', [14.865, 14.961, 15.081, 15.201, 15.481, 15.681]), (0.5, 'Good guess.', [16.614, 16.721]), (0.2, 'He says sorry about the milk.', [17.654, 17.801, 18.001, 18.321, 18.561, 18.681]), (0.5, 'What milk?', [19.574, 19.681]), (0.2, 'Nice jumper, though.', [20.601, 20.681, 21.121]), (0.2, "You've got the same one.", [21.601, 21.761, 21.881, 22.001, 22.321]), (0.5, 'Well... you did have. You lost it.', [22.961, 23.521, 23.761, 24.001, 24.601, 24.721, 25.041]), (0.2, "Now it's gone on too long to ask his name.", [25.681, 25.841, 26.081, 26.281, 26.521, 26.721, 26.961, 27.121, 27.401, 27.801]), (0.2, 'So you try and be clever.', [28.161, 28.481, 28.641, 28.841, 28.961, 29.161]), (0.3, 'How do we know each other again?', [29.948, 30.081, 30.241, 30.361, 30.481, 30.721, 30.881]), (0.2, "He laughs. You're so funny.", [31.738, 31.841, 32.703, 33.041, 33.441]), (0.2, "You're even funnier on the phone.", [34.081, 34.321, 34.561, 34.881, 35.001, 35.121]), (0.6, "You've never rung him.", [36.001, 36.321, 36.641, 36.881]), (0.2, "So you say you'd better get home.", [37.721, 37.841, 38.001, 38.241, 38.561, 38.721, 39.201]), (0.5, 'Same, he says.', [39.67, 40.311, 40.401]), (0.2, 'He walks your way.', [41.201, 41.361, 41.681, 42.161]), (0.2, 'Left at the shop.', [42.561, 42.801, 42.961, 43.361]), (0.2, 'Left at the postbox.', [43.761, 44.001, 44.081, 44.321]), (0.2, 'Down your road.', [45.201, 45.521, 46.041]), (0.2, 'You live round here, then?', [46.694, 46.801, 46.961, 47.201, 47.734]), (0.4, 'Two years now.', [48.121, 48.241, 48.561]), (0.8, "You've lived here two years.", [49.361, 49.641, 49.921, 50.481, 50.881]), (0.2, 'You stop at your door. So does he.', [51.921, 52.081, 52.281, 52.401, 52.881, 53.281, 53.521, 53.681]), (0.4, 'You pat your pockets. No keys.', [54.321, 54.481, 54.721, 54.841, 55.761, 56.001]), (0.7, "It's fine. He's got his.", [56.871, 57.241, 57.574, 57.761, 58.241]), (0.2, 'He wipes his feet.', [58.721, 58.841, 59.121, 59.361]), (0.2, 'He strokes your cat.', [60.001, 60.241, 60.561, 60.721]), (0.6, 'The cat loves him.', [61.441, 61.761, 62.081, 62.401]), (0.2, 'Then he goes upstairs,', [63.121, 63.361, 63.521, 63.761]), (0.2, 'pulls down the ladder...', [65.041, 65.361, 65.601, 65.721]), (0.7, 'and climbs into your loft.', [66.481, 66.801, 67.201, 67.561, 67.761]), (0.2, 'He pokes his head out.', [68.721, 68.774, 69.041, 69.201, 69.361]), (0.6, "You really don't remember me, do you?", [70.211, 70.321, 70.721, 71.081, 71.361, 71.521, 71.761]), (0.2, "And you don't want to be rude.", [72.321, 72.481, 72.601, 72.801, 72.921, 73.081, 73.241]), (0.5, 'So you say...', [73.841, 74.161, 74.321]), (0.2, 'Course I do. Night, mate.', [75.521, 75.761, 76.121, 76.481, 76.641])]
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
