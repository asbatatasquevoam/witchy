Scriptname AcaQ_Act1CircleScript extends ObjectReference

AcaQ_QuestScript Property MainQuest Auto

Event OnActivate(ObjectReference akActionRef)
    if MainQuest != None && akActionRef == Game.GetPlayer()
        MainQuest.TriggerAct1Ritual(akActionRef as Actor)
    endif
EndEvent
