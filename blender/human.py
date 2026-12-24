"""Realistic people for Cycles: skin that scatters light, pores, wet eyes, hair, and a portrait studio.

On a character already in your scene: open this file in Blender's Text Editor, set CHARACTER below (or select the character's meshes) and press Run.
It finds skin and cornea by the names of materials (or of objects, when a material is just called Material), replaces those materials, and adds the lights
and an 85 mm f/2.8 camera. Hair, clothes, eyeballs, geometry, rig and lights already in the scene are left alone; hide old lights if they spoil the rig.

The people of the Qatar scenes:   Blender -b --factory-startup -P blender/human.py -- man|woman|guest [--samples 256] [--res 1080x1350] [--out folder] [--save folder]"""
import bpy, bmesh, sys, os, re, math, random, time
import numpy as np
from mathutils import Vector, Matrix
CHARACTER = ''      # name of an object or collection; empty = selected meshes, or every mesh that has a skin material
FRONT = (0, -1, 0)  # the way the character faces (Blender's front view is -Y)
SSS = dict(weight=.20, scale=.0045, radius=(1., .2, .1))  # scale in metres: red light travels a few millimetres
TAU = math.pi*2; sin, cos, pi = math.sin, math.cos, math.pi

# ------------------------------------------------------------------ nodes
def lin(h):
    if isinstance(h, str): h = h.lstrip('#'); h = tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4)); return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in h)
    return tuple(h)
class N:
    def __init__(s, name):
        s.ma = bpy.data.materials.new(name); s.ma.use_nodes = True; s.t = s.ma.node_tree; s.t.nodes.clear()
    def n(s, kind, inp=None, out=0, **at):
        x = s.t.nodes.new('ShaderNode'+kind)
        for k, v in at.items(): setattr(x, k, v)
        for k, v in (inp or {}).items(): s.put(x.inputs[k], v)
        return x if out is None else x.outputs[out]
    def put(s, q, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, q)
        elif q.type == 'RGBA': q.default_value = (*lin(v), 1)[:4]
        else: q.default_value = v
    def m(s, op, a, b=0., c=0., clamp=False): return s.n('Math', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp)
    def ramp(s, f, stops):
        x = s.n('ValToRGB', {'Fac': f}, None); r = x.color_ramp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops): e.position = p; e.color = (c, c, c, 1) if isinstance(c, (int, float)) else (*lin(c), 1)
        return x.outputs[0]
    def mix(s, a, b, f, how='MIX'): x = s.n('Mix', None, None, data_type='RGBA', blend_type=how); s.put(x.inputs[0], f); s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def noise(s, v, k, d=6., r=.55, w=0.): return s.n('TexNoise', {'Vector': v, 'Scale': k, 'Detail': d, 'Roughness': r, 'Distortion': w})
    def attr(s, a, out='Fac'): return s.n('Attribute', None, out, attribute_name=a)
    def end(s, sh, finish=None):
        if finish: finish(s, sh)
        else: s.n('OutputMaterial', {'Surface': sh}, None)
        return s.ma
def principled(b): return {k: v for k, v in b.items()}
def skin(tone='#b98a66', finish=None, close=True, name='Human skin'):
    """masks painted on the mesh: oil (T-zone), red (cheeks, nose, ears), lip, shade (beard line, lids). Missing masks read as zero, so any mesh works"""
    t = N(name); p = t.n('TexCoord', None, 'Object'); oil, red, lip, shade = (t.attr(a) for a in ('oil', 'red', 'lip', 'shade')); base = t.attr('tone', 'Color') if tone is None else t.n('RGB', None, None)
    if tone is not None: base.outputs[0].default_value = (*lin(tone), 1); base = base.outputs[0]
    broad = t.noise(p, 14., 5., .55, .4); blotch = t.noise(p, 95., 6., .65, .6); fleck = t.noise(p, 620., 3., .6)
    c = t.mix(base, t.mix(base, (1.08, 1.0, .92), 1., 'MULTIPLY'), t.ramp(broad, [(.38, 0.), (.66, .85)])); c = t.mix(c, t.mix(base, (.90, .97, 1.08), 1., 'MULTIPLY'), t.ramp(broad, [(.30, .55), (.46, 0.)]))   # warmer and cooler undertones
    c = t.mix(c, t.mix(base, (1.14, .80, .75), 1., 'MULTIPLY'), t.m('MULTIPLY', red, t.ramp(blotch, [(.28, .25), (.68, .80)]), clamp=True)); c = t.mix(c, t.ramp(blotch, [(.30, .80), (.52, 1.), (.72, 1.12)]), .75, 'MULTIPLY'); c = t.mix(c, t.ramp(fleck, [(.28, .66), (.44, 1.)]), .55, 'MULTIPLY')
    c = t.mix(c, t.mix(base, (.62, .60, .66), 1., 'MULTIPLY'), t.m('MULTIPLY', shade, .8)); c = t.mix(c, t.mix(t.mix(base, (.92, .62, .60), 1., 'MULTIPLY'), t.ramp(blotch, [(.3, .8), (.7, 1.12)]), .7, 'MULTIPLY'), t.m('MULTIPLY', lip, .75))
    # .35 on oily skin to .55 on matte skin, broken up by pores
    dry = t.m('SUBTRACT', t.m('MULTIPLY_ADD', t.noise(p, 160., 6., .6), .9, .22), t.m('MULTIPLY', oil, .62)); rough = t.ramp(dry, [(.05, .35), (.55, .55)])
    inp = {'Base Color': c, 'Roughness': rough, 'IOR': 1.4, 'Subsurface Weight': SSS['weight'], 'Subsurface Radius': SSS['radius'], 'Subsurface Scale': SSS['scale']}
    if close:
        c = t.mix(c, t.ramp(t.n('TexVoronoi', {'Vector': p, 'Scale': 780.}), [(.05, .74), (.32, 1.)]), .45, 'MULTIPLY'); inp['Base Color'] = c
        warp = t.mix(p, t.n('TexNoise', {'Vector': p, 'Scale': 300., 'Detail': 2.}, 1), .0016, 'LINEAR_LIGHT')
        pores = t.ramp(t.n('TexVoronoi', {'Vector': warp, 'Scale': 780., 'Randomness': 1.}), [(.02, 0.), (.34, 1.)]); cells = t.n('TexVoronoi', {'Vector': warp, 'Scale': 1500.}, feature='DISTANCE_TO_EDGE'); cells = t.ramp(cells, [(0., 0.), (.12, 1.)])
        lines = t.noise(t.n('Mapping', {'Vector': p, 'Scale': (1., 1., 3.2)}), 190., 7., .62, .5); lipl = t.noise(t.n('Mapping', {'Vector': p, 'Scale': (7., 1., .7)}), 130., 4., .6)
        h = t.m('ADD', t.m('ADD', t.m('MULTIPLY', pores, .42), t.m('MULTIPLY', cells, .20)), t.m('ADD', t.m('MULTIPLY', lines, .55), t.m('MULTIPLY', t.m('MULTIPLY', lipl, lip), 1.4)))
        nr = t.n('Bump', {'Height': t.noise(p, 45., 4., .5), 'Strength': .10, 'Distance': .012}); inp['Normal'] = t.n('Bump', {'Height': h, 'Strength': .12, 'Distance': .016, 'Normal': nr})
    else: inp['Normal'] = t.n('Bump', {'Height': t.noise(p, 120., 5., .6), 'Strength': .10, 'Distance': .004})
    x = t.n('BsdfPrincipled', inp, None)
    for m in ('RANDOM_WALK_SKIN', 'RANDOM_WALK'):
        try: x.subsurface_method = m; break
        except TypeError: pass
    return t.end(x.outputs[0], finish)
def cornea(finish=None):
    """clear wet shell: roughness 0, IOR 1.376, full transmission. It lets shadow rays through, otherwise Cycles leaves the iris black"""
    t = N('Eye cornea'); g = t.n('BsdfPrincipled', {'Base Color': (1., 1., 1.), 'Roughness': 0., 'IOR': 1.376, 'Transmission Weight': 1.}); lp = t.n('LightPath', None, None); f = t.m('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']); return t.end(t.n('MixShader', {0: f, 1: g, 2: t.n('BsdfTransparent', {'Color': (1., 1., 1.)})}), finish)
def eyeball(iris='#4a2c17', R=.0122, finish=None):
    """for a ball centred on its own origin and looking along +Y: veined white, dark limbal ring, fibrous iris, pupil"""
    t = N('Eye ball'); p = t.n('TexCoord', None, 'Object'); q = t.n('SeparateXYZ', {0: p}, None); r = t.m('DIVIDE', t.m('SQRT', t.m('ADD', t.m('POWER', q.outputs[0], 2.), t.m('POWER', q.outputs[2], 2.))), R); a = t.m('ARCTAN2', q.outputs[0], q.outputs[2]); r = t.m('ADD', r, t.m('GREATER_THAN', 0., q.outputs[1]))
    fib = t.noise(t.n('CombineXYZ', {0: t.m('MULTIPLY', t.m('COSINE', a), 5.), 1: t.m('MULTIPLY', t.m('SINE', a), 5.), 2: t.m('MULTIPLY', r, 1.2)}), 2.6, 8., .7); ir = t.mix(t.mix(iris, (.42, .36, .32), 1., 'MULTIPLY'), t.mix(iris, (2.5, 2.1, 1.7), 1., 'MULTIPLY'), t.ramp(fib, [(.34, 0.), (.68, 1.)])); ir = t.mix(ir, t.ramp(r, [(.19, 1.25), (.32, 1.), (.42, .8), (.485, .16)]), 1., 'MULTIPLY')
    ve = t.n('TexVoronoi', {'Vector': t.mix(p, t.n('TexNoise', {'Vector': p, 'Scale': 260., 'Detail': 4.}, 1), .004, 'LINEAR_LIGHT'), 'Scale': 170.}, feature='DISTANCE_TO_EDGE'); w = t.mix('#d9d2c8', '#b9695c', t.m('MULTIPLY', t.ramp(ve, [(0., .55), (.05, 0.)]), t.ramp(r, [(.55, .1), (1., 1.)]))); w = t.mix(w, '#c79a86', t.ramp(r, [(.62, 0.), (1., .55)]))
    c = t.mix(ir, w, t.ramp(r, [(.475, 0.), (.525, 1.)])); c = t.mix((.004, .004, .004), c, t.ramp(r, [(.185, 0.), (.205, 1.)])); x = t.n('BsdfPrincipled', {'Base Color': c, 'Roughness': t.ramp(fib, [(.3, .3), (.7, .5)]), 'Subsurface Weight': .12, 'Subsurface Radius': (1., .4, .25), 'Subsurface Scale': .002, 'Normal': t.n('Bump', {'Height': fib, 'Strength': .25, 'Distance': .0004})}); return t.end(x, finish)
def hair(col='#120d0a', finish=None):
    t = N('Hair'); r = t.n('ObjectInfo', None, 'Random'); i = t.n('NewGeometry', None, 'Random Per Island'); c = t.mix(lin(col), t.mix(lin(col), (1.6, 1.5, 1.4), 1., 'MULTIPLY'), t.ramp(i, [(0., 0.), (1., .8)])); return t.end(t.n('BsdfPrincipled', {'Base Color': c, 'Roughness': t.ramp(i, [(0., .30), (1., .48)]), 'IOR': 1.55, 'Specular IOR Level': .6}), finish)
def cloth(col, name='Robe', sheen=.3, weave=2600., finish=None):
    t = N(name); p = t.n('TexCoord', None, 'Object'); q = t.n('SeparateXYZ', {0: p}, None); a = t.m('SINE', t.m('MULTIPLY', q.outputs[2], weave)); b = t.m('SINE', t.m('MULTIPLY', t.m('ADD', q.outputs[0], q.outputs[1]), weave)); w = t.m('MULTIPLY_ADD', t.m('MULTIPLY', a, b), .5, .5); f = t.noise(t.n('Mapping', {'Vector': p, 'Scale': (3., 3., 1.)}), 11., 7., .55, .5); wr = t.noise(p, 34., 6., .6, .8)
    c = t.mix(lin(col), t.ramp(f, [(.3, .80), (.7, 1.06)]), .7, 'MULTIPLY'); c = t.mix(c, t.ramp(w, [(0., .80), (1., 1.08)]), .5, 'MULTIPLY'); n = t.n('Bump', {'Height': wr, 'Strength': .35, 'Distance': .005}); n = t.n('Bump', {'Height': w, 'Strength': .30, 'Distance': .0004, 'Normal': n}); s = t.n('BsdfPrincipled', {'Base Color': c, 'Roughness': t.ramp(wr, [(.3, .72), (.7, .92)]), 'Sheen Weight': sheen, 'Sheen Roughness': .4, 'Normal': n}); return t.end(t.n('MixShader', {0: .12, 1: s, 2: t.n('BsdfTranslucent', {'Color': c, 'Normal': n})}), finish)

# ------------------------------------------------------------------ head: a sculpt made of blended volumes, traced on to a dense ball
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
def smax(a, b, k): return -smin(-a, -b, k)
def elli(p, c, r): q = (p-np.array(c, np.float32)); r = np.array(r, np.float32); k0 = np.linalg.norm(q/r, axis=1); return k0*(k0-1)/np.maximum(np.linalg.norm(q/r**2, axis=1), 1e-6)
def caps(p, a, b, r0, r1): a, b = np.array(a, np.float32), np.array(b, np.float32); d = b-a; h = np.clip(((p-a)@d)/(d@d), 0, 1); return np.linalg.norm(p-a-h[:, None]*d, axis=1)-(r0+(r1-r0)*h)
EYE = (.0318, .0665, .0065); RB = .0122
def lids(x, z, wide):
    q = np.clip(1-(x/.0150)**2, 0, 1); sl = .055*x; return sl+.0046*wide*q**.62, sl-.0043*q**.80
def sdf(p, f):
    """p in metres, face along +Y, z up, origin between the ears. f: proportions of one person"""
    ax = np.abs(p[:, 0]); q = p.copy(); q[:, 0] = ax; J, W = f['jaw'], f['wide']
    d = elli(q, (0, -.014, .034), (.0745*W, .0935, .088)); d = smin(d, elli(q, (0, .014, -.026), (.0605*W, .072, .082)), .03)
    d = smin(d, caps(q, (.050*J, -.008, -.050), (.020*J, .062, -.100), .013, .014), .034); d = smin(d, elli(q, (0, .070, -.099), (.018*J, .015, .014)), .020)     # jaw and chin
    d = smin(d, elli(q, (.0385*W, .056, -.017), (.018, .017, .013)), .030); d = smin(d, elli(q, (.028, .063, -.045), (.020, .016, .024)), .022)                      # cheekbone, cheek
    d = smin(d, np.minimum(caps(q, (.014, .0838, .0225), (.042, .0685, .0275), .0068*f['brow'], .0058), elli(q, (0, .0775, .0260), (.017, .0105, .012))), .020)                                                                   # brow
    d = smin(d, elli(q, (0, .070, -.060), (.029, .0205, .024)), .016)                                                                                             # muzzle
    d = smax(d, -elli(q, (EYE[0], .0915, .0055), (.0185, .0125, .0110)), .013)                                                                                    # sockets
    n = f['nose']; d = smin(d, caps(q, (0, .0825, .0150), (0, .1055*n, -.0270), .0058, .0078), .011); d = smin(d, elli(q, (0, .1050*n, -.0310), (.0092, .0085, .0080)), .006); d = smin(d, elli(q, (.0118, .0935*n, -.0345), (.0070, .0090, .0066)), .005)
    d = smax(d, -elli(q, (.0058, .1010*n, -.0410), (.0032, .0052, .0040)), .003); d = smax(d, -caps(q, (.0190, .0915, -.0300), (.0290, .0835, -.0520), .0002, .0001), .007)  # nostril, smile line
    d = smax(d, -caps(q, (0, .0985, -.0450), (0, .0965, -.0545), .0022, .0030), .006); L = f['lips']
    up = np.minimum(caps(q, (.0035, .0880, -.0598), (.0225, .0778, -.0618), .0046*L, .0018), caps(q, (0, .0875, -.0605), (.006, .0880, -.0598), .0044*L, .0046*L)); lo = caps(q, (0, .0866, -.0694), (.0195, .0778, -.0645), .0060*L, .0022); d = smin(d, smin(up, lo, .0022), .0050)
    d = smax(d, -caps(q, (0, .0962, -.0648), (.0250, .0800, -.0622), .0004, .0006), .0040); d = smax(d, -elli(q, (0, .0900, -.0815), (.014, .0045, .0035)), .010)
    e = np.array(EYE, np.float32); r = np.linalg.norm(q-e, axis=1); d = smin(d, r-.01385, .0045); x, z = ax-EYE[0], p[:, 2]-EYE[2]; zu, zl = lids(x, z, f['open']); front = p[:, 1] > .05
    cr = np.exp(-((z-zu*1.0-.0040)/.0010)**2)*np.exp(-(x/.013)**4)*front; d = d+.0011*cr; bag = np.exp(-((z-zl+.0085)/.0022)**2)*np.exp(-(x/.012)**4)*front; d = d+.0006*bag
    ins = np.minimum(np.minimum(np.minimum(zu-z, z-zl), p[:, 1]-.064), .0149-np.abs(x)); d = np.where(front, smax(d, ins, .0011), d)
    return smin(d, caps(q, (0, -.022, -.075), (0, -.036, -.215), .0520*f['neck'], .0600*f['neck']), .022)
def head(kind, seed, sub):
    r = random.Random(f'{kind}{seed}'); w = kind == 'woman'; f = dict(jaw=(.76 if w else 1.04)*r.uniform(.97, 1.05), wide=r.uniform(.97, 1.03)*(.97 if w else 1), brow=.45 if w else 1.08, nose=r.uniform(.985, 1.03)*(.955 if w else 1), lips=(1.12 if w else .92)*r.uniform(.95, 1.05), open=(1.24 if w else .98), neck=.84 if w else 1.05)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co for v in bm.verts], np.float32); F = np.array([[v.index for v in q.verts] for q in bm.faces]); bm.free()
    V = V+np.array([0, .62, -.04], np.float32); V /= np.linalg.norm(V, axis=1)[:, None]; o = np.array([0, .005, -.018], np.float32); t = np.full(len(V), .24, np.float32)   # more points on the face than on the crown
    for _ in range(64): t = np.maximum(t-sdf(o+V*t[:, None], f)*.72, .01)
    P = o+V*t[:, None]; return P, F, f
def masks(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); g = lambda c, s: np.exp(-((np.column_stack([ax if c[0] else x, y, z])-np.array(c))**2/np.array(s)**2).sum(1)); fr = np.clip((y-.045)/.02, 0, 1)
    oil = np.clip(g((0, .085, .055), (.040, .03, .024))+g((0, .1, -.015), (.012, .03, .028))+.7*g((0, .08, -.098), (.018, .02, .012)), 0, 1); red = np.clip(g((.044, .065, -.028), (.019, .03, .017))*.75+g((0, .11, -.031), (.016, .02, .012))+.4*g((0, .08, -.098), (.016, .02, .010)), 0, 1)
    q = np.clip(1-(x/.0245)**2, 0, 1); up = 2.6*np.abs(x)**2*1.6; top = -.0650+up+.0100*q**.7-.0016*np.exp(-(x/.0040)**2); bot = -.0650+up-.0112*q**.6; ss = lambda a: np.clip(a/.0016+.5, 0, 1); lip = ss(top-z)*ss(z-bot)*fr*(ax < .0245); ex, ez = ax-EYE[0], z-EYE[2]; ring = np.exp(-((np.sqrt((ex/1.25)**2+(ez+.001)**2)-.0095)/.0045)**2)*fr
    return dict(oil=oil*(1-lip), red=red, lip=lip, shade=np.clip(ring*.55, 0, 1))
def beard_mask(P): x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); m = np.clip((-.040-z-(ax < .03)*.0*z+np.clip(ax-.036, 0, 1)*1.25)/.010, 0, 1)*np.clip((z+.128)/.018, 0, 1)*(y > -.012); q = np.clip(1-(x/.0275)**2, 0, 1); lip = (z < -.0650+.0112*q**.7) & (z > -.0650-.0128*q**.6) & (ax < .0265); return m*(~lip)*np.clip((np.maximum(ax-.012, (-.046-z)))/.004, 0, 1)

# ------------------------------------------------------------------ building
def mesh(name, V, F, ma, attrs=None, coll=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.update()
    for f in me.polygons: f.use_smooth = True
    for k, a in (attrs or {}).items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(a, np.float32))
    if ma: me.materials.append(ma)
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o); return o
def grid(rows, closed=False):
    n = len(rows[0]); V = [p for r in rows for p in r]; F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(rows)-1) for i in range(n if closed else n-1)]; return V, F
def strands(name, roots, ma, r0, coll=None):
    """hairs as tapered curves. roots: lists of points"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r0; cu.bevel_resolution = 0; cu.resolution_u = 1
    for P in roots:
        s = cu.splines.new('POLY'); s.points.add(len(P)-1); k = len(P)-1
        for i, p in enumerate(P): s.points[i].co = (*p, 1); s.points[i].radius = 1-.8*(i/k)**1.5
    cu.materials.append(ma); o = bpy.data.objects.new(name, cu); (coll or bpy.context.scene.collection).objects.link(o); return o
def lerp(tab, t):
    for (a, b), (c, d) in zip(tab, tab[1:]):
        if t <= c: k = max(0, (t-a)/(c-a)); k = k*k*(3-2*k); return tuple(x+(y-x)*k for x, y in zip(b, d))
    return tab[-1][1]
def folds(a, z, amp, seed): return amp*(.55*sin(a*7+seed+z*5)+.35*sin(a*13-seed*2+z*9)+.25*sin(a*23+seed*3-z*4))
HZ = 1.655  # height of the head's centre on a person 1.77 m tall
def scarf(kind, seed, n=150, m=90):
    """ghutra (open at the front, over the shoulders) or shayla (close round the face, wrapped under the chin). Head coordinates"""
    man = kind == 'man'; rows = []
    R = [(.137, (.004, .004, -.012)), (.132, (.034, .042, -.012)), (.118, (.060, .074, -.013)), (.095, (.077, .094, -.014)), (.060, (.084, .103, -.012)), (.01, (.088, .102, -.012)), (-.05, (.092, .100, -.020)), (-.10, (.104, .102, -.030)), (-.145, (.142, .118, -.034)), (-.19, (.190, .134, -.032)), (-.25, (.226, .146, -.028)), (-.36, (.250, .160, -.020)), (-.46, (.262, .166, -.016))] if man else \
        [(.134, (.004, .004, -.012)), (.129, (.034, .042, -.012)), (.114, (.060, .074, -.012)), (.090, (.077, .093, -.012)), (.050, (.083, .100, -.011)), (.0, (.082, .099, -.012)), (-.05, (.076, .096, -.010)), (-.095, (.070, .092, -.012)), (-.125, (.074, .084, -.020)), (-.155, (.100, .092, -.026)), (-.185, (.165, .124, -.030)), (-.24, (.222, .150, -.026)), (-.36, (.252, .166, -.014))]
    R = R[::1]; zs = [R[0][0]+(R[-1][0]-R[0][0])*(j/(m-1))**1.15 for j in range(m)]; tab = [(-z, v) for z, v in R]
    op = [(-.2, (0,)), (-.074, (0,)), (-.060, (.50,)), (-.02, (.86,)), (.05, (.92,)), (.12, (.74,)), (.20, (.62,)), (.5, (.46,))] if man else [(-.2, (0,)), (-.066, (0,)), (-.050, (.46,)), (-.01, (.80,)), (.04, (.86,)), (.085, (.62,)), (.112, (.18,)), (.122, (0,)), (.5, (0,))]
    for z in zs:
        a, b, c = lerp(tab, -z); o = lerp(op, -z)[0]; low = max(0, min(1, (.0-z)/.16)); k = []
        for i in range(n): u = i/(n-1); q = o+(TAU-2*o)*u; f = folds(q, z, .0016+.0125*low*(1 if man else .7), seed); drop = -.006*sin(u*pi*6)*low; k.append((sin(q)*(a+f), c+cos(q)*(b+f), z+drop))
        rows.append(k)
    return grid(rows)
def torso(kind, seed, n=160, m=130):
    robe = kind != 'guest'; T = ([(1.515, (.074, .074, -.028))] if not robe else [(1.575, (.052, .056, -.036)), (1.535, (.058, .062, -.032)), (1.510, (.078, .072, -.028))])+[(1.480, (.118, .086, -.022)), (1.440, (.160, .100, -.016)), (1.38, (.186, .114, -.006)), (1.28, (.192, .126, .0)), (1.10, (.185, .126, .0)), (.92, (.190, .140, .0)), (.86, (.190, .142, .0))]+([(.55, (.205, .160, .0)), (.25, (.228, .182, .01)), (.03, (.246, .200, .01))] if robe else []); z1 = .03 if robe else .86; rows = []; tab = [(-z, v) for z, v in T]
    for j in range(m):
        z = T[0][0]+(z1-T[0][0])*(j/(m-1))**(1.25 if robe else 1); a, b, c = lerp(tab, -z); low = max(0, min(1, (1.40-z)/.5)); rows.append([(sin(q)*(a+folds(q, z*.35, .0015+.010*low, seed)), c+cos(q)*(b+folds(q, z*.35, .0015+.010*low, seed)), z) for q in (i/n*TAU for i in range(n))])
    return grid(rows, True)
def sleeve(k, seed, robe, swing, n=48, m=60):
    A = [(k*.095, -.016, 1.425), (k*.186, -.008, 1.385), (k*.226, .0+swing*.35, 1.16), (k*.226, .05+swing, .90)]; P = []
    for j in range(m):
        t = j/(m-1)*3; i = min(2, int(t)); u = t-i; q = [A[max(0, i-1)], A[i], A[i+1], A[min(3, i+2)]]; P.append(Vector([.5*(2*q[1][c]+(q[2][c]-q[0][c])*u+(2*q[0][c]-5*q[1][c]+4*q[2][c]-q[3][c])*u*u+(3*q[1][c]-q[0][c]-3*q[2][c]+q[3][c])*u**3) for c in range(3)]))
    rows = []
    for j, p in enumerate(P):
        d = (P[min(j+1, m-1)]-P[max(j-1, 0)]).normalized(); u = d.cross(Vector((0, 1, 0))).normalized(); w = d.cross(u); t = j/(m-1); r = (.060-.012*t+(.012*t if robe else -.008*t)); el = math.exp(-((t-.62)/.10)**2); rows.append([tuple(p+(u*cos(a)+w*sin(a))*(r+.0035*sin(t*46+2*sin(a*2+seed))*(.25+el*1.5)+.0025*sin(a*5+t*9))) for a in (i/n*TAU for i in range(n))])
    return grid(rows, True), P[-1], (P[-1]-P[-3]).normalized()
def figure(kind, seed=1, detail=1, finish=None, coll=None):
    """one person, facing +Y, feet at z = 0. detail 0 is for people in a wide view, 1 for a portrait"""
    r = random.Random(f'{kind}/{seed}'); close = detail > 0; O = []; tone = r.choice({'man': ['#b99279', '#a57e66', '#c7a38c'], 'woman': ['#cfae99', '#c39d86', '#d8baa8'], 'guest': ['#d0ab95', '#94705a', '#dcbcaa']}[kind]); add = lambda o: (O.append(o), o)[1]; T = Matrix.Translation((0, 0, HZ)); robe = kind != 'guest'
    sk = skin(tone, finish, close, 'Skin '+tone); dark = r.choice(['#070505', '#0a0706', '#0e0907']) if robe else r.choice(['#0b0806', '#160e09', '#2a1b11'])
    P, F, f = head(kind, seed, 7 if close else 4); M = masks(P); b = beard_mask(P)*(kind == 'man'); M['shade'] = np.clip(M['shade']+b*(.55 if close else 1.2), 0, 1); x, z = np.abs(P[:, 0]), P[:, 2]; bz = .0262-.10*np.clip(x-.034, 0, 1)+.08*np.clip(x-.012, 0, .02); brow = (np.exp(-((z-bz)/(.0020 if kind == 'woman' else .0030))**2)*(x > .012)*(x < .052)*(P[:, 1] > .045))
    if not close: M['shade'] = np.clip(M['shade']+brow*1.2, 0, 1)
    h = add(mesh('Head', P, F, sk, M, coll)); h.matrix_world = T
    if close:
        eb, co, hr = eyeball(r.choice(['#4a2c17', '#5a3a1e', '#3a2414']), RB, finish), cornea(finish), hair(dark, finish)
        for k in (-1, 1):
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=RB-.0004); q = bpy.data.meshes.new('Eye'); bm.to_mesh(q); bm.free(); q.materials.append(eb); [setattr(p, 'use_smooth', True) for p in q.polygons]; e = bpy.data.objects.new('Eye', q); (coll or bpy.context.scene.collection).objects.link(e); O.append(e); e.matrix_world = T @ Matrix.Translation((k*EYE[0], EYE[1], EYE[2])) @ Matrix.Rotation(-k*.012, 4, 'Z')
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=RB)
            for v in bm.verts: s = math.hypot(v.co.x, v.co.z)/RB; v.co.y += .00115*max(0, 1-(s/.56)**2)**1.2*(v.co.y > 0)
            q = bpy.data.meshes.new('Cornea'); bm.to_mesh(q); bm.free(); q.materials.append(co); [setattr(p, 'use_smooth', True) for p in q.polygons]; c = bpy.data.objects.new('Cornea', q); (coll or bpy.context.scene.collection).objects.link(c); O.append(c); c.matrix_world = e.matrix_world.copy()
        me = h.data; no = np.empty(len(P)*3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); rn = np.random.default_rng(seed)
        def grow(w, n, ln, dirn, lift, curl=.35, seg=4):
            i = rn.choice(len(P), n, p=w/w.sum()); out = []
            for a in i:
                p = Vector(P[a]+rn.normal(0, .0006, 3)); d = Vector(dirn(P[a])); nn = Vector(no[a]); d = (d-nn*d.dot(nn)).normalized()+Vector(rn.normal(0, .22, 3)); l = ln*rn.uniform(.6, 1.25); q = [p-nn*.0006]
                for s in range(seg): p = p+(d*(1-lift*(1-s/seg))+nn*lift*(1-s*curl/seg)).normalized()*(l/seg); q.append(p.copy())
                out.append(q)
            return out
        O.append(strands('Eyebrows', [[tuple(c) for c in q] for q in grow(brow+1e-12, 900 if kind != 'woman' else 640, .0082, lambda p: (math.copysign(1, p[0]), -.25, .55-14*max(0, abs(p[0])-.022)), .22)], hr, .000042, coll)); O[-1].matrix_world = T
        L = []
        for k in (-1, 1):
            for up in (1, 0):
                for i in range(120 if up else 60):
                    x = rn.uniform(-.0135, .0140); zu, zl = lids(np.array([x]), 0, f['open']); z = float(zu[0]) if up else float(zl[0]); y = math.sqrt(max(0, .0134**2-x*x-z*z)); q = Vector((x, y, z+(.0003 if up else -.0002))); d = Vector((x*28+rn.normal(0, .12), 1, .10 if up else -.55)).normalized(); l = (.0088 if kind == 'woman' else .0068)*rn.uniform(.7, 1.1)*(1 if up else .55); c = []
                    for s in range(6): c.append((k*q.x+k*EYE[0], q.y+EYE[1], q.z+EYE[2])); q = q+d*l/5; d = (d+Vector((0, 0, .34 if up else -.12))).normalized()
                    L.append(c)
        O.append(strands('Eyelashes', L, hr, .000045, coll)); O[-1].matrix_world = T
        if kind == 'man': O.append(strands('Beard', [[tuple(c) for c in q] for q in grow(b*(1+.0*b)+1e-12, 26000, .0068, lambda p: (p[0]*3, .15, -1), .38, .6)], hr, .000040, coll)); O[-1].matrix_world = T
    if kind == 'guest':
        edge = P[:, 2]-(.064-1.05*np.clip(.050-P[:, 1], 0, .078)-.10*np.clip(x-.040, 0, .02))+.004*np.sin(P[:, 0]*160)*np.sin(P[:, 0]*67+1); cap = (np.clip(edge/.010, 0, 1)**1.5*(P[:, 2] > -.045)*~((x > .066) & (np.abs(P[:, 1]+.008) < .020) & (z < .026))).astype(np.float32)
        if close: O.append(strands('Hair', [[tuple(c) for c in q] for q in grow(cap+1e-12, 34000, .017, lambda p: (p[0]*5+.35, -.95, -.05), .42, .8, 5)], hr, .000045, coll)); O[-1].matrix_world = T
        else: h.data.materials.append(cloth(dark, 'Hair cap', .1, finish=finish)); [setattr(p, 'material_index', 1) for p in h.data.polygons if all(cap[i] > .3 for i in p.vertices)]
        for k in (-1, 1):  # ears
            rows = []; m = 40; tilt = .42
            for back in (0, 1):
                for j in range(15):
                    rho = j/14 if not back else 1-j/14*.96; row = []
                    for i in range(m):
                        a = i/m*TAU; ew = .0165*(1+.10*cos(a-.6))*(.80+.20*sin(a)) ; eh = .0315; y, z = -cos(a)*ew*rho, sin(a)*eh*rho
                        h = .0040*math.exp(-((rho-.90)/.085)**2)*(1 if sin(a) > -.55 else .35)-.0062*math.exp(-((y-.003)/.0065)**2-((z+.003)/.0095)**2)+.0022*math.exp(-((rho-.60)/.10)**2)*(cos(a) > -.3)-.0016*math.exp(-((rho-.75)/.06)**2); h = h if not back else -.0030-.0016*sin(pi*min(1, rho))
                        row.append((k*(.0725*f['wide']+h*cos(tilt)+(.004-y)*sin(tilt)), -.010+y*cos(tilt)-.10*z, -.004+z))
                    rows.append(row)
            V, G = grid(rows, True); e = add(mesh('Ear', V, G, sk, dict(red=np.full(len(V), .7)), coll)); e.matrix_world = T; e.modifiers.new('Smooth', 'SUBSURF').render_levels = 2
    dn = (1, 1) if close else (.28, .22); col = {'man': '#e9e6df', 'woman': '#0d0d0f', 'guest': None}[kind] or r.choice(['#3f5f78', '#7c4a42', '#b7a37a', '#5f7560', '#d2cdc2', '#3a3e4c']); cl = cloth(col, 'Garment '+col, .15 if kind == 'man' else .4, finish=finish)
    V, G = torso(kind, seed, int(160*dn[0]), int(130*dn[1])); GV, GF = list(V), list(G); nn = int(160*dn[0]); GF += [tuple(range(nn))[::-1], tuple(range(len(V)-nn, len(V)))]; st = r.choice((-1, 1)); arm = r.uniform(.03, .16)
    for k in (-1, 1):
        (V, G), wr, d = sleeve(k, seed, robe, -k*st*arm, 48 if close else 10, 60 if close else 14); o0 = len(GV); mm = 48 if close else 10; GF += [tuple(i+o0 for i in q) for q in G]+[tuple(range(o0, o0+mm))[::-1], tuple(range(o0+len(V)-mm, o0+len(V)))]; GV += list(V); rows = []; p = Vector(wr); side = Vector((0, 1, 0)); th = d.cross(side).normalized()
        for a, b, c in ((-.03, .026, .021), (.01, .027, .021), (.045, .040, .017), (.085, .043, .016), (.12, .038, .014), (.155, .031, .012), (.178, .018, .008), (.182, .001, .001)): q = p+d*a+side*.02*(a/.18)**2; rows.append([tuple(q+side*cos(s)*b+th*sin(s)*c) for s in (i/16*TAU for i in range(16))])
        V, G = grid(rows, True); add(mesh('Hand', V, G, sk, dict(red=np.full(len(V), .35)), coll)).modifiers.new('Smooth', 'SUBSURF').render_levels = 2 if close else 1
    b = add(mesh('Garment', GV, GF, cl, coll=coll)); m = b.modifiers.new('One garment', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .005 if close else .016; m.use_smooth_shade = True; m = b.modifiers.new('Soft seams', 'SMOOTH'); m.iterations = 9 if close else 3; m.factor = .5
    if robe:
        V, G = scarf(kind, seed, 150 if close else 34, 90 if close else 26); s = add(mesh('Scarf', V, G, cloth('#eeece6' if kind == 'man' else '#101012', 'Scarf '+kind, .2, finish=finish), coll=coll)); s.matrix_world = T; s.modifiers.new('Close the front', 'WELD').merge_threshold = .0004; m = s.modifiers.new('Cloth thickness', 'SOLIDIFY'); m.thickness = .0014; m.offset = 1
        if close: s.modifiers.new('Smooth', 'SUBSURF').render_levels = 1
        if kind == 'man':
            bk = cloth('#0b0b0c', 'Agal', .5, 1500., finish)
            for z, e in ((.077, .0035), (.0895, .0015)): rows = [[(sin(a)*(.0845+e+cos(s)*.0055), -.013+cos(a)*(.1035+e+cos(s)*.0055), z-.018*cos(a)*-.35+sin(s)*.0055+.0007*sin(a*90+s)) for s in (i/12*TAU for i in range(12))] for a in (j/120*TAU for j in range(121 if close else 121))][::1 if close else 6]; V, G = grid(rows, True); add(mesh('Agal', V, G, bk, coll=coll)).matrix_world = T
    if kind == 'man' and close:  # collar and buttons
        rows = [[(sin(q)*(a+.0015), c+cos(q)*(b+.0015), z) for q in (i/80*TAU for i in range(80))] for z, a, b, c in ((1.520, .0665, .0690, -.030), (1.545, .0605, .0635, -.033), (1.572, .0585, .0620, -.036), (1.574, .0560, .0595, -.036), (1.55, .056, .059, -.034))]; V, G = grid(rows, True); add(mesh('Collar', V, G, cl, coll=coll))
    if not robe:
        tr = cloth('#2f3644', 'Trousers', .2, 1700., finish)
        for k in (-1, 1): A = [(k*.088, 0, .93), (k*.095, -.04*k*st, .50), (k*.095, .12*k*st, .07)]; rows = []; [rows.append([(A[i][0]+(A[i+1][0]-A[i][0])*u+cos(a)*(.092-.032*(i+u)/2+.003*sin((i+u)*22+a*2)), A[i][1]+(A[i+1][1]-A[i][1])*u+sin(a)*(.098-.034*(i+u)/2), A[i][2]+(A[i+1][2]-A[i][2])*u) for a in (j/20*TAU for j in range(20))]) for i in (0, 1) for u in (np.linspace(0, 1, 14)[:-1] if i == 0 else np.linspace(0, 1, 14))]; V, G = grid(rows, True); add(mesh('Leg', V, G, tr, coll=coll))
    sh = cloth('#241c17', 'Shoes', .0, 900., finish)
    for k in (-1, 1): y = .10*k*st+(.05 if robe else .07); rows = [[(k*.095+cos(a)*w, y+L, max(.004, h0+sin(a)*h0)) for a in (i/14*TAU for i in range(14))] for L, w, h0 in ((-.105, .004, .02), (-.095, .032, .036), (-.03, .036, .040), (.05, .045, .032), (.11, .040, .022), (.145, .004, .014))]; V, G = grid(rows, True); add(mesh('Shoe', V, G, sh, coll=coll))
    return O

# ------------------------------------------------------------------ studio
def kelvin(T):
    t = T/100; r = 255 if t <= 66 else 329.7*(t-60)**-.1332; g = 99.47*math.log(t)-161.1 if t <= 66 else 288.1*(t-60)**-.0755; b = 255 if t >= 66 else 138.5*math.log(t-10)-305; return tuple(((min(255, max(0, x))/255+.055)/1.055)**2.4 for x in (r, g, b))
def studio(face, front, size=.25, res=(1080, 1350), samples=256, backdrop=True):
    """three large soft lights and an 85 mm f/2.8 camera, placed from the face, its direction and the head's height in metres"""
    sc = bpy.context.scene; f = Vector(front).normalized(); up = Vector((0, 0, 1)); s = f.cross(up).normalized(); C = Vector(face); k = size/.25
    def area(name, at, sz, W, K): l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sz[0]*k, sz[1]*k; l.energy = W*k*k; l.color = kelvin(K); o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = C+(s*at[0]+f*at[1]+up*at[2])*k; o.rotation_euler = (C-o.location).to_track_quat('-Z', 'Y').to_euler(); return o
    area('Key, warm', (-1.15, 1.25, .75), (.95, 1.3), 30, 5000); area('Fill, cool', (1.7, 1.35, .10), (1.9, 1.9), 11, 7400); area('Rim', (1.05, -1.25, .95), (.35, 1.3), 30, 5600)
    ca = bpy.data.cameras.new('Portrait 85 mm'); co = bpy.data.objects.new('Portrait 85 mm', ca); sc.collection.objects.link(co); ca.lens = 85; ca.sensor_fit = 'VERTICAL' if res[1] > res[0] else 'HORIZONTAL'; ca.sensor_height = ca.sensor_width = 36; d = 1.28*k; co.location = C+f*d+s*.36*k-up*.0; aim = C-up*.030*k; co.rotation_euler = (aim-co.location).to_track_quat('-Z', 'Y').to_euler(); ca.dof.use_dof = True; ca.dof.aperture_fstop = 2.8; ca.dof.aperture_blades = 9; ca.clip_start = .01; sc.camera = co
    eye = C+f*.080*k+s*.030*k; ca.dof.focus_distance = (eye-co.location).dot((aim-co.location).normalized())
    w = bpy.data.worlds.new('Studio'); sc.world = w; w.use_nodes = True; b = next((x for x in w.node_tree.nodes if x.type == 'BACKGROUND'), None) or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (.020, .024, .032, 1); b.inputs[1].default_value = .6
    if not any(l.to_node.type == 'OUTPUT_WORLD' for l in w.node_tree.links): w.node_tree.links.new(b.outputs[0], (next((x for x in w.node_tree.nodes if x.type == 'OUTPUT_WORLD'), None) or w.node_tree.nodes.new('ShaderNodeOutputWorld')).inputs[0])
    if backdrop:
        t = N('Backdrop'); p = t.n('TexCoord', None, 'Object'); n = t.noise(p, .9, 8., .6, .6); m = t.end(t.n('BsdfPrincipled', {'Base Color': t.ramp(n, [(.3, '#3b3a38'), (.5, '#56524c'), (.72, '#6e675d')]), 'Roughness': t.ramp(n, [(.3, .8), (.7, .97)]), 'Normal': t.n('Bump', {'Height': t.noise(p, 9., 8., .6), 'Strength': .4, 'Distance': .02})})); o = mesh('Backdrop', [(-4, 0, -2), (4, 0, -2), (4, 0, 3), (-4, 0, 3)], [(0, 1, 2, 3)], m); o.scale = (k, k, k); o.location = C-f*2.1*k; o.rotation_euler = (0, 0, math.atan2(-s.y, -s.x)); bl = area('Backdrop glow', (-.9, -1.5, .1), (.7, .7), 12, 5000); bl.rotation_euler = ((C-f*2.1*k+s*.25*k)-bl.location).to_track_quat('-Z', 'Y').to_euler()
    r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .01; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 12; c.transmission_bounces = 10; c.caustics_reflective = c.caustics_refractive = False; r.resolution_x, r.resolution_y = res; r.resolution_percentage = 100; r.image_settings.file_format = 'PNG'; v = sc.view_settings; v.view_transform = 'AgX'; v.exposure = .45
    for q in ('AgX - Medium High Contrast', 'Medium High Contrast'):
        try: v.look = q; break
        except TypeError: pass
    pr = bpy.context.preferences.addons['cycles'].preferences
    for q in ('OPTIX', 'CUDA', 'METAL', 'HIP', 'ONEAPI'):
        try: pr.compute_device_type = q
        except TypeError: continue
        pr.get_devices()
        if any(x.type == q for x in pr.devices):
            for x in pr.devices: x.use = x.type == q
            c.device = 'GPU'; break
    return co

# ------------------------------------------------------------------ an existing character
WET = {'cornea', 'corneas', 'eyewet', 'eyegloss', 'eyemoisture', 'eyeocclusion', 'tearline'}
SKIN = {'skin', 'body', 'face', 'head', 'torso', 'arm', 'arms', 'leg', 'legs', 'hand', 'hands', 'ear', 'ears', 'foot', 'feet', 'human'}
def words(name):
    """Char_LeftArm.001 -> char, left, arm. Whole words only, so that a Garment is not an Arm"""
    return [w.lower() for w in re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?![a-z])', name)]
def what(name, material=False):
    w = words(name); j = ''.join(w)
    if WET & set(w) or 'eyewet' in j or 'eyegloss' in j or 'eyemoisture' in j or ('eye' in w and {'outer', 'gloss', 'wet'} & set(w)): return 'cornea'
    if 'skin' in w: return 'skin'
    return 'skin' if SKIN & set(w) and not {'hair', 'lash', 'lashes', 'brow', 'brows', 'eye', 'eyes', 'eyebrow', 'eyebrows', 'eyelash', 'eyelashes', 'teeth', 'tongue', 'suit', 'armor', 'armour', 'band', 'shirt', 'cloth', 'clothes', 'wear', 'scarf'} & set(w) else None
def apply_to_scene(character='', front=(0, -1, 0)):
    """swap skin and cornea materials on what is there; geometry, rig, hair and clothes are left alone"""
    col = bpy.data.collections.get(character); ob = bpy.data.objects.get(character); every = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    L = [o for o in col.all_objects if o.type == 'MESH'] if col else [o for o in ([ob]+list(ob.children_recursive)) if o.type == 'MESH'] if ob else [o for o in bpy.context.selected_objects if o.type == 'MESH'] or every
    generic = lambda m: m is None or set(words(m.name)) <= {'material', 'default', 'mat', 'principled', 'bsdf', 'dots', 'stroke'}
    done = []; co = None
    for o in L:
        if not o.material_slots and what(o.name) == 'skin': o.data.materials.append(None)
        for sl in o.material_slots:
            k = what(o.name) if generic(sl.material) else what(sl.material.name)
            if k == 'cornea': co = co or cornea(); sl.material = co; done.append((o, k))
            elif k == 'skin':
                old = sl.material; tone = (.46, .27, .18); q = next((x for x in old.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None) if old and old.node_tree else None
                img = next((x.image for x in old.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image and any(l.to_socket.name == 'Base Color' for l in x.outputs[0].links)), None) if q else None
                if q and not q.inputs['Base Color'].is_linked and max(q.inputs['Base Color'].default_value[:3])-min(q.inputs['Base Color'].default_value[:3]) > .03: tone = q.inputs['Base Color'].default_value[:3]
                m = skin(tone, name='Skin '+o.name); done.append((o, k)); sl.material = m
                if img:  # keep a painted skin texture as the base tone
                    nt = m.node_tree; rgbn = next(x for x in nt.nodes if x.type == 'RGB'); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img; [nt.links.new(ti.outputs[0], l.to_socket) for l in list(rgbn.outputs[0].links)]
    if not done: print('HUMAN: no skin or cornea found. Set CHARACTER, or select the character and name its materials "skin" and "cornea".'); return False
    S = [o for o, k in done if k == 'skin'] or [o for o, _ in done]; pts = np.array([o.matrix_world @ v.co for o in S for v in o.data.vertices]); every = np.array([o.matrix_world @ Vector(c) for o in L for c in o.bound_box]); z1 = pts[:, 2].max(); H = every[:, 2].max()-every[:, 2].min(); hh = H/7.3 if H > 1.1*(pts[:, 0].max()-pts[:, 0].min()) and H > .8 else min(H, .27); top = pts[pts[:, 2] > z1-hh]; f = Vector(front).normalized(); s = f.cross(Vector((0, 0, 1))); c = top.mean(0); face = Vector((c[0], c[1], z1-hh*.52)); k = hh/.25
    for o in {o for o, a in done if a == 'skin'}:  # paint the masks from the position on the head
        q = np.array([o.matrix_world @ v.co for v in o.data.vertices])-np.array(face); P = np.column_stack([q@np.array(s), q@np.array(f), q[:, 2]])/k
        for a, v in masks(P).items():
            if a in ('oil', 'red'): (o.data.attributes.get(a) or o.data.attributes.new(a, 'FLOAT', 'POINT')).data.foreach_set('value', v.astype(np.float32))
    studio(face, f, hh); print('HUMAN: updated', ', '.join(sorted({f'{o.name} ({k})' for o, k in done}))); return True
def main(a):
    opt = lambda k, d: a[a.index(k)+1] if k in a else d; kinds = [x for x in a if x in ('man', 'woman', 'guest')] or ['man']; out = os.path.abspath(opt('--out', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'renders'))); os.makedirs(out, exist_ok=True); res = tuple(int(x) for x in opt('--res', '1080x1350').split('x'))
    for kind in kinds:
        t = time.time()
        for c in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
            for x in list(c): c.remove(x)
        figure(kind, int(opt('--seed', 1)), 1); studio((0, 0, HZ), (0, 1, 0), .25, res, int(opt('--samples', 256)))
        if '--save' in a: d = os.path.abspath(opt('--save', '')); os.makedirs(d, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(d, f'portrait-{kind}.blend'), compress=True, copy=True)
        bpy.context.scene.render.filepath = os.path.join(out, f'portrait-{kind}.png'); bpy.ops.render.render(write_still=True); print(f'PORTRAIT {kind}: {time.time()-t:.0f}s', flush=True)
if __name__ == '__main__':
    if '--' in sys.argv: main(sys.argv[sys.argv.index('--')+1:])
    else: apply_to_scene(CHARACTER, FRONT)
