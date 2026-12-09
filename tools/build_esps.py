"""Builds the merged Missives.esp (original + the fixes of fixes/yaml, same FormIDs, replaces the original) and the light (ESL) version
(every record renumbered into the light range, header 1.71) from the ORIGINAL Missives 2.03 plugin.

Usage: python tools/build_esps.py <original Missives.esp> <out dir>
Writes <out>/merged/Missives.esp, <out>/esl/Missives.esp, <out>/esl/remap.json (old local id -> new local id) and the intermediate yaml.
Needs the toolkit's Spriggit wrapper (tools/spriggit-cli.sh). Short scratch paths are used because Spriggit fails on long nested ones.
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = "C:/Skyrim-Claude Code Modder's Toolkit"
SPR = TOOLKIT + "/tools/spriggit-cli.sh"
PKG = ["--PackageName", "Spriggit.Yaml.Skyrim", "--PackageVersion", "0.41.0"]

src = os.path.abspath(sys.argv[1])
out = os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
SCR = "C:/Temp/missives_build"


def spriggit(mode, i, o, release=False):
    cmd = ["bash", SPR, mode, "--InputPath", i, "--OutputPath", o] + PKG + (["--GameRelease", "SkyrimSE"] if mode == "serialize" else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(mode + " failed:\n" + (r.stdout + r.stderr)[-800:])


def fresh(p):
    if os.path.isdir(p):
        shutil.rmtree(p)
    os.makedirs(p)


# 1. original -> yaml
base = SCR + "/base"
fresh(SCR)
spriggit("serialize", src, base)

# 2. apply the fixes (full copies of the changed records)
fx = HERE + "/fixes/yaml"
for sub in ("Quests", "FormLists"):
    for f in os.listdir(fx + "/" + sub):
        dst = base + "/" + sub + "/" + f
        assert os.path.exists(dst), dst + " does not exist in the original"
        shutil.copyfile(fx + "/" + sub + "/" + f, dst)
print("fixes applied")

merged_yaml = SCR + "/merged"
shutil.copytree(base, merged_yaml)
os.makedirs(out + "/merged", exist_ok=True)
spriggit("deserialize", merged_yaml, SCR + "/Missives_merged.esp")
shutil.copyfile(SCR + "/Missives_merged.esp", out + "/merged/Missives.esp")
print("merged plugin written")

# 3. light version: renumber every record this plugin defines into 0x001 ... (header 1.71 allows 0x000-0xFFF)
own = set()
for r, d, fs in os.walk(merged_yaml):
    for f in fs:
        if f.endswith(".yaml"):
            t = open(os.path.join(r, f), encoding="utf-8").read()
            for m in re.finditer(r"^\s*FormKey: ([0-9A-F]{6}):Missives\.esp", t, re.M):
                own.add(int(m.group(1), 16))
ids = sorted(own)
print(len(ids), "records defined by Missives.esp")
if len(ids) > 4095:
    sys.exit("does not fit a light plugin")
# the first 2048 records take 0x800-0xFFF (the range every runtime accepts); only the overflow goes below 0x800 (header 1.71 allows it: SE/AE 1.6.1130 and newer)
remap = {old: (0x800 + i if i < 2048 else 1 + (i - 2048)) for i, old in enumerate(ids)}
pat = re.compile(r"\b([0-9A-F]{6}):Missives\.esp")

esl_yaml = SCR + "/esl"
fresh(esl_yaml)
for r, d, fs in os.walk(merged_yaml):
    rel = os.path.relpath(r, merged_yaml)
    os.makedirs(os.path.join(esl_yaml, rel), exist_ok=True)
    for f in fs:
        p = os.path.join(r, f)
        if f.endswith(".yaml"):
            t = open(p, encoding="utf-8").read()
            t = pat.sub(lambda m: "%06X:Missives.esp" % remap[int(m.group(1), 16)], t)
            nf = pat.sub(lambda m: "%06X:Missives.esp" % remap[int(m.group(1), 16)], f)
            open(os.path.join(esl_yaml, rel, nf), "w", encoding="utf-8", newline="").write(t)
        else:
            shutil.copyfile(p, os.path.join(esl_yaml, rel, f))
# folders whose names carry a FormID (dialogue topics, worldspace cells) are renamed too
for r, d, fs in sorted(os.walk(esl_yaml, topdown=False)):
    for n in d:
        nn = pat.sub(lambda m: "%06X:Missives.esp" % remap[int(m.group(1), 16)], n)
        if nn != n:
            os.rename(os.path.join(r, n), os.path.join(r, nn))

hdr = esl_yaml + "/RecordData.yaml"
t = open(hdr, encoding="utf-8").read()
t = t.replace("    Version: 1.7\n", "    Version: 1.71\n  Flags:\n  - Small\n", 1) if "Flags:" not in t.split("MasterReferences")[0] else t.replace("    Version: 1.7\n", "    Version: 1.71\n", 1)
open(hdr, "w", encoding="utf-8", newline="").write(t)
os.makedirs(out + "/esl", exist_ok=True)
spriggit("deserialize", esl_yaml, SCR + "/Missives_esl.esp")
shutil.copyfile(SCR + "/Missives_esl.esp", out + "/esl/Missives.esp")
json.dump({"%06X" % k: "%06X" % v for k, v in remap.items()}, open(out + "/esl/remap.json", "w"), indent=0)
shutil.copytree(merged_yaml, out + "/merged_yaml", dirs_exist_ok=True)
print("light plugin written")
