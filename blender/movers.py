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
