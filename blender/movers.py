"""Camels and vehicles in real proportion, drawn after the photographs in img/ (racing camels at Al Shahaniya, white 4x4s).
HD = True (photoreal.py) keeps the dense meshes; the web viewer gets the same shapes at about 3,000 triangles."""
import bpy, bmesh, math, numpy as np
from mathutils.bvhtree import BVHTree
import kit
from kit import mix, rgb, lerp, fbm, at, cos, sin, pi, TAU, Vector, Matrix
HD = False

# ------------------------------------------------------------------ soft bodies: overlapping volumes melted into one skin
def melt(parts, voxel, smooth, tris):
    """parts: ('t', [(x, y, z, r)...]) tapered limb, ('e', centre, radii) ellipsoid. Returns vertices and triangles"""
    bm = bmesh.new()
    for p in parts:
        if p[0] == 'e': bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1, matrix=Matrix.Translation(p[1]) @ Matrix.Diagonal((*p[2], 1)))
        else:
            Q = [Vector(q[:3]) for q in p[1]]; R = [q[3] for q in p[1]]
            for a, b, r0, r1 in zip(Q, Q[1:], R, R[1:]):
                n = max(2, int((b-a).length/(min(r0, r1)*.45)))
                for i in range(n+1): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r0+(r1-r0)*i/n, matrix=Matrix.Translation(a.lerp(b, i/n)))
    me = bpy.data.meshes.new('melt'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('melt', me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m = o.modifiers.new('s', 'SMOOTH'); m.iterations = smooth; m.factor = .5
    if not HD: dg = bpy.context.evaluated_depsgraph_get(); n = len(o.evaluated_get(dg).data.polygons)*2; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris/n)
    m = o.modifiers.new('t', 'TRIANGULATE'); bpy.context.view_layer.update(); e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = [tuple(v.co) for v in e.vertices]; F = [tuple(p.vertices) for p in e.polygons]
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.meshes.remove(e); return V, F
def leg(x, y, top, stride, hind):
    """shoulder or thigh, big bony knee, thin shank, fetlock and a broad soft pad"""
    s = stride; k = 1.08
    if hind: P = [(x+.04, y*.72, top, .215), (x+.10+s*.15, y, 1.10, .125), (x-.09+s*.45, y, .70, .070), (x-.10+s*.5, y, .64, .062), (x-.02+s*.9, y, .24, .041), (x+s, y, .12, .050)]
    else: P = [(x-.02, y*.72, top, .165), (x+s*.15, y*.98, 1.02, .092), (x+.02+s*.45, y, .64, .073), (x+.02+s*.48, y, .57, .062), (x+s*.85, y, .22, .040), (x+.01+s, y, .12, .049)]
    return [('t', [(a, b, c, r*k) for a, b, c, r in P]), ('e', (x+s+.05, y, .048), (.135, .098, .050)), ('e', (x+s+.13, y+.035, .045), (.06, .042, .036)), ('e', (x+s+.13, y-.035, .045), (.06, .042, .036))]
def camel_body(s, racing=False, coat='#b48a5c', seed=1):
    neck = [(.60, 0, 1.50, .225), (.84, 0, 1.36, .185), (1.12, 0, 1.36, .140), (1.42, 0, 1.52, .112), (1.70, 0, 1.76, .096), (1.86, 0, 1.94, .094)] if racing else [(.62, 0, 1.50, .225), (.86, 0, 1.32, .180), (1.12, 0, 1.30, .138), (1.36, 0, 1.46, .114), (1.52, 0, 1.76, .100), (1.60, 0, 2.06, .094)]
    hx, hz = neck[-1][0], neck[-1][2]; tip = -.17 if racing else -.13
    head = [('t', [(hx+.02, 0, hz+.05, .108), (hx+.17, 0, hz+.055, .098), (hx+.32, 0, hz+.01, .074), (hx+.45, 0, hz+tip*.45, .064), (hx+.53, 0, hz+tip*.62, .054)]), ('t', [(hx+.08, 0, hz-.05, .062), (hx+.30, 0, hz-.075, .046), (hx+.47, 0, hz+tip*.95, .040)]), ('e', (hx+.555, 0, hz+tip*.80), (.038, .046, .040))]
    for k in (-1, 1): head += [('e', (hx+.17, k*.072, hz+.095), (.055, .034, .030)), ('t', [(hx-.03, k*.075, hz+.11, .026), (hx-.075, k*.115, hz+.175, .020)])]
    st = (.34, -.26, -.30, .30) if racing else (.17, -.13, -.14, .15)
    torso = [('t', [(-.92, 0, 1.46, .13), (-.72, 0, 1.47, .27), (-.40, 0, 1.46, .345), (0, 0, 1.44, .375), (.36, 0, 1.44, .355), (.62, 0, 1.47, .270)]), ('e', (.16, 0, 1.20), (.52, .27, .26)), ('e', (-.10, 0, 1.80), (.50, .235, .24)), ('e', (-.13, 0, 1.98), (.30, .150, .24)), ('e', (.64, 0, 1.22), (.17, .15, .19)), ('e', (-.80, 0, 1.55), (.24, .24, .20))]
    tail = [('t', [(-.98, 0, 1.52, .045), (-1.08, .01, 1.28, .030), (-1.06, .02, 1.02, .026), (-1.05, .02, .90, .042), (-1.05, .02, .82, .024)])]
    V, F = melt(torso+[('t', neck)]+head+tail+leg(.60, .19, 1.36, st[0], 0)+leg(.60, -.19, 1.36, st[1], 0)+leg(-.72, .20, 1.40, st[2], 1)+leg(-.72, -.20, 1.40, st[3], 1), .0175 if HD else .021, 6, 1900); C = []
    for x, y, z in V:
        c = mix(coat, mix(coat, '#e6cfa6', .55), max(0, min(1, (1.34-z)/.35)) if abs(y) < .22 and x > -.7 and x < .6 else 0); c = mix(c, '#6d4a2c', .75*max(0, min(1, (z-1.92)/.22))*(abs(x+.12) < .5)); c = mix(c, '#7a5535', .5*max(0, min(1, (z-hz-.08)/.05))*(x > hx-.15) + .28*(x > hx-.45 and x < hx+.05 and z > lerp([(q[0], q[2]) for q in neck], min(x, hx))+.05))
        c = mix(c, '#8a6844', .55*math.exp(-((z-.62)/.07)**2)); c = mix(c, '#6b4e33', .6*max(0, min(1, (.10-z)/.08))); c = mix(c, '#5b4030', .7*(x > hx+.52)); c = mix(c, '#5a3d26', .8*(x < -1.0 and z < 1.0)); f = fbm(x*2.3+seed*5, y*2.3, z*2.3); C.append(mix(c, '#ffffff' if f > 0 else '#2a1a0e', min(.16, abs(f)*.22)))
    s.mesh(V, F, 'prop', C); n = 10 if HD else 5
    for k in (-1, 1): ball(s, (hx+.185, k*.103, hz+.075), .021, '#0c0806', n); ball(s, (hx+.53, k*.036, hz+tip*.55), .010, '#2a1a12', 5)
    return BVHTree.FromPolygons(V, F), hx, hz, tip
def ball(s, c, r, col, n=8, sq=(1, 1, 1)): s.lathe([(max(.0005, sin(i/n*pi)*r), -cos(i/n*pi)*r) for i in range(n+1)], n+2, 'prop', col, M=Matrix.Translation(c) @ Matrix.Diagonal((*sq, 1)))
def drape(s, tree, x0, x1, ang, col, lift=.022, nx=12, na=22, wave=.0):
    """cloth laid over the back: rays from outside find the body, the cloth lies just above it. col(u, v): u along the back, v from edge to edge"""
    if not HD: nx, na = max(6, int(nx*.6)), (26 if na == 39 else int(na*.62))
    lift += 0 if HD else .028; V = []; C = []
    for i in range(nx+1):
        u = i/nx; x = x0+(x1-x0)*u
        for j in range(na+1):
            v = j/na; a = (v*2-1)*ang; d = Vector((0, sin(a), cos(a))); o = Vector((x, 0, 1.46)); h = tree.ray_cast(o+d*1.4, -d)[0]; r = ((h-o).length if h else .4)+lift+wave*sin(u*17+v*3)*max(0, abs(v*2-1)-.45); p = o+d*r
            if abs(a) > 1.45: b = V[-1] if a > 0 else None; p = Vector((x, math.copysign(max(abs(p.y), .385+lift+wave*sin(u*17+v*4)), a), p.z))
            V.append(tuple(p)); C.append(col(u, v))
    n = na+1; F = [(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(nx) for j in range(na)]; s.mesh(V, F, 'prop', C); s.mesh([(x, y*.99, z-.008) for x, y, z in V], [f[::-1] for f in F], 'prop', [mix(c, '#000000', .35) for c in C])
def halter(s, hx, hz, tip, col='#7c1f2b'):
    ring = lambda x, z, ry, rz, t=0: [(x+t*sin(a), cos(a)*ry, z+sin(a)*rz) for a in (i/14*TAU for i in range(15))]
    s.tube(ring(hx+.37, hz+tip*.36, .080, .092), .010, 'prop', col, 5); s.tube(ring(hx+.02, hz+.02, .118, .135, -.05), .010, 'prop', col, 5)
    for k in (-1, 1): s.tube([(hx+.36, k*.080, hz-.02), (hx+.18, k*.108, hz+.015), (hx+.02, k*.118, hz+.02)], .009, 'prop', col, 5)
    s.tube([(hx+.36, 0, hz-.13), (hx+.20, .03, hz-.42), (hx-.10, .12, hz-.62)], .008, 'prop', '#d8cba8', 4)
def camel(s):
    """led or resting camel in a white blanket with a red border"""
    t, hx, hz, tip = camel_body(s, False, '#b98e60', 2); halter(s, hx, hz, tip)
    edge = lambda u, v: '#8e2230' if min(u, 1-u) < .06 or min(v, 1-v) < .05 else '#a93a45' if min(v, 1-v) < .09 else mix('#e9e4d8', '#d9d2c2', .5+.5*sin(u*23+v*5)); drape(s, t, -.80, .46, 1.95, edge, .026, 18, 30, .018)
def rider(s):
    """racing camel at a run with a robot jockey"""
    t, hx, hz, tip = camel_body(s, True, '#a97548', 5); halter(s, hx, hz, tip, '#b03a3a'); B, W = '#24409a', '#f1f1ee'
    stripe = lambda u, v: B if int(v*12.999) % 2 == 0 or min(u, 1-u) < .05 else W; drape(s, t, -.62, .34, 1.32, stripe, .024, 14, 39)
    for x in (-.30, .16):  # girth straps, laid against the belly
        P = []
        for i in range(13):
            a = 1.30+i/12*(TAU-2.60); d = Vector((0, sin(a), cos(a))); o = Vector((x, 0, 1.46)); h = t.ray_cast(o+d*1.4, -d)[0]; P.append(tuple(o+d*((h-o).length+.008 if h else .4)))
        s.tube(P, .020, 'prop', B, 4)
    z = 1.90; x = -.52   # the robot: a padded body, arms, cap and whip
    for q in range(6): s.lathe([(.125-.012*q, 0), (.128-.012*q, .065)], 12, 'prop', B if q % 2 else W, x, 0, z+q*.062)
    ball(s, (x+.02, 0, z+.45), .078, '#c9a27e', 9); s.lathe([(.090, 0), (.092, .03), (.075, .075), (.03, .10), (0, .105)], 12, 'prop', B, x+.02, 0, z+.46); s.box(x+.11, 0, z+.46, .08, .12, .014, 'prop', B)
    for k in (-1, 1): s.tube([(x, k*.105, z+.30), (x+.13, k*.17, z+.18), (x+.26, k*.10, z+.17)], .034, 'prop', B if k > 0 else W, 7, .024); s.tube([(x+.02, k*.08, z+.03), (x+.16, k*.20, z-.06), (x+.08, k*.27, z-.22)], .042, 'prop', W, 7, .03)
    s.tube([(x+.26, -.10, z+.17), (x-.10, -.22, z+.34), (x-.46, -.30, z+.22)], .010, 'prop', '#1d1d1f', 4, .004)

# ------------------------------------------------------------------ vehicles
GL, RB, CH, BK = '#1b2228', '#1c1c1e', '#a9adb1', '#141516'
def wheel(s, x, y, r, w, spokes=6):
    sg = 1 if y > 0 else -1; M = Matrix.Translation((x, y, r)) @ Matrix.Rotation(-sg*pi/2, 4, 'X'); n = 36 if HD else 14   # local z points outwards
    s.lathe([(r*.64, -w/2), (r*.90, -w/2), (r*.985, -w*.40), (r, -w*.25), (r, w*.25), (r*.985, w*.40), (r*.90, w/2), (r*.70, w*.49), (r*.655, w*.44)], n, 'prop', RB, M=M); s.lathe([(r*.66, w*.44), (r*.635, w*.47), (r*.60, w*.42), (r*.57, w*.18)], n, 'prop', CH, M=M); s.lathe([(r*.58, w*.18), (0, w*.16)], n, 'prop', '#26282b', M=M); s.lathe([(r*.17, w*.20), (r*.16, w*.36), (r*.10, w*.40), (0, w*.41)], 12, 'prop', CH, M=M)
    for i in range(spokes):
        a = i/spokes*TAU; c, d = cos(a), sin(a); q = lambda u, v, h: (c*u-d*v, d*u+c*v, h); s.mesh([q(r*.12, -r*.075, w*.36), q(r*.61, -r*.055, w*.40), q(r*.61, r*.055, w*.40), q(r*.12, r*.075, w*.36), q(r*.12, -r*.10, w*.2), q(r*.61, -r*.075, w*.2), q(r*.61, r*.075, w*.2), q(r*.12, r*.10, w*.2)], [(0, 1, 2, 3), (4, 5, 1, 0), (3, 2, 6, 7)], 'prop', CH, M=M)
def vehicle(s, L0, L1, W, wx, R, sill, belt, gh, roofz, ins, tall, nose):
    """body shell cut round real wheel arches; separate glasshouse with pillars; lamps, grille, mirrors, handles, plates.
    belt: height of the shoulder and bonnet along the car. gh: glass base rear/front, roof rear/front"""
    arc = R*1.24; c = '#ffffff'; X = sorted(set([round(L0+(L1-L0)*i/(44 if HD else 14), 3) for i in range((44 if HD else 14)+1)]+[round(x+cos(a)*arc, 3) for x in wx for a in [i/(20 if HD else 8)*pi for i in range((20 if HD else 8)+1)]])); X = [x for i, x in enumerate(X) if i == 0 or x-X[i-1] > .012]
    wid = lambda x: W*(1-.17*max(0, (x-L1+.62)/.62)**2.4-.10*max(0, (L0+.5-x)/.5)**2.4); zb = lambda x: lerp(belt, x)
    def low(x):
        z = sill+.10*max(0, (x-L1+.35)/.35)**2+.12*max(0, (L0+.3-x)/.3)**2
        for q in wx:
            if abs(x-q) < arc: z = max(z, R+math.sqrt(arc*arc-(x-q)**2))
        return z
    rows = []
    for x in X: w, a, b = wid(x), low(x), zb(x); h = b-a; H = [(w*.965, a), (w*.995, a+h*.22), (w*1.0, a+h*.55), (w*.988, a+h*.82), (w*.955, b-.012), (w*.90, b+.012), (w*.55, b+.030), (0, b+.040)]; rows.append([(x, -y, z) for y, z in H]+[(x, y, z) for y, z in H[-2::-1]])
    def tuck(r, x, k, up): m = sum(p[2] for p in r)/len(r); return [(x, p[1]*k, p[2]+(m-p[2])*up) for p in r]
    rows = [tuck(rows[0], L0-.05, .955, .16)]+rows+[tuck(rows[-1], L1+nose, .955, .20)]; n = len(rows[0]); s.loft(rows[::-1], 'prop', c, close=False); s.poly(rows[-1], 'prop', c); s.poly(rows[0][::-1], 'prop', c)
    s.box((L0+L1)/2, 0, sill-.06, L1-L0-.5, W*1.30, .62 if tall else .40, 'prop', BK); fx, rx = L1+nose, L0-.05
    # glasshouse
    b0, b1, r0, r1 = gh; yb, yr = W*.90, W*ins; side = lambda k, u, v: ((b0+(b1-b0)*u)*(1-v)+(r0+(r1-r0)*u)*v, k*(yb*wid((b0+(b1-b0)*u))/W*(1-v)+yr*v+.018*sin(v*pi)), (zb(b0+(b1-b0)*u)+.012)*(1-v)+roofz*v); nu, nv = 14 if HD else 6, 4 if HD else 3
    for k in (-1, 1): V = [side(k, i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]; F = [(i*(nv+1)+j, (i+1)*(nv+1)+j, (i+1)*(nv+1)+j+1, i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]; s.mesh(V, [f if k < 0 else f[::-1] for f in F], 'prop', GL)
    def screen(u, bow, top):
        V = []
        for j in range(5):
            v = j/4
            for i in range(11): t = i/5-1; p = side(1, u, v); V.append((p[0]+(bow*(1-v)+top*v)*(1-t*t), p[1]*t, p[2]+(.02+.03*v)*(1-t*t)))
        F = [(j*11+i, j*11+i+1, (j+1)*11+i+1, (j+1)*11+i) for j in range(4) for i in range(10)]; s.mesh(V, F if u else [f[::-1] for f in F], 'prop', GL)
    screen(1, .16, .07); screen(0, -.08, -.04); V = []; m = 10
    for i in range(m+1):
        u = i/m
        for j in range(9): t = j/4-1; x = r0+(r1-r0)*u+(.075*u-.045*(1-u))*(1-t*t)*(2*abs(u-.5))**3; V.append((x, t*(yr+.012), roofz-.006+.050*(1-t*t)+.030*(1-(2*u-1)**2)))
    s.mesh(V, [(i*9+j, (i+1)*9+j, (i+1)*9+j+1, i*9+j+1) for i in range(m) for j in range(8)], 'prop', c)
    for k in (-1, 1):
        s.tube([side(k, 1, v/4) for v in range(5)], .030, 'prop', c, 6); s.tube([side(k, 0, v/4) for v in range(5)], .050 if tall else .036, 'prop', c, 6); s.tube([side(k, u/6, 1) for u in range(7)], .022, 'prop', c, 6); s.tube([tuple(Vector(side(k, u/8, 0))+Vector((0, k*.006, .004))) for u in range(9)], .010, 'prop', CH, 4)
        P = [(b0+b1)*.5+.10*(b1-b0)*.5, b0+(b1-b0)*.24]
        for x in P: u = (x-b0)/(b1-b0); s.tube([tuple(Vector(side(k, u, v/3))+Vector((0, k*.004, 0))) for v in range(4)], .026, 'prop', RB, 4)
        for x in P+[b1-.10]: y = k*(wid(x)+.001); a = max(low(x), sill); s.tube([(x, y*.985, a+.02), (x, y, a+(zb(x)-a)*.45), (x, y*.985, zb(x)-.03)], .0045, 'prop', '#1c1c1e', 4)
        for x in P: s.box(x+.16, k*(W*.985+.012), zb(x)-.13, .16, .022, .028, 'prop', CH)
        mx = b1-.16; s.box(mx, k*(W+.05), zb(mx)+.02, .07, .16, .03, 'prop', RB); ball(s, (mx+.01, k*(W+.13), zb(mx)+.10), .088, c, 6, (.55, .95, .80)); s.box(mx-.040, k*(W+.13), zb(mx)+.055, .012, .13, .09, 'prop', CH)
        for q in wx: s.tube([(q+cos(a)*arc, k*(wid(q)*.968), R+sin(a)*arc) for a in (i/12*pi for i in range(13))], .018 if tall else .009, 'prop', '#30343a' if tall else c, 5)
        for q in wx: wheel(s, q, k*(W-.125), R, .265 if tall else .225, 6 if tall else 10)
        # lamps
        hz = zb(L1-.05)-(.17 if tall else .11); yl = k*W*.585; s.box(fx-.075, yl, hz-.015, .16, .36, .15 if tall else .10, 'prop', '#30343a'); s.box(fx-.068, yl+k*.012, hz+.005, .16, .30, .11 if tall else .055, 'prop', '#fff7dd'); s.box(fx-.05, k*W*.58, sill+.12, .06, .15, .06, 'prop', '#fff7dd')
        tz = zb(L0+.05)-(.36 if tall else .17); s.box(rx+.045, k*W*(.775 if tall else .60), tz, .11, .13 if tall else .40, .32 if tall else .12, 'prop', '#b3131a'); s.box(rx+.042, k*W*(.775 if tall else .52), tz+.03, .11, .10, .05, 'prop', '#f2ece2')
        if tall: s.tube([(r0+.15, k*(yr-.05), roofz+.055), (r0+.25, k*(yr-.05), roofz+.085), (r1-.25, k*(yr-.05), roofz+.085), (r1-.12, k*(yr-.05), roofz+.05)], .016, 'prop', CH, 5); s.box((wx[0]+wx[1])/2, k*(W-.02), sill-.05, wx[1]-wx[0]-2*arc-.05, .16, .035, 'prop', '#30343a')
    # face and tail
    gz = zb(L1-.05); s.box(fx-.03, 0, gz-(.24 if tall else .17), .075, W*.92, .20 if tall else .09, 'prop', BK)
    for i in range(3 if tall else 2): s.box(fx+.012, 0, gz-(.215 if tall else .155)+i*(.062 if tall else .035), .022, W*.88, .018 if tall else .010, 'prop', CH)
    s.box(fx+.008, 0, gz-(.17 if tall else .13), .03, .13, .10 if tall else .05, 'prop', CH); s.box(fx-.02, 0, sill+.07, .08, W*1.30, .13, 'prop', BK); s.box(fx+.022, 0, sill+.22, .012, .50, .11, 'prop', '#f4f4f0'); s.box(rx-.006, 0, (.72 if tall else .62), .016, .50, .11, 'prop', '#f4f4f0'); s.box(rx+.02, 0, sill+.04, .06, W*1.45, .13, 'prop', '#30343a'); s.tube([(rx+.1, -W*.55, sill), (rx-.03, -W*.55, sill)], .032, 'prop', CH, 8, cap=True)
def suv(s): vehicle(s, -2.42, 2.38, .97, (-1.42, 1.42), .395, .46, [(-2.42, 1.13), (-2.2, 1.17), (.9, 1.15), (1.15, 1.14), (2.0, 1.08), (2.38, .99)], (-2.34, 1.08, -2.12, .34), 1.83, .765, True, .07)
def car(s): vehicle(s, -2.38, 2.30, .915, (-1.42, 1.40), .335, .27, [(-2.38, .90), (-2.2, .965), (-1.5, .965), (1.1, .925), (1.4, .90), (2.0, .82), (2.30, .72)], (-1.98, 1.22, -1.02, .22), 1.405, .70, False, .09)

# ------------------------------------------------------------------ airliner: an A350-900 with the same measurements as the flight's aircraft (js/flight3d.js)
FONTS = '/System/Library/Fonts/Supplemental/'
def lettering(text, font, height):
    """flat outline of a word: triangles in (along, up), centred. Empty if the font is not on this computer"""
    import os
    if not os.path.exists(FONTS+font): return [], []
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.font = bpy.data.fonts.load(FONTS+font, check_existing=True); cu.size = 1; cu.resolution_u = 5 if HD else 2; o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:]); h = max(v.co.y for v in bm.verts)-min(v.co.y for v in bm.verts)
    for _ in range(3):  # short edges, so that the letters follow the curved skin
        e = [e for e in bm.edges if e.calc_length()*height/h > (.5 if HD else .95)]
        if e: bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    V = [(v.co.x, v.co.y) for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); bpy.data.objects.remove(o); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
    x0, x1, y0, y1 = min(v[0] for v in V), max(v[0] for v in V), min(v[1] for v in V), max(v[1] for v in V); k = height/(y1-y0); return [((x-(x0+x1)/2)*k, (y-(y0+y1)/2)*k) for x, y in V], F
def foil(c, t, n, cam=.02):
    o = []
    for i in range(-n, n+1): u = i/n; x = .5-.5*cos(abs(u)*pi); h = 5*t*(.2969*math.sqrt(x)-.126*x-.3516*x*x+.2843*x**3-.1036*x**4); o.append((x*c, (math.copysign(h, u) if i else 0)+cam*4*x*(1-x)*c))
    return [(a, b if j < len(o) else b) for j, (a, b) in enumerate(o)]
def airliner(s):
    AX = 6.4; R0 = 2.98; body, belly, wingc, mar = '#e4e6e9', '#b4bac1', '#c3c9cf', '#6b1233'; X = lambda st: 33-st; NS = 40 if HD else 16
    def sec(st):
        if st < 10: k = 1-st/10; return R0*max(0, 1-k**2.25)**.62, -.95*k**1.8
        if st > 43: k = (st-43)/23.8; return R0*(1-.9*k**1.75), 2.15*k**1.75
        return R0, 0
    def at_(st, a, side, up=0): r, c = sec(st); r += up; return (X(st), side*sin(a)*r, AX+c+cos(a)*r*1.02)   # a: angle down from the top
    n = 64 if HD else 20; S = [10*(u/.35)**1.7 if u < .35 else 10+(u-.35)/.25*33 if u < .6 else 43+(u-.6)/.4*23.8 for u in (i/n for i in range(n+1))]; V = []; C = []
    for st in S:
        r, c = sec(st)
        for j in range(NS): a = j/NS*TAU; V.append((X(st), -sin(a)*r, AX+c+cos(a)*r*1.02)); C.append(mix(body, belly, max(0, min(1, (-cos(a)-.25)*2.2))))
    s.mesh(V, [(i*NS+j, (i+1)*NS+j, (i+1)*NS+(j+1) % NS, i*NS+(j+1) % NS) for i in range(len(S)-1) for j in range(NS)], 'prop', C); s.poly(V[-NS:], 'prop', '#5b5f66')
    for sd in (1, -1):
        def patch(P, col, up=.02): s.mesh([at_(a, b, sd, up) for a, b in P], [tuple(range(len(P)))[::(-1 if sd > 0 else 1)]], 'prop', col)
        doors = (11.9, 23.3, 41.9, 55.3); st = 8.6; k = 0
        while st < 57:
            if all(abs(st-d) > 1.05 for d in doors) and (HD or k % 3 == 0): w = .13 if HD else .34; patch([(st-w, 1.35), (st+w, 1.35), (st+w, 1.46), (st-w, 1.46)], '#1b2228')
            st += .64; k += 1
        for d in doors:
            for a, b, c, e in ((-.52, .03, 1.10, 1.76), (.49, .03, 1.10, 1.76)): patch([(d+a, c), (d+a+b, c), (d+a+b, e), (d+a, e)], '#7d8590')
            patch([(d-.5, 1.08), (d+.5, 1.08), (d+.5, 1.10), (d-.5, 1.10)], '#7d8590'); patch([(d-.10, 1.30), (d+.10, 1.30), (d+.10, 1.40), (d-.10, 1.40)], '#1b2228')
        for q in ([(2.05, .02), (3.05, .02), (3.55, .44), (2.55, .52)], [(2.62, .55), (3.62, .47), (4.15, .80), (3.15, .96)], [(3.25, .99), (4.22, .84), (4.95, .98), (4.45, 1.12)]): patch(q, '#1b2228', .03)
        for text, font, h, cx, ca in (('QATAR', 'Georgia Bold.ttf', 2.55, 24, .80), ('\uFE94\uFEF3\uFEAE\uFEC4\uFED8\uFEDF\uFE8D', 'Arial Unicode.ttf', 2.0, 39.6, .80)):
            L, F = lettering(text, font, h)
            if L: kx = 1.32 if text == 'QATAR' else 1.1; s.mesh([at_(cx+u*kx*sd, ca-v/3.0, sd, .06) for u, v in L], F, 'prop', mar if text == 'QATAR' else '#8a8f97')
    # belly fairing
    s.loft([[(X(st), -cos(a)*3.45*min(1, k), AX-1.5-sin(a)*1.75*k) for a in (j/10*pi for j in range(11))] for st, k in ((17, .2), (20, 1), (26, 1.25), (36, 1.25), (40, 1), (44, .2))], 'prop', belly, close=False)
    m = 12 if HD else 5; wing = [(0, 20, 14.5, -1.75, .13), (2.6, 21, 13.4, -1.7, .13), (6.5, 23.8, 10.8, -1.25, .115), (10.5, 26.6, 8.7, -.75, .105), (17, 31.1, 6.7, .25, .1), (24, 36, 4.75, 1.65, .095), (28.6, 39.2, 3.4, 2.85, .09), (30.6, 41, 2.5, 3.6, .085), (31.8, 42.6, 1.7, 4.35, .08), (32.4, 44.2, .75, 5.1, .08)]
    def surf(rows, sd, cols):
        R = [[(X(st+q[0]), sd*y, AX+z+q[1]) for q in foil(c, t, m)] for y, st, c, z, t in rows]; s.loft(R if sd < 0 else R[::-1], 'prop', None, close=False, colors=cols if sd < 0 else cols[::-1])
    for sd in (1, -1):
        surf(wing, sd, [wingc]*7+[mix(wingc, mar, .4), mar, mar]); surf([(.3, 56.6, 7, 2.35, .1), (1.4, 57.4, 6.3, 2.4, .1), (9.4, 63.3, 2.4, 3.05, .09), (9.9, 64.2, 1.3, 3.1, .09)], sd, [wingc]*4)
        for y, st, z in ((7, 33, -2.0), (13.5, 34.6, -.85), (19, 36.6, .05)): s.tube([(X(st-2.2), sd*y, AX+z), (X(st), sd*y, AX+z-.22), (X(st+2.4), sd*y, AX+z-.05)], .34, 'prop', wingc, 7, .10)
        E = Matrix.Translation((X(22.6), sd*10.5, AX-2.95)) @ Matrix.Rotation(-pi/2, 4, 'Y'); g = 36 if HD else 14  # engine, its z runs aft
        s.lathe([(1.60, .30), (1.68, .06), (1.78, 0), (1.90, .08), (1.98, .30)][::-1], g, 'prop', '#a9adb1', M=E); s.lathe([(1.62, 5.12), (1.70, 5.1), (1.98, 3.7), (2.12, 2.3), (2.10, 1.1), (1.98, .30)], g, 'prop', '#dfe2e6', M=E); s.lathe([(1.50, 1.30), (1.60, .30)], g, 'prop', '#8d949d', M=E); s.lathe([(0, 1.25), (1.56, 1.30)], g, 'prop', '#2a2f36', M=E); s.lathe([(0, .55), (.28, .85), (.46, 1.24)], 10, 'prop', '#4a5058', M=E); s.lathe([(0, 8), (.50, 7), (.82, 6.6), (1.20, 5.2), (1.55, 5.0)], g, 'prop', '#77736e', M=E)
        for i in range(9): a = i/9*TAU; s.mesh([tuple(E @ Vector((cos(a+o)*r, sin(a+o)*r, 1.20))) for r, o in ((.42, 0), (1.50, .10), (1.50, .24), (.42, .22))], [(0, 1, 2, 3), (3, 2, 1, 0)], 'prop', '#5b636d')
        s.loft([[(X(22.6+a), sd*10.5-w, AX-2.95+h), (X(22.6+a), sd*10.5+w, AX-2.95+h)] for a, h, w in ((1.2, 2.05, .05), (3.0, 2.6, .36), (6.2, 2.35, .36), (8.5, 2.3, .05))], 'prop', wingc, close=False)
        for w in (-.42, .42): s.mesh([(X(22.6+1.4), sd*10.5+w*.4, AX-2.95+2.0), (X(22.6+3), sd*10.5+w, AX-.40), (X(22.6+8), sd*10.5+w, AX-.55), (X(22.6+7), sd*10.5+w, AX-1.75), (X(22.6+4), sd*10.5+w, AX-1.0)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], 'prop', wingc)
        s.tube([(X(35.4), sd*5.0, AX-1.6), (X(35.4), sd*5.3, .75)], .22, 'prop', '#a9adb1', 7); s.box(X(35.4), sd*5.3, .56, 2.4, .26, .26, 'prop', '#a9adb1'); s.box(X(35.4), sd*5.95, 2.4, 2.3, .07, 2.0, 'prop', wingc)
        for a in (-1, 1):
            for b in (-1, 1): y = sd*5.3+a*.72; s.tube([(X(35.4)+b*.95, y-.24, .70), (X(35.4)+b*.95, y+.24, .70)], .70, 'prop', '#1c1c1e', 18 if HD else 11, cap=True); s.tube([(X(35.4)+b*.95, y+a*.20, .70), (X(35.4)+b*.95, y+a*.26, .70)][::a], .32, 'prop', '#a9adb1', 8, cap=True)
        s.tube([(X(6.6), sd*.34-.16, .55), (X(6.6), sd*.34+.16, .55)], .55, 'prop', '#1c1c1e', 16 if HD else 11, cap=True); s.box(X(6.6), sd*.75, 2.6, 1.9, .05, 1.0, 'prop', body)
    s.tube([(X(6.4), 0, AX-2.6), (X(6.6), 0, .55)], .15, 'prop', '#a9adb1', 7)
    # fin: silver with the maroon oryx sweep, painted into a fine mesh
    fin = [(2.2, 49.6, 11.2, .09), (4, 52.6, 9.3, .09), (7.5, 56.2, 6.9, .09), (11.4, 60.2, 4.1, .085), (11.9, 61.1, 2.9, .08)]; nu, nv = (40, 34) if HD else (13, 11)
    def paint(u, v):  # u along the chord, v up the fin
        w = u-.10+.10*sin(v*3.2); in_ = .16 < w < .86-.30*abs(v-.42) and .06 < v < .95 and w > .55*(v-.52); line = any(abs(w-(.30+k*.19+.34*(v-.2)**1.7)) < .035 for k in range(3)) and v > .16; return mar if in_ and not line else body
    for sd in (1, -1):
        P = []; Q = []
        for j in range(nv+1):
            v = j/nv; z = 2.2+9.7*v; st, c, t = (lerp([(f[0], f[i]) for f in fin], z) for i in (1, 2, 3))
            for i in range(nu+1): u = i/nu; h = 5*t*c*(.2969*math.sqrt(u)-.126*u-.3516*u*u+.2843*u**3-.1036*u**4); P.append((X(st+u*c), sd*h, AX+z)); Q.append(paint(u, v))
        s.mesh(P, [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i)[::(-1 if sd < 0 else 1)][::-1] for j in range(nv) for i in range(nu)], 'prop', Q)
    ball(s, (X(33), 0, AX+R0*1.03), .14, '#b3131a', 5)

def far(f, ratio):
    """the same model with fewer triangles, for places seen from far away"""
    def g(s):
        t = kit.Site('t'); f(t); bm = bmesh.new(); cl = bm.verts.layers.float_color.new('tint'); vs = [bm.verts.new(v) for v in t.V]
        for idx, _, c, _ in t.F:
            try: bm.faces.new([vs[i] for i in idx])
            except ValueError: continue
            for k, i in enumerate(idx): vs[i][cl] = (*(c[k] if isinstance(c, list) else c), 1)
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; bpy.context.view_layer.update(); e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        s.mesh([tuple(v.co) for v in e.vertices], [tuple(p.vertices) for p in e.polygons], 'prop', [tuple(a.color)[:3] for a in e.attributes['tint'].data]); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.meshes.remove(e)
    return g

def falcon(s, mat='gold', col='#e0a63a'):
    """Tom Claassen's Falcon outside departures: hooded, wings folded like cloth, 12 m to the plume. Faces +x, stands on z = 0. An impression after photographs"""
    P = [('e', (.15, 0, 4.9), (2.05, 2.42, 4.1)), ('e', (.80, 0, 4.2), (1.72, 2.02, 3.3)), ('e', (.0, 0, 7.7), (1.45, 1.75, 1.5)), ('e', (.10, 0, 9.72), (1.42, 1.22, 1.16)), ('e', (.85, 0, 9.50), (1.12, .92, .80)), ('e', (.72, .72, 9.82), (.62, .42, .46)), ('e', (.72, -.72, 9.82), (.62, .42, .46)), ('e', (-.75, 0, 9.35), (.95, 1.12, .85)), ('e', (-1.5, 0, 2.6), (1.0, 1.7, 2.3))]
    P += [('t', [(.0, 0, 10.9, .42), (-.05, 0, 11.4, .24), (-.12, 0, 11.95, .07)]), ('t', [(1.45, 0, 9.68, .56), (2.05, 0, 9.56, .42), (2.42, 0, 9.22, .26), (2.46, 0, 8.78, .10)])]   # plume of the hood, hooked beak
    P += [('t', [(cos(a)*1.42-.15, sin(a)*1.62, 8.60+.42*cos(a+pi)+.10*sin(a*3), .27) for a in (i/14*TAU for i in range(15))])]   # collar
    P += [('t', [(.9, 1.45, 8.3, .20), (1.75, .75, 7.75, .22), (2.02, -.2, 6.9, .22), (2.10, -1.05, 5.9, .20)]), ('t', [(.9, -1.45, 8.3, .20), (1.65, -.85, 7.9, .20), (1.95, -.1, 7.45, .18)])]   # the cloth crosses on the chest
    for k in (-1, 1):
        P += [('e', (-.55, k*1.75, 5.0), (1.75, .85, 3.7)), ('e', (-1.05, k*1.55, 2.6), (1.25, .75, 2.1))]
        for q in ([(.55, 1.05, 8.6, .24), (1.45, 1.75, 7.1, .27), (1.75, 1.95, 5.2, .27), (1.35, 1.85, 3.2, .25), (.45, 1.65, 1.75, .20)], [(.0, 1.55, 8.4, .22), (.55, 2.35, 6.8, .26), (.60, 2.50, 4.8, .26), (.10, 2.30, 2.7, .24), (-.70, 1.95, 1.35, .18)], [(-.7, 1.55, 8.2, .22), (-.65, 2.45, 6.4, .24), (-.75, 2.55, 4.3, .24), (-1.25, 2.20, 2.2, .22), (-1.9, 1.5, .95, .16)], [(1.1, .30, 8.35, .18), (1.95, .75, 6.9, .20), (2.35, .80, 5.0, .20), (2.15, .65, 3.0, .18)]): P.append(('t', [(x, k*y, z, r) for x, y, z, r in q]))
        P += [('t', [(.35, k*.85, 1.7, .62), (.55, k*.95, .75, .50)])]+[('t', [(.55, k*.95, .55, .42), (.55+cos(a)*1.0, k*.95+sin(a)*.95, .42, .40), (.55+cos(a)*1.55, k*.95+sin(a)*1.45, .30, .30)]) for a in (-.62, 0, .62)]+[('t', [(.4, k*.95, .5, .36), (-.75, k*1.0, .30, .28)])]
    V, F = melt(P, .085 if HD else .12, 5, 5200); s.mesh(V, F, mat, [mix(col, '#8a5a14', .35*max(0, min(1, (1.4-z)/1.4))) for x, y, z in V])
