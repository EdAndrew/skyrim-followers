Scriptname Actor extends ObjectReference

Location Function GetCurrentLocation()
EndFunction
bool Function IsInInterior()
EndFunction
bool Function IsInFaction(Faction akFaction)
EndFunction
Function AddToFaction(Faction akFaction)
EndFunction
Function RemoveFromFaction(Faction akFaction)
EndFunction
Function SetPlayerTeammate(bool abCanDoFavor = true)
EndFunction
Function SetAV(string asAttribute, float afValue)
EndFunction
bool Function IsDead()
EndFunction
bool Function IsInDialogueWithPlayer()
EndFunction
bool Function IsInCombat()
EndFunction
bool Function IsSneaking()
EndFunction
bool Function IsPlayerTeammate()
EndFunction
bool Function Is3DLoaded()
EndFunction
float Function GetActorValue(string asValue)
EndFunction
Function EvaluatePackage()
EndFunction
Function Say(Topic akTopicToSay, Actor akActorToSpeakAs = None, bool abSpeakInPlayersHead = false)
EndFunction
