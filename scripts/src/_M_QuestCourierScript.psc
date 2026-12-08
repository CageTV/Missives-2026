;BEGIN FRAGMENT CODE - Do not edit anything between this and the end comment
;NEXT FRAGMENT INDEX 20
Scriptname _M_QuestCourierScript Extends Quest Hidden

;BEGIN ALIAS PROPERTY Destination
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Destination Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Item
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Item Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY MissiveBoard
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_MissiveBoard Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY City
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_City Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Hold
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Hold Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY QuestGiver
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_QuestGiver Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Player
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Player Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY recipient
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_recipient Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Missive
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Missive Auto
;END ALIAS PROPERTY

;BEGIN FRAGMENT Fragment_0
Function Fragment_0()
;BEGIN CODE
SetObjectiveDisplayed(20)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_10
Function Fragment_10()
;BEGIN CODE
FailAllObjectives()
SetStage(110)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_6
Function Fragment_6()
;BEGIN CODE
Alias_Item.TryToEnable()
ObjectReference CourierItem = Alias_Item.GetRef()
if(CourierItem)
Game.GetPlayer().AddItem(CourierItem)
else
Debug.Trace("Missives: courier quest " + self + " has no item to hand over (alias empty)")
endIf
Game.GetPlayer().AddItem(Gold001, GoldReward.GetValue() as int)
DeliveryDate.SetValue((GameDaysPassed.GetValue() + Duration.GetValue()) as int)
UpdateCurrentInstanceGlobal(DeliveryDate)
SetObjectiveCompleted(20)
SetStage(40)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_15
Function Fragment_15()
;BEGIN CODE
ObjectReference StolenItem = Alias_Item.GetRef()
Actor Giver = Alias_QuestGiver.GetActorRef()
if(StolenItem && Giver)
StolenItem.SetActorOwner(Giver.GetActorBase())
CrimeFaction.ModCrimeGold(GoldReward.GetValue() as int + StolenItem.GetGoldValue())
else
CrimeFaction.ModCrimeGold(GoldReward.GetValue() as int)
endIf
;Alias_QuestGiver.GetActorRef().SetRelationShipRank(Game.GetPlayer(), -1)
SetStage(105)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_12
Function Fragment_12()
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

;BEGIN FRAGMENT Fragment_8
Function Fragment_8()
;BEGIN CODE
CompleteAllObjectives()
ObjectReference DeliveredItem = Alias_Item.GetRef()
if(DeliveredItem)
Game.GetPlayer().RemoveItem(DeliveredItem)
endIf
Game.GetPlayer().AddItem(Gold001, GoldReward.GetValue() as int)
SetStage(110)
;END CODE
EndFunction
;END FRAGMENT

;END FRAGMENT CODE - Do not edit anything between this and the begin comment

GlobalVariable Property GameDaysPassed  Auto  

GlobalVariable Property DeliveryDate  Auto  

GlobalVariable Property duration  Auto  

GlobalVariable Property GoldReward  Auto  

MiscObject Property Gold001  Auto  

Faction Property CrimeFaction  Auto  
