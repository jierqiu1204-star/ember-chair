"""EMBER · check the master, the rig, the baked copy and the edit.
Run with Blender 5.3.1 as described in README.md. No renders and no file writes.
"""
import json
import math
from pathlib import Path
import sys
import time

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FRAMES = range(1, 601)


def require(value, message):
    if not value:
        raise ValueError(message)


def read_scene(relative_path):
    path = ROOT / relative_path
    require(path.is_file(), 'Missing ' + relative_path)
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    r = scene.render
    require(not bpy.data.libraries, 'Unexpected external library')
    require(len(bpy.data.scenes) == 1 and not bpy.data.texts, 'Unexpected scene or text block')
    require(all(obj.users > 0 for db in (bpy.data.meshes, bpy.data.actions, bpy.data.curves,
                bpy.data.armatures, bpy.data.materials) for obj in db), 'Unused production data')
    require(not bpy.data.cache_files, 'Unexpected external cache')
    require((scene.frame_start, scene.frame_end, r.fps, r.fps_base,
             r.resolution_x, r.resolution_y, r.resolution_percentage)
            == (1, 600, 60, 1, 1920, 1080, 100), 'Check timing and size')
    return scene


def take(relative_path):
    scene = read_scene(relative_path)
    require(not bpy.utils.blend_paths(absolute=True, packed=False, local=False),
            'Unexpected external resource')
    require(scene.render.engine == 'CYCLES' and scene.render.image_settings.color_depth == '16',
            'Check renderer and bit depth')
    require(sum(o.type == 'CAMERA' for o in scene.objects) == 1 and
            scene.camera and scene.camera.animation_data, 'Expected one animated camera')
    require((scene.render.filepath, scene.render.image_settings.file_format,
             scene.cycles.samples, scene.view_settings.view_transform,
             scene.view_settings.look) == ('//../04_render/S01/Ember_', 'PNG',
                                           24, 'AgX', 'AgX - High Contrast'),
            'Check output, sample count or color management')
    require(scene.render.use_motion_blur and abs(scene.render.motion_blur_shutter - .36) < .0001,
            'Check motion blur')
    require(scene.cycles.use_adaptive_sampling and abs(scene.cycles.adaptive_threshold - .034) < 1e-5
            and scene.render.image_settings.color_mode == 'RGB', 'Check sampling or RGB settings')
    require(scene.unit_settings.system == 'METRIC' and scene.unit_settings.scale_length == 1,
            'Check scene units')
    require(all(len(m.node_tree.nodes) > 0 for m in bpy.data.materials if m.node_tree),
            'Empty material nodes')
    strip = next(o for o in scene.objects if o.type == 'LIGHT' and 'Brush' in o.name)
    lights = sorted(bpy.data.lights, key=lambda light: light.name)
    names = [obj.name for obj in scene.objects]
    world = np.empty((len(FRAMES), len(names) * 16), dtype=np.float32)
    optics, direction = [], []
    for i, frame in enumerate(FRAMES):
        scene.frame_set(frame)
        scene.objects.foreach_get('matrix_world', world[i])
        camera = scene.camera
        lens = camera.data
        optics.append([lens.lens, lens.dof.focus_distance, lens.dof.aperture_fstop,
                       *(light.energy for light in lights)])
        direction.append([math.atan2(obj.matrix_world.translation.x,
                                     -obj.matrix_world.translation.y)
                          for obj in (camera, strip)])
        if frame % 50 == 0:
            time.sleep(0.10)
    angles = np.degrees(np.unwrap(direction, axis=0))
    cam, ribbon = angles[-1] - angles[0]
    return names, world, np.array(optics), abs(float(cam)), float(ribbon - cam)


def compare_controls(reference_names, original, lens):
    """Compare the optional rig to the keyed master at all exposures."""
    scene = read_scene('01_project/Ember_Controls.blend')
    require(not bpy.utils.blend_paths(absolute=True, packed=False, local=False),
            'Unexpected link in control file')
    require(scene.render.filepath == '//../04_render/Control_Check/Check_' and
            scene.render.engine == 'CYCLES' and scene.render.image_settings.color_depth == '16'
            and scene.cycles.samples == 24 and scene.view_settings.look == 'AgX - High Contrast',
            'Control output or render settings changed')
    rig, = [o for o in scene.objects if o.type == 'ARMATURE']
    require(len(rig.pose.bones) == 7, 'Wrong control count')
    parents = [o for o in scene.objects if o.parent == rig and o.parent_type == 'BONE']
    require(len(parents) == 316, 'Incomplete binding')
    animated = [o for o in scene.objects if any(c.type == 'COPY_TRANSFORMS' and
                c.target == rig for c in o.constraints)]
    require(len(animated) == 4 and scene.camera in animated, 'Check motion controls')
    action = rig.animation_data.action
    channels = [c for layer in action.layers for strip in layer.strips
                for bag in strip.channelbags for c in bag.fcurves]
    require(len(channels) == 28, 'Check location and rotation keys')
    all_names = [o.name for o in scene.objects]
    order = [all_names.index(name) for name in reference_names]
    lights = sorted(bpy.data.lights, key=lambda lamp: lamp.name)
    buf = np.empty(16 * len(all_names), np.float32)
    worst = energy = 0.
    for i, frame in enumerate(FRAMES):
        scene.frame_set(frame)
        scene.objects.foreach_get('matrix_world', buf)
        matrices = buf.reshape(-1, 16)[order].reshape(-1)
        cam = scene.camera.data
        opt = [cam.lens, cam.dof.focus_distance, cam.dof.aperture_fstop,
               *(light.energy for light in lights)]
        worst = max(worst, float(np.max(np.abs(original[i] - matrices))))
        energy = max(energy, float(np.max(np.abs(lens[i] - opt))))
        if frame % 50 == 0:
            time.sleep(.10)
    require(worst < 1e-5 and energy < 1e-4, 'Control scene diverges from master')
    return dict(bones=len(rig.pose.bones), rigid_parts=len(parents),
                animated_controls=len(animated), channels=len(channels),
                transform_error=worst, optics_and_energy_error=energy)


def baked_sampling():
    """Inspect each action in the baked project before loading the control file."""
    channels = [curve for action in bpy.data.actions for layer in action.layers
                for strip in layer.strips for bag in strip.channelbags for curve in bag.fcurves]
    expected = np.arange(602, dtype=np.float32)
    require(len(channels) > 0, 'No baked curves')
    for curve in channels:
        keys = curve.keyframe_points
        require(len(keys) == 602, 'Check baked sample count')
        samples = np.empty(1204, dtype=np.float32)
        keys.foreach_get('co', samples)
        require(np.array_equal(samples[::2], expected) and np.isfinite(samples).all(),
                'Unexpected baked sample times or values')
        require(all(p.interpolation == 'LINEAR' for p in keys), 'Expected linear interpolation')
    return len(channels)


def timeline():
    scene = read_scene('05_edit/Ember_Edit.blend')
    require(scene.view_settings.view_transform == 'Standard' and
            scene.sequencer_colorspace_settings.name == 'sRGB' and
            scene.render.filepath == '//../07_output/Ember_Edit_',
            'Check editor color settings or output path')
    strips = scene.sequence_editor.strips
    require(scene.render.use_sequencer and len(strips) == 3, 'Check sequencer')
    audio = set()
    images = 0
    for track in strips:
        require((track.left_handle, track.right_handle) == (1, 601),
                'Check start or end of ' + track.name)
        if track.type == 'SOUND':
            loc = track.sound.filepath
            path = Path(bpy.path.abspath(loc)).resolve()
            require(loc.startswith('//') and path.is_file() and path.parent == ROOT / '06_audio',
                    'Audio missing or outside the package')
            audio.add(path.name)
        elif track.type == 'IMAGE':
            directory = Path(bpy.path.abspath(track.directory)).resolve()
            require(track.directory.startswith('//') and directory == ROOT / '04_render/S01',
                    'Unexpected frame directory')
            for frame, element in enumerate(track.elements, 1):
                expected = f'Ember_{frame:04d}.png'
                require(element.filename == expected and (directory / expected).is_file(),
                        'Missing or misplaced ' + expected)
                images += 1
        else:
            raise ValueError('Unknown strip ' + track.name)
    require(images == 600 and audio == {'01_Ember.wav', '02_Contact.wav'}, 'Check media count')
    return images, len(audio)


def main():
    if '--' in sys.argv:
        require(sys.argv[sys.argv.index('--')+1:] in ([], ['5682']), 'Unexpected project')
    names, x, a, orbit, offset = take('01_project/Ember.blend')
    second, y, b, replay, sweep = take('03_cache/Ember_Baked.blend')
    channels = baked_sampling()
    require(names == second, 'Objects or their order changed')
    d = float(np.abs(x-y).max())
    e = float(np.abs(a-b).max())
    require(d < 0.00001 and e < 0.0001, 'Check baked animation')
    require(all(abs(v-360) < 0.005 for v in (orbit, replay)), 'Orbit changed')
    require(all(abs(v-130) < 0.005 for v in (offset, sweep)), 'Relative ribbon travel changed')
    rig = compare_controls(names, x, a)
    images, audio = timeline()
    print('EMBER_CHECK ' + json.dumps(dict(
        baked_channels=channels, result='PASS', rig=rig, blender=bpy.app.version_string, frames=len(FRAMES), cameras=1,
        objects=len(names), matrix_comparisons=len(names)*len(FRAMES),
        max_matrix_error=d, max_optics_and_energy_error=e, orbit_deg=round(orbit,4),
        ribbon_relative_net_deg=round(offset,4), images=images, audio_tracks=audio),
        sort_keys=True))


if __name__ == '__main__':
    main()
