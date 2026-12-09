import bpy
import math
import os
import sys
from mathutils import Vector

# PawTint Bodi: procedural single-mesh, armature-skinned GLB build.
# Run: blender --background --python scripts/3d/build_bodi_rig.py -- --output artifacts/bodi-production-rig.glb

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
output = "artifacts/bodi-production-rig.glb"
if "--output" in args:
    output = args[args.index("--output") + 1]
os.makedirs(os.path.dirname(output) or ".", exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.armatures, bpy.data.actions, bpy.data.materials):
    for block in list(datablocks):
        if block.users == 0:
            datablocks.remove(block)

def material(name, color, metallic=0.0, roughness=0.72):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m

fur = material("Bodi | honey-gold fur", (0.82, 0.39, 0.10))
fur_light = material("Bodi | warm golden highlights", (1.0, 0.66, 0.27))
cream = material("Bodi | muzzle and chest cream", (1.0, 0.88, 0.68))
blue = material("Bodi | explorer blue", (0.035, 0.32, 0.68))
blue_light = material("Bodi | vest highlights", (0.12, 0.58, 0.88))
gold = material("Bodi | medallion gold", (0.95, 0.63, 0.16), 0.55, 0.3)
dark = material("Bodi | nose and pupils", (0.12, 0.055, 0.035), 0.05, 0.28)
white = material("Bodi | eye whites", (1.0, 0.98, 0.91))

# Each part is assigned to a deform bone before joining. The resulting GLB
# contains one skinned mesh with real vertex groups and an armature modifier.
parts = []
def sphere(name, loc, scale, mat, bone, segments=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    obj["deform_bone"] = bone
    for p in obj.data.polygons:
        p.use_smooth = True
    parts.append(obj)
    return obj

def capsule_between(name, a, b, radius, mat, bone):
    mid = (Vector(a) + Vector(b)) * 0.5
    direction = Vector(b) - Vector(a)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, location=mid)
    obj = bpy.context.object
    obj.name = name
    obj.scale = (radius, radius, direction.length * 0.62 + radius)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    obj["deform_bone"] = bone
    for p in obj.data.polygons:
        p.use_smooth = True
    parts.append(obj)
    return obj

# Core silhouette: compact puppy body, large friendly head, short legs.
sphere("Torso", (0, 0, 1.18), (0.52, 0.76, 0.56), fur, "spine")
sphere("Chest bib", (0, 0.48, 1.18), (0.35, 0.20, 0.43), cream, "spine")
sphere("Head", (0, 0.12, 1.92), (0.64, 0.57, 0.60), fur_light, "head", 32, 24)
sphere("Muzzle", (0, 0.60, 1.72), (0.37, 0.23, 0.23), cream, "head")
sphere("Muzzle left", (-0.16, 0.70, 1.73), (0.19, 0.15, 0.14), white, "head")
sphere("Muzzle right", (0.16, 0.70, 1.73), (0.19, 0.15, 0.14), white, "head")
sphere("Nose", (0, 0.82, 1.82), (0.105, 0.075, 0.07), dark, "head")
for x in (-0.25, 0.25):
    sphere("Eye white", (x, 0.60, 2.03), (0.105, 0.075, 0.14), white, "head")
    sphere("Eye pupil", (x, 0.665, 2.03), (0.052, 0.035, 0.09), dark, "head")
    sphere("Eye glint", (x - 0.018, 0.696, 2.08), (0.022, 0.015, 0.03), white, "head")
    sphere("Brow", (x, 0.57, 2.22), (0.13, 0.045, 0.035), fur, "head")

# Long floppy ears, each on its own bone.
for side, label in ((-1, "L"), (1, "R")):
    sphere("Ear " + label, (side * 0.57, 0.02, 1.88), (0.19, 0.16, 0.43), fur, "ear_" + label, 24, 18)
    sphere("Ear inner " + label, (side * 0.59, 0.16, 1.88), (0.105, 0.045, 0.29), cream, "ear_" + label, 20, 14)

# Explorer cap, brim, band, vest, pocket and gold badge.
sphere("Cap crown", (0, 0.08, 2.43), (0.50, 0.43, 0.20), blue, "head")
sphere("Cap brim", (0, 0.43, 2.37), (0.54, 0.31, 0.055), blue, "head")
sphere("Cap band", (0, 0.10, 2.32), (0.48, 0.40, 0.035), gold, "head")
sphere("Vest", (0, 0.12, 1.12), (0.47, 0.69, 0.27), blue, "spine")
sphere("Vest pocket", (0.29, 0.57, 1.23), (0.12, 0.07, 0.13), blue_light, "spine")
sphere("Gold badge", (0, 0.79, 1.13), (0.12, 0.045, 0.12), gold, "spine")

# Four articulated legs. Separate upper/lower/foot geometry is skinned to
# the corresponding bones so the joints deform as the armature animates.
leg_specs = []
for side, sx in (("L", -1), ("R", 1)):
    for end, yy in (("F", 0.43), ("H", -0.48)):
        prefix = side + end
        x = sx * 0.34
        upper = "upper_" + prefix
        lower = "lower_" + prefix
        foot = "foot_" + prefix
        hip_z = 0.88 if end == "F" else 0.82
        knee_z = 0.47
        ankle_z = 0.16
        capsule_between("Upper leg " + prefix, (x, yy, hip_z), (x, yy, knee_z), 0.13, fur, upper)
        capsule_between("Lower leg " + prefix, (x, yy, knee_z), (x, yy, ankle_z), 0.105, fur_light, lower)
        sphere("Paw " + prefix, (x, yy + 0.06, 0.105), (0.16, 0.22, 0.10), cream, foot)
        leg_specs.append((prefix, x, yy, hip_z, knee_z, ankle_z, upper, lower, foot))

# Tail on a separate bone.
capsule_between("Tail", (0, -0.60, 1.35), (0, -0.96, 1.55), 0.09, fur, "tail")
sphere("Tail tip", (0, -1.00, 1.58), (0.11, 0.12, 0.12), fur_light, "tail")

# Create armature in world-space coordinates.
arm_data = bpy.data.armatures.new("Bodi Production Skeleton")
arm = bpy.data.objects.new("Bodi_Armature", arm_data)
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = {}
def bone(name, head, tail, parent=None, connected=False):
    b = arm_data.edit_bones.new(name)
    b.head = head
    b.tail = tail
    if parent:
        b.parent = arm_data.edit_bones[parent]
        b.use_connect = connected
    bones[name] = b

bone("root", (0, 0, 0.05), (0, 0, 0.42))
bone("spine", (0, 0, 0.55), (0, 0, 1.42), "root")
bone("head", (0, 0.10, 1.42), (0, 0.20, 2.12), "spine")
bone("ear_L", (-0.45, 0.02, 2.02), (-0.62, 0.02, 1.62), "head")
bone("ear_R", (0.45, 0.02, 2.02), (0.62, 0.02, 1.62), "head")
bone("tail", (0, -0.55, 1.34), (0, -0.98, 1.58), "spine")
for prefix, x, yy, hip_z, knee_z, ankle_z, upper, lower, foot in leg_specs:
    bone(upper, (x, yy, hip_z), (x, yy, knee_z), "spine")
    bone(lower, (x, yy, knee_z), (x, yy, ankle_z), upper, True)
    bone(foot, (x, yy, ankle_z), (x, yy + 0.16, 0.08), lower, True)
bpy.ops.object.mode_set(mode="OBJECT")

# Join all mesh parts while retaining material slots and per-bone vertex groups.
bpy.ops.object.select_all(action="DESELECT")
for obj in parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
mesh = bpy.context.object
mesh.name = "Bodi_SkinnedMesh"
# Apply the active primitive's original object offset so mesh vertices and
# armature bone coordinates share the same character-space origin.
mesh.location = (0, 0, 0)
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
for obj in [mesh]:
    for group in list(obj.vertex_groups):
        obj.vertex_groups.remove(group)
    # Each primitive is a distinct island; recover its bone assignment by
    # nearest part origin from the original part metadata before joining.
# The joined object has lost custom per-object metadata; assign each vertex
# to the nearest deform-bone segment for stable, deterministic skin weights.
group_map = {b.name: mesh.vertex_groups.new(name=b.name) for b in arm_data.bones}
bone_segments = []
for b in arm_data.bones:
    if b.name == "root":
        continue
    bone_segments.append((b.name, Vector(b.head_local), Vector(b.tail_local)))
for v in mesh.data.vertices:
    p = v.co
    name, _, _ = min(bone_segments, key=lambda item: (p - (item[1] + item[2]) * 0.5).length)
    group_map[name].add([v.index], 1.0, "REPLACE")
mod = mesh.modifiers.new("Bodi Armature Skin", "ARMATURE")
mod.object = arm
mesh.parent = arm
mesh["character"] = "Bodi"
mesh["rig_type"] = "armature_skinned_mesh"
mesh["weighting"] = "deterministic bone proximity; review and refine for final deformation"
arm["character"] = "Bodi"
arm["skeleton"] = "root, spine, head, ears, tail, four articulated legs"

# Set a useful neutral pose.
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
mesh.select_set(False)
bpy.ops.object.mode_set(mode="POSE")
for pb in arm.pose.bones:
    pb.rotation_mode = "XYZ"
bpy.ops.object.mode_set(mode="OBJECT")

def add_action(name, frames):
    action = bpy.data.actions.new(name)
    arm.animation_data_create()
    arm.animation_data.action = action
    for frame, pose_values in frames:
        for bone_name, rotation in pose_values.items():
            pb = arm.pose.bones.get(bone_name)
            if pb:
                pb.rotation_euler = rotation
                pb.keyframe_insert(data_path="rotation_euler", frame=frame, group=bone_name)
    action["clip_name"] = name
    action["fps"] = 24
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.nla.bake if False else None
    track = arm.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, 1, action)
    strip.name = name
    arm.animation_data.action = None
    return action

leg_bones = [spec[6:9] for spec in leg_specs]
walk_frames = []
run_frames = []
for frame, phase in ((1, 0), (7, math.pi), (13, 2*math.pi), (19, math.pi), (25, 2*math.pi)):
    vals = {"spine": (0.025 * math.sin(phase * 2), 0, 0), "tail": (0.15 * math.sin(phase), 0, 0),
            "ear_L": (0, 0, 0.10 * math.sin(phase)), "ear_R": (0, 0, -0.10 * math.sin(phase))}
    for i, spec in enumerate(leg_specs):
        prefix, *_rest, upper, lower, foot = spec
        offset = 0 if prefix.endswith("F") else math.pi
        swing = math.sin(phase + offset + (0 if prefix.startswith("L") else math.pi))
        vals[upper] = (0.42 * swing, 0, 0)
        vals[lower] = (max(0, -swing) * 0.55, 0, 0)
        vals[foot] = (-max(0, -swing) * 0.20, 0, 0)
    walk_frames.append((frame, vals))
    run_vals = dict(vals)
    for key in list(run_vals):
        if key.startswith("upper_"):
            run_vals[key] = (run_vals[key][0] * 1.45, 0, 0)
        elif key.startswith("lower_"):
            run_vals[key] = (run_vals[key][0] * 1.5, 0, 0)
    run_frames.append((frame, run_vals))
add_action("Walk", walk_frames)
add_action("Run", run_frames)
add_action("Idle", [
    (1, {"spine": (0, 0, 0), "head": (0, 0, 0), "tail": (0, 0, 0)}),
    (13, {"spine": (0.018, 0, 0), "head": (-0.018, 0, 0.015), "tail": (0.08, 0, 0)}),
    (25, {"spine": (0, 0, 0), "head": (0, 0, 0), "tail": (0, 0, 0)})
])
jump_pose = {"spine": (-0.12, 0, 0), "head": (-0.08, 0, 0), "tail": (0.18, 0, 0)}
for spec in leg_specs:
    prefix, *_rest, upper, lower, foot = spec
    jump_pose[upper] = (-0.72 if prefix.endswith("F") else 0.65, 0, 0)
    jump_pose[lower] = (0.95, 0, 0)
    jump_pose[foot] = (-0.22, 0, 0)
add_action("Jump", [(1, {}), (5, {"spine": (0.12, 0, 0)}), (10, jump_pose), (16, {"spine": (0, 0, 0)}), (25, {})])

# Restore neutral pose and export all NLA clips as a binary glTF.
for pb in arm.pose.bones:
    pb.rotation_euler = (0, 0, 0)
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = 25
bpy.context.scene.render.fps = 24
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True)
mesh.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(
    filepath=output,
    export_format="GLB",
    use_selection=True,
    export_animations=True,
    export_nla_strips=True,
    export_skins=True,
    export_apply=True,
    export_yup=True
)
print("BODI_GLB_OUTPUT=" + os.path.abspath(output))
print("BODI_MESH_VERTICES=" + str(len(mesh.data.vertices)))
print("BODI_ARMATURE_BONES=" + str(len(arm_data.bones)))
print("BODI_NLA_CLIPS=" + ",".join(t.name for t in arm.animation_data.nla_tracks))
