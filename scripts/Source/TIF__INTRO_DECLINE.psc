Scriptname TIF__INTRO_DECLINE Extends TopicInfo Hidden

; Fragment_0: player declined. Posy will ask again on next click.
GlobalVariable Property PSY_v02_IntroState Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG intro decline begin")
    PSY_v02_IntroState.SetValueInt(2)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG intro decline done")
EndFunction
