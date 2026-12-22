Scriptname AcalyphaTeachSpells extends ObjectReference

Spell Property PrismaticBeam Auto
Spell Property UmbralMass Auto
Spell Property Stranglehold Auto

; The local form IDs identify these spells even when an older save has
; missing or outdated property values. Normal VMAD bindings are a fallback.
Spell Function ResolveSpell(Int localID, Spell boundSpell)
    Spell result = Game.GetFormFromFile(localID, "AcalyphaGear.esp") as Spell
    If result
        Return result
    EndIf
    Return boundSpell
EndFunction

Bool Function Teach(Actor reader, Spell lesson)
    If !lesson
        Return False
    EndIf
    If reader.HasSpell(lesson)
        Return True
    EndIf
    Return reader.AddSpell(lesson, True)
EndFunction

Event OnRead()
    Actor reader = Game.GetPlayer()
    If !reader
        Return
    EndIf

    ; Never rely on the book reference being loaded before teaching.
    Bool firstKnown = Teach(reader, ResolveSpell(0x881, PrismaticBeam))
    Bool secondKnown = Teach(reader, ResolveSpell(0x882, UmbralMass))
    Bool thirdKnown = Teach(reader, ResolveSpell(0x883, Stranglehold))
    If !firstKnown || !secondKnown || !thirdKnown
        ; Preserve the book if any spell was unavailable.
        Return
    EndIf

    ; A short vanilla wait defers removal until paused menus have closed.
    Utility.Wait(0.15)
    Form tome = Game.GetFormFromFile(0x8E0, "AcalyphaGear.esp")
    If !tome
        tome = GetBaseObject()
    EndIf
    If !tome
        Return
    EndIf

    ; If the reader left this book in the world, collect that reference.
    ; Don't use a different inventory copy if the transfer failed.
    If Is3DLoaded() && GetParentCell() && reader.GetItemCount(Self) == 0
        Int before = reader.GetItemCount(tome)
        reader.AddItem(Self, 1, True)
        Utility.Wait(0.15)
        If reader.GetItemCount(tome) <= before
            Return
        EndIf
    EndIf
    If reader.GetItemCount(tome) > 0
        reader.RemoveItem(tome, 1, True)
    EndIf
EndEvent
