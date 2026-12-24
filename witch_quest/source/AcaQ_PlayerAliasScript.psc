Scriptname AcaQ_PlayerAliasScript extends ReferenceAlias

AcaQ_QuestScript Property MainQuest Auto
GlobalVariable Property AcaQ_IsWitchForm Auto
FormList Property WitchArmorsList Auto
FormList Property WitchSpellsList Auto
FormList Property WitchWeaponsList Auto

Event OnInit()
    RegisterForMenu("RaceSexMenu")
    Actor p = GetActorReference()
    if MainQuest != None && p != None
        MainQuest.EnforceNormalFormLoadCheck(p)
    endif
EndEvent

Event OnPlayerLoadGame()
    RegisterForMenu("RaceSexMenu")
    Actor p = GetActorReference()
    if MainQuest != None && p != None
        MainQuest.EnforceNormalFormLoadCheck(p)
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

Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
    if akBaseObject == None || AcaQ_IsWitchForm == None
        return
    endif
    if AcaQ_IsWitchForm.GetValue() >= 1.0
        return
    endif

    Actor p = GetActorReference()
    if p == None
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
