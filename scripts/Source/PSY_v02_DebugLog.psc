Scriptname PSY_v02_DebugLog

; Optional mod-local diagnostics. PapyrusUtil is a runtime dependency, but the
; switch is off by default and v0.2 gameplay does not depend on this script.
Function Log(string asText) Global
    GlobalVariable debugVar = Game.GetFormFromFile(0x000008A0, "PSY_Posy.esp") as GlobalVariable
    if debugVar && debugVar.GetValueInt() > 0
        MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", asText)
    endif
EndFunction
