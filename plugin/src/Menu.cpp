#include "PCH.h"
#include "Menu.h"
#include "Settings.h"
#include "Table.h"

#include "SKSEMenuFramework.h"

namespace Menu
{
	namespace
	{
		using namespace ImGuiMCP;

		std::atomic<bool> g_registered{ false };

		// The logo (Data/Interface/Missives2026/logo.png, 1182 x 492). The texture loads on the first frames the page is drawn; a missing file just shows nothing.
		void Logo()
		{
			static ImTextureID tex = nullptr;
			static int         tries = 0;
			if (!tex && tries < 120) {
				++tries;
				tex = SKSEMenuFramework::LoadTexture("Data\\Interface\\Missives2026\\logo.png");
				if (tex || tries == 120) {
					SKSE::log::info("logo texture {}", tex ? "loaded" : "NOT loaded (Data\\Interface\\Missives2026\\logo.png)");
				}
			}
			if (tex) {
				Image(tex, ImVec2(300.0f, 300.0f * 492.0f / 1182.0f));
				Spacing();
			}
		}

		// One slider per setting of the given page; rows of the same group sit under a heading. The slider shows and edits the global's value directly.
		void Rows(bool a_questsPage)
		{
			const char* group = nullptr;
			for (std::size_t i = 0; i < kRowCount; ++i) {
				const auto& r = kRows[i];
				const bool  isQuests = std::string_view(r.group) == "General";
				if (isQuests != a_questsPage) {
					continue;
				}
				if (!a_questsPage && (!group || std::string_view(group) != r.group)) {
					Spacing();
					SeparatorText(r.group);
					group = r.group;
				}
				PushID(static_cast<int>(i));
				float v = Settings::Get(i);
				if (!Settings::Found(i)) {
					TextDisabled("%s: not found in Missives.esp", r.label);
				} else if (SliderFloat(r.label, &v, r.lo, r.hi, r.fmt)) {
					Settings::Set(i, v);
				}
				if (IsItemHovered()) {
					SetItemTooltip("%s", r.help);
				}
				PopID();
			}
		}

		// Shown on every page: a plugin that cannot work with the light Missives.esp is the usual reason for an empty board.
		void Conflicts()
		{
			const auto& c = Settings::Conflicts();
			if (c.empty()) {
				return;
			}
			TextColored(ImVec4(1.0f, 0.35f, 0.3f, 1.0f), "These plugins use the original ids and cannot work with the light (ESL) Missives.esp; they leave the boards empty:");
			for (const auto& n : c) {
				TextColored(ImVec4(1.0f, 0.6f, 0.3f, 1.0f), "  %s", n.c_str());
			}
			TextWrapped("Disable them, or use the Fixes / Merged edition instead of the ESL edition.");
			Separator();
		}

		void __stdcall RenderQuests()
		{
			Logo();
			Conflicts();
			Text("Quest boards");
			TextWrapped("How often the boards change and how likely each difficulty is to appear on them. Hover a slider for details. "
						"Changes apply at once and are saved to Data/SKSE/Plugins/Missives.ini; they are loaded again on every new game and every load.");
			Separator();
			Rows(true);
		}

		void __stdcall RenderRewards()
		{
			Logo();
			Conflicts();
			Text("Rewards (Septims)");
			TextWrapped("Gold paid for each kind of missive. Hover a slider for what it is paid for and its default.");
			Separator();
			Rows(false);
		}

		void __stdcall RenderAbout()
		{
			Logo();
			Conflicts();
			Text("Missives 2026");
			TextWrapped("Native settings for Missives by IronDusk33. This replaces the SkyUI MCM and the Missives - Settings Loader mod: values are kept in "
						"Data/SKSE/Plugins/Missives.ini and written back into the game every time a game starts or loads.");
			Separator();
			if (Settings::PluginLoaded()) {
				Text("Missives.esp: loaded");
				Text("Settings found: %zu of %zu", Settings::FoundCount(), Settings::Count());
			} else {
				TextColored(ImVec4(1.0f, 0.6f, 0.3f, 1.0f), "Missives.esp is not loaded - there is nothing to configure.");
			}
			const auto status = Settings::Status();
			Text("Last game start: %s", status.c_str());
			Text("Settings file: %s", Settings::IniPath().c_str());
			Text("Log: Documents/My Games/Skyrim Special Edition/SKSE/Missives.log (attach it when you report a problem)");
			Separator();
			if (Button("Reset every setting to its default")) {
				Settings::ResetToDefaults();
			}
			if (IsItemHovered()) {
				SetItemTooltip("%s", "Puts the original Missives 2.03 defaults back into the game and the ini.");
			}
			Spacing();
			TextDisabled("Missives by IronDusk33. Settings DLL licensed GPL-3.0-or-later.");
		}

		void __stdcall Frame()
		{
			Settings::Flush();
		}
	}

	bool Registered()
	{
		return g_registered;
	}

	void Register()
	{
		if (!SKSEMenuFramework::IsInstalled()) {
			SKSE::log::warn("SKSE Menu Framework not found: no settings pages; edit Data/SKSE/Plugins/Missives.ini instead");
			return;
		}
		SKSEMenuFramework::SetSection("Missives");
		SKSEMenuFramework::AddSectionItem("Quests", RenderQuests);
		SKSEMenuFramework::AddSectionItem("Rewards", RenderRewards);
		SKSEMenuFramework::AddSectionItem("About", RenderAbout);
		SKSEMenuFramework::AddHudElement(Frame);
		g_registered = true;
		SKSE::log::info("Registered with SKSE Menu Framework {}", SKSEMenuFramework::GetMenuFrameworkVersion());
	}
}
