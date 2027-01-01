"""Di Law Man: Blender character + profile picture. Usage: python character.py OUT.png SIZE SAMPLES"""
import bpy, bmesh, math, random, sys, os, tempfile
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
OUT, SIZE, SAMPLES = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
col = S.collection

def mat(name, c, rough=.5, metal=0, bump=0, bscale=8, sss=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    lin = [((v/255)/12.92 if v/255 <= .04045 else ((v/255+.055)/1.055)**2.4) for v in c]
    b.inputs['Base Color'].default_value = (*lin, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Scale'].default_value = .08
    if bump:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bscale
        u = n.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .05
        c2 = n.new('ShaderNodeTexCoord'); l.new(c2.outputs['Object'], t.inputs['Vector'])
        l.new(t.outputs['Fac'], u.inputs['Height']); l.new(u.outputs['Normal'], b.inputs['Normal'])
    return m
SKIN = mat('skin', (122,74,44), .45, sss=.12); LID = mat('lid', (104,60,35), .5)
LIP = mat('lip', (96,48,38), .4); DARK = mat('dark', (22,10,8), .6)
HAIR = mat('hair', (38,23,16), .85, bump=.9, bscale=14)
WIG = mat('wig', (226,216,192), .8, bump=.35, bscale=22); WIGD = mat('wigd', (196,183,155), .85)
WHITE = mat('white', (252,252,250), .25); IRIS = mat('iris', (88,46,18), .2); BLACK = mat('black', (6,6,6), .15)
ROBE = mat('robe', (24,24,30), .7); GOLD = mat('gold', (255,190,50), .22, 1)
RED = mat('red', (214,24,36), .5); YEL = mat('yel', (255,200,10), .5); GRN = mat('grn', (0,140,62), .5)

def flag_mat():
    w, h = 400, 400; A = 4
    im = Image.new('RGB', (w*A, h*A), (0,155,58)); d = ImageDraw.Draw(im)
    W, H = w*A, h*A
    d.polygon([(0,0),(W/2,H/2),(0,H)], fill=(8,8,8)); d.polygon([(W,0),(W/2,H/2),(W,H)], fill=(8,8,8))
    d.line([(0,0),(W,H)], fill=(254,209,0), width=72*A); d.line([(0,H),(W,0)], fill=(254,209,0), width=72*A)
    p = os.path.join(tempfile.mkdtemp(), 'flag.png'); im.resize((w,h), Image.LANCZOS).save(p)
    m = mat('flag', (255,255,255), .25); n = m.node_tree.nodes; l = m.node_tree.links
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.extension = 'EXTEND'
    uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    l.new(uv.outputs['UV'], t.inputs['Vector']); l.new(t.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return m
FLAG = flag_mat()

def empty(loc=(0,0,0)):
    o = bpy.data.objects.new('e', None); o.location = loc; col.objects.link(o); return o
def add(me, m, parent=None, smooth=True):
    me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(me.name, me); col.objects.link(o); o.parent = parent; return o
def ball(loc, sc, m, parent=None, rot=(0,0,0), cut=None):
    """ellipsoid; cut=(point, normal) keeps the side the normal points to (unit-sphere space)"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1)
    if cut: bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=cut[0], plane_no=cut[1], clear_inner=True)
    me = bpy.data.meshes.new('ball'); bm.to_mesh(me); bm.free()
    o = add(me, m, parent); o.location = loc; o.scale = sc if hasattr(sc,'__len__') else (sc,)*3; o.rotation_euler = rot; return o
def tube(pts, r, m, parent=None, res=8):
    """smooth tube through pts; r is a number or a list of radii"""
    c = bpy.data.curves.new('tube', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 6; c.use_fill_caps = True
    s = c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u = True; s.order_u = min(4,len(pts)); s.resolution_u = res
    for i, p in enumerate(pts):
        s.points[i].co = (*p, 1); s.points[i].radius = r[i] if hasattr(r,'__len__') else r
    c.materials.append(m); o = bpy.data.objects.new('tube', c); col.objects.link(o); o.parent = parent; return o
def cyl(a, b, r, m, parent=None, r2=None, bev=0):
    a, b = Vector(a), Vector(b); d = b-a
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
    me = bpy.data.meshes.new('cyl'); bm.to_mesh(me); bm.free()
    o = add(me, m, parent); o.matrix_local = Matrix.Translation((a+b)/2) @ d.to_track_quat('Z','Y').to_matrix().to_4x4()
    if bev:
        x = o.modifiers.new('b','BEVEL'); x.width = bev; x.segments = 4; x.limit_method = 'ANGLE'
    return o

# ---------- head (front is -Y) ----------
H = empty((-.38,0,0)); H.rotation_euler = (math.radians(2), math.radians(-4), math.radians(19))
RX, RY, RZ = 1.0, .92, 1.14
def sy(x, z, out=0): return -RY*math.sqrt(max(0, 1-(x/RX)**2-(z/RZ)**2)) - out
ball((0,0,0), (RX,RY,RZ), SKIN, H)
ball((0,-.1,-.62), (.72,.74,.6), SKIN, H)                       # jaw
for s in (-1,1): ball((s*.43,sy(.43,-.34)+.19,-.34), (.42,.25,.32), SKIN, H)   # cheeks
ball((0,sy(0,-.14,.06),-.16), (.21,.2,.17), SKIN, H)            # nose
for s in (-1,1): ball((s*.17,sy(.17,-.2)+.02,-.2), (.135,.15,.115), SKIN, H)
gaze = Vector((-.40,-1,-.02)).normalized()                       # side-eye
for s in (-1,1):
    c = Vector((s*.36, sy(.36,.16)+.1, .17)); r = .29
    ball(c, r, WHITE, H)
    for rad, out, mm in ((.155,.235,IRIS),(.09,.272,BLACK)):
        o = ball(c+gaze*out, (rad,rad,.05 if mm is IRIS else .04), mm, H); o.rotation_euler = gaze.to_track_quat('Z','Y').to_euler()
    ball(c+gaze*.305+Vector((-.055,0,.07)), .03, WHITE, H)
    hgt, tilt = ((.30,.10) if s<0 else (.02,-.16))              # one lid low, one higher
    ball(c, r*1.07, LID, H, cut=((0,0,hgt),(tilt,0,1)))
    ball(c, r*1.05, LID, H, cut=((0,0,-.62),(0,0,-1)))
    z = [.50,.63,.66,.56] if s<0 else [.43,.45,.52,.50]          # raised brow / low brow
    xs = [.62,.45,.27,.13] if s<0 else [.13,.28,.46,.64]
    tube([(s*x, sy(x,zz,.07), zz) for x,zz in zip(xs,z)], [.05,.09,.09,.06], HAIR, H)
def my(x, z, o=0): return min(sy(x,z), -.1-.74*math.sqrt(max(0,1-(x/.72)**2-((z+.62)/.6)**2))) - o
tube([(x, my(x,z,.015), z) for x,z in ((-.27,-.60),(-.1,-.61),(.1,-.59),(.26,-.52),(.36,-.43))], [.022,.03,.03,.03,.018], DARK, H)
tube([(x, my(x,z,.0), z) for x,z in ((-.18,-.68),(0,-.70),(.18,-.66))], [.03,.065,.03], LIP, H)
for s in (-1,1): tube([(s*x, my(x,z,.02), z) for x,z in ((.03,-.42),(.16,-.43),(.32,-.50),(.42,-.66))], [.05,.07,.06,.03], HAIR, H)
for i in range(7):                                              # little dread beard
    x = (i-3)*.12; z0 = -.88-.06*(1-abs(i-3)/3); ln = .34-.05*abs(i-3)
    tube([(x,my(x,z0)+.08,z0+.05),(x,my(x,z0,.06),z0-.05),(x*1.05,-.84,z0-ln*.6),(x*.9,-.82,z0-ln)], [.09,.09,.075,.035], HAIR, H)

# ---------- judge's wig ----------
ball((0,.04,.06), (1.09,1.03,1.23), WIG, H, cut=((0,0,0),(0,.67,1)))
def arc(tilt, rr, n=15, span=1.15):
    out = []
    for i in range(n):
        a = (i/(n-1)*2-1)*math.pi/2*span
        out.append((math.sin(a)*rr*1.1, .04-math.cos(a)*math.sin(tilt)*rr*1.04, .06+math.cos(a)*math.cos(tilt)*rr*1.24))
    return out
for k, t in enumerate((.98,.78,.58,.38,.18,-.05)): tube(arc(t,1.03), .125 if k==0 else .11, WIG, H)
def curl(c, r, d=.55):
    c = Vector(c); cyl(c+Vector((0,d,0)), c, r, WIG, H, bev=.05)
    tube([c+Vector((math.cos(a)*q*r, -.012, math.sin(a)*q*r)) for a,q in ((i*.55, .12+.74*i/24) for i in range(25))], .022, WIGD, H, 4)
for s in (-1,1):
    for z, x in ((.52,1.10),(.16,1.17),(-.20,1.14)): curl((s*x,-.42,z), .2)

# ---------- dreads + Jamaica-flag beads ----------
def bead(p, d, big=1):
    """barrel bead whose flag always faces the camera"""
    d = Vector((d.x,0,d.z)).normalized()
    if d.z > 0: d = -d
    r, h = .2*big, .2*big
    bm = bmesh.new(); seg, rings = 48, 14; uvl = bm.loops.layers.uv.new('UVMap'); V = []
    for j in range(rings+1):
        t = j/rings*2-1; rr = r*(1-.22*abs(t)**3)
        V.append([bm.verts.new((rr*math.cos(2*math.pi*i/seg), rr*math.sin(2*math.pi*i/seg), t*h)) for i in range(seg)])
    for j in range(rings):
        for i in range(seg):
            f = bm.faces.new((V[j][i],V[j][(i+1)%seg],V[j+1][(i+1)%seg],V[j+1][i]))
            for lo in f.loops: lo[uvl].uv = (lo.vert.co.x/(2*r*.96)+.5, lo.vert.co.z/(2*h)+.5)
    me = bpy.data.meshes.new('bead'); bm.to_mesh(me); bm.free()
    o = add(me, FLAG, H); up = -d; o.matrix_local = Matrix.Translation(p) @ Matrix.Rotation(math.atan2(up.x, up.z), 4, 'Y')
    for s in (-1,1): cyl(p+up*s*(h-.005), p+up*s*(h+.055), r*.86, GOLD, H, bev=.02)
def dread(pts, r=.125, beads=()):
    P = [Vector(p) for p in pts]; n = 22; Q = []
    for i in range(n):                                          # Catmull-Rom with lumpy radius
        u = i/(n-1)*(len(P)-1); k = min(int(u), len(P)-2); f = u-k
        a,b,c,e = P[max(k-1,0)],P[k],P[k+1],P[min(k+2,len(P)-1)]
        Q.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-e)*f*f+(3*b-a-3*c+e)*f**3))
    tube(Q, [r*(1+random.uniform(-.13,.13))*(1 if i<n-3 else (n-i)/4.2) for i in range(n)], HAIR, H, 6)
    for t in beads:
        i = int(t*(n-1)); bead(Q[i], Q[i+1]-Q[i-1])
for s in (-1,1):
    dread([(s*.8,.35,.3),(s*1.0,.3,-.5),(s*1.05,.2,-1.3),(s*.95,.1,-2.3)], .15)
    dread([(s*.9,.3,.2),(s*1.3,.25,-.4),(s*1.5,.2,-1.1),(s*1.6,.1,-2.1)], .15)
    dread([(s*.6,.5,.0),(s*.8,.4,-.9),(s*.75,.3,-1.6),(s*.7,.2,-2.4)], .15)
# front dreads (left of picture shows most beads; right side shares space with the scales)
dread([(-.92,0,.0),(-1.28,-.25,-.5),(-1.62,-.35,-.95),(-1.82,-.35,-1.55)], .135, (.66,))
dread([(-.88,0,-.1),(-1.12,-.35,-.6),(-1.28,-.6,-1.2),(-1.36,-.8,-1.95)], .14, (.72,))
dread([(-.8,0,-.2),(-.9,-.4,-.7),(-.86,-.72,-1.15),(-.80,-.95,-1.8)], .135, (.60,))
dread([(.92,0,.0),(1.3,-.1,-.4),(1.62,-.1,-.85),(1.85,0,-1.5)], .135)
dread([(.8,0,-.2),(.90,-.4,-.7),(.84,-.72,-1.15),(.72,-.95,-1.9)], .14)
dread([(.9,0,-.1),(1.14,-.3,-.6),(1.24,-.5,-1.2),(1.25,-.7,-2.0)], .135)
# two strands escaping up and out of the wig for a wild silhouette
dread([(-.9,.2,.3),(-1.45,.1,.25),(-1.78,0,-.1),(-1.95,-.05,-.6)], .12, (.84,))
dread([(.9,.2,.3),(1.42,.1,.3),(1.75,.05,0),(1.95,0,-.4)], .12, (.74,))

# ---------- robe ----------
cyl((-.35,.1,-.8),(-.32,.1,-1.7), .42, SKIN)
ball((-.3,.35,-2.75), (1.85,.95,1.35), ROBE)
for s in (-1,1):
    for k, m in enumerate((RED,YEL,GRN)):
        x = .26+k*.13
        tube([(-.34+s*x,-.25,-1.42),(-.34+s*(x+.03),-.55,-1.8),(-.34+s*(x+.04),-.72,-3.4)], .07, m)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); me = bpy.data.meshes.new('band'); bm.to_mesh(me); bm.free()
    o = add(me, WHITE, smooth=False); o.scale = (.2,.05,.75); o.location = (-.34+s*.13,-.78,-1.85); o.rotation_euler = (math.radians(-12),math.radians(-s*9),0)

# ---------- scales + hand ----------
G = empty((1.22,-1.55,-1.68))
cyl((0,0,-.25),(0,0,1.28), .045, GOLD, G); ball((0,0,1.36), .1, GOLD, G); ball((0,0,-.3), .1, GOLD, G)
tl = math.radians(-9); L = .54
ends = [Vector((s*L*math.cos(tl),0,1.17-s*L*math.sin(tl)*-1)) for s in (-1,1)]
tube([ends[0],Vector((-.3,0,1.22)),Vector((0,0,1.17)),Vector((.3,0,1.14)),ends[1]], .042, GOLD, G)
for e in ends:
    ball(e, .06, GOLD, G); b = e+Vector((0,0,-.62))
    for a in (0,2.09,4.19): cyl(e, b+Vector((.27*math.sin(a),.27*math.cos(a),0)), .011, GOLD, G)
    ball(b+Vector((0,0,.02)), (.31,.31,.17), GOLD, G, cut=((0,0,0),(0,0,-1)))
    bpy.ops.mesh.primitive_torus_add(major_radius=.31, minor_radius=.026, major_segments=48); o = bpy.context.object
    o.data.materials.append(GOLD); o.parent = G; o.location = b+Vector((0,0,.02))
    for p in o.data.polygons: p.use_smooth = True
ball((.03,.1,0), (.21,.17,.26), SKIN, G)
for i in range(4):
    z = .18-i*.115; tube([(.2,.02,z),(.13,-.13,z),(-.02,-.16,z),(-.13,-.08,z)], [.07,.075,.075,.06], SKIN, G)
tube([(.1,-.02,.24),(0,-.14,.29),(-.13,-.14,.27)], [.07,.075,.055], SKIN, G)
tube([(.05,.15,-.2),(.1,.45,-.6),(.0,1.0,-.9),(-.3,1.6,-.7)], [.26,.36,.5,.55], ROBE, G)
for k, m in enumerate((RED,YEL,GRN)):
    bpy.ops.mesh.primitive_torus_add(major_radius=.25+k*.02, minor_radius=.04); o = bpy.context.object
    o.data.materials.append(m); o.parent = G; o.location = (.055+k*.012,.17+k*.045,-.22-k*.07); o.rotation_euler = (math.radians(35),0,0)

# ---------- light, camera, render ----------
def area(loc, tgt, e, size, c=(1,1,1)):
    l = bpy.data.lights.new('a','AREA'); l.energy = e; l.size = size; l.color = c; o = bpy.data.objects.new('a', l); col.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-4,-7,4.5),(0,0,0),750,3,(1,.95,.88)); area((5,-6,1),(0,0,-.5),260,4,(.9,.95,1))
area((3.5,4,4),(0,0,0),900,2,(1,.9,.7)); area((-4,4,2),(0,0,-.5),600,2,(1,.9,.7))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1,.95,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
cam = bpy.data.cameras.new('c'); cam.lens = 85; co = bpy.data.objects.new('c', cam); col.objects.link(co); S.camera = co
co.location = (-.08,-12.6,-.3); co.rotation_euler = (Vector((-.08,0,-.52))-co.location).to_track_quat('-Z','Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
S.render.resolution_x = S.render.resolution_y = SIZE; S.render.film_transparent = True
S.view_settings.view_transform = 'Standard'; S.render.filepath = os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)
