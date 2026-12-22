Scriptname AcalyphaHairSwitch extends ReferenceAlias

; The alias is forced to PlayerRef. No NPC or player records are overridden.
; Keep references in sync on upgrades, load-order changes and save loads.
Form WitchCloak
Form WitchFur
Form ShearlingFur
Form LegacyWitch
Form LegacyRobe
Form LegacyHoodless

HeadPart Close1
HeadPart Close2
HeadPart Close3
HeadPart Draped1
HeadPart Draped2
HeadPart Draped3
Int Retries

Event OnInit()
    Initialize()
EndEvent

Event OnPlayerLoadGame()
    Initialize()
EndEvent

Function Initialize()
    RegisterForMenu("RaceSex Menu")
    RegisterForMenu("InventoryMenu")
    String appearance = "AcalyphaAppearance.esp"
    String gear = "AcalyphaItems.esp"
    Close1 = Game.GetFormFromFile(0x815, appearance) as HeadPart
    Close2 = Game.GetFormFromFile(0x818, appearance) as HeadPart
    Close3 = Game.GetFormFromFile(0x81B, appearance) as HeadPart
    Draped1 = Game.GetFormFromFile(0x885, appearance) as HeadPart
    Draped2 = Game.GetFormFromFile(0x888, appearance) as HeadPart
    Draped3 = Game.GetFormFromFile(0x88B, appearance) as HeadPart
    If Game.IsPluginInstalled(gear)
        WitchCloak = Game.GetFormFromFile(0x1101, gear)
        WitchFur = Game.GetFormFromFile(0x1109, gear)
        ShearlingFur = Game.GetFormFromFile(0x110A, gear)
        LegacyWitch = Game.GetFormFromFile(0x1102, gear)
        LegacyRobe = Game.GetFormFromFile(0x1104, gear)
        LegacyHoodless = Game.GetFormFromFile(0x1101, gear)
    Else
        WitchCloak = None
        WitchFur = None
        ShearlingFur = None
        LegacyWitch = None
        LegacyRobe = None
        LegacyHoodless = None
    EndIf
    Schedule(0.75)
EndFunction

Bool Function Relevant(Form item)
    If !item
        Return False
    EndIf
    Return item == WitchCloak || item == WitchFur || item == ShearlingFur || item == LegacyWitch || item == LegacyRobe || item == LegacyHoodless
EndFunction

Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
    If Relevant(akBaseObject)
        Schedule(0.25)
    EndIf
EndEvent

Event OnObjectUnequipped(Form akBaseObject, ObjectReference akReference)
    If Relevant(akBaseObject)
        Schedule(0.25)
    EndIf
EndEvent

Event OnRaceSwitchComplete()
    Schedule(0.75)
EndEvent

Event OnMenuClose(String menuName)
    If menuName == "RaceSex Menu"
        Schedule(0.55)
    ElseIf menuName == "InventoryMenu"
        Schedule(0.2)
    EndIf
EndEvent

; A single delayed read sees the final outfit after rapid item swaps.
Function Schedule(Float delay)
    Retries = 6
    UnregisterForUpdate()
    RegisterForSingleUpdate(delay)
EndFunction

Function RetryLater()
    If Retries > 0
        Retries -= 1
        RegisterForSingleUpdate(0.75)
    EndIf
EndFunction

Bool Function Wearing(Actor wearer, Form item)
    Return item && wearer.IsEquipped(item)
EndFunction

Bool Function NeedsDrape(Actor wearer)
    Return Wearing(wearer, WitchCloak) || Wearing(wearer, WitchFur) || Wearing(wearer, ShearlingFur) || Wearing(wearer, LegacyWitch) || Wearing(wearer, LegacyRobe) || Wearing(wearer, LegacyHoodless)
EndFunction

HeadPart Function CurrentHair(ActorBase base)
    Int slot = base.GetIndexOfHeadPartByType(3)
    If slot < 0
        Return None
    EndIf
    HeadPart part = base.GetNthHeadPart(slot)
    ; Respect transformations which temporarily replace the actor's head.
    If base.GetNumOverlayHeadParts() > 0
        Int overlaySlot = base.GetIndexOfOverlayHeadPartByType(3)
        If overlaySlot < 0 || base.GetNthOverlayHeadPart(overlaySlot) != part
            Return None
        EndIf
    EndIf
    Return part
EndFunction

Event OnUpdate()
    Actor wearer = Game.GetPlayer()
    If !wearer || !wearer.Is3DLoaded() || Utility.IsInMenuMode() || UI.IsMenuOpen("RaceSex Menu") || UI.IsMenuOpen("InventoryMenu")
        RetryLater()
        Return
    EndIf
    If GetReference() != wearer || wearer.IsDead()
        Return
    EndIf
    ActorBase base = wearer.GetBaseObject() as ActorBase
    If !base
        RetryLater()
        Return
    EndIf
    HeadPart current = CurrentHair(base)
    If !current
        Return
    EndIf
    HeadPart close
    HeadPart draped
    If current == Close1 || current == Draped1
        close = Close1
        draped = Draped1
    ElseIf current == Close2 || current == Draped2
        close = Close2
        draped = Draped2
    ElseIf current == Close3 || current == Draped3
        close = Close3
        draped = Draped3
    Else
        Return
    EndIf
    If !close || !draped
        Return
    EndIf
    HeadPart target = close
    If NeedsDrape(wearer)
        target = draped
    EndIf
    If target != current && CurrentHair(base) == current && !Utility.IsInMenuMode() && !UI.IsMenuOpen("RaceSex Menu")
        wearer.ChangeHeadPart(target)
        Game.UpdateHairColor()
    EndIf
EndEvent
