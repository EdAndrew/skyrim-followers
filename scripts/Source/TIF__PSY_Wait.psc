Scriptname TIF__PSY_Wait Extends TopicInfo Hidden

Quest Property pDialogueFollower Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    PSY_v02_DebugLog.Log("PSYDBG wait begin")
    ; NFF overrides FollowerWait() and handles alias IsWaiting + package stack.
    if pDialogueFollower
        (pDialogueFollower as DialogueFollowerScript).FollowerWait()
    endif
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.SetAV("WaitingForPlayer", 1.0)
        follower.EvaluatePackage()
    endif
    PSY_v02_DebugLog.Log("PSYDBG wait done")
EndFunction
