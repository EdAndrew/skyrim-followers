Scriptname PSY_v02_DialogueQuestScript extends Quest

; v0.2 ambient dialogue controller.
; Scene ids: 0 combat_start, 1 combat_victory, 2 sneak, 3 tavern, 4 campfire,
; 5 wilderness, 6 town, 7 night, 8 follow_travel.
; Config JSON is the source of truth for GLOB defaults. This script reads GLOBs
; at runtime; MigrateConfig() only repairs saves made before config versioning.
;
; Timing model (docs/architecture/28):
;  - OnUpdate polls every 2s and only reads state.
;  - Combat transitions have their own short cooldown (stamped only when a combat
;    line is actually spoken) and are never blocked by the ambient cooldown. A
;    spoken combat line pushes the ambient cooldown back so the two never overlap.
;  - Combat lines roll against PSY_v02_CombatNoTriggerPermille (50%); ambient uses PSY_v02_NoTriggerPermille (20%).
;  - Ambient chatter is gated by PSY_v02_CooldownSeconds (attempts, not speeches).
;  - wilderness = outdoors; follow_travel = outdoors for a long continuous stretch.

GlobalVariable Property PSY_v02_AmbientScene Auto
GlobalVariable Property PSY_v02_AmbientLine Auto
GlobalVariable Property PSY_v02_NoTriggerPermille Auto
GlobalVariable Property PSY_v02_CombatNoTriggerPermille Auto
GlobalVariable Property PSY_v02_CooldownSeconds Auto
GlobalVariable Property PSY_v02_ConfigVersion Auto
GlobalVariable Property PSY_v02_Debug Auto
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
bool debugOn = false
float lastAmbientTime = -100000.0
float lastCombatTime = -100000.0
; Real time at which the player entered the current outdoor stretch; -1 = not outdoors.
float outdoorSince = -1.0

float Function CombatCooldown()
    return 20.0
EndFunction

float Function TravelSeconds()
    ; Continuous outdoor time before follow_travel replaces wilderness.
    return 240.0
EndFunction

Function PSYLog(string asText)
    if debugOn
        PSY_v02_DebugLog.Log(asText)
    endif
EndFunction

Event OnInit()
    RebindRuntimeForms()
    MigrateConfig()
    RefreshDebug()
    PSYLog("PSYDBG OnInit")
    RegisterForSingleUpdate(2.0)
EndEvent

Function RefreshDebug()
    debugOn = PSY_v02_Debug && PSY_v02_Debug.GetValueInt() > 0
EndFunction

bool Function NeedsRebind()
    ; Existing saves keep the VMAD values they were saved with, so any property
    ; added later (or damaged) is None there. Cheap null checks only.
    if !Posy || !PSY_v02_AmbientScene || !PSY_v02_AmbientLine || !PSY_v02_NoTriggerPermille
        return true
    endif
    if !PSY_v02_CombatNoTriggerPermille
        return true
    endif
    if !PSY_v02_CooldownSeconds || !PSY_v02_ConfigVersion || !PSY_v02_Debug || !GameHour
        return true
    endif
    if !LocTypeInn || !LocTypeCity || !LocTypeTown || CampKeywords.Length == 0
        return true
    endif
    if !PSY_v02_Topic_combat_start || !PSY_v02_Topic_combat_victory || !PSY_v02_Topic_sneak
        return true
    endif
    if !PSY_v02_Topic_tavern || !PSY_v02_Topic_campfire || !PSY_v02_Topic_wilderness
        return true
    endif
    if !PSY_v02_Topic_town || !PSY_v02_Topic_night || !PSY_v02_Topic_follow_travel
        return true
    endif
    return false
EndFunction

Function RebindRuntimeForms()
    ; ESPFE uses only the lower 12 bits with GetFormFromFile.
    Posy = Game.GetFormFromFile(0x00000806, "PSY_Posy.esp") as Actor
    PSY_v02_AmbientScene = Game.GetFormFromFile(0x00000808, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_AmbientLine = Game.GetFormFromFile(0x00000809, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_NoTriggerPermille = Game.GetFormFromFile(0x0000080A, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_CombatNoTriggerPermille = Game.GetFormFromFile(0x000008A1, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_CooldownSeconds = Game.GetFormFromFile(0x0000080B, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_ConfigVersion = Game.GetFormFromFile(0x0000080F, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_Debug = Game.GetFormFromFile(0x000008A0, "PSY_Posy.esp") as GlobalVariable
    PSY_v02_Topic_combat_start = Game.GetFormFromFile(0x00000815, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_combat_victory = Game.GetFormFromFile(0x00000816, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_sneak = Game.GetFormFromFile(0x0000081C, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_tavern = Game.GetFormFromFile(0x00000814, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_campfire = Game.GetFormFromFile(0x00000817, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_wilderness = Game.GetFormFromFile(0x00000818, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_town = Game.GetFormFromFile(0x00000819, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_night = Game.GetFormFromFile(0x0000081A, "PSY_Posy.esp") as Topic
    PSY_v02_Topic_follow_travel = Game.GetFormFromFile(0x0000081B, "PSY_Posy.esp") as Topic

    ; Skyrim.esm forms that older saves do not carry in their saved properties.
    GameHour = Game.GetFormFromFile(0x00000038, "Skyrim.esm") as GlobalVariable
    LocTypeInn = Game.GetFormFromFile(0x0001CB87, "Skyrim.esm") as Keyword
    LocTypeCity = Game.GetFormFromFile(0x00013168, "Skyrim.esm") as Keyword
    LocTypeTown = Game.GetFormFromFile(0x00013166, "Skyrim.esm") as Keyword
    ; Camp keywords: bandit, giant, military, forsworn camps and orc strongholds.
    Keyword[] camps = new Keyword[5]
    camps[0] = Game.GetFormFromFile(0x000130DF, "Skyrim.esm") as Keyword
    camps[1] = Game.GetFormFromFile(0x000130E5, "Skyrim.esm") as Keyword
    camps[2] = Game.GetFormFromFile(0x000130E8, "Skyrim.esm") as Keyword
    camps[3] = Game.GetFormFromFile(0x000130EE, "Skyrim.esm") as Keyword
    camps[4] = Game.GetFormFromFile(0x000130E9, "Skyrim.esm") as Keyword
    CampKeywords = camps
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
    if NeedsRebind()
        RebindRuntimeForms()
        MigrateConfig()
    endif
    RefreshDebug()

    if !Posy || Posy.IsDead() || !Posy.Is3DLoaded() || !Posy.IsPlayerTeammate()
        ; Forget combat/travel state so coming back does not fake a transition.
        wasInCombat = false
        outdoorSince = -1.0
        PSYLog("PSYDBG update skip actor")
        return
    endif
    Actor player = Game.GetPlayer()
    if player.GetDistance(Posy) > 3000.0
        wasInCombat = false
        PSYLog("PSYDBG update skip distance")
        return
    endif
    bool inCombat = Posy.IsInCombat()
    if Utility.IsInMenuMode() || Posy.IsInDialogueWithPlayer() || player.IsInDialogueWithPlayer()
        ; Track silently: a fight that ends while a menu is open is not announced later.
        wasInCombat = inCombat
        PSYLog("PSYDBG update menu/dialogue")
        return
    endif

    if debugOn
        PSYLog("PSYDBG update combat=" + inCombat + " was=" + wasInCombat)
    endif
    if inCombat && !wasInCombat
        TrySay(0, true)
    elseif !inCombat && wasInCombat
        TrySay(1, true)
    elseif !inCombat
        int iScene = DetectScene(player)
        if debugOn
            PSYLog("PSYDBG scene=" + iScene)
        endif
        if iScene >= 0
            TrySay(iScene, false)
        endif
    endif
    wasInCombat = inCombat
EndEvent

Function TrackOutdoor(Actor akPlayer, Location akLoc)
    ; Continuous outdoor stretch: interiors, inns and settlements reset it.
    float now = Utility.GetCurrentRealTime()
    bool settled = akLoc && (akLoc.HasKeyword(LocTypeInn) || akLoc.HasKeyword(LocTypeCity) || akLoc.HasKeyword(LocTypeTown))
    if akPlayer.IsInInterior() || settled
        outdoorSince = -1.0
    elseif outdoorSince < 0.0 || now < outdoorSince
        ; first outdoor tick, or the real-time clock restarted with the game
        outdoorSince = now
    endif
EndFunction

int Function DetectScene(Actor akPlayer)
    Location loc = akPlayer.GetCurrentLocation()
    TrackOutdoor(akPlayer, loc)
    if Posy.IsSneaking() && akPlayer.IsSneaking()
        return 2
    endif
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
    if akPlayer.IsInInterior()
        return -1
    endif
    ; Outdoors from here. A long continuous trek with Posy following is
    ; follow_travel; everything else outdoors is wilderness.
    if outdoorSince >= 0.0 && Utility.GetCurrentRealTime() - outdoorSince >= TravelSeconds() && Posy.GetActorValue("WaitingForPlayer") == 0.0
        return 8
    endif
    return 5
EndFunction

Function TrySay(int aiScene, bool abCombat)
    float now = Utility.GetCurrentRealTime()
    ; GetCurrentRealTime resets on game restart; a persisted stamp from an earlier
    ; session would otherwise suppress attempts until the clock catches up.
    if now < lastAmbientTime
        lastAmbientTime = -100000.0
    endif
    if now < lastCombatTime
        lastCombatTime = -100000.0
    endif
    if abCombat
        if now - lastCombatTime < CombatCooldown()
            PSYLog("PSYDBG combat cooldown active")
            return
        endif
        ; Combat cooldown is stamped only when Posy really speaks (below), so a
        ; line skipped by the roll does not block the next transition.
    else
        if now - lastAmbientTime < PSY_v02_CooldownSeconds.GetValue()
            PSYLog("PSYDBG cooldown active")
            return
        endif
        ; Cooldown gates attempts, not only successful speeches: otherwise a 2s
        ; poll with a 20% roll would speak within a few polls.
        lastAmbientTime = now
    endif
    ; Combat lines use their own, higher trigger rate (default 50% vs 20%).
    int noTrigger = PSY_v02_NoTriggerPermille.GetValueInt()
    if abCombat
        noTrigger = PSY_v02_CombatNoTriggerPermille.GetValueInt()
    endif
    int roll = Utility.RandomInt(0, 999)
    if debugOn
        PSYLog("PSYDBG trigger roll=" + roll + " noTrigger=" + noTrigger)
    endif
    if roll < noTrigger
        PSYLog("PSYDBG say skipped by roll")
        return
    endif
    int line = WeightedLine()
    PSY_v02_AmbientScene.SetValueInt(aiScene)
    PSY_v02_AmbientLine.SetValueInt(line)
    Topic t = TopicForScene(aiScene)
    if debugOn
        PSYLog("PSYDBG say scene=" + aiScene + " line=" + line + " topic=" + t)
    endif
    if t
        if abCombat
            lastCombatTime = now
            ; Ambient chatter waits behind a combat line instead of talking over it.
            lastAmbientTime = now
        endif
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
