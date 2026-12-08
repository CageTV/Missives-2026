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
Worldspace Additions (another author's page, 8 patches) is untouched. IronDusk33's permission to publish modified scripts is unconfirmed:
**do not upload until it is**. Nothing is pushed anywhere; no GitHub repo created.

## 0.1.1 (2026-12-08)
Bug list read in Chrome (86 reports, titles of ~80, a few threads in full). Added: board unblock on load + 30 s watchdog (reports "clicking the board does nothing / disable-enable fixes it").
NOT fixable here (quest data in Missives.esp or other mods): missing/destroyed vampire locations, missing map markers, inaccessible/hostile/hidden-cell targets,
Rorik staying indoors, letter-delivery dialogue conflicts (Voice and Quest expansion), Notice Board and Open Cities conflicts. Test item: board responds on first click after load.
