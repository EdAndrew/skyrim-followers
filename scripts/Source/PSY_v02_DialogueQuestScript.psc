Scriptname PSY_v02_DialogueQuestScript extends Quest

; v0.2 ambient dialogue controller.
; Scene ids: 0 combat_start, 1 combat_victory, 2 sneak, 3 tavern, 4 campfire,
; 5 wilderness, 6 town, 7 night, 8 follow_travel.
; Config JSON is the source of truth for GLOB defaults. This script reads GLOBs
; at runtime; MigrateConfig() only repairs saves made before config versioning.

GlobalVariable Property PSY_v02_AmbientScene Auto
GlobalVariable Property PSY_v02_AmbientLine Auto
GlobalVariable Property PSY_v02_NoTriggerPermille Auto
GlobalVariable Property PSY_v02_CooldownSeconds Auto
GlobalVariable Property PSY_v02_ConfigVersion Auto
GlobalVariable Property GameHour Auto

Keyword Property LocTypeInn Auto
Keyword Property LocTypeCity Auto
Keyword Property LocTypeTown Auto
Keyword[] Property CampKeywords Auto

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
float lastAttemptTime = -100000.0

Function PSYLog(string asText)
    PSY_v02_DebugLog.Log(asText)
EndFunction

Event OnInit()
    PSYLog("PSYDBG OnInit")
    RebindRuntimeForms()
    MigrateConfig()
    RegisterForSingleUpdate(2.0)
EndEvent

Function RebindRuntimeForms()
    PSYLog("PSYDBG rebind begin")
    ; Existing saves keep old VMAD property values. Resolve once at init and
    ; on recovery; ESPFE uses only the lower 12 bits with GetFormFromFile.
    Posy = Game.GetFormFromFile(0x00000806, "PSY_Posy.esp") as Actor
    PSY_v02_AmbientScene = Game.GetFormFromFile(0x00000808, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_AmbientLine = Game.GetFormFromFile(0x00000809, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_NoTriggerPermille = Game.GetFormFromFile(0x0000080A, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_CooldownSeconds = Game.GetFormFromFile(0x0000080B, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_ConfigVersion = Game.GetFormFromFile(0x0000080F, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_Topic_combat_start = Game.GetFormFromFile(0x00000815, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_combat_victory = Game.GetFormFromFile(0x00000816, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_sneak = Game.GetFormFromFile(0x0000081C, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_tavern = Game.GetFormFromFile(0x00000814, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_campfire = Game.GetFormFromFile(0x00000817, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_wilderness = Game.GetFormFromFile(0x00000818, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_town = Game.GetFormFromFile(0x00000819, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_night = Game.GetFormFromFile(0x0000081A, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_follow_travel = Game.GetFormFromFile(0x0000081B, "PSY_Posy.esp") as Topic
    PSYLog("PSYDBG rebind done Posy=" + Posy + " topics=" + PSY_v02_Topic_town)
EndFunction

Function MigrateConfig()
    ; Version 1 = default 20% trigger / 75s cooldown. Kept in sync with
    ; dialogue/v0.2/config.json by tests/unit_v02/test_probability_ranges.py.
    if PSY_v02_ConfigVersion && PSY_v02_ConfigVersion.GetValueInt() < 1
        PSY_v02_NoTriggerPermille.SetValueInt(800)
        PSY_v02_CooldownSeconds.SetValue(75.0)
        PSY_v02_ConfigVersion.SetValueInt(1)
        PSYLog("PSYDBG config migrated to v1")
    endif
EndFunction

Event OnUpdate()
    ; Renew first: an error later in this event must never kill the chain.
    RegisterForSingleUpdate(2.0)
    if !Posy || !PSY_v02_NoTriggerPermille || !PSY_v02_CooldownSeconds
        RebindRuntimeForms()
        MigrateConfig()
    endif
    if !Posy || Posy.IsDead() || !Posy.Is3DLoaded() || !Posy.IsPlayerTeammate()
        PSYLog("PSYDBG update skip actor")
        return
    endif
    Actor player = Game.GetPlayer()
    if player.GetDistance(Posy) > 3000.0
        PSYLog("PSYDBG update skip distance")
        return
    endif
    if Utility.IsInMenuMode() || Posy.IsInDialogueWithPlayer() || player.IsInDialogueWithPlayer()
        PSYLog("PSYDBG update menu/dialogue")
        return
    endif

    bool inCombat = Posy.IsInCombat()
    PSYLog("PSYDBG update combat=" + inCombat + " was=" + wasInCombat)
    if inCombat && !wasInCombat
        TrySay(0)
    elseif !inCombat && wasInCombat
        TrySay(1)
    elseif !inCombat
        int iScene = DetectScene()
        PSYLog("PSYDBG scene=" + iScene)
        if iScene >= 0
            TrySay(iScene)
        endif
    endif
    wasInCombat = inCombat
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
    int i = 0
    while loc && i < CampKeywords.Length
        if loc.HasKeyword(CampKeywords[i])
            return 4
        endif
        i += 1
    endwhile
    if loc && (loc.HasKeyword(LocTypeCity) || loc.HasKeyword(LocTypeTown))
        return 6
    endif
    float hour = GameHour.GetValue()
    if hour >= 22.0 || hour < 5.0
        return 7
    endif
    if Posy.IsPlayerTeammate() && !player.IsInInterior() && Posy.GetActorValue("WaitingForPlayer") == 0.0
        return 8
    endif
    if !player.IsInInterior()
        return 5
    endif
    return -1
EndFunction

Function TrySay(int aiScene)
    float now = Utility.GetCurrentRealTime()
    ; GetCurrentRealTime resets on game restart; a persisted lastAttemptTime
    ; from an earlier session would otherwise suppress attempts forever.
    if now < lastAttemptTime
        lastAttemptTime = -100000.0
    endif
    if now - lastAttemptTime < PSY_v02_CooldownSeconds.GetValue()
        PSYLog("PSYDBG cooldown active")
        return
    endif
    ; Cooldown gates attempts, not only successful speeches: otherwise a 2s
    ; poll with 20% roll would almost always speak within a few polls.
    lastAttemptTime = now
    int roll = Utility.RandomInt(0, 999)
    PSYLog("PSYDBG trigger roll=" + roll + " noTrigger=" + PSY_v02_NoTriggerPermille.GetValueInt())
    if roll < PSY_v02_NoTriggerPermille.GetValueInt()
        PSYLog("PSYDBG say skipped by roll")
        return
    endif
    int line = WeightedLine()
    PSY_v02_AmbientScene.SetValueInt(aiScene)
    PSY_v02_AmbientLine.SetValueInt(line)
    Topic t = TopicForScene(aiScene)
    PSYLog("PSYDBG say scene=" + aiScene + " line=" + line + " topic=" + t)
    if t
        Posy.Say(t, None, False)
    else
        PSYLog("PSYDBG say topic missing")
    endif
EndFunction

int Function WeightedLine()
    ; Cumulative defaultWeights from config.json: 0.30, 0.25, 0.20, 0.15, 0.10.
    int pick = Utility.RandomInt(0, 999)
    if pick < 300
        return 0
    elseif pick < 550
        return 1
    elseif pick < 750
        return 2
    elseif pick < 900
        return 3
    endif
    return 4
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
