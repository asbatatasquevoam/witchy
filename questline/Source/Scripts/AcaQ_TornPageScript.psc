Scriptname AcaQ_TornPageScript extends ObjectReference

AcaQ_QuestScript Property MainQuest Auto

Event OnRead()
    if MainQuest != None && MainQuest.GetStage() < 10
        MainQuest.SetStage(10)
        MainQuest.SetObjectiveDisplayed(10, true)
    endif
EndEvent
