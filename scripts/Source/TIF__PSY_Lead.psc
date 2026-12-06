Scriptname TIF__PSY_Lead Extends TopicInfo Hidden

Function Fragment_0(ObjectReference akSpeakerRef)
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.SetAV("WaitingForPlayer", 0.0)
    endif
EndFunction
