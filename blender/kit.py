"""Modelling kit for the 3D tourist sites. Runs inside Blender (see build.py). Units are metres, z is up, y is north.
A Site collects faces per material; finish() joins them, subdivides, bakes ambient occlusion with Cycles and packs the result."""
import bpy, bmesh, math, json, zlib, base64, struct, os, random
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.geometry import tessellate_polygon
TAU = math.pi * 2
sin, cos, pi = math.sin, math.cos, math.pi

# name: metres covered by one texture tile (0 = no texture), share of the evening floodlight it catches
MATS = dict(plaster=(4, 1), stone=(3.2, 1), concrete=(5, .8), sand=(7, 0), rock=(9, .25), paving=(2.4, .12), asphalt=(4, .06), grass=(4, .05),
            wood=(2, .6), metal=(4, .5), tile=(2, .3), fabric=(3, .8), corten=(5, .5), tower=(36, .0), punched=(21, .15), tri=(1, .35), paint=(0, .6),
            gold=(0, .3), glass=(0, 0), bulb=(0, 0), leaf=(0, .15), prop=(0, 0), screen=(0, 0))

def rgb(h):
    if not isinstance(h, str): return h
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
def mix(a, b, t): a, b = rgb(a), rgb(b); return tuple(x + (y - x) * t for x, y in zip(a, b))
def lerp(tab, t):
    for (a, b), (c, d) in zip(tab, tab[1:]):
        if t <= c: k = max(0, (t - a) / (c - a)); return b + (d - b) * k
    return tab[-1][1]
def smooth(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def fbm(x, y, z=0, o=4): return noise.fractal(Vector((x, y, z)), 1.0, 2.0, o)
def ell(n, rx, ry=None, rot=0, sq=0):
    ry = rx if ry is None else ry; out = []
    for i in range(n):
        q = i / n * TAU + rot; c, s = cos(q), sin(q)
        e = (abs(c) ** sq + abs(s) ** sq) ** (-1 / sq) if sq else 1
        out.append((c * rx * e, s * ry * e))
    return out
def rect(x, y, w, h): return [(x - w/2, y), (x + w/2, y), (x + w/2, y + h), (x - w/2, y + h)]
def arch(x, y, w, h, kind='round', n=8):
    """opening outline: centre x, sill y, width, total height"""
    r = w / 2; pts = [(x - r, y), (x + r, y)]
    if kind == 'round':
        pts += [(x + cos(i / n * pi) * r, y + h - r + sin(i / n * pi) * r) for i in range(n + 1)]
    else:  # pointed: two arcs centred on the opposite quarter points
        R = w * .82; a = math.acos((R - r) / R); top = R * sin(a); s = y + h - top; m = max(2, n // 2)
        pts += [(x + r - R + cos(i / m * a) * R, s + sin(i / m * a) * R) for i in range(m + 1)]
        pts += [(x - r + R - cos((m - 1 - i) / m * a) * R, s + sin((m - 1 - i) / m * a) * R) for i in range(m)]
    return pts
def turn(pts, a, dx=0, dy=0): c, s = cos(a), sin(a); return [(x*c - y*s + dx, x*s + y*c + dy) for x, y in pts]
def at(x=0, y=0, z=0, rot=0, scale=1): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(scale, 4)

class Site:
    def __init__(s, id, **meta):
        s.id = id; s.V = []; s.F = []; s.G = []; s.M = Matrix(); s.rnd = random.Random(id)
        s.tess = 8; s.ao = 14; s.flood = 14; s.aomin = .28
        s.meta = dict(inst={}, walk=[], drive=[], boats=[], lights=[], fountains=[], flags=[], birds=0, water=None, ground='#d9c39a'); s.meta.update(meta)
    # ---- raw input
    def mesh(s, verts, faces, mat, col, uv=None, M=None):
        """uv: one (u,v) in metres per vertex, or None for box projection"""
        T = s.M @ M if M is not None else s.M; o = len(s.V); s.V += [tuple(T @ Vector(v)) for v in verts]
        s.G += [len(s.F)]; flip = T.determinant() < 0; per = isinstance(col, list); c = None if per else rgb(col)
        for f in faces:
            f = list(f); f = f[::-1] if flip else f
            s.F.append(([o + i for i in f], mat, [rgb(col[i]) for i in f] if per else c, [uv[i] for i in f] if uv else None))
    def quad(s, a, b, c, d, mat, col, uv=None): s.mesh([a, b, c, d], [(0, 1, 2, 3)], mat, col, uv)
    # ---- solids
    def box(s, x, y, z, w, d, h, mat, col, rot=0, top=None, bevel=0, taper=1, M=None):
        """x, y centre; z underside"""
        a, b = w/2, d/2; T = at(x, y, z, rot); T = M @ T if M is not None else T
        if bevel:
            e = bevel; r = [(-a+e, -b), (a-e, -b), (a, -b+e), (a, b-e), (a-e, b), (-a+e, b), (-a, b-e), (-a, -b+e)]
            s.prism(r, 0, h - e, mat, col, M=T, cap=False)
            r2 = [(p[0]*(a-e)/a, p[1]*(b-e)/b) for p in r]; n = 8
            s.mesh([(*p, h-e) for p in r] + [(*p, h) for p in r2], [(i, (i+1)%n, n+(i+1)%n, n+i) for i in range(n)] + [tuple(range(n, 2*n))], mat, top or col, M=T); return
        t = taper; v = [(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a*t,-b*t,h),(a*t,-b*t,h),(a*t,b*t,h),(-a*t,b*t,h)]
        s.mesh(v, [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], mat, col, M=T); s.mesh(v, [(4,5,6,7)] + ([(3,2,1,0)] if z > 2.4 and w*d > 1.5 else []), mat, top or col, M=T)  # undersides only where they can be seen
    def prism(s, ring, z0, z1, mat, col, top=None, cap=True, M=None, scale=1, tmat=None, uv=False):
        """ring runs counter-clockwise; uv=True wraps a facade texture round it"""
        n = len(ring); cx = sum(p[0] for p in ring)/n; cy = sum(p[1] for p in ring)/n
        r2 = [((p[0]-cx)*scale+cx, (p[1]-cy)*scale+cy) for p in ring]
        if uv: s.loft([(ring, z0), (r2, z1)], mat, col, M=M, uv=True, sharp=True)
        else: s.mesh([(*p, z0) for p in ring] + [(*p, z1) for p in r2], [(i, (i+1)%n, n+(i+1)%n, n+i) for i in range(n)], mat, col, M=M)
        if cap: s.poly([(*p, z1) for p in r2], tmat or ('concrete' if uv else mat), top or col, M=M)
    def poly(s, pts, mat, col, holes=(), M=None):
        """flat polygon with holes"""
        loops = [list(pts)] + [list(h) for h in holes]; tri = tessellate_polygon([[Vector(p) for p in l] for l in loops]); v = [p for l in loops for p in l]
        nn = Vector()
        for i, p in enumerate(pts): q = pts[(i+1) % len(pts)]; nn += Vector(p).cross(Vector(q))
        out = []
        for t in tri:
            a, b, c = (Vector(v[i]) for i in t); m = (b-a).cross(c-a)
            if m.length > 1e-9: out.append(t if m.dot(nn) > 0 else t[::-1])
        s.mesh(v, out, mat, col, M=M)
    def loft(s, rings, mat, col, M=None, uv=False, sharp=False, close=True, cap=False, colors=None):
        """rings: [(points, z)] or [3d points]; same count each"""
        R = [[(*p, r[1]) for p in r[0]] if isinstance(r, tuple) else r for r in rings]; n = len(R[0]); m = n if close else n - 1
        if uv or sharp:
            v = []; f = []; U = []; big = max(R, key=lambda r: sum((Vector(r[i]) - Vector(r[i-1])).length for i in range(n))); L = [0]
            for i in range(n): L.append(L[-1] + (Vector(big[(i+1) % n]) - Vector(big[i])).length)
            for a, b in zip(R, R[1:]):
                if sharp:
                    for i in range(m): j = (i+1) % n; o = len(v); v += [a[i], a[j], b[j], b[i]]; U += [(L[i], a[i][2]), (L[i+1], a[j][2]), (L[i+1], b[j][2]), (L[i], b[i][2])]; f.append((o, o+1, o+2, o+3))
            if not sharp:
                w = n + 1 if close else n
                for r in R: v += [r[i % n] for i in range(w)]; U += [(L[i], r[i % n][2]) for i in range(w)]
                f = [(k*w+i, k*w+i+1, (k+1)*w+i+1, (k+1)*w+i) for k in range(len(R)-1) for i in range(w-1)]
            s.mesh(v, f, mat, col, U if uv else None, M=M)
        else:
            v = [p for r in R for p in r]; c = [colors[k] for k in range(len(R)) for _ in range(n)] if colors else col
            s.mesh(v, [(k*n+i, k*n+(i+1)%n, (k+1)*n+(i+1)%n, (k+1)*n+i) for k in range(len(R)-1) for i in range(m)], mat, c, M=M)
        if cap: s.poly(R[-1], mat, colors[-1] if colors else (col if not isinstance(col, list) else col[-1]), M=M)
    def lathe(s, prof, n, mat, col, x=0, y=0, z=0, M=None, rib=0, sq=0, rot=0, uv=False):
        """prof: [(radius, height)] from the ground up; rib: depth of melon ribs"""
        T = at(x, y, z, rot); T = M @ T if M is not None else T; rings = []
        for r, h in prof:
            ring = ell(n, max(r, .001), sq=sq)
            if rib: ring = [(p[0]*(1-rib*(i%2)), p[1]*(1-rib*(i%2))) for i, p in enumerate(ring)]
            rings.append((ring, h))
        s.loft(rings, mat, col, M=T, uv=uv)
    def dome(s, x, y, z, r, h, mat, col, n=20, kind='round', rib=0, m=6, finial=None, M=None):
        if kind == 'round': p = [(r*cos(i/m*pi/2), h*sin(i/m*pi/2)) for i in range(m+1)]
        elif kind == 'onion': p = [(r*lerp([(0,.86),(.12,1),(.35,1.0),(.6,.74),(.8,.38),(.92,.13),(1,0)], i/m), h*i/m) for i in range(m+1)]
        else: p = [(r*(1-(i/m)**2.3), h*(i/m)**.8) for i in range(m+1)]
        s.lathe(p, n, mat, col, x, y, z, rib=rib, M=M)
        if finial: s.lathe([(r*.05, 0), (r*.05, r*.12), (r*.11, r*.2), (r*.04, r*.3), (r*.07, r*.37), (0, r*.6)], 6, 'gold', finial, x, y, z + h - r*.03, M=M)
    def tube(s, pts, r, mat, col, n=6, r1=None, M=None, cap=False):
        P = [Vector(p) for p in pts]; k = len(P); rings = []; up = None
        for i, p in enumerate(P):
            d = (P[min(i+1, k-1)] - P[max(i-1, 0)]).normalized()
            if up is None: up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))
            u = d.cross(up).normalized(); w = u.cross(d); up = w; q = r if r1 is None else r + (r1 - r) * i / (k-1)
            rings.append([tuple(p + u*(cos(-j/n*TAU)*q) + w*(sin(-j/n*TAU)*q)) for j in range(n)])
        rings = [x[::-1] for x in rings]; s.loft(rings, mat, col, M=M)
        if cap: s.poly(rings[-1], mat, col, M=M); s.poly(rings[0][::-1], mat, col, M=M)
    def wall(s, a, b, z, h, t, mat, col, holes=(), fill=None, fcol='#2a2f33', depth=.6, back=True, rcol=None, top=True, uoff=None):
        """wall from a to b, outside on its right-hand side. holes: outlines in (metres from a, height). fill: material set into the openings"""
        A, B = Vector((*a, z)), Vector((*b, z)); L = (B-A).length; e = (B-A).normalized(); n = Vector((e.y, -e.x, 0)); up = Vector((0, 0, 1))
        P = lambda u, v, d: tuple(A + e*u + up*v - n*d)
        out = [(0, 0), (L, 0), (L, h), (0, h)]; H = [[(u, max(v, .015)) for u, v in q] for q in holes]
        s.poly([P(u, v, 0) for u, v in out], mat, col, [[P(u, v, 0) for u, v in q] for q in H])
        if back: s.poly([P(u, v, t) for u, v in out[::-1]], mat, col, [[P(u, v, t) for u, v in q[::-1]] for q in H])
        for q in H:
            q = q if sum(q[i][0]*q[(i+1) % len(q)][1]-q[(i+1) % len(q)][0]*q[i][1] for i in range(len(q))) < 0 else q[::-1]  # reveals face into the opening
            k = len(q); s.mesh([P(u, v, 0) for u, v in q] + [P(u, v, t) for u, v in q], [(i, k+i, k+(i+1)%k, (i+1)%k) for i in range(k)], mat, rcol or col)
            if fill: s.poly([P(u, v, t*depth) for u, v in q], fill, fcol)
        if top: s.mesh([P(0, h, 0), P(L, h, 0), P(L, h, t), P(0, h, t)], [(0, 1, 2, 3)], mat, col)
        if back: s.mesh([P(0,0,0), P(0,h,0), P(0,h,t), P(0,0,t), P(L,0,0), P(L,h,0), P(L,h,t), P(L,0,t)], [(0,1,2,3), (4,7,6,5)], mat, col)
    def room(s, x, y, w, d, z, h, mat, col, rot=0, t=.8, roof=None, para=0, openings=None, fill=None, fcol='#2a2f33', rmat=None):
        """four walls and a flat roof set below a parapet. openings: {side: [outlines]}, side 0 south, 1 east, 2 north, 3 west; outlines measured from the wall's centre"""
        a, b = w/2, d/2; c = turn([(-a, -b), (a, -b), (a, b), (-a, b)], rot, x, y)
        for i in range(4):
            L = w if i % 2 == 0 else d; o = [[(u + L/2, v) for u, v in q] for q in (openings or {}).get(i, [])]
            s.wall(c[i], c[(i+1) % 4], z, h, t, mat, col, o, fill, fcol, back=para > 0, top=para > 0)
        k = h - para; s.poly([(*p, z + k) for p in c], rmat or mat, roof or col)
    def merlons(s, a, b, z, mat, col, w=.7, h=.9, t=.45, gap=.45, kind='step'):
        """battlements between two points"""
        A, B = Vector((*a, z)), Vector((*b, z)); L = (B-A).length; e = (B-A).normalized(); n = Vector((e.y, -e.x, 0)); k = max(1, round((L+gap)/(w+gap))); st = L / k
        for i in range(k):
            c = (i + .5) * st; r = w * st / (w + gap) / 2
            if kind == 'step': q = [(-r, 0), (r, 0), (r, h*.45), (r*.45, h*.8), (0, h), (-r*.45, h*.8), (-r, h*.45)]
            elif kind == 'point': q = [(-r, 0), (r, 0), (r, h*.5), (0, h), (-r, h*.5)]
            else: q = [(-r, 0), (r, 0), (r, h), (-r, h)]
            f = [tuple(A + e*(c+u) + Vector((0, 0, v)) + n*0) for u, v in q]; g = [tuple(Vector(p) - n*t) for p in f]; m = len(q)
            s.mesh(f + g, [tuple(range(m)), tuple(range(2*m-1, m-1, -1))] + [(i, m+i, m+(i+1)%m, (i+1)%m) for i in range(1, m)], mat, col)
    def ringmerlons(s, x, y, r, z, mat, col, n=16, **k):
        p = [(x + cos(i/n*TAU)*r, y + sin(i/n*TAU)*r) for i in range(n)]
        for i in range(n): s.merlons(p[i], p[(i+1) % n], z, mat, col, **k)
    def terrain(s, h, R, n, mat, col, warp=1.8, x=0, y=0, matfn=None, hole=None, scale=(1, 1)):
        """height field, finer in the middle. h(x, y) -> z; col: colour or fn(x, y, z)"""
        g = [math.copysign(abs(t) ** warp, t) * R for t in (i / n * 2 - 1 for i in range(n + 1))]; V = [(x+a*scale[0], y+b*scale[1], 0) for b in g for a in g]; V = [(a, b, h(a, b)) for a, b, _ in V]
        C = [col(*v) for v in V] if callable(col) else [rgb(col)] * len(V); by = {}
        for j in range(n):
            for i in range(n):
                a = j*(n+1)+i; f = (a, a+1, a+n+2, a+n+1); cx = (V[f[0]][0]+V[f[2]][0])/2; cy = (V[f[0]][1]+V[f[2]][1])/2
                if hole and hole(cx, cy): continue
                by.setdefault(matfn(cx, cy) if matfn else mat, []).append(f)
        for m, f in by.items():
            u = {k: i for i, k in enumerate(dict.fromkeys(q for g2 in f for q in g2))}; s.mesh([V[k] for k in u], [tuple(u[q] for q in g2) for g2 in f], m, [C[k] for k in u])
    def path(s, pts, w, mat, col, z=.06, edge=None, close=False):
        """flat strip along points (x, y) or (x, y, z)"""
        P = [Vector((p[0], p[1], (p[2] if len(p) > 2 else 0) + z)) for p in pts]; k = len(P); L = []; R = []
        for i, p in enumerate(P):
            d = (P[(i+1) % k if close else min(i+1, k-1)] - P[i-1 if close else max(i-1, 0)]); d.z = 0; d.normalize(); m = Vector((-d.y, d.x, 0)) * w / 2; L.append(tuple(p+m)); R.append(tuple(p-m))
        n = k if close else k-1
        s.mesh(L + R, [(k+i, k+(i+1)%k, (i+1)%k, i) for i in range(n)], mat, col)
        if edge:
            for S, sg in ((L, 1), (R, -1)):
                for i in range(n):
                    a, b = S[i], S[(i+1)%k]; d = (Vector(b)-Vector(a)); 
                    if d.length > .01: s.box((a[0]+b[0])/2, (a[1]+b[1])/2, min(a[2], b[2])-.06, d.length+.05, .3, .2, 'concrete', edge, rot=math.atan2(d.y, d.x))
    def rock(s, x, y, z, r, mat, col, sq=.6, seed=0, rough=.35, n=2, fn=None):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); v = []
        for q in bm.verts:
            p = q.co.copy(); k = 1 + rough * fbm(p.x*1.3+seed*7.1, p.y*1.3, p.z*1.3+seed); p *= k; p.z *= sq
            v.append((x+p.x*r, y+p.y*r, z+p.z*r))
        bm.verts.index_update(); f = [[q.index for q in t.verts] for t in bm.faces]; bm.free(); s.mesh(v, f, mat, col)
    def disc(s, x, y, z, r, mat, col, n=32, ry=None): s.poly([(x+a, y+b, z) for a, b in ell(n, r, ry)], mat, col)
    # ---- set dressing: things the viewer draws many times
    def put(s, kind, x, y, z=0, rot=None, scale=1, col=None):
        p = s.M @ Vector((x, y, z)); rot = s.rnd.random()*TAU if rot is None else rot + s.M.to_euler().z
        s.meta['inst'].setdefault(kind, []).append([round(p.x, 2), round(p.y, 2), round(p.z, 2), round(rot, 2), round(scale, 2)] + ([col] if col else []))
    def light(s, x, y, z, size=1.2, col='#ffcf87'): p = s.M @ Vector((x, y, z)); s.meta['lights'].append([round(p.x, 1), round(p.y, 1), round(p.z, 1), size, col])
    def lamp(s, x, y, z=0, rot=0): s.put('lamp', x, y, z, rot); s.light(x, y, z + 5.1, 2.2)
    def walk(s, *pts, n=4, z=0): s.meta['walk'].append(dict(p=[[round(c, 1) for c in (s.M @ Vector((p[0], p[1], p[2] if len(p) > 2 else z)))] for p in pts], n=n))
    def drive(s, *pts, n=5, z=.1, kind='car', v=12): s.meta['drive'].append(dict(p=[[round(c, 1) for c in (s.M @ Vector((p[0], p[1], p[2] if len(p) > 2 else z)))] for p in pts], n=n, k=kind, v=v))
    def boat(s, kind, x, y, rot=0, go=0, scale=1): s.meta['boats'].append([kind, round(x, 1), round(y, 1), round(rot, 2), go, scale])
    def flag(s, x, y, z, h=8): s.tube([(x, y, z), (x, y, z+h)], .07, 'metal', '#d8d8d8', 5, .05); s.meta['flags'].append([round(x, 2), round(y, 2), round(z+h, 2), round(h*.36, 2)])
    def fountain(s, x, y, z, h, r=.5, n=60): s.meta['fountains'].append([round(x, 2), round(y, 2), round(z, 2), h, r, n])
    def scatter(s, kind, n, x0, y0, x1, y1, z=0, ok=None, s0=.8, s1=1.2, col=None):
        for _ in range(n):
            x, y = s.rnd.uniform(x0, x1), s.rnd.uniform(y0, y1)
            if ok is None or ok(x, y): s.put(kind, x, y, z(x, y) if callable(z) else z, None, s.rnd.uniform(s0, s1), col)
    def skyline(s, cx, cy, ang, w, n, hmin, hmax, style='mix', z=0, depth=120, cols=None):
        """distant towers in a row, w metres wide, centred on cx, cy and facing ang"""
        for i in range(n):
            u = (i + s.rnd.random()) / n - .5; d = s.rnd.random() * depth; x = cx + cos(ang)*u*w - sin(ang)*d; y = cy + sin(ang)*u*w + cos(ang)*d
            H = hmin + (hmax-hmin) * s.rnd.random()**1.5 * (1 - abs(u)*.9); r = s.rnd.uniform(11, 19); c = s.rnd.choice(cols or ['#8fb0c0', '#b9c6c8', '#7b9aab', '#cfc6b2', '#a5b7bd', '#d9d3c5'])
            k = s.rnd.random(); rot = s.rnd.random()*1.5
            if k < .3: q = ell(12, r, sq=0)
            else: q = turn([(-r, -r*.8), (r, -r*.8), (r, r*.8), (-r, r*.8)], rot)
            M = Matrix.Translation((x, y, z)); m = 'tower' if style != 'resid' else 'punched'
            if k < .45: s.prism(q, 0, H, m, c, M=M, uv=True, scale=.99)
            else:
                s.prism(q, 0, H*.82, m, c, M=M, uv=True); s.prism([(a*.72, b*.72) for a, b in q], H*.82, H, m, c, M=M, uv=True, scale=.9 if k < .8 else .3)
            if k > .85: s.tube([(x, y, z+H), (x, y, z+H*1.13)], .8, 'metal', '#dddddd', 4, .2)
    # ---- no two surfaces in one plane
    def unstack(s, gap=None):
        """Faces of different parts that lie in the same plane and overlap make the picture flicker, because the graphics card cannot tell which is in front.
        The later part is moved out a little, whole vertices at a time so that nothing cracks. Returns how many faces were moved"""
        gap = gap or max(.012, s.meta.get('cam', {}).get('d', 40)*.00022); part = np.zeros(len(s.F), np.int32); part[[g for g in s.G if g < len(s.F)]] = 1; part = np.cumsum(part); planes = {}
        for i, (idx, *_ ) in enumerate(s.F):
            P = [Vector(s.V[k]) for k in idx]; n = Vector()
            for a, b in zip(P, P[1:]+P[:1]): n += a.cross(b)
            if n.length < 1e-3: continue
            n.normalize(); c = sum(P, Vector())/len(P); d = n.dot(c); ax = max(range(3), key=lambda k: abs(n[k])); u, v = [(1, 2), (0, 2), (0, 1)][ax]; Q = [(p[u], p[v]) for p in P]; box = (min(q[0] for q in Q), min(q[1] for q in Q), max(q[0] for q in Q), max(q[1] for q in Q))
            planes.setdefault((round(n.x*50), round(n.y*50), round(n.z*50)), []).append((d, i, n, Q, box))
        def inside(p, Q):
            r = False; j = len(Q)-1
            for i in range(len(Q)):
                if (Q[i][1] > p[1]) != (Q[j][1] > p[1]) and p[0] < (Q[j][0]-Q[i][0])*(p[1]-Q[i][1])/(Q[j][1]-Q[i][1])+Q[i][0]: r = not r
                j = i
            return r
        level = {}; move = {}
        for L in planes.values():
            L.sort(key=lambda q: q[0])
            for a in range(len(L)):
                d, i, n, Q, B = L[a]; b = a+1
                while b < len(L) and L[b][0]-d < gap*.6:
                    e, j, m, R, D = L[b]; b += 1
                    if part[i] == part[j] or min(B[2], D[2])-max(B[0], D[0]) < .01 or min(B[3], D[3])-max(B[1], D[1]) < .01: continue
                    hit = False
                    for A, Z in ((Q, R), (R, Q)):
                        c = (sum(q[0] for q in A)/len(A), sum(q[1] for q in A)/len(A))
                        if any(inside((c[0]+(q[0]-c[0])*k, c[1]+(q[1]-c[1])*k), Z) for q in A for k in (0, .45, .93)): hit = True; break
                    if hit: x, y, w = (i, j, m) if part[i] < part[j] else (j, i, n); level[y] = max(level.get(y, 0), level.get(x, 0)+1); move[y] = w
        done = set()
        for f, n in move.items():
            for k in s.F[f][0]:
                key = (k, round(n.x), round(n.y), round(n.z))
                if key not in done: done.add(key); s.V[k] = tuple(Vector(s.V[k])+n*gap*min(4, level[f]))
        return len(move)
    # ---- finish
    def finish(s, out, bake=True, keep=False):
        if s.meta.get('cam', {}).get('d', 0) > 120:  # vehicles seen from afar use the light version
            for k in ('car', 'suv'):
                if k in s.meta['inst']: s.meta['inst'][k+'_'] = s.meta['inst'].pop(k)
                for d in s.meta['drive']: d['k'] = k+'_' if d['k'] == k else d['k']
        apart = s.unstack() if not s.id.startswith('p_') else 0; me = bpy.data.meshes.new(s.id); mats = sorted({f[1] for f in s.F}); mi = {m: i for i, m in enumerate(mats)}
        bm = bmesh.new(); vs = [bm.verts.new(v) for v in s.V]; uvl = bm.loops.layers.uv.new('uv'); cl = bm.loops.layers.float_color.new('tint'); fl = bm.faces.layers.int.new('exp')
        for idx, mat, col, uv in s.F:
            if len(set(idx)) < 3: continue
            try: f = bm.faces.new([vs[i] for i in idx])
            except ValueError: f = bm.faces.new([bm.verts.new(s.V[i]) for i in idx])  # the back of a two-sided sheet needs corners of its own
            f.material_index = mi[mat]; f.smooth = True; f[fl] = 1 if uv else 0
            for k, l in enumerate(f.loops):
                c = col[k] if isinstance(col, list) else col; l[cl] = (*c, 1)
                if uv: l[uvl].uv = uv[k]
        loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
        big = {i for m, i in mi.items() if m in ('glass', 'tower', 'punched', 'tri', 'paint', 'gold', 'screen', 'bulb')}
        for _ in range(3):  # split long edges so that baked shade has somewhere to live
            e = [e for e in bm.edges if e.calc_length() > s.tess and not all(f.material_index in big for f in e.link_faces) and max(abs(e.verts[0].co.x), abs(e.verts[0].co.y)) < 260]
            if not e or len(bm.faces) > 60000: break
            bmesh.ops.subdivide_edges(bm, edges=e, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(s.id, me); bpy.context.scene.collection.objects.link(ob)
        for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.set_sharp_from_angle(angle=math.radians(38)); n = len(me.loops); ao = np.ones(n)
        if bake:
            a = me.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = a
            sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
            if not sc.world: sc.world = bpy.data.worlds.new('w')
            sc.world.light_settings.distance = s.ao
            for o in bpy.context.selected_objects: o.select_set(False)
            ob.select_set(True); bpy.context.view_layer.objects.active = ob
            sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
            b = np.empty(n*4, np.float32); me.color_attributes['ao'].data.foreach_get('color', b); ao = np.clip(b.reshape(-1, 4)[:, 0], 0, 1); ao = s.aomin + (1-s.aomin) * ao
        g = lambda coll, attr, k, ty=np.float32: (lambda b: (coll.foreach_get(attr, b), b.reshape(-1, k) if k > 1 else b)[1])(np.empty(len(coll)*k, ty))
        co = g(me.vertices, 'co', 3); lv = g(me.loops, 'vertex_index', 1, np.int32); no = g(me.corner_normals, 'vector', 3); uv = g(me.uv_layers['uv'].data, 'uv', 2)
        ti = g(me.color_attributes['tint'].data, 'color', 4)[:, :3]; mt = g(me.polygons, 'material_index', 1, np.int32); ex = g(me.attributes['exp'].data, 'value', 1, np.int32); fn = g(me.polygons, 'normal', 3)
        P = co[lv]; no = s.nfix(P, no) if hasattr(s, 'nfix') else no; pf = np.repeat(np.arange(len(mt)), 3); chunks = []; blob = []; tris = 0
        # box projection, metres
        N = fn[pf]; ax = np.argmax(np.abs(N), 1); bu = np.where(ax == 2, P[:, 0], np.where(ax == 0, P[:, 1], P[:, 0])); bv = np.where(ax == 2, P[:, 1], P[:, 2]); auto = ex[pf] == 0
        uv = np.where(auto[:, None], np.stack([bu, bv], 1), uv)
        for m in mats:
            k = mt[pf] == mi[m]; 
            if not k.any(): continue
            til, fw = MATS[m]; p = P[k][:, [0, 2, 1]] * [1, 1, -1]; nn = no[k][:, [0, 2, 1]] * [1, 1, -1]; lo = p.min(0); sp = np.maximum(p.max(0) - lo, 1e-3)
            q = np.ascontiguousarray(np.round((p-lo)/sp*65535).astype(np.uint16)); nq = np.ascontiguousarray(np.round(nn*127).astype(np.int8))
            if m == 'prop': al = s.prop_alpha(P[k])
            else: al = fw * np.exp(-np.clip(p[:, 1], 0, None)/s.flood) * np.clip(1.15 - np.abs(nn[:, 1]), 0, 1)
            c = np.concatenate([np.clip(ti[k], 0, 1) * (ao[k][:, None] ** (1/2.2)), np.clip(al, 0, 1)[:, None]], 1); c = np.round(c*255).astype(np.uint8)
            if til: u = uv[k]/til; u0 = np.floor(u.min(0)); us = max(float((u-u0).max()), 1e-3); uq = np.ascontiguousarray(np.round((u-u0)/us*65535).astype(np.uint16))
            else: uq = np.zeros((k.sum(), 2), np.uint16); us = 0
            row = np.concatenate([q.view(np.uint8).reshape(-1, 6), nq.view(np.uint8), c, uq.view(np.uint8).reshape(-1, 4)], 1)
            _, first, inv = np.unique(row, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); o = np.argsort(first); rk = np.empty_like(o); rk[o] = np.arange(len(o)); ix = rk[inv]; sel = first[o]
            t = ix.reshape(-1, 3); bad = (t[:, 0] == t[:, 1]) | (t[:, 1] == t[:, 2]) | (t[:, 0] == t[:, 2]); ix = t[~bad].ravel(); nv = len(sel); tris += len(ix)//3
            def planes(a, w):  # delta along vertices, then one plane per byte: packs far better
                a = a[sel] if len(a) != nv else a; d = np.diff(a.astype(np.int64), axis=0, prepend=np.zeros((1, a.shape[1]), np.int64)); d = (d & (255 if w == 1 else 65535)).astype(np.uint8 if w == 1 else np.uint16)
                if w == 1: return d.T.tobytes()
                return (d & 255).astype(np.uint8).T.tobytes() + (d >> 8).astype(np.uint8).T.tobytes()
            blob.append(planes(q, 2) + planes(nq.view(np.uint8), 1) + planes(c, 1) + (planes(uq, 2) if til else b''))
            d = np.diff(ix.astype(np.int64), prepend=0); z = ((d << 1) ^ (d >> 63)).astype(np.uint32); blob.append(b''.join(((z >> sft) & 255).astype(np.uint8).tobytes() for sft in (0, 8, 16)))
            chunks.append([m, nv, len(ix), [round(float(x), 3) for x in lo], [round(float(x), 3) for x in sp], round(us, 4)])
        s.meta['chunks'] = chunks; s.meta['tris'] = tris; h = json.dumps(s.meta, separators=(',', ':'), ensure_ascii=False).encode(); raw = struct.pack('<I', len(h)) + h + b''.join(blob)
        co_ = zlib.compressobj(9, zlib.DEFLATED, -15); z = co_.compress(raw) + co_.flush(); path = os.path.join(out, s.id + '.js')
        open(path, 'w').write(f'SITE("{s.id}",{len(raw)},"{base64.b64encode(z).decode()}")\n')
        print(f'BUILT {s.id}: {tris} triangles, {sum(c[1] for c in chunks)} vertices, {os.path.getsize(path)//1024} KB, {len(chunks)} materials, {apart} overlapping faces separated', flush=True)
        if not keep: bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    def prop_alpha(s, P): return s.sway(P) if hasattr(s, 'sway') else np.zeros(len(P))
