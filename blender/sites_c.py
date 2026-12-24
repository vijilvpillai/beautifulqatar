from sites import *
from sites_b import superell, mullions
MUD = ['#d9bd8f', '#cfae7e', '#e2caa0', '#c9a877']

def mudhouse(s, x, y, w, d, h, rot, c, win=True, arcade=False, tower=False, beams=True, lite=False):
    """plastered house with projecting roof beams, small deep windows and a stepped parapet"""
    s.M = at(x, y, 0, rot); n = max(1, round(w/3.6)); st = w/n; op = {}
    if arcade: op[0] = [arch(-w/2+(i+.5)*st, 0, st-1.0, 3.5, 'round') for i in range(n)]
    else: op[0] = [arch(-w/2+(i+.5)*st, 0, 1.3, 2.4, 'point') for i in range(n) if i % 2 == 0]
    if win and h > 5.5: op[0] += [arch(-w/2+(i+.5)*st, h-3.1, .95, 1.6, 'round', 5) for i in range(n)]
    if win: m = max(1, round(d/4)); op[1] = [rect(-d/2+(i+.5)*d/m, h-2.7, .8, 1.2) for i in range(m)]; op[3] = op[1]
    s.room(0, 0, w, d, 0, h, 'plaster', c, t=.7, para=.9, roof=mix(c, '#8f7a58', .25), openings=op, fill='wood', fcol='#3d2716')
    if beams:
        for i in range(int(w/(1.6 if lite else 1.0))): s.box(-w/2+.5+i*(1.6 if lite else 1.0), -d/2-.32, h-1.35, .16, .75, .16, 'wood', '#5a3d22')
    for i in range(max(2, int(w/3.2))): s.box(-w/2+(i+.5)*w/max(2, int(w/3.2)), -d/2+.2, h, .9, .4, .5, 'plaster', c)
    if tower: s.room(-w/4, 0, 3.4, 3.4, h-.6, 4.2, 'plaster', c, t=.4, para=.5, openings={k: [arch(0, 1.0, 1.4, 2.2, 'round', 5)] for k in range(4)}, fill='paint', fcol='#2c1c10')
    s.M = Matrix()

def fanar(s, x, y, k=1.0):
    """Fanar: spiral minaret of the Islamic Cultural Center, after Samarra"""
    M0 = s.M.copy(); s.M = M0 @ at(x, y, 0, .2, k); s.prism(ell(8, 24), 0, 12, 'punched', '#e2cda6', uv=True, top='#d6c199'); s.box(0, 0, 12, 22, 22, 9, 'plaster', '#e6d2ac'); n = 20; turns = 5.2; N = int(n*turns); z = 21; r = 11.5; R = []
    for i in range(N+1): q = i/n*TAU; rr = r-8.2*i/N; zz = z+i/N*33; R.append([(cos(q)*rr, sin(q)*rr, zz), (cos(q)*rr, sin(q)*rr, zz+5.6), (cos(q)*(rr-.6), sin(q)*(rr-.6), zz+5.6), (cos(q)*(rr-.6), sin(q)*(rr-.6), zz+4.6), (cos(q)*(rr-2.4), sin(q)*(rr-2.4), zz+4.6)])
    s.loft(R, 'plaster', '#ecdab6', close=False); s.lathe([(2.6, 52), (2.6, 58), (2.9, 58.2), (2.9, 59)], 12, 'plaster', '#ecdab6'); s.dome(0, 0, 59, 2.6, 3.4, 'plaster', '#f2e3c4', 12, 'onion', finial='#d9b35c'); s.M = M0

@site
def souq(s):
    """Souq Waqif: one and two storey mud-rendered houses with danchal beams and arcades. Street sizes estimated from photographs; Fanar's height is not published in the sources found, estimated at 60 m."""
    s.tess = 3; s.ao = 6; s.flood = 9; s.meta.update(cam=dict(t=[0, 4, 4], d=44, az=.06, el=.17, min=12, max=95, sh=52, swing=.5, hi=1.0), ground='#cbb287', fog=.0012)
    rn = s.rnd; s.box(0, 20, -.3, 130, 150, .32, 'paving', '#cdbd9d'); ground(s, 700, '#cbb287', 'sand', 14, h=lambda x, y: -.2)
    y = -30
    for i, (d, h) in enumerate(((13, 7.5), (16, 6), (12, 8.6), (18, 6.6), (14, 8))): mudhouse(s, -13, y+d/2, d, 9, h, pi/2, MUD[i % 4], arcade=i % 2 == 1, tower=i in (0, 2)); y += d+.2
    y = -34
    for i, (d, h) in enumerate(((16, 6.2), (12, 8), (18, 5.8), (13, 8.4), (16, 6.6))): mudhouse(s, 13, y+d/2, d, 9, h, -pi/2, MUD[(i+1) % 4], arcade=i % 2 == 0, tower=i in (1, 3)); y += d+.2
    for i in range(14): a = -1 if i % 2 else 1; mudhouse(s, a*(28+rn.random()*22), -26+i*7, 12+rn.random()*5, 9, 5+rn.random()*3.6, rn.choice((0, pi/2, pi, -pi/2)), rn.choice(MUD), lite=True, tower=i % 5 == 0)
    mudhouse(s, -10, 58, 26, 10, 6.5, 0, MUD[2], arcade=True); mudhouse(s, 22, 62, 22, 10, 8, 0, MUD[0], arcade=True, tower=True); fanar(s, 4, 118)
    # goods on the pavement: spice sacks, lanterns, pots, cloth
    cl = ['#c8541d', '#e0a423', '#8b2a1d', '#c9b13a', '#6d7f35', '#a8662d']
    for sg in (-1, 1):
        for i in range(11):
            y = -27+i*5.6
            for k in range(3): x = sg*(7.3-k*.75); s.lathe([(.34, 0), (.40, .35), (.36, .62), (.33, .62)], 8, 'fabric', '#cdb58a', x, y); s.lathe([(.32, .58), (.16, .76), (0, .84)], 8, 'plaster', cl[(i+k) % 6], x, y)
            if i % 3 == 1: s.mesh([(sg*8.2, y-1.6, 3.3), (sg*8.2, y+2.2, 3.3), (sg*5.4, y+2.2, 2.6), (sg*5.4, y-1.6, 2.6)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'fabric', cl[i % 6]); [s.tube([(sg*5.5, y+q, 0), (sg*5.5, y+q, 2.6)], .05, 'wood', '#6d4a2c', 4) for q in (-1.5, 2.1)]
            s.light(sg*7.6, y+1, 3.5, 2.6, '#ffc26a')
    # coloured umbrellas strung over the lane
    um = ['#d23b34', '#2f9c86', '#2d68b8', '#f1efe8', '#7fc3d4', '#49a35a']
    for i in range(12):
        for k in range(4): x, y, z = -5+k*3.3+(i % 2)*1.4, 2+i*2.6, 6.2+sin(i*2+k)*.35; s.lathe([(1.15, 0), (.8, .3), (0, .52)], 8, 'fabric', um[(i*3+k*5) % 6], x, y, z); s.lathe([(0, .49), (.8, .27), (1.15, -.02)], 8, 'fabric', um[(i*3+k*5) % 6], x, y, z)
    for i in range(6): s.tube([(-8.6, 2+i*5.6, 6.9), (8.6, 2+i*5.6, 6.9)], .03, 'metal', '#444444', 3)
    for i in range(6): s.lamp(-3.6 if i % 2 else 3.6, -28+i*11)
    for i in range(6): s.put('umbrella', 2.6*(1 if i % 2 else -1), 40+i*3.6)
    s.walk((-2.5, -32), (-1.5, 10), (-3, 50), n=12); s.walk((2.6, 50), (1.6, 5), (3, -32), n=12); s.walk((5.6, -24), (5.4, 24), n=6); s.walk((-5.6, 26), (-5.6, -22), n=6); s.put('palm', -4, 47); s.put('palm', 9, 50); s.scatter('palm', 10, -60, 70, 60, 92); s.meta['birds'] = 8
    s.skyline(0, 560, 0, 700, 24, 40, 150)

@site
def katara(s):
    """Amphitheatre of about 3,275 sq m for 5,000 people; pigeon towers 15 to 18 m high in published accounts; small mosque in gold tile (pub)."""
    s.tess = 4; s.ao = 9; s.flood = 14; s.meta.update(cam=dict(t=[2, 2, 7], d=98, az=.62, el=.24, min=26, max=230, sh=84), water=dict(z=-1.6), ground='#d6c39c', birds=26, fog=.0008); rn = s.rnd
    s.prism([(-170, -34), (170, -34), (170, 200), (-170, 200)], -6, 0, 'stone', '#d6c5a2', tmat='paving', top='#e0d2b6')
    s.terrain(lambda x, y: -1.9+1.9*smooth(-58, -34, y), 170, 26, 'sand', '#e9d9b6', 1, y=-60, hole=lambda x, y: y > -32 or y < -80)
    # amphitheatre facing the sea
    M = '#f0e8d8'; cx, cy = 8, -2; n = 34
    ar = lambda r, z: [(cx+cos(i/n*pi)*r, cy+sin(i/n*pi)*r, z) for i in range(n+1)]
    rings = []
    for k in range(15): r = 13+k*1.55; rings += [ar(r, .2+k*.52), ar(r, .2+(k+1)*.52)]
    s.loft(rings[::-1], 'stone', M, close=False, sharp=True)
    for a in (.12, .37, .63, .88):
        for k in range(15): q = a*pi; r = 13.4+k*1.55; s.box(cx+cos(q)*r, cy+sin(q)*r, .2+k*.52, 1.5, 1.6, .28, 'stone', '#ddd2bb', rot=q)
    R = 36.6; m = 24
    for i in range(m):
        a, b = i/m*pi, (i+1)/m*pi; p, q = (cx+cos(a)*R, cy+sin(a)*R), (cx+cos(b)*R, cy+sin(b)*R); L = math.dist(p, q); s.wall(p, q, 0, 12.5, 1.2, 'stone', M, [arch(L/2, 0, 3, 5, 'point'), arch(L/2, 7.6, 3, 4, 'point')])
    s.prism([(cx+cos(i/n*pi)*13, cy+sin(i/n*pi)*13) for i in range(n+1)], 0, .22, 'paving', '#e8ddc4'); s.box(cx, -6, 0, 30, 8, 1.1, 'stone', M)
    for sx in (-1, 1): s.box(cx+sx*24.5, cy-1, 0, 25, 2, 9, 'stone', M); s.box(cx+sx*36, cy-1, 0, 4, 4, 14, 'stone', M); s.dome(cx+sx*36, cy-1, 14, 1.9, 2.2, 'stone', M, 12)
    # three pigeon towers
    for x, y, h, r in ((-46, 6, 18, 5.2), (-58, 13, 16, 4.8), (-47, 20, 15, 4.6)):
        c = '#d3a062'; pr = lambda t: r*(1-.10*t-.62*t**3.2); s.lathe([(pr(i/14), h*i/14) for i in range(15)], 24, 'plaster', c, x, y); s.dome(x, y, h, pr(1), .9, 'plaster', c, 16)
        for k in range(9):
            z = h*(.17+k*.082); rr = pr(z/h)
            for j in range(16): q = (j+.5*(k % 2))/16*TAU; s.box(x+cos(q)*(rr-.02), y+sin(q)*(rr-.02), z, .16, .34, .5, 'paint', '#3a2412', rot=q)
            if k % 2 == 0: 
                for j in range(12): q = j/12*TAU; s.tube([(x+cos(q)*(rr-.2), y+sin(q)*(rr-.2), z+.75), (x+cos(q)*(rr+.75), y+sin(q)*(rr+.75), z+.72)], .06, 'wood', '#5d4227', 4)
        s.light(x-2, y-r-1.5, .6, 4, GOLDL)
    # the gold mosque
    s.M = at(62, 8, 0, .1); s.box(0, 0, 0, 13, 10, 6.5, 'gold', '#d8a63c'); s.box(0, 0, 6.5, 13.5, 10.5, .5, 'gold', '#e4bb5c'); s.lathe([(3.2, 7), (3.2, 8.2)], 16, 'gold', '#d8a63c'); s.dome(0, 0, 8.2, 3.3, 3.4, 'gold', '#e4b850', 20, finial='#f0cf7a'); s.poly([(x, -5.03, z) for x, z in arch(0, .1, 2.4, 4.4, 'point')], 'wood', '#4a2f1b')
    for x in (-4.3, 4.3): s.poly([(x+a, -5.03, z) for a, z in arch(0, 1.5, 1.3, 2.8, 'point')], 'glass', '#3a4a50')
    s.box(9.5, -2, 0, 3, 3, 15, 'gold', '#d8a63c'); s.box(9.5, -2, 15, 3.7, 3.7, .5, 'gold', '#e8c266'); s.lathe([(1.1, 15.5), (1.1, 19)], 10, 'gold', '#d8a63c', 9.5, -2); s.dome(9.5, -2, 19, 1.2, 1.8, 'gold', '#e4b850', 12, 'point', finial='#f0cf7a'); s.M = Matrix()
    # the blue mosque, with Ottoman domes
    s.M = at(-92, 34, 0, -.2); B = '#3f7f9b'; s.box(0, 0, 0, 20, 20, 9, 'plaster', '#4b89a6'); s.box(0, 0, 9, 20.6, 20.6, .6, 'plaster', '#e8ddc4'); s.lathe([(7, 9.6), (7, 12)], 24, 'plaster', '#7d4d86'); s.dome(0, 0, 12, 7.2, 6.6, 'plaster', B, 28, finial='#e4b850'); [s.dome(a*7.6, b*7.6, 9.6, 2.2, 2.2, 'plaster', '#7d4d86', 12, finial='#e4b850') for a in (-1, 1) for b in (-1, 1)]; [s.poly([(u+a, -10.03, z) for a, z in arch(0, 1.6, 2, 5, 'point')], 'glass', '#c9b36a') for u in (-6, -2, 2, 6)]; s.lathe([(1.5, 0), (1.3, 8), (1.2, 26), (1.9, 26.6), (1.9, 27.4), (1, 27.5), (.95, 33), (0, 38)], 14, 'plaster', '#4b89a6', 13, -8); s.M = Matrix()
    for i in range(22): a = rn.random(); mudhouse(s, -120+(i % 11)*24+rn.uniform(-3, 3), 62+(i//11)*28+rn.uniform(-3, 3), 15+rn.random()*6, 13, 6+rn.random()*5, rn.choice((0, pi/2)), rn.choice(['#dcae6c', '#e6cfa4', '#d59a55', '#efe0c0']), lite=True, tower=i % 4 == 0)
    s.path([(-160, -28), (160, -28)], 7, 'paving', '#f0e6d0', .08); 
    for i in range(20): s.put('palm', -150+i*16, -22, 0, None, 1.3); i % 2 and s.lamp(-150+i*16, -31)
    for i in range(16): s.put('umbrella', -120+i*16, -46, -1.0)
    s.scatter('tree', 12, -80, 42, 60, 50, 0, None, .9, 1.3)
    s.walk((-150, -28), (150, -28), n=14, z=.1); s.walk((-60, -10), (-36, -2), (-34, 30), n=6, z=.05); s.walk((-20, -14), (40, -14), (66, -6), n=8, z=.05); s.walk((-100, -48, -1), (90, -50, -1), n=7)
    for b in (('dhow', -60, -110, .2, 40), ('dhow', 90, -150, 2.9, 50), ('yacht', 20, -190, .1, 70, 1.4), ('abra', 40, -80, 0, 20)): s.boat(*b)
    s.skyline(330, 260, -.6, 500, 22, 60, 110, 'resid', cols=['#e0cba6', '#d2b48a', '#e8d8b8']); s.skyline(-200, 900, .2, 1000, 34, 80, 200)

@site
def pearl(s):
    """Porto Arabia: a round marina lined with towers of about 20 floors, and Qanat Quartier's painted houses and arched bridge. Sizes estimated from map and photographs."""
    s.tess = 14; s.ao = 16; s.flood = 26; s.meta.update(cam=dict(t=[0, 26, 10], d=172, az=.18, el=.13, min=40, max=420, sh=150, hi=1.0), water=dict(z=-2.2, deep='#0b4d5f', shal='#2fa39c'), ground='#d8c8a6', birds=8, fog=.0006); rn = s.rnd
    n = 36; a0, a1 = -.42, pi+.42; arc = lambda r: [(cos(a0+(a1-a0)*i/n)*r, 20+sin(a0+(a1-a0)*i/n)*r) for i in range(n+1)]
    s.prism(arc(330)+arc(112)[::-1], -7, 0, 'stone', '#d8c8a4', tmat='paving', top='#e6dbc4'); I = arc(113); s.path(I, 1.6, 'stone', '#f3ead6', .3)
    T = ['#e6cfa2', '#dcb98a', '#eadbbb', '#d8ab80']; TL = '#b0603f'
    for i in range(13):
        a = a0+.12+(a1-a0-.24)*i/12; x, y = cos(a)*168, 20+sin(a)*168; h = 62+22*sin(i*2.7)+8*sin(i*5); c = T[i % 4]; s.M = at(x, y, 0, a+pi/2); q = [(-13, -11), (13, -11), (13, 11), (-13, 11)]
        s.prism(q, 0, h*.86, 'punched', c, uv=True, top='#d8c9ab')
        for sx in (-1, 1):
            for sy in (-1, 1): s.prism([(sx*12+u, sy*10+v) for u, v in ((-3.4, -3.4), (3.4, -3.4), (3.4, 3.4), (-3.4, 3.4))], 0, h*.92, 'punched', mix(c, '#ffffff', .18), uv=True, cap=False); s.box(sx*12, sy*10, h*.92, 7.6, 7.6, .8, 'concrete', '#f3ead6'); s.box(sx*12, sy*10, h*.92+.8, 7.4, 7.4, 3.4, 'tile', TL, taper=.05)
        s.box(0, 0, h*.86, 17, 14, h*.10, 'concrete', c); s.box(0, 0, h*.96, 18.4, 15.4, 5, 'tile', TL, taper=.1)
        for z in (.32, .6): s.box(0, 0, h*z, 27.4, 23.4, .9, 'concrete', '#f3ead6')
        s.M = Matrix()
    # low arcade with shops round the quay
    for i in range(22):
        a = a0+.04+(a1-a0-.08)*(i+.5)/22; x, y = cos(a)*137, 20+sin(a)*137; s.M = at(x, y, 0, a-pi/2+pi); c = T[(i*3) % 4]
        s.room(0, 0, 21.5, 13, 0, 9.4, 'plaster', c, t=1, para=.9, roof='#cdbb98', openings={0: [arch(-8.2+k*4.1, 0, 3, 4.6, 'round', 6) for k in range(5)]+[arch(-8.2+k*4.1, 6, 1.5, 2.2, 'round', 5) for k in range(5)]}, fill='glass', fcol='#4a4034')
        s.box(0, -8, 4.9, 21, 3, .2, 'fabric', ['#8a1538', '#f3ead6', '#2f6f8a'][i % 3]); s.light(-5, -7.6, 4, 4, '#ffd08a'); s.light(5, -7.6, 4, 4, '#ffd08a'); s.M = Matrix()
    for i in range(28): a = a0+.05+(a1-a0-.1)*i/27; s.put('palm', cos(a)*121, 20+sin(a)*121, 0, None, 1.4); i % 2 and s.lamp(cos(a)*116.5, 20+sin(a)*116.5)
    for i in range(24): a = a0+.1+(a1-a0-.2)*i/23; s.put('umbrella', cos(a)*126, 20+sin(a)*126)
    # pontoons and yachts
    for k in range(9):
        a = a0+.34+(a1-a0-.68)*k/8; c, d = cos(a), sin(a); s.M = at(0, 20, 0, a); s.box(80, 0, -1.5, 62, 2.4, .5, 'wood', '#b79566'); s.M = Matrix()
        for j in range(6):
            for sg in (-1, 1): r = 58+j*9; o = sg*9.5; s.boat('yacht', c*r-d*o, 20+d*r+c*o, a+pi/2*sg+pi, 0, round(rn.uniform(.8, 1.15), 2))
    for b in (('yacht', 0, 0, .3, 26, 1.2), ('yacht', -30, -90, .1, 60, 1.6), ('abra', 24, 18, 1.2, 14), ('dhow', 90, -120, 2.7, 50, 1.2)): s.boat(*b)
    w = [(cos(a0+.05+(a1-a0-.1)*i/16)*117, 20+sin(a0+.05+(a1-a0-.1)*i/16)*117) for i in range(17)]; s.walk(*w, n=22, z=.05); s.walk(*w[::-1], n=14, z=.05)
    # Qanat Quartier on its own island to the east, with a bridge
    P = ['#e8b1a0', '#f0d98c', '#d97f63', '#f3e6c8', '#a9cbd0', '#e9c27a', '#dfa0a8']
    for sx, y0 in ((172, -140), (222, -140)):
        s.box(sx, y0-6, -7, 30, 128, 7, 'stone', '#dfd0b0', top='#e6dbc4')
        for j in range(8): h = 13+rn.random()*5; c = P[(j*3+(sx > 200)*2) % 7]; s.box(sx, y0-60+j*15.4, 0, 22, 14.6, h, 'plaster', c); s.box(sx, y0-60+j*15.4, h, 23, 15.4, .5, 'plaster', '#f6eedd'); s.box(sx, y0-60+j*15.4, h+.5, 22.6, 15, 2.6, 'tile', TL, taper=.35)
        for j in range(8):
            for f in range(3):
                for u in (-4, 0, 4):
                    for sg in (-1, 1): s.box(sx+sg*11.03, y0-60+j*15.4+u, 2+f*3.9, .16, 1.3, 2.2, 'glass', '#4a5258'); s.box(sx+sg*11.05, y0-60+j*15.4+u-1.05, 2+f*3.9, .12, .6, 2.2, 'wood', '#4f7568'); s.box(sx+sg*11.05, y0-60+j*15.4+u+1.05, 2+f*3.9, .12, .6, 2.2, 'wood', '#4f7568')
    br = [(187+20*t, -146, 5.2*(1-(2*t-1)**2)) for t in [i/12 for i in range(13)]]; s.path([(x, y, z+.9) for x, y, z in br], 6, 'paving', '#efe2c8', 0)
    for y in (-149, -143): s.mesh([p for x, _, z in br for p in ((x, y, max(-3, z-1.4)), (x, y, z+1.9))], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(12)]+[(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(12)], 'plaster', '#d98f74')
    s.skyline(-420, 700, .3, 800, 30, 60, 200); s.skyline(300, 560, -.3, 500, 20, 50, 90, 'resid', cols=T)

@site
def mosque(s):
    """28 large and 65 small domes, one minaret 65 m high (pub). Hall estimated at 155 x 95 m, courtyard in front."""
    s.tess = 7; s.ao = 14; s.flood = 26; s.meta.update(cam=dict(t=[0, -14, 14], d=192, az=.55, el=.23, min=55, max=400, sh=145), ground='#cdb78f', fog=.0006)
    A = '#e6d0a8'; B = '#dcc398'; W, D, H = 150, 78, 17; y0 = 34
    nb = 16; st = W/nb; op = [arch(-W/2+(i+.5)*st, 1.2, 3.2, 8.6, 'point') for i in range(nb) if i not in (7, 8)] + [arch(-W/2+(i+.5)*st, 11.6, 1.6, 2.8, 'point') for i in range(nb) if i not in (7, 8)] + [arch(0, .1, 9, 13, 'point', 10)]
    sd = [arch(-D/2+(i+.5)*D/8, 1.2, 3, 8.6, 'point') for i in range(8)]+[arch(-D/2+(i+.5)*D/8, 11.6, 1.6, 2.8, 'point') for i in range(8)]
    s.room(0, y0, W, D, 0, H, 'stone', A, t=1.6, para=1.4, roof='#d9c6a0', openings={0: op, 1: sd, 2: [o for i, o in enumerate(op[:-1])], 3: sd}, fill='glass', fcol='#5a4a34')
    c = [(-W/2, y0-D/2), (W/2, y0-D/2), (W/2, y0+D/2), (-W/2, y0+D/2)]
    for i in range(4): s.merlons(c[i], c[(i+1) % 4], H, 'stone', A, 1.5, 1.9, .7, 1.1)
    for i in range(nb+1): s.box(-W/2+i*st, y0-D/2-.35, 0, 1.3, .7, H-1, 'stone', B)
    s.wall((-10, y0-D/2-3), (10, y0-D/2-3), 0, 22, 3.4, 'stone', A, [arch(10, .1, 10.5, 15.5, 'point', 10)]); s.merlons((-10, y0-D/2-3), (10, y0-D/2-3), 22, 'stone', A, 1.4, 1.9, .7, 1)
    for i in range(7):
        for j in range(4): x, y = -W/2+(i+.5)*W/7, y0-D/2+(j+.5)*D/4; s.lathe([(7, H-1.4), (7, H+1.6), (6.7, H+1.8)], 24, 'stone', B, x, y); s.dome(x, y, H+1.6, 6.8, 6.6, 'plaster', '#efdfbd', 24, finial='#d6a84a')
    # courtyard with arcades and the 65 small domes
    cw, cd = 118, 62; cy = y0-D/2-cd/2-3
    s.box(0, cy, .02, cw, cd, .2, 'paving', '#f2e8d2'); 
    for i in range(6): s.box(-50+i*20, cy, .2, .8, cd-14, .04, 'paint', '#b89a6a')
    def arc(p, q, k): L = math.dist(p, q); s.wall(p, q, 0, 8, .9, 'stone', A, [arch((i+.5)*L/k, 0, L/k-1.2, 6.2, 'point') for i in range(k)])
    x1, y1 = cw/2, cd/2; q = [(-x1, cy-y1), (x1, cy-y1), (x1, cy+y1), (-x1, cy+y1)]; p = [(-x1+7, cy-y1+7), (x1-7, cy-y1+7), (x1-7, cy+y1), (-x1+7, cy+y1)]
    arc(q[0], q[1], 22); arc(q[1], q[2], 11); arc(q[3], q[0], 11); arc(p[1], p[0], 20); arc(p[2], p[1], 10); arc(p[0], p[3], 10)
    s.box(0, cy-y1+3.5, 8, cw+.6, 7.6, .7, 'stone', B); [s.box(sg*(x1-3.5), cy+3.5, 8, 7.6, cd-7, .7, 'stone', B) for sg in (-1, 1)]
    k = 0
    for i in range(33): s.dome(-x1+3.5+i*(cw-7)/32, cy-y1+3.5, 8.7, 1.65, 1.7, 'plaster', '#efdfbd', 10, m=4); k += 1
    for sg in (-1, 1):
        for i in range(16): s.dome(sg*(x1-3.5), cy-y1+7.2+i*3.4, 8.7, 1.5, 1.6, 'plaster', '#efdfbd', 10, m=4)
    # minaret
    s.M = at(-40, y0-D/2+3, 0); s.box(0, 0, 0, 13, 13, 24, 'stone', A); s.merlons((-6.5, -6.5), (6.5, -6.5), 24, 'stone', A, 1.2, 1.5, .5, .8); s.lathe([(5, 24), (4.6, 26), (4.1, 46), (3.9, 49), (5, 50), (5, 51.4), (4, 51.4), (3.5, 51.6), (3.4, 59)], 24, 'stone', A)
    for i in range(8): a = i/8*TAU; s.box(cos(a)*3.45, sin(a)*3.45, 52.6, .3, 1.1, 4.6, 'paint', '#4a3a28', rot=a)
    s.dome(0, 0, 59, 3.5, 5, 'plaster', '#efdfbd', 20, 'point', finial='#d6a84a'); s.light(0, 0, 52, 10); s.M = Matrix()
    ground(s, 1400, '#cfba92', 'sand', 26); s.box(0, 0, -.2, 230, 210, .24, 'paving', '#e4d8bf'); s.box(0, -120, 0, 230, 34, .1, 'grass', '#7fa052')
    for i in range(30): s.put('palm', -108+(i % 15)*15.4, -112-(i//15)*14, .1, None, 1.5); 
    for i in range(12): s.put('tree', -104, -90+i*15, 0, None, 1.4); s.put('tree', 104, -90+i*15, 0, None, 1.4); s.lamp(-90+i*16.4, -98)
    for i in range(8): s.path([(-60+i*17, -76), (-60+i*17, -100)], 4, 'paving', '#efe4cc', .06)
    s.walk((-10, -98), (-6, -62), (0, -20), n=10, z=.25); s.walk((40, -100), (12, -50), (4, -14), n=8, z=.25); s.walk((-46, -30), (46, -34), n=6, z=.25)
    s.path([(-600, -160), (600, -160)], 18, 'asphalt', '#5a5b5f', .1); s.drive((-560, -164), (560, -164), n=10); s.drive((560, -156), (-560, -156), n=10)
    s.skyline(0, 230, 0, 900, 60, 8, 18, 'resid', depth=200, cols=['#e2cfa8', '#d8c096', '#ece0c6']); s.skyline(480, 820, -.3, 900, 40, 90, 245)

def westbay(s, x0, y0, k=1.0):
    """signature towers of West Bay at their published heights"""
    T = lambda x, y, rot=0: at(x0+x*k, y0+y*k, 0, rot, k); s_ = s
    L = lambda M, r, col, mat='tower', uv=True, n=24, sq=0, rib=0, rot=0: s.lathe(r, n, mat, col, M=M, uv=uv, sq=sq, rib=rib, rot=rot)
    # Doha Tower 238 m
    M = T(0, 0)
    n = 28; pr = [(22.5, 0), (22.5, 60), (22.5, 120), (22.4, 178), (21.6, 188), (19.8, 196), (16.8, 203), (12.6, 209), (7.5, 213), (1, 215)]; v = []; uv = []
    for r, z in pr:
        for i in range(n+1): q = i/n*TAU; v.append((cos(q)*r, sin(q)*r, z)); uv.append((i/n*10, z/14))
    s.mesh(v, [(a*(n+1)+i, a*(n+1)+i+1, (a+1)*(n+1)+i+1, (a+1)*(n+1)+i) for a in range(len(pr)-1) for i in range(n)], 'tri', '#cfcabb', uv, M=M); s.tube([(0, 0, 214), (0, 0, 238)], 1.2, 'metal', '#e6e6e2', 5, .2, M=M)
    # Tornado Tower 195 m
    M = T(66, 34); g = [(19.5+9*((u-.62)/.62)**2, 195*u) for u in [i/14 for i in range(15)]]; L(M, g, '#9fc0d2'); 
    for j in range(12):
        for sg in (1, -1): s.tube([(cos(j/12*TAU+sg*u*1.5)*(19.9+9*((u-.62)/.62)**2), sin(j/12*TAU+sg*u*1.5)*(19.9+9*((u-.62)/.62)**2), 195*u) for u in [i/10 for i in range(11)]], .55, 'metal', '#f0f3f4', 3, M=M)
    s.lathe([(20, 195), (0, 196)], 20, 'metal', '#c9ced0', M=M)
    # Palm Towers 245 m
    for x in (-62, -118): M = T(x, 26, .39); L(M, [(28, 0), (28, 14), (18, 14), (20, 100), (18.5, 180), (15, 212), (11, 220), (4, 238)], '#93bccb', n=20, sq=5); s.tube([(0, 0, 236), (0, 0, 245)], .9, 'metal', '#e6e6e2', 4, .2, M=M)
    # Al Bidda Tower 197 m, twisting
    M = T(124, 10); tri = lambda r, t: [(cos(i/30*TAU+t)*r*(1+.17*cos(3*i/30*TAU)), sin(i/30*TAU+t)*r*(1+.17*cos(3*i/30*TAU))) for i in range(30)]; s.loft([(tri(20.5-2.5*sin(u*pi)+u*1.5, u*1.047), 197*u) for u in [i/16 for i in range(17)]], 'tower', '#8fb4c6', M=M, uv=True); s.loft([(tri(22, 1.047), 197), (tri(20, 1.1), 205)], 'metal', '#c3d3da', M=M, cap=True)
    # World Trade Center 241 m
    M = T(-172, 40); L(M, [(17, 0), (17, 232)], '#86a9bb'); s.lathe([(18, 226), (25, 228), (25, 231), (17, 233), (0, 236)], 24, 'metal', '#e2e6e7', M=M); s.tube([(0, 0, 235), (0, 0, 241)], .8, 'metal', '#eeeeee', 4, M=M); s.loft([(ell(24, 12+3*sin(u*3.14), 30-10*u), 205*u) for u in (0, .3, .6, 1)], 'tower', '#b3cad3', M=T(-172, 30), uv=True, cap=True)
    # stepped sandstone tower with a pointed crown, about 250 m
    M = T(186, 60); [s.prism(ell(8, r, None, .39), a, b, 'punched', '#e2c9a0', uv=True, M=M) for r, a, b in ((24, 0, 60), (21, 60, 165), (17, 165, 212), (13, 212, 230))]; s.lathe([(12, 230), (2, 246), (0, 252)], 8, 'metal', '#b9c2c4', M=M)
    for x, y, w, h, c, m in ((30, -30, 15, 150, '#a9c3cc', 'tower'), (-30, 60, 17, 172, '#8fb0c0', 'tower'), (100, 66, 15, 186, '#d3c6a8', 'tower'), (-92, 74, 16, 160, '#b9c6c8', 'tower'), (156, 14, 14, 132, '#7f9fb0', 'tower'), (220, 20, 15, 118, '#cfc6b2', 'punched'), (-214, 20, 15, 140, '#c3ced0', 'tower'), (-246, 50, 16, 118, '#a3bcc6', 'tower'), (250, 56, 16, 146, '#93b4c2', 'tower'), (-20, 110, 16, 208, '#a8c0ca', 'tower'), (60, 120, 17, 190, '#c9bd9c', 'tower'), (-140, 110, 16, 184, '#86a7b8', 'tower'), (150, 120, 16, 170, '#b9cbd0', 'tower'), (290, 30, 15, 92, '#d9cdb4', 'punched'), (-290, 30, 16, 96, '#d9cdb4', 'punched')):
        M = T(x, y, x*.1); q = [(-w, -w*.8), (w, -w*.8), (w, w*.8), (-w, w*.8)]; s.prism(q, 0, h*.88, m, c, uv=True, M=M); s.prism([(a*.8, b*.8) for a, b in q], h*.88, h, m, c, uv=True, M=M, scale=.7 if int(x) % 3 else .25); s.box(0, 0, 0, w*2.8, w*2.6, 9, 'punched', '#e6dcc6', M=M)

@site
def corniche(s):
    """Seven-kilometre bay walk with West Bay behind: Doha Tower 238 m, Tornado Tower 195 m, Palm Towers 245 m, Al Bidda Tower 197 m, World Trade Center 241 m (pub)."""
    s.tess = 30; s.ao = 40; s.flood = 20; s.meta.update(cam=dict(t=[6, 40, 34], d=250, az=-.10, el=.02, min=90, max=620, sh=190, lo=-.13, swing=.75, sc=[0, 190, 0]), water=dict(z=-2, calm=.22), ground='#cfc0a0', birds=14, fog=.0004)
    westbay(s, 10, 330, 1.0)
    s.box(0, 460, -8, 1500, 460, 8, 'stone', '#d6c7a6', top='#cfc3a6'); s.box(0, 236, 0, 1500, 10, .12, 'paving', '#eee3cb'); s.box(0, 252, 0, 1500, 18, .12, 'grass', '#7fa052'); s.box(0, 272, 0, 1500, 20, .12, 'asphalt', '#5a5b5f')
    for i in range(56): s.put('palm', -385+i*14, 247, 0, None, 1.9)
    for i in range(24): s.light(-385+i*34, 240, 6, 9, '#ffcf87'); s.light(-385+i*34, 266, 7, 9, '#ffbf6a')
    s.drive((-700, 268, .2), (700, 268, .2), n=16, v=15); s.drive((700, 277, .2), (-700, 277, .2), n=16, v=15); s.walk((-380, 235), (380, 235), n=20, z=.15)
    for b in (('dhow', 22, -28, .25, 16, 1.15), ('dhow', -48, 30, 2.8, 30, 1.1), ('dhow', 92, 60, .1, 36, 1.1), ('dhow', -120, 100, .6, 0, 1.1), ('dhow', -96, 108, .5, 0, 1.1), ('dhow', -146, 90, .7, 0, 1.1), ('yacht', 150, 130, 2.9, 60, 1.3), ('abra', 40, 14, .8, 18, 1.2)): s.boat(*b)
    s.skyline(-520, 420, .5, 500, 26, 30, 120); s.skyline(520, 420, -.5, 500, 26, 30, 110, 'resid', cols=['#e6cfa2', '#dcc8a0', '#eadbbb'])

@site
def aspire(s):
    """Park with lawns and a lake below The Torch, 300 m (pub), and the arches of Khalifa Stadium."""
    s.tess = 12; s.ao = 14; s.flood = 700; s.meta.update(cam=dict(t=[10, 40, 40], d=235, az=-.15, el=.07, min=60, max=560, sh=170, lo=-.07), water=dict(z=-1.1, deep='#1c4a44', shal='#4c8f7c', s=460, calm=.18), ground='#7d9a55', birds=14, fog=.0006); rn = s.rnd
    lake = lambda x, y: ((x-0)/72)**2 + ((y+34)/38)**2 + .28*sin(x*.06)*cos(y*.09)
    H = lambda x, y: (-2.6 if lake(x, y) < .85 else -2.6+2.7*smooth(.85, 1.12, lake(x, y))) + (3.2*max(0, fbm(x*.012, y*.012, 7))*smooth(1.6, 3, lake(x, y))*(y < 90)) if lake(x, y) < 40 else 0
    s.terrain(H, 230, 78, 'grass', lambda x, y, z: mix('#c9b98f', mix('#6f9a45', '#8fb35c', .5+.5*fbm(x*.03, y*.03)), smooth(-1.4, -.3, z)), 1.15, y=0)
    s.terrain(lambda x, y: -.3, 1700, 14, 'sand', '#d2bd94', 1.4, hole=lambda x, y: abs(x) < 215 and abs(y) < 215)
    s.M = at(70, 175, 0, .4); torch_tower(s, True); s.prism(ell(24, 38, 35), 0, 8, 'glass', '#6f8b98'); s.prism(ell(24, 40, 37), 8, 9.6, 'concrete', '#eeeae0'); s.M = Matrix()
    # Khalifa Stadium
    cx, cy = -150, 300; s.lathe([(128, 0), (136, 14), (134, 34), (92, 36), (90, 28)], 48, 'concrete', '#efece4', cx, cy)
    for sd in (-1, 1): s.tube([(cx+sd*(118+100*(1-u*u)*.34), cy+u*138, 100*(1-u*u)) for u in [i/14-1 for i in range(29)]], 2.4, 'metal', '#f3f4f4', 6)
    loop = [(cos(i/40*TAU)*(100+8*sin(i*.9)), -34+sin(i/40*TAU)*(62+5*cos(i*.7))) for i in range(40)]; P = [(x, y, max(H(x, y), 0)+.12) for x, y in loop]; s.path(P, 4, 'paving', '#d9c9ab', .05, close=True); s.walk(*(P+P[:1]), n=20, z=.1); s.walk(*(P[::-1]+P[-1:]), n=12)
    # the arched footbridge
    br = [(-46+t*30-15, -34-46+t*92, 1.2+5*(1-(2*t-1)**2)) for t in [i/16 for i in range(17)]]; s.path(br, 3.4, 'wood', '#b08d60', 0); s.path([(a, b, c-.4) for a, b, c in br][::-1], 3.4, 'wood', '#8a6c46', 0)
    for sg in (-1, 1): s.tube([(a+sg*1.6, b-sg*.5, c+1) for a, b, c in br], .09, 'metal', '#f0eee6', 5); [s.tube([(a+sg*1.6, b-sg*.5, c), (a+sg*1.6, b-sg*.5, c+1)], .05, 'metal', '#f0eee6', 4) for a, b, c in br]
    for t in (4, 8, 12): a, b, c = br[t]; s.tube([(a, b, -3), (a, b, c-.3)], .4, 'concrete', '#d8d0c0', 8)
    G = lambda x, y: max(H(x, y), 0); ok = lambda x, y: lake(x, y) > 1.35 and abs(((x/104)**2+((y+34)/64)**2)**.5-1) > .07
    s.scatter('tree', 70, -200, -190, 200, 120, G, ok, 1.1, 2); s.scatter('palm', 34, -190, -180, 190, 130, G, ok, 1.2, 1.7); s.scatter('shrub', 60, -120, -110, 120, 60, G, ok, .8, 1.6)
    for i in range(0, 40, 4): s.lamp(P[i][0]*1.05, P[i][1]*1.05+1.5, G(P[i][0]*1.05, P[i][1]*1.05+1.5))
    for i in range(1, 40, 6): s.put('bench', P[i][0]*1.03, P[i][1]*1.03, P[i][2]-.1, i/40*TAU+pi/2)
    s.fountain(24, -36, -1, 9, .5, 90); s.boat('abra', 0, -26, .5, 16); s.skyline(330, 420, -.4, 500, 14, 12, 40, 'resid')

@site
def wakrah(s):
    """Al Wakrah Old Souq: rebuilt fishing village on the beach. Sizes estimated from photographs."""
    s.tess = 3.5; s.ao = 6; s.flood = 8; s.meta.update(cam=dict(t=[0, 0, 3.2], d=62, az=1.0, el=.17, min=16, max=150, sh=62), water=dict(z=-1.1, deep='#176a74', shal='#5fc0b4', calm=.25), ground='#dcc79c', birds=16, fog=.001); rn = s.rnd
    s.terrain(lambda x, y: -.02-3*smooth(-16, -62, y)*0-3.2*smooth(16, 60, -y)+.12*fbm(x*.15, y*.15), 420, 52, 'sand', lambda x, y, z: mix('#ecd9b0', '#b99c6e', smooth(-.6, -1.6, z)*.9), 1.9)
    s.box(0, -3, -.5, 300, 7, .58, 'paving', '#cfc2a8'); s.box(0, -7, -.6, 300, .7, 1.1, 'stone', '#d8c6a0')
    x = -96
    for i in range(12):
        w = 13+rn.random()*6; mudhouse(s, x+w/2, 9, w, 10, 4.6+rn.random()*3.2, 0, MUD[i % 4], arcade=i % 3 == 1, tower=i in (2, 6, 10)); x += w+(3 if i in (3, 7) else .15)
    for i in range(20): mudhouse(s, -104+(i % 10)*22+rn.uniform(-3, 3), 27+(i//10)*17, 15+rn.random()*4, 11, 4.4+rn.random()*3, rn.choice((0, pi/2, pi)), rn.choice(MUD), lite=True, tower=i % 6 == 1)
    s.M = at(-70, 66); s.box(0, 0, 0, 18, 14, 7, 'plaster', '#efe2c6'); s.dome(0, 0, 7, 4.4, 4, 'plaster', '#f4ead2', 20, finial='#d6a84a'); s.lathe([(1.7, 0), (1.5, 18), (2.2, 18.6), (2.2, 19.4), (1.2, 19.5), (1.1, 24), (0, 27)], 14, 'plaster', '#efe2c6', 11, -5); s.M = Matrix()
    for i in range(15): s.lamp(-92+i*13, -5.4, .08); s.put('umbrella', -86+i*12.4, 1.4, .08)
    for i in range(8): s.put('bench', -80+i*22, -5.6, .08, pi); s.put('palm', -94+i*26, -10.5, 0, None, 1.0)
    for i, x in enumerate((-34, -14, 10, 32)): s.put('dhow', x, -20-(i % 2)*5, .15, [.4, .15, -.3, .2][i], .78)
    for b in (('dhow', -40, -62, .2, 0, .9), ('dhow', 6, -74, 2.9, 24, 1), ('dhow', 52, -58, .5, 0, .85), ('abra', 24, -48, .3, 14)): s.boat(*b)
    for i in range(5): x = -60+i*27; s.tube([(x, -13, 0), (x, -13, 2.4)], .06, 'wood', '#7a5a38', 5); s.tube([(x+5, -13, 0), (x+5, -13, 2.4)], .06, 'wood', '#7a5a38', 5); s.mesh([(x, -13, 2.3), (x+2.5, -13, 1.6), (x+5, -13, 2.3), (x+5, -13, 1.1), (x+2.5, -13, .5), (x, -13, 1.1)], [(0, 1, 4, 5), (1, 2, 3, 4), (5, 4, 1, 0), (4, 3, 2, 1)], 'fabric', '#9fb0a0')
    s.walk((-100, -3), (100, -3), n=22, z=.1); s.walk((-60, -14), (60, -16), n=6, z=0); s.walk((-37.5, 0), (-37.5, 40), n=4); s.light(-37, 6, 3, 4); s.skyline(-260, 300, .2, 400, 16, 10, 30, 'resid')

@site
def film(s):
    """Film City: a mock Bedouin village with a large fort, under wind-cut limestone at Zekreet. No published sizes; estimated."""
    s.tess = 2.8; s.ao = 6; s.flood = 7; s.meta.update(cam=dict(t=[2, 4, 3.2], d=66, az=-.5, el=.2, min=18, max=170, sh=62), ground='#d6c096', relief=1, fog=.0009); rn = s.rnd
    def H(x, y):
        r = math.hypot(x-4, y-2); z = .4*fbm(x*.04, y*.04, 3)*smooth(34, 60, r); d = y-(120+34*fbm(x*.008, .3)); z += 17*smooth(0, 18, d)*(1+.1*fbm(x*.05, y*.05)) + 5*smooth(40, 60, d); q = math.hypot(x+58, y-34); z += 9*max(0, 1-q/24)**1.5; return z-.03
    s.terrain(H, 1000, 74, 'sand', lambda x, y, z: mix(mix('#e4d1a8', '#d2b888', .5+.5*fbm(x*.03, y*.03, 2)), '#f2e9d6', smooth(1.5, 8, z)*.85), 1.9, matfn=lambda x, y: 'rock' if H(x, y) > 2.2 else 'sand')
    # mushroom rock on its cone
    x, y = -58, 34; s.lathe([(5.2, 7), (3.2, 9), (2.3, 11), (2.6, 12.4), (5.4, 13.6), (6.6, 14.8), (6.3, 16.2), (4.4, 17.4), (0, 18)], 18, 'rock', '#ecdfc4', x, y); [s.rock(x+cos(a)*4.4, y+sin(a)*4, 15.2, 2.6, 'rock', '#e6d6b6', .6, i, .5) for i, a in enumerate((0, 1.1, 2.3, 3.4, 4.5, 5.5))]
    c = [(-26, -20), (30, -22), (32, 24), (-24, 26)]
    for i in range(4):
        p, q = c[i], c[(i+1) % 4]; L = math.dist(p, q); s.wall(p, q, 0, 5, .9, 'plaster', MUD[i], [arch(L/2, 0, 3.4, 4.2, 'point')] if i in (0, 1) else []); s.merlons(p, q, 5, 'plaster', MUD[i], .8, .9, .45, .6)
        s.lathe([(3.1, 0), (2.7, 4), (2.6, 8)], 18, 'plaster', MUD[(i+1) % 4], *p); s.ringmerlons(*p, 2.6, 8, 'plaster', MUD[(i+1) % 4], 12, w=.6, h=.9, t=.4, gap=.4); s.disc(*p, 7.4, 2.5, 'plaster', MUD[1], 16)
    for a, (x, y, w, d, h, r, t) in enumerate(((-15, 17, 13, 8, 4.4, 0, 0), (1, 18, 12, 8, 6.4, 0, 1), (17, 17, 14, 8, 4.2, 0, 0), (24, 2, 14, 8, 5, -pi/2, 0), (-18, 1, 13, 8, 4.6, pi/2, 1), (-14, -13, 11, 7, 4, pi, 0), (18, -14, 12, 8, 5.6, pi, 0))): mudhouse(s, x, y, w, d, h, r, MUD[a % 4], tower=bool(t))
    s.lathe([(1.4, 0), (1.4, .9), (1.1, .9), (1.1, .1)], 14, 'stone', '#c9b088', 3, 1); [s.tube([(3+k*1.2, 1, 0), (3+k*1.2, 1, 2.6)], .08, 'wood', '#6d4a2c', 5) for k in (-1, 1)]; s.tube([(1.6, 1, 2.5), (4.4, 1, 2.5)], .08, 'wood', '#6d4a2c', 5)
    for i in range(6): s.put('palm', *((-8, -4), (10, 8), (14, -5), (-9, 9), (38, -26), (-34, -24))[i], 0, None, 1.05)
    s.scatter('shrub', 60, -90, -80, 90, 60, H, lambda x, y: not (-30 < x < 36 and -26 < y < 30), .4, .9, '#c9bf97')
    for _ in range(120): x, y = rn.uniform(-90, 90), rn.uniform(-70, 80); not (-30 < x < 36 and -26 < y < 30) and s.rock(x, y, H(x, y), rn.uniform(.1, .5), 'rock', '#dcc9a2', .6, rn.random()*60, n=1)
    s.path([(2, -20), (4, -40), (24, -70), (90, -120)], 4.5, 'sand', '#eedfba', .1); s.put('suv', 12, -42, 0, 1.2); s.put('suv', 17, -46, 0, 1.0); s.walk((3, -36), (2, -16), (0, 6), n=5, z=.1); s.walk((-8, 4), (14, 2), n=3); s.put('camel', -40, -30, H(-40, -30), .4); s.put('camel', -44, -26, H(-44, -26), .9)
    for x, y in ((-3, -23), (7, -23), (0, 11), (-10, 0)): s.light(x, y, 1, 4, GOLDL)

def barchan(x, y, cx, cy, h, w, wind=0):
    """crescent dune: gentle windward slope, slip face at the angle of repose, horns pointing down wind"""
    c, d = cos(wind), sin(wind); u = ((x-cx)*c+(y-cy)*d)/w; v = (-(x-cx)*d+(y-cy)*c)/w; e = 1-(v/1.25)**2
    if e <= 0: return 0
    crest = .18+.95*v*v; hh = h*e**1.15; back = -1.35+.55*v*v
    if u < crest: t = (u-back)/(crest-back); return hh*smooth(0, 1, t)**.92 if t > 0 else 0
    return max(0, hh-(u-crest)*w*.62)
@site
def dunes(s):
    """Singing Sand Dunes: crescent (barchan) dunes; visitor accounts give about 45 m, unverified. Slip faces stand near 32 degrees."""
    s.tess = 99; s.ao = 20; s.flood = 1; s.aomin = .55; s.meta.update(cam=dict(t=[14, 0, 11], d=150, az=.75, el=.15, min=30, max=360, sh=150), ground='#dba66a', relief=1, fog=.0007, near=1)
    D = [(0, 0, 32, 68, .0), (120, 96, 22, 48, .15), (-110, 120, 26, 56, -.1), (60, -130, 15, 36, .1), (260, -20, 24, 52, 0), (-240, -60, 18, 44, .1), (180, 260, 30, 70, 0), (-60, 300, 26, 64, .1), (-330, 160, 26, 60, 0)]
    H = lambda x, y: max(max(barchan(x, y, *d) for d in D), 0)+.5*fbm(x*.02, y*.02, 5)-.03+.10*sin((x+.3*y)*.9+3*fbm(x*.05, y*.05))*0
    s.terrain(H, 1500, 132, 'sand', lambda x, y, z: mix(mix('#cdb58b', '#d9c199', .5+.5*fbm(x*.03, y*.03, 4)), '#e6a765', smooth(.6, 3.5, z)), 2.0)
    s.scatter('shrub', 50, -150, -150, 190, 150, H, lambda x, y: H(x, y) < .7, .5, 1.1, '#c9bf90'); s.walk(*[(x, y, H(x, y)) for x, y in ((-60, -6), (-30, -3), (-8, 0), (6, 0), (12, 14), (18, 28))], n=5)
    s.walk(*[(x, y, H(x, y)) for x, y in ((70, 6), (50, 4), (36, 2), (26, 0))], n=3); t = [(x, y) for x, y in ((130, -60), (90, -40), (70, 6), (66, 40), (110, 50))]; s.path([(x, y, H(x, y)) for x, y in t], 2.6, 'sand', '#d9c39a', .06)
    for x, y, r in ((78, -14, .4), (84, -6, .6), (88, -24, .2)): s.put('suv', x, y, H(x, y), r)
    P = [(x, y, H(x, y)) for x, y in ((60, -64), (96, -20), (100, 30), (70, 70), (40, 62))]; s.drive(*P, n=2, kind='camel', v=1.4, z=0); s.meta['birds'] = 3

@site
def inland(s):
    """Khor Al Adaid: tall dunes meeting a tidal lagoon. Dune height estimated at 40 m; no survey figure found."""
    s.tess = 99; s.ao = 20; s.flood = 1; s.aomin = .55; s.meta.update(cam=dict(t=[-6, 0, 12], d=170, az=.95, el=.16, min=40, max=420, sh=170), water=dict(z=-1, deep='#0d4f66', shal='#3fa9a6', calm=.2), ground='#e2c496', relief=1, birds=10, fog=.0006, near=1)
    shore = lambda y: 26+22*sin(y*.018+.4)+10*sin(y*.047)
    def H(x, y):
        d = x-shore(y); r = 40*math.exp(-((d+46)/34)**2)*(.72+.28*sin(y*.021+1)) if d < -46 else 40*(.72+.28*sin(y*.021+1))*max(0, 1-(d+46)/(62))
        z = r+12*max(0, fbm(x*.009, y*.009, 3))*smooth(80, 190, -d)
        far = 24*smooth(430, 560, d)*(.6+.5*fbm(x*.006, y*.006, 8)); return z+far-4.5*smooth(0, 40, d)*(1-smooth(380, 470, d))+.2*fbm(x*.05, y*.05)
    s.terrain(H, 1500, 124, 'sand', lambda x, y, z: mix(mix('#ecd6ac', '#dcb981', .5+.5*fbm(x*.02, y*.02, 6)), '#a88a62', smooth(.1, -1.2, z)), 1.9)
    P = lambda *a: [(x, y, H(x, y)) for x, y in a]; s.drive(*P((-120, -110), (-60, -50), (-34, -10), (-6, 24), (-4, 60), (-40, 90)), n=3, kind='suv', v=9, z=.1); s.walk(*P((8, -30), (0, 0), (4, 30)), n=5)
    # camp on the shore
    for i, (x, y) in enumerate(((-2, -58), (4, -70), (-6, -82))):
        z = max(0, H(x, y)); s.M = at(x, y, z, .3+i*.2); s.mesh([(-5, -3, 0), (5, -3, 0), (5, 3, 0), (-5, 3, 0), (-4, 0, 3), (4, 0, 3)], [(0, 1, 5, 4), (2, 3, 4, 5), (4, 5, 1, 0), (5, 4, 3, 2)], 'fabric', '#3b2c27'); s.mesh([(-5, -3.02, .5), (5, -3.02, .5), (4.9, -2.9, .9), (-4.9, -2.9, .9)], [(0, 1, 2, 3)], 'fabric', '#f3ead8'); s.M = Matrix(); s.light(x+3, y+4, z+.6, 4, '#ff9d4a')
    for x, y, r in ((6, -46, .8), (-10, -44, 1.2), (12, 6, .4)): s.put('suv', x, y, H(x, y), r)
    for x, y, r in ((10, 52, .4), (6, 58, 1.1), (14, 60, 2)): s.put('camel', x, y, H(x, y), r)
