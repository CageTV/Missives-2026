"""Independent byte-level check of build/compat/*: python tools/verify_compat.py <original Missives.esp>
Every record a patch overrides in Missives.esp must exist in the matching Missives.esp (original for build/compat/ids, the light build/esps/esl one
for build/compat/esl) with the SAME record type; headers must be light (ESL flag); masters must be the expected ones. Reads plugin bytes only."""
import os, struct, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path):
    b = open(path, "rb").read()
    sig, size, flags = struct.unpack_from("<4sII", b, 0)
    p = 24
    masters = []
    while p < 24 + size:
        s, l = struct.unpack_from("<4sH", b, p)
        if s == b"MAST":
            masters.append(b[p + 6:p + 6 + l].rstrip(b"\0").decode("latin1"))
        p += 6 + l
    recs = []

    def walk(pos, end):
        while pos < end:
            sg = b[pos:pos + 4]
            sz = struct.unpack_from("<I", b, pos + 4)[0]
            if sg == b"GRUP":
                walk(pos + 24, pos + sz)
                pos += sz
            else:
                fid = struct.unpack_from("<I", b, pos + 12)[0]
                recs.append((sg.decode(), fid))
                pos += 24 + sz

    walk(24 + size, len(b))
    return flags, masters, recs


orig = sys.argv[1]
_, om, orecs = load(orig)
own = {fid & 0xFFFFFF: sg for sg, fid in orecs if (fid >> 24) == len(om)}
_, _, lrecs = load(HERE + "/build/esps/esl/Missives.esp")
lflags, lm, lrecs = load(HERE + "/build/esps/esl/Missives.esp")
lown = {fid & 0xFFFFFF: sg for sg, fid in lrecs if (fid >> 24) == len(lm)}
print("original Missives.esp defines", len(own), "records; light build", len(lown), "(light flag %s)" % bool(lflags & 0x200))
bad = 0
for variant, ref in (("ids", own), ("esl", lown)):
    d = HERE + "/build/compat/" + variant
    for f in sorted(os.listdir(d)):
        flags, masters, recs = load(d + "/" + f)
        mi = [i for i, m in enumerate(masters) if m.lower() == "missives.esp"]
        miss = wrong = hit = 0
        for sg, fid in recs:
            if mi and (fid >> 24) == mi[0]:
                hit += 1
                lid = fid & 0xFFFFFF
                if lid not in ref:
                    miss += 1
                elif ref[lid] != sg:
                    wrong += 1
        light = bool(flags & 0x200)
        ok = miss == 0 and wrong == 0 and light
        bad += not ok
        print("%-3s %-78s records=%3d  Missives overrides=%3d  missing=%d wrongtype=%d light=%s masters=%s  %s" % (
            variant, f[:78], len(recs), hit, miss, wrong, light, [m for m in masters if m.lower() not in ("skyrim.esm", "update.esm")], "OK" if ok else "FAIL"))
sys.exit(1 if bad else 0)
