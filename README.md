# Missives 2026

An update layer for [Missives](https://www.nexusmods.com/skyrimspecialedition/mods/17576) by IronDusk33 (2.03, 2019).

- **Native settings**: `Missives2026.dll` (CommonLibSSE-NG, SKSE Menu Framework) replaces the SkyUI MCM and the *Missives - Settings Loader* mod.
  The 34 settings of the old MCM keep their labels, ranges, defaults and help text; values are kept in `Data/SKSE/Plugins/Missives.ini` and written
  back into Missives.esp's globals on every new game and load.
- **Add-on compatibility** (installer): auto-detected patches for *Quest Edits for Unique Missive Boards* (it edits the same 27 quests as the fixes) and, for the light edition, *Missives are in Skyrim* (`tools/build_compat.py`, `tools/verify_compat.py`).
- **Optional board mesh** with fewer shapes (`tools/make_board_mesh.py`, checked by `tools/compare_board_mesh.py`).
- **Log**: `Missives.log` in the SKSE log folder, for problem reports.
- **Script fixes** (no record changes): quest clean-up no longer aborts on an empty alias (quests stuck in the journal), hunt quests no longer wait
  forever, gathering quests count `>=`, the board refresh skips empty list entries, many unguarded calls guarded.

Layout: `plugin/` DLL source (`ng.cmake` is included by the shared ng-build tree) · `scripts/src` patched sources, `scripts/compiled` the pex ·
`reference/original-2.03-scripts` the untouched originals · `tools/gen_table.py` (settings table from the original MCM script) ·
`tools/patch_scripts.py` (the script fixes, as asserted replacements) · `tools/package.py` (release layout + zip) · `docs/`.

Build: register `plugin/ng.cmake` in `E:/WorkSpace/ng-build/CMakeLists.txt`, then `build.cmd Missives2026`; scripts with the Papyrus compiler.

Licence: GPL-3.0-or-later (see `LICENSE.txt`, `docs/NOTICE.txt`). Missives itself is IronDusk33's; only modified copies of its scripts are included.
