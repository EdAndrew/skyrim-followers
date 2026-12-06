Scriptname TIF__PSY_Dismiss Extends TopicInfo Hidden

Quest Property pDialogueFollower Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    PSY_v02_DebugLog.Log("PSYDBG dismiss begin")
    ; NFF overrides DialogueFollowerScript. Use the loaded version so both
    ; vanilla and framework-managed recruitment are dismissed correctly.
    if pDialogueFollower
        (pDialogueFollower as DialogueFollowerScript).DismissFollower(0, 0)
    endif
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.SetAV("WaitingForPlayer", 0.0)
    endif
    PSY_v02_DebugLog.Log("PSYDBG dismiss done")
EndFunction
