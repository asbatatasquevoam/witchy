Scriptname ReferenceAlias extends Alias native

Function Clear() native
Function ForceRefTo(ObjectReference akNewRef) native
ObjectReference Function GetReference() native
Actor Function GetActorReference() native
ObjectReference Function GetRef()
    return GetReference()
EndFunction
Actor Function GetActorRef()
    return GetActorReference()
EndFunction

Event OnPlayerLoadGame()
EndEvent

Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
EndEvent

Event OnObjectUnequipped(Form akBaseObject, ObjectReference akReference)
EndEvent

Event OnRaceSwitchComplete()
EndEvent
