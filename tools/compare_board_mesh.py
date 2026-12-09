"""Independent check of the merged board mesh: python tools/compare_board_mesh.py <original.nif> <merged.nif>
Imports both files through PyNifly in headless Blender (tools/blender_dump_nif.py: the importer applies the NIF transforms, so it is independent of
the merge code) and requires: vertices, normals and triangle count identical in world space (every vertex of one file has a vertex within 0.02 of the
other, normals within ~6 degrees (the dump rounds to 3 decimals)), a lower shape count, and the Havok collision blocks field-for-field equal (PyFFI dump with the addresses of
references removed). Exit 0 = all checks passed. Writes only to the scratch folder."""
import collections, json, math, os, re, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLENDER = "C:/Program Files/Blender Foundation/Blender 5.0/blender.exe"
if not hasattr(time, "clock"):
    time.clock = time.perf_counter
a_path, b_path = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
tmp = tempfile.mkdtemp(prefix="missives_mesh_")
dumps = []
for i, p in enumerate((a_path, b_path)):
    out = os.path.join(tmp, "dump%d.json" % i)
    r = subprocess.run([BLENDER, "--background", "--python", HERE + "/tools/blender_dump_nif.py", "--", p, out], capture_output=True, text=True)
    if not os.path.exists(out):
        sys.exit("Blender/PyNifly could not import " + p + "\n" + r.stdout[-600:])
    dumps.append(json.load(open(out)))
A, B = dumps
fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name + ((" - " + detail) if detail else ""))


def flat(D, key):
    return [x for r in D if not r["name"].startswith("bhk") for x in r[key]]


def nearest_ok(P, Q, tol=0.02):
    grid = collections.defaultdict(list)
    for i, q in enumerate(Q):
        grid[tuple(math.floor(c / 0.05) for c in q)].append(i)
    worst, miss = 0.0, 0
    match = []
    for p in P:
        k = tuple(math.floor(c / 0.05) for c in p)
        best = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for i in grid.get((k[0] + dx, k[1] + dy, k[2] + dz), []):
                        d = math.dist(p, Q[i])
                        if best is None or d < best[0]:
                            best = (d, i)
        if best is None or best[0] > tol:
            miss += 1
            match.append(None)
        else:
            worst = max(worst, best[0])
            match.append(best[1])
    return miss, worst, match


meshesA = [r for r in A if not r["name"].startswith("bhk")]
meshesB = [r for r in B if not r["name"].startswith("bhk")]
check("PyNifly (Blender) imports both files", True, "%d shapes -> %d shapes" % (len(meshesA), len(meshesB)))
check("fewer shapes (draw calls)", len(meshesB) < len(meshesA))
check("triangle count identical", sum(r["tris"] for r in meshesA) == sum(r["tris"] for r in meshesB), "%d vs %d" % (sum(r["tris"] for r in meshesA), sum(r["tris"] for r in meshesB)))
va, vb, na, nb = flat(A, "verts"), flat(B, "verts"), flat(A, "normals"), flat(B, "normals")
check("vertex count identical", len(va) == len(vb), "%d vs %d" % (len(va), len(vb)))
m1, w1, mt = nearest_ok(va, vb)
m2, w2, _ = nearest_ok(vb, va)
check("every original vertex exists in the merged mesh (world space, 0.02)", m1 == 0, "missing %d, worst %.4f" % (m1, w1))
check("every merged vertex exists in the original (world space, 0.02)", m2 == 0, "missing %d, worst %.4f" % (m2, w2))
def pair_ok(P, PN, Q, QN, tol=0.02):
    """every (position, normal) of P has a vertex of Q within tol whose normal agrees (double-sided notes have coincident vertices)"""
    grid = collections.defaultdict(list)
    for i, q in enumerate(Q):
        grid[tuple(math.floor(c / 0.05) for c in q)].append(i)
    bad = 0
    for p_, n_ in zip(P, PN):
        k = tuple(math.floor(c / 0.05) for c in p_)
        found = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for i in grid.get((k[0] + dx, k[1] + dy, k[2] + dz), []):
                        if math.dist(p_, Q[i]) <= tol and sum(x * y for x, y in zip(n_, QN[i])) >= 0.995:
                            found = True
        bad += not found
    return bad


bad1, bad2 = pair_ok(va, na, vb, nb), pair_ok(vb, nb, va, na)
check("normals identical at matching vertices (both directions)", bad1 == 0 and bad2 == 0, "orig->merged %d unmatched, merged->orig %d unmatched" % (bad1, bad2))
ca = sorted(tuple(sorted(r["verts"])) for r in A if r["name"].startswith("bhk"))
cb = sorted(tuple(sorted(r["verts"])) for r in B if r["name"].startswith("bhk"))
check("collision box shapes identical (world vertices)", ca == cb, "%d boxes" % len(ca))

from pyffi.formats.nif import NifFormat  # noqa: E402


def bhk_fields(path):
    d = NifFormat.Data()
    with open(path, "rb") as f:
        d.read(f)
    out = collections.Counter()
    for r in d.roots:
        for b in r.tree():
            if type(b).__name__.startswith("bhk"):
                out[re.sub(r"0x[0-9A-Fa-f]+", "0x", str(b))] += 1
    return out


fa, fb = bhk_fields(a_path), bhk_fields(b_path)
check("Havok collision blocks field-for-field equal (PyFFI, reference addresses removed)", fa == fb, "%d blocks" % sum(fa.values()))
print("RESULT:", "ALL PASSED" if not fails else "%d FAILED" % fails)
sys.exit(1 if fails else 0)
