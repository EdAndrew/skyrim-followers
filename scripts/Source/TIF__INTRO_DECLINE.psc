Scriptname TIF__INTRO_DECLINE Extends TopicInfo Hidden

; Fragment_0: player declined. Posy will ask again on next click.
GlobalVariable Property PSY_v02_IntroState Auto

Event Fragment_0()
    PSY_v02_IntroState.SetValueInt(2)
EndEvent
