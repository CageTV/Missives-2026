"""Stages the package: python tools/package.py <version> [--install <mod folder>]
Layout (an add-on over Missives 2.03): Missives 2026 - Fixes.esp, SKSE/Plugins/Missives2026.dll, Scripts/*.pex, Scripts/Source/*.psc, README.txt, LICENSE.txt, NOTICE.txt.
Writes release/Missives 2026 <version>/ and a zip next to it."""
import os, shutil, sys, zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLL = r"E:/WorkSpace/ng-build/build/release/out/Missives2026/Missives2026.dll"
ver = sys.argv[1]
stage = os.path.join(HERE, "release", "Missives 2026 " + ver)
if os.path.exists(stage):
    shutil.rmtree(stage)
for d in ("SKSE/Plugins", "Scripts/Source"):
    os.makedirs(os.path.join(stage, d))
shutil.copy2(DLL, os.path.join(stage, "SKSE/Plugins/Missives2026.dll"))
comp = os.path.join(HERE, "scripts", "compiled")
for f in sorted(os.listdir(comp)):
    if f.lower().endswith(".pex"):
        shutil.copy2(os.path.join(comp, f), os.path.join(stage, "Scripts", f))
src = os.path.join(HERE, "scripts", "src")
for f in sorted(os.listdir(src)):
    if f.lower().endswith(".psc"):
        shutil.copy2(os.path.join(src, f), os.path.join(stage, "Scripts/Source", f))
shutil.copy2(os.path.join(HERE, "fixes", "Missives 2026 - Fixes.esp"), os.path.join(stage, "Missives 2026 - Fixes.esp"))
shutil.copy2(os.path.join(HERE, "docs", "README-package.txt"), os.path.join(stage, "README.txt"))
shutil.copy2(os.path.join(HERE, "docs", "NOTICE.txt"), os.path.join(stage, "NOTICE.txt"))
shutil.copy2(os.path.join(HERE, "LICENSE.txt"), os.path.join(stage, "LICENSE.txt"))
zp = stage + ".zip"
if os.path.exists(zp):
    os.remove(zp)
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(stage):
        for f in files:
            full = os.path.join(root, f)
            z.write(full, os.path.relpath(full, stage))
print("staged", stage, "->", zp)
if "--install" in sys.argv:
    dest = sys.argv[sys.argv.index("--install") + 1]
    shutil.copytree(stage, dest, dirs_exist_ok=True)
    print("installed into", dest)
