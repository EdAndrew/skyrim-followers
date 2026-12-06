Scriptname TIF__PSY_Wait Extends TopicInfo Hidden

Function Fragment_0(ObjectReference akSpeakerRef)
    Debug.Trace("PSYDBG wait begin")
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.SetAV("WaitingForPlayer", 1.0)
    endif
    Debug.Trace("PSYDBG wait done")
EndFunction
