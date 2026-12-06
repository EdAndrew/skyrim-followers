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
    RegisterForSingleUpdate(5.0)
EndEvent

Event OnUpdate()
    if !Posy || Posy.IsDead()
        RegisterForSingleUpdate(10.0)
        return
    endif
    if Utility.IsInMenuMode() || Posy.IsInDialogueWithPlayer() || Game.GetPlayer().IsInDialogueWithPlayer()
        RegisterForSingleUpdate(5.0)
        return
    endif

    bool inCombat = Posy.IsInCombat()
    if inCombat && !wasInCombat
        TrySay(0, true)
    elseif !inCombat && wasInCombat
        TrySay(1, true)
    else
        int iScene = DetectScene()
        if iScene >= 0
            TrySay(iScene, false)
        endif
    endif
    wasInCombat = inCombat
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
    if !abForce && roll < PSY_v02_NoTriggerPermille.GetValueInt()
        return
    endif
    int line = Utility.RandomInt(0, 4)
    PSY_v02_AmbientScene.SetValueInt(aiScene)
    PSY_v02_AmbientLine.SetValueInt(line)
    Topic t = TopicForScene(aiScene)
    if t
        Posy.Say(t)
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
