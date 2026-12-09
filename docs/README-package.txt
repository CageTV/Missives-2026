Missives 2026 0.3.0
===================

An update layer for Missives (Nexus 17576) by IronDusk33. It adds native settings, fixes the quest scripts and fixes quest data, with a choice
of three plugin editions (see INSTALL). Install it on top of Missives 2.03.

WHAT IT DOES
------------
1. Settings in the SKSE Menu Framework (pages Quests, Rewards, About), instead of the SkyUI MCM.
   Every value of the old MCM is there with its original range, step, default and help text (hover a slider).
   Settings are saved to Data/SKSE/Plugins/Missives.ini and written back into the game on every new game and every load, so the
   separate "Missives - Settings Loader" mod is no longer needed. On the first run it keeps what your save already holds, or imports the
   file the Settings Loader wrote (Data/MCM/Settings/Missives.ini).
2. Log file for problem reports: Documents/My Games/Skyrim Special Edition/SKSE/Missives.log (settings found, applied, changed).
   The fixed scripts also write "Missives: ..." lines to the Papyrus log when they meet something broken.
3. Script fixes (the quest stage fragments of the original could stop half way and leave the quest stuck in the journal):
   - The "clean up" step of every quest type (courier, gathering, food, bounty, retrieve, hunt thief / fugitive / vampire) failed with an error
     when an alias was empty, so Stop() was never reached and the quest stayed in the journal ("Track down" entries stuck).
   - Hunt quests waited with no limit for the target to unload before stopping; the quest now stops first and the target is disabled
     afterwards (at most 60 seconds), only if it still exists.
   - Gathering quests: a player already carrying exactly the required amount was not told to hand them in (> instead of >=).
   - Board refresh: an empty entry in a quest list (a patch removed from a running game) no longer aborts the whole refresh.
   - The board stayed blocked after a save/load during a refresh ("clicking the board does nothing", fixed only by disable/enable): the block is now
     cleared when the board area loads and by a 30 second watchdog.
   - Missives 2026 - Fixes.esp (ESL-flagged, overrides only, needs Missives.esp): the hunt quests (vampire, thief, fugitive) never had
     the Quest Completed / Quest Failed flag on their final stages, so finished or failed hunts stayed in the journal (the vampire hunt
     on both stages). All 27 now set them, like every other quest type already did. Nurelion (White Phial) can no longer be picked
     as a delivery target (he is incapacitated once that quest is done).
   - The vampire hunt pays out when the vampire dies: Dawnguard destroys the Hall of the Vigilant and may leave no Vigilant to report to.
   - Many unguarded calls on possibly empty aliases / properties were guarded.

INSTALL
-------
Requires Missives 2.03, SKSE, Address Library and SKSE Menu Framework. Built for Skyrim 1.6.1170 and 1.7.x (SE/AE, one DLL).
Install with a mod manager (the installer asks which edition you want):
  Fixes plugin (recommended): keeps the original Missives.esp and adds "Missives 2026 - Fixes.esp" below it (and below any Missives patch).
  Merged Missives.esp: the original with the fixes merged in. Same FormIDs, same file name, so saves and every patch keep working; one plugin less.
  ESL edition: the same, renumbered into the light range. NEW GAME ONLY, and not with Missives - Worldspace Additions or any other plugin that
  has Missives.esp as a master (they would point at the wrong records and need their own light versions). Needs SE/AE 1.6.1130 or newer.
For the merged and ESL editions install this mod above the original Missives in your mod manager so that its Missives.esp wins.
Then DISABLE "Missives - Settings Loader" (this replaces it; it also ships a _M_MCM script that would clash).
Start the game, open the SKSE Menu Framework, section "Missives".
Missives - Worldspace Additions keeps working as before (not with the ESL edition).
The old MCM entry disappears (the _M_MCM script is a do-nothing stub that only keeps the plugin's binding valid).
Existing saves: settings carry over. Quests that are ALREADY stuck in a journal are not repaired by this; new ones now clean up properly.

UNINSTALL
---------
Remove the mod. Missives goes back to the SkyUI MCM; your values stay in the save.

CREDITS AND LICENCE
-------------------
Missives is by IronDusk33. The patched scripts are modified copies of the originals; all quests, records and assets are theirs.
The DLL is released under the GNU General Public License v3 or later (see LICENSE.txt and NOTICE.txt). Source: see NOTICE.txt.
