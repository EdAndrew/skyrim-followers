Scriptname TIF__INTRO_ACCEPT Extends TopicInfo Hidden

; Fragment_0: player accepted the adventure invitation. Dialogue-only state.
GlobalVariable Property PSY_v02_IntroState Auto

Event Fragment_0()
    PSY_v02_IntroState.SetValueInt(1)
EndEvent
