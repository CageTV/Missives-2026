;BEGIN FRAGMENT CODE - Do not edit anything between this and the end comment
;NEXT FRAGMENT INDEX 11
Scriptname _M_QuestGatherScript Extends Quest Hidden

;BEGIN ALIAS PROPERTY QuestGiver
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_QuestGiver Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Item
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Item Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY MissiveBoard
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_MissiveBoard Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Missive
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Missive Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Player
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Player Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Hold
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Hold Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Location
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Location Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Inn
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Inn Auto
;END ALIAS PROPERTY

;BEGIN FRAGMENT Fragment_5
Function Fragment_5()
;BEGIN CODE
ObjectReference ItemObj = Alias_Item.GetRef()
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
if(ItemCount.GetValue() >= ItemTotal.GetValue())
SetObjectiveCompleted(20)
SetObjectiveDisplayed(40)
endIf
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_7
Function Fragment_7()
;BEGIN CODE
FailAllObjectives()
SetStage(110)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_2
Function Fragment_2()
;BEGIN CODE
CompleteAllObjectives()
ObjectReference TurnedInItem = Alias_Item.GetRef()
if(TurnedInItem)
Game.GetPlayer().RemoveItem(TurnedInItem.GetBaseObject(), ItemTotal.GetValue() as int)
endIf
Game.GetPlayer().AddItem(Gold001, GoldReward.GetValue() as int)
if(Reward)
Game.GetPlayer().AddItem(Reward)
endIf
SetStage(110)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_9
Function Fragment_9()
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

Stop()
;END CODE
EndFunction
;END FRAGMENT

;END FRAGMENT CODE - Do not edit anything between this and the begin comment

GlobalVariable Property ItemCount  Auto  

GlobalVariable Property ItemTotal  Auto  

GlobalVariable Property ItemTotalMax  Auto  

GlobalVariable Property ItemTotalMin  Auto  

MiscObject Property Gold001  Auto  

GlobalVariable Property GoldReward  Auto  

LeveledItem Property Reward  Auto  
