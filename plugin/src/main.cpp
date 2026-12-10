/*
 * Missives 2026
 * Native settings for Missives by IronDusk33 (the SkyUI MCM and the Settings Loader are replaced by SKSE Menu Framework pages and an ini).
 * Released under the GNU General Public License v3 or later; see LICENSE.txt and NOTICE.txt.
 */
#include "PCH.h"
#include "Menu.h"
#include "Settings.h"

namespace
{
	constexpr const char* kVersion = "0.5.0";

	void SetupLog()
	{
		const auto dir = SKSE::log::log_directory();
		if (!dir) {
			return;
		}
		auto sink = std::make_shared<spdlog::sinks::basic_file_sink_mt>((*dir / "Missives.log").string(), true);
		auto log = std::make_shared<spdlog::logger>("Missives", std::move(sink));
		log->set_level(spdlog::level::info);
		log->flush_on(spdlog::level::info);
		log->set_pattern("[%Y-%m-%d %H:%M:%S.%e] [%l] %v");
		spdlog::set_default_logger(std::move(log));
	}

	void OnMessage(SKSE::MessagingInterface::Message* a_msg)
	{
		switch (a_msg->type) {
		case SKSE::MessagingInterface::kPostLoad:
			Menu::Register();  // SKSE Menu Framework loads after us, so register once every plugin is loaded
			break;
		case SKSE::MessagingInterface::kDataLoaded:
			Settings::Init();
			break;
		case SKSE::MessagingInterface::kPostLoadGame:
			SKSE::log::info("Game loaded");
			Settings::OnGameStart();
			break;
		case SKSE::MessagingInterface::kNewGame:
			SKSE::log::info("New game");
			Settings::OnGameStart();
			break;
		default:
			break;
		}
	}
}

SKSEPluginLoad(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SetupLog();
	SKSE::log::info("Missives 2026 {}, game {}", kVersion, a_skse->RuntimeVersion().string());
	SKSE::GetMessagingInterface()->RegisterListener(OnMessage);
	return true;
}
