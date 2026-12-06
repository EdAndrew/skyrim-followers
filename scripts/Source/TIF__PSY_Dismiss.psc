Scriptname TIF__PSY_Dismiss Extends TopicInfo Hidden

Faction Property DismissedFollowerFaction Auto
Faction Property CurrentFollowerFaction Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    Actor follower = akSpeakerRef as Actor
    if follower && !follower.IsInFaction(DismissedFollowerFaction)
        follower.SetPlayerTeammate(false)
        follower.AddToFaction(DismissedFollowerFaction)
        follower.RemoveFromFaction(CurrentFollowerFaction)
        follower.SetAV("WaitingForPlayer", 0.0)
    endif
EndFunction
