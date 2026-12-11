"""Builds the compatibility plugins of the installer (python tools/build_compat.py [--with-bhp]).

1. `Missives 2026 - Quest Edits Compat.esp` (ids variant, for the Fixes / Merged editions): the 27 Track quests with BOTH changes, the board
   condition edit of "Missives - Quest Edits for Unique Missive Boards" (Missile) and our CompleteQuest/FailQuest stage flags. Without it the
   later plugin of the two silently undoes the other.
2. Light (ESL edition) copies, renumbered with esl/remap.json so they point at the renumbered Missives.esp. Same file names as the originals,
   so they overwrite them: Quest Edits (with our 27 quests already forwarded), Missives are in Skyrim (Deliveries, lordmentat),
   its Quest Edits patch, Missives - Voice and Quest Expansion (PigeonSerpa; MissivesExpansion.esp). `--with-bhp` also builds the Bounty Hunter Missives patch (permission not confirmed: left out of the package by default).

Sources are the user's installed copies in E:/MO2_test/mods. Output: build/compat/{ids,esl}/<file>.esp. Needs the toolkit's Spriggit wrapper;
short scratch paths because Spriggit fails on long nested ones. Nothing in the game or mod folders is written.
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = "C:/Skyrim-Claude Code Modder's Toolkit"
SPR = TOOLKIT + "/tools/spriggit-cli.sh"
PKG = ["--PackageName", "Spriggit.Yaml.Skyrim", "--PackageVersion", "0.41.0"]
M = "E:/MO2_test/mods"
SCR = "C:/Temp/missives_compat"
OUT = HERE + "/build/compat"

ORIG = M + "/Missives/Missives.esp"
QE = ("Missives - Quest Edits for Unique Missive Boards.esp", M + "/Missives - Quest Edits for Unique Missive Board Mods/Missives - Quest Edits for Unique Missive Boards.esp")
DELIV = ("Missives - Deliveries in Skyrim.esp", M + "/Missives are in Skyrim/Missives - Deliveries in Skyrim.esp")
DQE = ("Missives - Deliveries in Skyrim - Quest Edits for Unique Missive Boards.esp",
       M + "/Missives are in Skyrim Patch/Missives - Deliveries in Skyrim - Quest Edits for Unique Missive Boards.esp")
BHP = ("Bounty Hunter - Missives Patch.esp", M + "/Bounty Hunter - Bounty Perks/Bounty Hunter - Missives Patch.esp")
MEX = ("MissivesExpansion.esp", M + "/Missives - Voice and Quest Expansion/MissivesExpansion.esp")
BR = ("Missives - Boards Redone.esp", M + "/Missives - Boards Redone/Missives - Boards Redone.esp")
COMPAT = "Missives 2026 - Quest Edits Compat.esp"


def spriggit(mode, i, o):
    cmd = ["bash", SPR, mode, "--InputPath", i, "--OutputPath", o] + PKG + (["--GameRelease", "SkyrimSE"] if mode == "serialize" else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(mode + " failed:\n" + (r.stdout + r.stderr)[-800:])


def fresh(p):
    if os.path.isdir(p):
        shutil.rmtree(p)
    os.makedirs(p)


def rd(p):
    return open(p, encoding="utf-8", newline="").read().replace("\r\n", "\n")


def wr(p, t):
    open(p, "w", encoding="utf-8", newline="").write(t)


def set_modkey(ydir, name):
    p = ydir + "/RecordData.yaml"
    t = rd(p)
    t, n = re.subn(r"^ModKey: .*$", "ModKey: " + name, t, count=1, flags=re.M)
    assert n == 1
    wr(p, t)
    p = ydir + "/spriggit-meta.json"
    t = rd(p)
    t, n = re.subn(r'"ModKey": "[^"]*"', '"ModKey": "%s"' % name, t, count=1)
    assert n == 1
    wr(p, t)


remap = {int(k, 16): int(v, 16) for k, v in json.load(open(HERE + "/esl/remap.json")).items()}
PAT = re.compile(r"\b([0-9A-F]{6}):Missives\.esp")


def sub_ids(t):
    def f(m):
        old = int(m.group(1), 16)
        if old not in remap:
            sys.exit("a Missives.esp record that the light edition does not have: %06X" % old)
        return "%06X:Missives.esp" % remap[old]
    return PAT.sub(f, t)


def remap_dir(src, dst):
    fresh(dst)
    for r, d, fs in os.walk(src):
        rel = os.path.relpath(r, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in fs:
            p = os.path.join(r, f)
            if f.endswith(".yaml"):
                wr(os.path.join(dst, rel, f), sub_ids(rd(p)))
            else:
                shutil.copyfile(p, os.path.join(dst, rel, f))
    for r, d, fs in sorted(os.walk(dst, topdown=False)):
        for n in d:
            nn = PAT.sub(lambda m: "%06X:Missives.esp" % remap[int(m.group(1), 16)], n)
            if nn != n:
                os.rename(os.path.join(r, n), os.path.join(r, nn))


MARK = "M26-ESL | "


def stamp(ydir):
    """The DLL tells our light copies from a third-party light plugin that still uses the original ids by this header description."""
    p = ydir + "/RecordData.yaml"
    t = rd(p)
    if MARK in t:
        return
    if re.search(r"^  Description: ", t, flags=re.M):
        t, n = re.subn(r"^(  Description: )([\"']?)", lambda m: m.group(1) + m.group(2) + MARK, t, count=1, flags=re.M)
    else:
        t, n = re.subn(r"^(  Author: .*)$", lambda m: m.group(1) + "\n  Description: " + MARK + "FormIDs renumbered for the light Missives.esp", t, count=1, flags=re.M)
    assert n == 1
    wr(p, t)


def build(ydir, name, variant):
    os.makedirs(OUT + "/" + variant, exist_ok=True)
    if variant == "esl":
        stamp(ydir)
    tmp = SCR + "/" + variant + "_" + name
    spriggit("deserialize", ydir, tmp)
    shutil.copyfile(tmp, OUT + "/" + variant + "/" + name)
    print("built", variant, name)


fresh(SCR)
fresh(OUT)
y = {}
for key, (name, path) in dict(orig=("Missives.esp", ORIG), qe=QE, deliv=DELIV, dqe=DQE, mex=MEX, bhp=BHP, br=BR).items():
    if key == "bhp" and "--with-bhp" not in sys.argv:
        continue
    y[key] = SCR + "/y_" + key
    spriggit("serialize", path, y[key])
print("serialized", sorted(y))

# --- our stage-flag edits (fixes/yaml vs the original), forwarded onto Quest Edits' version of the same quests
fx = HERE + "/fixes/yaml/Quests"
qe_fixed = SCR + "/y_qe_fixed"
shutil.copytree(y["qe"], qe_fixed)
compat = SCR + "/y_compat"
fresh(compat)
os.makedirs(compat + "/Quests")
for f in ("RecordData.yaml", "spriggit-meta.json"):
    shutil.copyfile(y["qe"] + "/" + f, compat + "/" + f)
for g in sorted(os.listdir(fx)):
    a, b, c = (rd(y["orig"] + "/Quests/" + g), rd(fx + "/" + g), y["qe"] + "/Quests/" + g)
    if not os.path.exists(c):
        sys.exit("Quest Edits does not override " + g)
    wr(SCR + "/a.tmp", a)
    wr(SCR + "/b.tmp", b)
    d = subprocess.run(["diff", "-U3", SCR + "/a.tmp", SCR + "/b.tmp"], capture_output=True, text=True).stdout
    wr(SCR + "/d.patch", d)
    dstq = compat + "/Quests/" + g
    wr(dstq, rd(c))
    r = subprocess.run(["patch", "-s", "--no-backup-if-mismatch", "-F3", dstq, SCR + "/d.patch"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("could not forward our edit onto Quest Edits for " + g + "\n" + r.stdout + r.stderr)
    shutil.copyfile(dstq, qe_fixed + "/Quests/" + g)  # same forwarded text for the full copy
set_modkey(compat, COMPAT)
print("forwarded", len(os.listdir(fx)), "quests")

build(compat, COMPAT, "ids")
cl = SCR + "/y_compat_esl"
remap_dir(compat, cl)
build(cl, COMPAT, "esl")

# --- light copies of the originals, same file names
sources = dict(qe=(QE[0], qe_fixed), deliv=(DELIV[0], y["deliv"]), dqe=(DQE[0], y["dqe"]), mex=(MEX[0], y["mex"]), br=(BR[0], y["br"]))
if "bhp" in y:
    sources["bhp"] = (BHP[0], y["bhp"])
for key, (name, ydir) in sources.items():
    ly = SCR + "/y_" + key + "_esl"
    remap_dir(ydir, ly)
    build(ly, name, "esl")
print("done ->", OUT)
