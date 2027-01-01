"""Blender toolkit for the Di Law Man videos: materials, shapes, posable cast, sets. Front of everybody is -Y."""
import bpy, bmesh, math, random, os, tempfile
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); LIL = HERE+'/fonts/Lilita.ttf'
rad = math.radians
def reset():
    global S, col, M
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; col = S.collection; M = {}
def lin(c): return [((v/255)/12.92 if v/255 <= .04045 else ((v/255+.055)/1.055)**2.4) for v in c]
def mat(c, rough=.55, metal=0, bump=0, bscale=8, emit=0):
    k = (tuple(c), rough, metal, bump, bscale, emit)
    if k in M: return M[k]
    m = bpy.data.materials.new('m'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(c), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = emit
    if bump:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bscale; u = n.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .05
        q = n.new('ShaderNodeTexCoord'); l.new(q.outputs['Object'], t.inputs['Vector']); l.new(t.outputs[0], u.inputs['Height']); l.new(u.outputs['Normal'], b.inputs['Normal'])
    M[k] = m; return m
def brick(c1=(168,78,54), c2=(142,62,44), mortar=(200,190,175), scale=1.6):
    m = bpy.data.materials.new('brick'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    t = n.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value = scale
    for k, c in (('Color1',c1),('Color2',c2),('Mortar',mortar)): t.inputs[k].default_value = (*lin(c),1)
    q = n.new('ShaderNodeTexCoord'); x = n.new('ShaderNodeMapping'); x.inputs['Rotation'].default_value = (rad(90),0,0)
    l.new(q.outputs['Object'], x.inputs['Vector']); l.new(x.outputs['Vector'], t.inputs['Vector']); l.new(t.outputs['Color'], n['Principled BSDF'].inputs['Base Color']); n['Principled BSDF'].inputs['Roughness'].default_value = .9; return m
GOLD = lambda: mat((255,190,50), .22, 1); BLACK = lambda: mat((8,8,8), .25); WHITE = lambda: mat((250,250,248), .3)
def empty(loc=(0,0,0), parent=None):
    o = bpy.data.objects.new('e', None); o.location = loc; o.parent = parent; col.objects.link(o); return o
def link(me, m, parent=None, smooth=True):
    me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    o = bpy.data.objects.new('o', me); col.objects.link(o); o.parent = parent; return o
def ball(loc, sc, m, parent=None, rot=(0,0,0), cut=None, seg=32):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2, radius=1)
    if cut: bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=cut[0], plane_no=cut[1], clear_inner=True)
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); o = link(me, m, parent)
    o.location = loc; o.scale = sc if hasattr(sc,'__len__') else (sc,)*3; o.rotation_euler = rot; return o
def tube(pts, r, m, parent=None, res=6):
    c = bpy.data.curves.new('t','CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 3; c.use_fill_caps = True
    s = c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u = True; s.order_u = min(4,len(pts)); s.resolution_u = res
    for i, p in enumerate(pts): s.points[i].co = (*p,1); s.points[i].radius = r[i] if hasattr(r,'__len__') else r
    c.materials.append(m); o = bpy.data.objects.new('t', c); col.objects.link(o); o.parent = parent; return o
def cyl(a, b, r, m, parent=None, r2=None, bev=0, seg=32):
    a, b = Vector(a), Vector(b); d = b-a; bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); o = link(me, m, parent)
    o.matrix_local = Matrix.Translation((a+b)/2) @ d.to_track_quat('Z','Y').to_matrix().to_4x4()
    x = o.modifiers.new('b','BEVEL'); x.width = bev or min(.02, r*.3); x.segments = 3 if bev else 1; x.limit_method = 'ANGLE'; return o
def box(loc, size, m, parent=None, rot=(0,0,0), bev=.04):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v,'co',Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))) for v in bm.verts]
    me = bpy.data.meshes.new('x'); bm.to_mesh(me); bm.free(); o = link(me, m, parent, False); o.location = loc; o.rotation_euler = rot
    if bev: x = o.modifiers.new('b','BEVEL'); x.width = bev; x.segments = 3
    return o
def torus(loc, R, r, m, parent=None, rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=10); o = bpy.context.object; o.data.materials.append(m)
    o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons)); o.parent = parent; o.location = loc; o.rotation_euler = rot; return o
def pic(img, w, h, loc, rot=(0,0,0), parent=None, emit=0):
    """upright picture facing -Y"""
    p = tempfile.mktemp('.png'); img.save(p); m = bpy.data.materials.new('p'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); l.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5
    if emit: l.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    me = bpy.data.meshes.new('p'); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]); uv = me.uv_layers.new()
    for i, c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv = c
    o = link(me, m, parent, False); o.location = loc; o.rotation_euler = rot; return o
def sign(lines, w, h, loc, bg=(20,110,60), fg=(255,255,255), rot=(0,0,0), parent=None, emit=0, px=220, sizes=None):
    W, H = int(w*px), int(h*px); im = Image.new('RGB', (W,H), bg); d = ImageDraw.Draw(im); d.rectangle((6,6,W-7,H-7), outline=fg, width=6); n = len(lines)
    for i, s in enumerate(lines):
        z = int((sizes[i] if sizes else .62)*H/n); f = ImageFont.truetype(LIL, z)
        while d.textlength(s, font=f) > W*.9: z -= 2; f = ImageFont.truetype(LIL, z)
        d.text((W/2, H*(i+.5)/n), s, font=f, fill=fg, anchor='mm')
    return pic(im, w, h, loc, rot, parent, emit)
def light(loc, tgt, e, size, c=(1,1,1)):
    l = bpy.data.lights.new('a','AREA'); l.energy = e; l.size = size; l.color = c; o = bpy.data.objects.new('a', l); col.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def sun(rot, e, c=(1,1,1), ang=8):
    l = bpy.data.lights.new('s','SUN'); l.energy = e; l.angle = rad(ang); l.color = c; o = bpy.data.objects.new('s', l); col.objects.link(o); o.rotation_euler = [rad(x) for x in rot]; return o
def world(c, e=1):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*lin(c),1); b.inputs[1].default_value = e; return b
def camera():
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); col.objects.link(o); S.camera = o; c.clip_end = 200
    def aim(loc, tgt, lens=50, roll=0):
        o.location = loc; c.lens = lens; o.rotation_euler = ((Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_matrix() @ Matrix.Rotation(rad(roll),3,'Z')).to_euler()
    return aim

# ---------------- eyes, shared by everybody ----------------
class Eyes:
    def __init__(s, parent, cs, r, lid, iris=(70,110,150), brow=(60,40,25), brow_y=0, brow_r=1, brow_z=0):
        s.g, s.l, s.b, s.lo = [], [], [], []
        for i, c in enumerate(cs):
            c = Vector(c); ball(c, r, mat((252,252,250),.2), parent); g = empty(c, parent); s.g.append(g)
            ball((0,-r*.80,0), (r*.52,r*.26,r*.52), mat(iris,.2), g); ball((0,-r*.97,0), (r*.3,r*.12,r*.3), BLACK(), g); ball((-r*.18,-r*1.08,r*.2), r*.1, mat((255,255,255),.2,emit=.6), g, seg=12)
            s.l.append(ball(c, r*1.09, lid, parent, cut=((0,0,0),(0,0,1)))); s.lo.append(ball(c, r*1.07, lid, parent, cut=((0,0,-.68),(0,0,-1))))
            sd = -1 if i == 0 else 1; e = empty(c+Vector((0,-r*.72-brow_y,r*1.45+brow_z)), parent); s.b.append((e, e.location.copy()))
            tube([(sd*x*r*brow_r, abs(x)*.05, z*r) for x, z in ((-.85,-.1),(-.3,.16),(.35,.16),(.95,-.16))], [r*.15,r*.27,r*.27,r*.12], mat(brow,.9), e)
    def set(s, look=(0,0), lids=(.8,.8), brow=(0,0), tilt=(0,0), roll=(0,0)):
        """look: right/up in viewer terms. lids: 1 wide, 0 half, -1 shut. brow: raise. tilt: + = angry"""
        for i, g in enumerate(s.g):
            sd = -1 if i == 0 else 1
            g.rotation_euler = (rad(-look[1]*32),0,rad(look[0]*36)); g.scale = (.86,)*3 if lids[i] < -.5 else (1,)*3; s.l[i].rotation_euler = (rad(-(lids[i]*62 if lids[i] > 0 else lids[i]*68)),rad(roll[i]),0)
            e, p = s.b[i]; e.location = p+Vector((0,0,brow[i]*.16)); e.rotation_euler = (0,rad(-sd*tilt[i]*24),0)

class Arm:
    def __init__(s, parent, shoulder, side, L, r, sleeve, skin, hand=.24, fore=None, cuff=None):
        s.hand = hand; s.S = Vector(shoulder); s.side = side; s.L = L; fore = fore or sleeve
        def seg(m, r1, r2): o = cyl((0,0,-.5),(0,0,.5), r1, m, parent, r2); return o
        s.u = seg(sleeve, r, r*.9); s.f = seg(fore, r*.9, r*.72); s.sh = ball(shoulder, r*1.12, sleeve, parent); s.e = ball((0,0,0), r*.93, fore, parent); s.h = empty((0,0,0), parent)
        ball((0,0,hand*.5), (hand*.85,hand*.6,hand), skin, s.h); s.th = ball((-side*hand*.75,-hand*.15,hand*.35), (hand*.3,hand*.3,hand*.55), skin, s.h, (0,rad(-side*35),0))
        s.fist = [ball((x*hand,-.1*hand,hand*1.25), (hand*.24,hand*.27,hand*.55), skin, s.h, seg=16) for x in (-.55,-.02,.52)]
        if cuff: cyl((0,0,-.1),(0,0,.02), r*.82, cuff, s.h)
    def to(s, T, pole=None, twist=0, point=False):
        T = Vector(T); d = T-s.S; L = s.L; D = min(d.length, 2*L*.995); d = d.normalized(); T = s.S+d*D
        p = Vector(pole or (s.side*.8,.35,-1)); p = (p-d*p.dot(d)).normalized(); E = s.S+d*D/2+p*math.sqrt(max(0,L*L-D*D/4))
        for o, a, b in ((s.u,s.S,E),(s.f,E,T)): o.matrix_local = Matrix.Translation((a+b)/2) @ (b-a).to_track_quat('Z','Y').to_matrix().to_4x4() @ Matrix.Diagonal((1,1,(b-a).length,1))
        s.e.location = E; s.h.matrix_local = Matrix.Translation(T) @ (T-E).to_track_quat('Z','Y').to_matrix().to_4x4() @ Matrix.Rotation(rad(twist),4,'Z')
        for i, f in enumerate(s.fist): k = i == (0 if s.side>0 else 2); f.scale.z = .13 if not point else (.34 if k else .05); f.location.z = s.hand*(1.25 if not point or not k else 1.9)

class Mouth:
    """smile / flat / frown tubes plus an open mouth whose height can follow the voice"""
    def __init__(s, parent, fy, z, w=.34, lip=(120,50,45)):
        s.o = {}; dk = mat((50,14,14),.6)
        for k, c in (('smile',.13),('flat',0),('frown',-.12),('smirk',None)):
            P = [(-w,-.05),(-w*.4,-.07),(w*.3,-.02),(w*1.05,.12)] if c is None else [(x*w, c*(x*x-.4)) for x in (-1,-.5,0,.5,1)]
            s.o[k] = tube([(x, fy(x,z+q)-.012, z+q) for x,q in P], [.022]+[.032]*(len(P)-2)+[.022], dk, parent)
        s.z = z; s.g = empty((0,fy(0,z),z), parent); ball((0,0.02,0), (w*.8,.09,1), mat((70,16,20),.6), s.g); s.teeth = ball((0,-.02,.5), (w*.58,.07,.3), WHITE(), s.g); ball((0,-.035,-.6), (w*.45,.06,.3), mat((215,90,95),.5), s.g)
    def set(s, kind='smile', amt=0):
        amt = min(amt,1.1); op = amt > .1; s.g.location.z = s.z-.13*amt
        for k, o in s.o.items(): o.hide_render = op or k != kind
        for o in s.g.children: o.hide_render = not op
        s.g.scale = (1.1-.25*amt,1,max(.02,.26*amt))

class Person:
    """feet at root origin, about 5.3 tall, head radius about .95"""
    H = 4.3
    def __init__(s, skin=(236,178,140), top=(60,150,150), bottom=(50,55,80), hair='mop', haircol=(74,46,28), hat=None, shades=False, chain=False, hivis=False, bare=False, tash=False, shoe=(30,30,34), lashes=False, glasses=False, iris=(70,110,150), scale=1, legs=True, belly=1, trunks=False, sit=False):
        s.leg = []; s.root = empty(); s.root.scale = (scale,)*3; s.chest = empty((0,0,1.5), s.root); s.head = empty((0,0,s.H-1.5), s.chest); sk = mat(skin,.5); tp = sk if bare else mat(top,.75); bt = mat(bottom,.8); h = s.head; c = s.chest
        # body
        ball((0,0,.95), (.86*belly,.6*belly,1.05), tp, c); ball((0,0,.15), (.8*belly,.58*belly,.5), bt, c); cyl((0,0,1.7),(0,0,2.2), .3, sk, c)
        if hivis:
            sv = mat((225,228,232),.25,.5)
            for z, q in ((.62,.84),(1.12,.9)): t = torus((0,0,z), .8*q, .06, sv, c); t.scale = (1.03,.74,1.5)
            for q in (-1,1): tube([(q*.42,-.5,.7),(q*.43,-.56,1.2),(q*.36,-.36,1.75)], .06, sv, c)
        if legs:
            for q in (-1,1):
                g = empty((q*.38,0,1.55), s.root); s.leg.append(g)
                if trunks: cyl((0,0,.05),(q*.03,0,-.7), .33, bt, g, .36); cyl((q*.01,0,-.55),(q*.02,0,-1.35), .24, sk, g, .18)
                else: cyl((0,0,.05),(q*.02,0,-1.3), .33, bt, g, .25)
                ball((q*.04,-.16,-1.4), (.27,.45,.18), sk if trunks else mat(shoe,.5), g)
        if sit:
            for q in (-1,1): cyl((q*.4,-.1,.1),(q*.55,-1.5,.06), .36, bt, c, .3); ball((q*.55,-1.5,.06),.31,bt,c); cyl((q*.55,-1.5,.05),(q*.56,-1.6,-1.2),.28,bt,c,.24)
        if chain: torus((0,-.16,1.55), .5, .055, GOLD(), c, (rad(28),0,0)); ball((0,-.68,1.28), (.14,.05,.14), GOLD(), c)
        if bare: [ball((q*.36,-.5,1.2), (.07,.03,.07), mat([int(v*.78) for v in skin],.6), c, seg=12) for q in (-1,1)]
        # head
        R = (.95,.88,1.0); s.sy = lambda x, z: -R[1]*math.sqrt(max(.02,1-(x/R[0])**2-(z/R[2])**2))
        ball((0,0,0), R, sk, h); ball((0,-.08,-.5), (.7,.68,.52), sk, h)
        for q in (-1,1): ball((q*.93,.05,-.05), (.16,.2,.26), sk, h)
        bl = mat([min(255,int(a*.93+b*.07)) for a,b in zip(skin,(230,70,70))],.6); [ball((q*.5,s.sy(.5,-.32)+.1,-.32), (.22,.16,.17), bl, h) for q in (-1,1)]
        ball((0,s.sy(0,-.1)-.05,-.12), (.15,.17,.14), mat([int(v*.95) for v in skin],.5), h)
        r = .27; s.eyes = Eyes(h, [(q*.34, s.sy(.34,.16)+.1, .17) for q in (-1,1)], r, mat([int(v*.88) for v in skin],.55), iris, haircol if hair != 'grey' else (150,150,150))
        fy = lambda x, z: min(s.sy(x,z), -.08-.68*math.sqrt(max(.02,1-(x/.7)**2-((z+.5)/.52)**2)))
        s.mouth = Mouth(h, fy, -.52)
        if tash: [tube([(q*.03,fy(0,-.33)-.02,-.33),(q*.2,fy(.2,-.34)-.03,-.35),(q*.42,fy(.42,-.44)-.02,-.46)], [.06,.08,.03], mat(haircol,.9), h) for q in (-1,1)]
        if lashes: pass
        hm = mat(haircol,.9,0,.6,10)
        if hair and not hat:
            ball((0,.05,.06), (1.02,.97,1.05), hm, h, cut=((0,0,.12),(0,.75,1)))
        if hat: ball((0,.08,.0),(1.0,.95,.98),hm,h,cut=((0,0,0),(0,1,.25)))
        if hair == 'mop' and not hat:
            random.seed(2)
            for i in range(9): a = (i-4)*.36; tube([(math.sin(a)*.5,-.25,.95),(math.sin(a)*.85,-.72-.1*math.cos(a),.86-.1*abs(a)),(math.sin(a)*.93,-.86*math.cos(a*.8)-.05,.52-.12*(i%2))], [.2,.2,.05], hm, h)
            for q in (-1,1): tube([(q*.9,.1,.3),(q*1.0,.05,-.1),(q*.97,.1,-.4)], [.16,.14,.04], hm, h)
        if hair == 'bun': ball((0,.75,.75), .42, hm, h)
        if hair == 'curls':
            random.seed(5)
            for i in range(46):
                a = random.uniform(-2.9,2.9)+math.pi/2; z = random.uniform(-.55,1.0); q = math.sqrt(max(0,1.1-z*z*.9)); x, y = math.cos(a)*q*1.05, math.sin(a)*q
                if (y < -.35 and z < .55) or (hat and z > .3): continue
                ball((x,y,z+.05), .27, hm, h, seg=16)
        if hair == 'bob':
            for q in (-1,1): tube([(q*.45,-.15,.75),(q*.92,-.2,.5),(q*1.04,-.15,-.2),(q*.95,-.2,-.7)], [.2,.26,.28,.12], hm, h); ball((0,.35,-.1),(1.0,.72,.85),hm,h)
            tube([(-.7,-.62,.66),(0,-.85,.78),(.7,-.62,.66)], .17, hm, h)
        if hat == 'bobby':
            nv = mat((22,26,44),.8); ball((0,.02,.55), (.93,.93,1.05), nv, h, cut=((0,0,0),(0,0,1))); cyl((0,-.02,.5),(0,-.02,.6), 1.1, nv, h, 1.02); ball((0,.02,1.6), .12, mat((200,205,215),.2,1), h); torus((0,.0,.66), .95, .05, BLACK(), h)
            ball((0,-.88,.98), (.2,.07,.26), mat((210,215,225),.2,1), h, (rad(-12),0,0)); ball((0,-.95,.98), (.09,.04,.1), mat((30,60,140),.3), h)
        if hat == 'wpc':
            nv = mat((22,26,44),.8); cyl((0,-.02,.5),(0,-.02,.82), .99, nv, h); ball((0,0,.84), (1.1,1.08,.3), nv, h); ball((0,-.78,.48), (.66,.42,.07), BLACK(), h)
            k = 14
            for i in range(k*2):
                a = i/(k*2)*2*math.pi; 
                for j in (0,1):
                    if (i+j)%2: box((math.sin(a)*1.0,-math.cos(a)*1.0-.02,.58+j*.11), (.2,.03,.1), WHITE(), h, (0,0,a), 0)
            ball((0,-1.06,.9), (.15,.05,.16), mat((210,215,225),.2,1), h)
        if hat == 'bucket': g = mat((255,196,0),.6); cyl((0,0,.48),(0,0,1.15), 1.03, g, h, .8, .12); cyl((0,0,.38),(0,0,.55), 1.42, g, h, 1.04)
        s.shades = None
        if shades:
            s.shades = empty((0,0,0), h); [ball((q*.36,-.98,.18), (.34,.07,.25), BLACK(), s.shades) for q in (-1,1)]; tube([(-.1,-1.02,.24),(0,-1.04,.27),(.1,-1.02,.24)], .035, GOLD(), s.shades)
            for q in (-1,1): tube([(q*.66,-.93,.22),(q*.95,-.5,.22),(q*1.0,.0,.15)], .035, GOLD(), s.shades)
        if glasses:
            for q in (-1,1): torus((q*.36,-.98,.16), .31, .035, BLACK(), h, (rad(90),0,0)); tube([(q*.66,-.93,.2),(q*.95,-.5,.2),(q*1.0,0,.1)], .03, BLACK(), h)
            tube([(-.07,-1,.2),(0,-1.02,.23),(.07,-1,.2)], .03, BLACK(), h)
        s.arm = [Arm(c, (q*.84,0,1.42), q, .98, .235, tp, sk, .25, cuff=None if bare else mat([int(v*.8) for v in top],.8)) for q in (-1,1)]
        s.rest()
    def rest(s): s.pose()
    def pose(s, loc=(0,0,0), rot=(0,0,0), lean=(0,0,0), head=(0,0,0), L=(-1.15,-.1,-.15), R=(1.15,-.1,-.15), look=(0,0), lids=(.8,.8), brow=(0,0), tilt=(0,0), roll=(0,0), mouth='smile', amt=0, pl=None, pr=None, point=(False,False), squash=1, legs=(0,0), cross=0):
        """angles in degrees; L/R are hand targets in chest space (chest origin is the hips), L = viewer's left"""
        s.root.location = loc; s.root.rotation_euler = [rad(a) for a in rot]; s.chest.rotation_euler = [rad(a) for a in lean]; s.head.rotation_euler = [rad(a) for a in head]
        s.head.scale = (1/math.sqrt(squash),1/math.sqrt(squash),squash)
        s.arm[0].to(L, pl, point=point[0]); s.arm[1].to(R, pr, point=point[1]); s.eyes.set(look, lids, brow, tilt, roll); s.mouth.set(mouth, amt)
        for g, a in zip(s.leg, legs): g.rotation_euler = (rad(a),0,0)
        for g, q in zip(s.eyes.g, (1,-1)): g.rotation_euler.z += rad(cross*q)

def flag_img():
    A = 1600; im = Image.new('RGB', (A,A), (0,155,58)); d = ImageDraw.Draw(im); d.polygon([(0,0),(A/2,A/2),(0,A)], fill=(8,8,8)); d.polygon([(A,0),(A/2,A/2),(A,A)], fill=(8,8,8))
    d.line([(0,0),(A,A)], fill=(254,209,0), width=288); d.line([(0,A),(A,0)], fill=(254,209,0), width=288); return im.resize((256,256), Image.LANCZOS)

class LawMan(Person):
    """the character from ../di-law-man, full body, with the same posing controls"""
    H = 4.45
    def __init__(s, snorkel=False, shades=False, scale=1, bare=False):
        random.seed(4); s.leg = []; s.root = empty(); s.root.scale = (scale,)*3; s.chest = empty((0,0,1.5), s.root); H = s.head = empty((0,0,s.H-1.5), s.chest); c = s.chest
        SK = mat((122,74,44),.45); LID = mat((104,60,35),.5); HAIR = mat((38,23,16),.85,0,.9,14); WIG = mat((226,216,192),.8,0,.35,22); WD = mat((196,183,155),.85); ROBE = mat((24,24,30),.7); RYG = [mat(k,.5) for k in ((214,24,36),(255,200,10),(0,140,62))]
        RX, RY, RZ = 1.0,.92,1.14; sy = lambda x, z, o=0: -RY*math.sqrt(max(0,1-(x/RX)**2-(z/RZ)**2))-o; my = lambda x, z, o=0: min(sy(x,z), -.1-.74*math.sqrt(max(0,1-(x/.72)**2-((z+.62)/.6)**2)))-o
        ball((0,0,0),(RX,RY,RZ),SK,H); ball((0,-.1,-.62),(.72,.74,.6),SK,H)
        for q in (-1,1): ball((q*.43,sy(.43,-.34)+.19,-.34),(.42,.25,.32),SK,H); ball((q*.17,sy(.17,-.2)+.02,-.2),(.135,.15,.115),SK,H); tube([(q*x,my(x,z,.02),z) for x,z in ((.03,-.42),(.16,-.43),(.32,-.50),(.42,-.66))],[.05,.07,.06,.03],HAIR,H)
        ball((0,sy(0,-.14,.06),-.16),(.21,.2,.17),SK,H)
        s.eyes = Eyes(H, [(q*.36,sy(.36,.16)+.1,.17) for q in (-1,1)], .29, LID, (88,46,18), (38,23,16), .06, 1, -.06); s.mouth = Mouth(H, lambda x,z: my(x,z), -.6, .3)
        for i in range(7):
            x = (i-3)*.12; z0 = -.88-.06*(1-abs(i-3)/3); ln = .34-.05*abs(i-3); tube([(x,my(x,z0)+.08,z0+.05),(x,my(x,z0,.06),z0-.05),(x*1.05,-.84,z0-ln*.6),(x*.9,-.82,z0-ln)],[.09,.09,.075,.035],HAIR,H)
        ball((0,.04,.06),(1.09,1.03,1.23),WIG,H,cut=((0,0,0),(0,.67,1)))
        for t in (.98,.78,.58,.38,.18,-.05):
            P = []
            for i in range(13): a = (i/12*2-1)*math.pi/2*1.15; P.append((math.sin(a)*1.133,.04-math.cos(a)*math.sin(t)*1.07,.06+math.cos(a)*math.cos(t)*1.277))
            tube(P,.115,WIG,H)
        for q in (-1,1):
            for z, x in ((.52,1.10),(.16,1.17),(-.20,1.14)):
                C = Vector((q*x,-.42,z)); cyl(C+Vector((0,.55,0)),C,.2,WIG,H,bev=.05); tube([C+Vector((math.cos(i*.55)*(.12+.74*i/24)*.2,-.012,math.sin(i*.55)*(.12+.74*i/24)*.2)) for i in range(25)],.022,WD,H,3)
        fp = tempfile.mktemp('.png'); flag_img().save(fp); FL = bpy.data.materials.new('f'); FL.use_nodes = True; n = FL.node_tree.nodes; l = FL.node_tree.links; t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(fp); t.extension = 'EXTEND'; l.new(t.outputs['Color'],n['Principled BSDF'].inputs['Base Color']); n['Principled BSDF'].inputs['Roughness'].default_value = .25
        def bead(p, d):
            d = Vector((d.x,0,d.z)).normalized(); d = -d if d.z > 0 else d; r = .2; bm = bmesh.new(); sg, rg = 24, 8; u = bm.loops.layers.uv.new('UVMap'); V = []
            for j in range(rg+1): a = j/rg*2-1; rr = r*(1-.22*abs(a)**3); V.append([bm.verts.new((rr*math.cos(2*math.pi*i/sg),rr*math.sin(2*math.pi*i/sg),a*r)) for i in range(sg)])
            for j in range(rg):
                for i in range(sg):
                    f = bm.faces.new((V[j][i],V[j][(i+1)%sg],V[j+1][(i+1)%sg],V[j+1][i]))
                    for lo in f.loops: lo[u].uv = (lo.vert.co.x/(2*r*.96)+.5,lo.vert.co.z/(2*r)+.5)
            me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); o = link(me,FL,H); up = -d; o.matrix_local = Matrix.Translation(p) @ Matrix.Rotation(math.atan2(up.x,up.z),4,'Y')
            for q in (-1,1): cyl(p+up*q*.195,p+up*q*.255,r*.86,GOLD(),H)
        def dread(pts, r=.125, beads=()):
            P = [Vector(p) for p in pts]; n = 14; Q = []
            for i in range(n):
                u = i/(n-1)*(len(P)-1); k = min(int(u),len(P)-2); f = u-k; a,b,e,g = P[max(k-1,0)],P[k],P[k+1],P[min(k+2,len(P)-1)]; Q.append(.5*((2*b)+(e-a)*f+(2*a-5*b+4*e-g)*f*f+(3*b-a-3*e+g)*f**3))
            tube(Q,[r*(1+random.uniform(-.13,.13))*(1 if i<n-2 else (n-i)/3.2) for i in range(n)],HAIR,H,3)
            for t in beads: i = int(t*(n-1)); bead(Q[i],Q[i+1]-Q[i-1])
        for q in (-1,1):
            dread([(q*.8,.35,.3),(q*1.0,.3,-.5),(q*1.05,.2,-1.3),(q*.95,.1,-1.9)],.15); dread([(q*.9,.3,.2),(q*1.3,.25,-.4),(q*1.5,.2,-1.1),(q*1.55,.1,-1.8)],.15)
            dread([(q*.92,0,.0),(q*1.28,-.25,-.5),(q*1.55,-.35,-.95),(q*1.72,-.35,-1.5)],.135,(.66,)); dread([(q*.88,0,-.1),(q*1.12,-.35,-.6),(q*1.24,-.6,-1.15),(q*1.3,-.8,-1.75)],.14,(.72,)); dread([(q*.8,0,-.2),(q*.9,-.4,-.7),(q*.86,-.72,-1.15),(q*.8,-.95,-1.7)],.135,(.6,))
            dread([(q*.9,.2,.3),(q*1.45,.1,.25),(q*1.78,0,-.1),(q*1.95,-.05,-.6)],.12,(.84,))
        # body
        body = SK if bare else ROBE
        cyl((0,0,1.6),(0,0,2.3),.38,SK,c); ball((0,.1,.75),(1.2,.78,1.15),body,c)
        if bare: torus((0,-.2,1.6),.6,.06,GOLD(),c,(rad(28),0,0))
        else:
            cyl((0,.1,-1.5),(0,.1,1.15),1.45,ROBE,c,.85)
            for q in (-1,1):
                for k, m in enumerate(RYG): x = .24+k*.12; tube([(q*x*.9,-.42,1.72),(q*(x+.02),-.68,1.25),(q*(x+.05),-.86,.6),(q*(x+.06),-1.1,-.4),(q*(x+.06),-1.38,-1.48)],.065,m,c)
                box((q*.11,-.74,1.3),(.17,.05,.6),WHITE(),c,(rad(-16),rad(-q*9),0),.01)
        s.arm = [Arm(c,(q*1.05,0,1.4),q,1.08,.31,body,SK,.27,cuff=None if bare else RYG[0]) for q in (-1,1)]
        if not bare:
            for a in s.arm: torus((0,0,-.16),.25,.05,RYG[1],a.h); torus((0,0,-.24),.27,.05,RYG[2],a.h)
        s.shades = None
        if snorkel:
            m = mat((255,90,160),.4); s.snork = tube([(1.02,-.72,-.72),(1.25,-.55,-.5),(1.32,-.3,.3),(1.3,-.2,1.9)],.085,m,H); s.ring_ = torus((1.3,-.2,1.9),.1,.04,mat((255,220,0),.4),H)
            for q in (-1,1): torus((q*.37,-1.12,.17),.37,.07,m,H,(rad(90),0,0))
            tube([(-.1,-1.14,.2),(0,-1.16,.22),(.1,-1.14,.2)],.05,m,H)
        if shades:
            s.shades = empty((0,0,0),H); [ball((q*.38,-1.1,.18),(.36,.07,.26),BLACK(),s.shades) for q in (-1,1)]; tube([(-.1,-1.14,.24),(0,-1.16,.27),(.1,-1.14,.24)],.035,GOLD(),s.shades)
        s.rest()

# ---------------- props and sets ----------------
def scales(parent, loc=(0,0,0)):
    G = empty(loc, parent); cyl((0,0,-.25),(0,0,1.28),.045,GOLD(),G); ball((0,0,1.36),.1,GOLD(),G); B = empty((0,0,1.17),G); cyl((-.54,0,0),(.54,0,0),.04,GOLD(),B); pans = []
    for q in (-1,1):
        p = empty((q*.54,0,0),B); pans.append(p)
        for a in (0,2.09,4.19): cyl((0,0,0),(.27*math.sin(a),.27*math.cos(a),-.62),.011,GOLD(),p,seg=8)
        ball((0,0,-.6),(.31,.31,.17),GOLD(),p,cut=((0,0,0),(0,0,-1))); torus((0,0,-.6),.31,.026,GOLD(),p)
    def tip(d): B.rotation_euler = (0,rad(d),0); [setattr(p,'rotation_euler',(0,rad(-d),0)) for p in pans]
    return G, tip
def hottub(loc=(0,0,0)):
    G = empty(loc); R = 1.95; w1, w2 = mat((150,92,52),.7,0,.3,5), mat((132,78,42),.7,0,.3,5)
    for i in range(36): a = i/36*2*math.pi; box((math.sin(a)*R,-math.cos(a)*R,.75),(.35,.12,1.5),(w1,w2)[i%2],G,(0,0,a),.03)
    torus((0,0,1.52),R-.02,.13,mat((92,54,30),.5),G); [setattr(torus((0,0,z),R+.07,.05,mat((70,72,78),.3,1),G),'scale',(1,1,1)) for z in (.35,1.15)]
    wm = bpy.data.materials.new('w'); wm.use_nodes = True; n = wm.node_tree.nodes; l = wm.node_tree.links; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin((70,200,235)),1); b.inputs['Roughness'].default_value = .08; b.inputs['Emission Color'].default_value = (*lin((40,170,220)),1); b.inputs['Emission Strength'].default_value = .25
    t = n.new('ShaderNodeTexNoise'); t.noise_dimensions = '4D'; t.inputs['Scale'].default_value = 2.2; u = n.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .8; u.inputs['Distance'].default_value = .25; q = n.new('ShaderNodeTexCoord'); l.new(q.outputs['Object'],t.inputs['Vector']); l.new(t.outputs[0],u.inputs['Height']); l.new(u.outputs['Normal'],b.inputs['Normal'])
    cyl((0,0,1.0),(0,0,1.3),R-.08,wm,G); random.seed(8); foam = []; wh = mat((245,252,255),.3)
    for i in range(70): a = random.uniform(0,6.28); r = R*math.sqrt(random.random())*.9; foam.append((ball((math.cos(a)*r,math.sin(a)*r,1.3),random.uniform(.05,.15),wh,G,seg=12),random.random()*6,random.uniform(1.5,4)))
    def upd(t):
        t4.default_value = t*1.6
        for o, p, v in foam: o.location.z = 1.28+.05*math.sin(t*v*2+p); 
    t4 = t.inputs['W']; return G, upd
def duck(loc, parent=None, s=.3):
    G = empty(loc,parent); G.scale = (s,)*3; y = mat((255,214,0),.35); ball((0,0,.5),(1,1.25,.75),y,G); ball((0,-.7,1.45),.62,y,G); ball((0,-1.3,1.38),(.3,.3,.12),mat((255,120,0),.4),G); [ball((q*.25,-1.2,1.62),.1,BLACK(),G,seg=12) for q in (-1,1)]; return G
def splash(n=60, org=(0,0,1.4), seed=1, spread=1.6, up=5, every=1.0, r=(.04,.13)):
    random.seed(seed); m = mat((150,225,250),.1,emit=.25); D = []
    for i in range(n): a = random.uniform(0,6.28); v = random.uniform(.5,1); D.append((ball((0,0,-50),random.uniform(*r),m,seg=10),math.cos(a)*spread*v,math.sin(a)*spread*v,up*random.uniform(.5,1),random.random()*every,random.uniform(.2,1.3),a))
    def upd(t, on=True):
        for o,vx,vy,vz,p,r0,a in D:
            k = (t+p)%every if every < 50 else t-p*0; o.location = (org[0]+math.cos(a)*r0+vx*k,org[1]+math.sin(a)*r0+vy*k,org[2]+vz*k-7*k*k) if on and k >= 0 else (0,0,-50)
            if o.location.z < org[2]-.3: o.location.z = -50
    return upd
def houses(y=14, n=5, seed=3, x0=-9, z=0):
    random.seed(seed); b = brick(); rf = mat((88,60,58),.9)
    for i in range(n):
        x = x0+i*4.4; box((x,y,2.6+z),(4.3,3,5.2),b,bev=0); me = bpy.data.meshes.new('r'); me.from_pydata([(-2.3,-1.8,0),(2.3,-1.8,0),(2.3,1.8,0),(-2.3,1.8,0),(-2.3,0,1.9),(2.3,0,1.9)],[],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)]); o = link(me,rf,None,False); o.location = (x,y,5.2+z)
        box((x-1.3,y,7.2+z),(.6,.7,1.3),b,bev=0)
        for q in (-1,1): box((x+q*1.05,y-1.52,3.7+z),(1.1,.1,1.2),WHITE()); box((x+q*1.05,y-1.57,3.7+z),(.9,.1,1.0),mat((140,190,220),.15))
def garden(houses_on=True):
    world((125,205,250),1.0); sun((48,0,-32),3.4,(1,.95,.85)); light((-4,-12,4),(0,0,2.8),900,6,(1,.96,.9))
    box((0,6,-.1),(60,40,.2),mat((92,168,62),.95,0,.5,30),bev=0); f1, f2 = mat((196,138,84),.85,0,.3,6), mat((180,122,72),.85,0,.3,6)
    for i in range(34): x = (i-16.5)*.6; box((x,5.2,1.55),(.56,.1,3.1+.12*(i%2)),(f1,f2)[i%2])
    if houses_on: houses(13,5)
    random.seed(1); g = mat((58,132,48),.95,0,.8,4)
    for x in (-5,-3.9,4.2,5.2): ball((x,4.4,.5),(.9,.6,.8+random.random()*.4),g)
    for i in range(3): ball((-7+i*6.5,24+i,15+i*1.2),(3.2,1,1.1),mat((255,255,255),1,emit=.6)); ball((-5.4+i*6.5,24+i,15.6+i*1.2),(2,1,1.2),mat((255,255,255),1,emit=.6))
def jetski(loc=(0,0,0)):
    G = empty(loc); r, w, k = mat((230,30,50),.25), WHITE(), BLACK()
    ball((0,0,.55),(.85,2.1,.55),w,G); ball((0,-.35,.85),(.72,1.65,.5),r,G); ball((0,.75,1.2),(.4,1.0,.35),k,G); ball((0,-.75,1.35),(.42,.55,.4),r,G); cyl((-.65,-.5,1.72),(.65,-.5,1.72),.05,k,G); [cyl((q*.65,-.5,1.72),(q*.4,-.5,1.72),.085,mat((255,200,0),.5),G) for q in (-1,1)]; cyl((0,-.6,1.4),(0,-.5,1.72),.09,k,G); [ball((q*.33,-1.9,.95),(.16,.14,.1),mat((255,250,200),.2,emit=2),G) for q in (-1,1)]; return G
def telly(loc=(0,0,0)):
    G = empty(loc); box((0,0,1.5),(4.4,.18,2.5),BLACK(),G); im = Image.new('RGB',(880,500),(20,140,70)); d = ImageDraw.Draw(im); [d.rectangle((i*110,0,i*110+55,500),fill=(26,160,82)) for i in range(8)]; d.ellipse((340,150,540,350),outline='white',width=8); d.line((440,0,440,500),fill='white',width=8); d.rectangle((20,20,270,80),fill=(10,20,60)); d.text((145,50),'BRUM 0 - 9',font=ImageFont.truetype(LIL,42),fill='white',anchor='mm')
    pic(im,4.15,2.28,(0,-.1,1.5),parent=G,emit=1); [box((q*1.3,0,.12),(.2,.7,.24),BLACK(),G) for q in (-1,1)]; return G
def phone(parent=None, img=None):
    G = empty((0,0,0),parent); G.scale = (.85,)*3; box((0,0,0),(.8,.12,1.6),mat((255,90,140),.35),G,bev=.05); box((-.2,.08,.58),(.3,.08,.32),mat((30,30,36),.2),G,bev=.04); [cyl((-.2+q*.07,.08,.58+q*.07),(-.2+q*.07,.14,.58+q*.07),.06,mat((90,110,160),.1,.5),G) for q in (-1,1)]; ball((0,.06,-.1),(.16,.03,.16),mat((255,220,60),.4),G); im = img or Image.new('RGB',(36,76),(190,220,255)); pic(im,.7,1.5,(0,-.066,0),parent=G,emit=1.2); return G
def room(wall=(96,128,150), floor=(120,84,58), night=False, skirting=True):
    box((0,4,4),(24,.2,16),mat(wall,.95),bev=0); box((0,0,-.1),(24,12,.2),mat(floor,.7,0,.2,3),bev=0)
    if skirting: box((0,3.85,.25),(24,.1,.5),WHITE(),bev=0)
def setup(w, h, samples):
    S.render.engine = 'CYCLES'; c = S.cycles; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; c.use_adaptive_sampling = False; c.seed = 7
    c.use_fast_gi = True; c.ao_bounces_render = 1
    c.denoising_quality = os.environ.get('DQ','BALANCED'); c.denoising_prefilter = 'FAST'
    S.render.use_persistent_data = True; S.render.resolution_x = w; S.render.resolution_y = h; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
