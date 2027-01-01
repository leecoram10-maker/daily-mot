"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.05; END_LAST=60.2; TOTAL=62; SR=44100
Q=[(0.1, "Yuh mumma jus' wheelie past di police.", [0.138, 0.205, 0.445, 0.805, 1.365, 1.565, 1.725]), (0.15, 'Pon yuh bike.', [2.474, 2.685, 3.005]), (0.3, 'Dis morning, she say, "Mi can borrow it? Mi need milk."', [3.738, 3.845, 4.405, 4.565, 4.965, 5.125, 5.365, 5.685, 6.005, 6.205, 6.405]), (0.2, 'Yuh laugh.', [7.125, 7.445]), (0.1, 'Yuh give her di key.', [8.138, 8.245, 8.405, 8.525, 8.645]), (0.2, 'Yuh say, "Mind yuhself. It fast."', [9.262, 9.365, 9.765, 10.045, 10.725, 10.965]), (0.2, 'She say, "Mi have two bad knee."', [11.909, 12.005, 12.485, 12.805, 13.045, 13.365, 13.685]), (0.25, 'She put on her church hat.', [14.378, 14.485, 14.645, 14.805, 14.965, 15.285]), (0.1, 'She wobble.', [15.765, 16.005]), (0.1, 'She scream.', [16.725, 16.885]), (0.1, 'She hit di bin!', [17.738, 17.885, 18.045, 18.165]), (0.25, 'Yuh say, "Aww."', [18.919, 19.085, 19.445]), (0.3, 'One hour. No milk.', [20.405, 20.725, 21.365, 21.605]), (0.2, 'Two hours. No mumma.', [22.378, 22.565, 23.285, 23.525]), (0.2, 'Yuh call her.', [24.165, 24.325, 24.645]), (0.2, 'All yuh hear is wind.', [25.045, 25.285, 25.485, 25.725, 25.925]), (0.3, 'Yuh mate send yuh a video.', [26.618, 26.725, 27.045, 27.205, 27.325, 27.445]), (0.2, 'Is a wheelie.', [28.005, 28.165, 28.325]), (0.1, 'Is a church hat.', [28.938, 29.045, 29.205, 29.525]), (0.2, 'Yuh say, "Dat cyaan be..."', [30.005, 30.165, 30.685, 30.885, 31.205]), (0.3, 'She wave.', [31.818, 31.925]), (0.25, 'Another video.', [32.915, 33.045]), (0.1, 'She a race a bus.', [33.605, 33.765, 33.925, 34.245, 34.405]), (0.2, 'Di bus a lose.', [35.098, 35.245, 35.445, 35.605]), (0.25, 'Another one.', [36.578, 36.805]), (0.1, "Ten yout' a follow her.", [37.285, 37.565, 37.805, 37.925, 38.285]), (0.2, 'Dem call her "Big Sandra."', [38.485, 38.725, 38.965, 39.205, 39.525]), (0.2, 'Her name is Margaret!', [40.245, 40.485, 40.845, 41.045]), (0.3, 'Knock knock.', [41.989, 42.165]), (0.1, 'Police.', [42.725]), (0.2, 'Yuh say, "Officer, mi can explain."', [43.512, 43.605, 44.005, 44.645, 44.805, 44.965]), (0.25, 'Him say, "Yuh mumma lef\' her handbag."', [45.792, 45.925, 46.365, 46.485, 46.805, 46.965, 47.125]), (0.2, 'Him say, "Tell her di wheelie was fuckin\' beautiful."', [47.845, 48.085, 48.565, 48.685, 48.805, 49.085, 49.365, 49.765, 50.685]), (0.3, "Nine o'clock.", [51.445, 51.685]), (0.1, 'She reach home.', [52.405, 52.645, 52.965]), (0.1, 'One mirror.', [53.605, 53.845]), (0.1, 'No hat.', [54.565, 54.805]), (0.1, 'Mud pon her teeth.', [55.445, 55.685, 55.925, 56.085]), (0.25, 'Yuh bawl out, "Weh di bludclaat milk?!"', [56.645, 56.925, 57.285, 57.605, 57.765, 58.005, 58.645]), (0.3, 'She say, "Which milk?"', [59.285, 59.445, 60.045, 60.245]), (0.25, 'She give yuh back di key.', [60.872, 60.965, 61.125, 61.285, 61.445, 61.765]), (0.2, 'She say, "It alright. It a likkle slow."', [62.085, 62.245, 62.672, 62.805, 63.445, 63.605, 63.685, 64.005]), (0.3, 'Next morning, yuh go outside.', [64.725, 65.045, 65.738, 65.925, 66.085]), (0.2, 'Di bike gone.', [67.098, 67.285, 67.525]), (0.25, 'One note.', [68.325, 68.805]), (0.2, '"Gone fi milk."', [69.232, 69.525, 69.685])]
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
    lo=P[i-1][1] if i else 0; s0=max(0,s-{}.get(i,pre),(lo+s)/2 if i else 0); hi=P[i+1][0] if i+1<len(P) else 99; e0=min(e+post,(e+hi)/2 if hi<90 else e+.3,len(a)/SR)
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
print("missing",set(range(len(P)))-seen);assert len(seen)==len(P)
env=[float(np.sqrt((out[int(n/30*SR):int((n+1)/30*SR)]**2).mean())) for n in range(int(TOTAL*30))]
m=np.percentile(env,97); env=[round(min(1,x/m),3) for x in env]
json.dump(dict(total=TOTAL,phrases=ph,words=wo,env=env),open('timeline.json','w'))
for i,p in enumerate(ph): print(i,'%.2f-%.2f'%(p['s'],p['e']),' '.join(w['w'] for w in wo if w['p']==i))
