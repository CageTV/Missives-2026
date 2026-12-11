"""Applies the Missives 2026 Papyrus fixes to scripts/src/*.psc (copies of the original 2.03 scripts).
Every replacement must match exactly once (or the stated count) or the run stops: nothing is silently skipped.
Fragment function names and the ;BEGIN/;END markers are left alone: Missives.esp binds the quest stage fragments by name."""
import os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "reference", "original-2.03-scripts")
DST = os.path.join(HERE, "scripts", "src")


def load(name):
    return open(os.path.join(SRC, name + ".psc"), encoding="utf-8", newline="").read().replace("\r\n", "\n")


def save(name, text):
    open(os.path.join(DST, name + ".psc"), "w", encoding="utf-8", newline="").write(text.replace("\n", "\r\n"))


def rep(text, old, new, count=1, label=""):
    n = text.count(old)
    if n != count:
        sys.exit("patch %s: expected %d match(es), found %d for:\n%s" % (label, count, n, old))
    return text.replace(old, new)


# ---- the missive cleanup shared by every quest type -------------------------------------------------------------------------
OLD_CLEAN = """if(Alias_MissiveBoard.GetRef().GetItemCount(Alias_Missive.GetRef()) > 0)
Alias_MissiveBoard.GetRef().RemoveItem(Alias_Missive.GetRef())
;Debug.Trace("Missive Removed from Board")
elseif(Game.GetPlayer().GetItemCount(Alias_Missive.GetRef()) > 0)
Game.GetPlayer().RemoveItem(Alias_Missive.GetRef())
;Debug.Trace("Missive Removed from Player")
endIf
"""
NEW_CLEAN = """ObjectReference MissiveItem = Alias_Missive.GetRef()
ObjectReference MissiveBoardRef = Alias_MissiveBoard.GetRef()
if(MissiveItem)
if(MissiveBoardRef && MissiveBoardRef.GetItemCount(MissiveItem) > 0)
MissiveBoardRef.RemoveItem(MissiveItem)
elseif(Game.GetPlayer().GetItemCount(MissiveItem) > 0)
Game.GetPlayer().RemoveItem(MissiveItem)
endIf
else
Debug.Trace("Missives: cleanup of " + self + " found no missive item (alias empty); stopping the quest anyway")
endIf
"""


def tracker_cleanup(alias):
    """Fugitive / Thief / Vampire: the original waited with no limit for the target to unload before it called Stop(), and failed outright when the alias
    was empty, so the quest never stopped (the 'Track down' entries stuck in the journal). Now the quest stops first; the target is disabled afterwards
    once the player is away from it (at most 60 s), and only if it still exists."""
    old = """while(Alias_%s.GetRef().Is3DLoaded())
Utility.Wait(1.0)
endWhile
Alias_%s.GetRef().Disable()

Stop()
""" % (alias, alias)
    new = """ObjectReference TargetRef = Alias_%s.GetRef()
Stop()
if(TargetRef)
int Waited = 0
bool Away = !TargetRef.Is3DLoaded()
while(!Away && Waited < 30)
Utility.Wait(2.0)
Waited += 1
Away = !TargetRef.Is3DLoaded()
endWhile
if(Away)
TargetRef.Disable()
else
Debug.Trace("Missives: " + TargetRef + " is still loaded after 60 s; left enabled")
endIf
endIf
""" % alias
    return old, new


# ---- Activator: board refresh -----------------------------------------------------------------------------------------------
t = load("_M_ActivatorScript")
t = rep(t, """		MissiveBoard.BlockActivation(true)
""", """		if(MissiveBoard)
			MissiveBoard.BlockActivation(true)
		else
			Debug.Trace("Missives: the update trigger has no MissiveBoard property; the board cannot be blocked while it refreshes")
		endIf
""", label="activator block")
t = rep(t, """		MissiveBoard.BlockActivation(false)
""", """		if(MissiveBoard)
			MissiveBoard.BlockActivation(false)
		endIf
""", label="activator unblock")
t = rep(t, """			Quest MissiveQuest = QuestList.GetAt(QuestIndex) as Quest

			;If the quest isn't running, start it up
			;If the quest is running, but hasn't been picked up by the player, reset it
			if(!MissiveQuest.IsRunning())""", """			Quest MissiveQuest = QuestList.GetAt(QuestIndex) as Quest

			;A quest that is gone (a patch or add-on was removed) leaves an empty entry in the list: skip it instead of erroring
			if(!MissiveQuest)
				Debug.Trace("Missives: entry " + QuestIndex + " of " + QuestList + " is not a quest (missing patch?); skipped")
			;If the quest isn't running, start it up
			;If the quest is running, but hasn't been picked up by the player, reset it
			elseif(!MissiveQuest.IsRunning())""", label="activator quest guard")
t = rep(t, """	while(QuestIndex < QuestList.GetSize())""", """	if(!QuestList)
		Debug.Trace("Missives: a quest list property is empty; nothing to update")
		return
	endIf
	int QuestCount = QuestList.GetSize()
	while(QuestIndex < QuestCount)""", label="activator list guard")
# the board is blocked while the refresh runs; BlockActivation is saved with the game, so a save, a load or a stalled script in the middle left the
# board dead for good ("clicking the board does nothing", "disable/enable fixes it"). Unblock when the trigger loads, and let a watchdog unblock it.
t = rep(t, """Event OnTriggerEnter(ObjectReference akActionRef)""", """Event OnLoad()
	; a game saved or loaded during a refresh keeps the block: clear it
	if(MissiveBoard)
		MissiveBoard.BlockActivation(false)
	endIf
endEvent

Event OnUpdate()
	; watchdog: the refresh did not finish within 30 s, never leave the board blocked
	if(MissiveBoard)
		MissiveBoard.BlockActivation(false)
	endIf
endEvent

Event OnTriggerEnter(ObjectReference akActionRef)""", label="activator onload")
t = rep(t, """		if(MissiveBoard)
			MissiveBoard.BlockActivation(true)
		else""", """		if(MissiveBoard)
			MissiveBoard.BlockActivation(true)
			RegisterForSingleUpdate(30.0)
		else""", label="activator watchdog")
t = rep(t, """		if(MissiveBoard)
			MissiveBoard.BlockActivation(false)
		endIf

		Debug.Trace("Missives: Quests Updated")""", """		UnregisterForUpdate()
		if(MissiveBoard)
			MissiveBoard.BlockActivation(false)
		endIf

		Debug.Trace("Missives: Quests Updated")""", label="activator unreg")
# 0.4.1: the board stayed locked for the whole refresh (74 s in one log). Lock it one quest list at a time, stop starting quests after 25 s,
# and trace how long the refresh took and whether the watchdog ran, so the next log shows what happened.
t = rep(t, """float LastUpdate = -100.0
""", """float LastUpdate = -100.0
float RefreshStart = 0.0
""", label="activator refresh start var")
t = rep(t, """Event OnUpdate()
	; watchdog: the refresh did not finish within 30 s, never leave the board blocked
""", """Event OnUpdate()
	; watchdog: the refresh did not finish within 30 s, never leave the board blocked
	Debug.Trace("Missives: watchdog unblocked the board after " + (Utility.GetCurrentRealTime() - RefreshStart) + " s")
""", label="activator watchdog trace")
t = rep(t, """		UpdateQuests(QuestChanceLow.GetValue(), QuestsLow)
		UpdateQuests(QuestChanceMed.GetValue(), QuestsMed)
		UpdateQuests(QuestChanceHigh.GetValue(), QuestsHigh)
		UpdateQuests(QuestChanceVeryHigh.GetValue(), QuestsVeryHigh)
""", """		RefreshStart = Utility.GetCurrentRealTime()
		UpdateQuests(QuestChanceLow.GetValue(), QuestsLow)
		BoardOpen()
		UpdateQuests(QuestChanceMed.GetValue(), QuestsMed)
		BoardOpen()
		UpdateQuests(QuestChanceHigh.GetValue(), QuestsHigh)
		BoardOpen()
		UpdateQuests(QuestChanceVeryHigh.GetValue(), QuestsVeryHigh)
""", label="activator per-list unblock")
t = rep(t, """		Debug.Trace("Missives: Quests Updated")""", """		Debug.Trace("Missives: Quests Updated in " + (Utility.GetCurrentRealTime() - RefreshStart) + " s")""", label="activator duration trace")
t = rep(t, """Function UpdateQuests(float QuestChance, FormList QuestList)""", """; a gap between the quest lists: the board answers a click here instead of staying locked until the whole refresh ends
Function BoardOpen()
	if(MissiveBoard)
		MissiveBoard.BlockActivation(false)
		Utility.Wait(0.5)
		if(Utility.GetCurrentRealTime() - RefreshStart < 30.0)
			MissiveBoard.BlockActivation(true)
		endIf
	endIf
endFunction

Function UpdateQuests(float QuestChance, FormList QuestList)""", label="activator board gap")
t = rep(t, """	while(QuestIndex < QuestCount)
		if(Utility.RandomInt() < QuestChance)""", """	while(QuestIndex < QuestCount)
		if(Utility.GetCurrentRealTime() - RefreshStart > 25.0)
			Debug.Trace("Missives: refresh stopped after 25 s at entry " + QuestIndex + " of " + QuestList + "; the rest waits for the next refresh")
			return
		endIf
		if(Utility.RandomInt() < QuestChance)""", label="activator time cap")
# 0.4.2: the 0.4.1 log showed a 27 s refresh (the cap worked) and still 5 clicks to open the board: the half-second gaps are too short to hit. Do not lock the
# board at all while it refreshes (BlockWhileRefreshing = false); the unblock on load and the traces stay. Set it true to get the old behaviour back.
t = rep(t, """float RefreshStart = 0.0
""", """float RefreshStart = 0.0
bool BlockWhileRefreshing = false
""", label="activator block flag var")
t = rep(t, """		if(MissiveBoard)
			MissiveBoard.BlockActivation(true)
			RegisterForSingleUpdate(30.0)
		else
			Debug.Trace("Missives: the update trigger has no MissiveBoard property; the board cannot be blocked while it refreshes")
		endIf
""", """		if(MissiveBoard && BlockWhileRefreshing)
			MissiveBoard.BlockActivation(true)
			RegisterForSingleUpdate(30.0)
		elseif(!MissiveBoard)
			Debug.Trace("Missives: the update trigger has no MissiveBoard property")
		endIf
""", label="activator no block")
t = rep(t, """Function BoardOpen()
	if(MissiveBoard)""", """Function BoardOpen()
	if(MissiveBoard && BlockWhileRefreshing)""", label="activator gap flag")
# 0.4.3: start the refresh when the board's cell loads (the player is still far away) instead of when the player walks into the trigger next to the board.
# The trigger stays as the fallback; LastUpdate is set at the start, so only one of them runs per refresh period.
t = rep(t, """Event OnTriggerEnter(ObjectReference akActionRef)
	if(akActionRef == Game.GetPlayer() && GameDaysPassed.GetValue() > LastUpdate + RefreshRate.GetValue())
""", """Event OnTriggerEnter(ObjectReference akActionRef)
	if(akActionRef == Game.GetPlayer())
		DoRefresh()
	endIf
endEvent

Function DoRefresh()
	if(GameDaysPassed.GetValue() > LastUpdate + RefreshRate.GetValue())
""", label="activator refactor head")
t = rep(t, """-RefreshStart) + " s")
	endIf
endEvent
""".replace("-RefreshStart","- RefreshStart"), """- RefreshStart) + " s")
	endIf
endFunction
""", label="activator refactor tail")
t = rep(t, """Event OnLoad()
	; a game saved or loaded during a refresh keeps the block: clear it
	if(MissiveBoard)
		MissiveBoard.BlockActivation(false)
	endIf
endEvent""", """Event OnLoad()
	; a game saved or loaded during a refresh keeps the block: clear it
	if(MissiveBoard)
		MissiveBoard.BlockActivation(false)
	endIf
	; the board's cell just loaded and the player is still on the way: refresh now, so the board is already filled when they arrive
	Debug.Trace("Missives: board trigger loaded (OnLoad)")
	Utility.Wait(3.0)
	DoRefresh()
endEvent

Event OnCellAttach()
	; same as OnLoad, for a trigger volume that has no 3D of its own
	Debug.Trace("Missives: board cell attached (OnCellAttach)")
	Utility.Wait(3.0)
	DoRefresh()
endEvent""", label="activator onload refresh")
save("_M_ActivatorScript", t)

# ---- Alias: gathering counter -----------------------------------------------------------------------------------------------
t = load("_M_AliasPlayerGather")
t = rep(t, """Event OnItemAdded(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer)
	Form ItemBase = ItemRef.GetRef().GetBaseObject() as Form
	if(GetOwningQuest().GetStage() == 20 && akBaseItem == ItemBase)""", """Event OnItemAdded(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer)
	ObjectReference ItemObj = ItemRef.GetRef()
	if(!ItemObj)
		return
	endIf
	Form ItemBase = ItemObj.GetBaseObject() as Form
	if(GetOwningQuest().GetStage() == 20 && akBaseItem == ItemBase)""", label="gather added")
t = rep(t, """Event OnItemRemoved(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akDestContainer)
	Form ItemBase = ItemRef.GetRef().GetBaseObject() as Form
	if(GetOwningQuest().GetStage() == 20 && akBaseItem == ItemBase)""", """Event OnItemRemoved(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akDestContainer)
	ObjectReference ItemObj = ItemRef.GetRef()
	if(!ItemObj)
		return
	endIf
	Form ItemBase = ItemObj.GetBaseObject() as Form
	if(GetOwningQuest().GetStage() == 20 && akBaseItem == ItemBase)""", label="gather removed")
save("_M_AliasPlayerGather", t)

# ---- Gather (ingredients, soul gems, ore) and Gather Inn --------------------------------------------------------------------
OLD_G5 = """ItemCount.SetValue(Game.GetPlayer().GetItemCount(Alias_Item.GetRef().GetBaseObject()))
UpdateCurrentInstanceGlobal(ItemCount)
ItemTotal.SetValue(Utility.RandomInt(ItemTotalMin.GetValue() as int, ItemTotalMax.GetValue() as int))
UpdateCurrentInstanceGlobal(ItemTotal)
SetObjectiveDisplayed(20)

if(ItemCount.GetValue() > ItemTotal.GetValue())"""
NEW_G5 = """ObjectReference ItemObj = Alias_Item.GetRef()
if(ItemObj)
ItemCount.SetValue(Game.GetPlayer().GetItemCount(ItemObj.GetBaseObject()))
else
ItemCount.SetValue(0)
Debug.Trace("Missives: gathering quest " + self + " has no item alias; the count starts at 0")
endIf
UpdateCurrentInstanceGlobal(ItemCount)
ItemTotal.SetValue(Utility.RandomInt(ItemTotalMin.GetValue() as int, ItemTotalMax.GetValue() as int))
UpdateCurrentInstanceGlobal(ItemTotal)
SetObjectiveDisplayed(20)

; the original compared with > here but with >= when items arrive later, so a player already carrying exactly the amount was not told to hand them in
if(ItemCount.GetValue() >= ItemTotal.GetValue())"""
OLD_G2 = """Game.GetPlayer().RemoveItem(Alias_Item.GetRef().GetBaseObject(), ItemTotal.GetValue() as int)
Game.GetPlayer().AddItem(Gold001, GoldReward.GetValue() as int)
Game.GetPlayer().AddItem(Reward)
"""
NEW_G2 = """ObjectReference TurnedInItem = Alias_Item.GetRef()
if(TurnedInItem)
Game.GetPlayer().RemoveItem(TurnedInItem.GetBaseObject(), ItemTotal.GetValue() as int)
endIf
Game.GetPlayer().AddItem(Gold001, GoldReward.GetValue() as int)
if(Reward)
Game.GetPlayer().AddItem(Reward)
endIf
"""
GATHER_ALIASES = """;BEGIN ALIAS PROPERTY Location
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Location Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Inn
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Inn Auto
;END ALIAS PROPERTY

"""
for name in ("_M_QuestGatherScript", "_M_QuestGatherInnScript"):
    t = load(name)
    t = rep(t, OLD_G5, NEW_G5, label=name + " F5")
    t = rep(t, OLD_G2, NEW_G2, label=name + " F2")
    t = rep(t, OLD_CLEAN, NEW_CLEAN, label=name + " clean")
    if name == "_M_QuestGatherScript":
        # Voice and Quest Expansion binds Alias_Location and Alias_Inn on its Whiterun gather quests; the original script has neither (Papyrus warning at every load)
        t = rep(t, ";BEGIN FRAGMENT Fragment_5", GATHER_ALIASES + ";BEGIN FRAGMENT Fragment_5", label=name + " aliases")
    save(name, t)

# ---- Kill -------------------------------------------------------------------------------------------------------------------
t = load("_M_QuestKillScript")
t = rep(t, """if(Alias_Target.GetActorRef().IsDead())
SetStage(40)
endIf""", """Actor TargetActor = Alias_target.GetActorRef()
if(TargetActor && TargetActor.IsDead())
SetStage(40)
endIf""", label="kill F0")
t = rep(t, OLD_CLEAN, NEW_CLEAN, label="kill clean")
# Bounty Hunter - Bounty Perks ships its own copy of this script with a perk bonus on the reward; ours must keep that logic or the bonus is lost
t = rep(t, 'Game.GetPlayer().AddItem(Gold001, GoldReward.GetValue() as int)', '; Bounty Hunter - Bounty Perks (Missile) pays more with its perks; kept here because this script replaces the one that mod ships\nActor Player = Game.GetPlayer()\nint Reward = GoldReward.GetValueInt()\nIf (Player.HasPerk(MissileBountyHunter01))\nIf (Player.HasPerk(MissileBountyHunter02))\nPlayer.AddItem(Gold001, (Reward * 1.5) as int)\nElse\nPlayer.AddItem(Gold001, (Reward * 1.25) as int)\nEndIf\nElse\nPlayer.AddItem(Gold001, Reward)\nEndIf', label="kill bounty perks")
t = t.rstrip("\n") + "\n" + '\nPerk Property MissileBountyHunter01  Auto  \n\nPerk Property MissileBountyHunter02  Auto  \n'
save("_M_QuestKillScript", t)

# ---- Retrieve ---------------------------------------------------------------------------------------------------------------
t = load("_M_QuestRetrieveScript")
t = rep(t, """if(Game.GetPlayer().GetItemCount(Alias_Item.GetRef()))
SetObjectiveCompleted(20)""", """ObjectReference WantedItem = Alias_Item.GetRef()
if(WantedItem && Game.GetPlayer().GetItemCount(WantedItem))
SetObjectiveCompleted(20)""", label="retrieve F0")
t = rep(t, OLD_CLEAN, NEW_CLEAN, label="retrieve clean")
t = rep(t, """if(Alias_Chest.GetRef().GetItemCount(Alias_Item.GetRef()) > 0)
Alias_Chest.GetRef().RemoveItem(Alias_Item.GetRef())
endIf""", """ObjectReference ChestRef = Alias_Chest.GetRef()
ObjectReference LeftoverItem = Alias_Item.GetRef()
if(ChestRef && LeftoverItem && ChestRef.GetItemCount(LeftoverItem) > 0)
ChestRef.RemoveItem(LeftoverItem)
endIf""", label="retrieve chest")
t = rep(t, """CompleteAllObjectives()
Game.GetPlayer().RemoveItem(Alias_Item.GetRef())
Game.GetPlayer().AddItem(Gold001""", """CompleteAllObjectives()
ObjectReference HandedIn = Alias_Item.GetRef()
if(HandedIn)
Game.GetPlayer().RemoveItem(HandedIn)
endIf
Game.GetPlayer().AddItem(Gold001""", label="retrieve F3")
save("_M_QuestRetrieveScript", t)

# ---- Courier ----------------------------------------------------------------------------------------------------------------
t = load("_M_QuestCourierScript")
t = rep(t, OLD_CLEAN, NEW_CLEAN, label="courier clean")
t = rep(t, """Alias_Item.TryToEnable()
Game.GetPlayer().AddItem(Alias_Item.GetRef())
Game.GetPlayer().AddItem(Gold001""", """Alias_Item.TryToEnable()
ObjectReference CourierItem = Alias_Item.GetRef()
if(CourierItem)
Game.GetPlayer().AddItem(CourierItem)
else
Debug.Trace("Missives: courier quest " + self + " has no item to hand over (alias empty)")
endIf
Game.GetPlayer().AddItem(Gold001""", label="courier F6")
t = rep(t, """Alias_Item.GetRef().SetActorOwner(Alias_QuestGiver.GetActorRef().GetActorBase())
CrimeFaction.ModCrimeGold(GoldReward.GetValue() as int + Alias_Item.GetRef().GetGoldValue())""", """ObjectReference StolenItem = Alias_Item.GetRef()
Actor Giver = Alias_QuestGiver.GetActorRef()
if(StolenItem && Giver)
StolenItem.SetActorOwner(Giver.GetActorBase())
CrimeFaction.ModCrimeGold(GoldReward.GetValue() as int + StolenItem.GetGoldValue())
else
CrimeFaction.ModCrimeGold(GoldReward.GetValue() as int)
endIf""", label="courier F15")
t = rep(t, """CompleteAllObjectives()
Game.GetPlayer().RemoveItem(Alias_Item.GetRef())
Game.GetPlayer().AddItem(Gold001""", """CompleteAllObjectives()
ObjectReference DeliveredItem = Alias_Item.GetRef()
if(DeliveredItem)
Game.GetPlayer().RemoveItem(DeliveredItem)
endIf
Game.GetPlayer().AddItem(Gold001""", label="courier F8")
save("_M_QuestCourierScript", t)

# ---- Track Fugitive / Thief / Vampire --------------------------------------------------------------------------------------
for name, alias in (("_M_QuestTrackFugitiveScript", "Criminal"), ("_M_QuestTrackThiefScript", "Thief"), ("_M_QuestTrackVampire", "Vampire")):
    t = load(name)
    t = rep(t, OLD_CLEAN, NEW_CLEAN, label=name + " clean")
    o, n = tracker_cleanup(alias)
    t = rep(t, o, n, label=name + " tracker")
    if name != "_M_QuestTrackThiefScript":
        t = rep(t, """if(Alias_%s.GetActorRef().IsDead())
SetStage(40)
endIf""" % alias, """Actor TrackedActor = Alias_%s.GetActorRef()
if(TrackedActor && TrackedActor.IsDead())
SetStage(40)
endIf""" % alias, label=name + " F0")
    if name == "_M_QuestTrackThiefScript":
        t = rep(t, """CompleteAllObjectives()
Game.GetPlayer().RemoveItem(Alias_Item.GetRef())
Game.GetPlayer().AddItem(Gold001""", """CompleteAllObjectives()
ObjectReference StolenGoods = Alias_Item.GetRef()
if(StolenGoods)
Game.GetPlayer().RemoveItem(StolenGoods)
endIf
Game.GetPlayer().AddItem(Gold001""", label="thief F3")
        t = rep(t, """Alias_Thief.GetRef().Enable()
Alias_Item.GetRef().Enable()
Alias_Thief.GetRef().AddItem(Alias_Item.GetRef())""", """ObjectReference ThiefRef = Alias_Thief.GetRef()
ObjectReference LootRef = Alias_Item.GetRef()
if(ThiefRef)
ThiefRef.Enable()
endIf
if(LootRef)
LootRef.Enable()
endIf
if(ThiefRef && LootRef)
ThiefRef.AddItem(LootRef)
else
Debug.Trace("Missives: thief quest " + self + " could not hand the stolen item to the thief (an alias is empty)")
endIf""", label="thief F2")
    if name == "_M_QuestTrackVampire":
        t = rep(t, """Game.GetPlayer().AddItem(ItemReward)""", """if(ItemReward)
Game.GetPlayer().AddItem(ItemReward)
endIf""", label="vampire reward")
    if name == "_M_QuestTrackVampire":
        # 0.2.2: the Hall of the Vigilant is destroyed by Dawnguard and no Vigilant may be left to report to: the reward comes when the vampire dies
        t = rep(t, """SetObjectiveCompleted(20)
SetObjectiveDisplayed(40)""", """SetObjectiveCompleted(20)
SetStage(100)""", label="vampire reward on death")
    save(name, t)

print("patched scripts written to", DST)
