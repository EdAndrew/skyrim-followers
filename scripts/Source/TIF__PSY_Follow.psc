Scriptname TIF__PSY_Follow Extends TopicInfo Hidden

; Recruit Posy through the vanilla follower script so the alias is set.
Quest Property pDialogueFollower Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    PSY_v02_DebugLog.Log("PSYDBG follow begin")
    if pDialogueFollower
        (pDialogueFollower as DialogueFollowerScript).SetFollower(akSpeakerRef)
    endif
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.EvaluatePackage()
    endif
    PSY_v02_DebugLog.Log("PSYDBG follow done")
EndFunction
