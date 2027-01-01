"""python compose.py FRAMES_DIR OUT.mp4 [--still t1,t2,.. OUTDIR]"""
import sys, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D+'/../nuh-yuh-money']
import importlib.util
sp = importlib.util.spec_from_file_location('base_compose', D+'/../nuh-yuh-money/compose.py'); C = importlib.util.module_from_spec(sp); sys.modules['base_compose'] = C; sp.loader.exec_module(C)
from base_compose import *
C.REW = (10.16, 2.6, 7); C.HITS = [.03, .5, 2.14, 5.86, 7.84, 8.9, 16.64, 20.9, 25.29, 28.5, 30.1, 35.3, 39.47, 42.62, 44.5, 47.86]
C.YS = {'wheel':None, 'end':None, 'beep':None, 'blast':None, **{k:1490 for k in ('nick','never','likkle','rass','arrive','coulda','lean','baby','dog','gran','lights','law','night','noon','danger','court','van','guilty')}}
def post(im, t, n):
    if n == 'lights' and t > 25.29: k = .5+.5*math.sin((t-25.29)*22); return Image.blend(im, Image.new(im.mode, im.size, (30,90,255)), .2*k)
    if n == 'noon' and t < 31.78: return Image.blend(im, Image.new(im.mode, im.size, (255,250,225)), cl((31.78-t)/.1)*.8)
    if n == 'nick' and t < .6: return Image.blend(im, Image.new(im.mode, im.size, (255,255,255)), cl((.6-t)/.1)*.8)
    return im
def panel(im, t, cy, w, h):
    c, d = card(w, h, (20,34,30), GOLD, 40); put(im, c, W/2, cy, pop(t))
def cards(im, t, n):
    u = t-shot(t)[1]
    if n == 'blast': head(['BEEEEP!'], t+.3, im, 1480, [270], [GOLD], False, -6+3*math.sin(t*60))
    if n == 'nick': head(['CRIMINAL RECORD','FOR A BEEP?!'], t-.5+.05, im, 205, [118,138], [RED,WHT], True)
    if n == 'never':
        c, d = card(840, 240, CRM, GOLD)
        for i, (s, a) in enumerate(((3.5,'HIT SOMEBODY'),(5.0,'TIEF SOMETHING'))):
            y = 68+i*104; txt(d, 50, y, a, 72, BLK, an='lm')
            if t > s: d.text((800,y+10), 'NO', font=F(max(8,int(86*pop(t-s)))), fill=RED, anchor='rm')
        put(im, c, W/2, 220, pop(u))
    if n == 'likkle' and t > 5.86: head(['"LIKKLE"'], t-5.86, im, 210, [170], [GOLD], False, -4)
    if n == 'rass' and t > 8.25: head(['A CRIME?!'], t-8.25, im, 200, [180], [RED], True, -5)
    if n == 'wheel': head(['WHEEL','AND COME AGAIN!'], t-8.84, im, 1420, [230,118], [GOLD,WHT], True, 4)
    if n == 'arrive':
        c, d = card(620, 230, (16,18,26), (90,100,130)); d.text((330,128), '2:00' if int(t*2.5)%2 else '2 00', font=F(190), fill=(255,70,60), anchor='mm'); d.text((610,190), 'AM', font=F(60), fill=(255,70,60), anchor='rm'); put(im, c, W/2, 230, pop(u))
    if n in ('coulda','lean'):
        i = 2 if n == 'lean' else int(t > 14.0); c, d = card(800, 250, CRM, RED if i == 2 else GRN); txt(d, 400, 62, f'OPTION {i+1}', 66, (110,110,118)); txt(d, 400, 168, ('KNOCK','RING HIM','BE LAZY')[i], 130, RED if i == 2 else GRN); put(im, c, W/2, 235, pop(t-(13.05,14.0,15.38)[i]))
    if n == 'beep': head(['BEEEEP!'] , t-16.62, im, 1480, [270+int(50*cl((t-16.6)/1.5))], [GOLD], True, -6+3*math.sin(t*60))
    if n == 'baby': head(['BABY: AWAKE'], u-.05, im, 200, [130], [WHT], True, -3)
    if n == 'dog': head(['DOG: AWAKE'], u-.05, im, 200, [130], [WHT], True, 3)
    if n == 'gran': head(['GRANNY: ARMED'], t-20.95, im, 200, [128], [RED], True, -3) if t > 20.95 else None
    if n == 'law':
        if 28.0 < t < 30.1: head(['CAR PARKED?','NO BEEPING'], t-28.0, im, 205, [110,150], [WHT,RED], True, 0, 'unless a moving vehicle is a danger')
        if t >= 30.1: head(['NOBODY!'], t-30.1, im, 200, [180], [RED], True, -4)
    if n in ('night','noon'): c, d = card(800, 250, CRM, RED); txt(d, 400, 62, '2:00 AM' if n == 'night' else '1:00 PM', 66, (110,110,118)); txt(d, 400, 168, 'NO.' if n == 'night' else 'STILL NO.', 130, RED); put(im, c, W/2, 235, pop(u))
    if n == 'danger': head(['DANGER?','BEEP!'], u, im, 260, [140,200], [WHT,(90,230,120)], True, -3, 'Highway Code, rule 112')
    if n == 'court':
        nl = t > 35.3; c, d = card(760, 270, CRM, RED); txt(d, 380, 62, 'FINE: UP TO', 66, (110,110,118)); txt(d, 380, 178, '£1,000' if nl else '...', 160, RED); put(im, c, W/2, 250, pop(t-35.3) if nl else pop(u))
    if n == 'van' and t > 37.0: head(['REAL CASE','2025'], t-37.0, im, 215, [100,170], [WHT,GOLD], True, -3)
    if n == 'guilty':
        c, d = card(880, 300, CRM, RED)
        if t > 42.55: d.text((450,94), '£266 TO PAY', font=F(max(8,int(120*pop(t-42.55)))), fill=RED, anchor='mm')
        if t > 44.45: d.text((450,226), '+ CONVICTION', font=F(max(8,int(112*pop(t-44.45)))), fill=BLK, anchor='mm')
        put(im, c, W/2, 255, pop(u))
    if n == 'end':
        panel(im, u, 342, 940, 560)
        if t < 45.99: head(['SO...'], u, im, 342, [200], [WHT])
        for s, tt, bg in (('GUILTY',45.99,RED),('NOT GUILTY',46.8,GRN)):
            if t > tt: c, d = card(800, 170, bg, WHT, 85); txt(d, 400, 84, s, 128, WHT); put(im, c, W/2, 210+(bg == GRN)*265, pop(t-tt)*(1+.025*math.sin((t-tt)*7)))
        if t > 46.69: head(['OR'], t-46.69, im, 342, [76], [GOLD])
        if t > 47.45: head(['YUH DECIDE'], t-47.45, im, 1120, [140], [GOLD], False, 0, 'England & Wales. Not legal advice.')
C.post, C.cards = post, cards
if __name__ == '__main__': C.main()
