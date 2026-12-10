Scriptname _M_ActivatorScript extends ObjectReference  

GlobalVariable Property QuestChanceLow Auto
GlobalVariable Property QuestChanceMed Auto
GlobalVariable Property QuestChanceHigh Auto
GlobalVariable Property QuestChanceVeryHigh Auto

FormList Property QuestsLow Auto
FormList Property QuestsMed Auto
FormList Property QuestsHigh Auto
FormList Property QuestsVeryHigh Auto

GlobalVariable Property GameDaysPassed Auto
GlobalVariable Property RefreshRate Auto

ObjectReference Property MissiveBoard Auto

float LastUpdate = -100.0
float RefreshStart = 0.0
bool BlockWhileRefreshing = false

Event OnLoad()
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
endEvent

Event OnUpdate()
	; watchdog: the refresh did not finish within 30 s, never leave the board blocked
	Debug.Trace("Missives: watchdog unblocked the board after " + (Utility.GetCurrentRealTime() - RefreshStart) + " s")
	if(MissiveBoard)
		MissiveBoard.BlockActivation(false)
	endIf
endEvent

Event OnTriggerEnter(ObjectReference akActionRef)
	if(akActionRef == Game.GetPlayer())
		DoRefresh()
	endIf
endEvent

Function DoRefresh()
	if(GameDaysPassed.GetValue() > LastUpdate + RefreshRate.GetValue())
		Debug.Trace("Missives: Update Trigger Triggered")
		LastUpdate = GameDaysPassed.GetValue()
		
		if(MissiveBoard && BlockWhileRefreshing)
			MissiveBoard.BlockActivation(true)
			RegisterForSingleUpdate(30.0)
		elseif(!MissiveBoard)
			Debug.Trace("Missives: the update trigger has no MissiveBoard property")
		endIf

		RefreshStart = Utility.GetCurrentRealTime()
		UpdateQuests(QuestChanceLow.GetValue(), QuestsLow)
		BoardOpen()
		UpdateQuests(QuestChanceMed.GetValue(), QuestsMed)
		BoardOpen()
		UpdateQuests(QuestChanceHigh.GetValue(), QuestsHigh)
		BoardOpen()
		UpdateQuests(QuestChanceVeryHigh.GetValue(), QuestsVeryHigh)

		UnregisterForUpdate()
		if(MissiveBoard)
			MissiveBoard.BlockActivation(false)
		endIf

		Debug.Trace("Missives: Quests Updated in " + (Utility.GetCurrentRealTime() - RefreshStart) + " s")
	endIf
endFunction

; a gap between the quest lists: the board answers a click here instead of staying locked until the whole refresh ends
Function BoardOpen()
	if(MissiveBoard && BlockWhileRefreshing)
		MissiveBoard.BlockActivation(false)
		Utility.Wait(0.5)
		if(Utility.GetCurrentRealTime() - RefreshStart < 30.0)
			MissiveBoard.BlockActivation(true)
		endIf
	endIf
endFunction

Function UpdateQuests(float QuestChance, FormList QuestList)
	int QuestIndex = 0
	if(!QuestList)
		Debug.Trace("Missives: a quest list property is empty; nothing to update")
		return
	endIf
	int QuestCount = QuestList.GetSize()
	while(QuestIndex < QuestCount)
		if(Utility.GetCurrentRealTime() - RefreshStart > 25.0)
			Debug.Trace("Missives: refresh stopped after 25 s at entry " + QuestIndex + " of " + QuestList + "; the rest waits for the next refresh")
			return
		endIf
		if(Utility.RandomInt() < QuestChance)
			Quest MissiveQuest = QuestList.GetAt(QuestIndex) as Quest

			;A quest that is gone (a patch or add-on was removed) leaves an empty entry in the list: skip it instead of erroring
			if(!MissiveQuest)
				Debug.Trace("Missives: entry " + QuestIndex + " of " + QuestList + " is not a quest (missing patch?); skipped")
			;If the quest isn't running, start it up
			;If the quest is running, but hasn't been picked up by the player, reset it
			elseif(!MissiveQuest.IsRunning())
				bool Started = MissiveQuest.Start()
				if(Started)
					Debug.Trace("Missives: Starting Quest " + QuestIndex + ":" + MissiveQuest + ", in Quest List: " + QuestList)
				else
					Debug.Trace("Missives: Failed to Start Quest " + QuestIndex + ":" + MissiveQuest + ", in Quest List: " + QuestList)
				endIf
			elseif(MissiveQuest.GetStage() == 0)
				Debug.Trace("Missives: Stoping Quest " + QuestIndex + ":" + MissiveQuest + ", in Quest List: " + QuestList)
				MissiveQuest.SetStage(110)
			endIf
		endIf
		QuestIndex += 1
	endWhile
endFunction