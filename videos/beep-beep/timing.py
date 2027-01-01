"""word timings from the transcript of audio/voice.mp3, moved to match the edits in prep.py, + caption lines"""
FPS = 30; DUR = 48.4
def m(r): return (r+.45+(.9 if r > 17.6 else 0)-(.5 if r > 43.1 else 0))/1.05
RAW = """Yuh .08 .14|get .18 .3|a .34 .42|criminal .48 .84|record... .9 1.18
fi 1.42 1.48|a 1.54 1.64|BEEP! 1.8 2.3
Yuh 2.44 2.5|never 2.72 2.96|hit 3 3.14|nobody. 3.22 3.64
Yuh 3.86 3.92|never 4.1 4.34|tief 4.4 4.62|nutten. 4.8 5.14
A 5.36 5.42|just 5.48 5.62|likkle 5.66 5.88|horn! 5.94 6.32
So 6.56 6.66|how 6.72 6.84|di 6.88 6.96|bl**dclaat 7.14 7.68
beep 7.76 7.97|tun 8 8.18|crime?! 8.26 8.6
Wheel, 8.9 9.22|and 9.42 9.52|come 9.62 9.78|again! 9.84 10.18
Two 10.62 10.74|o'clock 10.78 11.06|a 11.1 11.18|mawnin. 11.24 11.64
Yuh 12 12.08|reach 12.14 12.34|yuh 12.36 12.44|bredda 12.48 12.7|yard. 12.76 13.06
Yuh 13.36 13.42|coulda 13.48 13.66|knock. 13.72 14.04
Yuh 14.34 14.4|coulda 14.44 14.64|ring 14.68 14.8|him 14.84 14.94|phone. 15.04 15.4
But 15.76 15.9|yuh 15.96 16.08|lazy. 16.24 16.74
BEEEEP! 17.05 17.5
Baby 17.82 18.12|start 18.2 18.48|bawl. 18.6 18.98
Dog 19.24 19.48|start 19.58 19.82|bark. 19.92 20.26
Granny 20.48 20.72|fly 20.88 21.04|outta 21.08 21.32|bed 21.36 21.48
wid 21.52 21.64|rolling 21.76 22.08|pin! 22.18 22.42
Every 22.66 22.96|light 23.06 23.26|inna 23.3 23.44|di 23.5 23.58|street 23.66 23.9
come 23.96 24.1|on... 24.18 24.38
and 24.64 24.76|one 24.92 25.04|a 25.1 25.16|dem 25.22 25.44|BLUE. 25.74 26.14
Now 26.56 26.68|hear 26.76 26.94|dis: 27 27.22
when 27.58 27.68|yuh 27.7 27.8|car 27.84 28.04|park 28.14 28.38|up, 28.44 28.58
yuh 28.86 28.92|cyaan 29.1 29.42|beep 29.48 29.66
fi 29.7 29.8|call 29.86 30.12|nobody. 30.24 30.7
Not 30.98 31.12|at 31.16 31.3|night. 31.36 31.64
Not 31.94 32.08|even 32.16 32.34|lunchtime! 32.46 33.18
Horn 33.48 33.76|a 33.9 34|fi 34.04 34.16|danger. 34.34 34.8
Court 35.1 35.3|can 35.34 35.52|fine 35.58 35.74|yuh 35.78 35.86
up 35.9 36|to 36.04 36.1|£1,000. 36.16 37.18
And 37.44 37.52|it 37.56 37.64|real! 37.8 38.14
In 38.42 38.52|2025, 38.68 39.46
one 39.74 39.9|van 40.02 40.2|man 40.26 40.44|beep 40.56 40.74|fi 40.8 40.82|him 40.84 40.98|friend 41.06 41.24
outside 41.34 41.7|a 41.72 41.8|train 41.84 42.06|station. 42.16 42.62
£266! 43.74 44.78
Plus 45 45.26|a 45.3 45.36|criminal 45.42 45.76|conviction. 45.82 46.48
So... 46.84 47.08
guilty? 47.54 47.92
Or 48.28 48.38|not 48.46 48.64|guilty? 48.72 49.1"""
LINES = [[(w.rsplit(' ',2)[0], m(float(w.rsplit(' ',2)[1])), m(float(w.rsplit(' ',2)[2]))) for w in l.split('|')] for l in RAW.split('\n')]
LINES = [[(a,b,18.1 if a == 'BEEEEP!' else c) for a,b,c in l] for l in LINES]
SHOTS = [('blast',0,.5),('nick',.5,2.72),('never',2.72,5.5),('likkle',5.5,6.62),('rass',6.62,8.78),('wheel',8.78,10.16),('REWIND',10.16,10.5),('arrive',10.5,13.05),('coulda',13.05,15.38),('lean',15.38,16.6),('beep',16.6,18.22),('baby',18.22,19.5),('dog',19.5,20.72),('gran',20.72,22.78),('lights',22.78,26.4),('law',26.4,30.7),('night',30.7,31.68),('noon',31.68,33.08),('danger',33.08,34.6),('court',34.6,36.86),('van',36.86,42.36),('guilty',42.36,45.26),('end',45.26,48.4)]
