from sites import *

@site
def nmoq(s):
    """About 539 interlocking discs, 14 to 87 m across, sand-coloured fibre concrete, round the old palace (pub). A selection of the discs is modelled; height estimated at 40 m."""
    s.tess = 12; s.ao = 16; s.flood = 30; s.meta.update(cam=dict(t=[8, -4, 13], d=205, az=.95, el=.27, min=60, max=420, sh=150), ground='#d3c19b', fog=.0006)
    rn = random.Random(2019); C = ['#e2d0ad', '#e9dabb', '#d9c5a0', '#efe2c8']
    def disc(x, y, z, r, az, tilt, c):
        n = 40; th = 1.1 + r*.045; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(az, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
        p = [(r*.02, -th), (r*.55, -th*.86), (r*.94, -th*.34), (r, -.12), (r, .12), (r*.94, th*.34), (r*.55, th*.86), (r*.02, th)]
        s.lathe(p, n, 'concrete', c, M=M)
    arc = [(-62, -108), (-80, -74), (-84, -36), (-76, 4), (-58, 38), (-30, 64), (6, 80), (42, 88), (72, 74), (90, 46), (88, 10)]
    for i, (x, y) in enumerate(arc):
        a = math.atan2(y, x)
        disc(x, y, 14 + 5*sin(i*1.9), 27 + 8*sin(i*2.3+1), a, .10+.16*sin(i*1.7), C[i % 4]); disc(x*.96, y*.96, 24+4*sin(i*2.1), 19+5*cos(i*1.3), a+1, .22*cos(i*1.1), C[(i+1) % 4])
        for j in range(4):
            r = 13 + rn.random()**2*20; disc(x+(rn.random()-.5)*32, y+(rn.random()-.5)*32, r*.42+rn.random()*5, r, a+pi/2+(rn.random()-.5)*1.7, 1.12+rn.random()*.5, C[(i+j) % 4])
        if i % 2: disc(x*1.08, y*1.08, 9, 22, a+.6, .3, C[2])
        s.box(x, y, 0, 24, 22, 13, 'glass', '#3b474d', rot=a)
    disc(-70, -70, 30, 31, .6, .24, C[1]); disc(42, 84, 27, 34, 1.9, -.2, C[3]); disc(80, 60, 25, 26, .4, .3, C[1])
    ground(s, 1400, '#d9c8a4', 'sand', 34); s.disc(6, -14, .08, 72, 'paving', '#e6d9bd', 40)
    # the old palace of Sheikh Abdullah bin Jassim, restored in the middle
    W = '#f3ead8'
    s.M = at(18, -14, 0, .3)
    s.room(0, 0, 30, 13, 0, 9.5, 'plaster', W, para=1, roof='#d9cdb4', openings={k: [arch(u, 1, 1.6, 2.9) for u in rs] + [arch(u, 5.4, 1.6, 2.6) for u in rs] for k, rs in ((0, (-12, -8, -4, 0, 4, 8, 12)), (2, (-12, -8, -4, 0, 4, 8, 12)), (1, (-3, 0, 3)), (3, (-3, 0, 3)))}, fill='wood', fcol='#6b4a30')
    s.box(0, 0, 9.5, 12, 7, 4, 'plaster', W); s.merlons((-15, -6.5), (15, -6.5), 9.5, 'plaster', W, .8, .8, .4, .7); s.merlons((15, 6.5), (-15, 6.5), 9.5, 'plaster', W, .8, .8, .4, .7)
    for x, y, w, d, r in ((-34, -4, 9, 30, 0), (34, -2, 9, 26, 0), (0, 27, 44, 7, 0)): s.room(x, y, w, d, 0, 5, 'plaster', W, para=.7, roof='#d9cdb4', openings={k: [arch(u, 0, 2, 3.4) for u in ((-9, -4.5, 0, 4.5, 9) if k % 2 == (0 if w > d else 1) else (0,))] for k in range(4)}, fill='wood', fcol='#6b4a30')
    s.M = Matrix()
    s.poly([(70+a, -60+b, .1) for a, b in ell(30, 46, 26, .5)], 'glass', '#6db7bf'); s.path([(70+a, -60+b) for a, b in ell(30, 47, 27, .5)], 2, 'stone', '#e6dbc2', .12, close=True)
    for i in range(12): s.fountain(70+cos(i/12*TAU)*30, -60+sin(i/12*TAU)*14+cos(i/12*TAU)*8, .2, 5, .3, 24)
    s.scatter('palm', 34, -70, -120, 130, -84, 0, None, 1.1, 1.6); s.scatter('tree', 26, -20, -120, 140, -86, 0, None, .8, 1.3); s.scatter('shrub', 70, -40, -118, 120, -82, 0, None, .8, 1.8)
    s.box(0, -150, 0, 1000, 26, .12, 'asphalt', '#5a5b5f'); s.box(0, -150, .1, 1000, 2, .3, 'grass', '#7f9f54'); s.drive((-480, -156, .2), (480, -156, .2), n=10); s.drive((480, -144, .2), (-480, -144, .2), n=10)
    s.walk((-20, -76), (6, -44), (0, -26), n=8, z=.1); s.walk((50, -40), (30, -34), (-16, -34), n=6, z=.1); s.walk((60, 4), (44, 22), (2, 16), n=5, z=.1)
    for i in range(12): s.lamp(-44+i*14, -80, 0)
    for x, y in ((-46, -48), (-40, 6), (0, 44), (48, 38), (56, 0)): s.light(x, y, 1, 9, GOLDL)
    s.skyline(-300, 560, .3, 900, 34, 10, 30, 'resid', cols=['#e2d5bd', '#d8c7a8', '#ece4d4']); s.skyline(-700, 1500, .4, 1000, 40, 90, 260, depth=240)

@site
def edu(s):
    """Minaretein, the Education City Mosque: two minarets 90 m high leaning towards Makkah, building carried on five large columns (pub). Shell size estimated at 110 x 60 m, 27 m high."""
    s.tess = 9; s.ao = 16; s.flood = 60; s.meta.update(cam=dict(t=[6, 0, 24], d=165, az=.75, el=.1, min=50, max=330, sh=120), ground='#cdbf9f', fog=.0007)
    W = '#f6f3ec'; nu, nv = 40, 22
    H = lambda u: 27*sin(pi*min(1, u*.62+.02))**.85 * (1 - .0*u); B = lambda u: 5 + 27*sin(pi*(.06+.80*u))**.75; base = lambda u: 4.4 - 3.2*math.exp(-u*9)
    v = []; uv = []
    for i in range(nu+1):
        u = i/nu
        for j in range(nv+1):
            a = pi*j/nv; x = -58+108*u + 7*sin(u*3)*sin(a); y = cos(a)*B(u)*(1+.12*sin(a)); z = base(u) + sin(a)**.8*H(u)
            v.append((x, y, z)); uv.append((x/16, j/nv*60/16))
    s.mesh(v, [(i*(nv+1)+j, (i+1)*(nv+1)+j, (i+1)*(nv+1)+j+1, i*(nv+1)+j+1) for i in range(nu) for j in range(nv)], 'tri', W, uv)
    s.poly([v[nu*(nv+1)+j] for j in range(nv+1)], 'glass', '#33424a')  # the open east end
    e = [v[nu*(nv+1)+j] for j in range(nv+1)]; s.tube([(p[0]+.4, p[1], p[2]) for p in e], 1.3, 'concrete', W, 8)
    rim = [v[i*(nv+1)] for i in range(nu+1)]; rim2 = [v[i*(nv+1)+nv] for i in range(nu+1)]
    s.tube(rim, .8, 'concrete', W, 6); s.tube(rim2, .8, 'concrete', W, 6); s.loft([[p, (p[0], q[1]*0+p[1]*.0, p[2]-1.2), q] for p, q in zip(rim, rim2)][::-1], 'concrete', '#e2dccd', close=False)
    # five columns with a band of script, and the dark hall behind them
    s.prism([(x*.82-2, y*.74) for x, y in ell(28, 46, 22)], 0, 4.6, 'glass', '#2f3a40', top='#cfc6b4', tmat='concrete')
    for k, (x, y) in enumerate(((-36, -20), (-14, -27.5), (10, -31), (33, -28), (48, -16))):
        for sg in (1, -1): s.lathe([(2.1, 0), (1.5, 1.5), (1.45, 3.4), (2.6, 5.4), (4.2, 6.6)], 16, 'concrete', W, x, y*sg); s.lathe([(1.62, 1.8), (1.62, 3.0)], 16, 'gold', '#c8a45a', x, y*sg)
    # two ribbons sweep off the shell and rise as the minarets
    for sg in (1, -1):
        P = []; m = 26
        for i in range(m+1): t = i/m; P.append((-30+76*t+26*t**3, sg*(-28-10*t+16*t**3+6*sin(t*3)), 3 + 14*t**2 + 73*t**4.2))
        R = []
        for i, p in enumerate(P):
            d = (Vector(P[min(i+1, m)])-Vector(P[max(i-1, 0)])).normalized(); sd = d.cross(Vector((0, 1, 0))).normalized(); up = sd.cross(d); w = 4.4*(1-(i/m)**1.5*.90); h = 1.7*(1-(i/m)*.75); c = Vector(p)
            R.append([tuple(c+sd*a*w+up*b*h) for a, b in ((-1, 0), (-.5, .9), (.5, .9), (1, 0), (.5, -.9), (-.5, -.9))])
        s.loft(R if sg > 0 else R, 'concrete', W, cap=True); s.light(*P[-1], 7, '#fff0c8')
        for i in range(5, m-2, 3): s.light(P[i][0], P[i][1]-sg*3, P[i][2], 3, '#ffe2ae')
        s.tube([P[-1], (P[-1][0]+.4, P[-1][1], P[-1][2]+4)], .25, 'gold', '#d9b35c', 5, .05)
    ground(s, 1200, '#d8c9a6', 'sand', 30); s.disc(0, 0, .06, 86, 'paving', '#e4dac3', 48)
    for y in (-52, 56): s.poly([(x+a, y+b, .12) for x in (0,) for a, b in ell(26, 58, 13)], 'grass', '#7fa052')
    for i in range(4): s.path([(-90+i*3, -70+i*3.4), (-40, -44+i*2.2), (30, -46+i*2.2), (84, -60+i*3)], 1, 'glass', ['#8a1c2c', '#f2f0ea', '#d9a43a', '#5fb7c4'][i], .2)
    s.scatter('tree', 22, -56, -62, 56, -42, .1, None, 1.0, 1.7); s.scatter('tree', 26, -56, 44, 56, 66, .1, None, 1, 1.8); s.scatter('palm', 20, -110, -90, 110, -72, 0, None, 1.2, 1.6); s.scatter('shrub', 60, -56, -62, 56, -42, .1, None, .8, 1.6)
    s.walk((74, -40), (58, -14), (56, 6), n=9, z=.1); s.walk((-70, -36), (-20, -38), (40, -38), n=8, z=.1)
    for i in range(10): s.lamp(-72+i*16, -68)
    s.skyline(100, 330, 0, 600, 12, 14, 34, 'resid', cols=['#efece4', '#dcd8cc', '#e5e0d2'])

def mullions(s, x0, x1, y, z0, z1, nx, nz, col='#4a4d50'):
    for i in range(nx+1): s.box(x0+(x1-x0)*i/nx, y, z0, .12, .12, z1-z0, 'metal', col)
    for i in range(nz+1): s.box((x0+x1)/2, y, z0+(z1-z0)*i/nz-.06, x1-x0, .12, .12, 'metal', col)

@site
def msheireb(s):
    """Low-rise quarter with shaded lanes and a free tram (pub). Street section estimated from photographs: 24 m wide, blocks of 5 to 7 floors."""
    s.tess = 5; s.ao = 12; s.flood = 16; s.meta.update(cam=dict(t=[0, 6, 6], d=48, az=.05, el=.11, min=14, max=66, sh=62, hi=1.1, swing=.16), ground='#cbbd9f', fog=.0012)
    S = ['#efe6d4', '#e4d6bb', '#f4efe4', '#dccbab']
    def block(x, y, w, d, fl, face, c, style):
        """face: +1 looks east, -1 west; the street side gets a colonnade and deep windows"""
        h = 5.4 + fl*3.9; rot = pi/2 if face > 0 else -pi/2; s.M = at(x, y, 0, rot); n = max(3, round(d/4.2)); st = d/n; op = [rect(-d/2+(i+.5)*st, .0, st-1.1, 4.6) for i in range(n)]
        for f in range(fl):
            for i in range(n):
                u = -d/2+(i+.5)*st; z = 6.6+f*3.9
                if style == 0: op.append(rect(u, z, 1.25, 2.7))
                elif style == 1: op += [rect(u-.8, z, .7, 2.7), rect(u+.8, z, .7, 2.7)]
                else: op.append(rect(u+(.7 if (f+i) % 2 else -.7), z, 1.7, 2.5))
        sd = lambda k: [rect(-w/2+(i+.5)*(w/3), 6.6+f*3.9, 1.3, 2.6) for i in range(3) for f in range(fl)]
        s.room(0, 0, d, w, 0, h, 'concrete', c, t=.9, para=1.1, roof='#cfc6b4', openings={0: op, 1: sd(1), 3: sd(3)}, fill='glass', fcol='#36454d')
        s.box(0, 0, h-1.2, d*.45, w*.45, 3.4, 'metal', '#cfd2d2'); s.box(0, -w/2-1.4, 4.75, d-.6, 2.8, .22, 'metal', '#8a7a5e'); s.box(0, -w/2+1.6, 0, d-1, .2, 4.6, 'bulb', '#8a6a44'); s.M = Matrix()
        for i in range(0, n, 2): s.light(x+face*(w/2+1), y-d/2+(i+.5)*st, 4.2, 3, '#ffdca4')
    y = -46
    for i, (d, fl) in enumerate(((26, 5), (30, 6), (24, 4), (34, 6))): block(-21, y+d/2, 18, d-2, fl, 1, S[i % 4], i % 3); y += d + (3 if i != 1 else 8)
    y = -52
    for i, (d, fl) in enumerate(((22, 4), (32, 5), (28, 7), (32, 5))): block(21, y+d/2, 18, d-2, fl, -1, S[(i+2) % 4], (i+1) % 3); y += d + (3 if i != 1 else 7)
    s.box(0, 10, -.3, 70, 160, .32, 'paving', '#ddd0b6'); ground(s, 900, '#cbbd9f', 'paving', 16, h=lambda x, y: -.2)
    for x in (-1.2, 1.2): s.box(x-1.5, 10, .02, .14, 160, .05, 'metal', '#6a6a6a')
    for i in range(-6, 9): s.box(-1.5, i*9+3, .0, 5.2, .35, .05, 'stone', '#8a7a66')
    s.drive((-1.5, -66), (-1.5, 86), n=2, kind='tram', v=5, z=.06)
    for i in range(8): s.lamp(4.2, -46+i*16); s.put('tree', 7.2, -40+i*15, 0, None, 1.15); s.put('tree', -8.2, -34+i*15, 0, None, 1.05); s.box(7.2, -40+i*15, 0, 2.4, 2.4, .5, 'stone', '#d8c8a6')
    for i in range(7): s.put('umbrella', 9.6, -30+i*8, 0); s.put('bench', -6.4, -26+i*12, 0, pi/2)
    for k in range(5):  # fabric shades across the lane
        yy = -14+k*13; s.mesh([(-11.5, yy, 14), (11.5, yy+1, 13), (11.5, yy+6, 13.6), (-11.5, yy+5, 13), (0, yy+3, 11.4)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)], 'fabric', '#f5efe0')
    s.walk((-7, -58), (-7, 70), n=9); s.walk((6, 66), (6, -56), n=9); s.walk((9, -20), (3, -8), (3, 30), n=4)
    s.skyline(0, 260, 0, 460, 12, 30, 70, cols=['#cfc6b2', '#b9c6c8', '#d9d3c5'])

def superell(n, a, b, p): return ell(n, a, b, 0, p)

@site
def albayt(s):
    """Al Bayt: 372 x 310 m, highest point 46.9 m (pub). Upright cream walls with dark bands, a peaked membrane roof over each stand, sliding roof panels, red arched entrances; drawn after press photographs."""
    s.tess = 40; s.ao = 30; s.flood = 50; s.meta.update(cam=dict(t=[0, -14, 12], d=430, az=.42, el=.27, min=150, max=800, sh=280), ground='#cdb68e', fog=.00035)
    K = '#2f2622'; C = '#efe0c0'; RED = '#a81f2b'; A, B = 186, 155; nx, ny, m = 7, 5, 8
    # outline: scalloped between masts, square corners. Each point keeps (x, y, side, position along the side)
    side = lambda k, u: [(u*A, -B), (A, u*B), (-u*A, B), (-A, -u*B)][k]; P = []; nodes = []
    for k in range(4):
        n = nx if k % 2 == 0 else ny
        for i in range(n):
            nodes.append((side(k, i/n*2-1), k))
            for j in range(m): u = (i+j/m)/n*2-1; x, y = side(k, u); d = 7*sin(j/m*pi); P.append((x-[0, 1, 0, -1][k]*d, y-[-1, 0, 1, 0][k]*d, k, u))
    N = len(P); door = [k % 2 == 0 and abs(u+1/nx/m) < 1/nx for _, _, k, u in P]; z0, z1 = 6.5, 29
    # walls: cloth bands over a dark glazed base, a lattice of windows below the roof
    for a, b, c in ((0, .07, K), (.07, .20, C), (.20, .225, K), (.225, .31, C), (.31, .335, K), (.335, .36, C), (.36, .43, K), (.43, .455, C), (.455, .48, K), (.48, .68, C), (.68, .705, K), (.705, .86, C), (.86, 1, None)):
        lo, hi = z0+(z1-z0)*a, z0+(z1-z0)*b
        for i in range(N):
            if door[i]: continue
            p, q = P[i], P[(i+1) % N]; s.mesh([(p[0], p[1], lo), (q[0], q[1], lo), (q[0], q[1], hi), (p[0], p[1], hi)], [(0, 1, 2, 3)], 'fabric' if c else 'glass', c or '#3a332d')
    for z in (z0+(z1-z0)*.86, z0+(z1-z0)*.93, z1): s.tube([(x, y, z) for x, y, _, _ in P+P[:1]], .55 if z == z1 else .3, 'metal', '#4a4038', 4)
    for i in range(0, N, 1): x, y, k, _ = P[i]; s.tube([(x*1.001, y*1.001, z0+(z1-z0)*.86), (x*1.001, y*1.001, z1)], .28, 'metal', '#4a4038', 4)
    s.prism([(x*.965, y*.96) for x, y, _, _ in P[::4]], 0, z0+.5, 'glass', '#2c2a28', cap=False)
    for i in range(2, N, 4): x, y, k, u = P[i]; door[i] or s.tube([(x*.985, y*.985, 0), (x*.998, y*.998, z0)], .55, 'concrete', '#d9ceb6', 6)
    # roof: eaves, up to a ridge with peaks over the masts, down to the opening
    def peak(k, u):
        f = lambda c, h, w: h*math.exp(-abs(u-c)/w)
        return 33.5 + (max(f(-.17, 13.4, .15), f(.17, 13.4, .15), f(-.66, 7.5, .13), f(.66, 7.5, .13)) if k % 2 == 0 else max(f(-.42, 6, .18), f(.42, 6, .18)))
    op = lambda x, y: (max(-76, min(76, x*.46)), max(-54, min(54, y*.40))); rows = []; T = [0, .1, .2, .3, .4, .47, .55, .66, .8, 1]
    for t in T:
        r = []
        for x, y, k, u in P: ox, oy = op(x, y); h = peak(k, u); z = z1+.4+(h-z1)*(t/.47)**1.12 if t <= .47 else 36.2+(h-36.2)*(1-(t-.47)/.53)**1.5; r.append((x*(1.012-.012*min(1, t*5))+(ox-x)*t, y*(1.012-.012*min(1, t*5))+(oy-y)*t, z))
        rows.append(r)
    s.loft(rows, 'fabric', C, colors=[mix(C, '#d8c29a', .35*(1-t)) for t in T]); s.loft([[(x, y, z-1.4) for x, y, z in r] for r in rows[::-1]], 'fabric', '#d3c4a4')
    s.loft([[(x, y, z+.5) for x, y, z in rows[-1]], [(x*.985, y*.985, z-6) for x, y, z in rows[-1]]], 'metal', '#d5cdbd')
    # sliding roof: arched panels stacked at both ends of the opening
    for x0, x1, lift in ((60, 77, 2.2), (45, 62, 1.6), (31, 47, 1.0), (18, 33, .4), (-77, -60, 1.2), (-62, -47, .5)):
        g = [(j/14*2-1) for j in range(15)]; arcz = lambda v: 37+lift+7.5*(1-v*v); s.loft([[(x, v*53, arcz(v)) for v in g] for x in (x0, x1)], 'metal', '#aeb4b8', close=False); s.loft([[(x, v*53, arcz(v)-.8) for v in g] for x in (x1, x0)], 'metal', '#8d9296', close=False)
        for x in (x0, (x0+x1)/2, x1): s.tube([(x, v*53, arcz(v)+.25) for v in g], .5, 'metal', '#e2dfd6', 4)
    # stands and pitch
    st = lambda a, b, z: [(x, y, z) for x, y in superell(48, a, b, 3.2)]
    s.loft([st(60, 41, 1), st(82, 60, 13), st(83, 61, 13.6), st(85, 63, 14.8), st(86, 64, 15.2), st(116, 92, 32)][::-1], 'paint', '#7b1c33', colors=['#7a1734', '#8a1538', '#f0e8dc', '#f0e8dc', '#7a1734', '#8a1538']); s.poly(st(61, 42, .9), 'grass', '#5da03d')
    for i in range(10): s.box(-47+i*10.5, 0, .92, 5.2, 68, .03, 'grass', '#6db24a')
    for a, b in (((-52, -34), (52, -34)), ((52, -34), (52, 34)), ((52, 34), (-52, 34)), ((-52, 34), (-52, -34)), ((0, -34), (0, 34))): s.path([a, b], .5, 'paint', '#ffffff', 1.0)
    s.path([(x, y) for x, y in ell(32, 9.15)], .5, 'paint', '#ffffff', 1.0, close=True)
    # red entrances, one on each long side
    w = A*2/nx
    for sg in (-1, 1):
        s.wall((-w/2*-sg, sg*B) if sg > 0 else (-w/2, -B), (-w/2, B) if sg > 0 else (w/2, -B), 0, z1, 9, 'paint', RED, [arch(w/2, .05, 31, 19.5, 'round', 18)], 'glass', '#35433f')
        q = [(cos(i/12*pi)*13, 12+sin(i/12*pi)*5) for i in range(13)]; s.loft([[(x, sg*(B+d), z) for x, z in q][::sg] for d in (2, 15)], 'fabric', '#f3e8d0', close=False); s.loft([[(x, sg*(B+d), z-.5) for x, z in q][::-sg] for d in (2, 15)], 'fabric', '#e3d6ba', close=False)
        for i in range(5): s.light(-20+i*10, sg*(B+2), 2, 10, GOLDL)
    # drop-off loop on a viaduct
    M = '#6a3a44'; z = 8; L = [(sin(i/40*TAU)*33, -(B+34)+cos(i/40*TAU)*24, z) for i in range(40)]; s.path(L, 12, 'asphalt', M, 0, close=True)
    for r in (40, 27): s.tube([(sin(i/40*TAU)*r, -(B+34)+cos(i/40*TAU)*(r*.73), z+.5) for i in range(41)], .55, 'concrete', '#e6d9bd', 5)
    s.loft([[(sin(i/40*TAU)*39, -(B+34)+cos(i/40*TAU)*29.5, h) for i in range(40)] for h in (z-.05, z-1.6)], 'concrete', '#d9ccb0'); s.loft([[(sin(i/40*TAU)*27, -(B+34)+cos(i/40*TAU)*18.5, h) for i in range(40)] for h in (z-1.6, z-.05)], 'concrete', '#d9ccb0')
    for sg in (-1, 1):
        R = [(sg*30, -(B+44), z), (sg*24, -(B+66), z), (sg*13, -(B+96), z), (sg*7, -(B+130), z*.9), (sg*6.4, -(B+190), z*.45), (sg*6.4, -(B+260), .15)]; s.path(R, 12, 'asphalt', M, 0); s.tube([(x+sg*6.2, y, h+.5) for x, y, h in R], .5, 'concrete', '#e6d9bd', 5); s.loft([[(x+sg*6.2, y, h-1.6), (x+sg*6.2, y, h)][::sg] for x, y, h in R[::-1]], 'concrete', '#d9ccb0', close=False)
    for i in range(10): q = i/10*TAU; s.lathe([(1.1, 0), (1.1, z-1.4)], 10, 'concrete', '#d9ccb0', sin(q)*33, -(B+34)+cos(q)*24)
    s.drive((-6, -(B+250), .4), (-7, -(B+130), z*.9), (-13, -(B+96), z), (-30, -(B+44), z), n=4, z=.1, v=8)
    # stair wedges at the masts, plaza, gardens, ring road
    for (x, y), k in nodes[::1]:
        if abs(x) < w and k % 2 == 0: continue
        r = [0, pi/2, pi, -pi/2][k]; s.M = at(x, y, 0, r); s.mesh([(-7, 1, 0), (7, 1, 0), (7, -21, 0), (-7, -21, 0), (-7, 1, 6.4), (7, 1, 6.4)], [(3, 2, 5, 4), (2, 1, 5), (0, 3, 4)], 'concrete', '#e2d5b8'); s.M = Matrix(); s.light(x*1.05, y*1.05, 2, 8, GOLDL)
    s.poly([(x, y, .05) for x, y in ell(72, 300, 262)], 'paving', '#cbc5b9'); s.path(ell(72, 312, 274), 17, 'asphalt', '#5a5b5f', .1, close=True); c = ell(72, 312, 274); s.drive(*(c+c[:1]), n=18, z=.15, v=13)
    for i in range(20):
        q = (i+.5)/20*TAU; x, y = cos(q)*255, sin(q)*224
        if abs(x) > 60: s.M = at(x, y, 0, q+pi/2); s.box(0, 0, 0, 30, 15, .9, 'concrete', '#e2d5b8', top='#7d9a55'); [s.put('tree', u, v, .9, None, .9) for u, v in ((-10, 3), (-3, -3), (5, 3), (11, -2))]; s.M = Matrix()
    ground(s, 2600, '#d2bb93', 'sand', 36, amp=3, flat=640)
    for x, y, a, b in ((-250, -390, 200, 95), (250, -390, 200, 95), (-470, -60, 120, 190), (470, 40, 120, 190)): s.poly([(x+p, y+q, .06) for p, q in ell(36, a, b, 0, 2.6)], 'grass', '#7ea152'); s.scatter('palm', 12, x-a*.7, y-b*.7, x+a*.7, y+b*.7, 0, None, 1.7, 2.4); s.scatter('tree', 18, x-a*.75, y-b*.75, x+a*.75, y+b*.75, 0, None, 1.4, 2.4)
    s.poly([(-300+x, -400+y, .12) for x, y in ell(32, 62, 34)], 'glass', '#4f8f9c'); s.path([(-300+x, -400+y) for x, y in ell(32, 63, 35)], 2.5, 'stone', '#e6dbc2', .13, close=True)
    for i in range(12): q = (i+.5)/12*TAU; x, y = cos(q)*285, sin(q)*248; s.lathe([(.7, 0), (.4, 24)], 8, 'metal', '#d9d6cc', x, y); s.box(x, y, 24, 5, 1, 2.4, 'metal', '#e6e4dc', rot=q+pi/2); s.light(x, y, 25, 12, '#fff2d2')
    for i in range(6): a = i*1.05+.5; s.walk((cos(a)*250, sin(a)*222), (cos(a)*205, sin(a)*178), n=8, z=.1)
    s.skyline(-500, 1250, .35, 1500, 60, 7, 16, 'resid', cols=['#e2d5bd', '#ece4d4', '#d8c7a8'])

@site
def lusailst(s):
    """Roof 307 m across on a cable net like a spoked wheel; golden triangular facade panels with openings (pub). Rim height estimated at 74 m."""
    s.tess = 40; s.ao = 40; s.flood = 110; s.meta.update(cam=dict(t=[0, 0, 26], d=430, az=.5, el=.2, min=170, max=820, sh=250), ground='#cdb68e', fog=.00035)
    n = 108; dip = lambda q: 7*cos(2*q); G = '#dba94e'
    prof = [(122, 0), (136, 14), (146, 30), (152, 46), (153.5, 60), (151, 72)]
    ring = lambda r, z, k=0: [(cos(i/n*TAU)*r, sin(i/n*TAU)*r, z + dip(i/n*TAU)*k) for i in range(n)]
    v = []; uv = []
    for k, (r, z) in enumerate(prof):
        for i in range(n+1): q = i/n*TAU; v.append((cos(q)*r, sin(q)*r, z+dip(q)*(z/72)**2)); uv.append((i/n*TAU*150/38, z/38*1.15))
    s.mesh(v, [(k*(n+1)+i, k*(n+1)+i+1, (k+1)*(n+1)+i+1, (k+1)*(n+1)+i) for k in range(len(prof)-1) for i in range(n)], 'tri', [mix(G, '#f2cf85', (k/5)*.5) for k in range(6) for _ in range(n+1)], uv)
    s.tube(ring(151, 72.5, 1)+ring(151, 72.5, 1)[:1], 1.3, 'gold', '#e4b75f', 6)
    # roof: folded membrane between radial cables, round the opening
    m = 72; R1 = [(cos(i/m*TAU)*150, sin(i/m*TAU)*150, 71+dip(i/m*TAU)+(2.2 if i % 2 else 0)) for i in range(m)]; R2 = [(cos(i/m*TAU)*112, sin(i/m*TAU)*112, 63+dip(i/m*TAU)*.5+(3 if i % 2 else 0)) for i in range(m)]; R3 = [(cos(i/m*TAU)*74, sin(i/m*TAU)*66, 60+(1.4 if i % 2 else 0)) for i in range(m)]
    s.loft([R1, R2, R3], 'fabric', '#f7f3ea', sharp=True); s.loft([[(x, y, z-1.2) for x, y, z in r] for r in (R3, R2, R1)], 'fabric', '#d9d2c4')
    s.tube(R3+R3[:1], .8, 'metal', '#e9e9e6', 5)
    for i in range(0, m, 3): a, b = R3[i], R1[i]; s.tube([(a[0], a[1], a[2]+7), (b[0], b[1], b[2]+1)], .22, 'metal', '#e9e9e6', 3); s.tube([a, (a[0], a[1], a[2]+7)], .22, 'metal', '#e9e9e6', 3)
    rr = [(x, y, 67) for x, y, z in R3]; s.tube(rr+rr[:1], .4, 'metal', '#e9e9e6', 4)
    st = lambda a, b, z: [(x, y, z) for x, y in ell(56, a, b, 0, 2.6)]
    s.loft([st(62, 44, 2), st(90, 74, 20), st(92, 76, 22), st(116, 104, 40), st(118, 106, 42), st(144, 138, 62)][::-1], 'paint', '#7a1b30', colors=['#8a5a2c', '#7a1b30', '#e9dcc4', '#8a1f38', '#e9dcc4', '#7a1b30'])
    s.poly(st(62.5, 44.5, 1.8), 'grass', '#5da03d')
    for i in range(10): s.box(-47+i*10.5, 0, 1.85, 5.2, 68, .03, 'grass', '#6db24a')
    for a, b in (((-52, -34), (52, -34)), ((52, -34), (52, 34)), ((52, 34), (-52, 34)), ((-52, 34), (-52, -34)), ((0, -34), (0, 34))): s.path([a, b], .5, 'paint', '#ffffff', 2)
    s.path([(x, y) for x, y in ell(32, 9.15)], .5, 'paint', '#ffffff', 2, close=True)
    # moat of glass at the foot, plaza rings
    s.lathe([(119, 0), (119, 9)], 72, 'glass', '#3a4a52'); s.disc(0, 0, .1, 205, 'paving', '#e2d8c0', 72); s.lathe([(170, .12), (170, .9), (172, .9), (172, .12)], 72, 'stone', '#efe6d0'); ground(s, 2600, '#d2bb93', 'sand', 34, amp=2, flat=460)
    c = [(x, y) for x, y in ell(72, 232)]; s.path(c, 18, 'asphalt', '#5a5b5f', .12, close=True); s.drive(*(c+c[:1]), n=16, z=.2, v=13)
    for i in range(64): q = i/64*TAU; s.put('palm', cos(q)*186, sin(q)*186, .1, None, 2)
    for i in range(40): q = i/40*TAU; s.light(cos(q)*124, sin(q)*124, 3, 12, '#ffc873')
    for i in range(24): q = i/24*TAU; s.box(cos(q)*127, sin(q)*127, 0, 9, 7, 5.5, 'concrete', '#efe6d2', rot=q+pi/2)
    for i in range(8): a = i*.785+.2; s.walk((cos(a)*200, sin(a)*200), (cos(a)*142, sin(a)*142), n=7, z=.12)
    for x, y in ((420, 330), (470, 290)): s.loft([(ell(24, r, r*.8, z*.002), z) for r, z in ((20, 0), (24, 60), (23, 160), (14, 260), (7, 300))], 'tower', '#a9b9c0', M=at(x, y), uv=True)
    s.skyline(0, 900, 0, 1500, 40, 20, 90, cols=['#e2d8c4', '#c9d2d6', '#d8d2c2', '#cfc6b2']); s.skyline(-900, 0, pi/2, 1200, 26, 15, 60, 'resid')

@site
def lusail(s):
    """Katara Towers: two arched towers, 211 m, 36 floors above a podium, drawn from the crossed swords of the national seal (pub). Span estimated from photographs."""
    s.tess = 26; s.ao = 34; s.flood = 200; s.meta.update(cam=dict(t=[0, 0, 74], d=400, az=.28, el=.04, min=130, max=820, sh=230, lo=-.1), water=dict(z=-2.5), birds=12, ground='#cdbf9f', fog=.00032)
    m = 48
    for sd in (-1, 1):
        R = []; C = []
        for i in range(m+1):
            u = i/m; t = .10+u*2.56; w = (46*(1-u)**.8+4)*.5; d = 46*(1-u*.80)*.5; ox, oz = sin(t), -cos(t)
            mk = lambda o, y: (sd*((104+o)*ox+3), y, max(0, 106+(104+o)*oz)); R.append([mk(w, -d*.55), mk(w, d*.55), mk(w*.3, d), mk(-w*.8, d*.62), mk(-w, 0), mk(-w*.8, -d*.62), mk(w*.3, -d)][::-sd])
        n = 7; dist = [0]
        for a, b in zip(R, R[1:]): dist.append(dist[-1]+(Vector(a[3])-Vector(b[3])).length)
        for j in range(n):
            jj = (j+1) % n; va = []; ua = []
            for k in range(m+1): va += [R[k][j], R[k][jj]]; ln = (Vector(R[k][j])-Vector(R[k][jj])).length; ua += [(0, dist[k]), (ln, dist[k])]
            spine = (j == (0 if sd < 0 else 5))
            s.mesh(va, [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(m)], 'tower', '#b9c7cb', ua)
        # bronze ribs along the outer edge and round each floor band
        for j in range(n): s.tube([R[k][j] for k in range(m+1)], .8, 'metal', '#d9c49a', 4, .3)
        for k in range(2, m, 2): s.tube(R[k]+R[k][:1], .42, 'metal', '#e3d3b0', 3)
        tip = Vector(R[-1][3]); s.tube([tuple(tip), tuple(tip+Vector((-sd*7, 0, 6))), tuple(tip+Vector((-sd*9, 0, 13)))], 1.4, 'metal', '#d9c49a', 6, .2); s.light(*(tip+Vector((-sd*8, 0, 12))), 16, '#fff')
        for k in range(4, m, 6): s.light(*[(a+b)/2 for a, b in zip(R[k][2], R[k][3])], 9, '#ffd9a0')
    # podium
    for a, b, z0, z1, c in ((150, 48, -1, 9, '#e2d6ba'), (142, 43, 9, 14, '#eadfc6'), (118, 34, 14, 20, '#e2d6ba')): s.prism(superell(56, a, b, 3), z0, z1, 'punched', c, uv=True, top='#d8ccb0') if z1 > 14 or z0 < 0 else s.prism(superell(56, a, b, 3), z0, z1, 'concrete', c)
    s.dome(0, 0, 20, 16, 11, 'glass', '#6f8f9c', 24)
    # shore, promenade, marina
    s.prism(superell(60, 330, 118, 3.5), -8, 0, 'stone', '#d3c4a3', tmat='paving', top='#e0d4ba'); s.box(0, 420, -8, 2600, 640, 7.9, 'paving', '#cfc2a6')
    s.path([(-320, -84), (-200, -104), (0, -110), (200, -104), (320, -84)], 12, 'paving', '#efe5cf', .1); s.poly([(x*1.0, y-66, .1) for x, y in ell(40, 220, 14)], 'grass', '#7fa052')
    for i in range(40): s.put('palm', -290+i*15, -96+abs(i-20)**2*.05, 0, None, 1.7)
    for i in range(18): s.lamp(-280+i*33, -106+abs(i-8.5)**2*.3)
    s.box(-430, -120, -3, 7, 200, 2, 'wood', '#b08c5c'); [s.box(-430, -200+i*26, -2.6, 70, 2, 1.2, 'wood', '#b08c5c') for i in range(7)]
    for i in range(7): [s.boat('yacht', -430+sx*(12+k*11), -193+i*26, pi/2, 0, 1.0+.3*(i % 3)) for sx in (-1, 1) for k in range(2)]
    for b in (('yacht', 60, -190, .1, 90, 1.6), ('dhow', -120, -230, .2, 60, 1.4), ('dhow', 210, -260, 2.8, 70, 1.3), ('yacht', 250, -170, .4, 40, 1.4), ('abra', 0, -140, 0, 60, 1.5)): s.boat(*b)
    s.walk((-300, -88), (-100, -108), (100, -108), (300, -88), n=16, z=.15); s.skyline(-560, 560, .1, 700, 26, 40, 150, cols=['#c9d2d6', '#e2d8c4', '#a9b7bd', '#d8d2c2']); s.skyline(620, 480, -.1, 640, 22, 40, 130, cols=['#c9d2d6', '#e2d8c4', '#d8d2c2'])
    s.drive((-900, 150, .1), (900, 150, .1), n=12); s.box(0, 150, -.1, 2400, 16, .15, 'asphalt', '#5a5b5f')

@site
def serra(s):
    """Four steel plates, two 16.7 m and two 14.7 m high and 4 m wide, at uneven intervals in a line of roughly a kilometre (pub)."""
    s.tess = 5; s.ao = 10; s.flood = 1; s.meta.update(cam=dict(t=[0, 0, 7.5], d=44, az=-1.12, el=.06, min=14, max=130, sh=60, lo=.02), ground='#d6c39c', relief=1, fog=.0007)
    def H(x, y):
        z = .5*fbm(x*.02, y*.02, 2)*smooth(8, 40, math.hypot(x, y))
        for sg in (-1, 1): e = abs(y*sg-(170+40*fbm(x*.004, sg*3, 1)))/1; z += 20*smooth(120, 175, y*sg + 26*fbm(x*.007, y*.01, sg)) * (1+.12*fbm(x*.03, y*.03, 4))
        return z - .03
    s.terrain(H, 1500, 64, 'sand', lambda x, y, z: mix(mix('#e3d3ae', '#cfb68a', .5+.5*fbm(x*.02, y*.02, 9)), '#efe6d2', smooth(3, 14, z)*.8), 2.0, matfn=lambda x, y: 'rock' if H(x, y) > 3 else 'sand')
    for x, h in ((0, 14.7), (-190, 16.7), (260, 16.7), (560, 14.7)):
        s.box(x, 0, -.5, .14, 4, h+.5, 'corten', '#8a5230'); s.disc(x, 0, .02, 3.6, 'sand', '#c9ae82', 16)
    rn = s.rnd
    for _ in range(200): x, y = rn.uniform(-90, 90), rn.uniform(-80, 80); abs(y) > 2 and s.rock(x, y, H(x, y), rn.uniform(.05, .3), 'rock', '#d3c19c', .5, rn.random()*60, n=1)
    s.scatter('shrub', 60, -160, -120, 160, 120, H, lambda x, y: abs(y) > 6, .4, .9, '#c9bf97')
    s.path([(-400, -22, 0), (-120, -18, 0), (60, -20, 0), (400, -24, 0)], 5, 'sand', '#ecdfc0', .05); s.put('suv', 26, -20, 0, .1); s.walk((18, -16), (3, -3), (-4, 3), n=4, z=0); s.walk((-3, 5), (-30, 2), n=2)
    s.meta['birds'] = 3
