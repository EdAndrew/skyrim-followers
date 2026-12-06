Scriptname TIF__PSY_Dismiss Extends TopicInfo Hidden

Quest Property pDialogueFollower Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG dismiss begin")
    ; NFF overrides DialogueFollowerScript. Use the loaded version so both
    ; vanilla and framework-managed recruitment are dismissed correctly.
    (pDialogueFollower as DialogueFollowerScript).DismissFollower(0, 0)
    Actor follower = akSpeakerRef as Actor
    if follower
        follower.SetAV("WaitingForPlayer", 0.0)
    endif
    GlobalVariable followerStateVar = Game.GetFormFromFile(0x0000080E, "PSY_Posy.esp") as GlobalVariable
    if followerStateVar
        followerStateVar.SetValueInt(0)
    endif
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG dismiss done")
EndFunction
