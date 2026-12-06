Scriptname TIF__PSY_Follow Extends TopicInfo Hidden

; Recruit Posy through the vanilla follower script so the alias is set.
Quest Property pDialogueFollower Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    Debug.Trace("PSYDBG follow begin")
    (pDialogueFollower as DialogueFollowerScript).SetFollower(akSpeakerRef)
    GlobalVariable followerStateVar = Game.GetFormFromFile(0x0000080E, "PSY_Posy.esp") as GlobalVariable
    if followerStateVar
        followerStateVar.SetValueInt(1)
    endif
    Debug.Trace("PSYDBG follow done")
EndFunction
