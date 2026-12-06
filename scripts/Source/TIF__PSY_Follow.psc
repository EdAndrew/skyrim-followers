Scriptname TIF__PSY_Follow Extends TopicInfo Hidden

; Recruit Posy through the vanilla follower script so the alias is set.
Quest Property pDialogueFollower Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG follow begin")
    (pDialogueFollower as DialogueFollowerScript).SetFollower(akSpeakerRef)
    GlobalVariable followerStateVar = Game.GetFormFromFile(0x0000080E, "PSY_Posy.esp") as GlobalVariable
    if followerStateVar
        followerStateVar.SetValueInt(1)
    endif
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG follow done")
EndFunction
