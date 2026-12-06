Scriptname TIF__PSY_Wait Extends TopicInfo Hidden

Quest Property pDialogueFollower Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG wait begin")
    ; NFF overrides FollowerWait() and handles alias IsWaiting + package stack.
    (pDialogueFollower as DialogueFollowerScript).FollowerWait()
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.SetAV("WaitingForPlayer", 1.0)
        follower.EvaluatePackage()
    endif
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG wait done")
EndFunction
