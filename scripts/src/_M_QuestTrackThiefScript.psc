;BEGIN FRAGMENT CODE - Do not edit anything between this and the end comment
;NEXT FRAGMENT INDEX 10
Scriptname _M_QuestTrackThiefScript Extends Quest Hidden

;BEGIN ALIAS PROPERTY Hold
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Hold Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Inn1
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Inn1 Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Thief
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Thief Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Item
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Item Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY InnMarker2
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_InnMarker2 Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Inn2
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_Inn2 Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY InnMarker1
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_InnMarker1 Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY OtherHold
;ALIAS PROPERTY TYPE LocationAlias
LocationAlias Property Alias_OtherHold Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY MissiveBoard
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_MissiveBoard Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY QuestGiver
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_QuestGiver Auto
;END ALIAS PROPERTY

;BEGIN ALIAS PROPERTY Missive
;ALIAS PROPERTY TYPE ReferenceAlias
ReferenceAlias Property Alias_Missive Auto
;END ALIAS PROPERTY

;BEGIN FRAGMENT Fragment_5
Function Fragment_5()
;BEGIN CODE
FailAllObjectives()
SetStage(110)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_0
Function Fragment_0()
;BEGIN CODE
;
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_3
Function Fragment_3()
;BEGIN CODE
CompleteAllObjectives()
ObjectReference StolenGoods = Alias_Item.GetRef()
if(StolenGoods)
Game.GetPlayer().RemoveItem(StolenGoods)
endIf
Game.GetPlayer().AddItem(Gold001, GoldReward.GetValue() as int)
SetStage(110)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_7
Function Fragment_7()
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

ObjectReference TargetRef = Alias_Thief.GetRef()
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
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_2
Function Fragment_2()
;BEGIN CODE
SetObjectiveDisplayed(10)
ObjectReference ThiefRef = Alias_Thief.GetRef()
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
endIf
;END CODE
EndFunction
;END FRAGMENT

;END FRAGMENT CODE - Do not edit anything between this and the begin comment

MiscObject Property Gold001  Auto  

GlobalVariable Property GoldReward  Auto  
