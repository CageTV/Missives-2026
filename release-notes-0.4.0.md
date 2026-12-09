Missives 2026 0.4.0. Install over 0.3.0 (a mod manager installer: it has two new pages). Needs the original Missives (IronDusk33, Nexus 17576), SKSE and SKSE Menu Framework 3.

New in 0.4.0:
- Fixes the clash between this mod's quest fixes and **Missives - Quest Edits for Unique Missive Boards** (Missile): both edit the same 27 hunt quests, and the later plugin silently undid the other. The installer detects Quest Edits and adds a compatibility plugin (Fixes / Merged edition) or a light copy that already includes our changes (ESL edition).
- ESL edition: the installer detects "Missives are in Skyrim" (lordmentat) and its Quest Edits patch and installs light copies with the same file names, so they keep working with the renumbered Missives.esp.
- Optional board mesh with fewer shapes (9 notes -> 4 shapes: 5 fewer draw calls per visible board; same look, same collision).
- Not changed: Missives - Worldspace Additions, Boards Redone, Headhunter, Bounty Hunter, The Notice Board SE. The ESL edition cannot be used with plugins that need Missives.esp as a master unless they have a light version.
- Not tested in game yet: the compatibility plugins, the light copies, the mesh.
