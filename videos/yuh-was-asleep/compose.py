"""python compose.py FRAMES_DIR OUT.mp4 [--still t1,t2,.. OUTDIR]"""
import sys, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D+'/../nuh-yuh-money']
import importlib.util
sp = importlib.util.spec_from_file_location('base_compose', D+'/../nuh-yuh-money/compose.py'); C = importlib.util.module_from_spec(sp); sys.modules['base_compose'] = C; sp.loader.exec_module(C)
from base_compose import *
C.REW = (12.32, 3.12, 8); C.HITS = [2.34, 6.72, 9.22, 10.98, 30.3, 31.14, 35.84, 41.94, 46.2]
C.YS = {'wheel':None, 'end':None, 'drag':1400, 'law':1500, 'asleep':1420, 'points':1500, 'argue':1540, 'prove':1480, 'nah':1440, 'key':1560}
ZF = ImageFont.truetype(D+'/../nuh-yuh-money/fonts/Lilita.ttf', 130)
ZS = {'asleep':(620,640), 'snail':(640,560), 'backseat':(330,720), 'end':(860,980), 'knock':(300,800), 'crash':(470,600)}
def post(im, t, n):
    if n not in ZS or (n == 'backseat' and t < 22.3) or (n == 'knock' and t > 25.6): return im
    im = im.convert('RGBA'); x, y = ZS[n]
    for i in range(3):
        k = (t*.62+i/3)%1; s = Image.new('RGBA', (190,190)); ImageDraw.Draw(s).text((95,95), 'Z', font=ZF, fill=(255,255,255,255), stroke_width=9, stroke_fill=(30,40,110,255), anchor='mm'); z = .35+.85*k; s = s.resize((int(190*z),)*2, Image.LANCZOS).rotate(14*math.sin(k*7+i), resample=Image.BICUBIC); s.putalpha(s.getchannel('A').point(lambda v, q=min(1,k*6,(1-k)*3): int(v*q))); im.alpha_composite(s, (max(0,int(x+150*k+35*math.sin(k*6)-s.width/2)), max(0,int(y-330*k-s.height/2))))
    return im.convert('RGB')
def panel(im, t, cy, w, h):  # solid board so the pub sign behind doesn't clash with the words
    c, d = card(w, h, (20,34,30), GOLD, 40); put(im, c, W/2, cy, pop(t))
def cards(im, t, n):
    u = t-shot(t)[1]
    if n == 'drag': head(['ARRESTED','FOR SLEEPING IN YUH OWN CAR?'], t+.3, im, 250, [176,66], [RED,WHT])
    if n == 'snail':
        k = t > 4.9; c, d = card(700, 250, CRM, GOLD); txt(d, 350, 62, 'ENGINE' if k else 'SPEED', 66, (110,110,118)); txt(d, 350, 164, 'OFF' if k else '0 MPH', 132, RED); put(im, c, W/2, 250, pop(t-4.9 if k else u))
    if n == 'crash' and t > 9.2: head(['*TINK*'], t-9.2, im, 250, [190], [GOLD], True, -5)
    if n == 'wheel': head(['WHEEL','AND COME AGAIN!'], t-10.92, im, 1420, [230,118], [GOLD,WHT], True, 4)
    if n == 'bar': panel(im, u, 250, 860, 350); head(["NEW YEAR'S EVE",'11:42 PM'], u, im, 250, [110,150], [WHT,GOLD])
    if n == 'nah' and t > 17.8: head(['MI NAH DRIVE!'], t-17.8, im, 200, [140], [GOLD], True, -3)
    if n == 'law':
        if 27.4 < t < 30.2: head(['NO DRIVING','NEEDED'], t-27.4, im, 230, [150,150], [WHT,GOLD], True)
        if t > 30.28: head(['CRIME!'], t-30.28, im, 250, [250], [RED], True, -5, 'Road Traffic Act 1988, section 5')
    if n == 'points':
        if t < 32.64: head(['10 POINTS','OR A BAN'], t-30.96, im, 230, [180,120], [RED,WHT], True) if t > 30.96 else None
        else: head(['FINE: UP TO','£2,500'], t-32.66, im, 240, [104,220], [WHT,RED], True)
    if n == 'prison': head(['UP TO 3 MONTHS','IN PRISON'], u, im, 230, [120,170], [WHT,RED], True)
    if n == 'prove':
        if t < 37.64: head(['DI ONLY WAY OUT?'], u, im, 200, [124], [WHT])
        else: head(['PROVE IT',"YUH WASN'T GOING TO DRIVE"], t-37.66, im, 235, [180,74], [GOLD,WHT], True)
    if n == 'key' and t > 41.8: head(['EXHIBIT A'], t-41.8, im, 200, [170], [GOLD], True, -4)
    if n == 'argue':
        if t > 43.4: head(['DRIVE? TROUBLE.'], t-43.4, im, 200, [126], [GOLD])
        if t > 45.34: head(['SLEEP? TROUBLE.'], t-45.34, im, 350, [126], [RED], True)
    if n == 'end':
        panel(im, u, 342, 940, 560)
        if t < 47.66: head(['SO...'], u, im, 342, [200], [WHT])
        for s, tt, bg in (('GUILTY',47.68,RED),('NOT GUILTY',48.62,GRN)):
            if t > tt: c, d = card(800, 170, bg, WHT, 85); txt(d, 400, 84, s, 128, WHT); put(im, c, W/2, 210+(bg == GRN)*265, pop(t-tt)*(1+.025*math.sin((t-tt)*7)))
        if t > 48.42: head(['OR'], t-48.42, im, 342, [76], [GOLD])
        if t > 49.25: head(['YUH DECIDE'], t-49.25, im, 1420, [140], [GOLD], False, 0, 'England & Wales. Not legal advice.')
C.post, C.cards = post, cards
if __name__ == '__main__': C.main()
