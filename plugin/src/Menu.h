#pragma once
// The Missives pages in SKSE Menu Framework (replaces the SkyUI MCM).
namespace Menu
{
	void Register();  // on SKSE's kPostLoad: the Menu Framework loads after us
	bool Registered();
}
