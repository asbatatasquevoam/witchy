Scriptname AcaQ_DevourSoulGemScript extends ActiveMagicEffect

AcaQ_QuestScript Property MainQuest Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
    if MainQuest != None && akTarget == Game.GetPlayer()
        MainQuest.OpenDevourSoulGemMenu(akTarget)
    endif
EndEvent
