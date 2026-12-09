"""Headless Blender dump of a NIF through PyNifly (an independent parse): world-space vertices and normals of every mesh.
  blender.exe --background --python tools/blender_dump_nif.py -- <nif> <out.json>
Used by tools/compare_board_mesh.py. Exit 2 if the import fails (suspect file)."""
import json, sys, traceback

import addon_utils
import bpy

addon_utils.enable("io_scene_nifly", default_set=False, persistent=True)
nif, out = sys.argv[-2], sys.argv[-1]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
try:
    bpy.ops.import_scene.pynifly(filepath=nif)
except Exception:
    traceback.print_exc()
    sys.exit(2)
res = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    m = o.matrix_world
    me = o.data
    me.calc_loop_triangles()
    tex = []
    for mat in me.materials:
        if mat and mat.use_nodes:
            for n in mat.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    tex.append(n.image.name)
    verts = [tuple(round(c, 3) for c in (m @ v.co)) for v in me.vertices]
    nrm = [tuple(round(c, 3) for c in (m.to_3x3() @ v.normal).normalized()) for v in me.vertices]
    res.append({"name": o.name, "tex": tex, "verts": verts, "normals": nrm, "faces": len(me.polygons), "tris": len(me.loop_triangles)})
json.dump(res, open(out, "w"))
print("DUMPED", len(res), "meshes", sum(len(r["verts"]) for r in res), "verts", sum(r["tris"] for r in res), "tris")
