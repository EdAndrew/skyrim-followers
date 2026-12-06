Scriptname TIF__INTRO_DECLINE Extends TopicInfo Hidden

; Fragment_0: player declined. Posy will ask again on next click.
GlobalVariable Property PSY_v02_IntroState Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    PSY_v02_DebugLog.Log("PSYDBG intro decline begin")
    GlobalVariable introState = PSY_v02_IntroState
    if !introState
        introState = Game.GetFormFromFile(0x00000807, "PSY_Posy.esp") as GlobalVariable
    endif
    if introState
        introState.SetValueInt(2)
    else
        PSY_v02_DebugLog.Log("PSYDBG intro state missing")
    endif
    PSY_v02_DebugLog.Log("PSYDBG intro decline done")
EndFunction
