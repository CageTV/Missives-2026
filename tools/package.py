"""Stages the FOMOD package: python tools/package.py <version> [--install <mod folder>]

  core/    Scripts/*.pex, Scripts/Source/*.psc                                         (always installed)
  new/     SKSE/Plugins/Missives2026.dll    Skyrim 1.6.1170 and newer (including 1.7.x)
  older/   SKSE/Plugins/Missives2026.dll    Skyrim VR and 1.6.1130 and older
  fixes/   Missives 2026 - Fixes.esp                                                   (edition 1: override of the original Missives.esp)
  merged/  Missives.esp = the original with the fixes merged in, same FormIDs          (edition 2: replaces the original plugin)
  esl/     Missives.esp = the same, renumbered into the light range                     (edition 3: new game only)
  compat/  ids/ (Quest Edits compat plugin) and esl/ (light copies of the add-on patches)   (tools/build_compat.py, build/compat/)
  mesh/    MissiveBoard.nif with fewer shapes                                                 (tools/make_board_mesh.py, build/mesh/)
  fomod/   info.xml, ModuleConfig.xml

The two Missives.esp files come from tools/build_esps.py (build/esps/). --install copies the plain layout of edition 1 (the FOMOD itself is
for the mod manager). Writes release/Missives 2026 <version>/ and a zip next to it."""
import os, shutil, sys, zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLL_NEW = os.path.join(HERE, "dll", "new", "SKSE", "Plugins", "Missives2026.dll")      # Skyrim 1.6.1170 and newer (alandtse CommonLibSSE-NG)
DLL_OLD = os.path.join(HERE, "dll", "older", "SKSE", "Plugins", "Missives2026.dll")    # Skyrim VR and 1.6.1130 and older (CharmedBaryon CommonLibSSE-NG)
ESPS = os.path.join(HERE, "build", "esps")
ver = sys.argv[1]
NAME = "Missives 2026"
stage = os.path.join(HERE, "release", NAME + " " + ver)
if os.path.exists(stage):
    shutil.rmtree(stage)


def put(src, dst):
    os.makedirs(os.path.dirname(os.path.join(stage, dst)), exist_ok=True)
    shutil.copy2(src, os.path.join(stage, dst))


put(DLL_NEW, "new/SKSE/Plugins/Missives2026.dll")
put(DLL_OLD, "older/SKSE/Plugins/Missives2026.dll")
put("E:/WorkSpace/Missives-2026/assets/logo.png", "core/Interface/Missives2026/logo.png")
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
CP = os.path.join(HERE, "build", "compat")
QE_N = "Missives - Quest Edits for Unique Missive Boards.esp"
DELIV_N = "Missives - Deliveries in Skyrim.esp"
DQE_N = "Missives - Deliveries in Skyrim - Quest Edits for Unique Missive Boards.esp"
COMPAT_N = "Missives 2026 - Quest Edits Compat.esp"
put(os.path.join(CP, "ids", COMPAT_N), "compat/ids/" + COMPAT_N)
MEX_N = "MissivesExpansion.esp"
BHP_N = "Bounty Hunter - Missives Patch.esp"
BR_N = "Missives - Boards Redone.esp"  # light copy of Boards Redone (author allows patches that need the original; user confirmed 2026-12-11 that AI-made patches are fine)
WITH_MEX = True  # light copy of Voice and Quest Expansion (JaySerpa, GiraPomba allow patches, confirmed 2026-12-10)
for n in (QE_N, DELIV_N, DQE_N, BHP_N, BR_N) + ((MEX_N,) if WITH_MEX else ()):
    put(os.path.join(CP, "esl", n), "compat/esl/" + n)
put(os.path.join(HERE, "build", "mesh", "MissiveBoard.nif"), "mesh/MissiveBoard.nif")
put(os.path.join(HERE, "docs", "README-package.txt"), "README.txt")
put(os.path.join(HERE, "docs", "NOTICE.txt"), "NOTICE.txt")
put(os.path.join(HERE, "LICENSE.txt"), "LICENSE.txt")

FIXES_DESC = ("Keeps your original Missives.esp and adds Missives 2026 - Fixes.esp below it (a light plugin: no load order slot). Works with your existing "
              "saves, with Missives - Worldspace Additions and with every patch made for Missives. Recommended.")
MERGED_DESC = ("The original Missives.esp with the fixes merged into it: one plugin instead of two, the same FormIDs and the same file name, so your existing saves, "
               "Missives - Worldspace Additions and every patch still work. Install this mod above the original Missives in your mod manager so that this Missives.esp wins.")
ESL_WARNING = ("WARNING: for a NEW GAME only, and only if you use no patch for Missives. This Missives.esp is light (ESL): it takes no load order slot. "
               "Every record is renumbered, so an existing save that has Missives in it will break, and any other plugin that lists Missives.esp as a master "
               "will point at the WRONG records and leave the boards empty (they need their own light versions, which are not provided for Missives - Worldspace Additions): "
               "Missives - Voice and Quest Expansion (MissivesExpansion.esp), Headhunter's Missives patch. Light copies of Quest Edits, Missives are in Skyrim, Voice and Quest Expansion, Boards Redone and the Bounty Hunter patch are offered on the next page: "
               "install the copy for every add-on you use and disable the others (the menu of this mod names any plugin that still uses the old ids). Needs Skyrim SE/AE 1.6.1130 or newer "
               "(not Skyrim VR). Install this mod above the original Missives in your mod manager so that this Missives.esp wins.")


BR_DESC = ("Missives - Boards Redone (Nexus): the redone boards of the nine holds. ESL edition only: a light copy of 'Missives - Boards Redone.esp' under the same file name, "
           "pointing at the renumbered Missives.esp (it overwrites the original; the original's BSA keeps working). Without it the boards of the ESL edition stay empty. Pre-selected when the original is active.")

BHP_DESC = ("The Missives patch of Bounty Hunter - Bounty Perks (Missile, Nexus 109031): the Missives kill quests pay bounty perks. ESL edition only: a light copy of 'Bounty Hunter - Missives Patch.esp' "
            "under the same file name, pointing at the renumbered Missives.esp (it overwrites the original). With the Fixes / Merged edition the original keeps working. Needs Bounty Hunter - Bounty Perks (this plugin is its master) and is only offered when the original patch is active in your mod list.")

MEX_DESC = ("Missives - Voice and Quest Expansion (JaySerpa and GiraPomba, Nexus 166094): 20 new missive types and more voice lines. ESL edition only: a light copy of MissivesExpansion.esp "
            "under the same file name, pointing at the renumbered Missives.esp (it overwrites the original). With the Fixes / Merged edition the original keeps working. Pre-selected when the original is active.")

QE_DESC = ("Missives - Quest Edits for Unique Missive Boards (Missile, Nexus 112095) edits the board condition of every Missives quest so that replaced "
           "boards (Boards Redone, Witcher boards, Unique Missive Boards) keep working. It edits the same 27 hunt quests as this mod's fixes, so whichever "
           "plugin loads last would silently undo the other. Fixes / Merged edition: installs 'Missives 2026 - Quest Edits Compat.esp', the 27 quests with "
           "both changes (it loads after both: do not move it above Quest Edits). ESL edition: installs a light copy of Quest Edits under the same file name "
           "(it overwrites the original; our 27 quests are already forwarded in it). Pre-selected when the original is active in your mod list.")
DELIV_DESC = ("Missives are in Skyrim (lordmentat, Nexus 82753): keeps letter, potion and weapon deliveries in the main holds. ESL edition only: a light copy "
              "of the plugin under the same file name, renumbered for the light Missives.esp (it overwrites the original). With the Fixes / Merged edition "
              "the original plugin keeps working untouched. Used with permission; modelled on lordmentat's plugin (credit to lordmentat). Pre-selected when the original is active.")
DQE_DESC = ("The patch that lets 'Missives are in Skyrim' and 'Quest Edits' work together (Missile, part of Nexus 112095). ESL edition only; needs both plugins "
            "above. A light copy under the same file name. Pre-selected when the original is active.")
MESH_DESC = ("The original board mesh of Missives draws 12 shapes plus 6 LOD shapes; nine of them are separate paper notes. This optional replacement "
             "merges the notes that share a texture (9 notes -> 4 shapes), so a board draws 5 fewer shapes. Nothing moves: every vertex, normal, triangle, texture "
             "path and the collision are identical (checked with an independent importer). Retextures such as Missives - Notes Retexture keep working. "
             "Do not install it together with another mod that replaces MissiveBoard.nif (The Witcher Board HD, Diverse Witcher Boards): the one with the higher "
             "priority wins. Boards Redone does not replace this file, so it works together. The gain is small (a handful of draw calls while a board is on screen).")


def plugin_xml(name, desc, flag, file, esl_only=False, needs_original=False):
    notusable = ""
    if esl_only:
        notusable = ("<pattern><dependencies><flagDependency flag=\"edition\" value=\"fixes\"/></dependencies><type name=\"NotUsable\"/></pattern>"
                     "<pattern><dependencies><flagDependency flag=\"edition\" value=\"merged\"/></dependencies><type name=\"NotUsable\"/></pattern>")
    return f"""            <plugin name="{escape(name)}">
              <description>{escape(desc)}</description>
              <conditionFlags><flag name="{flag}">On</flag></conditionFlags>
              <typeDescriptor><dependencyType><defaultType name="{"NotUsable" if needs_original else "Optional"}"/><patterns>{notusable}<pattern><dependencies operator="And"><fileDependency file="{escape(file)}" state="Active"/></dependencies><type name="Recommended"/></pattern></patterns></dependencyType></typeDescriptor>
            </plugin>
"""


compat_step = f"""    <installStep name="Compatibility patches">
      <optionalFileGroups order="Explicit">
        <group name="Patches for add-ons of Missives (pre-selected when the original is in your mod list)" type="SelectAny">
          <plugins order="Explicit">
{plugin_xml("Quest Edits for Unique Missive Boards (Missile)", QE_DESC, "qe", QE_N)}{plugin_xml("Missives are in Skyrim (lordmentat), ESL edition only", DELIV_DESC, "deliv", DELIV_N, True)}{plugin_xml("Deliveries + Quest Edits patch, ESL edition only", DQE_DESC, "dqe", DQE_N, True)}{plugin_xml("Voice and Quest Expansion (JaySerpa, GiraPomba), ESL edition only", MEX_DESC, "mex", MEX_N, True) if WITH_MEX else ""}{plugin_xml("Boards Redone, ESL edition only", BR_DESC, "br", BR_N, True)}{plugin_xml("Bounty Hunter - Bounty Perks Missives patch (Missile), ESL edition only", BHP_DESC, "bhp", BHP_N, True, True)}          </plugins>
        </group>
      </optionalFileGroups>
    </installStep>
    <installStep name="Board mesh (optional)">
      <optionalFileGroups order="Explicit">
        <group name="Board mesh" type="SelectExactlyOne">
          <plugins order="Explicit">
            <plugin name="Original board mesh (default)">
              <description>Keep the board mesh of Missives (or whichever board replacer you use).</description>
              <conditionFlags><flag name="board">original</flag></conditionFlags>
              <typeDescriptor><type name="Recommended"/></typeDescriptor>
            </plugin>
            <plugin name="Board with fewer shapes (optional)">
              <description>{escape(MESH_DESC)}</description>
              <conditionFlags><flag name="board">merged</flag></conditionFlags>
              <typeDescriptor><type name="Optional"/></typeDescriptor>
            </plugin>
          </plugins>
        </group>
      </optionalFileGroups>
    </installStep>
"""


def pattern(deps, files):
    fl = "".join(f'<file source="{s}" destination="{d}"/>' for s, d in files)
    return f"<pattern><dependencies operator=\"And\">{deps}</dependencies><files>{fl}</files></pattern>"


fm = '<dependencies operator="Or"><flagDependency flag="edition" value="fixes"/><flagDependency flag="edition" value="merged"/></dependencies>'
esl = '<flagDependency flag="edition" value="esl"/>'
cond = ("  <conditionalFileInstalls><patterns>"
        + pattern(fm + '<flagDependency flag="qe" value="On"/>', [("compat\\ids\\" + COMPAT_N, COMPAT_N)])
        + pattern(esl + '<flagDependency flag="qe" value="On"/>', [("compat\\esl\\" + QE_N, QE_N)])
        + pattern(esl + '<flagDependency flag="deliv" value="On"/>', [("compat\\esl\\" + DELIV_N, DELIV_N)])
        + pattern(esl + '<flagDependency flag="qe" value="On"/><flagDependency flag="deliv" value="On"/><flagDependency flag="dqe" value="On"/>', [("compat\\esl\\" + DQE_N, DQE_N)])
        + pattern(esl + '<flagDependency flag="bhp" value="On"/>', [("compat\\esl\\" + BHP_N, BHP_N)])
        + pattern(esl + '<flagDependency flag="br" value="On"/>', [("compat\\esl\\" + BR_N, BR_N)])
        + (pattern(esl + '<flagDependency flag="mex" value="On"/>', [("compat\\esl\\" + MEX_N, MEX_N)]) if WITH_MEX else "")
        + pattern('<flagDependency flag="board" value="merged"/>', [("mesh\\MissiveBoard.nif", "meshes\\Clutter\\Missives\\MissiveBoard.nif")])
        + "</patterns></conditionalFileInstalls>\n")

config = f"""<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://qconsulting.ca/fo3/ModConfig5.0.xsd">
  <moduleName>{NAME}</moduleName>
  <requiredInstallFiles>
    <folder source="core" destination=""/>
    <file source="README.txt" destination="{NAME} README.txt"/>
    <file source="LICENSE.txt" destination="{NAME} LICENSE.txt"/>
    <file source="NOTICE.txt" destination="{NAME} NOTICE.txt"/>
  </requiredInstallFiles>
  <installSteps order="Explicit">
    <installStep name="Game version">
      <optionalFileGroups order="Explicit">
        <group name="Missives2026.dll" type="SelectExactlyOne">
          <plugins order="Explicit">
            <plugin name="New (Skyrim 1.6.1170 and newer)">
              <description>The new build. Works on Skyrim SE/AE 1.6.1170 and on every later version, including 1.7.x. Pre-selected when the installer sees 1.6.1170 or newer.</description>
              <files><folder source="new" destination=""/></files>
              <typeDescriptor><dependencyType><defaultType name="Optional"/><patterns><pattern><dependencies><gameDependency version="1.6.1170.0"/></dependencies><type name="Recommended"/></pattern></patterns></dependencyType></typeDescriptor>
            </plugin>
            <plugin name="Older (Skyrim VR and 1.6.1130 and older)">
              <description>The older build, for Skyrim VR and SE/AE 1.6.1130 and older. It has not been tested on Skyrim VR; the settings page needs the SKSE Menu Framework, which may not work there. On 1.6.1170 either build works.</description>
              <files><folder source="older" destination=""/></files>
              <typeDescriptor><dependencyType><defaultType name="Optional"/><patterns><pattern><dependencies><gameDependency version="1.6.1170.0"/></dependencies><type name="Optional"/></pattern></patterns></dependencyType></typeDescriptor>
            </plugin>
          </plugins>
        </group>
      </optionalFileGroups>
    </installStep>
    <installStep name="Missives.esp edition">
      <optionalFileGroups order="Explicit">
        <group name="Which Missives plugin" type="SelectExactlyOne">
          <plugins order="Explicit">
            <plugin name="Fixes plugin (recommended)">
              <description>{escape(FIXES_DESC)}</description>
              <conditionFlags><flag name="edition">fixes</flag></conditionFlags>
              <files><file source="fixes\\Missives 2026 - Fixes.esp" destination="Missives 2026 - Fixes.esp"/></files>
              <typeDescriptor><type name="Recommended"/></typeDescriptor>
            </plugin>
            <plugin name="Merged Missives.esp">
              <description>{escape(MERGED_DESC)}</description>
              <conditionFlags><flag name="edition">merged</flag></conditionFlags>
              <files><file source="merged\\Missives.esp" destination="Missives.esp"/></files>
              <typeDescriptor><type name="Optional"/></typeDescriptor>
            </plugin>
            <plugin name="ESL edition (WARNING: read the description)">
              <description>{escape(ESL_WARNING)}</description>
              <conditionFlags><flag name="edition">esl</flag></conditionFlags>
              <files><file source="esl\\Missives.esp" destination="Missives.esp"/></files>
              <typeDescriptor><type name="Optional"/></typeDescriptor>
            </plugin>
          </plugins>
        </group>
      </optionalFileGroups>
    </installStep>
{compat_step}  </installSteps>
{cond}</config>
"""
info = f"""<fomod>
  <Name>{NAME}</Name>
  <Version>{ver}</Version>
  <Description>An update layer for Missives (IronDusk33, Nexus 17576): native SKSE Menu Framework settings, quest fixes, and a choice of a fixes plugin, a merged Missives.esp or a light version, auto-detected patches for add-ons, and an optional board mesh with fewer shapes.</Description>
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
