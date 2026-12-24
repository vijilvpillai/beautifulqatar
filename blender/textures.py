"""Seamless surface textures, painted with numpy. Each image is two squares: colour detail on the left (mid grey = no change),
and on the right a height map (or, for facades, the lights that come on at night)."""
import bpy, numpy as np, os, base64
N = 512
rng = np.random.default_rng(7)
def noise(beta, lo=1, hi=N, seed=0, ax=1, ay=1):
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((N, N))); k = np.fft.fftfreq(N)*N; X, Y = np.meshgrid(k*ax, k*ay); R = np.hypot(X, Y); R[0, 0] = 1
    a = np.real(np.fft.ifft2(f * R**(-beta/2) * (R >= lo) * (R <= hi))); a -= a.mean(); return a / (a.std()*2.6)
Y, X = np.mgrid[0:N, 0:N] / N
def grid(nx, ny, w, off=0):
    """distance based joints: 1 on the slab, 0 in the joint"""
    row = np.floor(Y*ny); u = (X*nx + (row % 2)*off) % 1; v = (Y*ny) % 1; e = np.minimum(np.minimum(u, 1-u)/nx, np.minimum(v, 1-v)/ny)*N; ident = (np.floor(X*nx + (row % 2)*off) % nx + row*nx).astype(int)
    r = np.random.default_rng(3).random(nx*ny+1); return np.clip(e/w, 0, 1), r[ident]
def make():
    T = {}; n = noise
    T['plaster'] = (.5 + .10*n(2.2, seed=1) + .05*n(1, 20, seed=2), .5 + .22*n(2, 3, seed=3) + .12*n(.8, 30, seed=4))
    j, r = grid(4, 8, 3.5, .5); T['stone'] = (.42*j + .06 + .13*(r-.5) + .05*n(1.6, seed=5) + .03*n(.4, 40, seed=6), .15 + .55*j + .10*n(1.5, 6, seed=7) + .08*(r-.5))
    j, r = grid(2, 2, 2.2); T['concrete'] = (.36 + .14*j + .03*(r-.5) + .05*n(2, seed=8), .4 + .2*j + .03*n(1, 20, seed=9))
    w = .5 + .5*np.sin(2*np.pi*(X*2 + Y*26 + 1.1*n(3.4, 1, 14, seed=10))); T['sand'] = (.5 + .05*n(2, seed=11) + .05*n(.2, 60, seed=12) + .05*(w-.5), .3 + .24*w**1.3 + .05*n(.4, 50, seed=13) + .1*n(2.4, 1, 20, seed=14))
    a = np.abs(n(2.6, 1, seed=15)); b = np.abs(n(2.0, 5, seed=16)); T['rock'] = (.36 + .25*np.sqrt(a+.02) + .09*n(1.2, 12, seed=17), .2 + .5*np.sqrt(a+.01) + .3*np.sqrt(b+.01) + .06*n(.6, 40, seed=18))
    j, r = grid(4, 4, 2.6, .5); T['paving'] = (.12 + .36*j + .12*(r-.5) + .05*n(1.2, 4, seed=19), .3 + .4*j + .05*n(1, 20, seed=20))
    T['asphalt'] = (.5 + .06*n(2, seed=21) + .13*n(.1, 80, seed=22), .5 + .3*n(.2, 60, seed=23))
    g = n(.5, 24, 200, seed=24, ay=.45); T['grass'] = (.47 + .10*n(2, 2, seed=25) + .24*g, .5 + .5*g)
    j = np.clip(np.minimum((X*8) % 1, 1-(X*8) % 1)*N/8/2.2, 0, 1); r = np.random.default_rng(5).random(9)[np.floor(X*8).astype(int)]; g = n(1.4, 3, seed=26, ax=1, ay=9); T['wood'] = (.14+.34*j + .16*(r-.5) + .12*g, .3 + .4*j + .1*g)
    j, r = grid(2, 4, 1.6, .5); T['metal'] = (.38 + .12*j + .04*(r-.5) + .02*n(1.4, ax=.2, seed=27), .4 + .2*j)
    u = (X*10) % 1; v = (Y*7) % 1; T['tile'] = (.30 + .22*np.sin(np.pi*u) - .10*(v < .1) + .12*(np.random.default_rng(6).random((8, 11))[np.floor(Y*7).astype(int), np.floor(X*10).astype(int)]-.5), .1 + .55*np.sin(np.pi*u) + .25*(1-v))
    w = .5 + .25*np.sin(2*np.pi*X*64) + .25*np.sin(2*np.pi*Y*64); T['fabric'] = (.47 + .05*w + .04*n(2.4, seed=28), .4 + .15*w + .3*n(2.6, 1, 10, seed=29))
    T['corten'] = (.48 + .14*n(2, seed=30) + .16*n(1.4, 2, seed=31, ay=5) + .06*n(.2, 50, seed=32), .5 + .15*n(1.2, 8, seed=33))
    # curtain wall: 12 bays x 12 floors, 1 tile = 1 bay x 1 floor group in the viewer's scale
    r = np.random.default_rng(9).random((12, 12)); ix, iy = np.floor(X*12).astype(int), np.floor(Y*12).astype(int); u, v = (X*12) % 1, (Y*12) % 1
    gl = ((u > .07) & (u < .93) & (v > .24) & (v < .97)); T['tower'] = (np.where(gl, .20 + .13*r[iy, ix] + .06*v, .50 - .06*(v < .06)), np.where(gl, (r[iy, ix] > .55)*(.35 + .65*r[iy, ix])*(.7+.3*v), 0))
    r = np.random.default_rng(12).random((6, 6)); ix, iy = np.floor(X*6).astype(int), np.floor(Y*6).astype(int); u, v = (X*6) % 1, (Y*6) % 1
    gl = (np.abs(u-.5) < .24) & (v > .22) & (v < .80); fr = (np.abs(u-.5) < .29) & (v > .17) & (v < .85); T['punched'] = (np.where(gl, .13 + .06*(np.abs(u-.5) > .02), np.where(fr, .60, .49 - .12*(v < .035) + .03*n(2, seed=34))), np.where(gl & (np.abs(u-.5) > .02), (r[iy, ix] > .45)*(.4 + .6*r[iy, ix]), 0))
    # perforated triangles
    a, b = X*8, Y*8; row = np.floor(b); fy = b % 1; fx = (a + .5*(row % 2)) % 1; t = 1-np.abs(fx-.5)*2; up = fy < t; e = np.abs(fy-t); q = np.random.default_rng(13).random((9, 18))[row.astype(int), (np.floor(a+.5*(row % 2))*2 + up).astype(int) % 18]
    cxd = np.where(up, np.maximum(np.abs(fx-.5)*1.3, np.abs(fy-.33)), np.maximum(np.minimum(fx, 1-fx)*1.3, np.abs(fy-.67))); hole = (cxd < .06 + .13*q)
    T['tri'] = (np.where(hole, .10, np.clip(.36 + e*1.6, 0, .52) - .04*(q-.5)), np.where(hole, .9, 0))
    return T
def write(outdir):
    js = []
    for k, (a, b) in make().items():
        im = np.concatenate([a, b], 1).clip(0, 1)[::1]; px = np.ones((N, N*2, 4), np.float32); px[..., :3] = im[..., None]
        i = bpy.data.images.new(k, N*2, N); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(px.ravel()); p = os.path.join(outdir, k + '.webp'); i.filepath_raw = p; i.file_format = 'WEBP'; i.save(quality=52); js.append((k, open(p, 'rb').read())); os.remove(p)
    p = os.path.join(outdir, 'tex.js'); open(p, 'w').write('// Surface textures made by blender/textures.py\nwindow.SITE_TEX={' + ',\n'.join(f'{k}:"data:image/webp;base64,{base64.b64encode(d).decode()}"' for k, d in js) + '}\n')
    print('TEXTURES', os.path.getsize(p)//1024, 'KB')
