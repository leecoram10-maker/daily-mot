import sys; sys.path.insert(0,'.'); import lib as L, time, bpy
L.reset(); L.garden(); L.setup(1100,800,12); a=L.camera(); a((0,-17,4),(0,0,2.9),55)
you=L.Person(top=(70,150,150)); you.pose(loc=(-3.1,0,0),brow=(1,1),mouth='flat',amt=.6,lids=(1,1))
t=L.Person(bare=True,bottom=(240,80,140),hat='bucket',chain=True,shades=True); t.pose(loc=(-.9,0,0),L=(-1.3,-.3,1.9),R=(1.3,-.2,1.6))
c=L.Person(top=(215,245,40),bottom=(28,30,44),hat='bobby',hivis=True,tash=True,haircol=(120,70,30)); c.pose(loc=(-5.3,0,0),tilt=(1,1),mouth='frown')
d=L.Person(top=(28,32,56),bottom=(28,30,44),hat='wpc',hair='curls',haircol=(190,140,70)); d.pose(loc=(1.3,0,0))
m=L.LawMan(); m.pose(loc=(4.3,0,0),lids=(.1,.4),mouth='smirk',R=(1.6,-.9,1.6),look=(-.3,0),tilt=(.6,-.3),brow=(0,.6)); g,tip=L.scales(m.root,(0,0,0)); g.parent=m.arm[1].h; tip(10)
bpy.context.scene.render.filepath=sys.argv[1]; s=time.time(); bpy.ops.render.render(write_still=True); print('T',time.time()-s)
