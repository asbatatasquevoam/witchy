Scriptname AcaQ_PlayerAliasScript extends ReferenceAlias

AcaQ_QuestScript Property MainQuest Auto
GlobalVariable Property AcaQ_IsWitchForm Auto
FormList Property WitchArmorsList Auto
FormList Property WitchSpellsList Auto
FormList Property WitchWeaponsList Auto

Function RegisterListeners()
    RegisterForMenu("RaceSexMenu")
    RegisterForUpdate(5.0)
    RegisterForUpdateGameTime(1.0)
EndFunction

Event OnInit()
    RegisterListeners()
    Actor p = GetActorReference()
    if MainQuest != None && p != None
        MainQuest.EnforceNormalFormLoadCheck(p)
    endif
EndEvent

Event OnPlayerLoadGame()
    RegisterListeners()
    Actor p = GetActorReference()
    if MainQuest != None && p != None
        MainQuest.EnforceNormalFormLoadCheck(p)
    endif
EndEvent

Event OnUpdate()
    Actor p = GetActorReference()
    if MainQuest != None && p != None
        MainQuest.CheckSacrosanctBloodFeed(p)
        MainQuest.SnapshotSurvivalHunger(p)
    endif
EndEvent

Event OnUpdateGameTime()
    Actor p = GetActorReference()
    if MainQuest != None && p != None
        MainQuest.TickHunger(p)
    endif
EndEvent

Event OnRaceSwitchComplete()
    Actor p = GetActorReference()
    if MainQuest != None && p != None
        MainQuest.HandleRaceSwitchComplete(p)
    endif
EndEvent

Event OnMenuOpen(string MenuName)
    if MenuName == "RaceSexMenu"
        Actor p = GetActorReference()
        if p != None
            PO3_SKSEFunctions.ResetActor3D(p, "PO3_SKINTINT")
        endif
    endif
EndEvent

Event OnMenuClose(string MenuName)
    if MenuName == "RaceSexMenu"
        Actor p = GetActorReference()
        if MainQuest != None && p != None
            MainQuest.HandleRaceMenuClosed(p)
        endif
    endif
EndEvent

Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
    if akBaseObject == None || AcaQ_IsWitchForm == None
        return
    endif

    Actor p = GetActorReference()
    if p == None
        return
    endif

    ; Handle food & blood potions regardless of Witch vs Normal Form
    if MainQuest != None && (akBaseObject as Potion) != None
        Keyword kwFood = Game.GetFormFromFile(0x0008CDEA, "Skyrim.esm") as Keyword ; VendorItemFood
        Keyword kwRaw = Game.GetFormFromFile(0x000A0E56, "Skyrim.esm") as Keyword  ; VendorItemFoodRaw
        bool isFood = (kwFood != None && akBaseObject.HasKeyword(kwFood)) || (kwRaw != None && akBaseObject.HasKeyword(kwRaw))
        if isFood
            MainQuest.HandleFoodConsumed(p, akBaseObject)
        elseif MainQuest.IsPlayerVampire(p)
            ; Blood potions (Dawnguard / Sacrosanct) increment Necks Bitten via PlayerVampireQuest.VampireFeed
            Utility.Wait(0.5)
            MainQuest.CheckSacrosanctBloodFeed(p)
        endif
        return
    endif

    if AcaQ_IsWitchForm.GetValue() >= 1.0
        return
    endif

    if WitchArmorsList != None && WitchArmorsList.HasForm(akBaseObject)
        p.UnequipItem(akBaseObject, false, true)
        Debug.Notification("Only in Witch Form can you bear the Covenant's relics.")
    elseif WitchWeaponsList != None && WitchWeaponsList.HasForm(akBaseObject)
        p.UnequipItem(akBaseObject, false, true)
        Debug.Notification("Only in Witch Form can you wield the Skull of the Ominous King.")
    elseif WitchSpellsList != None && WitchSpellsList.HasForm(akBaseObject)
        Spell sp = akBaseObject as Spell
        if sp != None
            p.UnequipSpell(sp, 0)
            p.UnequipSpell(sp, 1)
        endif
        Debug.Notification("The dark art refuses your mortal form. Invoke Aspect of the Witch first.")
    endif
EndEvent
