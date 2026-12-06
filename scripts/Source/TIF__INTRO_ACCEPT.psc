Scriptname TIF__INTRO_ACCEPT Extends TopicInfo Hidden

; Fragment_0: player accepted the adventure invitation. Dialogue-only state.
GlobalVariable Property PSY_v02_IntroState Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    PSY_v02_DebugLog.Log("PSYDBG intro accept begin")
    GlobalVariable introState = PSY_v02_IntroState
    if !introState
        introState = Game.GetFormFromFile(0x00000807, "PSY_Posy.esp") as GlobalVariable
    endif
    if introState
        introState.SetValueInt(1)
    else
        PSY_v02_DebugLog.Log("PSYDBG intro state missing")
    endif
    PSY_v02_DebugLog.Log("PSYDBG intro accept done")
EndFunction
