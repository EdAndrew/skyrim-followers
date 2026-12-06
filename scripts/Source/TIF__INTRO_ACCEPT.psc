Scriptname TIF__INTRO_ACCEPT Extends TopicInfo Hidden

; Fragment_0: player accepted the adventure invitation. Dialogue-only state.
GlobalVariable Property PSY_v02_IntroState Auto

Function Fragment_0(ObjectReference akSpeakerRef)
    Debug.Trace("PSYDBG intro accept begin")
    PSY_v02_IntroState.SetValueInt(1)
    Debug.Trace("PSYDBG intro accept done")
EndFunction
