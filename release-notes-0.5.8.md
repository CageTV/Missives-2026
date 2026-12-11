Missives 2026 0.5.8. Install over 0.5.7.

- The installer failed in Vortex with "Invalid XML: Sch_InvalidElementContentExpecting". Vortex checks the FOMOD against the schema, and in the edition choices (Fixes, Merged, ESL) and the board mesh option the condition flags stood before the description. They now stand after it. Nothing else changed: same files, same plugins, same script and DLL as 0.5.7.
