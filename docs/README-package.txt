Missives 2026 0.6.0
===================

An update layer for Missives (Nexus 17576) by IronDusk33. It adds native settings, fixes the quest scripts and fixes quest data, with a choice
of three plugin editions (see INSTALL), patches for add-ons of Missives and an optional board mesh with fewer shapes. Install it on top of Missives 2.03.

DLL BUILDS: the installer's first page picks the SKSE plugin: New for Skyrim 1.6.1170 and newer (including 1.7.x), Older for Skyrim VR and 1.6.1130 and older.
The older build has not been tested on Skyrim VR.

WHAT IT DOES
------------
1. Settings in the SKSE Menu Framework (pages Quests, Rewards, About, with the Missives logo), instead of the SkyUI MCM.
   Every value of the old MCM is there with its original range, step, default and help text (hover a slider).
   Settings are saved to Data/SKSE/Plugins/Missives.ini and written back into the game on every new game and every load, so the
   separate "Missives - Settings Loader" mod is no longer needed. On the first run it keeps what your save already holds, or imports the
   file the Settings Loader wrote (Data/MCM/Settings/Missives.ini).
   With the ESL edition the menu (every page) and the log name any regular plugin that has the light Missives.esp as a master: those point at the wrong records and leave the boards empty.
2. Log file for problem reports: Documents/My Games/Skyrim Special Edition/SKSE/Missives.log (settings found, applied, changed).
   The fixed scripts also write "Missives: ..." lines to the Papyrus log when they meet something broken.
3. Script fixes (the quest stage fragments of the original could stop half way and leave the quest stuck in the journal):
   - The "clean up" step of every quest type (courier, gathering, food, bounty, retrieve, hunt thief / fugitive / vampire) failed with an error
     when an alias was empty, so Stop() was never reached and the quest stayed in the journal ("Track down" entries stuck).
   - Hunt quests waited with no limit for the target to unload before stopping; the quest now stops first and the target is disabled
     afterwards (at most 60 seconds), only if it still exists.
   - Gathering quests: a player already carrying exactly the required amount was not told to hand them in (> instead of >=).
   - Board refresh: an empty entry in a quest list (a patch removed from a running game) no longer aborts the whole refresh.
   - "Clicking the board does nothing / takes several clicks": the original locked the board while its quest list refreshed (15 to 75 seconds with
     add-on quests) and a save/load during a refresh left it locked for good. The board is no longer locked, a stale lock is cleared on load, and the
     refresh now starts when the board's area loads, while you are still on the way, so the board is already filled when you arrive (a refresh stops
     starting quests after 25 seconds; the rest waits for the next one).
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
  ESL edition: the same, renumbered into the light range. NEW GAME ONLY, and not with any other plugin that has Missives.esp as a master: they point
  at the wrong records and the boards stay EMPTY. Disable them first: Missives - Worldspace Additions and Headhunter's Missives patch, unless the installer offers a light copy (see below). Needs SE/AE 1.6.1130 or newer.
For the merged and ESL editions install this mod above the original Missives in your mod manager so that its Missives.esp wins.
Load order: Missives 2026 must win everything. In the mod list, put it above the original Missives and above every Missives add-on you use (Quest Edits, Missives are in Skyrim and its patch,
  Voice and Quest Expansion, Boards Redone, Bounty Hunter - Bounty Perks), so that its files (and, in the ESL edition, its light copies of the add-ons) win.
  Plugins: Missives.esp first, add-ons below it, a patch below the plugin it patches (the Bounty Hunter patch below Bounty Perks, the Deliveries + Quest Edits
  patch below both). Fixes edition: Missives 2026 - Fixes.esp goes below Missives.esp and below any Missives patch. The "Quest Edits Compat" plugin (Fixes and
  Merged editions) goes after both Quest Edits and the Fixes plugin. The order among the add-ons themselves does not matter.
Then DISABLE "Missives - Settings Loader" (this replaces it; it also ships a _M_MCM script that would clash).
Start the game, open the SKSE Menu Framework, section "Missives".
Missives - Worldspace Additions keeps working as before (not with the ESL edition).
The old MCM entry disappears (the _M_MCM script is a do-nothing stub that only keeps the plugin's binding valid).
Existing saves: settings carry over. Quests that are ALREADY stuck in a journal are not repaired by this; new ones now clean up properly.

ADD-ONS OF MISSIVES (the installer's second page)
-------------------------------------------------
The installer looks at your mod list and pre-selects what applies.
  Quest Edits for Unique Missive Boards (Missile): it edits the same 27 hunt quests as this mod's fixes, so the later plugin of the two would silently
    undo the other. Fixes / Merged edition: "Missives 2026 - Quest Edits Compat.esp" holds those 27 quests with both changes (keep it below Quest Edits).
    ESL edition: a light copy of Quest Edits with the same file name (it overwrites the original) that already includes our changes.
  ESL edition only: light copies (same file names, they overwrite the originals) of "Missives are in Skyrim" (lordmentat; modelled on lordmentat's plugin,
    credit to lordmentat) and of the patch that joins it with Quest Edits.
  ESL edition only: a light copy of Missives - Voice and Quest Expansion (JaySerpa, GiraPomba), same file name (MissivesExpansion.esp), overwrites the original.
  ESL edition only: a light copy of the Missives patch of Bounty Hunter - Bounty Perks (Missile), same file name (Bounty Hunter - Missives Patch.esp).
  ESL edition only: a light copy of Missives - Boards Redone, same file name (Missives - Boards Redone.esp), overwrites the original (its BSA keeps working).
  Not included: Missives - Worldspace Additions (not touched; with the ESL edition anyone who wants it has to make a light version themselves). Headhunter - Bounties Redone, its Missives patch, Bounty Hunter and
    The Notice Board SE are not changed: with the Fixes / Merged edition they work as before; with the ESL edition the plugins that have Missives.esp
    as a master (Headhunter's and Bounty Hunter's Missives patches) need light versions. The Notice Board SE is independent of Missives and needs nothing.

OPTIONAL BOARD MESH (third page)
--------------------------------
"Board with fewer shapes" replaces meshes/Clutter/Missives/MissiveBoard.nif. The original draws 12 shapes plus 6 LOD shapes, nine of them separate paper
notes. Notes with the same texture are merged (9 notes -> 4 shapes): 5 fewer shapes per board on screen. Nothing moves: vertices, normals, triangles, texture
paths and collision are identical (checked with an independent importer). Retextures keep working. Do not combine it with another mod that replaces
MissiveBoard.nif (The Witcher Board HD, Diverse Witcher Boards): the higher priority wins. It is a small gain. Not tested in game yet.

UNINSTALL
---------
Remove the mod. Missives goes back to the SkyUI MCM; your values stay in the save.

CREDITS AND LICENCE
-------------------
Missives is by IronDusk33. The patched scripts and the optional board mesh are modified copies of the originals; all quests, records and assets are theirs.
Quest Edits for Unique Missive Boards, its patch and the Bounty Hunter Missives patch: Missile. Missives are in Skyrim: lordmentat. Voice and Quest Expansion: JaySerpa and GiraPomba. Light copies of those plugins are renumbered with the original data unchanged.
The DLL is released under the GNU General Public License v3 or later (see LICENSE.txt and NOTICE.txt). Source: see NOTICE.txt.
ESL edition patches (light copies, same file names, installer pre-selects them): Quest Edits, Missives are in Skyrim + its Quest Edits patch, Voice and Quest Expansion, Boards Redone, Bounty Hunter - Missives Patch.
ESL edition plugin order: Missives.esp, MissivesExpansion, Deliveries, Quest Edits, Deliveries + Quest Edits patch, Bounty Perks, Bounty Hunter patch, Boards Redone.
Not available for the ESL edition: Worldspace Additions, Headhunter's Missives patch (disable them).
