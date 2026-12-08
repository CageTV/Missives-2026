;BEGIN FRAGMENT CODE - Do not edit anything between this and the end comment
;NEXT FRAGMENT INDEX 7
Scriptname _M_QuestTrackVampire Extends Quest Hidden

;BEGIN ALIAS PROPERTY HallMarker
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_HallMarker Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY MissiveBoard
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_MissiveBoard Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Vampire
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Vampire Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Inn
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Inn Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY InnMarker
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_InnMarker Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY DenMarker
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_DenMarker Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Hold
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Hold Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Missive
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Missive Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Den
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Den Auto
;END ALIAS PROPERTY

;BEGIN FRAGMENT Fragment_4
Function Fragment_4()
;BEGIN CODE
FailAllObjectives()
SetStage(110)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_1
Function Fragment_1()
;BEGIN CODE
SetObjectiveCompleted(20)
SetObjectiveDisplayed(40)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_2
Function Fragment_2()
;BEGIN CODE
CompleteAllObjectives()
if(ItemReward)
Game.GetPlayer().AddItem(ItemReward)
endIf
SetStage(110)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_0
Function Fragment_0()
;BEGIN CODE
SetObjectiveDisplayed(20)

Actor TrackedActor = Alias_Vampire.GetActorRef()
if(TrackedActor && TrackedActor.IsDead())
SetStage(40)
endIf
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_5
Function Fragment_5()
;BEGIN CODE
ObjectReference MissiveItem = Alias_Missive.GetRef()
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

ObjectReference TargetRef = Alias_Vampire.GetRef()
Stop()
if(TargetRef)
int Waited = 0
bool Away = !TargetRef.Is3DLoaded()
while(!Away && Waited < 60)
Utility.Wait(1.0)
Waited += 1
Away = !TargetRef.Is3DLoaded()
endWhile
if(Away)
TargetRef.Disable()
else
Debug.Trace("Missives: " + TargetRef + " is still loaded after 60 s; left enabled")
endIf
endIf
;END CODE
EndFunction
;END FRAGMENT

;END FRAGMENT CODE - Do not edit anything between this and the begin comment

LeveledItem Property ItemReward  Auto  
