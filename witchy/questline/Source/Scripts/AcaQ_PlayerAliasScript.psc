Scriptname AcaQ_PlayerAliasScript extends ReferenceAlias

AcaQ_QuestScript Property MainQuest Auto
GlobalVariable Property AcaQ_IsWitchForm Auto
FormList Property WitchArmorsList Auto
FormList Property WitchSpellsList Auto
FormList Property WitchWeaponsList Auto

Function RegisterListeners()
    AcaGemRegister()
    PO3_Events_Alias.RegisterForSpellLearned(self)
    RegisterForMenu("MagicMenu")
    RegisterForMenu("FavoritesMenu")
    RegisterForMenu("RaceSexMenu")
    RegisterForMenu("RaceSex Menu")
    RegisterForUpdate(1.5)
    UnregisterForUpdateGameTime()
    AcqWatchOutfits()
EndFunction

Function AcqWatchOutfits()
    Armor booted = Game.GetFormFromFile(0x001103, "AcalyphaItems.esp") as Armor
    Armor unshod = Game.GetFormFromFile(0x00110B, "AcalyphaItems.esp") as Armor
    if booted != None && unshod != None
        AddInventoryEventFilter(booted)
        AddInventoryEventFilter(unshod)
    endif
EndFunction

Event OnInit()
    RegisterListeners()
    Actor p = GetActorReference()
    if MainQuest != None && p != None
        MainQuest.EnforceNormalFormLoadCheck(p)
        MainQuest.AcqSyncSpells(p)
        MainQuest.AcqSyncOutfits(p)
        MainQuest.AcqSyncMultiplayerBodyAndHorns(p)
    endif
EndEvent

Event OnPlayerLoadGame()
    RegisterListeners()
    Actor p = GetActorReference()
    if MainQuest != None && p != None
        MainQuest.EnforceNormalFormLoadCheck(p)
        MainQuest.AcqSyncSpells(p)
        MainQuest.AcqSyncOutfits(p)
        MainQuest.AcqSyncMultiplayerBodyAndHorns(p)
    endif
EndEvent

Event OnUpdate()
    Actor p = GetActorReference()
    if MainQuest != None && p != None
        MainQuest.AcqSyncSpells(p)
        MainQuest.PollPlayerState(p)
        MainQuest.AcqSyncOutfits(p)
        MainQuest.AcqSyncMultiplayerBodyAndHorns(p)
        if p.GetActorBase() != None
            MainQuest.EnsureCleanHumanHeadTexture(p, p.GetActorBase())
        endif
    endif
EndEvent

Event OnUpdateGameTime()
EndEvent

Event OnItemAdded(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer)
    if MainQuest != None && AcaQ_IsWitchForm != None && AcaQ_IsWitchForm.GetValue() < 1.0
        Form booted = Game.GetFormFromFile(0x001103, "AcalyphaItems.esp")
        Form unshod = Game.GetFormFromFile(0x00110B, "AcalyphaItems.esp")
        if akBaseItem == booted || akBaseItem == unshod
            MainQuest.AcqSyncOutfits(GetActorReference())
        endif
    endif
EndEvent

Event OnMenuOpen(string MenuName)
    if MainQuest != None && (MenuName == "MagicMenu" || MenuName == "FavoritesMenu")
        MainQuest.AcqSyncSpells(GetActorReference())
    endif
    AcaGemMenu(MenuName)
    if MenuName == "RaceSexMenu" || MenuName == "RaceSex Menu"
        Actor p = GetActorReference()
        if p != None
            PO3_SKSEFunctions.ResetActor3D(p, "PO3_SKINTINT")
        endif
    endif
EndEvent

Event OnMenuClose(string MenuName)
    AcaGemClose(MenuName)
    if MainQuest != None && MenuName == "InventoryMenu"
        MainQuest.AcqSyncSpells(GetActorReference())
    endif
    if MenuName == "RaceSexMenu" || MenuName == "RaceSex Menu"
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

    if MainQuest != None && !MainQuest.IsSyncArmor(akBaseObject)
        ; Prevent Royal outfit (Slot 52) from overlapping normal Slot 32 armor
        Armor royal = MainQuest.RewardRoyalOutfit
        Armor royalCL = Game.GetFormFromFile(0x001109, "AcalyphaItems.esp") as Armor
        Armor royalPL = Game.GetFormFromFile(0x00110A, "AcalyphaItems.esp") as Armor
        if akBaseObject == royal || akBaseObject == royalCL || akBaseObject == royalPL
            Form w32 = p.GetWornForm(0x04)
            if w32 != None && !MainQuest.IsSyncArmor(w32)
                p.UnequipItem(w32, false, true)
            endif
        elseif (akBaseObject as Armor) != None
            int mask = (akBaseObject as Armor).GetSlotMask()
            if Math.LogicalAnd(mask, 0x04) != 0
                if royal != None && p.IsEquipped(royal)
                    p.UnequipItem(royal, false, true)
                endif
                if royalCL != None && p.IsEquipped(royalCL)
                    p.UnequipItem(royalCL, false, true)
                endif
                if royalPL != None && p.IsEquipped(royalPL)
                    p.UnequipItem(royalPL, false, true)
                endif
            endif
        endif
        MainQuest.AcqSyncMultiplayerBodyAndHorns(p)
    endif

    if AcaQ_IsWitchForm.GetValue() >= 1.0
        return
    endif

    if WitchArmorsList != None && MainQuest != None && MainQuest.AcqRejectArmor(p, akBaseObject, WitchArmorsList)
        p.UnequipItem(akBaseObject, false, true)
        MainQuest.AcqExplainRestriction(akBaseObject)
    elseif WitchWeaponsList != None && WitchWeaponsList.HasForm(akBaseObject)
        p.UnequipItem(akBaseObject, false, true)
        Debug.Notification("Only in Witch Form can you wield the Skull of the Ominous King.")
    elseif WitchSpellsList != None && WitchSpellsList.HasForm(akBaseObject)
        Spell sp = akBaseObject as Spell
        if sp != None
            p.UnequipSpell(sp, 0)
            p.UnequipSpell(sp, 1)
            if MainQuest != None
                MainQuest.AcqSyncSpells(p)
            endif
        endif
        Debug.Notification("The dark art refuses your mortal form. Invoke Aspect of the Witch first.")
    endif
EndEvent

Event OnObjectUnequipped(Form akBaseObject, ObjectReference akReference)
    if akBaseObject == None || MainQuest == None
        return
    endif
    if (akBaseObject as Armor) == None || MainQuest.IsSyncArmor(akBaseObject)
        return
    endif
    int mask = (akBaseObject as Armor).GetSlotMask()
    if Math.LogicalAnd(mask, 0x0000008C) != 0
        Actor p = GetActorReference()
        if p != None
            MainQuest.AcqSyncMultiplayerBodyAndHorns(p)
        endif
    endif
EndEvent

Int gemSession
Float gemNextPress

Function AcaGemRegister()
    gemSession += 1
    gemNextPress = 0.0
    UnregisterForKey(18)
    RegisterForMenu("InventoryMenu")
    RegisterForModEvent("AcaGemEaten", "AcaGemMeal")
EndFunction

Bool Function AcaGemUnlocked()
    GlobalVariable tier = Game.GetFormFromFile(0x801, "AcalyphaWitchQuest.esp") as GlobalVariable
    Return tier && tier.GetValue() >= 1.0
EndFunction

; The selected SkyUI row receives a menu token only for a known, filled gem.
; The native side validates the actual stack a second time before removing one.
Int Function AcaGemRow()
    String menu = "InventoryMenu"
    String list = "_root.Menu_mc.inventoryLists.itemList"
    If !UI.IsMenuOpen(menu) || UI.IsTextInputEnabled() || !UI.GetBool(menu, "_root.Menu_mc.bFadedIn")
        Return 0
    EndIf
    If UI.GetInt(menu, "_root.Menu_mc.inventoryLists.currentState") != 1 || UI.GetInt(menu, list + ".selectedIndex") < 0
        Return 0
    EndIf
    If UI.GetBool(menu, list + ".disableInput") || UI.GetBool(menu, list + ".disableSelection")
        Return 0
    EndIf
    Return UI.GetInt(menu, list + ".selectedEntry.acaMeal")
EndFunction

Function AcaGemMenu(String menuName)
    If menuName != "InventoryMenu" || !AcaGemUnlocked()
        Return
    EndIf
    gemSession += 1
    Int session = gemSession
    gemNextPress = 0.0
    RegisterForKey(18)
    Utility.WaitMenuMode(0.08)
    While session == gemSession && UI.IsMenuOpen(menuName)
        Int row = AcaGemRow()
        AcaGemDraw(row % 128)
        Utility.WaitMenuMode(0.12)
    EndWhile
EndFunction

Function AcaGemClose(String menuName)
    If menuName == "InventoryMenu"
        gemSession += 1
        UnregisterForKey(18)
    EndIf
EndFunction

Event OnKeyDown(Int keyCode)
    If keyCode != 18 || !AcaGemUnlocked() || Utility.GetCurrentRealTime() < gemNextPress
        Return
    EndIf
    Int row = AcaGemRow()
    If row <= 0
        Return
    EndIf
    String entry = "_root.Menu_mc.inventoryLists.itemList.selectedEntry"
    Int id = UI.GetInt("InventoryMenu", entry + ".formId")
    SoulGem gem = Game.GetFormEx(id) as SoulGem
    If !gem || row != AcaGemRow() || Game.GetPlayer().IsDead()
        Return
    EndIf
    gemNextPress = Utility.GetCurrentRealTime() + 0.30
    gem.SendModEvent("AcaGemRequest", "", row as Float)
EndEvent

; The native callback fires only after one matching gem has left the inventory.
Function AcaGemMeal(String eventName, String strArg, Float numArg, Form sender)
    If eventName != "AcaGemEaten" || numArg <= 0.0 || numArg > 100.0 || !(sender as SoulGem)
        Return
    EndIf
    Actor p = Game.GetPlayer()
    If !p.IsDead() && AcaGemUnlocked()
        Float maximum = p.GetActorValueMax("Magicka")
        p.RestoreActorValue("Magicka", maximum * numArg / 100.0)
    EndIf
EndFunction

; Called from the unlocked inventory loop. Use and Eat have the same Activate
; mapping. Change only the existing button's localized text and layout. SkyUI
; normally rebuilds this on highlight. Also handle in-place stack changes.
Function AcaGemAction(Int award)
    String menu = "InventoryMenu"
    String entry = "_root.Menu_mc.inventoryLists.itemList.selectedEntry"
    String panel = "_root.Menu_mc.navPanel"
    String button = panel + ".button0"
    If UI.GetInt(menu, entry + ".formType") != 52
        Return
    EndIf
    String label = UI.GetString(menu, button + "._label")
    String target
    If award > 0 && (label == "$Use" || label == "Use")
        If UI.GetInt(menu, entry + ".acaMeal") <= 0
            Return
        EndIf
        target = "$Eat"
    ElseIf award <= 0 && (label == "$Eat" || label == "Eat")
        target = "$Use"
    Else
        Return
    EndIf
    UI.SetString(menu, button + ".label", target)
    If UI.GetString(menu, button + "._label") == label
        UI.InvokeString(menu, button + ".__set__label", target)
    EndIf
    UI.InvokeBool(menu, panel + ".updateButtons", True)
EndFunction

; Leave the reward preview on the card. The only action prompt is in SkyUI's
; normal bottom panel. SkyUI destroys the preview field with the menu.
Function AcaGemDraw(Int award)
    String gemMenu = "InventoryMenu"
    String gemCard = "_root.Menu_mc.itemCardFadeHolder.ItemCard_mc"
    String gemHint = gemCard + ".AcaGemEatPrompt"
    If !UI.IsMenuOpen(gemMenu)
        Return
    EndIf
    AcaGemAction(award)
    If award <= 0
        If UI.GetBool(gemMenu, gemHint + "._visible")
            UI.SetBool(gemMenu, gemHint + "._visible", False)
        EndIf
        Return
    EndIf

    If UI.GetFloat(gemMenu, gemHint + "._width") <= 0.0
        ; InvokeStringA queues work on the UI thread. Style it on the next poll.
        String[] gemArgs = new String[6]
        gemArgs[0] = "AcaGemEatPrompt"
        gemArgs[1] = "9137"
        gemArgs[2] = "28"
        gemArgs[3] = "6"
        gemArgs[4] = "228"
        gemArgs[5] = "28"
        UI.InvokeStringA(gemMenu, gemCard + ".createTextField", gemArgs)
        Return
    EndIf

    If UI.GetString(gemMenu, gemHint + ".text") != ("Restores " + award + "%")
        UI.SetBool(gemMenu, gemHint + ".selectable", False)
        UI.SetBool(gemMenu, gemHint + ".embedFonts", True)
        UI.SetBool(gemMenu, gemHint + ".html", True)
        String gemHtml = "<font face=\"$EverywhereMediumFont\" size=\"19\" color=\"#FFFFFF\">Restores </font>"
        gemHtml += "<font face=\"$EverywhereMediumFont\" size=\"19\" color=\"#C8B5ED\">" + award + "%</font>"
        UI.SetString(gemMenu, gemHint + ".htmlText", gemHtml)
    EndIf
    If !UI.GetBool(gemMenu, gemHint + "._visible")
        UI.SetBool(gemMenu, gemHint + "._visible", True)
    EndIf
EndFunction

; Catch a tome read in either form, even before the first quest reward.
Event OnSpellLearned(Spell akSpell)
    if MainQuest != None && akSpell != None && WitchSpellsList != None && WitchSpellsList.HasForm(akSpell)
        MainQuest.AcqSyncSpells(GetActorReference())
    endif
EndEvent
