"""python compose.py FRAMES_DIR OUT.mp4 [--still t1,t2,.. OUTDIR]"""
import sys, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D+'/../nuh-yuh-money']
import importlib.util
sp = importlib.util.spec_from_file_location('base_compose', D+'/../nuh-yuh-money/compose.py'); C = importlib.util.module_from_spec(sp); sys.modules['base_compose'] = C; sp.loader.exec_module(C)
from base_compose import *
C.REW = (12.68, 3.06, 7); C.HITS = [5.55, 7.54, 11.62, 24.05, 28.48, 36.0, 39.62]
C.YS = {'wheel':None, 'end':None, 'carry':1420, 'cow':1480, 'library':1380, 'nine':1430, 'police':1430, 'fine':1560, 'argue':1540}
def post(im, t, n):
    if n != 'old': return im
    g = im.convert('L'); s = ImageOps.colorize(g, (38,24,12), (255,238,200), mid=(170,128,82)); d = ImageDraw.Draw(s, 'RGBA'); random.seed(int(t*12))
    for _ in range(3): x = random.randint(0,W); d.line((x,0,x+random.randint(-8,8),H), fill=(255,245,220,90), width=2)
    for _ in range(14): x, y = random.randint(0,W), random.randint(0,H); q = random.randint(2,6); d.ellipse((x,y,x+q,y+q), fill=(40,26,14,150))
    return s
from PIL import ImageOps
def panel(im, t, cy, w, h):  # solid board so the pub sign behind doesn't clash with the words
    c, d = card(w, h, (20,34,30), GOLD, 40); put(im, c, W/2, cy, pop(t))
def cards(im, t, n):
    u = t-shot(t)[1]
    if n == 'carry': head(['ARRESTED','FOR BEING DRUNK... IN A PUB?'], t+.3, im, 270, [176,70], [RED,WHT])
    if n == 'swaying' and t > 7.5: panel(im, t-7.5, 220, 900, 250); head(['IN THE PUB!'], t-7.5, im, 220, [150], [GOLD], True, -3)
    if n == 'library' and t > 10.56: head(['SHHH!'], t-10.56, im, 205, [190], [WHT], True, 5)
    if n == 'wheel': head(['WHEEL','AND COME AGAIN!'], t-11.56, im, 1420, [230,118], [GOLD,WHT], True, 4)
    if n == 'one': panel(im, u, 250, 720, 350); head(['FRIDAY','7:00 PM'], u, im, 250, [120,150], [WHT,GOLD])
    if n == 'nine':
        k = min(9, int(max(0,(t-15.42)/.085))); c, d = card(620, 250, CRM, GOLD); txt(d, 310, 62, '11:00 PM', 62, (110,110,118)); txt(d, 310, 164, f'PINTS: {k}', 128, RED if k == 9 else BLK); put(im, c, W/2, 250, pop(u))
    if n == 'law' and t > 24.0: head(['CRIME!'], t-24.0, im, 300, [270], [RED], True, -5)
    if n == 'old': head(['LAW SINCE','1872'], t-24.72, im, 290, [110,250], [WHT,GOLD], False, 0, 'Licensing Act 1872, section 12') if t > 24.72 else None
    if n == 'fine' and t > 27.05: panel(im, t-27.05, 290, 800, 430); head(['FINE: UP TO','£200'], t-27.08, im, 290, [110,240], [WHT,RED], True, 0)
    if n == 'cow': head(['DRUNK IN CHARGE','OF A COW'], t-30.3, im, 255, [112,170], [WHT,GOLD], True, -2) if t > 30.3 else None
    if n == 'barman':
        if t < 35.6: head(['DI BARMAN TOO?'], u, im, 200, [122], [WHT])
        else: panel(im, t-35.6, 290, 900, 450); head(['FINE: UP TO','£1,000'], t-35.64, im, 290, [104,220], [WHT,RED], True, 0, 'Licensing Act 2003, section 141')
    if n == 'argue':
        if t > 38.0: head(['DEM SELL IT'], t-38.0, im, 200, [140], [GRN if 0 else GOLD])
        if t > 39.6: head(['DEM FINE YUH'], t-39.6, im, 360, [140], [RED], True)
    if n == 'end':
        panel(im, u, 342, 940, 560)
        if t < 41.66: head(['SO...'], u, im, 342, [200], [WHT])
        for s, tt, bg in (('GUILTY',41.68,RED),('NOT GUILTY',42.7,GRN)):
            if t > tt: c, d = card(800, 170, bg, WHT, 85); txt(d, 400, 84, s, 128, WHT); put(im, c, W/2, 210+(bg == GRN)*265, pop(t-tt)*(1+.025*math.sin((t-tt)*7)))
        if t > 42.54: head(['OR'], t-42.54, im, 342, [76], [GOLD])
        if t > 43.3: head(['YUH DECIDE'], t-43.3, im, 1400, [140], [GOLD], False, 0, 'England & Wales. Not legal advice.')
C.post, C.cards = post, cards
if __name__ == '__main__': C.main()
