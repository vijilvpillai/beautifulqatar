"""The sites. Sizes marked (pub) are published figures; the others are estimated from photographs. See SOURCES.md."""
from kit import *
import random
ALL = {}
def site(f): ALL[f.__name__] = f; return f
GOLDL = '#ffc27a'
def ground(s, R=1500, col='#d8c29a', mat='sand', n=44, h=None, amp=0, flat=60, c2=None, hole=None):
    """open ground out to the haze, flat round the site"""
    H = h or (lambda x, y: amp * fbm(x*.012, y*.012, 3) * smooth(flat, flat*3, math.hypot(x, y)) - .02)
    c2 = c2 or mix(col, '#a98d62', .35)
    s.terrain(H, R, n, mat, lambda x, y, z: mix(col, c2, .5 + .5*fbm(x*.02, y*.02, 9)), 2.2, hole=hole); return H
def door(s, x, y, z, w, h, rot=0, col='#5b3a22'):
    T = at(x, y, z, rot); s.box(0, 0, 0, w, .16, h, 'wood', col, M=T)
    for i in range(4): s.box(0, -.1, h*(.14+i*.24), w*.94, .06, .07, 'wood', mix(col, '#000000', .3), M=T)

def torch_tower(s, lite=False):
    K = [(0, 31), (30, 28), (60, 24.4), (90, 21), (120, 18), (150, 16), (180, 15), (205, 15.2), (225, 16.4), (240, 17.8), (246, 18.2)]  # one long sweep to a waist, then a slight flare, after the photograph
    R = [(z, sum(lerp(K, min(246, max(0, z+o))) for o in (-9, -4.5, 0, 4.5, 9))/5) for z in range(0, 247, 3)]
    n = 28 if lite else 40; g = [(r*1.0, z) for z in range(0, 247, 6) for r in [lerp(R, z)]]
    s.lathe(g, n, 'tower', '#c3d3dc', uv=True)
    # the steel mesh skin: two families of helical tubes and rings
    for k in range(12 if lite else 20):
        for sg in (1, -1): s.tube([(cos(k/20*TAU+sg*z*.0075)*(lerp(R, z)+.4), sin(k/20*TAU+sg*z*.0075)*(lerp(R, z)+.4), z) for z in range(0, 247, 9)], .22, 'metal', '#d9d3c6', 3)
    for z in range(8, 246, 10 if lite else 5): r = lerp(R, z)+.3; s.lathe([(r, -.8), (r+.45, 0), (r, .8)], 24 if lite else 36, 'metal', '#cfc8b8', z=z)
    for z in (92, 128, 162, 196): r = lerp(R, z)+1; s.lathe([(r-.6, -4), (r, -3.4), (r, 3.4), (r-.6, 4)], 36, 'glass', '#5d7078', z=z)  # the plant floors read as darker bands
    # the crown: an open lattice cup, higher on one side, round the flame cone
    m = 18 if lite else 32; top = lambda a: 276 + 22*cos(a); cr = lambda z: lerp([(238, 17.6), (252, 18.6), (272, 18.2), (300, 15.4)], z)
    for k in range(m):
        a = k/m*TAU; b = (k+1)/m*TAU; za = top(a)
        s.tube([(cos(a)*cr(z), sin(a)*cr(z), z) for z in [238 + (za-238)*i/6 for i in range(7)]], .4, 'metal', '#e6eaeb', 4)
        for i in range(1, 7): za2 = 238 + (za-238)*i/6; zb = 238 + (top(b)-238)*i/6; s.tube([(cos(a)*cr(za2), sin(a)*cr(za2), za2), (cos(b)*cr(zb), sin(b)*cr(zb), zb)], .32, 'metal', '#d9dee0', 4)
        for i in range(6): za2 = 238 + (za-238)*i/6; zb = 238 + (top(b)-238)*(i+1)/6; s.tube([(cos(a)*cr(za2), sin(a)*cr(za2), za2), (cos(b)*cr(zb), sin(b)*cr(zb), zb)], .2, 'metal', '#cfd5d8', 3)
    s.lathe([(17.6, 244), (18, 247), (13, 248), (7, 252), (4.5, 262), (5.5, 270), (7.5, 274), (6, 274.5)], 24, 'metal', '#b9a27a'); s.lathe([(6, 274.3), (3, 275.5), (0, 276)], 16, 'bulb', '#ffb45a'); s.light(0, 0, 277, 26, '#ff9a4a')
    # the pool deck at 80 m
    M0 = s.M.copy(); s.M = M0 @ at(0, 0, 80, -.5); s.prism(ell(20, 9, 5), -2.4, 1.2, 'metal', '#eceeef', M=at(23, 0)); s.prism(ell(20, 6.2, 3.4), 1.2, 1.25, 'glass', '#59c0cf', M=at(25, 0)); s.tube([(18, 3, -10), (29, 3, -2)], .4, 'metal', '#d5dadc'); s.tube([(18, -3, -10), (29, -3, -2)], .4, 'metal', '#d5dadc'); s.M = M0
    for i in range(24): a = i/24*TAU; s.light(cos(a)*(lerp(R, 238)+1), sin(a)*(lerp(R, 238)+1), 239, 5, '#9fd8ff')

@site
def torch(s):
    """Aspire Tower, The Torch: 300 m to the tip, top floor 238 m, pool cantilevered at 80 m (pub). Radii estimated."""
    s.tess = 14; s.ao = 30; s.flood = 900; s.meta.update(cam=dict(t=[0, 0, 150], d=440, az=.6, el=.12, min=170, max=900, sh=210, lo=-.12), spin=.32, ground='#c9b48c', floor=-40)
    torch_tower(s)
    # turntable: the plaza at its foot
    s.lathe([(82, -9), (88, -7), (90, -1.2), (90, 0), (88.5, 0)], 72, 'concrete', '#e5dcc8'); s.disc(0, 0, -.02, 89, 'grass', '#6f8f4a', 72); s.disc(0, 0, .06, 46, 'paving', '#dccfb4', 48)
    for i in range(6): a = i/6*TAU; s.path([(cos(a)*40, sin(a)*40), (cos(a)*88, sin(a)*88)], 7, 'paving', '#dccfb4', .08)
    s.path([(cos(i/48*TAU)*70, sin(i/48*TAU)*70) for i in range(48)], 9, 'asphalt', '#55565a', .12, close=True)
    s.prism(ell(28, 38, 35), 0, 7, 'glass', '#6f8b98'); s.prism(ell(28, 40, 37), 7, 8.6, 'concrete', '#eeeae0'); s.box(30, 0, 0, 26, 18, 5, 'concrete', '#e9e3d5'); s.box(43, 0, 4.4, 14, 22, .8, 'concrete', '#f3efe6')
    for i in range(36):
        a = i/36*TAU + .06
        if i % 6: s.put('palm', cos(a)*60, sin(a)*60, 0, None, 1.3); s.put('tree', cos(a+.05)*80, sin(a+.05)*80, 0, None, 1.1)
    for i in range(18): a = i/18*TAU+.12; s.lamp(cos(a)*50, sin(a)*50)
    c = [(cos(i/36*TAU)*70, sin(i/36*TAU)*70) for i in range(37)]; s.drive(*c, n=9, z=.15, v=9)
    for i in range(3): a = i*2.1; s.walk((cos(a)*36, sin(a)*36), (cos(a+1.6)*40, sin(a+1.6)*40), n=5)

@site
def barzan(s):
    """16 m high, walls about 1 m thick at the foot (pub). Two T-shaped rubble towers, one with outside stairs."""
    s.tess = 2.2; s.ao = 7; s.flood = 13; s.meta.update(cam=dict(t=[6, 2, 6.5], d=46, az=-.35, el=.16, min=17, max=95, sh=46), ground='#cdb68e', relief=1, fog=.0011)
    A = '#d9c29b'; B = '#cfb58b'; rn = s.rnd
    def tower(x, y, rot, stairs, H=16):
        s.M = at(x, y, 0, rot); w, d = 9.2, 7.6; k = .87
        # battered shaft: stacked courses so the walls lean in
        lv = 9
        for i in range(lv):
            z0, z1 = H*i/lv, H*(i+1)/lv; f = lambda z: 1-(1-k)*z/H; a, b = f(z0), f(z1)
            q = lambda t: [(-w/2*t, -d/2*t), (w/2*t, -d/2*t), (w/2*t, d/2*t), (-w/2*t, d/2*t)]
            s.loft([(q(a), z0), (q(b), z1)], 'plaster', mix(A, B, rn.random()), sharp=True)
        t = k; c = [(-w/2*t, -d/2*t), (w/2*t, -d/2*t), (w/2*t, d/2*t), (-w/2*t, d/2*t)]
        s.poly([(*p, H-1.1) for p in c], 'plaster', B)
        for i in range(4):
            s.merlons(c[i], c[(i+1) % 4], H, 'plaster', A, .62, .95, .5, .32)
            a, b = Vector((*c[i], 0)), Vector((*c[(i+1) % 4], 0)); e = (b-a).normalized(); nn = Vector((e.y, -e.x, 0)); L = (b-a).length; ang = math.atan2(e.y, e.x)
            s.box(*((a+b)/2 - nn*.25)[:2], H-1.1, L, .5, 1.1, 'plaster', A, rot=ang)
            for zr, wid in ((H*.80, .62), (H*.50, .78)):  # rows of drain slots and poles
                m = 13
                for j in range(m):
                    p = a.lerp(b, .5 + (j/(m-1)-.5)*wid) * ((1-(1-k)*zr/H)/k) + nn*.06; s.box(p.x, p.y, zr-.45*(zr > H*.7), .16, .30, .95 if zr > H*.7 else .5, 'wood', '#4a3520', rot=ang)
            for u in (-.28, 0, .28):  # small square windows
                for zr in (H*.62, H*.36): p = a.lerp(b, .5+u) * ((1-(1-k)*zr/H)/k) + nn*.03; s.box(p.x, p.y, zr, .5, .2, .55, 'paint', '#2a1d12', rot=ang)
        # lower wing with sloping buttress walls
        hw = 7.8
        if stairs:
            s.wall((-8.6, -6.2), (8.6, -6.2), 0, 4.6, 1, 'plaster', A, [arch(8.6, 0, 1.3, 2.6, 'point')], 'wood', '#4a2f1b')
            out = [(-8.6, 4.6), (8.6, 4.6), (8.6, hw+.6), (6.2, hw+.6), (1.3, 5.3), (-1.3, 5.3), (-6.2, hw+.6), (-8.6, hw+.6)]
            P = [(x, -6.2, z) for x, z in out]; s.poly(P, 'plaster', A); s.poly([(x, -5.2, z) for x, z in out[::-1]], 'plaster', A); n = len(P); s.mesh(P + [(x, -5.2, z) for x, _, z in P], [(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(1, n)], 'plaster', A)
            for sg in (-1, 1):
                for j in range(12): s.box(sg*(1.6+j*.46), -4.55, 0, .48, 1.4, 4.9+j*.27, 'plaster', B)
                s.box(sg*7.6, -3.1, 0, 2.0, 6.2, hw, 'plaster', A); s.box(sg*7.6, -.8, 0, 2, 3, hw, 'plaster', B)
                for u in (-1, 0, 1): s.tube([(sg*7.7+u*.8, -6, hw+.6), (sg*7.7+u*.8, -6, hw+1.7)], .05, 'wood', '#6d4a2c', 5)
                s.tube([(sg*6.9, -6, hw+1.6), (sg*8.5, -6, hw+1.6)], .05, 'wood', '#6d4a2c', 5)
            s.box(0, -6.4, 3.5, 1.9, .5, .14, 'wood', '#6d4a2c'); s.box(0, -4.1, 0, 3, .8, 4.6, 'plaster', B)
        else:
            s.box(0, -5.6, 0, 6.4, 4.4, 8.2, 'plaster', A, taper=.95); s.merlons((-3.05, -7.7), (3.05, -7.7), 8.2, 'plaster', A, .6, .9, .45, .3); s.merlons((3.05, -7.7), (3.05, -3.6), 8.2, 'plaster', A, .6, .9, .45, .3); s.merlons((-3.05, -3.6), (-3.05, -7.7), 8.2, 'plaster', A, .6, .9, .45, .3)
            door(s, 0, -7.83, 0, 1.3, 2.3)
        for sg in (-1, 1):  # buttresses
            for y0 in (-1.8, 1.8): s.mesh([(sg*4.4, y0-.6, 0), (sg*6.4, y0-.6, 0), (sg*4.25, y0-.6, 5), (sg*4.4, y0+.6, 0), (sg*6.4, y0+.6, 0), (sg*4.25, y0+.6, 5)], [(0, 1, 2), (3, 5, 4), (1, 4, 5, 2)] if sg > 0 else [(0, 2, 1), (3, 4, 5), (1, 2, 5, 4)], 'plaster', B)
        s.M = Matrix()
    tower(-4, 0, .12, True); tower(27, 13, -.5, False, 14.5)
    s.flag(-4, 1, 15, 6)
    H = lambda x, y: .5*fbm(x*.05, y*.05, 2)*smooth(16, 40, math.hypot(x-8, y-4)) + 5*max(0, fbm(x*.006, y*.006, 5))*smooth(90, 300, math.hypot(x, y)) - .02
    ground(s, 900, '#d2bb93', n=52, h=H)
    s.path([(-28, -24), (-10, -15), (4, -13), (16, -10), (30, -4), (46, -6)], 2.6, 'paving', '#d9ccb0', .14, edge='#cfc3a8')
    s.path([(-4, -13.5), (-4.6, -7.5)], 2.4, 'paving', '#d9ccb0', .16)
    s.scatter('tree', 9, -26, -26, 34, -13, 0, lambda x, y: abs(y+13) > 3.5, .7, 1.05); s.scatter('tree', 14, -50, 16, 70, 60, 0, None, .9, 1.5); s.scatter('palm', 12, -46, 18, 66, 46, 0, None, .8, 1.2)
    s.scatter('shrub', 60, -45, -34, 60, 40, H, lambda x, y: not (-14 < x < 40 and -9 < y < 22), .5, 1.2)
    for _ in range(90): x, y = rn.uniform(-40, 50), rn.uniform(-32, 36); (not (-14 < x < 36 and -9 < y < 20)) and s.rock(x, y, H(x, y), rn.uniform(.1, .38), 'rock', '#c9b48f', .6, rn.random()*50, n=1)
    s.walk((-24, -21.5), (-10, -15), (4, -13), (16, -10), (30, -4), n=6, z=.2)
    for x, y in ((-12, -9), (6, -8.5), (20, 2), (36, 6)): s.light(x, y, .6, 3, GOLDL)
    s.skyline(30, 420, 0, 700, 16, 7, 14, 'resid', depth=90, cols=['#e2d5bd', '#d8c7a8', '#ece4d4'])

@site
def zubarah(s):
    """Square fort 30 x 30 m, walls 1 m thick, built 1938; three round towers and one rectangular one with machicolations (pub). Heights estimated: wall 6 m, towers 10 m."""
    s.tess = 2.4; s.ao = 6; s.flood = 8; s.meta.update(cam=dict(t=[0, 0, 3.6], d=50, az=.55, el=.24, min=20, max=120, sh=38), ground='#cdb184', relief=1, fog=.0011)
    A = '#dcc49b'; B = '#cdb084'; a = 15; c = [(-a, -a), (a, -a), (a, a), (-a, a)]; H = 6
    for i in range(4):
        p, q = c[i], c[(i+1) % 4]; o = []
        if i == 0: o = [arch(15, 0, 2.4, 3.4, 'point')]
        else: o = [rect(u, 3.6, .28, .7) for u in (6, 9, 12, 15, 18, 21, 24)]
        s.wall(p, q, 0, H, 1, 'plaster', mix(A, B, .15*i), o, 'wood' if i == 0 else 'paint', '#5b3a22' if i == 0 else '#33251a'); s.merlons(p, q, H, 'plaster', A, .75, 1.0, .5, .5)
        e = Vector((q[0]-p[0], q[1]-p[1], 0)).normalized(); n = Vector((e.y, -e.x, 0)); ang = math.atan2(e.y, e.x)
        for u in range(3, 28, 2):
            if i == 0 and abs(u-15) < 3: continue
            m = Vector((*p, 0)) + e*u + n*.25; s.box(m.x, m.y, 5.15, .14, .7, .16, 'wood', '#5d4227', rot=ang)
        # rooms round the court, with a walkway roof
        m = (Vector((*p, 0)) + Vector((*q, 0)))/2 - n*3.6; s.M = at(m.x, m.y, 0, ang)
        s.room(0, 0, 23.6 if i % 2 else 17, 5.2, 0, 3.9, 'plaster', B, t=.5, roof='#c6ab7d', openings={2: [arch(u, 0, 1.5, 2.6, 'point') for u in (-7, -3.5, 0, 3.5, 7) if abs(u) < (11 if i % 2 else 7.5)]}, fill='wood', fcol='#3a2616') if i else [s.room(x, 0, 9.5, 5.2, 0, 3.9, 'plaster', B, t=.5, openings={2: [arch(0, 0, 1.4, 2.5, 'point')]}, fill='wood', fcol='#3a2616') for x in (-7, 7)]
        s.M = Matrix()
    for x, y in (c[0], c[2], c[3]):
        s.lathe([(4.1, 0), (3.8, 3), (3.6, 7), (3.55, 9.3)], 24, 'plaster', A, x, y); s.disc(x, y, 8.7, 3.5, 'plaster', B, 24); s.lathe([(3.1, 8.7), (3.1, 9.6)][::-1], 24, 'plaster', B, x, y); s.ringmerlons(x, y, 3.55, 9.3, 'plaster', A, 16, w=.62, h=.95, t=.45, gap=.3)
        for k in range(10): q = k/10*TAU; s.box(x+cos(q)*3.6, y+sin(q)*3.6, 7.6, .5, .22, .55, 'paint', '#33251a', rot=q)
        for k in range(14): q = k/14*TAU; s.tube([(x+cos(q)*3.4, y+sin(q)*3.4, 6.9), (x+cos(q)*4.1, y+sin(q)*4.1, 6.85)], .07, 'wood', '#5d4227', 5)
    x, y = c[1]; s.box(x, y, 0, 7.4, 6.6, 9.6, 'plaster', A, taper=.95); q = [(x-3.5, y-3.13), (x+3.5, y-3.13), (x+3.5, y+3.13), (x-3.5, y+3.13)]
    for i in range(4):
        s.merlons(q[i], q[(i+1) % 4], 9.6, 'plaster', A, .7, 1, .5, .4); p, r = Vector((*q[i], 0)), Vector((*q[(i+1) % 4], 0)); e = (r-p).normalized(); n = Vector((e.y, -e.x, 0)); m = (p+r)/2; ang = math.atan2(e.y, e.x)
        for u in (-1.6, 1.6): v = m+e*u+n*.35; s.box(v.x, v.y, 7.2, 1.3, .8, 1.5, 'plaster', A, rot=ang); w = v+n*.42; s.box(w.x, w.y, 7.8, .22, .06, .5, 'paint', '#33251a', rot=ang)
        for u in (-2, 0, 2): v = m+e*u+n*.16; s.box(v.x, v.y, 4.6, .3, .1, .7, 'paint', '#33251a', rot=ang)
    for x0 in (-2.3, 2.3): s.box(x0, -15.25, 0, 1, .7, 4.7, 'plaster', A)
    s.box(0, -15.25, 4.1, 5.6, .7, .8, 'plaster', A); s.lathe([(1.3, 0), (1.3, .9), (1.05, .9), (1.05, .1)], 16, 'stone', '#c8b08a', 4, 3); s.flag(0, 12, 4, 9)
    s.disc(0, 0, .03, 14, 'sand', '#d9c39a', 24)
    H = lambda x, y: .35*fbm(x*.06, y*.06, 1)*smooth(22, 40, math.hypot(x, y)) + 2.5*fbm(x*.008, y*.008, 5)*smooth(80, 300, math.hypot(x, y)) - .03
    ground(s, 1200, '#d4b98b', n=54, h=H, c2='#bf9f6d')
    s.path([(0, -17), (0, -34), (8, -60), (40, -110)], 5, 'sand', '#e2cda6', .1)
    rn = s.rnd
    # the ruined town: low wall stubs
    for bx, by in ((-46, 22), (-60, 6), (-50, -14), (-66, 28)):
        for i in range(3):
            for j in range(2):
                x0, y0 = bx+i*5.2, by+j*5; w = .7
                for (p, q) in (((x0, y0), (x0+5.2, y0)), ((x0, y0), (x0, y0+5))): h = rn.uniform(.4, 1.6); m = ((p[0]+q[0])/2, (p[1]+q[1])/2); s.box(*m, -.1, math.dist(p, q)*rn.uniform(.6, 1), w, h, 'rock', '#d3bc94', rot=math.atan2(q[1]-p[1], q[0]-p[0]), taper=.9)
    s.scatter('shrub', 70, -90, -90, 90, 90, H, lambda x, y: math.hypot(x, y) > 26, .4, .9, '#cbbf96')
    for _ in range(110): x, y = rn.uniform(-60, 60), rn.uniform(-60, 60); math.hypot(x, y) > 23 and s.rock(x, y, H(x, y), rn.uniform(.08, .3), 'rock', '#cbb087', .6, rn.random()*50, n=1)
    s.walk((-3, -34), (0, -20), (1, -17), n=5, z=.1); s.walk((-8, -6), (8, -5), (8, 7), n=3, z=.05); s.put('suv', 13, -40, 0, 2.6); s.put('suv', 17.5, -38, 0, 2.6)
    for x, y in ((-9, -17), (9, -17), (-18, -6), (18, 4)): s.light(x, y, .5, 3, GOLDL)

@site
def mia(s):
    """Five storeys round a 50 m high domed atrium, cream limestone, on an island about 60 m off the Corniche; two-storey education wing across a court (pub). Plan sizes estimated from the map."""
    s.tess = 6; s.ao = 18; s.flood = 34; s.meta.update(cam=dict(t=[8, 0, 17], d=190, az=.52, el=.17, min=70, max=420, sh=120), water=dict(z=-3), birds=10, fog=.0005)
    L = '#eee3cd'; D = '#e4d7bd'; G = '#2c3337'
    sq = lambda r, t=0: [(cos(t+pi/4+i*pi/2)*r*1.4142, sin(t+pi/4+i*pi/2)*r*1.4142) for i in range(4)]; oc = lambda r, t=pi/8: [(cos(t+i*pi/4)*r, sin(t+i*pi/4)*r) for i in range(8)]
    def crisp(ring, z0, z1, c=L, top=None): s.prism(ring, z0, z1, 'concrete', c, top=top or mix(c, '#ffffff', .15)); s.prism([(x*1.004, y*1.004) for x, y in ring], z1-.35, z1+.25, 'stone', mix(c, '#ffffff', .2))
    # stacked cubes, each turned an eighth against the one below
    crisp(sq(30), 0, 15); crisp(sq(23.5, pi/4), 15, 25, D); crisp(sq(20.5), 25, 33); crisp(oc(19.5), 33, 39, D); crisp(sq(13.2), 39, 46); crisp(oc(11), 46, 52, D)
    for sx in (-1, 1):
        for sy in (-1, 1):
            crisp([(p[0]+sx*28, p[1]+sy*28) for p in sq(11.5)], 0, 11.5, D); crisp([(p[0]+sx*28, p[1]+sy*28) for p in oc(9)], 11.5, 15)
            crisp([(p[0]+sx*18, p[1]+sy*18) for p in oc(7.5)], 15, 21, L)
    for i in range(4):  # window slots, and the pair of arched eyes under the top block
        s.M = at(0, 0, 0, i*pi/2)
        for u in (-1, 1):
            q = [(u*4.6+p[0], -13.22, 41.5+p[1]) for p in arch(0, 0, 4.2, 3.4, 'round', 10)]; s.poly(q, 'paint', G); s.tube(q + [q[0]], .28, 'stone', '#fbf4e4', 4)
        for z, w, r in ((17.5, 9, 23.5*1.0), ): pass
        for u in (-9, -3, 3, 9): s.box(u, -30.02, 8.5, 2.2, .3, 3.4, 'glass', G)
        for u in (-5, 5): s.box(u, -20.53, 28, 3, .25, 2.6, 'glass', G)
        s.M = Matrix()
    # the tall glass wall to the bay, five storeys high
    s.box(0, 27, 0, 17, 9, 33, 'stone', L); s.box(0, 31.55, 1.5, 12.6, .2, 29, 'glass', '#5b6f78')
    for u in range(-6, 7, 2): s.box(u, 31.7, 1.5, .18, .2, 29, 'metal', '#c9c4b6')
    for z in range(4, 31, 4): s.box(0, 31.7, z, 12.6, .2, .18, 'metal', '#c9c4b6')
    # entrance and ramp on the south side, lined with palms
    s.box(0, -31, 0, 15, 5, 13, 'stone', L); s.poly([(x, -33.55, z) for x, z in arch(0, .1, 7, 9.5, 'round', 12)], 'glass', G); s.tube([(x, -33.6, z) for x, z in arch(0, .1, 7.4, 9.9, 'round', 12)[1:]], .35, 'stone', '#fbf4e4', 4)
    # court arcade and education wing
    s.M = at(62, 6); s.box(6, 0, 0, 34, 40, 10.5, 'stone', D, top=L); s.box(6, 0, 10.5, 24, 28, 3, 'stone', L)
    for i in range(6): s.box(-11.1, -15+i*6, 2, .3, 3, 6, 'glass', G)
    s.M = Matrix()
    for y0 in (-19, 27): s.wall((30, y0), (52, y0), 0, 11, 1.6, 'stone', L, [arch(3.6+i*4.9, 0, 3.6, 8.6, 'round') for i in range(4)])
    s.disc(41, 4, .12, 7, 'paving', '#d9cdb2', 8); s.lathe([(4.2, .1), (4.2, .7), (3.8, .7), (3.8, .3)], 8, 'stone', L, 41, 4); s.disc(41, 4, .55, 3.8, 'glass', '#6fb7bd', 8); s.fountain(41, 4, .6, 2.6, .25, 40)
    # island with a stone sea wall
    isl = [(-58, -52), (92, -52), (100, -40), (100, 42), (88, 54), (-46, 54), (-62, 40), (-66, -40)]
    s.prism(isl, -7, 0, 'stone', '#d6c8a9', tmat='paving', top='#e3d8c0'); 
    for i in range(8): p, q = isl[i], isl[(i+1) % 8]; e = math.atan2(q[1]-p[1], q[0]-p[0]); s.box((p[0]+q[0])/2, (p[1]+q[1])/2, 0, math.dist(p, q)-.2, .8, 1, 'stone', '#e6dcc4', rot=e)
    s.box(0, -92, -5, 17, 82, 5.05, 'stone', '#dccfb3', top='#e5dac2'); s.box(0, -90, .05, 3, 74, .35, 'stone', '#eee5d0'); s.box(0, -90, .4, 2.2, 73, .04, 'glass', '#7cc4c8')
    for i in range(12):
        for sx in (-1, 1): s.put('palm', sx*5.2, -124+i*7.4, 0, None, 1.35)
        i % 2 or [s.lamp(sx*8, -122+i*7.4) for sx in (-1, 1)]
    for i in range(9): s.fountain(0, -118+i*7, .4, 1.2, .1, 14)
    for x, y in ((-50, -44), (-50, 44), (-56, 0), (20, 48), (50, 48), (80, 46), (92, 0), (92, -30), (60, -46), (30, -46), (-30, -46)): s.put('palm', x, y, 0, None, 1.4)
    # MIA Park: a green crescent, with the seven steel plates of Serra's "7", 24 m
    pk = [(150 + cos(t)*r, 20 + sin(t)*r) for r, ts in ((150, [i/16*2.7-1.35 for i in range(17)]), (112, [1.35-i/16*2.7 for i in range(17)])) for t in ts]
    s.prism(pk, -6, .2, 'stone', '#cdbf9f', tmat='grass', top='#7f9f54'); s.prism([(p[0]*.86+252*.14*0+p[0]*.14, p[1]) for p in ell(7, 1.7)] and [(cos(i/7*TAU)*1.9+182, sin(i/7*TAU)*1.9+166) for i in range(7)], 0, 24, 'corten', '#7a5038'); s.prism([(182+a, 166+b) for a, b in ell(18, 14)], -6, .4, 'stone', '#cdbf9f', tmat='paving', top='#ddd2ba')
    for i in range(14): t = i/13*2.4-1.2; s.put('palm', 150+cos(t)*140, 20+sin(t)*140, .2, None, 1.3); s.put('tree', 150+cos(t+.05)*122, 20+sin(t+.05)*122, .2, None, 1.2)
    # the Corniche behind, and West Bay across the water
    s.box(0, -190, -5, 900, 120, 5, 'stone', '#d6c8a9', top='#cfc3a6'); s.box(0, -160, 0, 900, 16, .1, 'asphalt', '#5b5c60'); s.box(0, -186, 0, 900, 30, .12, 'grass', '#7f9f54'); s.drive((-400, -157, .1), (400, -157, .1), n=9); s.drive((400, -163, .1), (-400, -163, .1), n=9)
    for i in range(34): s.put('palm', -260+i*16, -146, 0, None, 1.3)
    s.skyline(0, -330, 0, 900, 46, 14, 42, 'resid', depth=120, cols=['#e2d5bd', '#d8c7a8', '#ece4d4', '#cdbb9a']); s.skyline(-560, 1500, .15, 1300, 54, 90, 330, depth=260)
    s.walk((-6.5, -128), (-6.5, -54), (-5, -36), n=8); s.walk((6.5, -40), (6.5, -128), n=6); s.walk((-20, -44), (26, -44), (38, -10), (38, 20), n=7); s.walk((55, 49), (-30, 49), n=5)
    for b in (('dhow', -110, 40, .5, 26), ('dhow', -150, 110, 2.4, 30), ('dhow', 40, 150, .1, 40), ('dhow', -90, -70, 1.2, 0), ('yacht', -210, 10, .9, 50), ('dhow', 110, 95, 2, 0)): s.boat(*b)
    for x, y in ((-34, -38), (34, -38), (-34, 38), (12, 36), (-10, 36)): s.light(x, y, .8, 6, GOLDL)
