Scriptname AcaQ_Act2ReliquaryScript extends ObjectReference

AcaQ_QuestScript Property MainQuest Auto

Event OnActivate(ObjectReference akActionRef)
    if MainQuest != None && akActionRef == Game.GetPlayer()
        MainQuest.TriggerAct2Reliquary(akActionRef as Actor)
    endif
EndEvent
