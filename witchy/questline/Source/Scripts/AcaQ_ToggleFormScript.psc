Scriptname AcaQ_ToggleFormScript extends ActiveMagicEffect

AcaQ_QuestScript Property MainQuest Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
    if MainQuest != None && akTarget == Game.GetPlayer()
        MainQuest.ToggleWitchForm(akTarget)
    endif
EndEvent
