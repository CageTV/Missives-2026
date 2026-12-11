# Status (2026-12-08, 0.1.0 test build)

Built and checked outside the game: DLL compiles; the 11 scripts compile; CodeHair: 163/163 VMAD properties bound against the real Missives.esp
(the stub keeps all 56 `_M_MCM` properties); the three CH-PAP-005 minors are a CodeHair false positive (after the wait the code tests `Away` and skips
the `Disable` on a timeout).

**NOT tested in game** (needs the wild list, Missives 2.03 + this layer enabled, Settings Loader disabled):
1. The "Missives" section appears in SKSE Menu Framework; Quests / Rewards / About pages draw; sliders change the globals at once
   (check with `GetGlobalValue _M_GlobalQuestChanceLow` in the console, or the board changing).
2. `Data/SKSE/Plugins/Missives.ini` is written on first game start and after a slider change (1 s later); values re-applied after a reload.
3. Log lines in `Missives.log` (found/resolved settings, "Applied N settings", "Setting X a -> b").
4. Quests: take and finish / fail one of each type (courier, gather, kill, retrieve, hunt thief/fugitive/vampire); the journal entry must go away.
   Hunt quests: the target must disappear after the player leaves (up to 60 s), and nothing may stay in the journal.
5. Board refresh with a patch (Worldspace Additions) disabled mid-save: Papyrus log shows "entry N ... is not a quest; skipped" and the rest refreshes.
6. 1.6.1170 / AE build of the DLL (only built through ng-build; same DLL claims SE and AE).

**Open / not done**: the Nexus bugs tab was not readable (browser extension offline), so the fixes come from reading the code, not from the reports.
Worldspace Additions (another author's page, 8 patches) is untouched. IronDusk33's permission: CONFIRMED 2026-12-09 (Missives' author instructions: Copyright (C) 2019 IronDusk33, GNU GPL v3, redistribute and modify allowed). Nothing is pushed anywhere; no GitHub repo created.

## 0.1.1 (2026-12-08)
Bug list read in Chrome (86 reports, titles of ~80, a few threads in full). Added: board unblock on load + 30 s watchdog (reports "clicking the board does nothing / disable-enable fixes it").
NOT fixable here (quest data in Missives.esp or other mods): missing/destroyed vampire locations, missing map markers, inaccessible/hostile/hidden-cell targets,
Rorik staying indoors, letter-delivery dialogue conflicts (Voice and Quest expansion), Notice Board and Open Cities conflicts. Test item: board responds on first click after load.

## 0.2.0 (2026-12-08): Fixes plugin
`Missives 2026 - Fixes.esp` (fixes/yaml, ESL flag, masters Skyrim/Update/Missives): 27 quest overrides (Track Vampire stage 100 CompleteQuest + 105 FailQuest; Track Thief/Fugitive 105 FailQuest)
and Nurelion added to _M_ListPeopleForbidden. Verified by byte read (TES4 flag 0x200, 27 QUST + 1 FLST), re-serialize round-trip, and diff of all 27 quests against the originals (flags only).
Source of the finding: Nexus bug "Vampire Hunt not completing" (Spark22551: the track-down quests lack Quest Completed / Quest Failed). Arvel the Swift was already on the forbidden list:
his "ring for a dead NPC" report has another cause (open). Not done: Hall of the Vigilant turn-in (destroyed by Dawnguard), blank/unmarked locations from other mods, soul gems with YASTM/Rustic Soulgems (gem forms).
TEST: take, finish and fail one hunt of each type; the journal entry must move to completed/failed. Enable the plugin below Missives.esp.

## 0.2.1 (2026-12-08)
First in-game log (new game): DLL loaded, 34 of 34 settings resolved, ini applied, no Missives errors. Stub _M_MCM now declares ModName/Pages so the two "no longer contains that property" warnings go away. Scripts only; DLL and Fixes plugin unchanged.

## 0.2.2 (2026-12-09)
Vampire hunt: the reward is given when the vampire dies (stage 40 now runs stage 100), so the report to a Vigilant of Stendarr is no longer needed. Dawnguard destroys the Hall of the Vigilant and may leave no Vigilant to report to. Scripts only.

## 0.2.3 (2026-12-09)
Scripts: the board refresh reads the quest list size once instead of on every pass; the hunt cleanup waits in 2 s steps (at most 30) instead of 1 s steps (at most 60), halving its latent calls. Same behaviour. The scripts have no polling loops (event driven apart from the 30 s board watchdog that runs only during a refresh).

## 0.3.0 (2026-12-09)
FOMOD with three editions: Fixes plugin (override), Merged Missives.esp (the original with the fixes merged in, same FormIDs, tools/build_esps.py), ESL edition (all 2,083 records renumbered: 2,048 into 0x800-0xFFF and the 35 overflow below 0x800, header 1.71, new game only; esl/remap.json is the record of the renumber). The DLL picks the id column by whether Missives.esp is light. Not tested in game: merged and ESL editions.

## 0.4.1 (2026-12-10)
Board unresponsive in Whiterun (and 4-5 clicks needed in Morthal on an earlier run). Log: the refresh took 74 s (12:22:30 to 12:23:44), 16 s in another run; the board stays locked until it ends and the 30 s watchdog left no trace. Activator script only: lock per quest list with a 0.5 s gap, 25 s cap on starting quests, traces for duration and watchdog. Deployed to E:/MO2_test/mods/Missives 2026 (old pex in build/backup_pex_030). TEST in Whiterun: walk into the trigger, then click the board during and after; the Papyrus log lines "Quests Updated in N s" and "watchdog unblocked" show what happened.

## 0.4.2 (2026-12-10)
0.4.1 Whiterun log: refresh 27 s (cap stopped it at 25 s), watchdog never fired, still 5 clicks to open: the half-second gaps are too short. Activator script now does not lock the board (BlockWhileRefreshing = false). Deployed to the test list. TEST in Whiterun: the board should open on the first click even while "Update Trigger" is running. If it still takes several clicks, the lock was not the cause (look at the board / activation itself). Risk not yet seen: taking a missive while its quest is being reset.

## 0.4.3 (2026-12-10)
0.4.2 tested: board opens on the first click, but notes keep filling in while you stand there (refresh starts at the trigger next to the board). Now DoRefresh() also runs from OnLoad / OnCellAttach of the trigger (3 s after, gated by LastUpdate); the trigger stays as fallback. Unverified: whether the trigger ref fires OnLoad or OnCellAttach (the log lines "board trigger loaded" / "board cell attached" show which). TEST: arrive in Whiterun from a distance; the board should already be full when you get there.
0.4.3 TESTED OK in Whiterun (2026-12-10): board full on arrival, opens on the first click.

## 0.5.1 (2026-12-10)
First ESL run (wild list): the board was empty. Papyrus log: hundreds of "Property ... cannot be bound because (FE097xxx) is not the right type" with ids such as FE0970C8 = original id 0x00F0C8 cut to 12 bits. Cause: MissivesExpansion.esp, Missives - Boards Redone.esp and Bounty Hunter - Missives Patch.esp were active; they have Missives.esp as master and still use the original ids. Not a bug of the light plugin. The ESL edition now warns/NotUsable in the FOMOD; docs name the plugins. TEST: disable those three, new game, check the board.

## 0.5.2 (2026-12-10)
0.5.1 marked the ESL edition NotUsable when the three plugins were active; MO2 then refuses to select it. Now CouldBeUsable (warning only). Light copy of MissivesExpansion.esp (Voice and Quest Expansion, JaySerpa + GiraPomba, Nexus 166094) built by build_compat.py, verified (79 overrides, no missing ids, light, header 1.71); it is in the TEST package only (package.py --with-mex, release/Missives 2026 0.5.2-mextest.zip) and in E:/MO2_test/mods/Missives 2026: authors' permission NOT confirmed, do not publish. TEST: ESL edition, new game, disable Boards Redone + Bounty Hunter Missives patch, Missives 2026 above Voice and Quest Expansion in priority.

## 0.5.3 (2026-12-10)
ESL run 2: board still empty. Papyrus log: 126 "not the right type" errors (ids like FE0970C8): Boards Redone and Bounty Hunter - Missives Patch were still active (plugins.txt). The Fixes/Merged edition is fine. DLL now lists non-light plugins with the light Missives.esp as master (log + menu). NOT tested in game. Retest ESL with those two disabled.

## 0.5.4 (2026-12-10)
ESL run 3 (0.5.3): DLL loads fine (34 of 34, logo loaded, "Quests Updated in 18.7 s", 13 quests started) but the board is empty and plugins.txt still has Boards Redone and Bounty Hunter - Missives Patch active. Byte check: Boards Redone overrides 13 REFRs of Missives.esp (the board placements) and the BHP 30 quests; with the light Missives.esp 13/13 and 26/30 hit a record of another type. 0.5.3's conflict check (TESFile::masterPtrs) found nothing at runtime; 0.5.4 reads the TES4 header instead. NOT tested in game.

## 0.5.5 (2026-12-10)
Light copy of Bounty Hunter - Missives Patch.esp (Missile allows patches) built (build_compat --with-bhp, now always staged), verified: 30 overrides, none missing or wrong type, light. FOMOD option "bhp" (ESL only), the ESL warning no longer lists it. The Headhunter Missives patch is not installed here, so no copy; the installed Headhunter plugins have no Missives master. NOT tested in game.

## 0.5.6 (2026-12-11)
Run of 2026-12-11 (0.5.4): Missives.log said "0 regular plugin(s)" but Boards Redone was active: it is ESL-flagged by its author, so the check (non-light plugins only) skipped it, while it still overrides 13 board REFRs of Missives.esp by the old ids (wrong record type with the light Missives.esp: silent, no Papyrus error). DLL now reports any plugin with the light Missives.esp as master unless its header description starts with the marker `M26-ESL | ` (stamped into every light copy by tools/build_compat.py). Light copy of Boards Redone built (13/13 overrides verified by verify_compat.py), FOMOD option "br" (ESL only, pre-selected when the original is active). `_M_QuestGatherScript` gained the unused properties Alias_Location and Alias_Inn that Voice and Quest Expansion binds (Papyrus warning at every load); old pex in build/backup_pex_055. Light copy of Boards Redone: the author allows patches that need the original; the user confirmed (2026-12-11) that patches are fine even when made with AI, so it ships. NOT tested in game.

## 0.5.7 (2026-12-11)
New-game log (0.5.6, ESL edition): 0 conflicting plugins, 34 of 34 settings, Alias warnings of the Expansion gone. NEW finding: 60 warnings "Property MissileBountyHunter01/02 on script _M_QuestKillScript ... no longer contains that property" on the 30 kill quests: Bounty Hunter - Bounty Perks ships its own _M_QuestKillScript (reward x1.25 with perk 1, x1.5 with perk 2) and our copy, winning in the mod list, dropped it. Fixed by merging Missile's reward block and the two Perk properties into scripts/src/_M_QuestKillScript.psc (tools/patch_scripts.py too); old pex in build/backup_pex_055. NOT tested in game: take a kill quest with the perks and check the pay.
