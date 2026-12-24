"""Small things that are drawn many times: trees, people, cars, boats, animals. Colour alpha carries the movement weight the viewer uses."""
import kit, movers, numpy as np, math, bpy
from kit import *
W = '#f4f2ec'
def P(id, f, sway=None, tess=99, ao=2):
    s = kit.Site(id); s.tess = tess; s.ao = ao; s.aomin = .35
    if sway: s.sway = sway
    f(s)
    if hasattr(s, 'crown'): s.nfix = lambda P, N: crown_normals(s, P, N)
    return s
def frond(s, a, L, droop, lift, z, col, w=.55, seg=6, r0=.18):
    c, k = cos(a), sin(a); l = []; r = []; m = []
    for i in range(seg+1):
        t = i/seg; d = r0 + L*t*(1-.12*t*droop); h = z + lift*L*t - droop*L*t*t; q = w*(math.sin(pi*min(1, t*.86+.12)))*.9; h2 = h - q*.55
        m.append((c*d, k*d, h)); l.append((c*d - k*q, k*d + c*q, h2)); r.append((c*d + k*q, k*d - c*q, h2))
    n = seg+1; v = m+l+r; f = []
    for i in range(seg): f += [(i, i+1, n+i+1, n+i), (2*n+i, 2*n+i+1, i+1, i)]
    cs = [mix(col, '#c4bd62', .5*(i/seg)) for i in range(n)]*1; s.mesh(v, f, 'prop', cs + [mix(x, '#000000', .18) for x in cs]*2)
def palm(s):
    H = 7.2; s.lathe([(.36, 0), (.25, .5), (.23, 2), (.21, 4.5), (.22, 6.6), (.34, 7.0), (.2, 7.35)], 7, 'prop', ['#8b7355']*3+['#98805f']*2+['#7a6a45']*2 if False else '#8d7657')
    for i in range(6): s.lathe([(.29, 0), (.22, .16)], 7, 'prop', '#6f5b42', z=1+i*.95)
    for i in range(24): t = i/24; frond(s, i*2.39996, 2.9+.5*sin(i*3), .95-.75*t, -.25+1.25*t, H, mix('#4f6a2c', '#7f9640', t), .42, 5)
    for i in range(3): s.rock(cos(i*2.1)*.45, sin(i*2.1)*.45, 6.6, .3, 'prop', '#b9702a', 1.2, i, n=1)
def leaves(s, blobs, n, size, c0, c1, seed=1):
    """small leaf cards scattered over ellipsoids (x, y, z, r, squash); shaded as if the crown were round"""
    r = kit.random.Random(seed); tot = sum(b[3]**2 for b in blobs); s.crown = blobs; lo = min(b[2]-b[3] for b in blobs); hi = max(b[2]+b[3]*b[4] for b in blobs)
    for x, y, z, R, q in blobs:
        for _ in range(int(n*R*R/tot)):
            u, a = r.uniform(-.75, 1), r.random()*TAU; k = math.sqrt(1-u*u); d = R*r.uniform(.78, 1.08); p = Vector((x+cos(a)*k*d, y+sin(a)*k*d, z+u*d*q))
            e = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); f = e.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized(); w = size*r.uniform(.7, 1.3)
            c = mix(mix(c0, c1, r.random()), '#1f2a12', .45*(1-(p.z-lo)/(hi-lo))); s.mesh([p-e*w, p-f*w*.45, p+e*w, p+f*w*.45], [(0, 1, 2, 3)], 'prop', c)
def crown_normals(s, P, N):
    out = N.copy(); B = np.array([b[:3] for b in s.crown]); R = np.array([b[3] for b in s.crown]); d = np.linalg.norm(P[:, None]-B[None], axis=2)/R; i = d.argmin(1); m = (d.min(1) > .7)
    c = B.mean(0); v = (P-B[i])/R[i][:, None]*.7 + (P-c)*.18 + [0, 0, .25]; v /= np.linalg.norm(v, axis=1)[:, None]+1e-6; out[m] = v[m]; return out
def tree(s):
    s.tube([(0, 0, 0), (.1, .05, 1.2), (-.05, .2, 2.4)], .2, 'prop', '#6d5a45', 6, .1)
    for i in range(4): a = i*1.6; s.tube([(0, .1, 1.5), (cos(a)*.7, sin(a)*.7, 2.5), (cos(a)*1.3, sin(a)*1.3, 3.4)], .09, 'prop', '#6d5a45', 4, .03)
    leaves(s, [(0, 0, 4.1, 1.35, .75)]+[(cos(a)*1.35, sin(a)*1.35, 3.5+.35*sin(a*3), 1.05, .7) for a in (0, 1.3, 2.5, 3.8, 5.1)], 430, .27, '#4c6a2e', '#87a34f')
def shrub(s): leaves(s, [(0, 0, .35, .5, .9), (.35, .2, .28, .36, .9), (-.3, .25, .3, .36, .8)], 90, .17, '#5b743b', '#96a55e', 3)
def mangrove(s):
    for i in range(9): a = i*2.4; r = .5+.9*(i % 3)/2; s.tube([(cos(a)*r, sin(a)*r, -.4), (cos(a)*r*.55, sin(a)*r*.55, .75), (0, 0, 1.3)], .045, 'prop', '#7b6a55', 4, .05)
    leaves(s, [(0, 0, 2.2, 1.3, .8)]+[(cos(a)*1.25, sin(a)*1.25, 1.75+.25*sin(a*3), 1.05, .8) for a in (.4, 1.7, 2.9, 4.1, 5.4)], 300, .3, '#3f6226', '#8aa648', 5)
def person(col, head, body='thobe', skin='#b98a66'):
    def f(s):
        if body == 'thobe': s.lathe([(.235, 0), (.22, .5), (.19, .95), (.215, 1.35), (.12, 1.48), (.07, 1.52)], 8, 'prop', col, sq=2.4)
        else:
            for x in (-.09, .09): s.tube([(x, 0, .02), (x, 0, .85)], .08, 'prop', '#3d4452', 5, .1)
            s.lathe([(.18, .8), (.19, 1.1), (.21, 1.36), (.1, 1.48)], 8, 'prop', col, sq=2.4)
        for x in (-1, 1): s.tube([(x*.21, 0, 1.38), (x*.27, .03, 1.1), (x*.25, .12, .82)], .06, 'prop', col, 5, .05); s.rock(x*.25, .13, .78, .05, 'prop', skin, 1, 1, 0, 1)
        s.rock(0, .01, 1.63, .115, 'prop', skin, 1.2, 1, 0, 1)
        if head: s.lathe([(.17, 1.44), (.16, 1.58), (.145, 1.7), (.08, 1.79), (0, 1.8)], 8, 'prop', head, y=-.035)
        if head == W: s.lathe([(.135, 1.71), (.14, 1.735), (.125, 1.76)], 8, 'prop', '#151515', y=-.03)
    return f
def body(s, sec, col):
    """sections along x: (x, half width low, half width high, z low, z high)"""
    R = [[(x, -a, z0), (x, -b*1.02, (z0+z1)/2), (x, -b*.94, z1), (x, b*.94, z1), (x, b*1.02, (z0+z1)/2), (x, a, z0)] for x, a, b, z0, z1 in sec]
    s.loft([r[::-1] for r in R], 'prop', col, cap=True); s.poly(R[0], 'prop', col)
def hull(s, st, col, col2, deck, z0=-.6):
    """st: (x, half beam, sheer height)"""
    A = [[(x, -b, h), (x, -b*.98, h*.45), (x, -b*.62, -.15), (x, 0, z0), (x, b*.62, -.15), (x, b*.98, h*.45), (x, b, h)] for x, b, h in st]
    s.loft(A, 'prop', [col2, col, col, col, col, col, col2]*len(st) if False else col, close=False); s.loft([[(x, -b*1.03, h-.32), (x, -b*1.03, h+.06)] for x, b, h in st], 'prop', col2, close=False); s.loft([[(x, b*1.03, h+.06), (x, b*1.03, h-.32)] for x, b, h in st], 'prop', col2, close=False)
    s.loft([[(x, b*.97, h-.45), (x, -b*.97, h-.45)] for x, b, h in st], 'prop', deck, close=False); x, b, h = st[0]; s.poly(A[0][::-1], 'prop', col); s.loft([[(x, -b*.97, h), (x, -b*.97, h-.5)] for x, b, h in st], 'prop', col, close=False); s.loft([[(x, b*.97, h-.5), (x, b*.97, h)] for x, b, h in st], 'prop', col, close=False)
def dhow(s):
    """a Doha passenger dhow: planked teak hull with a white rubbing strake, carved high stern, railings, a long shade roof, wheelhouse, mast with a furled lateen yard, stays, lights and the flag"""
    st = [(-8.6, 1.9, 4.3), (-7.4, 2.35, 3.7), (-5.8, 2.6, 3.05), (-4, 2.7, 2.6), (0, 2.75, 2.05), (4, 2.3, 2.3), (7, 1.2, 3.1), (9.6, .12, 4.5)]; hull(s, st, '#3d2214', '#a8763f', '#b08d5e')
    T = lambda p, r, c, n=4, r1=None: s.tube(p, r, 'prop', c, n, r1)
    for k in (-1, 1):
        T([(x, k*(w+.05), z-.18) for x, w, z in st], .10, '#efe6d2'); T([(x, k*(w*.985+.03), z-.62) for x, w, z in st], .07, '#8a5a30', 3); T([(x, k*(w*.95+.02), z-1.05) for x, w, z in st[1:-1]], .06, '#3f2413', 3)
        T([(x, k*w*.96, z+.62) for x, w, z in st[1:-1]], .055, '#8a5a30'); T([(x, k*w*.96, z+.34) for x, w, z in st[1:-1]], .03, '#8a5a30', 3)
        for i in range(22):
            x = -7.2+i*.65; w = lerp([(a, b) for a, b, c in st], x)*.96; z = lerp([(a, c) for a, b, c in st], x); T([(x, k*w, z), (x, k*w, z+.62)], .035, '#9c6b3a', 3)
        for x in (-3.4, -1.3, .8, 2.9): T([(x, k*2.05, 1.9), (x, k*2.05, 4.35)], .06, '#7a4a28', 5); T([(x, k*2.05, 3.8), (x+.45, k*2.05, 4.3)], .035, '#7a4a28', 3); T([(x, k*2.05, 3.8), (x-.45, k*2.05, 4.3)], .035, '#7a4a28', 3)
        s.box(-.2, k*1.35, 2.0, 6, .5, .45, 'prop', '#a83a3a')
        for x in (-2.4, 1.6): s.lathe([(.0, 0), (.24, .1), (.28, .45), (.24, .8), (0, .9)], 6, 'prop', '#23262a', x, k*2.95, .85)
        T([(1.9, 0, 11.4), (-2.6, k*2.5, 2.7)], .02, '#d8cdb4', 3); T([(1.9, 0, 11.4), (4.2, k*2.1, 2.7)], .02, '#d8cdb4', 3)
        for i in range(6): s.box(-6+(i-2.5)*.55, k*1.83, 3.85, .36, .05, .72, 'prop', '#1c2328'); s.box(-6+(i-2.5)*.55, k*1.85, 3.76, .44, .05, .07, 'prop', '#e8d8b4')
        s.box(-.2, k*2.42, 4.27, 8.6, .08, .22, 'prop', '#8a5a30')
        for i in range(9): s.box(-4.1+i*.98, k*2.47, 4.16, .1, .06, .1, 'prop', '#ffe2a0')
    T([(9.3, 0, 4), (11.3, 0, 5.7)], .17, '#7a4a28', 6, .08); s.lathe([(.12, 0), (.2, .16), (0, .4)], 6, 'prop', '#d8a84a', 11.3, 0, 5.6)
    s.box(-6, 0, 3, 3.6, 3.6, 1.95, 'prop', '#8a5a30'); s.box(-6, 0, 4.95, 4.4, 4.3, .14, 'prop', '#c79a62'); s.box(-6, 0, 5.09, 4, 3.9, .05, 'prop', '#e6dcc6'); s.box(-4.16, 0, 3, .06, .8, 1.6, 'prop', '#4a2c17'); [s.box(-4.16, q, 3.9, .06, .7, .6, 'prop', '#1c2328') for q in (-1.15, 1.15)]
    s.box(-8.55, 0, 3.6, .14, 3.2, .9, 'prop', '#a8763f'); [s.lathe([(.0, 0), (.22, .05), (0, .1)], 6, 'prop', '#e0b45a', -8.7, q, 4.0) for q in (-1, 0, 1)]
    s.box(-.2, 0, 4.36, 8.8, 4.9, .08, 'prop', '#ece3cf'); [s.box(-4.2+i*1.0, 0, 4.29, .08, 4.8, .08, 'prop', '#9c6b3a') for i in range(9)]; [s.box(x, 0, 4.45, .05, 4.9, .04, 'prop', '#cfc3a6') for x in (-3, -1.6, -.2, 1.2, 2.6)]
    T([(1.2, 0, 1.6), (2, 0, 12)], .17, '#7a4a28', 6, .08); T([(5.5, .2, 5.4), (-1.8, .2, 12.6)], .1, '#8a5a30', 5, .05); T([(5.2, .2, 5.9), (-1.4, .2, 12.4)], .17, '#efe6d2', 5, .08); T([(2, 0, 11.8), (10.9, 0, 5.4)], .02, '#d8cdb4', 3); T([(2, 0, 11.8), (-8.2, 0, 5.2)], .02, '#d8cdb4', 3)
    for i in range(9): u = (i+.5)/9; s.box(2+8.9*u, 0, 11.7-6.4*u-.12, .1, .1, .12, 'prop', '#ffe2a0')
    s.box(6.2, 0, 2.9, 1, .9, .5, 'prop', '#7a4a28'); s.lathe([(.35, 0), (.35, .12), (.2, .14)], 8, 'prop', '#cdb98a', 5, .6, 2.6); T([(-8.2, 0, 4.4), (-8.7, 0, 7.4)], .04, '#d8d8d8', 4)
    f = [(-8.65-i*.3, .12*sin(i*1.5), 7.3-.02*i) for i in range(7)]; s.loft([[(x, y, z-.95) for x, y, z in f], f], 'prop', '#7a1630', close=False); s.loft([f, [(x, y, z-.95) for x, y, z in f]], 'prop', '#7a1630', close=False); g = [(-8.63, 0), (-8.63-.5, .06)]; [s.box(-8.8, 0, 6.36, .34, .26*q, .92, 'prop', '#f6f2ea') for q in (.4,)]
def yacht(s):
    st = [(-8, 2, 1.7), (-5, 2.2, 1.75), (0, 2.25, 1.9), (4, 1.8, 2.15), (6.6, .95, 2.4), (8.4, .05, 2.6)]; hull(s, st, '#f7f7f5', '#ffffff', '#c9a877')
    body(s, [(-4.6, 1.7, 1.6, 1.5, 2.9), (1.5, 1.6, 1.45, 1.6, 3), (4.4, .95, .7, 1.8, 2.1)], '#1d2a33'); body(s, [(-5.6, 1.85, 1.8, 2.95, 3.12), (1.2, 1.65, 1.5, 3, 3.15)], '#ffffff'); body(s, [(-3.2, 1.2, 1.15, 3.1, 3.9), (.2, 1.1, .9, 3.1, 3.8)], '#26343d'); body(s, [(-4, 1.35, 1.3, 3.95, 4.1), (.1, 1.15, 1, 3.85, 4)], '#ffffff'); s.tube([(-2.5, 0, 4), (-3, 0, 5.4)], .06, 'prop', '#dddddd', 4)
def abra(s):
    st = [(-4, .95, 1.1), (-1.5, 1.15, .85), (1.5, 1.1, .85), (3.2, .6, 1.1), (4.4, .05, 1.5)]; hull(s, st, '#2c2f36', '#b08a4a', '#8a6a48', -.4); s.box(-.8, 0, 2.3, 4.2, 2, .09, 'prop', '#f3ead4')
    for x in (-2.6, 1):
        for k in (-1, 1): s.tube([(x, k*.9, .6), (x, k*.9, 2.3)], .04, 'prop', '#b08a4a', 4)
    for x in (-2, -1, 0): s.box(x, 0, .45, .4, 1.6, .4, 'prop', '#8a1538')
def lamp(s):
    s.lathe([(.18, 0), (.16, .5), (.07, .7), (.06, 4.4), (.1, 4.5)], 6, 'prop', '#2c2b2a')
    for k in (-1, 0, 1): s.lathe([(.06, 0), (.17, .1), (.2, .45), (.06, .6)], 6, 'prop', '#ffe9bd', x=k*.55, z=4.55 + (0 if k else .35)); 
    s.tube([(-.55, 0, 4.5), (0, 0, 4.3), (.55, 0, 4.5)], .04, 'prop', '#2c2b2a', 4)
def umbrella(s):
    s.tube([(0, 0, 0), (0, 0, 2.6)], .035, 'prop', '#c8b48c', 5); s.lathe([(1.6, 2.2), (1.55, 2.3), (0, 2.85)], 8, 'prop', '#f3ead6')
    s.lathe([(.45, .72), (.45, .76), (0, .77)], 8, 'prop', '#6d4a2c')
    for i in range(4): a = i*pi/2+.5; x, y = cos(a)*.9, sin(a)*.9; s.box(x, y, .4, .42, .42, .06, 'prop', '#6b4526', rot=a); s.box(x+cos(a)*.2, y+sin(a)*.2, .4, .05, .42, .5, 'prop', '#6b4526', rot=a); s.box(x, y, 0, .3, .3, .4, 'prop', '#3a2718', rot=a)
def bench(s): s.box(0, 0, .42, 1.8, .5, .06, 'prop', '#2f6fa8'); s.box(0, .26, .45, 1.8, .05, .5, 'prop', '#2f6fa8'); [s.box(x, 0, 0, .08, .5, .42, 'prop', '#2b2b2b') for x in (-.75, .75)]
def gull(s):
    s.loft([[(x, cos(q)*r, sin(q)*r) for q in (i/6*TAU for i in range(6))][::-1] for x, r in ((-.3, .01), (-.1, .09), (.12, .08), (.32, .01))], 'prop', '#f3f3f0')
    for k in (-1, 1): v = [(.12, 0, .03), (.1, k*.42, .08), (-.06, k*.95, .02), (-.1, k*.4, .05), (-.12, 0, .03)]; f = (0, 1, 2, 3, 4); s.mesh(v, [f if k > 0 else f[::-1]], 'prop', ['#e6e8ea', '#d5d9dc', '#33373a', '#d5d9dc', '#e6e8ea']); s.mesh([(a, b, c-.01) for a, b, c in v], [f[::-1] if k > 0 else f], 'prop', '#cfd2d3')
def flamingo(s):
    c = '#eda3a0'; s.rock(0, 0, 1.0, .3, 'prop', c, .7, 1, .05, 1); s.tube([(.22, 0, 1.05), (.45, 0, 1.3), (.3, 0, 1.6), (.42, 0, 1.8), (.55, 0, 1.68)], .05, 'prop', c, 5, .04); s.tube([(.55, 0, 1.7), (.62, 0, 1.55)], .04, 'prop', '#222222', 4, .02)
    for k in (-1, 1): s.tube([(0, k*.06, .85), (.02, k*.06, 0)], .016, 'prop', '#d9807c', 4)
def turtle(s):
    s.rock(0, 0, .16, .48, 'prop', '#6d5a35', .42, 3, .08); s.rock(.56, 0, .14, .13, 'prop', '#9a8a5c', .9, 1, 0, 1)
    for x, k, a in ((.3, 1, .9), (.3, -1, -.9), (-.36, 1, 2.3), (-.36, -1, -2.3)): s.box(x+cos(a)*.2, k*.36+sin(a)*.12, .02, .42, .15, .05, 'prop', '#8a7a4e', rot=a)
def tram(s):
    R = lambda x, k=1: [(x, -1.2*k, .35), (x, -1.25*k, 1.5), (x, -1.1*k, 3.0), (x, -.8*k, 3.3), (x, .8*k, 3.3), (x, 1.1*k, 3.0), (x, 1.25*k, 1.5), (x, 1.2*k, .35)]
    s.loft([R(-10, .75)[::-1], R(-9.2)[::-1], R(9.2)[::-1], R(10, .75)[::-1]], 'prop', '#b5402a'); s.poly(R(10, .75), 'prop', '#1b242b'); s.poly(R(-10, .75)[::-1], 'prop', '#1b242b')
    for k in (-1, 1): [s.box(x, k*1.2, 1.35, 2.6, .12, 1.3, 'prop', '#fff0c8') for x in (-7.4, -4.4, -1.4, 1.6, 4.6, 7.4)]
    s.box(0, 0, .02, 16, 1.8, .4, 'prop', '#222222')
hang = lambda lo, k=.12: (lambda p: np.clip((np.hypot(p[:, 0], p[:, 1]) - .3) * .25, 0, 1) * (p[:, 2] > lo) + .0)
def legs(p): return np.where((p[:, 2] < 1.25) & ~((p[:, 0] > .80) & (p[:, 2] > .95)), np.where((p[:, 0] > 0) == (p[:, 1] > 0), .75, .25), 0) + 0.0
LIST = dict(palm=(palm, hang(6)), tree=(tree, hang(2)), shrub=(shrub, None), mangrove=(mangrove, hang(1)), man=(person(W, W), None), woman=(person('#1a1a1d', '#1a1a1d', skin='#c69a78'), None), guest=(person('#ffffff', '#4a2f1e' if False else None, 'x'), None),
    dhow=(dhow, None), yacht=(yacht, None), abra=(abra, None), lamp=(lamp, None), umbrella=(umbrella, None), bench=(bench, None), gull=(gull, lambda p: np.clip(np.abs(p[:, 1])-.05, 0, 1)), flamingo=(flamingo, None), turtle=(turtle, None), tram=(tram, None))
lamps = lambda p: ((np.abs(p[:, 0]) > 2.24) & (np.abs(p[:, 1]) > .36) & (p[:, 2] > .5) & (p[:, 2] < 1.2)) + 0.0  # only these parts may shine at night, whatever the paint
LIST.update(suv=(movers.suv, lamps), car=(movers.car, lamps), suv_=(movers.far(movers.suv, .24), lamps), car_=(movers.far(movers.car, .24), lamps), tram=(tram, lambda p: np.ones(len(p))), jet=(movers.airliner, None), camel=(movers.camel, legs), rider=(movers.rider, legs))
def build(out):
    for k, (f, w) in LIST.items(): P('p_'+k, f, w, ao=1.2 if k in ('man', 'woman', 'guest') else 3).finish(out)
    js = '// Props made by blender/props.py\n'
    import os
    for k in LIST: p = os.path.join(out, 'p_'+k+'.js'); js += open(p).read(); os.remove(p)
    open(os.path.join(out, 'props.js'), 'w').write(js); print('PROPS', len(js)//1024, 'KB')
