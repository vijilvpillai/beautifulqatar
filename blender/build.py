"""Build the 3D sites.   Blender -b --factory-startup -P blender/build.py -- [site ids | props | tex | all] [--nobake] [--save file.blend]"""
import sys, os, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.dont_write_bytecode = True
import bpy, kit, importlib
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['all']; out = os.path.join(here, '..', 'js', 'sites'); os.makedirs(out, exist_ok=True)
save = args[args.index('--save')+1] if '--save' in args else None; bake = '--nobake' not in args; ids = [a for a in args if not a.startswith('--') and a != save]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import props, sites, sites_b, sites_c, sites_d
if 'tex' in ids or 'all' in ids: import textures; textures.write(out)
if 'props' in ids or 'all' in ids: props.build(out)
for k, f in sites.ALL.items():
    if k in ids or 'all' in ids:
        t = time.time(); s = kit.Site(k); f(s); s.finish(out, bake, keep=bool(save)); print(f'   {time.time()-t:.1f}s')
if save:
    for i, o in enumerate(o for o in bpy.data.objects if o.type == 'MESH'): o.location.x = (i % 8)*3000; o.location.y = -(i//8)*3000
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(save), compress=True)
