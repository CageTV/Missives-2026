Missives 2026 0.2.1. An update layer for Missives 2.03 by IronDusk33 (Nexus 17576). Needs the original Missives, SKSE, SKSE Menu Framework 3 and Skyrim 1.6.1130 or newer (1.6.1170 not yet tested in game). Replaces Missives - Settings Loader.

- Settings: native SKSE Menu Framework pages (Quests, Rewards, About) replace the SkyUI MCM; values are kept in Data/SKSE/Plugins/Missives.ini and log lines go to Missives.log.
- Fixes plugin (Missives 2026 - Fixes.esp, load it below Missives.esp): hunt quests (vampire, thief, fugitive) now have their Completed/Failed flags, so they leave the journal; Nurelion can no longer be chosen as a delivery target.
- Script fixes: quest clean-up no longer stops on an empty alias, hunt quests no longer wait forever, gathering quests count correctly, the board is unblocked on load with a watchdog, many unguarded calls are guarded.
