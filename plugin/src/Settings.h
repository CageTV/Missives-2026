#pragma once
// Missives' tunables are GlobalVariables in Missives.esp (the quest scripts read them). The old SkyUI MCM wrote them and lost them on every new
// game; this keeps them in Data/SKSE/Plugins/Missives.ini and writes them back into the globals whenever a game starts or loads.
namespace Settings
{
	constexpr const char* kPlugin = "Missives.esp";

	void Init();           // kDataLoaded: find the globals in Missives.esp
	void OnGameStart();    // kPostLoadGame / kNewGame: apply the ini (first run: import the Settings Loader file, or keep what the save holds)

	std::size_t Count();
	float       Get(std::size_t a_row);       // the global's current value
	bool        Found(std::size_t a_row);     // the global exists in the loaded Missives.esp
	void        Set(std::size_t a_row, float a_value);  // writes the global at once and schedules the ini write
	void        ResetToDefaults();
	void        Save();
	void        Flush();                       // called every frame: writes the ini a moment after the last change

	// For the About page.
	bool        PluginLoaded();
	std::size_t FoundCount();
	std::string Status();                      // one line: what happened at the last game start
	std::string IniPath();
	const std::vector<std::string>& Conflicts();  // regular plugins that have the LIGHT Missives.esp as a master (they point at the wrong records)
}
