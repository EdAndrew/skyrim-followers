Scriptname TIF__PSY_Lead Extends TopicInfo Hidden

Quest Property pDialogueFollower Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG lead begin")
    ; NFF overrides FollowerFollow() and clears alias IsWaiting + packages.
    (pDialogueFollower as DialogueFollowerScript).FollowerFollow()
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.SetAV("WaitingForPlayer", 0.0)
        follower.EvaluatePackage()
    endif
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG lead done")
EndFunction
