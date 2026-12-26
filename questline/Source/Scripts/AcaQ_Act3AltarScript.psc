Scriptname AcaQ_Act3AltarScript extends ObjectReference

AcaQ_QuestScript Property MainQuest Auto

Event OnActivate(ObjectReference akActionRef)
    if MainQuest != None && akActionRef == Game.GetPlayer()
        MainQuest.TriggerAct3Altar(akActionRef as Actor)
    endif
EndEvent
