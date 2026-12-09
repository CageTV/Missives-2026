"""Optional fewer-draw-calls board mesh: python tools/make_board_mesh.py <original MissiveBoard.nif> <out.nif>

The original board (Missives 2.03) draws 12 shapes + 6 LOD shapes. Nine of the shapes are separate paper notes. Notes that use the SAME texture set,
shader flags and alpha settings are merged into one shape (vertices baked into the board's space), so the file draws fewer shapes while every
texture path stays exactly as it was (retexture mods such as Missives - Notes Retexture keep working). Map, Dagger, the planks, the supports
and the collision are not touched. Uses PyFFI (LE format only) -- the result must be validated with an independent parser (PyNifly in Blender,
tools/blender-nif-validate.py in the toolkit) before it goes in a package. Writes only <out.nif>.
"""
import math, sys, time

if not hasattr(time, "clock"):  # PyFFI 2.2.3 on Python 3.12+
    time.clock = time.perf_counter
from pyffi.formats.nif import NifFormat


def s(x):
    return x.decode("latin1") if isinstance(x, bytes) else str(x)


def flagtext(f):
    return "\n".join(str(f).split("\n")[1:])  # first line holds the object address


def lsp_alpha(shape):
    lsp = al = None
    for p in shape.bs_properties:
        if isinstance(p, NifFormat.BSLightingShaderProperty):
            lsp = p
        elif isinstance(p, NifFormat.NiAlphaProperty):
            al = p
    return lsp, al


def key(shape):
    lsp, al = lsp_alpha(shape)
    ts = lsp.texture_set
    return (
        s(shape.name),
        tuple(s(t) for t in ts.textures),
        lsp.skyrim_shader_type, flagtext(lsp.shader_flags_1), flagtext(lsp.shader_flags_2),
        round(lsp.alpha, 4), round(lsp.glossiness, 3), round(lsp.specular_strength, 3),
        tuple(round(x, 4) for x in (lsp.emissive_color.r, lsp.emissive_color.g, lsp.emissive_color.b)), round(lsp.emissive_multiple, 3),
        tuple(round(x, 4) for x in (lsp.uv_offset.u, lsp.uv_offset.v, lsp.uv_scale.u, lsp.uv_scale.v)),
        (al.flags, al.threshold) if al else None,
        shape.data.has_vertex_colors, len(shape.data.uv_sets),
        bool(shape.controller), bool(shape.get_extra_datas()), bool(getattr(shape, "collision_object", None)), shape.flags,
    )


def apply(shape, v):
    """Local -> parent space of a NiAVObject: parent = translation + scale * (v * R): NIF rotation matrices act on ROW vectors (checked against
    PyNifly / Blender's import in tools/compare_board_mesh.py; the column-vector reading puts the notes in the wrong place)."""
    r, sc, t = shape.rotation, shape.scale, shape.translation
    return (
        t.x + sc * (v.x * r.m_11 + v.y * r.m_21 + v.z * r.m_31),
        t.y + sc * (v.x * r.m_12 + v.y * r.m_22 + v.z * r.m_32),
        t.z + sc * (v.x * r.m_13 + v.y * r.m_23 + v.z * r.m_33),
    )


def rot(shape, v):
    r = shape.rotation
    x, y, z = (v.x * r.m_11 + v.y * r.m_21 + v.z * r.m_31, v.x * r.m_12 + v.y * r.m_22 + v.z * r.m_32, v.x * r.m_13 + v.y * r.m_23 + v.z * r.m_33)
    n = math.sqrt(x * x + y * y + z * z) or 1.0
    return x / n, y / n, z / n


def merge(group):
    first = group[0]
    d = first.data
    n_total = sum(g.data.num_vertices for g in group)
    verts, norms, tans, bitans, cols, uvs, tris = [], [], [], [], [], [], []
    for g in group:
        gd = g.data
        base = len(verts)
        for v in gd.vertices:
            verts.append(apply(g, v))
        for v in gd.normals:
            norms.append(rot(g, v))
        for v in gd.tangents:
            tans.append(rot(g, v))
        for v in gd.bitangents:
            bitans.append(rot(g, v))
        if gd.has_vertex_colors:
            cols.extend((c.r, c.g, c.b, c.a) for c in gd.vertex_colors)
        uvs.extend((u.u, u.v) for u in gd.uv_sets[0])
        for t in gd.triangles:
            tris.append((t.v_1 + base, t.v_2 + base, t.v_3 + base))
    assert n_total == len(verts) == len(norms) == len(tans) == len(bitans) == len(uvs) and n_total < 65535
    d.num_vertices = n_total
    d.vertices.update_size()
    d.normals.update_size()
    d.tangents.update_size()
    d.bitangents.update_size()
    if d.has_vertex_colors:
        d.vertex_colors.update_size()
    d.uv_sets.update_size()
    for i in range(n_total):
        d.vertices[i].x, d.vertices[i].y, d.vertices[i].z = verts[i]
        d.normals[i].x, d.normals[i].y, d.normals[i].z = norms[i]
        d.tangents[i].x, d.tangents[i].y, d.tangents[i].z = tans[i]
        d.bitangents[i].x, d.bitangents[i].y, d.bitangents[i].z = bitans[i]
        d.uv_sets[0][i].u, d.uv_sets[0][i].v = uvs[i]
        if cols:
            d.vertex_colors[i].r, d.vertex_colors[i].g, d.vertex_colors[i].b, d.vertex_colors[i].a = cols[i]
    d.num_triangles = len(tris)
    d.num_triangle_points = 3 * len(tris)
    d.triangles.update_size()
    for i, (a, b, c) in enumerate(tris):
        d.triangles[i].v_1, d.triangles[i].v_2, d.triangles[i].v_3 = a, b, c
    d.num_match_groups = 0
    d.match_groups.update_size()
    first.translation.x = first.translation.y = first.translation.z = 0.0
    first.scale = 1.0
    r = first.rotation
    r.m_11 = r.m_22 = r.m_33 = 1.0
    r.m_12 = r.m_13 = r.m_21 = r.m_23 = r.m_31 = r.m_32 = 0.0
    d.update_center_radius()


src, dst = sys.argv[1], sys.argv[2]
data = NifFormat.Data()
with open(src, "rb") as f:
    data.read(f)
root = data.roots[0]
notes = [c for c in root.children if isinstance(c, NifFormat.NiTriShape) and s(c.name) == "Note01"]
groups = {}
for n in notes:
    groups.setdefault(key(n), []).append(n)
before = sum(1 for c in root.children if isinstance(c, NifFormat.NiTriShape))
for k, grp in groups.items():
    tex = k[1][0].split("\\")[-1]
    print("group %-22s %d note(s)" % (tex, len(grp)))
    if len(grp) > 1:
        merge(grp)
        for extra in grp[1:]:
            root.remove_child(extra)
after = sum(1 for c in root.children if isinstance(c, NifFormat.NiTriShape))
print("NiTriShape children: %d -> %d" % (before, after))
with open(dst, "wb") as f:
    data.write(f)
print("written", dst)
