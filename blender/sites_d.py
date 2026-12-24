from sites import *
from sites_b import superell, mullions
from sites_c import mudhouse, MUD, westbay

@site
def faisal(s):
    """Sheikh Faisal Museum: a private collection in a desert fort. Sizes estimated from map and photographs."""
    s.tess = 4; s.ao = 9; s.flood = 11; s.meta.update(cam=dict(t=[0, -4, 5], d=104, az=.45, el=.19, min=28, max=240, sh=82), ground='#cfba90', relief=1, fog=.0009); rn = s.rnd
    A = '#dfc79c'; B = '#d2b688'; c = [(-42, -16), (42, -16), (42, 40), (-42, 40)]; H = 10
    for i in range(4):
        p, q = c[i], c[(i+1) % 4]; L = math.dist(p, q); n = int(L/7); o = [arch((k+.5)*L/n, 4.4, 1.3, 2.8, 'round') for k in range(n) if i or abs((k+.5)*L/n-L/2) > 9]; s.wall(p, q, 0, H, 1.2, 'stone', A, o, 'glass', '#4a3b28'); s.merlons(p, q, H, 'stone', A, 1.2, 1.4, .6, .9)
        s.lathe([(6, 0), (5.6, 4), (5.4, 14)], 28, 'stone', B, *p); s.ringmerlons(*p, 5.4, 14, 'stone', B, 18, w=1, h=1.4, t=.6, gap=.6); s.disc(*p, 13.2, 5.3, 'stone', B)
        for z in (5.5, 10): [s.box(p[0]+cos(a)*5.45, p[1]+sin(a)*5.45, z, .4, .5, 1.3, 'paint', '#2f2216', rot=a) for a in [k/8*TAU for k in range(8)]]
    s.box(0, 12, 0, 82, 54, 8.6, 'stone', B, top='#cdb995'); [s.box(-28+i*14, 14, 8.6, 9, 30, 1.8, 'metal', '#c9c4b6') for i in range(5)]
    s.wall((-9, -21), (9, -21), 0, 15, 6, 'stone', A, [arch(9, 0, 7, 10, 'point', 10)], 'wood', '#5a3a22'); s.merlons((-9, -21), (9, -21), 15, 'stone', A, 1.2, 1.5, .6, .8); [s.box(x, -19.5, 0, 5, 6, 18, 'stone', B) for x in (-11, 11)]; [s.merlons((x-2.5, -22.5), (x+2.5, -22.5), 18, 'stone', B, 1, 1.4, .5, .6) for x in (-11, 11)]; [s.box(x, -19.5, 18, 5, 6, .2, 'stone', B) for x in (-11, 11)]
    s.M = at(62, 14); s.box(0, 0, 0, 16, 16, 8, 'stone', A); s.dome(0, 0, 8, 5.4, 5, 'plaster', '#efe0c0', 22, finial='#d6a84a'); s.box(10.5, -6, 0, 3.6, 3.6, 22, 'stone', A, taper=.8); s.dome(10.5, -6, 22, 1.7, 2.6, 'plaster', '#efe0c0', 14, 'point', finial='#d6a84a'); s.M = Matrix()  # the leaning minaret stands beside the fort
    H2 = lambda x, y: 1.5*fbm(x*.012, y*.012, 4)*smooth(95, 220, math.hypot(x, y))-.03; ground(s, 1200, '#d3bd93', 'sand', 40, h=H2); s.box(0, -44, -.05, 120, 44, .1, 'paving', '#ddcfb2')
    s.put('dhow', -30, -40, .5, .25, 1.0); s.box(-30, -40, .02, 16, 2, .5, 'wood', '#6d4a2c'); 
    for i, cc in enumerate(('#7a1f24', '#e8dcc0', '#2f4a3a', '#1f2c44', '#b8862f', '#d8d4cc', '#5a1f2c')): s.put('car', 14+i*5.6, -38, 0, 1.2, 1, cc)
    for i in range(12): s.put('palm', -54+i*10, -62, 0, None, 1.3); i % 3 == 0 and s.lamp(-52+i*10, -56)
    s.scatter('tree', 14, -90, -20, -60, 60, 0, None, .9, 1.4); s.scatter('shrub', 60, -130, -120, 130, 120, H2, lambda x, y: abs(x) > 62 or y > 60 or y < -70, .5, 1.1, '#c9bf97'); s.put('camel', 40, -52, 0, .4); s.put('camel', 45, -50, 0, .8)
    s.walk((-6, -62), (0, -34), (0, -22), n=8, z=.08); s.walk((10, -34), (48, -34), n=5, z=.08); s.path([(0, -66), (0, -100), (60, -160), (300, -200)], 8, 'asphalt', '#66655f', .1); s.flag(-11, -19, 18, 7); s.flag(11, -19, 18, 7)
    for x in (-24, -14, 14, 24, 34): s.light(x, -18, .8, 6, GOLDL)

@site
def pearlm(s):
    """Open oyster with a pearl in a round fountain on the Corniche. Height estimated at 9 m from photographs."""
    s.tess = 2.4; s.ao = 4; s.flood = 12; s.meta.update(cam=dict(t=[0, 0, 4.2], d=30, az=-.5, el=.16, min=9, max=90, sh=26), water=dict(z=-2.6, calm=.25), ground='#d8c8a4', birds=8, fog=.0006)
    W = '#efe3cb'; E = '#6b5238'; n = 56; m = 12
    def shell(tilt, zoff, sx=1):
        """scalloped dish: t from the hinge, open side facing south"""
        M = Matrix.Translation((0, 1.5, zoff)) @ Matrix.Rotation(tilt, 4, 'X'); In = []; Out = []; ci = []
        for k in range(m+1):
            t = k/m; a = []; b = []
            for i in range(n):
                q = i/n*TAU; R = 6.2*(1+.10*cos(q*2)*0)*(1+.05*abs(sin(q*7))*t**3); x = cos(q)*R*t*sx; y = 4.9+sin(q)*R*t*.92*(1-.10*sin(q)); d = 1.9*(1-t*t); y0 = y
                a.append(tuple(M @ Vector((x, y0, -d+.16*sin(q*14)*t**4)))); b.append(tuple(M @ Vector((x*1.03, 4.9+(y0-4.9)*1.03, -d-.42+.2*sin(q*14)*t**3))))
            In.append(a); Out.append(b); ci.append(mix(W, '#fbf4e6', 1-t))
        s.loft(In[::-1], 'paint', W, colors=ci[::-1]); s.loft(Out, 'rock', E); s.loft([Out[-1], In[-1]], 'rock', '#4a3826')
        for i in range(28): q = i/28*TAU; p = M @ Vector((cos(q)*5.75*sx, 4.9+sin(q)*5.3*(1-.10*sin(q)), -.05)); s.rock(*p, .36, 'paint', '#4a3826' if i % 2 else '#c9ab78', .5, i, .2, 1)
    # lower valve lies open like a dish, the upper one stands behind it
    s.M = at(0, -4.4, 2.1); shell(.10, .4); s.M = at(0, -1.6, 2.1); shell(1.18, .4); s.M = Matrix()
    s.lathe([(1.55*sin(i/16*pi), 1.55-1.55*cos(i/16*pi)) for i in range(17)], 32, 'paint', '#fffaf0', 0, 1.6, 1.7); s.lathe([(1.2, 0), (.8, .5)], 16, 'paint', W, 0, 1.6, 1.4); s.light(0, 1.6, 3.3, 9, '#fff0cf')
    s.rock(0, 3.4, 1.2, 2.6, 'rock', '#7d6a4c', .8, 4, .4); [s.rock(cos(a)*5.6, 1+sin(a)*5.0, .5, 1.25, 'rock', '#8b7757', .8, i+9, .5) for i, a in enumerate([k/14*TAU for k in range(14)])]
    s.lathe([(10.4, 0), (10.4, 1.1), (9.6, 1.1), (9.6, .4)], 48, 'stone', '#e6d8bb'); s.disc(0, 0, .82, 9.7, 'glass', '#5fb3bb', 48); s.lathe([(12.6, 0), (12.6, .35), (10.4, .35)], 48, 'stone', '#dccdae')
    for i in range(20): a = i/20*TAU; s.fountain(cos(a)*8.7, sin(a)*8.7, .9, 1.5, .25, 16)
    s.prism([(-140, -60), (140, -60), (140, 22), (-140, 22)], -7, 0, 'stone', '#d8c8a4', tmat='paving', top='#e6dac0'); [s.poly([(sg*56+x, -10+y, .06) for x, y in ell(28, 34, 16)], 'grass', '#7fa052') for sg in (-1, 1)]; s.box(0, 21.4, 0, 280, .8, 1, 'stone', '#efe4cc')
    s.box(0, -76, -7, 1400, 34, 7, 'asphalt', '#5a5b5f'); s.drive((-400, -70), (400, -70), n=10, z=.05); s.drive((400, -82), (-400, -82), n=10, z=.05); s.box(0, -200, -7, 1400, 216, 6.95, 'paving', '#d3c4a2')
    for i in range(16): s.put('palm', -120+i*16, 17, 0, None, 1.35); i % 2 and s.lamp(-120+i*16, -34)
    for i in range(10): s.put('palm', -110+i*24, -50, 0, None, 1.35)
    s.scatter('tree', 12, -86, -20, -28, 4, 0, None, .8, 1.2); s.scatter('tree', 12, 28, -20, 86, 4, 0, None, .8, 1.2); [s.put('bench', cos(a)*15.5, sin(a)*15.5, 0, a+pi/2) for a in (.6, 2.5, 3.8, 5.6)]
    s.walk((-90, 12), (-16, 14), (16, 14), (90, 12), n=12, z=.05); s.walk(*[(cos(i/16*TAU)*14, sin(i/16*TAU)*14) for i in range(17)], n=7, z=.05); s.walk((-60, -42), (60, -42), n=7, z=.05)
    for b in (('dhow', -60, 60, .3, 24), ('dhow', 40, 110, 2.8, 40), ('dhow', 110, 50, .1, 0), ('dhow', -130, 90, .4, 0)): s.boat(*b)
    westbay(s, -60, 1250, 1.0, lite=True); s.box(-60, 1420, -7, 1500, 400, 6, 'stone', '#cfc0a0'); s.skyline(320, -330, 0, 700, 24, 14, 40, 'resid', cols=['#e2d5bd', '#d8c7a8', '#ece4d4'])

@site
def hia(s):
    """Hamad International. Layout after HOK's site plan: a wave-roofed hall, two side wings and a long concourse ending in a Y. Control tower 85 m, mosque minaret 36 m (pub).
    Roof curve and all lengths are judged from the plan and photographs."""
    s.tess = 26; s.ao = 16; s.aomin = .5; s.flood = 34; s.meta.update(cam=dict(t=[6, 30, 10], d=335, az=.66, el=.23, min=70, max=900, sh=270), water=dict(z=-4, deep='#0d4a59', shal='#2c8f92', far=1), ground='#c9bda2', bounce=2.6, fog=.00034, birds=5); rn = s.rnd
    ROOF, LIP, SOF, DK, CON = '#8b9198', '#d9dcdc', '#fff6e4', '#3a3b3f', '#cfc8ba'
    # ---- the wave: canopy over the drop-off, dip, second arch, dip, tail
    K = [(-82, 39.5), (-64, 37.6), (-44, 33), (-20, 24.6), (0, 17.6), (15, 14.8), (28, 16.4), (43, 23), (58, 27.2), (73, 24.6), (88, 17.4), (101, 13.4), (114, 13.8), (130, 17.6)]
    def wave(y):
        i = 1
        while i < len(K)-2 and y > K[i+1][0]: i += 1
        p = [K[max(0, i-1)], K[i], K[i+1], K[min(len(K)-1, i+2)]] if y >= K[1][0] else [K[0], K[0], K[1], K[2]]; t = max(0, min(1, (y-p[1][0])/(p[2][0]-p[1][0]))); a, b, c, d = (q[1] for q in p); return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
    ny = 46
    for x0, x1, dy, dz in ((-120, -42, 7, -2.2), (-39, 39, 0, 0), (42, 120, 7, -2.2)):
        Y = [-82+212*i/ny for i in range(ny+1)]; Z = lambda y: wave(y)+dz; top = [[(x0+(x1-x0)*j/5, y+dy, Z(y)) for j in range(6)] for y in Y]; low = [[(x, y, z-1.7-(.5 if abs(z) else 0)*0) for x, y, z in r] for r in top]
        s.loft(top, 'paint', ROOF, close=False); s.loft(low[::-1], 'screen', '#b5ab97', close=False)
        for k, sg in ((0, 1), (5, -1)): e = [[r[k], q[k]] for r, q in zip(top, low)]; s.loft(e if sg > 0 else e[::-1], 'metal', LIP, close=False)
        for r, q, sg in ((top[0], low[0], 1), (top[-1], low[-1], -1)): e = [[a, b] for a, b in zip(r, q)]; s.loft(e[::-1] if sg > 0 else e, 'metal', LIP, close=False)
        for j in range(1, 13): x = x0+(x1-x0)*j/13; s.mesh([(x+u, y+dy, Z(y)+.10) for y in Y for u in (-.14, .14)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(ny)], 'paint', '#737a83')
        s.tube([(x0+.4, y+dy, Z(y)+.5) for y in Y[6:]], .8, 'metal', DK, 4); s.tube([(x1-.4, y+dy, Z(y)+.5) for y in Y[6:]], .8, 'metal', DK, 4)
        for i in range(8, ny-2, 5):  # roof lights
            for x in (x0+22, x0+39, x0+56): y = Y[i]; h = [(x-3, y+dy, Z(y)+.12), (x+3, y+dy+2, Z(y+2)+.12), (x+3, y+dy+3.4, Z(y+3.4)+.12), (x-3, y+dy+1.4, Z(y+1.4)+.12)]; s.mesh(h, [(0, 1, 2, 3)], 'glass', '#23303a')
        # curved trusses under the canopy and through the hall
        for x in (x0+7, (x0+x1)/2, x1-7):
            A = [(x, y+dy, Z(y)-3.0) for y in Y[4:33:2]]; B = [(x, y+dy, Z(y)-5.6*(min(1, max(.25, (y+78)/26)))) for y in Y[4:33:2]]; s.tube(A, .42, 'metal', DK, 5); s.tube(B, .42, 'metal', DK, 5)
            for i in range(len(A)-1): s.tube([A[i], B[i+1]], .22, 'metal', DK, 4); s.tube([B[i], A[i]], .22, 'metal', DK, 4)
            for y in (-34, 16, 86): s.tube([(x-6, y+dy, 0), (x, y+dy, Z(y)-3)], .8, 'metal', '#6b6c70', 7, .55); s.tube([(x+6, y+dy, 0), (x, y+dy, Z(y)-3)], .8, 'metal', '#6b6c70', 7, .55)
        # glass front, leaning out, with its grid
        yb, yt = -42+dy, -47+dy; zt = Z(-47)-1.8; a, b = x0+3, x1-3; s.mesh([(a, yb, 8), (b, yb, 8), (b, yt, zt), (a, yt, zt)], [(0, 1, 2, 3)], 'glass', '#6b8a8f')
        for i in range(19): x = a+(b-a)*i/18; s.tube([(x, yb-.1, 8), (x, yt-.1, zt)], .16 if i % 6 else .34, 'metal', DK, 4)
        for j in range(1, 8): t = j/8; s.tube([(a, yb+(yt-yb)*t-.12, 8+(zt-8)*t), (b, yb+(yt-yb)*t-.12, 8+(zt-8)*t)], .13, 'metal', DK, 4)
        s.box((a+b)/2, yb-2.4, 8, 16, 5, 4.2, 'glass', '#3f5a5c'); [s.light(a+9+i*12, yt-9, Z(-56)-4, 9, '#fff0d0') for i in range(6)]
    # glazed ends that follow the wave
    for sg in (-1, 1):
        x = sg*116; G = [y for y in [-40+i*4 for i in range(37)]]; f = [[(x, y+7, .2), (x, y+7, wave(y)-4.0)] for y in G]; s.loft(f if sg < 0 else f[::-1], 'glass', '#6b8a8f', close=False)
        for i, y in enumerate(G): s.tube([(x+sg*.15, y+7, 0), (x+sg*.15, y+7, wave(y)-4)], .15 if i % 4 else .34, 'metal', DK, 4)
        for z in range(4, 34, 4):
            run = []
            for y in G+[999]:
                if y < 999 and wave(y)-4 > z: run.append((x+sg*.15, y+7, z))
                elif run: len(run) > 1 and s.tube([run[0], run[-1]], .13, 'metal', DK, 4); run = []
        for y0, y1 in ((2, 30), (30, 2), (88, 112)): s.tube([(x+sg*1.2, y0+7, 0), (x+sg*1.2, y1+7, wave(y1)-2.5)], 1.0, 'metal', '#6b6c70', 7)
    s.box(0, 46, 0, 226, 150, 8, 'concrete', CON); s.box(0, 20, 8, 224, 92, .3, 'paving', '#e4ddcd')
    # ---- concourses: glass sides under a low vault, with fingers to the aircraft
    def concourse(x, y, rot, L, w=38, h=15):
        s.M = at(x, y, 0, rot); n = int(L/9); s.box(L/2, 0, 0, L, w-3, 5, 'concrete', '#b9b4a8')
        v = [(cos(i/12*pi), sin(i/12*pi)) for i in range(13)]; r = [[(u, -c*(w/2+2.6), h-3+e*7.2) for c, e in v] for u in (0, L)]; s.loft(r[::-1], 'paint', ROOF, close=False); s.loft([[(a, b, c-.9) for a, b, c in q] for q in r], 'paint', SOF, close=False)
        for sg in (-1, 1):
            s.mesh([(0, sg*(w/2-1), 5), (L, sg*(w/2-1), 5), (L, sg*(w/2+.4), h-1.4), (0, sg*(w/2+.4), h-1.4)], [(0, 1, 2, 3)[::(1 if sg < 0 else -1)]], 'glass', '#5d7d86'); s.box(L/2, sg*(w/2+2.4), h-3.5, L, .5, 1.2, 'metal', LIP)
            for i in range(n+1): s.tube([(L*i/n, sg*(w/2-.9), 5), (L*i/n, sg*(w/2+.5), h-1.4)], .2, 'metal', '#4a4c50', 4)
            for z in (8, 11): s.box(L/2, sg*(w/2-.1), z, L, .3, .22, 'metal', '#4a4c50')
        for u, sg in ((0, -1), (L, 1)): s.poly([(u, -c*(w/2+2), h-3+e*6.6) for c, e in v][::sg]+[(u, w/2*sg, 5), (u, -w/2*sg, 5)], 'glass', '#5d7d86')
        for i in range(int(L/36)): s.tube([(18+i*36, -c*(w/2+2.7), h-2.9+e*7.3) for c, e in v], .28, 'metal', LIP, 4); s.box(18+i*36, 0, h+3.9, 14, 4, .8, 'glass', '#23303a')
        s.M = Matrix()
    concourse(0, 128, pi/2, 470); concourse(0, 590, pi/2-.72, 150, 34); concourse(0, 590, pi/2+.72, 150, 34); concourse(112, 134, 0, 330); concourse(-112, 134, pi, 330); s.lathe([(27, 0), (27, 14), (24, 19), (0, 22)], 32, 'paint', ROOF, 0, 592)
    # ---- a stand: aircraft, finger, marks and the vehicles that crowd round it
    def stand(x, y, rot, jet=True, gap=14):
        s.M = at(x, y, 0, rot); s.path([(34, 0), (-78, 0)], .55, 'paint', '#d9a520', .07); s.path([(37, 4), (37, -4)], .5, 'paint', '#d9a520', .07)
        for sg in (-1, 1): s.path([(40, sg*35.5), (-40, sg*35.5)], .3, 'paint', '#c43b2e', .07)
        a, b = Vector((33+gap+1, 17, 0)), Vector((21.2, 4.6, 0)); m = (a+b)/2; an = math.atan2(b.y-a.y, b.x-a.x); L = (b-a).length; s.lathe([(2.6, 0), (2.6, 8.4), (0, 9)], 14, 'metal', '#b4b8ba', a.x, a.y); s.box(m.x, m.y, 4.7, L, 2.9, 3.0, 'metal', '#c9cdce', rot=an, top='#a9adb0'); s.box(m.x, m.y, 5.6, L*.86, 3.0, 1.1, 'glass', '#33424a', rot=an); s.box(b.x-.2, b.y-.4, 4.4, 3.4, 3.4, 3.5, 'metal', '#8d9296', rot=an); q = b.lerp(a, .26); s.box(q.x, q.y, 1.1, 1.0, 3.4, 3.7, 'metal', '#8d9296', rot=an); [s.box(q.x+u, q.y+v, 0, 1.1, .5, 1.1, 'paint', '#1c1c1e') for u, v in ((-.9, -1.4), (.9, 1.4))]
        if jet:
            s.put('jet', 0, 0, .06, 0)
            # tug at the nose, belt loader and dollies aft, catering truck forward, cones at the tips
            s.box(38.6, 0, .35, 5, 2.5, 1.0, 'paint', '#e8e4da'); s.box(37.6, 0, 1.35, 1.6, 2.2, .9, 'glass', '#2a3338'); s.box(34.6, 0, .5, 4.4, .2, .2, 'metal', '#d9a520')
            s.box(-13, -7.6, .5, 7, 2, .7, 'paint', '#e3ddcf'); s.M = at(x, y, 0, rot) @ at(-13, -7.0, 1.0, .0) @ Matrix.Rotation(-.0, 4, 'X'); s.mesh([(-3.6, -1, .3), (3.6, -1, 2.4), (3.6, 1, 2.4), (-3.6, 1, .3)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'paint', '#3b3e44'); s.M = at(x, y, 0, rot)
            for i in range(4): c = '#b9bfc4' if i % 2 else '#8a1538'; s.box(4-i*4.3, -12.5, .45, 3.6, 2.2, .25, 'paint', '#4a4d52'); s.box(4-i*4.3, -12.5, .7, 3.2, 2.0, 1.7, 'metal', c)
            s.box(9.8, -12.4, .35, 3.4, 1.9, 1.5, 'paint', '#d9a520'); s.box(23, -8.4, .7, 7.4, 2.5, .6, 'paint', '#4a4d52'); s.box(22, -8.4, 1.4, 5.2, 2.5, 3.0, 'paint', '#f0eee8'); s.box(25.9, -8.4, .9, 1.9, 2.4, 1.9, 'paint', '#f0eee8'); s.box(26.7, -8.4, 1.8, .5, 2.2, .8, 'glass', '#2a3338')
            for u, v in ((-9, 32), (-9, -32), (20, 10.6), (20, -13)): s.lathe([(.36, 0), (.36, .06), (.2, .08), (.05, .75)], 7, 'paint', '#e5642a', u, v)
            s.put('guest', 30, 5, .05, 1, 1, '#d8e04a'); s.put('guest', -8, -10, .05, 2, 1, '#d8e04a')
        s.M = Matrix()
    for i in range(5): stand(19+14+33, 238+i*74, pi, i != 3); stand(-(19+14+33), 238+i*74, 0, i != 1)
    for x in (196, 270, 344, 418): stand(x, 134+19+14+33, -pi/2, x != 344); stand(-x, 134+19+14+33, -pi/2, x != 270)
    for x in (270, 344, 418): stand(x, 134-19-14-33, pi/2, x != 418); stand(-x, 134-19-14-33, pi/2)
    # ---- ground: concrete apron, taxiways, two runways, then the sea on every side
    s.prism([(-1500, -520), (1250, -520), (1350, -350), (1350, 2100), (-1500, 2100)], -9, -.12, 'stone', '#c8b998', tmat='sand', top='#c4b592'); s.box(0, 410, -.1, 960, 700, .14, 'concrete', '#a39e92')
    for x in (-520, 520): s.box(x, 500, -.1, 44, 1700, .16, 'asphalt', '#6a6b6e'); s.path([(x, -340), (x, 1340)], .7, 'paint', '#d9a520', .09)
    for y in (200, 780): s.box(0, y+0 if y > 700 else y, -.1, 0.01, .01, .01, 'paint', '#ffffff') if y < 700 else s.box(0, y, -.1, 1700, 44, .16, 'asphalt', '#6a6b6e'); y > 700 and s.path([(-840, y), (840, y)], .7, 'paint', '#d9a520', .09)
    for sg in (-1, 1):
        x = sg*850; s.box(x, 600, -.1, 60, 2500, .17, 'asphalt', '#4b4c50'); [s.box(x, -560+i*60, .08, .9, 30, .03, 'paint', '#efeee8') for i in range(39)]; [s.box(x+u, 600, .08, .9, 2460, .02, 'paint', '#efeee8') for u in (-27, 27)]
        for u in range(-24, 25, 6): s.box(x+u, -590, .08, 1.8, 34, .03, 'paint', '#efeee8')
        for y in (-300, 300, 900): s.box(sg*690, y, -.1, 330, 34, .15, 'asphalt', '#6a6b6e')
        s.drive((x, -560, .1), (x, 1750, .1), n=1, kind='jet', v=42); s.box(sg*690, 60, -.05, 180, 300, .08, 'grass', '#9a9a62') if False else None
    s.drive((520, 1300, .08), (520, -300, .08), n=2, kind='jet', v=11); s.drive((-120, 760, .08), (120, 760, .08), (500, 780, .08), n=1, kind='jet', v=7)
    for x in (-430, -230, 230, 430): [s.tube([(x, y, 0), (x, y, 30)], .5, 'metal', '#c9cdd0', 7, .25) or s.box(x, y, 29.5, 5, 5, 1.2, 'metal', '#e6e4dc') or s.light(x, y, 29, 22, '#fff2d2') for y in (300, 480, 660)]
    s.drive((-420, 262, .08), (-120, 262, .08), (-120, 600, .08), n=3, kind='suv', v=8); s.drive((130, 620, .08), (130, 262, .08), (430, 262, .08), n=3, kind='car', v=8)
    # control tower
    s.lathe([(10, 0), (7, 9), (4.6, 30), (4.4, 58), (7.4, 66), (10.6, 70)], 28, 'concrete', '#e6e1d4', 250, 330); s.lathe([(10.6, 70), (12.4, 76.5), (11.6, 77)], 28, 'glass', '#35505a', 250, 330); s.lathe([(12.9, 76.8), (13.1, 77.8), (6, 79.6), (3, 80), (3, 82), (0, 82.4)], 28, 'metal', LIP, 250, 330); s.tube([(250, 330, 82), (250, 330, 85)], .3, 'metal', LIP, 5); s.box(250, 330, 0, 40, 30, 7, 'concrete', CON); [s.box(250+cos(a)*4.6, 330+sin(a)*4.6, 10, .5, .5, 48, 'metal', '#8d9296', rot=a) for a in (0, 1.57, 3.14, 4.71)]
    # ---- the arrivals side: drop-off viaduct, lower road, second canopy, gardens
    V = [(-420, -250, .3), (-330, -170, 3.2), (-250, -98, 6.6), (-170, -72, 7.8), (-90, -66, 8), (90, -66, 8), (170, -72, 7.8), (250, -98, 6.6), (330, -170, 3.2), (420, -250, .3)]
    P = []
    for a, b, c, d in zip([V[0]]+V[:-2], V, V[1:], V[2:]+[V[-1]]):
        for i in range(6): t = i/6; P.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in range(3)))
    P.append(V[-1]); nrm = []
    for i in range(len(P)): d = Vector(P[min(i+1, len(P)-1)])-Vector(P[max(i-1, 0)]); d.z = 0; d.normalize(); nrm.append(Vector((-d.y, d.x, 0)))
    off = lambda k, z: [tuple(Vector(p)+n*k+Vector((0, 0, z))) for p, n in zip(P, nrm)]
    s.path(P, 25, 'asphalt', '#55565a', .02); s.loft([[a, b] for a, b in zip(off(12.6, -1.5), off(-12.6, -1.5))][::1], 'concrete', '#a9a498', close=False)
    for sg in (-1, 1): e = [[a, b] for a, b in zip(off(sg*12.6, -1.6), off(sg*12.6, .9))]; s.loft(e if sg < 0 else e[::-1], 'concrete', LIP, close=False); e = [[a, b] for a, b in zip(off(sg*12.2, .9), off(sg*12.2, 0))]; s.loft(e if sg < 0 else e[::-1], 'concrete', LIP, close=False)
    for k in (-4, 0, 4): [s.path([tuple(Vector(P[i])+nrm[i]*k), tuple(Vector(P[i]).lerp(Vector(P[i+1]), .5)+nrm[i]*k)], .22, 'paint', '#efeee8', .06) for i in range(len(P)-1)]
    for i in range(6, len(P)-6, 3): q = Vector(P[i]); [s.tube([tuple(Vector((q.x, q.y, 0))+nrm[i]*u*4), tuple(Vector((q.x, q.y, q.z-1.4))+nrm[i]*u*8)], 1.0, 'concrete', '#c9c2b2', 8) for u in (-1, 1)]
    s.drive(*[tuple(Vector(p)+n*-6) for p, n in zip(P, nrm)], n=6, z=.05, v=9); s.drive(*[tuple(Vector(p)+n*2) for p, n in zip(P, nrm)][::-1], n=5, z=.05, v=9); s.box(0, -50, 7.6, 236, 9, .5, 'paving', '#ddd5c4'); s.walk((-105, -50), (105, -50), n=22, z=8.1)
    for i in range(6): s.drive((-88+i*34, -55, 8.05), (-87.5+i*34, -55, 8.05), n=1, v=0, kind='suv' if i % 2 else 'car')
    s.box(0, -104, -.05, 900, 17, .12, 'asphalt', '#55565a'); s.drive((-440, -108, .1), (440, -108, .1), n=5); s.drive((440, -100, .1), (-440, -100, .1), n=5); [s.box(-440+i*22, -104, .08, 8, .25, .03, 'paint', '#efeee8') for i in range(41)]
    # Falcon by Tom Claassen, on its round perch at the edge of the drop-off road, facing the hall
    import movers
    s.tube([(58, -82, 7.6), (66, -82, 7.6)], 1.7, 'metal', '#c9cdd0', 20, cap=True); [s.box(62+u, -82, 0, 1.4, 1.8, 6.4, 'concrete', '#c9c2b2') for u in (-2.6, 2.6)]
    s.M = at(62, -82, 9.05, pi/2); movers.falcon(s); s.M = Matrix(); [s.light(62+u, -78, 9, 7, '#ffd58a') for u in (-3, 3)]
    # station opposite: low white roof, and a slatted steel canopy on arched trusses
    A = lambda t: (-212+88*t, 9+22*sin(t*1.62)**.9 if t > 0 else 9); s.box(0, -190, 0, 124, 30, 7, 'glass', '#5d7d86'); s.loft([[(x, -208+36*q, 7.2+2.8*sin(q*pi)+1.2*sin(x*.05)) for q in (k/8 for k in range(9))] for x in range(-66, 67, 6)][::-1], 'paint', '#ece6d8', close=False)
    for x in (-54, -18, 18, 54):
        U = [(x, *A(i/16)) for i in range(17)]; W = [(p[0], p[1], p[2]-2.6*min(1, i/3)) for i, p in enumerate(U)]; s.tube(U, .34, 'metal', '#5b6066', 5); s.tube(W, .34, 'metal', '#5b6066', 5); [s.tube([W[i], U[i+1]], .16, 'metal', '#5b6066', 4) for i in range(2, 16)]; [s.tube([(x, y, 0), (x, y, z)], .95, 'concrete', '#8d9296', 10) for y, z in (A(.52), A(.80))]; s.tube([(x, A(0)[0]-3, 2), (x, *A(.14))], 1.1, 'concrete', '#c9c6bd', 6)
    for i in range(44):
        y, z = A(.30+.70*i/43); s.mesh([(-64, y-.42, z+.5), (64, y-.42, z+.5), (64, y+.42, z+.95), (-64, y+.42, z+.95)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'metal', '#4b5056')
    s.box(0, -82, -.07, 470, 26, .12, 'paving', '#b4ac9c'); s.box(0, -150, -.05, 760, 66, .12, 'paving', '#c2b9a6')
    for sg in (-1, 1):
        for i in range(7):
            x = sg*(82+i*38); s.prism([(x+a, -150+b+6*sin(i)) for a, b in ell(16, 15, 11, .3*i)], 0, .55, 'concrete', '#c9c2b2', tmat='grass', top='#6f9048'); s.scatter('shrub', 7, x-11, -158, x+11, -142, .5, None, .9, 1.8); s.put('palm', x-7, -146, .5, None, 1.55); s.put('palm', x+8, -155, .5, None, 1.7); s.put('tree', x+1, -150, .5, None, 1.1)
            s.box(x+19, -128, 0, .35, .35, 3.6, 'metal', '#8d9296'); s.box(x+19, -128, 3.0, .42, .42, 1.7, 'bulb', '#fff3da'); s.light(x+19, -128, 3.9, 4.5, '#fff0cf')
        dry = lambda x, y: ((x-150)/112)**2+((y+330)/72)**2 > 1.25  # keep the planting out of the lagoon
        s.poly([(sg*350+a, -330+b, .02) for a, b in ell(36, 150, 80, 0, 2.6)], 'grass', '#7a9a50'); s.scatter('palm', 20, sg*350-125, -392, sg*350+125, -272, 0, dry, 1.5, 2); s.scatter('tree', 26, sg*350-130, -395, sg*350+130, -268, 0, dry, 1.2, 2)
        # shaded car parks and planted strips beside the hall, a service road behind them
        s.box(sg*236, 4, -.06, 200, 84, .14, 'asphalt', '#5d5e61')
        for r in range(4):
            y = -28+r*21; [s.box(sg*236-90+i*7.5, y, .08, .2, 10, .02, 'paint', '#e6e4dc') for i in range(25)]; s.path([(sg*236-94, y+7.6), (sg*236+94, y+7.6)], .25, 'paint', '#e6e4dc', .10)
            for i in range(6): x = sg*236-78+i*31; s.mesh([(x-12, y-5, 4.2), (x+12, y-5, 4.2), (x+12, y+5, 4.2), (x-12, y+5, 4.2), (x, y, 6.6)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'fabric', '#cfc6b2'); s.tube([(x, y, 0), (x, y, 6.5)], .16, 'metal', '#d9dcdc', 5)
            for i in range(9): rn.random() < .5 and s.put('car' if i % 3 else 'suv', sg*236-86+i*20+rn.choice((0, 7.5)), y+rn.uniform(-.4, .4), .1, pi/2*rn.choice((-1, 1)))
        s.box(sg*236, -52, -.06, 220, 16, .12, 'grass', '#7a9a50'); [s.put('palm', sg*236-100+i*20, -52, 0, None, 1.4) for i in range(11)]; s.box(sg*236, 56, -.06, 220, 12, .12, 'grass', '#7a9a50'); [s.put('tree', sg*236-96+i*24, 56, 0, None, 1.3) for i in range(9)]
    s.walk((-230, -133), (230, -133), n=14, z=.1); s.walk((-60, -125), (40, -136), (120, -128), n=8, z=.1)
    # public mosque on its lagoon
    s.poly([(150+a, -330+b, .06) for a, b in ell(48, 104, 62, .2)], 'glass', '#3f8f96'); s.path([(150+a, -330+b) for a, b in ell(48, 106, 64, .2)], 3, 'stone', '#e6dbc2', .08, close=True); s.prism([(150+a, -330+b) for a, b in ell(40, 40)], 0, 1.4, 'stone', '#e6dfd0', tmat='paving'); s.lathe([(27, 1.4), (27, 6.4)], 48, 'glass', '#7d9a96', 150, -330); [s.box(150+cos(a)*27.2, -330+sin(a)*27.2, 1.4, .5, .5, 5.2, 'metal', '#b08a55', rot=a) for a in (i/36*TAU for i in range(36))]
    s.lathe([(29.5, 6.2), (29.5, 7.4), (28, 7.6)], 48, 'metal', LIP, 150, -330); s.dome(150, -330, 7.2, 28, 14.5, 'glass', '#4d6f7c', 48, m=9); D = lambda a, t: (150+cos(a)*28.15*cos(t), -330+sin(a)*28.15*cos(t), 7.2+14.7*sin(t))
    for i in range(24): [s.tube([D(i/24*TAU+sg*u*.09, u*.155) for u in range(11)], .26, 'metal', '#e4e6e4', 4) for sg in (-1, 1)]
    s.lathe([(1.9, 0), (1.5, 12), (1.15, 30), (.5, 34), (0, 36)], 16, 'concrete', '#f3efe6', 196, -306); s.path([(110, -300), (60, -235), (20, -210)], 6, 'paving', '#e0d7c4', .1); s.walk((30, -215), (62, -238), (108, -298), n=6, z=.15)
    s.skyline(-2500, 1500, 1.15, 2300, 56, 90, 250, depth=300)

@site
def purple(s):
    """Al Khor (Purple) Island: mangrove channels round a low limestone island. Natural site; layout estimated from the map."""
    s.tess = 99; s.ao = 8; s.aomin = .5; s.flood = 1; s.meta.update(cam=dict(t=[0, 5, 1], d=46, az=1.62, el=.25, min=14, max=190, sh=62), water=dict(z=-.35, deep='#3c5a34', shal='#7fa56a', calm=.14), ground='#cbb68c', birds=18, fog=.001); rn = s.rnd
    ch = lambda x, y: abs(y-14*sin(x*.045)-4)-(6.5+2.2*sin(x*.08+1)); isl = lambda x, y: 6.4*smooth(46, 14, math.hypot((x-44)*.8, y-56))+3*max(0, fbm(x*.05, y*.05))*smooth(50, 20, math.hypot(x-44, y-56))
    H = lambda x, y: -1.5+1.35*smooth(0, 5, ch(x, y))+.22*fbm(x*.09, y*.09)+isl(x, y)+.5*smooth(120, 200, math.hypot(x, y))
    s.terrain(H, 700, 78, 'sand', lambda x, y, z: mix('#8d7f5c', '#dcc598', smooth(-.3, .8, z)), 1.9, matfn=lambda x, y: 'rock' if H(x, y) > 1.2 else 'sand')
    for _ in range(40): x, y = 44+rn.gauss(0, 20), 56+rn.gauss(0, 18); s.rock(x, y, H(x, y), rn.uniform(.3, 1.3), 'rock', '#cdb68c', .6, rn.random()*60)
    k = 0
    while k < 190:
        x, y = rn.uniform(-90, 90), rn.uniform(-60, 70)
        if -.9 < ch(x, y) < 17 and isl(x, y) < .8: s.put('mangrove', x, y, max(-.45, H(x, y)-.05), None, rn.uniform(.75, 1.5)); k += 1
    k = 0
    while k < 260:  # breathing roots
        x, y = rn.uniform(-40, 40), rn.uniform(-26, 34)
        if -.6 < ch(x, y) < 2.4: s.tube([(x, y, -.7), (x, y, rn.uniform(-.1, .22))], .028, 'wood', '#6d5a42', 3, .008); k += 1
    f = [(x, 14*sin(x*.045)+4) for x in range(-44, 45, 8)]
    for i, (x, y, c) in enumerate(((-14, -4, '#d9512c'), (-6, 1.5, '#e0a423'), (6, 8, '#2f7fae'), (20, 15, '#d9512c'))):
        s.M = at(x, y, -.3, .45); s.loft([[(u, -w, .26), (u, 0, -.08), (u, w, .26), (u, 0, .32)] for u, w in ((-2.1, .02), (-1.3, .26), (0, .36), (1.3, .26), (2.1, .02))][::-1], 'paint', c); s.put('guest', -.1, 0, -.52, -pi/2, .9, '#e9e2d0'); s.tube([(.2, -1.1, .7), (.35, 1.1, 1.0)], .025, 'metal', '#333333', 4); s.M = Matrix()
    for i in range(16): x = rn.uniform(-34, 30); y = 14*sin(x*.045)+4+rn.choice((-1, 1))*rn.uniform(5.2, 6.8); s.put('flamingo', x, y, -.55, None, rn.uniform(.9, 1.15))
    s.path([(-70, -34), (-40, -30), (-22, -22), (-14, -12)], 2.2, 'wood', '#a98a60', .5); [s.tube([(x, y, -1.4), (x, y, .5)], .09, 'wood', '#7b6244', 5) for x, y in ((-60, -33), (-50, -31), (-40, -30), (-30, -26), (-22, -22), (-17, -16))]; s.walk((-68, -34, .55), (-40, -30, .55), (-23, -22.5, .55), (-15, -13, .55), n=4)

@site
def fuwairit(s):
    """White beach below a low limestone ridge where hawksbill turtles nest. Natural site; layout estimated."""
    s.tess = 99; s.ao = 8; s.aomin = .45; s.flood = 1; s.meta.update(cam=dict(t=[0, 0, 1.6], d=44, az=-.9, el=.17, min=10, max=150, sh=46), water=dict(z=-.25, deep='#0f5f78', shal='#56c1ba', calm=.42), ground='#e6d7b3', birds=16, fog=.0008); rn = s.rnd
    ed = lambda y: 10+7*sin(y*.05)+3*sin(y*.13); rk = lambda x, y: smooth(9, 26, y+4*fbm(x*.08, y*.08))*smooth(26, 8, x-ed(y)+6*fbm(x*.1, y*.1, 4))
    def H(x, y): d = ed(y)-x; z = -3.2+3.3*smooth(-34, 2, d)+1.4*smooth(6, 34, d)+.08*fbm(x*.3, y*.3); r = rk(x, y); return z+r*(3.4+1.5*fbm(x*.16, y*.16, 2)+.8*abs(fbm(x*.5, y*.5)))
    s.terrain(H, 700, 104, 'sand', lambda x, y, z: mix('#a48c66', '#7d6c52', .5+.5*fbm(x*.4, y*.4)) if rk(x, y) > .25 else mix('#c9b285', '#f2e6c8', smooth(-.35, .35, z)), 2.0, matfn=lambda x, y: 'rock' if rk(x, y) > .25 else 'sand')
    for i in range(70): y = rn.uniform(8, 60); x = ed(y)+rn.gauss(1, 5); s.rock(x, y, H(x, y), rn.uniform(.3, 1.5), 'rock', mix('#9a845f', '#6f604a', rn.random()), .62, rn.random()*80, .5)
    # nests behind rope, tracks to the water
    for x, y in ((-8, -6), (-11, 2), (-6, -14)):
        s.lathe([(1.3, .0), (1, .22), (.5, .1), (0, .04)], 16, 'sand', '#e3d2aa', x, y, H(x, y)); q = [(x+cos(i/6*TAU)*2.2, y+sin(i/6*TAU)*2.2) for i in range(6)]
        for i in range(6): a, b = q[i], q[(i+1) % 6]; s.tube([(*a, H(*a)), (*a, H(*a)+1)], .04, 'wood', '#8a6a44', 4); s.tube([(*a, H(*a)+.85), ((a[0]+b[0])/2, (a[1]+b[1])/2, H(*a)+.7), (*b, H(*b)+.85)], .02, 'fabric', '#d9512c', 3)
    for i, (x, y, r) in enumerate(((2, -5, .1), (6, 1, -.2), (-2, -12, .3), (8.5, -9, .2))):
        s.put('turtle', x, y, H(x, y), r, 1.0)
        for k in range(12): u = x-.7-k*.55; [s.box(u, y+sg*.42-(k*.55)*r, H(u, y+sg*.42)-.02, .2, .3, .05, 'sand', '#cbb487') for sg in (-1, 1)]
    s.scatter('shrub', 60, -70, -60, -16, 60, H, None, .5, 1.3); s.scatter('palm', 5, -64, 6, -44, 40, H, None, .8, 1.1); s.walk((-14, -40, H(-14, -40)), (-13, -20, H(-13, -20)), (-15, 6, H(-15, 6)), n=3)
    for b in (('dhow', 90, 30, .9, 24), ('dhow', 150, -40, 2.4, 30)): s.boat(*b)

@site
def jassasiya(s):
    """Rock carvings: boats with oars, rosettes and rows of cup marks, shown at life size on a limestone outcrop (carvings about 0.3 to 1.5 m; estimated)."""
    s.tess = 99; s.ao = 1.2; s.aomin = .2; s.flood = 1; s.meta.update(cam=dict(t=[0, 0, .9], d=8.4, az=.5, el=.5, min=2.6, max=40, sh=9, hi=1.45), ground='#c9b48a', relief=1, fog=.0016, near=.08); rn = s.rnd
    G = []  # strokes: (x0, y0, x1, y1, width, depth)
    def boat(cx, cy, L, rot):
        c, d = cos(rot), sin(rot); T = lambda u, v: (cx+u*c-v*d, cy+u*d+v*c); n = 14
        for sg in (-1, 1):
            P = [T(L*(i/n-.5), sg*L*.13*sin(i/n*pi)**.7) for i in range(n+1)]; G.extend((*a, *b, .055, .075) for a, b in zip(P, P[1:]))
        for i in range(8): u = L*(-.33+i*.094); [G.append((*T(u, sg*L*.13), *T(u-.07*L, sg*L*.33), .042, .06)) for sg in (-1, 1)]
        G.append((*T(-L*.4, 0), *T(L*.42, 0), .045, .055)); a = T(L*.5, 0); b = T(L*.72, .06*L); G.append((*a, *b, .035, .045)); G.append((*b, *b, .08, .07))
    def cups(cx, cy, n, rot, m=2, st=.17): [G.append((*(q := (cx+cos(rot)*i*st-sin(rot)*j*st, cy+sin(rot)*i*st+cos(rot)*j*st)), *q, .06, .085)) for i in range(n) for j in range(m)]
    def rosette(cx, cy, r, n=8): G.append((cx, cy, cx, cy, r*.34, .08)); [G.append((*(q := (cx+cos(i/n*TAU)*r, cy+sin(i/n*TAU)*r)), *q, r*.30, .08)) for i in range(n)]
    boat(-.5, .2, 1.9, .25); boat(1.9, 1.4, 1.4, -.5); boat(-2.4, -1.5, 1.5, .9); boat(1.2, -1.9, 1.2, .1); cups(.6, -.6, 9, .15); cups(-2.6, 1.4, 7, -.3); cups(2.2, -.2, 7, .9); rosette(-1.6, 1.0+.4, .22); rosette(1.0, .7+.2, .20); rosette(-.6, -1.5, .24, 9); rosette(2.9, .5, .18)
    hill = lambda x, y: 1.0*smooth(6.4, 2.2, math.hypot(x*.82, y)+.9*fbm(x*.45, y*.45, 7))+.10*fbm(x*.9, y*.9)+.012*fbm(x*4, y*4, 2)+.03*abs(fbm(x*1.2, y*2.4, 5))
    def H(x, y):
        z = hill(x, y)
        if abs(x) < 4 and abs(y) < 3.4:
            for a, b, c, d, w, dp in G:
                ex, ey = c-a, d-b; l = ex*ex+ey*ey; t = min(1, max(0, ((x-a)*ex+(y-b)*ey)/l)) if l else 0; q = math.hypot(x-a-ex*t, y-b-ey*t)
                if q < w*1.5: z = min(z, hill(x, y)-dp*(1-smooth(w*.55, w*1.5, q)))
        return z
    n = 200; V = []; R = 3.35; g = [R*q + 4.4*q**7 for q in [2*i/n-1 for i in range(n+1)]]; C = []
    for y in g:
        for x in g: z = H(x, y)-.05-.16*smooth(6.9, 7.75, max(abs(x), abs(y))); V.append((x, y*.86, z)); dd = hill(x, y)-z; C.append(mix(mix(mix('#b89a6c', '#8f7f66', .5+.7*fbm(x*1.3, y*1.3, 3)), '#5f4e3a', min(1, dd*13)), '#dcc79b', smooth(4.6, 7, math.hypot(x, y))))
    H_ = lambda x, y: H(x, y/.86)
    s.mesh(V, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], 'plaster', C)
    s.terrain(lambda x, y: H_(x, y)-(.02 if max(abs(x)/7.75, abs(y)/6.66) > .93 else .45)+.8*max(0, fbm(x*.06, y*.06, 5))*smooth(8, 22, math.hypot(x, y)), 260, 110, 'sand', lambda x, y, z: mix('#dcc79b', '#b39a6e', smooth(.1, .7, z)), 2.3, matfn=lambda x, y: 'plaster' if H_(x, y) > .16 and math.hypot(x, y) < 9 else 'rock' if H_(x, y) > .16 or (fbm(x*.06, y*.06, 5) > .25 and math.hypot(x, y) > 14) else 'sand')
    for _ in range(140): a = rn.random()*TAU; r = rn.uniform(5.4, 16); x, y = cos(a)*r, sin(a)*r; s.rock(x, y, H_(x, y), rn.uniform(.03, .28), 'rock', mix('#cbb28a', '#94825f', rn.random()), .6, rn.random()*70, .4, 1)
    s.scatter('shrub', 40, -34, -34, 34, 34, H_, lambda x, y: math.hypot(x, y) > 8, .4, .9, '#c9bf90'); s.put('man', 4.9, 1.8, H_(4.9, 1.8), 1.2); s.put('guest', 5.6, .6, H_(5.6, .6), 1.6, 1, '#4f7fa8'); s.put('suv', 20, 16, H_(20, 16), .5)
    for x, y in ((-5.4, -4), (5.6, -4), (0, -5.2), (-5.4, 4), (5.4, 4.6)): s.tube([(x, y, H_(x, y)), (x, y, H_(x, y)+.8)], .03, 'metal', '#8a6a44', 5)

@site
def camels(s):
    """Al Shahaniya track: racing camels with small robot jockeys, trainers' cars alongside. Straight shown at about 400 m; rail heights estimated."""
    s.tess = 14; s.ao = 5; s.flood = 1; s.meta.update(cam=dict(t=[0, 1, 1.8], d=26, az=1.2, el=.12, min=8, max=130, sh=36), ground='#cdb68c', fog=.0011); rn = s.rnd
    ground(s, 1000, '#d3bd94', 'sand', 30); s.box(0, 0, -.12, 700, 13, .18, 'sand', '#e2cfa8'); s.box(0, 13.6, -.1, 700, 8, .15, 'asphalt', '#77736a')
    for y, c in ((-6.8, '#f4f2ec'), (6.8, '#f4f2ec'), (18.4, '#7a3a34')):
        for z in (1.25, .75): s.tube([(-300, y, z), (300, y, z)], .06, 'metal', c, 5)
        for i in range(-60, 61): s.tube([(i*5, y, 0), (i*5, y, 1.3)], .055, 'metal', c, 4)
    for k in range(7): y = -5+k*1.7; x = -190-k*3.1; s.drive((x, y, .06), (190-k*2, y, .06), n=5, kind='rider', v=9.4+.35*sin(k*2.2))
    s.drive((-200, 12, .08), (200, 12, .08), n=6, kind='suv', v=9.6); s.drive((-210, 15, .08), (190, 15, .08), n=5, kind='suv', v=9.6)
    s.M = at(-10, -28); n = 9
    for i in range(n): s.box(0, 5-i*.95, 0, 62, .95, .6+i*.55, 'concrete', '#ddd3bf')
    s.box(0, -4.6, 0, 64, .6, 9, 'plaster', '#e6d6b4'); s.mesh([(-33, 7, 9.2), (33, 7, 9.2), (33, -5.6, 10.8), (-33, -5.6, 10.8), (-33, 7, 8.9), (33, 7, 8.9), (33, -5.6, 10.5), (-33, -5.6, 10.5)], [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), (4, 5, 1, 0), (0, 1, 2, 3)], 'fabric', '#f4ecdc'); [s.tube([(x, 6, 0), (x, 6, 9)], .16, 'metal', '#eeeeea', 6) for x in range(-30, 31, 12)]
    [s.put(rn.choice(('man', 'man', 'guest', 'woman')), rn.uniform(-29, 29), 5-r*.95, .6+r*.55, 0) for r in range(1, 9) for _ in range(6)]; s.M = Matrix()
    s.flag(-46, -20, 0, 11); s.flag(26, -20, 0, 11); s.box(60, 0, 0, .4, .4, 6, 'metal', '#8a1538'); s.box(60, 7.2, 0, .5, .5, 7, 'metal', '#8a1538'); s.box(60, -7.2, 0, .5, .5, 7, 'metal', '#8a1538'); s.box(60, 0, 6.2, .3, 15, 1.4, 'fabric', '#8a1538')
    for i in range(8): s.put('camel', 60+rn.uniform(0, 34), -20-rn.uniform(0, 16), 0, rn.random()*6)
    s.scatter('tree', 16, -120, 34, 120, 70, 0, None, .8, 1.4); s.scatter('shrub', 60, -130, 26, 130, 90, 0, None, .5, 1, '#c9bf97'); s.scatter('palm', 10, -100, -58, 100, -44, 0, None, .9, 1.3); s.meta['birds'] = 5
    for i in range(12): s.lamp(-110+i*20, 21)
    s.skyline(0, 420, 0, 700, 14, 7, 14, 'resid', cols=['#e2d5bd', '#d8c7a8'])

# ---- the malls ----
def classical(s, a, b, z, h, col, bays, arcade=5.2, fill='glass', trim='#f6eedd', back=False, up=1):
    """palace front: arcade, cornice, arched upper windows with balconies"""
    L = math.dist(a, b); st = L/bays; o = [arch((i+.5)*st, .05, st*.62, arcade, 'round', 8) for i in range(bays)]; fl = max(1, round((h-arcade-2.2)/4.4))
    for f in range(fl): o += [arch((i+.5)*st, arcade+1.7+f*4.4, st*.30, 3, 'round', 6) if f % 2 == 0 else rect((i+.5)*st, arcade+1.7+f*4.4, st*.28, 2.5) for i in range(bays)]
    s.wall(a, b, z, h, .8, 'stone', col, o, fill, '#5a4c3a', back=back); A, B = Vector((*a, 0)), Vector((*b, 0)); e = (B-A).normalized(); n = Vector((e.y, -e.x, 0)); ang = math.atan2(e.y, e.x); m = (A+B)/2
    for zz, k, d in ((arcade+.6, .5, .5), (h-.7, .8, .75), (h+.1, .35, .95)): q = m+n*d/2; s.box(q.x, q.y, z+zz, L+.3, d, k, 'stone', trim, rot=ang)
    for i in range(bays+1): q = A+e*(i*st)+n*.22; s.box(q.x, q.y, z, .75, .45, arcade+.6, 'stone', trim, rot=ang); s.box(q.x, q.y, z+arcade+1.1, .6, .36, h-arcade-1.8, 'stone', trim, rot=ang)
    for i in range(bays):
        q = A+e*((i+.5)*st)+n*.55; s.box(q.x, q.y, z+arcade+1.35, st*.5, 1, .18, 'stone', trim, rot=ang); q = q+n*.45; s.box(q.x, q.y, z+arcade+1.5, st*.5, .06, .8, 'metal', '#3b3632', rot=ang)

@site
def hazm(s):
    """Al Hazm: Italianate galleria in Tuscan marble and stone with a glass dome 40 m across (pub). Front height estimated at 24 m."""
    s.tess = 5; s.ao = 10; s.flood = 26; s.meta.update(cam=dict(t=[0, 8, 11], d=104, az=.36, el=.12, min=30, max=230, sh=84), ground='#cdbd9c', fog=.0008); rn = s.rnd
    C = '#ead3a6'; T = '#f8ecd0'
    # gate: a triumphal arch
    s.wall((-9, -22), (9, -22), 0, 21, 7, 'stone', C, [arch(9, .05, 9.4, 16, 'round', 14)], back=True); s.poly([(x-9, -17, z) for x, z in arch(9, .05, 9.4, 16, 'round', 14)], 'glass', '#4f7f86')
    for x in (-7.2, 7.2): [s.lathe([(1, 0), (1, 1.6), (.72, 1.9), (.62, 13.2), (.95, 14.2), (.95, 14.8)], 16, 'stone', T, x+k*.95, -23.2) for k in (-1, 1)]; s.box(x, -23.2, 14.8, 4.4, 2, 1.8, 'stone', T)
    s.box(0, -19, 16.9, 20, 8.4, 1.2, 'stone', T); s.box(0, -19, 21, 21, 9, 1.0, 'stone', T); s.mesh([(-10.4, -23.4, 22), (10.4, -23.4, 22), (0, -23.4, 26.4), (-10.4, -15, 22), (10.4, -15, 22), (0, -15, 26.4)], [(0, 1, 2), (4, 3, 5), (0, 2, 5, 3), (1, 4, 5, 2)], 'stone', T); s.tube([(x-9, -22.15, z) for x, z in arch(9, .05, 10.2, 16.4, 'round', 14)[1:]], .4, 'stone', T, 6)
    for sg in (-1, 1): a, b = ((-34, -18), (-9, -18)) if sg < 0 else ((9, -18), (34, -18)); classical(s, a, b, 0, 17, C, 5, 6.4, trim=T); s.box(sg*21.5, -10, 0, 25, 14, 16, 'stone', C); s.wall(*(((-34, -3), (-34, -18)) if sg < 0 else ((34, -18), (34, -3))), 0, 17, .5, 'stone', C); [s.box(sg*(10+i*2.4), -18.4, 17.6, .5, .5, 1.3, 'stone', T) for i in range(11)]; s.box(sg*22, -18.4, 18.9, 25, .6, .3, 'stone', T)
    # galleria wings and the dome
    for sg in (-1, 1): s.M = at(sg*13, 34); classical(s, (-sg*0+(-12 if sg < 0 else 12), -36 if sg > 0 else 36), (-12 if sg < 0 else 12, 36 if sg > 0 else -36), 0, 15, C, 12, trim=T); s.box(0, 0, 0, 22, 72, 14.4, 'stone', C); s.M = Matrix()
    s.loft([[(cos(i/12*pi)*6.4, y, 14.6+sin(i/12*pi)*5.4) for i in range(13)] for y in (70, 58, -14)] [::-1], 'glass', '#7fa9b0', close=False); [s.tube([(cos(i/12*pi)*6.5, y, 14.6+sin(i/12*pi)*5.5) for i in range(13)], .18, 'metal', '#4f7a72', 4) for y in range(-14, 60, 6)]
    s.lathe([(21.5, 0), (21.5, 17), (22.4, 17.4), (22.4, 18.6), (20.4, 18.6), (20.4, 22)], 48, 'stone', C, 0, 74); s.dome(0, 74, 22, 20, 14, 'glass', '#74a6ae', 48, m=10); [s.tube([(cos(a)*20.15*cos(t), 74+sin(a)*20.15*cos(t), 22+14.1*sin(t)) for t in [j/10*pi/2 for j in range(11)]], .22, 'metal', '#4f7a72', 4) for a in [i/24*TAU for i in range(24)]]; [s.lathe([(20.2*cos(t), 22+14.1*sin(t)-.15), (20.35*cos(t), 22+14.1*sin(t)), (20.2*cos(t), 22+14.1*sin(t)+.15)], 48, 'metal', '#4f7a72', 0, 74) for t in (.3, .6, .9, 1.2)]; s.lathe([(2.2, 0), (2.2, 2.4), (0, 4)], 12, 'metal', '#4f7a72', 0, 74, 35.6)
    # glass pyramid, garden, olives
    s.M = at(34, -42, 0, .3); s.mesh([(-7, -7, 0), (7, -7, 0), (7, 7, 0), (-7, 7, 0), (0, 0, 9)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'glass', '#56727c'); [s.tube([(x*7*(1-t), y*7*(1-t), 9*t) for t in (0, 1)], .12, 'metal', '#e6e6e2', 4) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, -1), (1, 0), (0, 1), (-1, 0), (-.5, -1), (.5, -1), (1, .5), (1, -.5))]; s.M = Matrix()
    ground(s, 800, '#cdbd9c', 'sand', 16); s.box(0, 10, -.1, 170, 180, .14, 'paving', '#e2d5b8'); s.disc(0, -42, .06, 13, 'grass', '#7fa052'); s.lathe([(13.6, .04), (13.6, .5), (13, .5), (13, .1)], 48, 'stone', T, 0, -42); s.lathe([(4, 0), (4, .9), (3.4, .9), (3.4, .5)], 24, 'stone', T, 0, -42); s.disc(0, -42, .7, 3.5, 'glass', '#6fb7bd'); s.fountain(0, -42, .7, 4, .3, 60)
    for i in range(10): a = i/10*TAU; s.put('tree', cos(a)*9.4, -42+sin(a)*9.4, 0, None, .8, '#cfd6b4')
    for i in range(7): s.put('tree', -52, -40+i*12, 0, None, 1.3, '#cfd6b4'); s.put('tree', 52, -14+i*12, 0, None, 1.3, '#cfd6b4'); s.lamp(-26+i*9, -28)
    [s.put('umbrella', -30+i*5, -34-(i % 2)*4) for i in range(4)]; s.drive((-90, -66), (90, -66), n=5, v=8); s.box(0, -66, 0, 200, 10, .06, 'asphalt', '#5f5d58'); s.walk((-30, -31), (0, -27), (0, -18), n=8, z=.06); s.walk((30, -30), (6, -28), (-28, -30), n=6, z=.06)
    for x in (-30, -22, -14, 14, 22, 30): s.light(x, -19.6, 1, 6, GOLDL)
    s.light(0, 74, 26, 40, '#bfe6ff'); s.skyline(0, 260, 0, 500, 26, 10, 26, 'resid', cols=['#e2cfa8', '#ece0c6'])

@site
def vendome(s):
    """Place Vendome, Lusail: Paris-inspired mall on four floors round an open plaza with dancing fountains (pub). Front estimated at 200 m long, 28 m to the roof line."""
    s.tess = 8; s.ao = 12; s.flood = 26; s.meta.update(cam=dict(t=[0, 4, 11], d=150, az=.32, el=.13, min=42, max=330, sh=120), water=dict(z=-1.6, calm=.18), ground='#d6c8a8', birds=6, fog=.0007)
    C = '#eedfc0'; T = '#fbf3e0'; SL = '#5d6a72'
    def block(a, b, d, h, n):
        classical(s, a, b, 0, h, C, n, 6, trim=T); A, B = Vector((*a, 0)), Vector((*b, 0)); e = (B-A).normalized(); m = (A+B)/2 - Vector((e.y, -e.x, 0))*d/2; L = (B-A).length; ang = math.atan2(e.y, e.x); s.M = at(m.x, m.y, 0, ang)
        s.box(0, .5, 0, L, d-1, h-.3, 'stone', C); s.box(0, 0, h+.4, L-.4, d, 5.6, 'tile', SL, taper=.86, top='#7d878c')
        for i in range(n): x = -L/2+(i+.5)*L/n; s.box(x, -d/2+1.0, h+.6, 2, 2, 2.8, 'stone', T); s.box(x, -d/2-.02, h+1, 1.3, .1, 2, 'glass', '#3a4a52'); s.lathe([(1.15, 0), (0, .9)], 8, 'tile', SL, x, -d/2+1, h+3.4)
        s.M = Matrix()
    block((-100, 30), (-24, 30), 26, 21, 14); block((24, 30), (100, 30), 26, 21, 14); block((-74, -22), (-74, 30), 26, 21, 10); block((74, 30), (74, -22), 26, 21, 10)
    # centre pavilion with a big arch and a slate dome
    s.wall((-24, 25), (24, 25), 0, 26, 5, 'stone', C, [arch(24, .05, 15, 20, 'round', 16), arch(7.5, .05, 7, 11, 'round', 10), arch(40.5, .05, 7, 11, 'round', 10), arch(7.5, 14, 4, 6.4, 'round', 8), arch(40.5, 14, 4, 6.4, 'round', 8)], 'glass', '#5b7f8a'); s.box(0, 43, 0, 48, 28, 25.6, 'stone', C); s.box(0, 25.4, 25, 49, 2.4, 1.4, 'stone', T)
    for x in (-22.4, -12, 12, 22.4): s.lathe([(1.2, 0), (1.2, 1.8), (.95, 2), (.82, 21.4), (1.3, 22.8), (1.3, 24)], 16, 'stone', T, x, 23.6)
    s.tube([(x-24, 24.8, z) for x, z in arch(24, .05, 16, 20.6, 'round', 16)[1:]], .5, 'stone', T, 6); s.lathe([(15, 26), (15, 31), (16, 31.4), (16, 32.4)], 32, 'stone', C, 0, 42); s.dome(0, 42, 32.4, 14.6, 13, 'tile', SL, 32, m=9); s.lathe([(2.4, 45), (2.4, 48.6), (0, 52)], 12, 'gold', '#d6a84a', 0, 42)
   
    # plaza, canal, fountains
    s.prism([(-110, -40), (110, -40), (110, 90), (-110, 90)], -5, 0, 'stone', '#dccdaa', tmat='paving', top='#ece1c8'); s.poly([(x, y-6, .1) for x, y in superell(48, 34, 17, 3)], 'glass', '#58a7b4'); s.path([(x, y-6) for x, y in superell(48, 35, 18, 3)], 1.8, 'stone', T, .3, close=True)
    for i in range(22): a = i/22*TAU; s.fountain(cos(a)*26, -6+sin(a)*11, .2, 5+4*abs(sin(i*1.4)), .22, 28)
    s.fountain(0, -6, .2, 15, .6, 140); s.prism([(-200, -128), (200, -128), (200, -70), (-200, -70)], -5, 0, 'stone', '#dccdaa', tmat='paving', top='#e6dabe')
    br = [(0, -40-30*t, 3.2*(1-(2*t-1)**2)) for t in [i/12 for i in range(13)]]; s.path([(x, y, z+.3) for x, y, z in br], 8, 'paving', '#efe3ca', 0)
    for x in (-4, 4): s.mesh([p for _, y, z in br for p in ((x, y, max(-2, z-1)), (x, y, z+1.3))], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(12)]+[(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(12)], 'stone', T)
    for i in range(10): s.lamp(-90+i*20, -36); s.put('palm', -96+i*21, -76, 0, None, 1.4); s.put('palm', -90+i*20, -33, 0, None, 1.2); s.put('umbrella', (-1 if i % 2 else 1)*(44+(i % 5)*4), -26+(i//2)*5)
    for sg in (-1, 1): [s.put('tree', sg*52, -16+i*9, 0, None, .9) for i in range(5)]
    s.walk((-46, -26), (0, -30), (46, -26), n=10, z=.06); s.walk((0, -80), (0, -72), (0, -38), (-20, 18), n=0+6, z=.4); s.walk((-40, 18), (40, 19), n=8, z=.06); [s.light(x, 28, 1, 6, GOLDL) for x in range(-92, 93, 14) if abs(x) > 24]
    for b in (('abra', -40, -55, 0, 34), ('abra', 50, -57, 3.1, 30), ('yacht', 90, -54, 0, 0, .8)): s.boat(*b)
    s.skyline(-240, 260, .2, 420, 16, 30, 120, cols=['#c9d2d6', '#e2d8c4', '#d8d2c2']); s.skyline(260, 280, -.2, 400, 16, 30, 110, cols=['#c9d2d6', '#e2d8c4'])

INDOOR = ['#fff3dd', '#e8dcc8']
@site
def villaggio(s):
    """Villaggio: a 150 m indoor canal with gondolas under a painted sky (pub). Street section estimated at 24 m wide, sky at 17 m."""
    s.tess = 4; s.ao = 9; s.flood = 13; s.aomin = .34; s.meta.update(cam=dict(t=[0, 4, 4.2], d=36, az=.12, el=.10, min=12, max=62, sh=40, swing=.34, hi=.32, lo=.03), indoor=INDOOR, water=dict(z=-.7, s=400, deep='#0e6b78', shal='#39b0b4', calm=.12), ground='#d8c4a0', fog=.0008); rn = s.rnd
    P = ['#e9b98a', '#f0d49a', '#d99a72', '#ecdcb8', '#e0a184', '#c9b892']; Y0, Y1 = -46, 104
    for sg in (-1, 1):
        y = Y0; i = 0
        while y < Y1:
            w = [11, 14, 9, 13][(i+(sg > 0)) % 4]; h = [11, 9.4, 12.4, 10.2][(i*3+(sg > 0)) % 4]; a, b = ((-12, y+w), (-12, y)) if sg < 0 else ((12, y), (12, y+w)); a, b = (a, b) if sg > 0 else (a, b)
            p, q = ((-12, y), (-12, y+w)) if sg < 0 else ((12, y+w), (12, y)); classical(s, p, q, 0, h, P[(i*2+(sg > 0)*3) % 6], max(2, w//4), 4.4, fill='paint', trim='#faf0dc'); s.box(sg*14.4, y+w/2, h, 5.4, w, 1.8, 'tile', '#b5653f', taper=.6)
            for k in range(max(2, w//4)): yy = y+(k+.5)*w/max(2, w//4); s.box(sg*12.5, yy, .1, .1, w/max(2, w//4)*.6, 3.6, 'bulb', '#b98a50'); s.put('shrub', sg*10.75, yy, 6.1, None, .8, '#d58a8a' if k % 2 else None)
            y += w; i += 1
        s.box(sg*8.1, 29, -1.6, 9.0, 150, 1.6, 'paving', '#ead9b8'); s.box(sg*3.75, 29, 0, .35, 150, .9, 'stone', '#f3e6cb')
    s.box(0, 29, -1.9, 8, 150, .3, 'concrete', '#1f7f8c')
    # painted sky: a shallow vault
    n = 16; m = 26; V = []; C = []
    for j in range(m+1):
        for i in range(n+1): a = i/n*pi; x, y, z = -cos(a)*15.5, Y0-4+(Y1-Y0+8)*j/m, 11.6+sin(a)*6; V.append((x, y, z)); k = smooth(-.08, .5, fbm(x*.09, y*.055, 4)); C.append(mix('#6fa9cf', '#fbeed6', k*.9))
    s.mesh(V, [(j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1, j*(n+1)+i+1) for j in range(m) for i in range(n)], 'screen', C); s.mesh([(-16, Y1, 0), (16, Y1, 0), (16, Y1, 18), (-16, Y1, 18)], [(0, 1, 2, 3)], 'plaster', '#e9cf9c'); s.poly([(x, Y1-.1, z) for x, z in arch(0, 0, 10, 10, 'round', 12)], 'bulb', '#d9a860'); s.mesh([(-16, Y0-4, 0), (16, Y0-4, 0), (16, Y0-4, 18), (-16, Y0-4, 18)], [(0, 1, 2, 3)], 'plaster', '#e9cf9c')
    for y in (18, 62):  # bridges
        br = [(-4.6+9.2*t, y, 2.1*(1-(2*t-1)**2)) for t in [i/10 for i in range(11)]]; s.path([(a, b, c+.35) for a, b, c in br], 3.6, 'paving', '#efe0c0', 0)
        for o in (-1.8, 1.8): s.mesh([p for x, _, z in br for p in ((x, y+o, max(-.8, z-.35)), (x, y+o, z+1.2))], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(10)]+[(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(10)], 'stone', '#f0dfbd')
    for i in range(11):
        for sg in (-1, 1): y = -38+i*13; s.lamp(sg*5.6, y+(sg > 0)*6)
    def gondola(x, y, go):  # black hull with a curled prow
        s.M = at(x, y, -.6, pi/2); s.loft([[(u, -w, h), (u, 0, h-.62 if abs(u) < 3.6 else h-.2), (u, w, h), (u, 0, h-.12)] for u, w, h in ((-4.6, .05, 1.3), (-3.4, .45, .66), (-1, .72, .5), (1.4, .72, .5), (3.6, .42, .72), (4.8, .05, 1.6))][::-1], 'paint', '#1a1a1d'); s.box(-.4, 0, .28, 1.6, .9, .35, 'fabric', '#8a1538'); s.box(-1.3, 0, .28, .2, 1, .9, 'fabric', '#8a1538'); s.put('guest', -3, 0, .35, 0, 1, '#f1efe8'); s.put('woman', -.3, .2, -.05, 0, .8); s.put('man', -.3, -.25, -.05, 0, .8); s.tube([(-2.7, .4, 1.8), (-3.4, 1.3, -.4)], .03, 'wood', '#8a6a44', 4); s.M = Matrix()
    gondola(-1.2, 2, 0); gondola(1.3, 34, 0); gondola(-.8, 50, 0)
    s.walk((-8, -40), (-8, 96), n=16); s.walk((8, 96), (8, -40), n=16); s.walk((-9.6, 0), (-9.6, 60), n=6); s.walk((9.6, 50), (9.6, -20), n=6); [s.put('umbrella', sg*9.3, -20+i*22, 0) for i in range(5) for sg in (-1, 1)]

@site
def mallqatar(s):
    """The Oasis: glazed atrium 112 x 68 m and 30 m high on four tree-like steel columns, with a revolving stage (pub)."""
    s.tess = 7; s.ao = 12; s.flood = 26; s.aomin = .34; s.meta.update(cam=dict(t=[0, 0, 7.5], d=44, az=.5, el=.13, min=16, max=50, sh=60, hi=.5, lo=.04), indoor=['#dfeefa', '#efe2cf'], ground='#d8c8a8', fog=.0006); rn = s.rnd
    n = 56; A, B = 56, 34; R = lambda k, z=0: [(cos(i/n*TAU)*(A+k), sin(i/n*TAU)*(B+k), z) for i in range(n)]
    s.poly(R(16), 'paving', '#f1e6d0')
    for f in range(3):
        z = f*7
        if f: s.loft([R(-3, z-.9), R(-3, z+.1)][::-1], 'wood', '#7a3f22'); s.loft([R(8, z-.9), R(-3, z-.9)][::-1], 'plaster', '#f3e8d4'); s.loft([R(-3, z+.1), R(8, z+.1)][::-1], 'paving', '#e6d6b8'); s.loft([R(-2.9, z+.1), R(-2.9, z+1.2)][::-1], 'glass', '#9fc0c4'); s.tube(R(-2.9, z+1.25)+R(-2.9, z+1.25)[:1], .08, 'metal', '#e8d9b0', 4)
        q = R(8, z); 
        for i in range(n):
            a, b = q[i], q[(i+1) % n]; L = math.dist(a, b); m = Vector(a).lerp(Vector(b), .5); an = math.atan2(b[1]-a[1], b[0]-a[0]); c = ['#ffe3b0', '#ffd9a0', '#dff0ff', '#ffd0c0'][(i*3+f) % 4]; s.box(m.x, m.y, z+.1, L*.86, .3, 4.6, 'screen', mix(c, '#6a5238', .30+.2*((i*7+f) % 3)), rot=an); s.box(m.x*.996, m.y*.996, z+4.7, L*1.02, .7, 1.4, 'paint', ['#2f1a24', '#7a1f38', '#f3ead8', '#2c3a44', '#a87b3a'][(i*5+f*2) % 5], rot=an); s.box(*a[:2], z, .7, .7, 7, 'stone', '#e9d8b8', rot=an)
    s.loft([R(8, 20.2), R(8, 22), R(-2, 24)][::-1], 'wood', '#8a4a2a')
    # skylight on a steel grid
    dm = lambda k, h: [(cos(i/n*TAU)*(A-2)*k, sin(i/n*TAU)*(B-2)*k, h) for i in range(n)]; K = [(1, 24), (.8, 27), (.55, 29), (.28, 30), (.02, 30.2)]; s.loft([dm(*k) for k in K][::-1], 'screen', '#bcd9ec')
    for k, h in K[:-1]: s.tube(dm(k, h-.3)+dm(k, h-.3)[:1], .28, 'metal', '#f3f3ef', 4)
    for i in range(0, n, 2): s.tube([(p := dm(k, h-.3)[i]) for k, h in K], .2, 'metal', '#f3f3ef', 4)
    # the four planted trees
    for x, y in ((-26, -9), (26, -9), (-26, 11), (26, 11)):
        s.lathe([(2.6, 0), (2.2, 3), (1.9, 9), (2.3, 14), (4.6, 19), (8.4, 23.4), (9, 24)], 20, 'leaf', '#3f6b2c', x, y); s.lathe([(4.2, 0), (4.2, .9), (3.6, .9), (3.6, .5)], 24, 'stone', '#efe2c8', x, y)
        for i in range(230): a = i*2.39996; t = (i/230)**.9; z = .6+t*22.6; r = lerp([(0, 2.6), (3, 2.2), (9, 1.9), (14, 2.3), (19, 4.6), (23.4, 8.4)], z); s.rock(x+cos(a)*r, y+sin(a)*r, z, .55+.25*sin(i*3), 'leaf', mix('#37632a', '#7da04a', rn.random()), .8, i, .6, 1)
        for i in range(8): a = i/8*TAU; s.tube([(x+cos(a)*2.4, y+sin(a)*2.4, 13), (x+cos(a)*6, y+sin(a)*6, 20), (x+cos(a)*11, y+sin(a)*10, 26)], .22, 'metal', '#eef0ee', 5)
        for z in (6, 11): s.lathe([(3, z), (3.5, z+.1), (3.5, z+.4), (3, z+.5)], 24, 'bulb', '#ffe2a8', x, y)
        for i in range(10): a = i/10*TAU; s.put('shrub', x+cos(a)*3.2, y+sin(a)*3.2, .5, None, .9)
    # stage and hanging screens
    s.lathe([(8, 0), (8, 1), (7.4, 1.2), (0, 1.2)], 40, 'wood', '#6d3a24'); s.lathe([(8.1, .2), (8.1, .45)], 40, 'bulb', '#ff9ad0'); 
    for k in range(4): a = k*pi/2+pi/4; s.M = at(cos(a)*3.6, sin(a)*3.6, 13, a+pi/2); s.mesh([(x, -.05*x*x, z) for z in (0, 5) for x in (-4, -2, 0, 2, 4)]+[(x, -.05*x*x+.2, z) for z in (0, 5) for x in (-4, -2, 0, 2, 4)], [(i, i+1, i+6, i+5) for i in range(4)]+[(10+i, 15+i, 16+i, 11+i) for i in range(4)], 'screen', ['#3a0f4a', '#a01d5a', '#ff4f6a', '#a01d5a', '#3a0f4a', '#1c1040', '#6a1a6a', '#d23a78', '#6a1a6a', '#1c1040']*2); s.M = Matrix()
    s.lathe([(6.6, 18.4), (7, 18.4), (7, 19), (6.6, 19)], 40, 'metal', '#d8d8d8'); [s.tube([(cos(a)*6.8, sin(a)*6.8, 19), (cos(a)*9, sin(a)*9, 27)], .06, 'metal', '#c9c9c9', 3) for a in [i/8*TAU for i in range(8)]]
    [s.put(rn.choice(('man', 'woman', 'guest', 'guest')), cos(a)*r*1.35, sin(a)*r, 0, a, 1) for a, r in [(rn.random()*TAU, rn.uniform(9.5, 14)) for _ in range(46)]]
    s.walk(*[(cos(i/24*TAU)*46, sin(i/24*TAU)*26) for i in range(25)], n=26); s.walk(*[(cos(-i/24*TAU)*38, sin(-i/24*TAU)*19) for i in range(25)], n=18); [s.walk(*[(cos(i/24*TAU)*57, sin(i/24*TAU)*35, z) for i in range(25)], n=14) for z in (7.15, 14.15)]
    for x, y in ((0, -21), (0, 22), (-44, 0), (44, 0)): s.poly([(x+a, y+b, .06) for a, b in ell(20, 6, 3)], 'leaf', '#4f7a38'); s.put('palm', x-2, y, 0, None, .9); s.put('palm', x+2.4, y+.6, 0, None, .75); [s.put('shrub', x+rn.uniform(-4, 4), y+rn.uniform(-2, 2), 0) for _ in range(6)]
    for i in range(20): a = i/20*TAU; s.light(cos(a)*50, sin(a)*29, 21, 4, '#fff0cf')

@site
def festival(s):
    """Doha Festival City: wide double-height arcades. Section estimated from photographs: 18 m wide, 13 m high."""
    s.tess = 5; s.ao = 8; s.flood = 12; s.aomin = .36; s.meta.update(cam=dict(t=[0, 4, 3.8], d=34, az=.14, el=.09, min=10, max=56, sh=38, swing=.32, hi=.3, lo=.03), indoor=['#fff6e6', '#e6dccb'], ground='#d9cdb6', fog=.0012); rn = s.rnd; Y0, Y1 = -44, 90
    s.box(0, (Y0+Y1)/2, -.4, 40, Y1-Y0, .4, 'metal', '#e6d8bd')
    for i in range(17): s.box(0, Y0+4+i*8, .0, 18, .5, .012, 'paint', '#8f7a5a')
    N = ['#1d1626', '#7a1532', '#f4efe4', '#24323a', '#c08a34', '#2f5a4e']
    for sg in (-1, 1):
        for f in range(2):
            z = f*6.2; w = 9.4+(2.6 if f else 0)
            for i in range(15):
                y = Y0+4.5+i*9; c = N[(i*5+f*3+(sg > 0)*2) % 6]; s.box(sg*(w+.25), y, z, .5, 8.3, 4.2, 'screen', mix('#fff0d0', '#b98f5a', .2+.25*((i+f) % 3))); s.box(sg*(w+.0), y, z+4.2, .8, 8.6, 1.3, 'paint', c); s.box(sg*(w-.42), y, z+4.6, .08, 3.4, .5, 'bulb', '#fff6e0'); s.box(sg*w, y+4.5, z, .9, .6, 5.6, 'stone', '#efe4cf')
                for k in range(3): s.box(sg*(w-.02), y-2.8+k*2.8, z+.1, .08, .08, 4, 'metal', '#4a4640')
                for k in (-2.4, 0, 2.4): None
        s.box(sg*10.6, (Y0+Y1)/2, 5.6, 3.2, Y1-Y0, .6, 'paving', '#e9dcc2'); s.box(sg*9.0, (Y0+Y1)/2, 6.2, .1, Y1-Y0, 1.1, 'glass', '#9fc0c4'); s.box(sg*9.0, (Y0+Y1)/2, 7.3, .16, Y1-Y0, .1, 'metal', '#d8c49a'); s.box(sg*9.0, (Y0+Y1)/2, 5.5, .2, Y1-Y0, .8, 'wood', '#8a5a34'); s.box(sg*12.6, (Y0+Y1)/2, 12, 5, Y1-Y0, .5, 'plaster', '#f3e9d6')
        for i in range(30): s.box(sg*(6.6-0), Y0+2+i*4.5, 12.6, 6.4, 2.6, .25, 'wood', '#a9713f'); s.light(sg*6.6, Y0+4.3+i*4.5, 12.4, 1.6, '#fff0cf')
    for sg in (-1, 1): s.box(sg*9.4, (Y0+Y1)/2, 13.3, 11.6, Y1-Y0, .3, 'plaster', '#d9c7a6')
    n = 12; s.mesh([(-cos(i/n*pi)*3.6, y, 12.7+sin(i/n*pi)*2.6) for y in (Y0, Y1) for i in range(n+1)], [(i, n+1+i, n+2+i, i+1) for i in range(n)], 'screen', '#c3def0'); [s.tube([(-cos(i/n*pi)*3.5, Y0+j*4.5, 12.7+sin(i/n*pi)*2.5) for i in range(n+1)], .1, 'metal', '#f4f4f0', 4) for j in range(30)]
    for y in (Y0, Y1): s.box(0, y, 0, 40, .4, 16, 'plaster', '#f0e4cd')
    s.box(0, Y1-.4, 1, 12, .2, 9, 'screen', '#7a1532'); s.box(0, 40, 5.6, 19, 5, .6, 'paving', '#e9dcc2'); [s.box(0, 40+o, 6.2, 19, .1, 1.1, 'glass', '#9fc0c4') for o in (-2.5, 2.5)]
    for y in (-18, 8, 26, 58): s.lathe([(1.5, 0), (1.6, .7), (1.35, .7), (1.35, .5)], 20, 'stone', '#f3ead8', 0, y); s.put('palm', 0, y, .4, None, .82); [s.put('shrub', cos(a)*.8, y+sin(a)*.8, .5, None, .8) for a in (0, 2, 4)]; [s.put('bench', sg*2.8, y, 0, pi/2*sg) for sg in (-1, 1)]
    for y in (-5, 48): s.box(0, y, 0, 3.2, 4.4, 1.1, 'wood', '#6d4226'); s.box(0, y, 1.1, 3.4, 4.6, .08, 'stone', '#f3ead8'); s.box(0, y, 2.9, 3.6, 4.8, .3, 'paint', '#24323a'); [s.tube([(a*1.6, y+b*2.2, 1.1), (a*1.6, y+b*2.2, 2.9)], .05, 'metal', '#d8c49a', 5) for a in (-1, 1) for b in (-1, 1)]
    s.walk((-5.6, -40), (-5.6, 86), n=16); s.walk((5.6, 86), (5.6, -40), n=16); s.walk((-7.6, 0), (-7.6, 60), n=6); s.walk((10.4, -30, 6.25), (10.4, 80, 6.25), n=9); s.walk((-10.4, 80, 6.25), (-10.4, -30, 6.25), n=9)
