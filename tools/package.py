"""Stages the FOMOD package: python tools/package.py <version> [--install <mod folder>]

  core/    SKSE/Plugins/Missives2026.dll, Scripts/*.pex, Scripts/Source/*.psc          (always installed)
  fixes/   Missives 2026 - Fixes.esp                                                   (edition 1: override of the original Missives.esp)
  merged/  Missives.esp = the original with the fixes merged in, same FormIDs          (edition 2: replaces the original plugin)
  esl/     Missives.esp = the same, renumbered into the light range                     (edition 3: new game only)
  fomod/   info.xml, ModuleConfig.xml

The two Missives.esp files come from tools/build_esps.py (build/esps/). --install copies the plain layout of edition 1 (the FOMOD itself is
for the mod manager). Writes release/Missives 2026 <version>/ and a zip next to it."""
import os, shutil, sys, zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLL = "E:/WorkSpace/ng-build/build/release/out/Missives2026/Missives2026.dll"
ESPS = os.path.join(HERE, "build", "esps")
ver = sys.argv[1]
NAME = "Missives 2026"
stage = os.path.join(HERE, "release", NAME + " " + ver)
if os.path.exists(stage):
    shutil.rmtree(stage)


def put(src, dst):
    os.makedirs(os.path.dirname(os.path.join(stage, dst)), exist_ok=True)
    shutil.copy2(src, os.path.join(stage, dst))


put(DLL, "core/SKSE/Plugins/Missives2026.dll")
comp = os.path.join(HERE, "scripts", "compiled")
for f in sorted(os.listdir(comp)):
    if f.lower().endswith(".pex"):
        put(os.path.join(comp, f), "core/Scripts/" + f)
src = os.path.join(HERE, "scripts", "src")
for f in sorted(os.listdir(src)):
    if f.lower().endswith(".psc"):
        put(os.path.join(src, f), "core/Scripts/Source/" + f)
put(os.path.join(HERE, "fixes", "Missives 2026 - Fixes.esp"), "fixes/Missives 2026 - Fixes.esp")
put(os.path.join(ESPS, "merged", "Missives.esp"), "merged/Missives.esp")
put(os.path.join(ESPS, "esl", "Missives.esp"), "esl/Missives.esp")
put(os.path.join(HERE, "docs", "README-package.txt"), "README.txt")
put(os.path.join(HERE, "docs", "NOTICE.txt"), "NOTICE.txt")
put(os.path.join(HERE, "LICENSE.txt"), "LICENSE.txt")

FIXES_DESC = ("Keeps your original Missives.esp and adds Missives 2026 - Fixes.esp below it (a light plugin: no load order slot). Works with your existing "
              "saves, with Missives - Worldspace Additions and with every patch made for Missives. Recommended.")
MERGED_DESC = ("The original Missives.esp with the fixes merged into it: one plugin instead of two, the same FormIDs and the same file name, so your existing saves, "
               "Missives - Worldspace Additions and every patch still work. Install this mod above the original Missives in your mod manager so that this Missives.esp wins.")
ESL_WARNING = ("WARNING: for a NEW GAME only, and only if you use no patch for Missives. This Missives.esp is light (ESL): it takes no load order slot. "
               "Every record is renumbered, so an existing save that has Missives in it will break, and Missives - Worldspace Additions and any other plugin that "
               "lists Missives.esp as a master will point at the wrong records (they need their own light versions). Needs Skyrim SE/AE 1.6.1130 or newer "
               "(not Skyrim VR). Install this mod above the original Missives in your mod manager so that this Missives.esp wins.")

config = f"""<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://qconsulting.ca/fo3/ModConfig5.0.xsd">
  <moduleName>{NAME}</moduleName>
  <requiredInstallFiles>
    <folder source="core" destination=""/>
    <file source="README.txt" destination="{NAME} README.txt"/>
    <file source="LICENSE.txt" destination="{NAME} LICENSE.txt"/>
    <file source="NOTICE.txt" destination="{NAME} NOTICE.txt"/>
  </requiredInstallFiles>
  <installSteps order="Explicit">
    <installStep name="Missives.esp edition">
      <optionalFileGroups order="Explicit">
        <group name="Which Missives plugin" type="SelectExactlyOne">
          <plugins order="Explicit">
            <plugin name="Fixes plugin (recommended)">
              <description>{escape(FIXES_DESC)}</description>
              <files><file source="fixes\\Missives 2026 - Fixes.esp" destination="Missives 2026 - Fixes.esp"/></files>
              <typeDescriptor><type name="Recommended"/></typeDescriptor>
            </plugin>
            <plugin name="Merged Missives.esp">
              <description>{escape(MERGED_DESC)}</description>
              <files><file source="merged\\Missives.esp" destination="Missives.esp"/></files>
              <typeDescriptor><type name="Optional"/></typeDescriptor>
            </plugin>
            <plugin name="ESL edition (WARNING: read the description)">
              <description>{escape(ESL_WARNING)}</description>
              <files><file source="esl\\Missives.esp" destination="Missives.esp"/></files>
              <typeDescriptor><type name="Optional"/></typeDescriptor>
            </plugin>
          </plugins>
        </group>
      </optionalFileGroups>
    </installStep>
  </installSteps>
</config>
"""
info = f"""<fomod>
  <Name>{NAME}</Name>
  <Version>{ver}</Version>
  <Description>An update layer for Missives (IronDusk33, Nexus 17576): native SKSE Menu Framework settings, quest fixes, and a choice of a fixes plugin, a merged Missives.esp or a light version.</Description>
</fomod>
"""
os.makedirs(os.path.join(stage, "fomod"), exist_ok=True)
open(os.path.join(stage, "fomod", "ModuleConfig.xml"), "w", encoding="utf-8-sig").write(config)
open(os.path.join(stage, "fomod", "info.xml"), "w", encoding="utf-8-sig").write(info)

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
    shutil.copytree(os.path.join(stage, "core"), dest, dirs_exist_ok=True)
    shutil.copy2(os.path.join(stage, "fixes", "Missives 2026 - Fixes.esp"), dest)
    print("installed edition 1 into", dest)
