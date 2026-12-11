#include "PCH.h"
#include "Settings.h"

#include <fstream>
#include "Table.h"

namespace Settings
{
	namespace
	{
		using clock = std::chrono::steady_clock;

		RE::TESGlobal*               g_globals[kRowCount]{};
		bool                         g_pluginLoaded = false;
		std::string                  g_status = "not started";
		std::atomic<bool>            g_dirty{ false };
		clock::time_point            g_changedAt{};

		constexpr const char* kIni = "Data/SKSE/Plugins/Missives.ini";
		constexpr const char* kLoaderIni = "Data/MCM/Settings/Missives.ini";  // what the Missives - Settings Loader mod (MCM Helper) saved

		std::string Trim(std::string s)
		{
			const auto b = s.find_first_not_of(" \t\r\n");
			if (b == std::string::npos) {
				return {};
			}
			const auto e = s.find_last_not_of(" \t\r\n");
			return s.substr(b, e - b + 1);
		}

		// "section\x01key" -> value
		using Map = std::unordered_map<std::string, std::string>;

		bool ReadIni(const char* a_path, Map& a_out)
		{
			std::ifstream in(a_path);
			if (!in) {
				return false;
			}
			std::string section, line;
			while (std::getline(in, line)) {
				line = Trim(line);
				if (line.empty() || line[0] == ';' || line[0] == '#') {
					continue;
				}
				if (line[0] == '[') {
					const auto e = line.find(']');
					section = e == std::string::npos ? std::string() : line.substr(1, e - 1);
					continue;
				}
				const auto eq = line.find('=');
				if (eq == std::string::npos) {
					continue;
				}
				a_out[section + '\x01' + Trim(line.substr(0, eq))] = Trim(line.substr(eq + 1));
			}
			return true;
		}

		float Clamp(const Row& a_r, float a_v)
		{
			if (a_r.step > 0.0f) {
				a_v = std::round(a_v / a_r.step) * a_r.step;
			}
			return std::clamp(a_v, a_r.lo, a_r.hi);
		}

		// a_localId is the FormID in the regular Missives.esp, a_lightId the one in the light (ESL) version: the file decides
		RE::TESForm* FromFile(std::string_view a_file, RE::FormID a_localId, RE::FormID a_lightId)
		{
			auto* dh = RE::TESDataHandler::GetSingleton();
			auto* file = dh ? dh->LookupModByName(a_file) : nullptr;
			if (!file) {
				return nullptr;
			}
			RE::FormID full = 0;
			if (file->IsLight()) {
				full = 0xFE000000u | (static_cast<RE::FormID>(file->GetSmallFileCompileIndex()) << 12) | (a_lightId & 0xFFFu);
			} else {
				full = (static_cast<RE::FormID>(file->GetCompileIndex()) << 24) | (a_localId & 0x00FFFFFFu);
			}
			return RE::TESForm::LookupByID(full);
		}

		float Value(std::size_t i)
		{
			return g_globals[i] ? g_globals[i]->value : kRows[i].def;
		}
	}

	std::string IniPath()
	{
		return kIni;
	}

	std::size_t Count()
	{
		return kRowCount;
	}

	bool Found(std::size_t a_row)
	{
		return a_row < kRowCount && g_globals[a_row] != nullptr;
	}

	bool PluginLoaded()
	{
		return g_pluginLoaded;
	}

	std::size_t FoundCount()
	{
		std::size_t n = 0;
		for (auto* g : g_globals) {
			n += g != nullptr;
		}
		return n;
	}

	std::string Status()
	{
		return g_status;
	}

	float Get(std::size_t a_row)
	{
		return a_row < kRowCount ? Value(a_row) : 0.0f;
	}

	void Set(std::size_t a_row, float a_value)
	{
		if (a_row >= kRowCount) {
			return;
		}
		const auto& r = kRows[a_row];
		a_value = Clamp(r, a_value);
		if (g_globals[a_row]) {
			if (g_globals[a_row]->value != a_value) {
				SKSE::log::info("Setting {} ({}) {} -> {}", r.iniKey, r.edid, g_globals[a_row]->value, a_value);
				g_globals[a_row]->value = a_value;
			}
		}
		g_dirty = true;
		g_changedAt = clock::now();
	}

	void ResetToDefaults()
	{
		for (std::size_t i = 0; i < kRowCount; ++i) {
			if (g_globals[i]) {
				g_globals[i]->value = kRows[i].def;
			}
		}
		SKSE::log::info("All settings reset to the defaults");
		Save();
	}

	void Save()
	{
		g_dirty = false;
		std::error_code ec;
		std::filesystem::create_directories(std::filesystem::path(kIni).parent_path(), ec);
		std::ofstream out(kIni, std::ios::trunc);
		if (!out) {
			SKSE::log::error("Could not write {}", kIni);
			return;
		}
		out << "; Missives 2026 settings. The same values are on the Missives pages of the SKSE Menu Framework; changes there are written here.\n";
		out << "; The values are written back into Missives.esp's global variables every time a game starts or loads.\n";
		const char* last = nullptr;
		for (std::size_t i = 0; i < kRowCount; ++i) {
			const auto& r = kRows[i];
			if (!last || std::string_view(last) != r.loaderSection) {
				out << "\n[" << r.loaderSection << "]\n";
				last = r.loaderSection;
			}
			out << std::format("{}={}\n", r.iniKey, Value(i));
		}
		SKSE::log::info("Settings saved to {}", kIni);
	}

	void Flush()
	{
		if (g_dirty && clock::now() - g_changedAt > 1s) {
			Save();
		}
	}

	namespace
	{
		std::vector<std::string> g_conflicts;

		// Reads the master list straight from the plugin's TES4 header (the in-memory layout of TESFile differs between runtimes).
		// a_stamped: the header description carries the marker of our own light copies (tools/build_compat.py), which use the renumbered ids
		bool ListsMaster(std::string_view a_plugin, std::string_view a_master, bool& a_stamped)
		{
			a_stamped = false;
			bool found = false;
			std::ifstream in(std::filesystem::path("Data") / std::string(a_plugin), std::ios::binary);
			if (!in) {
				return false;
			}
			char hdr[24];
			if (!in.read(hdr, 24) || std::memcmp(hdr, "TES4", 4) != 0) {
				return false;
			}
			std::uint32_t size = 0;
			std::memcpy(&size, hdr + 4, 4);
			if (size == 0 || size > (1u << 20)) {
				return false;
			}
			std::string data(size, '\0');
			if (!in.read(data.data(), size)) {
				return false;
			}
			for (std::size_t i = 0; i + 6 <= data.size();) {
				std::uint16_t len = 0;
				std::memcpy(&len, data.data() + i + 4, 2);
				if (data.compare(i, 4, "SNAM") == 0 && i + 6 + len <= data.size() && std::string_view(data.data() + i + 6, len).find("M26-ESL") != std::string_view::npos) {
					a_stamped = true;
				}
				if (data.compare(i, 4, "MAST") == 0 && i + 6 + len <= data.size()) {
					std::string_view name(data.data() + i + 6, len);
					while (!name.empty() && name.back() == '\0') {
						name.remove_suffix(1);
					}
					if (name.size() == a_master.size() &&
						std::equal(name.begin(), name.end(), a_master.begin(), [](char a, char b) { return std::tolower(static_cast<unsigned char>(a)) == std::tolower(static_cast<unsigned char>(b)); })) {
						found = true;
					}
				}
				i += 6 + len;
			}
			return found;
		}
	}

	const std::vector<std::string>& Conflicts()
	{
		return g_conflicts;
	}

	void Init()
	{
		auto* dh = RE::TESDataHandler::GetSingleton();
		g_pluginLoaded = dh && dh->LookupModByName(kPlugin) != nullptr;
		if (!g_pluginLoaded) {
			SKSE::log::warn("{} is not loaded: nothing to configure. (A Papyrus 'File \"Missives.esp\" does not exist' line in your log comes from another mod asking for it.)", kPlugin);
			g_status = "Missives.esp is not loaded";
			return;
		}
		std::size_t missing = 0;
		for (std::size_t i = 0; i < kRowCount; ++i) {
			auto* f = FromFile(kPlugin, kRows[i].localId, kRows[i].lightId);
			g_globals[i] = f ? f->As<RE::TESGlobal>() : nullptr;
			if (!g_globals[i]) {
				++missing;
				SKSE::log::warn("Global {} ({:06X}) not found in {}: that setting is skipped", kRows[i].edid, kRows[i].localId, kPlugin);
			}
		}
		// The light (ESL) Missives.esp has every record renumbered. A regular plugin that lists Missives.esp as a master still uses the ORIGINAL ids, which the
		// light Missives.esp does not have: it points at the wrong records and leaves the boards empty. Name those plugins here, in the log and on the About page.
		auto* mf = dh->LookupModByName(kPlugin);
		if (mf && mf->IsLight()) {
			for (auto* f : dh->files) {
				if (!f || f == mf) {
					continue;
				}
				bool stamped = false;
				if (ListsMaster(f->GetFilename(), kPlugin, stamped)) {
					// a light plugin is fine only when it is one of our renumbered copies; any other light plugin (for example the ESL-flagged Boards Redone) still uses the original ids
					if (f->IsLight() && stamped) {
						continue;
					}
					g_conflicts.emplace_back(f->GetFilename());
					SKSE::log::warn("{} ({}) has the light {} as a master but uses the original FormIDs: it points at the wrong records. Disable it or use the light copy from the Missives 2026 installer.",
						f->GetFilename(), f->IsLight() ? "light" : "regular", kPlugin);
				}
			}
			SKSE::log::info("{} is light; {} plugin(s) with it as a master that use the original ids", kPlugin, g_conflicts.size());
		}
		SKSE::log::info("Missives.esp found; {} of {} settings resolved", kRowCount - missing, kRowCount);
		g_status = std::format("{} of {} settings found", kRowCount - missing, kRowCount);
	}

	void OnGameStart()
	{
		if (!g_pluginLoaded) {
			return;
		}
		Map own;
		if (ReadIni(kIni, own)) {
			std::size_t applied = 0;
			for (std::size_t i = 0; i < kRowCount; ++i) {
				const auto& r = kRows[i];
				auto        it = own.find(std::string(r.loaderSection) + '\x01' + r.iniKey);
				if (it == own.end() || !g_globals[i]) {
					continue;
				}
				try {
					g_globals[i]->value = Clamp(r, std::stof(it->second));
					++applied;
				} catch (...) {
					SKSE::log::warn("Missives.ini: bad value '{}' for {}, kept {}", it->second, r.iniKey, g_globals[i]->value);
				}
			}
			SKSE::log::info("Applied {} settings from {}", applied, kIni);
			g_status = std::format("applied {} settings from the ini", applied);
			return;
		}
		// First run. An old Settings Loader file wins (the user already configured Missives through it); otherwise keep what this game holds
		// (the old MCM's values live in the save) and write that out, so installing this mid-game loses nothing.
		Map loader;
		if (ReadIni(kLoaderIni, loader)) {
			std::size_t imported = 0;
			for (std::size_t i = 0; i < kRowCount; ++i) {
				const auto& r = kRows[i];
				auto        it = loader.find(std::string(r.loaderSection) + '\x01' + r.loaderKey);
				if (it == loader.end() || !g_globals[i]) {
					continue;
				}
				try {
					g_globals[i]->value = Clamp(r, std::stof(it->second));
					++imported;
				} catch (...) {
				}
			}
			SKSE::log::info("First run: imported {} settings from the Settings Loader file {}", imported, kLoaderIni);
			g_status = std::format("imported {} settings from the Settings Loader file", imported);
		} else {
			SKSE::log::info("First run: no ini yet, keeping the values this game holds and writing them out");
			g_status = "first run: kept the values from this game";
		}
		Save();
	}
}
