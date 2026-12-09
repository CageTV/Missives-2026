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

Event OnLoad()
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

Event OnTriggerEnter(ObjectReference akActionRef)
	if(akActionRef == Game.GetPlayer() && GameDaysPassed.GetValue() > LastUpdate + RefreshRate.GetValue())
		Debug.Trace("Missives: Update Trigger Triggered")
		LastUpdate = GameDaysPassed.GetValue()
		
		if(MissiveBoard)
			MissiveBoard.BlockActivation(true)
			RegisterForSingleUpdate(30.0)
		else
			Debug.Trace("Missives: the update trigger has no MissiveBoard property; the board cannot be blocked while it refreshes")
		endIf

		UpdateQuests(QuestChanceLow.GetValue(), QuestsLow)
		UpdateQuests(QuestChanceMed.GetValue(), QuestsMed)
		UpdateQuests(QuestChanceHigh.GetValue(), QuestsHigh)
		UpdateQuests(QuestChanceVeryHigh.GetValue(), QuestsVeryHigh)

		UnregisterForUpdate()
		if(MissiveBoard)
			MissiveBoard.BlockActivation(false)
		endIf

		Debug.Trace("Missives: Quests Updated")
	endIf
endEvent

Function UpdateQuests(float QuestChance, FormList QuestList)
	int QuestIndex = 0
	if(!QuestList)
		Debug.Trace("Missives: a quest list property is empty; nothing to update")
		return
	endIf
	int QuestCount = QuestList.GetSize()
	while(QuestIndex < QuestCount)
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