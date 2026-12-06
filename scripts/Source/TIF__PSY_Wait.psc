Scriptname TIF__PSY_Wait Extends TopicInfo Hidden

Function Fragment_0(ObjectReference akSpeakerRef)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG wait begin")
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.SetAV("WaitingForPlayer", 1.0)
    endif
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG wait done")
EndFunction
