"""Photorealistic Cycles scenes of every place on the site.

    Blender -b --factory-startup -P blender/photoreal.py -- [place ids | all] [options]
      --res 1600x900   --samples 160   --out folder   --save folder (also keep each scene as a .blend)
      --hour day|dusk  (default: what suits the place)   --blur 2.5 (background blur, pixels)   --cpu

From Blender's Text Editor: set PLACE below, keep this file next to kit.py and sites*.py, press Run. The scene is built and left open; F12 renders it.

The shapes come from sites*.py (published sizes, see SOURCES.md). This file replaces everything that made them look like game models:
  * edges are welded and rounded with bmesh bevels, then broken up with DISPLACE (Clouds, Voronoi); organic things get SUBSURF
  * plants are modelled leaf by leaf; loose stones lie on open ground
  * every surface is a layered node tree: no material has a single flat colour or roughness
  * sun and sky are Blender's physical atmosphere; interiors use large area lights with colour temperatures
Blender 5 renamed two things: Musgrave is now the fractal modes of the Noise node, and the Nishita sky is SINGLE_/MULTIPLE_SCATTERING. Older names are used when an older Blender runs this."""
import bpy, bmesh, sys, os, math, random, time, tempfile
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
PLACE = 'souq'
here = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() and os.path.exists(__file__) else os.path.dirname(bpy.context.space_data.text.filepath)
sys.path.insert(0, here); sys.dont_write_bytecode = True
import kit, human, movers, props, sites, sites_b, sites_c, sites_d
from kit import mix, rgb, lerp, smooth, ell, cos, sin, pi, TAU
movers.HD = True
INDOOR = {'villaggio', 'mallqatar', 'festival'}
DUSK = {'corniche', 'lusail', 'souq'}
SUN = dict(dunes=(13, 100), inland=(16, 105), fuwairit=(14, 95), serra=(17, 110), jassasiya=(27, 80), msheireb=(52, 150), zubarah=(24, 120), barzan=(24, 120), film=(22, 105), camels=(20, 120), torch=(20, 115))  # elevation, degrees round from the view direction
CAM = dict(mallqatar=dict(d=30, t=[0, 2, 6.5], el=.14))  # the web viewer sees through the backs of walls; a real camera has to stand in the room
OLD = bpy.app.version < (4, 1, 0)

# ------------------------------------------------------------------ node helpers
lin = lambda c: tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in rgb(c))
def kelvin(T):
    t = T/100; r = 255 if t <= 66 else 329.7*(t-60)**-.1332; g = 99.47*math.log(t)-161.1 if t <= 66 else 288.1*(t-60)**-.0755; b = 255 if t >= 66 else 138.5*math.log(t-10)-305
    return lin(tuple(min(1, max(0, x/255)) for x in (r, g, b)))
class Tree:
    def __init__(s, t): s.t = t; t.nodes.clear()
    def n(s, kind, inp=None, out=0, **at):
        x = s.t.nodes.new('ShaderNode'+kind)
        for k, v in at.items(): setattr(x, k, v)
        for k, v in (inp or {}).items(): s.put(x.inputs[k], v)
        return x if out is None else x.outputs[out]
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif sock.type == 'RGBA': sock.default_value = (*(lin(v) if isinstance(v, str) else v), 1)[:4]
        else: sock.default_value = v
    def m(s, op, a, b=0., c=0., clamp=False): return s.n('Math', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp)
    def ramp(s, f, stops, ease='LINEAR'):
        x = s.n('ValToRGB', {'Fac': f}, None); r = x.color_ramp; r.interpolation = ease
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops): e.position = p; e.color = (c, c, c, 1) if isinstance(c, (int, float)) else (*(lin(c) if isinstance(c, str) else c), 1)
        return x.outputs[0]
    def mix(s, a, b, f, how='MIX'):
        x = s.n('Mix', None, None, data_type='RGBA', blend_type=how, clamp_factor=True); s.put(x.inputs[0], f); s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def fractal(s, v, scale, detail=8., rough=.55, kind='FBM', dist=0., lac=2.1):
        """multi-fractal noise: the Noise node's fractal modes, or Musgrave where that still exists"""
        if OLD: return s.m('MULTIPLY_ADD', s.n('TexMusgrave', {'Vector': v, 'Scale': scale, 'Detail': detail, 'Dimension': 1.-rough*.6, 'Lacunarity': lac}, musgrave_type={'FBM': 'FBM', 'RIDGED_MULTIFRACTAL': 'RIDGED_MULTIFRACTAL', 'HETERO_TERRAIN': 'HETERO_TERRAIN'}[kind]), .5, .5)
        return s.n('TexNoise', {'Vector': v, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Lacunarity': lac, 'Distortion': dist}, noise_type=kind, **({'normalize': True} if kind == 'FBM' else {}))
    def scale(s, v, k): return s.n('Mapping', {'Vector': v, 'Scale': k})
    def bump(s, h, strength, dist, normal=None): return s.n('Bump', {'Height': h, 'Strength': strength, 'Distance': dist, **({'Normal': normal} if normal else {})})
HAZE = {'col': (.6, .7, .8), 'k': .0006}; NIGHT = 0.
def finish(t, shader):
    """aerial perspective: distance fades to the colour of the real horizon, for camera rays only"""
    lp = t.n('LightPath', None, None); d = t.n('CameraData', None, 'View Distance'); f = t.m('SUBTRACT', 1., t.m('EXPONENT', t.m('MULTIPLY', d, -HAZE['k']))); f = t.m('MULTIPLY', f, lp.outputs['Is Camera Ray'])
    t.n('OutputMaterial', {'Surface': t.n('MixShader', {0: f, 1: shader, 2: t.n('Emission', {'Color': HAZE['col'], 'Strength': 1.})})}, None)

# ------------------------------------------------------------------ materials
# albedo, roughness low/high, [bump scale, strength, metres], dirt, dust, corner radius, pattern, metallic
SPEC = dict(
 plaster=(.62, .78, .97, (5., .55, .03), '#4a3522', '#c9ab7c', .05, None, 0),   stone=(.60, .62, .92, (9., .5, .018), '#4b3f2f', '#bfa67d', .022, 'ashlar', 0),
 concrete=(.60, .42, .82, (7., .3, .010), '#4a453c', '#b7a98c', .03, 'panel', 0), paving=(.52, .38, .80, (14., .35, .006), '#3f382e', '#bfa67d', .01, 'pave', 0),
 asphalt=(.55, .70, .95, (60., .7, .006), '#1d1d1f', '#a08f73', .01, None, 0),  rock=(.58, .82, .98, (2.2, .9, .10), '#4b3a26', '#d2b98f', 0, 'strata', 0),
 wood=(.62, .45, .80, (6., .5, .008), '#1d120a', '#a58d6c', .012, 'grain', 0),  metal=(.62, .22, .52, (30., .12, .002), '#3a3733', '#b3a180', .015, 'brushed', .85),
 gold=(.80, .16, .40, (24., .12, .002), '#5a3a10', '#caa15a', .015, None, 1),   corten=(1.0, .72, .95, (18., .5, .004), '#2a120a', '#c98a5a', .008, 'rust', 0),
 tile=(.60, .45, .85, (8., .5, .02), '#3b1d12', '#a98a66', .015, 'roof', 0),    fabric=(.70, .80, .97, (90., .25, .002), '#6b5a43', '#d8c8a8', .01, 'weave', 0),
 paint=(.70, .32, .62, (40., .10, .001), '#3c342a', '#b9a888', .012, None, 0),  cloth=(.72, .82, .98, (7., .7, .03), '#6b6256', '#cfc4b0', 0, 'folds', 0),
 skin=(.60, .42, .60, (60., .12, .001), '#5a3524', '#c79a78', 0, None, 0),      hide=(.60, .75, .95, (22., .5, .012), '#5a3f22', '#d2b080', 0, 'fur', 0),
 rubber=(.60, .65, .90, (50., .3, .002), '#0a0a0a', '#8d7d65', .01, None, 0),   gelcoat=(.74, .08, .30, (3., .04, .002), '#5b5a55', '#cfcabd', .02, None, 0),
 bark=(.60, .80, .98, (9., .9, .02), '#2b1f14', '#a89272', 0, 'bark', 0),       carpaint=(.80, .16, .34, (70., .03, .0005), '#3b352b', '#b9a585', .02, 'car', 0))
def pbr(name):
    al, r0, r1, (bs, bk, bd), dirt, dust, rad, pat, met = SPEC[name]; ma = bpy.data.materials.new('PR_'+name); ma.use_nodes = True; t = Tree(ma.node_tree)
    geo = t.n('NewGeometry', None, None); pos = t.n('TexCoord', None, 'Object'); uv = t.n('UVMap', uv_map='uv'); tint = t.n('Attribute', None, 'Color', attribute_name='tint'); ob = t.n('ObjectInfo', None, None)
    if name in ('carpaint', 'cloth', 'gelcoat'): tint = t.mix(tint, ob.outputs['Color'], 1., 'MULTIPLY')
    # three scales of variation: metres, decimetres, grain
    big = t.fractal(pos, .16 if rad else .22, 7., .6, dist=.6); mid = t.fractal(pos, 1.7, 9., .62, 'HETERO_TERRAIN' if not OLD else 'FBM', dist=.3); mid = t.m('MULTIPLY', mid, .55); fine = t.fractal(pos, bs*4, 6., .65)
    col = t.mix(tint, (al, al, al), 1., 'MULTIPLY')
    col = t.mix(col, t.ramp(big, [(.28, .70), (.5, 1.), (.74, 1.22)]), .85, 'MULTIPLY'); col = t.mix(col, t.ramp(fine, [(.3, .82), (.7, 1.12)]), .7, 'MULTIPLY')
    col = t.mix(col, t.mix(col, dust, .7), t.ramp(mid, [(.35, 0.), (.72, .55)]))
    h = t.m('ADD', t.m('MULTIPLY', t.fractal(pos, bs, 9., .6), .7), t.m('MULTIPLY', fine, .3)); rough = t.m('MULTIPLY_ADD', t.ramp(t.fractal(pos, bs*.7, 7., .6), [(.3, 0.), (.7, 1.)]), r1-r0, r0); metal = met
    hbig = None
    if pat in ('ashlar', 'pave', 'panel'):
        w, hh, mo, off = dict(ashlar=(.86, .40, .010, .5), pave=(.60, .60, .007, .5), panel=(2.4, 1.2, .006, 0.))[pat]
        b = t.n('TexBrick', {'Vector': t.mix(uv, t.n('TexNoise', {'Vector': pos, 'Scale': 3.}, 1), .006, 'LINEAR_LIGHT'), 'Color1': (.74, .74, .74), 'Color2': (1.14, 1.12, 1.08), 'Mortar': (.42, .39, .34), 'Scale': 1., 'Mortar Size': mo, 'Mortar Smooth': .35, 'Brick Width': w, 'Row Height': hh}, None, offset=off)
        col = t.mix(col, b.outputs[0], dict(ashlar=.85, pave=.8, panel=.5)[pat], 'MULTIPLY'); hbig = t.m('SUBTRACT', 1., b.outputs['Fac' if 'Fac' in b.outputs else 1]); rough = t.m('ADD', rough, t.m('MULTIPLY', b.outputs['Fac' if 'Fac' in b.outputs else 1], .15), clamp=True)
    elif pat == 'strata':
        v = t.scale(pos, (.35, .35, 2.6)); st = t.fractal(v, 1.1, 10., .62, dist=1.1); col = t.mix(col, t.ramp(st, [(.3, .62), (.48, 1.05), (.55, .8), (.72, 1.18)]), .8, 'MULTIPLY'); cr = t.n('TexVoronoi', {'Vector': t.mix(pos, t.n('TexNoise', {'Vector': pos, 'Scale': 1.2, 'Detail': 6.}, 1), .25, 'LINEAR_LIGHT'), 'Scale': .9}, feature='DISTANCE_TO_EDGE'); k = t.ramp(cr, [(0., 0.), (.035, 1.)]); col = t.mix(col, t.ramp(k, [(0., .45), (1., 1.)]), .8, 'MULTIPLY'); hbig = t.m('ADD', t.m('MULTIPLY', k, .5), st)
    elif pat in ('grain', 'bark'):
        v = t.scale(pos, (9., 9., .7) if pat == 'bark' else (2.2, 14., 14.)); g = t.fractal(v, 1.2, 9., .6, dist=1.6); col = t.mix(col, t.ramp(g, [(.3, .45), (.5, .95), (.7, 1.25)]), .85, 'MULTIPLY'); hbig = g
    elif pat == 'brushed': g = t.fractal(t.scale(pos, (3., 3., 70.)), 1.5, 5., .6); rough = t.m('ADD', rough, t.m('MULTIPLY_ADD', g, .22, -.11), clamp=True); col = t.mix(col, t.ramp(g, [(.35, .86), (.65, 1.1)]), .6, 'MULTIPLY')
    elif pat == 'rust': g = t.fractal(t.scale(pos, (1.6, 1.6, .75)), 1.1, 11., .66, dist=.5); col = t.mix(col, t.ramp(g, [(.25, '#6b3420'), (.42, '#9a5230'), (.55, '#b9683a'), (.72, '#d39458')]), .8); hbig = g
    elif pat == 'roof':
        s = t.n('SeparateXYZ', {0: uv}, None); w = t.m('ABSOLUTE', t.m('SINE', t.m('MULTIPLY', s.outputs[0], pi/.24))); r = t.m('FRACT', t.m('DIVIDE', s.outputs[1], .34)); hbig = t.m('ADD', w, t.m('MULTIPLY', t.m('SUBTRACT', 1., r), .6)); wn = t.n('TexWhiteNoise', {'Vector': t.n('CombineXYZ', {0: t.m('FLOOR', t.m('DIVIDE', s.outputs[0], .24)), 1: t.m('FLOOR', t.m('DIVIDE', s.outputs[1], .34))})}, 0, noise_dimensions='2D'); col = t.mix(col, t.ramp(wn, [(0., .7), (1., 1.25)]), .8, 'MULTIPLY'); col = t.mix(col, t.ramp(w, [(0., .35), (.4, 1.)]), .8, 'MULTIPLY')
    elif pat == 'weave': w = t.m('ADD', t.m('SINE', t.m('MULTIPLY', t.n('SeparateXYZ', {0: uv}, 0), 260.)), t.m('SINE', t.m('MULTIPLY', t.n('SeparateXYZ', {0: uv}, 1), 260.))); h = t.m('MULTIPLY_ADD', w, .15, h); hbig = t.fractal(t.scale(pos, (.5, .5, 1.)), .8, 4., .5)
    elif pat == 'folds': hbig = t.fractal(t.scale(pos, (6., 6., .5)), 1.6, 3., .5, dist=.5); col = t.mix(col, t.ramp(hbig, [(.35, .72), (.6, 1.05)]), .7, 'MULTIPLY')
    elif pat == 'fur': hbig = t.fractal(t.scale(pos, (3., 3., 14.)), 6., 6., .7)
    # rain and dust run down walls; dirt sits in corners (ambient occlusion); corners are rubbed lighter (rounded normal against the true one)
    if name in ('plaster', 'stone', 'concrete', 'metal', 'tile', 'gold', 'corten', 'paint'):
        st = t.fractal(t.scale(pos, (1., 1., .06)), 2.6, 8., .62); up = t.m('ABSOLUTE', t.n('SeparateXYZ', {0: geo.outputs['Normal']}, 2)); col = t.mix(col, dirt, t.m('MULTIPLY', t.ramp(st, [(.54, 0.), (.80, .42)]), t.m('SUBTRACT', 1., up, clamp=True)))
    if name not in ('skin', 'cloth', 'hide'):
        ao = t.n('AmbientOcclusion', {'Distance': .7 if rad > .02 else .25}, 1, samples=4); col = t.mix(col, dirt, t.m('MULTIPLY', t.ramp(ao, [(.25, .75), (.85, 0.)]), t.ramp(mid, [(.2, .45), (.6, 1.)])))
    nrm = None
    if rad:
        nrm = t.n('Bevel', {'Radius': rad*1.3}, samples=4); wear = t.m('SUBTRACT', 1., t.n('VectorMath', {0: nrm, 1: geo.outputs['Normal']}, 1, operation='DOT_PRODUCT')); wear = t.m('MULTIPLY', t.ramp(wear, [(.01, 0.), (.16, 1.)]), t.ramp(fine, [(.42, 0.), (.62, .55)])); col = t.mix(col, t.mix(col, (1.6, 1.5, 1.35), 1., 'MULTIPLY'), wear)
    if hbig is not None: nrm = t.bump(hbig, .6 if pat not in ('strata', 'folds') else .8, dict(ashlar=.012, pave=.006, panel=.006, strata=.12, grain=.006, bark=.03, rust=.002, roof=.05, weave=.03, folds=.035, fur=.01)[pat], nrm)
    nrm = t.bump(h, bk, bd, nrm)
    inp = {'Base Color': col, 'Roughness': rough, 'Metallic': metal, 'Normal': nrm}
    if pat == 'car' or name == 'gelcoat': inp.update({'Coat Weight': 1., 'Coat Roughness': t.ramp(fine, [(.3, .02), (.8, .14)])})
    if name == 'skin': inp.update({'Subsurface Weight': .12, 'Subsurface Radius': (.012, .004, .002)})
    if name in ('fabric', 'cloth'): inp.update({'Sheen Weight': .25, 'Sheen Roughness': .5})
    sh = t.n('BsdfPrincipled', inp)
    if name == 'fabric': sh = t.n('MixShader', {0: .28, 1: sh, 2: t.n('BsdfTranslucent', {'Color': col, 'Normal': nrm})})
    finish(t, sh); return ma
def ground_mat(name):
    """sand and grass: big shapes are geometry, ripples and grain are here"""
    ma = bpy.data.materials.new('PR_'+name); ma.use_nodes = True; t = Tree(ma.node_tree); pos = t.n('TexCoord', None, 'Object'); tint = t.n('Attribute', None, 'Color', attribute_name='tint'); d = t.n('CameraData', None, 'View Distance'); near = t.m('EXPONENT', t.m('MULTIPLY', d, -1/90.))
    big = t.fractal(pos, .035, 9., .6, dist=.8); mid = t.fractal(pos, .5, 9., .62); grain = t.fractal(pos, 55., 4., .7)
    if name == 'sand':
        col = t.mix(tint, (.56, .54, .50), 1., 'MULTIPLY'); col = t.mix(col, t.ramp(big, [(.3, .72), (.5, 1.), (.72, 1.2)]), .8, 'MULTIPLY'); col = t.mix(col, t.ramp(mid, [(.3, (.80, .76, .70)), (.55, (1., 1., 1.)), (.75, (1.14, 1.1, 1.04))]), .8, 'MULTIPLY'); col = t.mix(col, t.ramp(grain, [(.35, .74), (.5, 1.), (.68, 1.25)]), t.m('MULTIPLY', near, .8), 'MULTIPLY')
        warp = t.mix(pos, t.n('TexNoise', {'Vector': pos, 'Scale': .35, 'Detail': 5.}, 1), .9, 'LINEAR_LIGHT'); rip = t.n('TexWave', {'Vector': t.n('Mapping', {'Vector': warp, 'Rotation': (0, 0, .5)}), 'Scale': 1.15, 'Distortion': 2.2, 'Detail': 3., 'Detail Scale': 1.4}, 1, wave_profile='SIN'); mask = t.m('MULTIPLY', t.ramp(t.fractal(pos, .06, 6.), [(.38, .08), (.62, 1.)]), t.m('EXPONENT', t.m('MULTIPLY', d, -1/160.)))
        n = t.bump(t.m('MULTIPLY', rip, mask), .7, .045); n = t.bump(t.fractal(pos, .9, 9., .62), .7, .14, n); n = t.bump(grain, .35, .004, n); rough = t.ramp(mid, [(.3, .82), (.7, 1.)])
        sh = t.n('BsdfPrincipled', {'Base Color': col, 'Roughness': rough, 'Normal': n, 'Diffuse Roughness': .6} if not OLD else {'Base Color': col, 'Roughness': rough, 'Normal': n})
    else:
        b = t.fractal(t.scale(pos, (1., 1., .3)), 26., 6., .75); col = t.mix(tint, (.34, .40, .26), 1., 'MULTIPLY'); col = t.mix(col, t.ramp(b, [(.3, .35), (.5, .95), (.72, 1.5)]), .85, 'MULTIPLY'); col = t.mix(col, t.ramp(mid, [(.3, '#5d5a2a'), (.5, '#5f7a34'), (.7, '#8a8f4d')]), .35); col = t.mix(col, t.ramp(big, [(.3, .7), (.7, 1.25)]), .8, 'MULTIPLY')
        n = t.bump(b, .9, .05); n = t.bump(mid, .4, .1, n); sh = t.n('BsdfPrincipled', {'Base Color': col, 'Roughness': t.ramp(b, [(.3, .95), (.7, .6)]), 'Normal': n, 'Sheen Weight': .3})
    finish(t, sh); return ma
def leaf_mat():
    ma = bpy.data.materials.new('PR_leafy'); ma.use_nodes = True; t = Tree(ma.node_tree); pos = t.n('TexCoord', None, 'Object'); o = t.n('ObjectInfo', None, None); tint = t.n('Attribute', None, 'Color', attribute_name='tint'); isl = t.n('NewGeometry', None, 'Random Per Island')
    col = t.mix(tint, t.ramp(isl, [(0., (.40, .46, .30)), (.55, (.72, .74, .52)), (.93, (.95, .88, .55)), (1., (.95, .62, .28))]), 1., 'MULTIPLY'); col = t.mix(col, t.ramp(o.outputs['Random'], [(0., (.78, .86, .80)), (1., (1.15, 1.06, .85))]), 1., 'MULTIPLY'); n = t.fractal(pos, 30., 6., .6); col = t.mix(col, t.ramp(n, [(.3, .7), (.7, 1.2)]), .7, 'MULTIPLY'); col = t.mix(col, '#a8946d', t.ramp(t.fractal(pos, 2., 5.), [(.45, 0.), (.8, .28)]))
    nr = t.bump(n, .4, .004); a = t.n('BsdfPrincipled', {'Base Color': col, 'Roughness': t.ramp(n, [(.3, .32), (.7, .62)]), 'Normal': nr}); b = t.n('BsdfTranslucent', {'Color': t.mix(col, (1.25, 1.35, .55), 1., 'MULTIPLY'), 'Normal': nr}); finish(t, t.n('MixShader', {0: .36, 1: a, 2: b})); return ma
def glass_mat(name='glass'):
    ma = bpy.data.materials.new('PR_'+name); ma.use_nodes = True; t = Tree(ma.node_tree); pos = t.n('TexCoord', None, 'Object'); tint = t.n('Attribute', None, 'Color', attribute_name='tint'); sm = t.fractal(pos, 1.1, 8., .6, dist=.4); du = t.fractal(pos, 9., 8., .65)
    col = t.mix(t.mix(tint, (.20, .22, .24), 1., 'MULTIPLY'), t.ramp(sm, [(.3, .55), (.7, 1.35)]), .8 if name == 'glass' else .2, 'MULTIPLY'); dust = t.ramp(du, [(.48, 0.), (.85, .22 if name == 'glass' else .05)]); col = t.mix(col, '#a99878', dust); r = t.m('MULTIPLY_ADD', t.ramp(sm, [(.35, 0.), (.7, 1.)]), .10, .015); r = t.m('ADD', r, t.m('MULTIPLY', dust, .6), clamp=True); n = t.bump(t.fractal(pos, .45, 3., .5), .12, .03)
    inp = {'Base Color': col, 'Roughness': r, 'Normal': n, 'IOR': 1.75, 'Coat Weight': 1., 'Coat Roughness': .02, 'Coat Normal': n}
    if NIGHT and name == 'glass': inp.update({'Emission Color': t.ramp(sm, [(.3, '#ff9d4a'), (.7, '#ffd9a0')]), 'Emission Strength': t.m('MULTIPLY', t.ramp(sm, [(.35, .2), (.65, 1.)]), NIGHT*.5)})
    finish(t, t.n('BsdfPrincipled', inp)); return ma
def facade_mat(name):
    """curtain wall (tower), windows in a wall (punched), triangular screen (tri): each bay gets its own glass, tilt, blind and light"""
    ma = bpy.data.materials.new('PR_'+name); ma.use_nodes = True; t = Tree(ma.node_tree); pos = t.n('TexCoord', None, 'Object'); uv = t.n('SeparateXYZ', {0: t.n('UVMap', uv_map='uv')}, None); tint = t.n('Attribute', None, 'Color', attribute_name='tint'); big = t.fractal(pos, .05, 8., .6); fine = t.fractal(pos, 3., 8., .6); st = t.fractal(t.scale(pos, (1., 1., .03)), .8, 7., .6)
    if name == 'tri':
        u = t.m('MULTIPLY', uv.outputs[0], 8.); v = t.m('MULTIPLY', uv.outputs[1], 8.); p = t.m('SUBTRACT', u, t.m('MULTIPLY', v, .5)); fp, fq = t.m('FRACT', p), t.m('FRACT', v); up = t.m('GREATER_THAN', t.m('ADD', fp, fq), 1.)
        fold = lambda x: t.m('ADD', t.m('MULTIPLY', x, t.m('SUBTRACT', 1., up)), t.m('MULTIPLY', t.m('SUBTRACT', 1., x), up)); a, b = fold(fp), fold(fq); e = t.m('MINIMUM', t.m('MINIMUM', a, b), t.m('SUBTRACT', 1., t.m('ADD', a, b)))
        rnd = t.n('TexWhiteNoise', {'Vector': t.n('CombineXYZ', {0: t.m('FLOOR', p), 1: t.m('FLOOR', v), 2: up})}, 0); hole = t.m('SMOOTH_MIN' if False else 'GREATER_THAN', e, t.m('MULTIPLY_ADD', rnd, .22, .13)); joint = t.ramp(e, [(.0, 0.), (.03, 1.)])
        col = t.mix(tint, (.78, .78, .78), 1., 'MULTIPLY'); col = t.mix(col, t.ramp(rnd, [(0., .86), (1., 1.1)]), .8, 'MULTIPLY'); col = t.mix(col, t.ramp(big, [(.3, .82), (.7, 1.1)]), .8, 'MULTIPLY'); col = t.mix(col, '#8d7a5c', t.ramp(st, [(.52, 0.), (.85, .35)])); col = t.mix(col, t.ramp(joint, [(0., .4), (1., 1.)]), .8, 'MULTIPLY'); col = t.mix(col, (.018, .02, .022), hole)
        g = t.ramp(t.n('SeparateColor', {0: tint}, 'Saturation' if False else 2, mode='HSV') if False else t.m('SUBTRACT', t.n('SeparateColor', {0: tint}, 0), t.n('SeparateColor', {0: tint}, 2)), [(.25, 0.), (.45, .85)]); h = t.m('MULTIPLY', t.m('SUBTRACT', 1., hole), joint)
        inp = {'Base Color': col, 'Metallic': t.m('MULTIPLY', g, t.m('SUBTRACT', 1., hole)), 'Roughness': t.m('MULTIPLY_ADD', fine, .3, .18), 'Normal': t.bump(h, .9, .25)}
        if NIGHT: inp.update({'Emission Color': '#ffbf74', 'Emission Strength': t.m('MULTIPLY', hole, NIGHT*.6)})
        finish(t, t.n('BsdfPrincipled', inp)); return ma
    cw, ch, fw, sill, head = (1.5, 3.9, .045, .16, .985) if name == 'tower' else (3.6, 3.7, .27, .26, .80)
    cu, cv = t.m('DIVIDE', uv.outputs[0], cw), t.m('DIVIDE', uv.outputs[1], ch); fu, fv = t.m('FRACT', cu), t.m('FRACT', cv); cell = t.n('CombineXYZ', {0: t.m('FLOOR', cu), 1: t.m('FLOOR', cv)}); w1 = t.n('TexWhiteNoise', {'Vector': cell}, None); r1 = w1.outputs[0]; r2 = t.n('SeparateColor', {0: w1.outputs[1]}, 1); r3 = t.n('SeparateColor', {0: w1.outputs[1]}, 2)
    inside = lambda x, lo, hi: t.m('MULTIPLY', t.m('GREATER_THAN', x, lo), t.m('LESS_THAN', x, hi)); win = t.m('MULTIPLY', inside(fu, fw, 1-fw), inside(fv, sill, head)); mull = t.m('MULTIPLY', win, inside(fu, .488, .512)) if name == 'punched' else 0.
    glass = t.m('SUBTRACT', win, mull) if name == 'punched' else win
    wall = t.mix(tint, (.60, .60, .60) if name == 'punched' else (.42, .44, .45), 1., 'MULTIPLY'); wall = t.mix(wall, t.ramp(big, [(.3, .78), (.7, 1.15)]), .85, 'MULTIPLY'); wall = t.mix(wall, t.ramp(fine, [(.3, .85), (.7, 1.1)]), .7, 'MULTIPLY'); wall = t.mix(wall, '#6b5a43', t.ramp(st, [(.5, 0.), (.85, .4)]))
    gc = t.mix(t.mix(tint, (.10, .12, .135), 1., 'MULTIPLY'), t.ramp(r1, [(0., .5), (1., 1.6)]), .9, 'MULTIPLY'); blind = t.m('MULTIPLY', t.m('GREATER_THAN', r2, .72), t.m('GREATER_THAN', fv, t.m('MULTIPLY_ADD', r3, .5, .35))); gc = t.mix(gc, '#b9b2a2', t.m('MULTIPLY', blind, .5)); gc = t.mix(gc, '#9d8d70', t.ramp(st, [(.55, 0.), (.9, .25)]))
    tilt = t.m('ADD', t.m('MULTIPLY', fu, t.m('SUBTRACT', r1, .5)), t.m('MULTIPLY', fv, t.m('SUBTRACT', r2, .5))); hh = t.m('ADD', t.m('MULTIPLY', tilt, t.m('MULTIPLY', glass, .10)), t.m('SUBTRACT', 1., glass)); n = t.bump(hh, .8, .16 if name == 'punched' else .07)
    inp = {'Base Color': t.mix(wall, gc, glass), 'Roughness': t.m('ADD', t.m('MULTIPLY', glass, t.m('MULTIPLY_ADD', r3, .06, .02)), t.m('MULTIPLY', t.m('SUBTRACT', 1., glass), t.m('MULTIPLY_ADD', fine, .3, .5 if name == 'punched' else .25))), 'Metallic': t.m('MULTIPLY', t.m('SUBTRACT', 1., glass), 0. if name == 'punched' else .6), 'IOR': 1.8, 'Normal': n, 'Coat Weight': glass, 'Coat Roughness': .02}
    if NIGHT: lit = t.m('MULTIPLY', t.m('GREATER_THAN', r3, .70), glass); inp.update({'Emission Color': t.ramp(r1, [(0., '#ff9c48'), (.6, '#ffd6a0'), (1., '#e8f0ff')]), 'Emission Strength': t.m('MULTIPLY', lit, t.m('MULTIPLY_ADD', r2, NIGHT*.55, NIGHT*.08))})
    finish(t, t.n('BsdfPrincipled', inp)); return ma
def water_mat(w):
    ma = bpy.data.materials.new('PR_water'); ma.use_nodes = True; t = Tree(ma.node_tree); pos = t.n('NewGeometry', None, 'Position'); dep = t.n('Attribute', None, 'Fac', attribute_name='depth'); d = t.n('CameraData', None, 'View Distance'); deep, shal = lin(w.get('deep', '#0c4a5c')), lin(mix(w.get('shal', '#2f9a9c'), '#5f7466', .4)); calm = w.get('calm', .35)
    big = t.fractal(pos, .012, 7., .6, dist=.7); q = t.m('ADD', dep, t.m('MULTIPLY_ADD', t.fractal(pos, .12, 6.), .9, -.45)); col = t.ramp(t.m('DIVIDE', q, 6.), [(0., '#9c8a63'), (.07, tuple(x*.42 for x in shal)), (.45, tuple(a*.16+b*.36 for a, b in zip(shal, deep))), (1., tuple(x*.38 for x in deep))]); col = t.mix(col, t.ramp(big, [(.3, .75), (.7, 1.2)]), .8, 'MULTIPLY')
    fade = t.m('EXPONENT', t.m('MULTIPLY', d, -1/700.)); n = t.bump(t.fractal(t.scale(pos, (1., 1.7, 1.)), .11, 5., .5, dist=.5), .55, calm*1.5); n = t.bump(t.fractal(t.scale(pos, (1., 1.5, 1.)), .75, 6., .6, dist=.4), .55, calm*.34, n); n = t.bump(t.fractal(pos, 4.5, 5., .6), t.m('MULTIPLY', fade, .45), calm*.06, n)
    r = t.m('MULTIPLY_ADD', t.ramp(big, [(.35, 0.), (.7, 1.)]), .08, .03); r = t.m('ADD', r, t.m('MULTIPLY', t.m('SUBTRACT', 1., fade), .10)); finish(t, t.n('BsdfPrincipled', {'Base Color': col, 'Roughness': r, 'IOR': 1.333, 'Normal': n})); return ma
def light_mat(name, k):
    """lamps, skylights and lit shopfronts, uneven like real diffusers"""
    ma = bpy.data.materials.new('PR_'+name); ma.use_nodes = True; t = Tree(ma.node_tree); pos = t.n('TexCoord', None, 'Object'); tint = t.n('Attribute', None, 'Color', attribute_name='tint'); n = t.fractal(pos, .35 if name == 'screen' else 6., 6., .6); g = t.ramp(n, [(.25, .55), (.7, 1.15)])
    finish(t, t.n('BsdfPrincipled', {'Base Color': t.mix(tint, g, .8, 'MULTIPLY'), 'Roughness': t.m('MULTIPLY_ADD', n, .3, .1), 'Emission Color': tint, 'Emission Strength': t.m('MULTIPLY', g, k), 'Normal': t.bump(n, .1, .01)})); return ma
CACHE = {}
def material(name, site=None):
    if name not in CACHE:
        CACHE[name] = pbr(name) if name in SPEC else ground_mat(name) if name in ('sand', 'grass') else leaf_mat() if name in ('leaf', 'leafy') else glass_mat(name) if name in ('glass', 'carglass') else facade_mat(name) if name in ('tower', 'punched', 'tri') else light_mat(name, dict(bulb=1.5 if site in INDOOR else NIGHT*3+.6, headlamp=.4 + NIGHT*8, screen=1.1 if site == 'villaggio' else 2.2 if site in INDOOR else .5)[name])
    return CACHE[name]

# ------------------------------------------------------------------ geometry
FACADE = {'tower', 'punched', 'tri', 'screen', 'bulb', 'headlamp', 'leafy'}
LOOSE = {'plaster': ((1.6, .055), (.35, .012)), 'stone': ((2.2, .018), (.3, .006)), 'rock': ((2.4, .30), (.55, .10)), 'sand': ((3.2, .05), None), 'fabric': ((2.6, .10), None), 'corten': ((2.5, .012), None), 'grass': ((2.0, .10), None), 'leaf': ((.5, .12), None)}
def tex(kind, size):
    n = f'{kind}{size}'; x = bpy.data.textures.get(n)
    if not x:
        x = bpy.data.textures.new(n, kind); x.noise_scale = size
        if kind == 'CLOUDS': x.noise_depth = 4
        else: x.distance_metric = 'DISTANCE'; x.weight_1 = -1.; x.weight_2 = 1.
    return x
def build(name, V, F, eye=None, corner=None, step=.02, cap=260000):
    """faces of the kit -> welded, bevelled mesh, finer towards the camera"""
    mats = sorted({f[1] for f in F}); mi = {m: i for i, m in enumerate(mats)}; bm = bmesh.new(); used = {}; uvl = bm.loops.layers.uv.new('uv'); cl = bm.loops.layers.float_color.new('tint'); ex = bm.faces.layers.int.new('exp')
    vert = lambda i: used.get(i) or used.setdefault(i, bm.verts.new(V[i]))
    for idx, mat, col, uv in F:
        if len(set(idx)) < 3: continue
        try: f = bm.faces.new([vert(i) for i in idx])
        except ValueError: continue
        f.material_index = mi[mat]; f.smooth = True; f[ex] = 1 if uv else 0
        for k, l in enumerate(f.loops):
            l[cl] = (*lin(col[k] if isinstance(col, list) else col), 1)
            if uv: l[uvl].uv = uv[k]
    m0 = mats[0]; rad = corner if corner is not None else (SPEC[m0][6] if len(mats) == 1 and m0 in SPEC else 0)
    if not (len(mats) == 1 and m0 in FACADE): bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0015)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=.0005); far = lambda p: (p-eye).length if eye else 0
    if rad:
        lim = rad*1400
        e = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_length() > rad*2.5 and e.calc_face_angle(0) > .6 and far(e.verts[0].co) < lim]
        if e: bmesh.ops.bevel(bm, geom=e, offset=rad, offset_type='OFFSET', segments=2, profile=.5, affect='EDGES', clamp_overlap=True, miter_outer='ARC')
    if eye and any(m in LOOSE for m in mats):
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        for _ in range(7):
            e = [e for e in bm.edges if e.calc_length() > max(.22, step*max(2., far((e.verts[0].co+e.verts[1].co)/2)))]
            if not e or len(bm.faces) + len(e)*2 > cap: break
            bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)
    bm.normal_update()
    for f in bm.faces:  # wall coordinates in metres, along the wall and up it
        if f[ex]: continue
        n = f.normal; h = math.hypot(n.x, n.y); tx, ty = (-n.y/h, n.x/h) if h > .7 else (1, 0)
        for l in f.loops: p = l.vert.co; l[uvl].uv = (p.x*tx+p.y*ty, p.z) if h > .7 else (p.x, p.y)
    me = bpy.data.meshes.new(name); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free()
    if hasattr(me, 'set_sharp_from_angle'): me.set_sharp_from_angle(angle=math.radians(35))
    return me, mats
def place(me, M=None, col=None, coll=None, name=None):
    o = bpy.data.objects.new(name or me.name, me); (coll or bpy.context.scene.collection).objects.link(o)
    if M is not None: o.matrix_world = M
    if col: o.color = (*lin(col), 1)
    return o
def dress(o, mat, organic=False, k=1.):
    """live modifiers, so they can be tuned in the interface"""
    if organic: m = o.modifiers.new('Smooth', 'SUBSURF'); m.levels = m.render_levels = 1
    for i, q in enumerate(LOOSE.get(mat, ())):
        if q: m = o.modifiers.new(f'Uneven {i+1}', 'DISPLACE'); m.texture = tex('VORONOI' if mat == 'rock' and i == 0 else 'CLOUDS', q[0]); m.strength = q[1]*k; m.texture_coords = 'LOCAL'; m.mid_level = 1. if mat in ('sand', 'grass') else .5
    if mat in SPEC and mat not in LOOSE: o.modifiers.new('Flat faces stay flat', 'WEIGHTED_NORMAL').keep_sharp = True

# ------------------------------------------------------------------ plants, leaf by leaf
def palm_hd(s, seed=1):
    r = random.Random(seed); H = 7.2; lean = r.uniform(-.25, .25); prof = []
    for i in range(110): z = H*i/109; q = (i % 3)/3; prof.append((lerp([(0, .40), (.6, .27), (3, .225), (6, .235), (7.2, .30)], z)*(1+.13*q), z))
    s.M = Matrix.Shear('XY', 4, (lean*.12, 0)); s.lathe(prof, 18, 'bark', '#8b745a'); s.M = Matrix()
    top = Vector((lean*.12*H, 0, H)); n = 34
    for k in range(n):
        t = k/n; a = k*2.39996+r.uniform(-.2, .2); L = r.uniform(3., 3.7); el = lerp([(0, 1.35), (.35, .8), (.75, .12), (1, -.45)], t); dr = r.uniform(.9, 1.3); dry = t > .9; seg = 11; P = []; p = top.copy(); e = el; pl = Vector((cos(a), sin(a), 0))
        for i in range(seg+1): P.append(p.copy()); p = p + (pl*cos(e)+Vector((0, 0, sin(e))))*(L/seg); e -= dr*(.05+.17*i/seg)
        c = '#8f7a4c' if dry else mix('#56733a', '#87994f', r.random()); s.tube([tuple(q) for q in P], .032, 'bark' if dry else 'leafy', '#9a8f5a', 5, .006); side = Vector((-sin(a), cos(a), 0)); m = 46
        for i in range(m):
            u = .12+.88*i/m; x = u*seg; j = min(seg-1, int(x)); b = P[j].lerp(P[j+1], x-j); f = (P[j+1]-P[j]).normalized(); up = side.cross(f).normalized(); ln = .62*math.sin(pi*min(1, .22+u*.80))**.7*r.uniform(.85, 1.1)
            for sg in (-1, 1):
                d = (side*sg*.82 + f*.62 + up*.30).normalized(); w = f.cross(d).cross(d).normalized()*.016; q = b+d*ln*.55-Vector((0, 0, .02)); tip = b+d*ln-Vector((0, 0, .06+.10*ln*(1+dry)))
                s.mesh([b-w, b+w, q+w*1.1, q-w*1.1, tip], [(0, 1, 2, 3), (3, 2, 4)], 'leafy', c)
    for i in range(4):  # dates
        a = i*1.7+.4; b = top+Vector((cos(a)*.35, sin(a)*.35, -.15)); s.tube([tuple(top), tuple(b+Vector((cos(a)*.25, sin(a)*.25, .1))), tuple(b+Vector((cos(a)*.35, sin(a)*.35, -.5)))], .02, 'bark', '#c98a3a', 5)
        for j in range(60): q = b+Vector((cos(a)*.35+r.gauss(0, .10), sin(a)*.35+r.gauss(0, .10), -.55-r.random()*.45)); s.rock(*q, .022, 'paint', '#a4571f', 1.5, j, 0, 0)
def broadleaf(s, seed, trunk, reach, levels, leaf, count, c0, c1, squash=.7, multi=1, col='#76644e'):
    r = random.Random(seed); tips = []
    def grow(p, d, L, rad, lv):
        P = [p]; q = p.copy(); e = d.copy()
        for i in range(4): e = (e+Vector((r.gauss(0, .16), r.gauss(0, .16), r.gauss(.03, .10)))).normalized(); q = q+e*L/4; P.append(q.copy())
        s.tube([tuple(x) for x in P], rad, 'bark', col, max(4, 9-2*(levels-lv)), rad*.62)
        if lv <= 1: tips.extend([(P[i], e.copy(), L) for i in (2, 3, 4)])
        if lv > 0:
            for i in range(r.choice((3, 4))): a = r.random()*TAU; o = Vector((cos(a), sin(a), r.uniform(-.1, .55)*squash)); grow(P[r.choice((3, 4, 4))], (e*.55+o*.85).normalized(), L*r.uniform(.62, .82), rad*.55, lv-1)
    for k in range(multi): a = k/multi*TAU+r.random(); grow(Vector((cos(a), sin(a), 0))*(.12*(multi > 1)), Vector((.35*cos(a)*(multi > 1), .35*sin(a)*(multi > 1), 1)).normalized(), trunk, reach*.055, levels)
    for _ in range(count):
        p, d, L = r.choice(tips); q = p+Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .8)))*L*.42; e = (Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(-.2, .6)))).normalized(); w = e.cross(Vector((r.gauss(0, .5), r.gauss(0, .5), 1))).normalized(); n = e.cross(w); l = leaf*r.uniform(.7, 1.3); c = mix(c0, c1, r.random())
        s.mesh([q, q+e*l*.45+w*l*.24, q+e*l+n*l*.12, q+e*l*.45-w*l*.24], [(0, 1, 2, 3)], 'leafy', c)
def person(kind, seed):
    """a person from human.py (scattering skin, layered cloth), baked into one mesh so that copies share it"""
    O = human.figure(kind, seed, 0, finish); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); L = []
    for o in O: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); L.append(place(me))
    for o in O: bpy.data.objects.remove(o)
    with bpy.context.temp_override(active_object=L[0], object=L[0], selected_objects=L, selected_editable_objects=L): bpy.ops.object.join()
    me = L[0].data; bpy.data.objects.remove(L[0]); return me
def rock_hd(s, seed): s.rock(0, 0, 0, 1, 'rock', '#c3ab82', .66, seed*13.7, .55, 4)
PEOPLE = dict(man=4, woman=3, guest=6)
PLANT = dict(palm=[lambda s: palm_hd(s, 1), lambda s: palm_hd(s, 7)], tree=[lambda s, k=k: broadleaf(s, k, 1.5, 2.6, 4, .15, 15000, '#5d7a3c', '#93a65c') for k in (3, 11)], shrub=[lambda s, k=k: broadleaf(s, k, .28, .55, 2, .055, 3200, '#6c8048', '#a3a868', .6, 5) for k in (2, 5)],
             mangrove=[lambda s, k=k: broadleaf(s, k, .95, 1.5, 3, .13, 12000, '#48682c', '#8fa54a', .6, 4, '#7b6a55') for k in (4, 9)])
def kind_mat(kind, c):
    """what a part of a prop is made of, from the part's colour"""
    r, g, b = c; v = max(c); near = lambda h: sum(abs(x-y) for x, y in zip(c, rgb(h))) < .05
    if kind in ('suv', 'car', 'tram', 'jet'): return 'carglass' if near('#1b2228') or near('#1c242b') or near('#1b242b') or near('#2b3640') else 'rubber' if v < .16 else 'paint' if near('#b3131a') else 'headlamp' if near('#fff7dd') or near('#fff0c8') else 'metal' if near('#a9adb1') else 'carpaint'
    if kind in ('camel', 'rider'): return 'carglass' if v < .09 else 'hide' if r-b > .12 and g > r*.45 else 'cloth'
    if kind in ('gull', 'flamingo', 'turtle'): return 'hide'
    if kind == 'yacht': return 'carglass' if v < .27 else 'wood' if near('#c9a877') else 'gelcoat'
    if kind in ('dhow', 'abra'): return 'fabric' if v > .88 else 'wood'
    if kind == 'lamp': return 'headlamp' if near('#ffe9bd') else 'paint'
    if kind == 'umbrella': return 'fabric' if v > .9 else 'wood'
    return 'paint'
BODY = {'flamingo', 'turtle', 'gull'}
PROP = {}
def smoothed(me, levels=1):
    o = place(me); m = o.modifiers.new('Smooth', 'SUBSURF'); m.levels = m.render_levels = levels; q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return q
def prop(kind, i=0):
    if kind not in PROP:
        PROP[kind] = [person(kind, i+1) for i in range(PEOPLE.get(kind, 0))]
        if PROP[kind]: return PROP[kind][i % len(PROP[kind])]
        for f in PLANT.get(kind) or ([lambda s: rock_hd(s, 1), lambda s: rock_hd(s, 2), lambda s: rock_hd(s, 3)] if kind == 'stone' else [props.LIST[kind][0]]):
            s = kit.Site(kind); f(s); F = [(a, m if m != 'prop' else kind_mat(kind, c[0] if isinstance(c, list) else c), c, u) for a, m, c, u in s.F]
            me, mats = build('PR_'+kind, s.V, F, corner=0 if kind in PLANT or kind in BODY or kind in ('stone', 'camel', 'rider', 'suv', 'car') else .012 if kind in ('bench', 'umbrella', 'lamp') else .03)
            for m in mats: me.materials.append(material(m))
            if kind in BODY: me = smoothed(me)
            PROP[kind].append(me)
    L = PROP[kind]; return L[i % len(L)]
TOPS = ['#4f7fa8', '#a8574c', '#c9a85f', '#7f9f7a', '#d6d2ca', '#5b5f77']; PAINT = ['#e8e8e4', '#e8e8e4', '#cfd0cf', '#1b1d21', '#7d8288', '#5a1824', '#a9a393', '#26384d']
def put(kind, x, y, z, rot, k, col=None, r=random):
    i = r.randrange(9); o = place(prop(kind, i), Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(k*(r.uniform(.93, 1.07) if kind in PLANT else 1), 4), col or (r.choice(PAINT) if kind in ('car', 'suv') else r.choice(TOPS) if kind == 'guest' else '#ffffff'))
    return o

# ------------------------------------------------------------------ scene
def view(m, aspect):
    c = m['cam']; e = c['el']; t = Vector(c['t']); p = t+Vector((sin(c['az'])*cos(e), -cos(c['az'])*cos(e), sin(e)))*c['d']; p.z = max(p.z, .7); return p, t
def paths(m, r):
    """people and traffic, frozen at one moment"""
    def along(P, s):
        L = [math.dist(a, b) for a, b in zip(P, P[1:])]; s %= sum(L) or 1
        for a, b, l in zip(P, P[1:], L):
            if s <= l: k = s/(l or 1); return [x+(y-x)*k for x, y in zip(a, b)], math.atan2(b[1]-a[1], b[0]-a[0])
            s -= l
        return P[-1], 0
    for w in m['walk']:
        L = sum(math.dist(a, b) for a, b in zip(w['p'], w['p'][1:]))
        for i in range(w['n']): p, a = along(w['p'], r.random()*L); o = r.uniform(-.8, .8); put(r.choice(('man', 'woman', 'guest', 'man')), p[0]-sin(a)*o, p[1]+cos(a)*o, p[2], a-pi/2+pi*r.randrange(2), r.uniform(.94, 1.05), r=r)
    for d in m['drive']:
        L = sum(math.dist(a, b) for a, b in zip(d['p'], d['p'][1:]))
        for i in range(d['n']): p, a = along(d['p'], (i+.5*r.random()+.3)/d['n']*L); put(d['k'], *p, a, 1, r=r)
def flags(m):
    for x, y, z, w in m['flags']:
        s = kit.Site('flag'); nu, nv = 44, 18; h = w*.42; P = [(u/nu*w, w*.06*sin(u/nu*9)*(u/nu)+.02*w*sin(v/nv*5+u/nu*4), -v/nv*h-.10*w*(u/nu)**2) for v in range(nv+1) for u in range(nu+1)]; F = []
        for v in range(nv):
            for u in range(nu): z9 = (v+.5)/nv*9 % 1; edge = .28+.10*(1-abs(z9*2-1)); a = v*(nu+1)+u; s.mesh([P[a], P[a+1], P[a+nu+2], P[a+nu+1]], [(0, 1, 2, 3)], 'fabric', '#f3f1ea' if (u+.5)/nu < edge else '#8a1538')
        me, _ = build('PR_flag', s.V, s.F); me.materials.append(material('fabric')); place(me, Matrix.Translation((x, y, z)) @ Matrix.Rotation(-.5, 4, 'Z'))
def fountains(m, r):
    if not m['fountains']: return
    bm = bmesh.new()
    for x, y, z, h, w, n in m['fountains']:
        for _ in range(int(n*26)):
            t = r.random(); a = r.random()*TAU; q = abs(r.gauss(0, .5)); k = w*q*(.25+t*1.3); p = Vector((x+cos(a)*k, y+sin(a)*k, z+4*h*t*(1-t)*(1-.25*q*r.random()))); bmesh.ops.create_icosphere(bm, subdivisions=0 if False else 1, radius=h*r.uniform(.0025, .010)*(1+t), matrix=Matrix.Translation(p) @ Matrix.Diagonal((1, 1, r.uniform(1, 3.2), 1)))
            if len(bm.verts) > 260000: break
    me = bpy.data.meshes.new('PR_spray'); bm.to_mesh(me); bm.free(); ma = bpy.data.materials.new('PR_spray'); ma.use_nodes = True; t = Tree(ma.node_tree); g = t.n('NewGeometry', None, 'Random Per Island'); finish(t, t.n('MixShader', {0: t.ramp(g, [(0., .35), (1., .7)]), 1: t.n('BsdfPrincipled', {'Base Color': t.ramp(g, [(0., '#dfeaf0'), (1., '#ffffff')]), 'Roughness': t.ramp(g, [(0., .05), (1., .3)]), 'IOR': 1.333}), 2: t.n('BsdfTransparent', {})})); me.materials.append(ma); place(me)
def water(w, objs, eye):
    """a sheet that knows how deep the bed is under each point, so shallows are pale"""
    z = w.get('z', 0); n = 230; R = 45000 if not w.get('s') else w['s']/2; g = [math.copysign(abs(q)**3.6, q)*R for q in (i/n*2-1 for i in range(n+1))]; at = Vector((eye.x*.4, eye.y*.4)); bm = bmesh.new(); la = bm.verts.layers.float.new('depth'); dg = bpy.context.evaluated_depsgraph_get(); T = [BVHTree.FromObject(o, dg) for o in objs]; vs = []
    for y in g:
        for x in g:
            p = Vector((at.x+x, at.y+y, z)); v = bm.verts.new(p); hit = [q[3] for q in (b.ray_cast(p-Vector((0, 0, .001)), Vector((0, 0, -1)), 60) for b in T) if q[0]]; v[la] = min(hit) if hit else 9.; vs.append(v)
    for j in range(n):
        for i in range(n): a = j*(n+1)+i; bm.faces.new((vs[a], vs[a+1], vs[a+n+2], vs[a+n+1])).smooth = True
    me = bpy.data.meshes.new('PR_water'); bm.to_mesh(me); bm.free(); me.materials.append(water_mat(w)); place(me)
def far_ground(m, z=-.6):
    s = kit.Site('far'); c = m['ground']; n = 64; s.loft([ell(n, r) and [(cos(i/n*TAU)*r, sin(i/n*TAU)*r, z) for i in range(n)] for r in (45000, 14000, 4000, 1500, 500, 150, 1)], 'sand', c); me, _ = build('PR_far', s.V, s.F); me.materials.append(material('sand')); return place(me)
def stones(m, eye, tgt, r, n=420):
    """loose stones where a ray from above lands on open sand"""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); f = (tgt-eye); f.z = 0; D = f.length; f.normalize(); sd = Vector((-f.y, f.x, 0)); k = 0; wz = (m['water'] or {}).get('z', -99) if m['water'] else -99
    for _ in range(n*3):
        u = D*(.10+1.1*r.random()**1.6); p = eye+f*u+sd*r.uniform(-.62, .62)*u; ok, loc, nn, _, o, _ = sc.ray_cast(dg, Vector((p.x, p.y, 200)), Vector((0, 0, -1)))
        if ok and o.name.startswith('sand') and nn.z > .86 and loc.z > wz+.15: s = r.uniform(.012, .05)*(1+2.2*r.random()**8)*max(1, u/28); q = place(prop('stone', k), Matrix.Translation(loc-Vector((0, 0, s*.25))) @ Euler((r.random()*.6, r.random()*.6, r.random()*TAU)).to_matrix().to_4x4() @ Matrix.Scale(s, 4)); k += 1
        if k >= n: break
def sky(el, az, hz=None):
    """physical atmosphere; thin high cloud is laid over it once the horizon colour is known"""
    w = bpy.data.worlds.new('PR_sky'); bpy.context.scene.world = w; w.use_nodes = True; t = Tree(w.node_tree); x = t.n('TexSky', None, None); kinds = [e.identifier for e in x.bl_rna.properties['sky_type'].enum_items]; x.sky_type = next(k for k in ('MULTIPLE_SCATTERING', 'NISHITA') if k in kinds)
    x.sun_elevation = math.radians(el); x.sun_rotation = az; x.sun_size = math.radians(.545); x.sun_intensity = 1.; x.altitude = 10; x.air_density = 1.; x.ozone_density = 1.2; setattr(x, 'aerosol_density' if hasattr(x, 'aerosol_density') else 'dust_density', 1.1 if el > 5 else .8); x.sun_disc = el > 0; c = x.outputs[0]; g = t.n('SeparateXYZ', {0: t.n('TexCoord', None, 'Generated')}, None); t.put(x.inputs[0], t.n('CombineXYZ', {0: g.outputs[0], 1: g.outputs[1], 2: t.m('MAXIMUM', g.outputs[2], .004)}))  # the sky model is black below the horizon
    if hz:
        d = t.n('TexCoord', None, 'Generated'); q = t.n('SeparateXYZ', {0: d}, None); up = t.m('MAXIMUM', q.outputs[2], .03); v = t.n('CombineXYZ', {0: t.m('DIVIDE', q.outputs[0], up), 1: t.m('DIVIDE', q.outputs[1], up)}); f = t.m('MULTIPLY', t.fractal(t.n('Mapping', {'Vector': v, 'Rotation': (0, 0, .6), 'Scale': (.35, 1.3, 1.)}), .8, 10., .62, dist=.7), 1.); k = t.m('MULTIPLY', t.ramp(f, [(.50, 0.), (.80, .55)]), t.ramp(q.outputs[2], [(.03, 0.), (.25, 1.)])); c = t.mix(c, tuple(a*12. for a in hz), k); c = t.mix(tuple(a*10. for a in HAZE['col']), c, t.ramp(q.outputs[2], [(.002, 0.), (.022, 1.)]))
    t.n('OutputWorld', {'Surface': t.n('Background', {'Color': c, 'Strength': .1})}, None)
def probe(w, h, samples):
    """tiny linear render, read back as numbers"""
    sc = bpy.context.scene; r = sc.render; keep = (r.resolution_x, r.resolution_y, r.filepath, r.image_settings.file_format, sc.cycles.samples, r.image_settings.color_depth if False else None); p = os.path.join(tempfile.gettempdir(), f'pr_probe_{os.getpid()}.exr'); r.resolution_x, r.resolution_y, r.filepath, r.image_settings.file_format, sc.cycles.samples = w, h, p, 'OPEN_EXR', samples
    bpy.ops.render.render(write_still=True); i = bpy.data.images.load(p, check_existing=False); a = np.empty(w*h*4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); os.remove(p); r.resolution_x, r.resolution_y, r.filepath, r.image_settings.file_format, sc.cycles.samples = keep[:5]; return np.nan_to_num(a.reshape(h, w, 4)[..., :3], nan=0., posinf=0., neginf=0.)
def area(loc, size, power, K, look=None, name='Soft light'):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = kelvin(K); o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = ((Vector(look)-Vector(loc)) if look else Vector((0, 0, -1))).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
def engine(res, samples, cpu):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 6; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 8; c.device = 'CPU'
    if hasattr(c, 'denoising_use_gpu'): c.denoising_use_gpu = not cpu
    if not cpu:
        p = bpy.context.preferences.addons['cycles'].preferences
        for k in ('OPTIX', 'CUDA', 'METAL', 'HIP', 'ONEAPI'):
            try: p.compute_device_type = k
            except TypeError: continue
            p.get_devices(); g = [d for d in p.devices if d.type == k]
            if g:
                for d in p.devices: d.use = d.type == k
                c.device = 'GPU'; break
    r = sc.render; r.resolution_x, r.resolution_y = res; r.resolution_percentage = 100; r.use_persistent_data = False; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; v = sc.view_settings; v.view_transform = 'AgX'; v.gamma = 1.
    for k in ('AgX - Medium High Contrast', 'Medium High Contrast'):
        try: v.look = k; break
        except TypeError: pass
def scene(id, res=(1600, 900), samples=160, cpu=False, hour=None, blur=2.5):
    global NIGHT
    for c in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.worlds, bpy.data.textures):
        for x in list(c): c.remove(x)
    CACHE.clear(); PROP.clear(); inside = id in INDOOR; dusk = not inside and (hour == 'dusk' or hour is None and id in DUSK); r = random.Random(id); engine(res, samples, cpu); sc = bpy.context.scene
    s = kit.Site(id); lay = s.path; s.path = lambda pts, w, mat, col, z=.06, *a, **k: lay(pts, w, mat, col, .015 if mat == 'sand' else z, *a, **k)  # sand tracks lie in the ground, not on it
    sites.ALL[id](s); s.unstack(); m = s.meta; m['cam'].update(CAM.get(id, {})); eye, tgt = view(m, res[0]/res[1]); look = tgt-eye
    ca = bpy.data.cameras.new('Camera'); co = place(ca, name='Camera'); co.matrix_world = Matrix.Translation(eye) @ look.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); ca.sensor_width = 36; ca.lens = 18/(math.tan(math.radians(20))*res[0]/res[1]); ca.clip_start = .05; ca.clip_end = 60000; sc.camera = co
    # sun, sky and the colour the distance fades to
    el, off = (.6, 60) if dusk else SUN.get(id, (30, 125)); yaw = math.atan2(look.x, look.y); az = yaw+math.radians(off)
    if inside: HAZE.update(k=0., col=(0, 0, 0)); NIGHT = 0.; w = bpy.data.worlds.new('PR_in'); sc.world = w; w.use_nodes = True; t = Tree(w.node_tree); t.n('OutputWorld', {'Surface': t.n('Background', {'Color': t.ramp(t.n('SeparateXYZ', {0: t.n('TexCoord', None, 'Generated')}, 2), [(0., lin(m['indoor'][1])), (1., lin(m['indoor'][0]))]), 'Strength': .25})}, None)
    else:
        sky(el, az); flat = Vector((look.x, look.y, look.length*.035)); co.matrix_world = Matrix.Translation((0, 0, 50)) @ flat.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); a = probe(32, 18, 8); hz = tuple(float(x) for x in np.median(a[8:10].reshape(-1, 3), 0)); lum = sum(hz)/3; NIGHT = lum*2.2 if dusk else 0.; HAZE.update(col=tuple(.8*x+.2*lum for x in hz), k=min(.0009, m.get('fog', .0006)*.75)); sky(el, az, hz); co.matrix_world = Matrix.Translation(eye) @ look.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    if id == 'jassasiya': s.F = [(a, 'rock' if b == 'plaster' else b, c, d) for a, b, c, d in s.F]  # bare limestone here, not render
    by = {}; [by.setdefault(f[1], []).append(f) for f in s.F]; bed = []
    for k, F in by.items():
        me, _ = build(k, s.V, F, eye, step=.012 if k == 'rock' else .016 if k == 'sand' else .02); me.materials.append(material(k, id)); o = place(me, name=k); dress(o, k, organic=k in ('rock', 'leaf') and len(me.polygons) < 120000, k=min(1., look.length/45)*(.25 if id == 'jassasiya' else 1.))
        if k in ('sand', 'rock', 'stone', 'paving'): bed.append(o)
    if not inside and (not m['water'] or m['water'].get('s')): far_ground(m, -9.2 if id == 'torch' else -2.9 if m['water'] else -.6)
    if m['water']: water(m['water'], bed, eye)
    for k, L in m['inst'].items():
        for a in L: put(k, *a[:5], a[5] if len(a) > 5 else None, r)
    paths(m, r); wz = (m['water'] or {}).get('z', 0) if m['water'] else 0
    for k, x, y, a, go, q in m['boats']: put(k, x, y, wz, a, q, r=r)
    for _ in range(min(5, m['birds']) if look.length > 60 else 0): u = r.uniform(.6, .95)*look.length; p = eye+look.normalized()*u+Vector((r.uniform(-.35, .35), r.uniform(-.2, .2), 0))*u; put('gull', p.x, p.y, max(p.z+u*r.uniform(.10, .22), 6), r.random()*TAU, 1.1, r=r)
    flags(m); fountains(m, r); bpy.context.view_layer.update()
    if not inside and 'sand' in by and id != 'torch': stones(m, eye, tgt, r)
    # interiors: broad soft sources; dusk: warm pools below the lamps nearest the camera
    if inside:
        P = dict(villaggio=[((0, y, 10.8), (7, 16), 2600, 3700) for y in (-20, 8, 36, 64, 92)], mallqatar=[((x, y, 22), (22, 22), 5200, 5600) for x in (-26, 0, 26) for y in (-12, 14)], festival=[((0, y, 12.2), (5, 16), 1300, 5400) for y in (-26, 0, 26, 52, 78)]+[((sg*6.6, y, 5.3), (1.6, 14), 260, 3300) for sg in (-1, 1) for y in (-20, 6, 32, 58)])[id]
        for a in P: area(*a)
    if dusk:
        for l in sorted(m['lights'], key=lambda l: (Vector(l[:3])-eye).length)[:40]: q = max(.35, l[3]*.12); area((l[0], l[1], l[2]+.2), (q, q), lum*l[3]**2*26, 2700, name='Lamp')
    # focus on the place itself; the aperture gives the horizon the requested blur in pixels, whatever the size of the scene
    dg = bpy.context.evaluated_depsgraph_get(); hit = sc.ray_cast(dg, eye+look.normalized()*2, look.normalized()); D = (hit[1]-eye).length if hit[0] else look.length; D = min(max(D, look.length*.7), look.length*1.05); f = ca.lens/1000; ca.dof.use_dof = True; ca.dof.focus_distance = D; ca.dof.aperture_blades = 9; ca.dof.aperture_fstop = max(.02, f*f/(D*(blur*(res[0]/1600)*.036/res[0]*1.0)))
    a = probe(192, 108, 16); L = np.maximum(a @ [.2126, .7152, .0722], 1e-7); g = float(np.exp(np.log(L).mean())); sc.view_settings.exposure = max(-12, min(12, math.log2((.14 if dusk else .27)/g))); hot = float(np.percentile(L, 97))*2**sc.view_settings.exposure; sc.view_settings.exposure -= max(0, math.log2(hot/3.2)) if not dusk else 0
    tris = sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH'); print(f'SCENE {id}: {len(sc.objects)} objects, {tris/1e6:.1f}M faces with copies, exposure {sc.view_settings.exposure:.2f}, focus {D:.0f} m, f/{ca.dof.aperture_fstop:.2f}', flush=True)
def main(a):
    opt = lambda k, d: a[a.index(k)+1] if k in a else d; flags_ = {'--res', '--samples', '--out', '--save', '--hour', '--blur'}; ids = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i-1] not in flags_)] or [PLACE]
    ids = list(sites.ALL) if 'all' in ids else ids; bad = [x for x in ids if x not in sites.ALL]
    if bad: sys.exit(f'unknown place: {bad}. Known: {", ".join(sites.ALL)}')
    out = os.path.abspath(opt('--out', os.path.join(here, 'renders'))); os.makedirs(out, exist_ok=True); res = tuple(int(x) for x in opt('--res', '1600x900').split('x'))
    for id in ids:
        t = time.time(); scene(id, res, int(opt('--samples', 160)), '--cpu' in a, opt('--hour', None), float(opt('--blur', 2.5))); b = time.time()
        if '--save' in a: d = os.path.abspath(opt('--save', '')); os.makedirs(d, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(d, id+'.blend'), compress=True, copy=True)
        if bpy.app.background: bpy.context.scene.render.filepath = os.path.join(out, id+'.jpg'); bpy.ops.render.render(write_still=True); print(f'RENDERED {id}: built in {b-t:.0f}s, rendered in {time.time()-b:.0f}s', flush=True)
main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
