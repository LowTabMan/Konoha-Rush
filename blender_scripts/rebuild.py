"""Reproduce the live MCP scene from local inputs, in a disposable Blender process.

blender --background --factory-startup --offline-mode --python-exit-code 1 \
    --python blender_scripts/rebuild.py -- --glb --neutral

Outputs stay in .work/rebuilt. The delivered Blend and public assets are untouched.
"""
import bpy
import json
import sys
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '.work' / 'rebuilt'
MODULES = ('geometry route forest scenery fest village canopy insignia head tailor '
           'wardrobe gear motion finish stand cameras publish delivery finishline ink')

def packages():
    # The same small function modules can be concatenated for Blender MCP.
    for module in MODULES.split():
        src = ROOT / 'blender_scripts' / (module + '.py')
        exec(compile(src.read_text(encoding='utf-8'), str(src), 'exec'), globals())

def create_course(scene):
    wood = makecol(scene, '01  /  The High Wood')
    make_woods(wood)
    first = makecol(scene, '02  /  Line 1')
    make_route(first)
    for lane in range(1, 4):
        col = makecol(scene, '02  /  Line ' + str(lane+1))
        for obj in first.objects:
            duplicate = newobj(col, 'L' + str(lane+1) + '_' + obj.name, obj.data)
            duplicate.location = lane_base(lane)
            if 'takeoff' in obj:
                duplicate['takeoff'] = obj['takeoff']
    add_supports(scene, 4)
    smooth_course(scene, 4)
    forest_floor(wood)
    terraces(wood)
    skyline(wood)
    open_vista(scene)
    outer_circuit(scene)
    ease_sightlines(scene)
    finishline(scene)
    impact(scene, 4, 0, 840)
    bend_all(scene, 4, 0, 840)

def save_copy(scene, label):
    bpy.context.window.scene = scene
    scene.frame_set(1)
    bpy.context.preferences.filepaths.file_preview_type = 'NONE'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / label), compress=True, copy=True)

def build(options):
    if not bpy.app.background or bpy.data.filepath or '--factory-startup' not in sys.argv:
        raise RuntimeError('Use a new blender --background --factory-startup process.')
    OUT.mkdir(exist_ok=True, parents=True)
    pack = json.loads((ROOT / 'references' / 'roster_refs.json').read_text(encoding='utf8'))
    cast = pack['racers']
    assert len(cast) == 30 and [h['id'] for h in cast] == list(range(30))
    s = bpy.data.scenes.new('Canopy Cup')
    original = bpy.context.window.scene
    bpy.context.window.scene = s
    bpy.data.scenes.remove(original)
    s.render.fps = 60
    s.frame_start, s.frame_end = 1, 840
    create_course(s)
    for h in cast:
        source = ROOT / 'references' / 'hairmesh' / (h['slug'] + '.json')
        locks = json.loads(source.read_text(encoding='utf8'))
        assert source.with_suffix('.hairmesh').exists() and len(locks)
        runner = character(h, locks)
        assert len(runner.children) == 5 and len(runner.data.bones) == 26
        bake_runner(runner, h, 0, 0, 840)
        print(h['name'], len(locks), 'locks', flush=True)
    lights = environment(s, 16)
    inking(s)
    s.frame_set(1)
    if options.neutral:
        save_copy(s, 'neutral.blend')
    if options.glb:
        models = OUT / 'public' / 'models'
        (models / 'characters').mkdir(exist_ok=True, parents=True)
        publish_course(s, str(models / 'konoha_course.glb'))
        for h in cast:
            path = models / 'characters' / (h['slug'] + '.glb')
            publish_character(s, h, str(path))
    for lane in range(1, 4):
        h = cast[lane]
        bake_runner(s.objects[h['name']], h, lane, 0, 840)
    shoot(s, lights, 0, 840)
    review_cameras(s, lights, 0, 840, 4)
    atlas(s, lights)
    library(s, s.objects['Naruto'])
    basis = []
    for h in cast:
        rig = s.objects[h['name']]
        rig.animation_data.action.name = h['name'] + ' • 14s'
        basis.append(add_portrait(rig, h))
    (OUT / 'poses.json').write_text(json.dumps(basis, ensure_ascii=False), encoding='utf8')
    assert pack_designs(s, cast, (ROOT / 'public').as_posix()) == 32
    stage(s, cast)
    for obj in s.objects:
        if obj.type == 'MESH' and 'Ink' in obj.data.color_attributes:
            obj.data.color_attributes.active_color_index = 0
    view_delivery(s)
    save_copy(s, 'naruto_tournament_final.blend')
    print('Reassembled', len(s.objects), 'objects in', OUT)

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser(description='Rebuild Konoha Rush without touching the distribution.')
    parser.add_argument('--glb', action='store_true', help='Also export the 31 standalone GLBs.')
    parser.add_argument('--neutral', action='store_true', help='Keep the unwarped shared-clock test file.')
    packages()
    build(parser.parse_args(args))
