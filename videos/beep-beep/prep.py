"""voice.mp3 -> vo.mp3: takes out the beep tones (real horns go there in mix.py), stretches the big beep, 1.05x speed. Also writes env.json"""
import subprocess, numpy as np, soundfile as sf, json, os
A = os.path.dirname(os.path.abspath(__file__)); SR = 44100
x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+'/audio/voice.mp3','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,'f4').copy()
s = lambda t: int(t*SR); z = lambda d: np.zeros(s(d),'f4')
for a,b in ((1.76,2.3),(7.73,8.0),(16.98,17.6)): x[s(a):s(b)] = 0
y = np.concatenate([z(.45),x[:s(17.6)],z(.9),x[s(17.6):s(42.9)],x[s(43.4):]]); sf.write('/tmp/b6.wav',y,SR)
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/b6.wav','-af','atempo=1.05','-b:a','192k',A+'/audio/vo.mp3'],check=True)
v = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+'/audio/vo.mp3','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,'f4'); n = SR//30
r = [float(np.sqrt((v[i*n:(i+1)*n]**2).mean())) if len(v) > i*n else 0. for i in range(1452)]; k = np.percentile([q for q in r if q > .01],70); json.dump([round(min(1,q/k),3) for q in r],open(A+'/env.json','w')); print(len(v)/SR)
