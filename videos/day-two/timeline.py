"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.0; END_LAST=61.2; TOTAL=62; SR=44100
Q=[(0.25, 'Mi stuck pon dis toilet fifty minutes.', [0.08, 0.32, 0.64, 0.84, 1.04, 1.6, 2.0]), (0.25, 'Mi nuh sick.', [2.88, 3.04, 3.2]), (0.25, 'Mi train leg pon Monday.', [3.92, 4.16, 4.44, 4.68, 4.88]), (0.25, 'Fi sit down? Easy.', [5.893, 6.0, 6.2, 6.64]), (0.25, 'Mi drop like a piano off a balcony.', [7.28, 7.56, 7.76, 7.92, 8.08, 8.56, 8.68, 8.8]), (0.25, 'Is di getting up.', [10.56, 10.72, 10.88, 11.28]), (0.25, 'Mi grab di toilet roll holder.', [12.137, 12.24, 12.56, 12.72, 13.04, 13.28]), (0.25, 'It come off di wall.', [13.84, 14.08, 14.24, 14.4, 14.56]), (0.25, 'Den di light go off.', [15.2, 15.36, 15.52, 15.84, 16.0]), (0.25, 'It pon a sensor.', [16.48, 16.72, 16.88, 17.04]), (0.25, 'So now mi inna di dark,', [17.92, 18.16, 18.36, 18.48, 18.72, 18.88]), (0.25, "a wave mi arm like mi a land a fuckin' plane!", [19.44, 19.6, 19.88, 20.0, 20.24, 20.36, 20.44, 20.56, 20.72, 20.88, 21.36]), (0.25, 'Listen. Dis a mi own fault.', [22.32, 23.04, 23.2, 23.32, 23.52, 23.76]), (0.25, 'One month off. Den ten sets a squats.', [24.56, 24.8, 25.12, 25.68, 26.0, 26.24, 26.52, 26.64]), (0.25, 'Nuh do dat.', [27.52, 27.68, 27.92]), (0.25, "T'ree sets. Eight to ten reps.", [28.32, 28.64, 29.2, 29.44, 29.6, 29.76]), (0.25, 'Foot flat.', [30.4, 30.64]), (0.25, 'Knee follow yuh toe.', [31.28, 31.68, 31.973, 32.16]), (0.25, 'Go down slow.', [32.64, 32.8, 33.2]), (0.25, "Stop wid two reps lef' inna yuh.", [33.92, 34.28, 34.48, 34.64, 34.96, 35.147, 35.32]), (0.25, 'Den mi hear smaddy inna di next toilet.', [35.982, 36.04, 36.16, 36.48, 36.92, 37.08, 37.2, 37.52]), (0.25, 'Mi whisper, "Brother... help mi up."', [38.377, 38.44, 39.12, 39.92, 40.2, 40.32]), (0.25, 'It go quiet.', [41.013, 41.12, 41.28]), (0.25, 'Den one likkle voice say,', [42.0, 42.32, 42.56, 42.8, 43.2]), (0.25, '"Steve? Mi cyaan get up either."', [43.672, 44.4, 44.56, 44.8, 45.04, 45.2]), (0.25, 'It a Chad.', [45.973, 46.08, 46.24]), (0.25, 'Mi mek him do di ten wid mi.', [46.8, 46.96, 47.12, 47.24, 47.36, 47.56, 47.76, 47.92]), (0.25, 'Den di door open.', [48.453, 48.52, 48.64, 48.96]), (0.25, "A mi wife. Inna di men's toilet.", [49.52, 49.68, 49.84, 50.48, 50.68, 50.88, 51.28]), (0.25, 'She pull mi up wid one hand.', [52.04, 52.24, 52.4, 52.56, 52.68, 52.88, 53.12]), (0.25, 'Mi say, "How yuh a walk? Yuh do di ten wid wi!"', [53.669, 53.76, 54.16, 54.32, 54.48, 54.76, 55.147, 55.28, 55.44, 55.64, 55.84, 56.0]), (0.25, 'She say, "Mi do twelve."', [56.537, 56.64, 57.04, 57.2, 57.36]), (0.25, 'So mi tek one proud step.', [58.08, 58.2, 58.32, 58.72, 59.04, 59.36]), (0.25, 'Mi leg dem gone.', [59.96, 60.16, 60.56, 60.8]), (0.25, 'BLUDCLAAT!', [61.646]), (0.25, 'Straight back down pon di seat.', [63.213, 63.36, 63.6, 63.84, 64.0, 64.16])]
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
Q[10]=(0,*Q[10][1:]);P[10]=(*P[10][:2],0,P[10][3])
for i,(b,e) in {9:(16.5,0),10:(0,19.32),11:(19.32,0),13:(0,27.12),16:(0,31.08),22:(0,41.8),28:(0,51.74),29:(51.88,0),34:(0,62.58),35:(62.74,64.56)}.items():# soft consonants the loudness test misses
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
