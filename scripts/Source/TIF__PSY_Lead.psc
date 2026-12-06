Scriptname TIF__PSY_Lead Extends TopicInfo Hidden

Function Fragment_0(ObjectReference akSpeakerRef)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG lead begin")
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.SetAV("WaitingForPlayer", 0.0)
    endif
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG lead done")
EndFunction
