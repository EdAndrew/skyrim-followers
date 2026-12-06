Scriptname TIF__PSY_Lead Extends TopicInfo Hidden

Quest Property pDialogueFollower Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    PSY_v02_DebugLog.Log("PSYDBG lead begin")
    ; NFF overrides FollowerFollow() and clears alias IsWaiting + packages.
    if pDialogueFollower
        (pDialogueFollower as DialogueFollowerScript).FollowerFollow()
    endif
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.SetAV("WaitingForPlayer", 0.0)
        follower.EvaluatePackage()
    endif
    PSY_v02_DebugLog.Log("PSYDBG lead done")
EndFunction
