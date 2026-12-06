Scriptname PSY_v02_DialogueQuestScript extends Quest

; v0.2 ambient dialogue controller. Data-only state lives in GLOB records so
; conditions and this script share one source of truth.
; Scene ids: 0 combat_start, 1 combat_victory, 2 sneak, 3 tavern, 4 campfire,
; 5 wilderness, 6 town, 7 night, 8 follow_travel.

GlobalVariable Property PSY_v02_AmbientScene Auto
GlobalVariable Property PSY_v02_AmbientLine Auto
GlobalVariable Property PSY_v02_NoTriggerPermille Auto
GlobalVariable Property PSY_v02_CooldownSeconds Auto
GlobalVariable Property GameHour Auto

Keyword Property LocTypeInn Auto
Keyword Property LocTypeCity Auto
Keyword Property LocTypeTown Auto
Keyword Property LocTypeDungeon Auto

Topic Property PSY_v02_Topic_combat_start Auto
Topic Property PSY_v02_Topic_combat_victory Auto
Topic Property PSY_v02_Topic_sneak Auto
Topic Property PSY_v02_Topic_tavern Auto
Topic Property PSY_v02_Topic_campfire Auto
Topic Property PSY_v02_Topic_wilderness Auto
Topic Property PSY_v02_Topic_town Auto
Topic Property PSY_v02_Topic_night Auto
Topic Property PSY_v02_Topic_follow_travel Auto

Actor Property Posy Auto
bool wasInCombat = false

Event OnInit()
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG OnInit")
    RebindRuntimeForms()
    RegisterForSingleUpdate(1.0)
EndEvent

Function RebindRuntimeForms()
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG rebind begin")
    ; Existing saves keep old VMAD property values. Re-resolve every runtime
    ; object from the plugin itself so data-only edits take effect after reload.
    Posy = Game.GetFormFromFile(0x00000806, "PSY_Posy.esp") as Actor
    PSY_v02_AmbientScene = Game.GetFormFromFile(0x00000808, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_AmbientLine = Game.GetFormFromFile(0x00000809, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_NoTriggerPermille = Game.GetFormFromFile(0x0000080A, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_CooldownSeconds = Game.GetFormFromFile(0x0000080B, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_Topic_combat_start = Game.GetFormFromFile(0x00000815, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_combat_victory = Game.GetFormFromFile(0x00000816, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_sneak = Game.GetFormFromFile(0x0000081C, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_tavern = Game.GetFormFromFile(0x00000814, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_campfire = Game.GetFormFromFile(0x00000817, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_wilderness = Game.GetFormFromFile(0x00000818, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_town = Game.GetFormFromFile(0x00000819, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_night = Game.GetFormFromFile(0x0000081A, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_follow_travel = Game.GetFormFromFile(0x0000081B, "PSY_Posy.esp") as Topic

    ; Saves persist global values, so data-only edits are not enough. Force
    ; the test/acceptance settings on every update.
    if PSY_v02_NoTriggerPermille
        PSY_v02_NoTriggerPermille.SetValueInt(0)
    endif
    if PSY_v02_CooldownSeconds
        PSY_v02_CooldownSeconds.SetValue(15.0)
    endif
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG rebind done Posy=" + Posy + " topics=" + PSY_v02_Topic_town)
EndFunction

Event OnUpdate()
    RebindRuntimeForms()
    if !Posy || Posy.IsDead()
        MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG update no Posy")
        RegisterForSingleUpdate(10.0)
        return
    endif
    if Utility.IsInMenuMode() || Posy.IsInDialogueWithPlayer() || Game.GetPlayer().IsInDialogueWithPlayer()
        MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG update menu/dialogue")
        RegisterForSingleUpdate(1.0)
        return
    endif

    bool inCombat = Posy.IsInCombat()
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG update combat=" + inCombat + " was=" + wasInCombat)
    if inCombat && !wasInCombat
        TrySay(0, true)
    elseif !inCombat && wasInCombat
        TrySay(1, true)
    else
        int iScene = DetectScene()
        MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG scene=" + iScene)
        if iScene >= 0
            TrySay(iScene, false)
        endif
    endif
    wasInCombat = inCombat
    ; 100% validation mode: NoTrigger=0, but respect the configured cooldown
    ; so voice clips do not overlap every second.
    RegisterForSingleUpdate(PSY_v02_CooldownSeconds.GetValue())
EndEvent

int Function DetectScene()
    Actor player = Game.GetPlayer()
    if Posy.IsSneaking() && player.IsSneaking()
        return 2
    endif
    Location loc = player.GetCurrentLocation()
    if loc && loc.HasKeyword(LocTypeInn)
        return 3
    endif
    if GameHour.GetValueInt() >= 22 || GameHour.GetValueInt() < 5
        return 7
    endif
    if loc && (loc.HasKeyword(LocTypeCity) || loc.HasKeyword(LocTypeTown))
        return 6
    endif
    if !player.IsInInterior()
        return 5
    endif
    if loc && loc.HasKeyword(LocTypeDungeon)
        return 4
    endif
    if Posy.IsPlayerTeammate()
        return 8
    endif
    return -1
EndFunction

Function TrySay(int aiScene, bool abForce)
    int roll = Utility.RandomInt(0, 999)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG trigger roll=" + roll + " noTrigger=" + PSY_v02_NoTriggerPermille.GetValueInt())
    if !abForce && roll < PSY_v02_NoTriggerPermille.GetValueInt()
        MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG say skipped by roll")
        return
    endif
    int line = Utility.RandomInt(0, 4)
    PSY_v02_AmbientScene.SetValueInt(aiScene)
    PSY_v02_AmbientLine.SetValueInt(line)
    Topic t = TopicForScene(aiScene)
    MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG say scene=" + aiScene + " line=" + line + " topic=" + t)
    if t
        Posy.Say(t)
    else
        MiscUtil.WriteToFile("Data/PSY_Posy_v02_Debug.log", "PSYDBG say topic missing")
    endif
EndFunction

Topic Function TopicForScene(int aiScene)
    if aiScene == 0
        return PSY_v02_Topic_combat_start
    elseif aiScene == 1
        return PSY_v02_Topic_combat_victory
    elseif aiScene == 2
        return PSY_v02_Topic_sneak
    elseif aiScene == 3
        return PSY_v02_Topic_tavern
    elseif aiScene == 4
        return PSY_v02_Topic_campfire
    elseif aiScene == 5
        return PSY_v02_Topic_wilderness
    elseif aiScene == 6
        return PSY_v02_Topic_town
    elseif aiScene == 7
        return PSY_v02_Topic_night
    elseif aiScene == 8
        return PSY_v02_Topic_follow_travel
    endif
    return None
EndFunction
