Scriptname TIF__INTRO_DECLINE Extends TopicInfo Hidden

; Fragment_0: player declined. Posy will ask again on next click.
GlobalVariable Property PSY_v02_IntroState Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    Debug.Trace("PSYDBG intro decline begin")
    PSY_v02_IntroState.SetValueInt(2)
    Debug.Trace("PSYDBG intro decline done")
EndFunction
