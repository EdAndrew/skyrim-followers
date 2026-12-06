Scriptname TIF__INTRO_ACCEPT Extends TopicInfo Hidden

; Fragment_0: player accepted the adventure invitation. Dialogue-only state.
GlobalVariable Property PSY_v02_IntroState Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG intro accept begin")
    PSY_v02_IntroState.SetValueInt(1)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG intro accept done")
EndFunction
