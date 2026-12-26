Scriptname AcaQ_QuestScript extends Quest

GlobalVariable Property AcaQ_UnlockTier Auto
GlobalVariable Property AcaQ_IsWitchForm Auto
GlobalVariable Property AcaQ_HungerValue Auto

Armor Property WitchSkin Auto
Race Property WitchRace Auto
HeadPart Property WitchFace Auto
HeadPart Property WitchMouth Auto
HeadPart Property WitchEyes Auto
HeadPart Property WitchBrows Auto
HeadPart Property WitchHair Auto
HeadPart Property WitchNoBeard Auto
HeadPart Property WitchNoScar Auto
TextureSet Property WitchHeadTex Auto
ColorForm Property WitchHairColor Auto
ColorForm Property WitchSkinColor Auto
ColorForm Property SavedOrigSkinColor Auto
ColorForm Property VampirePaleColor Auto
HeadPart Property VampireEyesRedF Auto
HeadPart Property VampireEyesRedM Auto

Spell Property AspectToggleSpell Auto
Spell Property DevourSoulGemSpell Auto
Message Property DevourSoulGemMenu Auto
Spell Property HungerAbStage0 Auto
Spell Property HungerAbStage2 Auto
Spell Property HungerAbStage3 Auto
Spell Property HungerAbStage4 Auto

FormList Property WitchArmorsList Auto
FormList Property WitchSpellsList Auto
FormList Property WitchWeaponsList Auto

Form Property BurstExplosion Auto
EffectShader Property VortexShader Auto

Armor Property RewardWitchOutfit Auto
Armor Property RewardShearlingOutfit Auto
Armor Property RewardRoyalOutfit Auto
Weapon Property RewardStaff Auto

Spell Property SpellStranglehold Auto
Spell Property SpellUmbralMass Auto
Spell Property SpellPrismaticBeam Auto

Book Property Book1Grimoire Auto
Book Property Book2Ledger Auto
Book Property Book3Chronicle Auto

bool bSavedOriginal = false
bool bSavedRaceSex = false
bool bSavedFaceDetails = false
bool bSavedSkinTint0 = false
bool bBusy = false
bool bWasVampire = false
bool bClearedSkinForThirdPartyBeast = false
bool bInitHungerTime = false
bool bInitNecks = false
bool bInitObservedRace = false

Race OrigRace
Race OrigMortalRace
Race LastObservedRace
int OrigSex = 1
float OrigWeight = 0.0
Armor OrigSkin
TextureSet OrigHeadTex
ColorForm OrigHairColor
int OrigSkinRGBInt = -1
int OrigSkinTint0 = 0
HeadPart OrigFace
HeadPart OrigMouth
HeadPart OrigEyes
HeadPart OrigBrows
HeadPart OrigHair
HeadPart OrigScar
HeadPart[] OrigHeadParts
int OrigHeadPartCount = 0
float[] OrigMorphs
int[] OrigPresets

float LastHungerGameDays = 0.0
int LastNecksBitten = 0
int LastHungerStage = -1
float LastFoodMsgRealTime = -100.0
float LastSurvHunger = -1.0

; ---------------------------------------------------------------------------
; Form hydration & safe fallbacks (ensures existing saves always work)
; ---------------------------------------------------------------------------
Function EnsureForms()
    if WitchRace == None
        WitchRace = Game.GetFormFromFile(0x00013746, "Skyrim.esm") as Race
    endif
    if WitchSkin == None
        WitchSkin = Game.GetFormFromFile(0x000823, "AcalyphaAppearance.esp") as Armor
    endif
    if WitchFace == None
        WitchFace = Game.GetFormFromFile(0x000810, "AcalyphaAppearance.esp") as HeadPart
    endif
    if WitchMouth == None
        WitchMouth = Game.GetFormFromFile(0x000811, "AcalyphaAppearance.esp") as HeadPart
    endif
    if WitchEyes == None
        WitchEyes = Game.GetFormFromFile(0x000812, "AcalyphaAppearance.esp") as HeadPart
    endif
    if WitchBrows == None
        WitchBrows = Game.GetFormFromFile(0x000814, "AcalyphaAppearance.esp") as HeadPart
    endif
    HeadPart targetHair = Game.GetFormFromFile(0x00081B, "AcalyphaAppearance.esp") as HeadPart ; AcaPl_Hair3_HP (Witch.jslot default)
    if targetHair != None
        WitchHair = targetHair
    elseif WitchHair == None
        WitchHair = Game.GetFormFromFile(0x000815, "AcalyphaAppearance.esp") as HeadPart
    endif
    if WitchHeadTex == None
        WitchHeadTex = Game.GetFormFromFile(0x000803, "AcalyphaAppearance.esp") as TextureSet
    endif
    ColorForm targetHairCol = Game.GetFormFromFile(0x000808, "AcalyphaWitchQuest.esp") as ColorForm ; AcaQ_WitchHairColor (#000000 jet black)
    if targetHairCol != None
        WitchHairColor = targetHairCol
    else
        ColorForm blackFallback = Game.GetFormFromFile(0x000F7565, "Skyrim.esm") as ColorForm ; HairColor12BlackTrue
        if blackFallback != None
            WitchHairColor = blackFallback
        elseif WitchHairColor == None
            WitchHairColor = Game.GetFormFromFile(0x000A042E, "Skyrim.esm") as ColorForm
        endif
    endif
    if WitchNoBeard == None
        WitchNoBeard = Game.GetFormFromFile(0x000F5009, "Skyrim.esm") as HeadPart
    endif
    if WitchNoScar == None
        WitchNoScar = Game.GetFormFromFile(0x000EC1B2, "Skyrim.esm") as HeadPart
    endif
    if WitchSkinColor == None
        WitchSkinColor = Game.GetFormFromFile(0x000806, "AcalyphaWitchQuest.esp") as ColorForm
    endif
    if SavedOrigSkinColor == None
        SavedOrigSkinColor = Game.GetFormFromFile(0x000807, "AcalyphaWitchQuest.esp") as ColorForm
    endif
    if VampirePaleColor == None
        VampirePaleColor = Game.GetFormFromFile(0x000809, "AcalyphaWitchQuest.esp") as ColorForm
    endif
    if VampireEyesRedF == None
        VampireEyesRedF = Game.GetFormFromFile(0x000861, "AcalyphaWitchQuest.esp") as HeadPart
    endif
    if VampireEyesRedM == None
        VampireEyesRedM = Game.GetFormFromFile(0x000862, "AcalyphaWitchQuest.esp") as HeadPart
    endif
    if AcaQ_HungerValue == None
        AcaQ_HungerValue = Game.GetFormFromFile(0x00080A, "AcalyphaWitchQuest.esp") as GlobalVariable
    endif
    if DevourSoulGemSpell == None
        DevourSoulGemSpell = Game.GetFormFromFile(0x000813, "AcalyphaWitchQuest.esp") as Spell
    endif
    if DevourSoulGemMenu == None
        DevourSoulGemMenu = Game.GetFormFromFile(0x000870, "AcalyphaWitchQuest.esp") as Message
    endif
    if HungerAbStage0 == None
        HungerAbStage0 = Game.GetFormFromFile(0x000818, "AcalyphaWitchQuest.esp") as Spell
    endif
    if HungerAbStage2 == None
        HungerAbStage2 = Game.GetFormFromFile(0x000819, "AcalyphaWitchQuest.esp") as Spell
    endif
    if HungerAbStage3 == None
        HungerAbStage3 = Game.GetFormFromFile(0x00081A, "AcalyphaWitchQuest.esp") as Spell
    endif
    if HungerAbStage4 == None
        HungerAbStage4 = Game.GetFormFromFile(0x00081B, "AcalyphaWitchQuest.esp") as Spell
    endif
EndFunction

; ---------------------------------------------------------------------------
; Vampire / Race / Beast-Form Helpers
; ---------------------------------------------------------------------------
bool Function IsBeastOrNonNPCRace(Actor akPlayer)
    if akPlayer == None
        return false
    endif
    Race r = akPlayer.GetRace()
    if r == None
        return false
    endif
    Race ww = Game.GetFormFromFile(0x000CDD84, "Skyrim.esm") as Race
    Race vl = Game.GetFormFromFile(0x0200283A, "Dawnguard.esm") as Race
    if r == ww || r == vl
        return true
    endif
    Keyword kwNpc = Game.GetFormFromFile(0x00013794, "Skyrim.esm") as Keyword ; ActorTypeNPC
    if kwNpc != None && !r.HasKeyword(kwNpc)
        return true
    endif
    return false
EndFunction

bool Function IsPlayerVampire(Actor akPlayer)
    if akPlayer == None
        return false
    endif
    GlobalVariable gvVamp = Game.GetFormFromFile(0x000ED06D, "Skyrim.esm") as GlobalVariable ; PlayerIsVampire
    if gvVamp != None && gvVamp.GetValue() >= 1.0
        return true
    endif
    Keyword kwVamp = Game.GetFormFromFile(0x000A82BB, "Skyrim.esm") as Keyword ; Vampire
    if kwVamp != None
        if akPlayer.HasKeyword(kwVamp)
            return true
        endif
        Race r = akPlayer.GetRace()
        if r != None && r.HasKeyword(kwVamp)
            return true
        endif
    endif
    return false
EndFunction

bool Function IsVampireEyeHeadPart(HeadPart akEye)
    if akEye == None
        return false
    endif
    if akEye == VampireEyesRedF || akEye == VampireEyesRedM || akEye == WitchEyes
        return true
    endif
    if akEye == (Game.GetFormFromFile(0x0007291E, "Skyrim.esm") as HeadPart) ; FemaleEyesHumanVampire
        return true
    endif
    if akEye == (Game.GetFormFromFile(0x000E7AEB, "Skyrim.esm") as HeadPart) ; MaleEyesHumanVampire
        return true
    endif
    if akEye == (Game.GetFormFromFile(0x00006F90, "Dawnguard.esm") as HeadPart) ; FemaleEyesHumanVampire01
        return true
    endif
    if akEye == (Game.GetFormFromFile(0x00006F88, "Dawnguard.esm") as HeadPart) ; MaleEyesHumanVampire01
        return true
    endif
    if akEye == (Game.GetFormFromFile(0x0000D6D4, "Dawnguard.esm") as HeadPart) ; FemaleEyesHumanVampire01Nord
        return true
    endif
    if akEye == (Game.GetFormFromFile(0x0000D6D3, "Dawnguard.esm") as HeadPart) ; FemaleEyesHumanVampireNord
        return true
    endif
    if akEye == (Game.GetFormFromFile(0x0000D6D6, "Dawnguard.esm") as HeadPart) ; MaleEyesHumanVampire01Nord
        return true
    endif
    if akEye == (Game.GetFormFromFile(0x0000D6D5, "Dawnguard.esm") as HeadPart) ; MaleEyesHumanVampireNord
        return true
    endif
    return false
EndFunction

Race Function GetVampireRaceFor(Race akRace)
    if akRace == None
        return Game.GetFormFromFile(0x00088794, "Skyrim.esm") as Race ; NordRaceVampire
    endif
    Keyword kwVamp = Game.GetFormFromFile(0x000A82BB, "Skyrim.esm") as Keyword
    if kwVamp != None && akRace.HasKeyword(kwVamp)
        return akRace
    endif
    if akRace == (Game.GetFormFromFile(0x00013746, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00088794, "Skyrim.esm") as Race ; Nord
    elseif akRace == (Game.GetFormFromFile(0x00013741, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x0008883C, "Skyrim.esm") as Race ; Breton
    elseif akRace == (Game.GetFormFromFile(0x00013742, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x0008883D, "Skyrim.esm") as Race ; DarkElf
    elseif akRace == (Game.GetFormFromFile(0x00013743, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00088840, "Skyrim.esm") as Race ; HighElf
    elseif akRace == (Game.GetFormFromFile(0x00013744, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00088844, "Skyrim.esm") as Race ; Imperial
    elseif akRace == (Game.GetFormFromFile(0x00013745, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00088845, "Skyrim.esm") as Race ; Khajiit
    elseif akRace == (Game.GetFormFromFile(0x00013747, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x000A82B9, "Skyrim.esm") as Race ; Orc
    elseif akRace == (Game.GetFormFromFile(0x00013748, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00088846, "Skyrim.esm") as Race ; Redguard
    elseif akRace == (Game.GetFormFromFile(0x00013749, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00088884, "Skyrim.esm") as Race ; WoodElf
    elseif akRace == (Game.GetFormFromFile(0x00013740, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x0008883A, "Skyrim.esm") as Race ; Argonian
    endif
    return Game.GetFormFromFile(0x00088794, "Skyrim.esm") as Race
EndFunction

Race Function GetMortalRaceFor(Race akRace)
    if akRace == None
        return Game.GetFormFromFile(0x00013746, "Skyrim.esm") as Race
    endif
    if akRace == (Game.GetFormFromFile(0x00088794, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00013746, "Skyrim.esm") as Race ; Nord
    elseif akRace == (Game.GetFormFromFile(0x0008883C, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00013741, "Skyrim.esm") as Race ; Breton
    elseif akRace == (Game.GetFormFromFile(0x0008883D, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00013742, "Skyrim.esm") as Race ; DarkElf
    elseif akRace == (Game.GetFormFromFile(0x00088840, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00013743, "Skyrim.esm") as Race ; HighElf
    elseif akRace == (Game.GetFormFromFile(0x00088844, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00013744, "Skyrim.esm") as Race ; Imperial
    elseif akRace == (Game.GetFormFromFile(0x00088845, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00013745, "Skyrim.esm") as Race ; Khajiit
    elseif akRace == (Game.GetFormFromFile(0x000A82B9, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00013747, "Skyrim.esm") as Race ; Orc
    elseif akRace == (Game.GetFormFromFile(0x00088846, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00013748, "Skyrim.esm") as Race ; Redguard
    elseif akRace == (Game.GetFormFromFile(0x00088884, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00013749, "Skyrim.esm") as Race ; WoodElf
    elseif akRace == (Game.GetFormFromFile(0x0008883A, "Skyrim.esm") as Race)
        return Game.GetFormFromFile(0x00013740, "Skyrim.esm") as Race ; Argonian
    endif
    return akRace
EndFunction

int Function ComputeVampirePaleARGB()
    int baseTint = -2896451 ; 0xFFD3CDBD (Witch - Human.jslot default)
    if bSavedSkinTint0 && OrigSkinTint0 != 0
        baseTint = OrigSkinTint0
    endif
    int origR = ColorComponent.GetRed(baseTint)
    int origG = ColorComponent.GetGreen(baseTint)
    int origB = ColorComponent.GetBlue(baseTint)
    ; Blend 40% toward cool alabaster (236, 240, 246)
    int r = (origR * 60 + 236 * 40) / 100
    int g = (origG * 60 + 240 * 40) / 100
    int b = (origB * 60 + 246 * 40) / 100
    return -16777216 + (r * 65536) + (g * 256) + b
EndFunction

Function ApplyNativeSkinTone(Actor akPlayer, int aiARGB)
    if akPlayer == None
        return
    endif
    ; Purge any PO3_SKINTINT (BSLightingShaderMaterialFacegenTint) so RaceSexMenu never CTDs
    PO3_SKSEFunctions.ResetActor3D(akPlayer, "PO3_SKINTINT")
    Game.SetTintMaskColor(aiARGB, 6, 0)
    if Game.GetNumTintMasks() > 0 && Game.GetNthTintMaskType(0) == 6
        Game.SetNthTintMaskColor(0, aiARGB)
    endif
EndFunction

bool Function IsDawnguardVampireHead(HeadPart akHead)
    if akHead == None
        return false
    endif
    if akHead == (Game.GetFormFromFile(0x00006F97, "Dawnguard.esm") as HeadPart) ; FemaleHeadNordVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F8A, "Dawnguard.esm") as HeadPart) ; MaleHeadNordVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F93, "Dawnguard.esm") as HeadPart) ; FemaleHeadBretonVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F8D, "Dawnguard.esm") as HeadPart) ; MaleHeadBretonVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F92, "Dawnguard.esm") as HeadPart) ; FemaleHeadDarkElfVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F84, "Dawnguard.esm") as HeadPart) ; MaleHeadDarkElfVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F95, "Dawnguard.esm") as HeadPart) ; FemaleHeadHighElfVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F8C, "Dawnguard.esm") as HeadPart) ; MaleHeadHighElfVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F96, "Dawnguard.esm") as HeadPart) ; FemaleHeadImperialVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F8B, "Dawnguard.esm") as HeadPart) ; MaleHeadImperialVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F9B, "Dawnguard.esm") as HeadPart) ; FemaleHeadOrcVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F9A, "Dawnguard.esm") as HeadPart) ; MaleHeadOrcVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F98, "Dawnguard.esm") as HeadPart) ; FemaleHeadRedguardVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F8E, "Dawnguard.esm") as HeadPart) ; MaleHeadRedguardVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F99, "Dawnguard.esm") as HeadPart) ; FemaleHeadWoodElfVampire
        return true
    elseif akHead == (Game.GetFormFromFile(0x00006F8F, "Dawnguard.esm") as HeadPart) ; MaleHeadWoodElfVampire
        return true
    endif
    return false
EndFunction

Function ReplaceOneHead(Actor akPlayer, int aiFormID, string asFile, HeadPart akNewFace)
    HeadPart oldHp = Game.GetFormFromFile(aiFormID, asFile) as HeadPart
    if oldHp != None && oldHp != akNewFace
        akPlayer.ReplaceHeadPart(oldHp, akNewFace)
    endif
EndFunction

Function ReplaceAllVampireAndVanillaHeads(Actor akPlayer, HeadPart akNewFace)
    if akPlayer == None || akNewFace == None
        return
    endif
    ; All 16 Dawnguard *Head*Vampire HDPTs
    ReplaceOneHead(akPlayer, 0x00006F84, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F8A, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F8B, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F8C, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F8D, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F8E, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F8F, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F92, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F93, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F95, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F96, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F97, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F98, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F99, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F9A, "Dawnguard.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00006F9B, "Dawnguard.esm", akNewFace)
    ; Vanilla Nord faces
    ReplaceOneHead(akPlayer, 0x00051623, "Skyrim.esm", akNewFace)
    ReplaceOneHead(akPlayer, 0x00051624, "Skyrim.esm", akNewFace)
EndFunction

Function EnsureHumanSkinIfHumanPreset(Actor akPlayer)
    if akPlayer == None || AcaQ_IsWitchForm.GetValue() >= 1.0 || IsBeastOrNonNPCRace(akPlayer)
        return
    endif
    ActorBase kBase = akPlayer.GetActorBase()
    if kBase == None
        return
    endif
    HeadPart humanHead = Game.GetFormFromFile(0x0008B0, "AcalyphaAppearance.esp") as HeadPart ; AcaPl_HeadHuman_HP
    if humanHead == None
        return
    endif
    bool isHumanFace = false
    int hpCount = kBase.GetNumHeadParts()
    int i = 0
    while i < hpCount
        if kBase.GetNthHeadPart(i) == humanHead
            isHumanFace = true
        endif
        i += 1
    endwhile
    if isHumanFace && WitchSkin != None && kBase.GetSkin() == WitchSkin
        Armor humanSkin = Game.GetFormFromFile(0x0008B6, "AcalyphaAppearance.esp") as Armor ; AcaPl_HumanSkin_ARMO
        if humanSkin != None
            kBase.SetSkin(humanSkin)
            OrigSkin = humanSkin
        endif
    endif
EndFunction

Function ReplaceVanillaVampireEyes(Actor akPlayer, HeadPart akNewEyes)
    if akPlayer == None || akNewEyes == None
        return
    endif
    HeadPart oldHp = Game.GetFormFromFile(0x0007291E, "Skyrim.esm") as HeadPart ; FemaleEyesHumanVampire
    if oldHp != None && oldHp != akNewEyes
        akPlayer.ReplaceHeadPart(oldHp, akNewEyes)
    endif
    oldHp = Game.GetFormFromFile(0x000E7AEB, "Skyrim.esm") as HeadPart ; MaleEyesHumanVampire
    if oldHp != None && oldHp != akNewEyes
        akPlayer.ReplaceHeadPart(oldHp, akNewEyes)
    endif
    oldHp = Game.GetFormFromFile(0x00006F90, "Dawnguard.esm") as HeadPart ; FemaleEyesHumanVampire01
    if oldHp != None && oldHp != akNewEyes
        akPlayer.ReplaceHeadPart(oldHp, akNewEyes)
    endif
    oldHp = Game.GetFormFromFile(0x00006F88, "Dawnguard.esm") as HeadPart ; MaleEyesHumanVampire01
    if oldHp != None && oldHp != akNewEyes
        akPlayer.ReplaceHeadPart(oldHp, akNewEyes)
    endif
    oldHp = Game.GetFormFromFile(0x0000D6D4, "Dawnguard.esm") as HeadPart ; FemaleEyesHumanVampire01Nord
    if oldHp != None && oldHp != akNewEyes
        akPlayer.ReplaceHeadPart(oldHp, akNewEyes)
    endif
    oldHp = Game.GetFormFromFile(0x0000D6D3, "Dawnguard.esm") as HeadPart ; FemaleEyesHumanVampireNord
    if oldHp != None && oldHp != akNewEyes
        akPlayer.ReplaceHeadPart(oldHp, akNewEyes)
    endif
    oldHp = Game.GetFormFromFile(0x0000D6D6, "Dawnguard.esm") as HeadPart ; MaleEyesHumanVampire01Nord
    if oldHp != None && oldHp != akNewEyes
        akPlayer.ReplaceHeadPart(oldHp, akNewEyes)
    endif
    oldHp = Game.GetFormFromFile(0x0000D6D5, "Dawnguard.esm") as HeadPart ; MaleEyesHumanVampireNord
    if oldHp != None && oldHp != akNewEyes
        akPlayer.ReplaceHeadPart(oldHp, akNewEyes)
    endif
EndFunction

Function ReplaceBeastAndDefaultMouths(Actor akPlayer, HeadPart akNewMouth)
    if akPlayer == None || akNewMouth == None
        return
    endif

    HeadPart oldHp = Game.GetFormFromFile(0x0005150C, "Skyrim.esm") as HeadPart ; MaleMouthArgonian
    if oldHp != None && oldHp != akNewMouth
        akPlayer.ReplaceHeadPart(oldHp, akNewMouth)
    endif
    oldHp = Game.GetFormFromFile(0x0009250D, "Skyrim.esm") as HeadPart ; FemaleMouthArgonian
    if oldHp != None && oldHp != akNewMouth
        akPlayer.ReplaceHeadPart(oldHp, akNewMouth)
    endif
    oldHp = Game.GetFormFromFile(0x0005150D, "Skyrim.esm") as HeadPart ; MaleMouthKhajiit
    if oldHp != None && oldHp != akNewMouth
        akPlayer.ReplaceHeadPart(oldHp, akNewMouth)
    endif
    oldHp = Game.GetFormFromFile(0x000511A8, "Skyrim.esm") as HeadPart ; FemaleMouthKhajiit
    if oldHp != None && oldHp != akNewMouth
        akPlayer.ReplaceHeadPart(oldHp, akNewMouth)
    endif
    oldHp = Game.GetFormFromFile(0x0007A600, "Skyrim.esm") as HeadPart ; MaleMouthOrc1
    if oldHp != None && oldHp != akNewMouth
        akPlayer.ReplaceHeadPart(oldHp, akNewMouth)
    endif
    oldHp = Game.GetFormFromFile(0x00095495, "Skyrim.esm") as HeadPart ; FemaleMouthOrc
    if oldHp != None && oldHp != akNewMouth
        akPlayer.ReplaceHeadPart(oldHp, akNewMouth)
    endif
    oldHp = Game.GetFormFromFile(0x00051631, "Skyrim.esm") as HeadPart ; MaleMouthHumanoidDefault
    if oldHp != None && oldHp != akNewMouth
        akPlayer.ReplaceHeadPart(oldHp, akNewMouth)
    endif
    oldHp = Game.GetFormFromFile(0x0005150F, "Skyrim.esm") as HeadPart ; FemaleMouthHumanoidDefault
    if oldHp != None && oldHp != akNewMouth
        akPlayer.ReplaceHeadPart(oldHp, akNewMouth)
    endif
EndFunction

; ---------------------------------------------------------------------------
; Appearance Snapshot & Restoration
; ---------------------------------------------------------------------------
Function SaveOriginalAppearance(Actor akPlayer, bool abForceRefresh = false)
    if akPlayer == None
        return
    endif
    EnsureForms()

    if AcaQ_IsWitchForm.GetValue() >= 1.0 || IsBeastOrNonNPCRace(akPlayer)
        return
    endif

    ActorBase kBase = akPlayer.GetActorBase()
    if kBase == None
        return
    endif

    bool isVamp = IsPlayerVampire(akPlayer)

    if !bSavedRaceSex || abForceRefresh
        OrigRace = akPlayer.GetRace()
        OrigMortalRace = GetMortalRaceFor(OrigRace)
        OrigSex = kBase.GetSex()
        OrigWeight = kBase.GetWeight()
        bSavedRaceSex = true
    endif

    if !bSavedFaceDetails || abForceRefresh
        OrigHeadTex = kBase.GetFaceTextureSet()
        OrigMorphs = new float[18]
        int m = 0
        while m < 18
            OrigMorphs[m] = kBase.GetFaceMorph(m)
            m += 1
        endwhile

        OrigPresets = new int[4]
        int pr = 0
        while pr < 4
            OrigPresets[pr] = kBase.GetFacePreset(pr)
            pr += 1
        endwhile

        if !isVamp
            int[] rgb = PO3_SKSEFunctions.GetSkinRGB(akPlayer)
            if rgb.Length >= 3
                OrigSkinRGBInt = (rgb[0] * 65536) + (rgb[1] * 256) + rgb[2]
            endif
        endif
        if (!bSavedSkinTint0 || (abForceRefresh && !isVamp))
            if Game.GetNumTintsByType(6) > 0
                OrigSkinTint0 = Game.GetTintMaskColor(6, 0)
                bSavedSkinTint0 = true
            elseif Game.GetNumTintMasks() > 0
                OrigSkinTint0 = Game.GetNthTintMaskColor(0)
                bSavedSkinTint0 = true
            endif
        endif
        bSavedFaceDetails = true
    endif

    if bSavedOriginal && !abForceRefresh
        return
    endif

    OrigSkin = kBase.GetSkin()

    OrigHairColor = kBase.GetHairColor()

    int count = kBase.GetNumHeadParts()
    int saveCount = count
    if saveCount > 16
        saveCount = 16
    endif
    OrigHeadPartCount = saveCount
    OrigHeadParts = new HeadPart[16]
    int i = 0
    while i < count
        HeadPart hp = kBase.GetNthHeadPart(i)
        if i < saveCount
            OrigHeadParts[i] = hp
        endif
        if hp != None && !hp.IsExtraPart()
            int hpType = hp.GetType()
            if hpType == 0
                OrigMouth = hp
            elseif hpType == 1
                if !IsDawnguardVampireHead(hp)
                    OrigFace = hp
                endif
            elseif hpType == 2
                if !IsVampireEyeHeadPart(hp)
                    OrigEyes = hp
                endif
            elseif hpType == 3
                OrigHair = hp
            elseif hpType == 5
                OrigScar = hp
            elseif hpType == 6
                OrigBrows = hp
            endif
        endif
        i += 1
    endwhile

    bSavedOriginal = true
EndFunction

Function SetSingleHeadPartByType(Actor akPlayer, ActorBase akBase, int aiType, HeadPart akPart)
    if akPlayer == None || akBase == None
        return
    endif
    ; Hair meshes (e.g. AcaPl_Hair3_HP) own ExtraParts that also report GetType() == 3;
    ; never wipe duplicate type-3 slots with WitchNoScar.
    if aiType == 3
        if akPart != None
            akPlayer.ChangeHeadPart(akPart)
        endif
        return
    endif
    if WitchNoScar == None
        WitchNoScar = Game.GetFormFromFile(0x000EC1B2, "Skyrim.esm") as HeadPart
    endif
    bool foundFirst = false
    int curCount = akBase.GetNumHeadParts()
    int i = 0
    while i < curCount
        HeadPart curHp = akBase.GetNthHeadPart(i)
        if curHp != None && curHp.GetType() == aiType
            if !foundFirst
                foundFirst = true
                if akPart != None
                    akBase.SetNthHeadPart(akPart, i)
                    if curHp != akPart
                        akPlayer.ReplaceHeadPart(curHp, akPart)
                    endif
                endif
            else
                ; Wipe duplicate slot of the same type so two faces/eyes never render superimposed!
                if WitchNoScar != None && curHp != WitchNoScar
                    akBase.SetNthHeadPart(WitchNoScar, i)
                    akPlayer.ReplaceHeadPart(curHp, WitchNoScar)
                endif
            endif
        endif
        i += 1
    endwhile
    if akPart != None && aiType != 0
        akPlayer.ChangeHeadPart(akPart)
    endif
EndFunction

Function ScrubDuplicateFaceAndEyeSlots(Actor akPlayer, ActorBase akBase, HeadPart akKeepFace, HeadPart akKeepEyes)
    if akPlayer == None || akBase == None
        return
    endif
    if WitchNoScar == None
        WitchNoScar = Game.GetFormFromFile(0x000EC1B2, "Skyrim.esm") as HeadPart
    endif
    bool seenFace = false
    bool seenEyes = false
    int curCount = akBase.GetNumHeadParts()
    int i = 0
    while i < curCount
        HeadPart curHp = akBase.GetNthHeadPart(i)
        if curHp != None
            int ht = curHp.GetType()
            if ht == 1
                if !seenFace && akKeepFace != None
                    seenFace = true
                    if curHp != akKeepFace
                        akBase.SetNthHeadPart(akKeepFace, i)
                        akPlayer.ReplaceHeadPart(curHp, akKeepFace)
                    endif
                elseif !seenFace && !IsDawnguardVampireHead(curHp)
                    seenFace = true
                else
                    ; Duplicate face OR leftover Dawnguard vampire face!
                    if WitchNoScar != None
                        akBase.SetNthHeadPart(WitchNoScar, i)
                        if curHp != WitchNoScar
                            akPlayer.ReplaceHeadPart(curHp, WitchNoScar)
                        endif
                    endif
                endif
            elseif ht == 2
                if !seenEyes && akKeepEyes != None
                    seenEyes = true
                    if curHp != akKeepEyes
                        akBase.SetNthHeadPart(akKeepEyes, i)
                        akPlayer.ReplaceHeadPart(curHp, akKeepEyes)
                    endif
                elseif !seenEyes
                    seenEyes = true
                else
                    ; Duplicate eye slot!
                    if WitchNoScar != None
                        akBase.SetNthHeadPart(WitchNoScar, i)
                        if curHp != WitchNoScar
                            akPlayer.ReplaceHeadPart(curHp, WitchNoScar)
                        endif
                    endif
                endif
            elseif IsDawnguardVampireHead(curHp)
                if WitchNoScar != None
                    akBase.SetNthHeadPart(WitchNoScar, i)
                    akPlayer.ReplaceHeadPart(curHp, WitchNoScar)
                endif
            endif
        endif
        i += 1
    endwhile
EndFunction

Function DumpHeadDebug(string asTag, Actor akPlayer)
    if akPlayer == None
        return
    endif
    ActorBase kb = akPlayer.GetActorBase()
    if kb == None
        return
    endif
    Debug.Trace("[AcaQ] " + asTag + " race=" + akPlayer.GetRace() + " numHP=" + kb.GetNumHeadParts() + " numOv=" + kb.GetNumOverlayHeadParts() + " tex=" + kb.GetFaceTextureSet() + " presets=" + kb.GetFacePreset(0) + "," + kb.GetFacePreset(1) + "," + kb.GetFacePreset(2) + "," + kb.GetFacePreset(3))
    int i = 0
    int n = kb.GetNumHeadParts()
    while i < n
        HeadPart hp = kb.GetNthHeadPart(i)
        if hp != None
            Debug.Trace("[AcaQ]   HP[" + i + "] " + hp + " name=" + hp.GetPartName() + " type=" + hp.GetType() + " extra=" + hp.IsExtraPart())
        else
            Debug.Trace("[AcaQ]   HP[" + i + "] None")
        endif
        i += 1
    endwhile
    int oi = 0
    int onum = kb.GetNumOverlayHeadParts()
    while oi < onum
        HeadPart ohp = kb.GetNthOverlayHeadPart(oi)
        if ohp != None
            Debug.Trace("[AcaQ]   OV[" + oi + "] " + ohp + " name=" + ohp.GetPartName() + " type=" + ohp.GetType() + " extra=" + ohp.IsExtraPart())
        else
            Debug.Trace("[AcaQ]   OV[" + oi + "] None")
        endif
        oi += 1
    endwhile
EndFunction

Function RestoreMortalHeadAndMorphs(Actor akPlayer, ActorBase akBase)
    if akPlayer == None || akBase == None
        return
    endif
    if bSavedRaceSex
        akBase.SetWeight(OrigWeight)
    endif
    if bSavedFaceDetails
        if OrigHeadTex != None
            akBase.SetFaceTextureSet(OrigHeadTex)
        endif
        HeadPart acaHumanHead = Game.GetFormFromFile(0x0008B0, "AcalyphaAppearance.esp") as HeadPart
        bool isAcaSculpt = (OrigFace != None && (OrigFace == WitchFace || (acaHumanHead != None && OrigFace == acaHumanHead)))
        int m = 0
        while m < 18
            if isAcaSculpt
                akBase.SetFaceMorph(0.0, m)
            else
                akBase.SetFaceMorph(OrigMorphs[m], m)
            endif
            m += 1
        endwhile
        int pr = 0
        while pr < 4
            ; All 8 humanoid *RaceVampire races now share exact mortal MPAV; restore OrigPresets verbatim
            akBase.SetFacePreset(OrigPresets[pr], pr)
            pr += 1
        endwhile
    endif

    ; NEVER write OrigHeadParts[hi] by raw slot index — SetRace reshuffles HeadParts[] and creates duplicate faces!
    ; Always deduplicate strictly by HeadPart Type (at most 1 slot per type).
    if OrigMouth != None
        SetSingleHeadPartByType(akPlayer, akBase, 0, OrigMouth)
        ReplaceBeastAndDefaultMouths(akPlayer, OrigMouth)
    endif
    if OrigFace != None
        SetSingleHeadPartByType(akPlayer, akBase, 1, OrigFace)
    endif
    if OrigHair != None
        SetSingleHeadPartByType(akPlayer, akBase, 3, OrigHair)
    endif
    HeadPart useScar = OrigScar
    if useScar == None
        useScar = WitchNoScar
    endif
    if useScar != None
        SetSingleHeadPartByType(akPlayer, akBase, 5, useScar)
    endif
    if OrigBrows != None
        SetSingleHeadPartByType(akPlayer, akBase, 6, OrigBrows)
    endif
    if OrigHairColor != None
        akBase.SetHairColor(OrigHairColor)
    endif
EndFunction

Function ReplaceOverlayHeadParts(Actor akPlayer, ActorBase akBase, HeadPart akNewMouth, HeadPart akNewFace, HeadPart akNewEyes)
    if akPlayer == None || akBase == None
        return
    endif
    int ovCount = akBase.GetNumOverlayHeadParts()
    int oi = 0
    while oi < ovCount
        HeadPart ovHp = akBase.GetNthOverlayHeadPart(oi)
        if ovHp != None
            int ot = ovHp.GetType()
            if ot == 0 && akNewMouth != None && ovHp != akNewMouth
                akPlayer.ReplaceHeadPart(ovHp, akNewMouth)
            elseif ot == 1 && akNewFace != None && ovHp != akNewFace
                akPlayer.ReplaceHeadPart(ovHp, akNewFace)
            elseif ot == 2 && akNewEyes != None && ovHp != akNewEyes
                akPlayer.ReplaceHeadPart(ovHp, akNewEyes)
            endif
        endif
        oi += 1
    endwhile
EndFunction

Function PollPlayerState(Actor akPlayer)
    if akPlayer == None
        return
    endif
    CheckSacrosanctBloodFeed(akPlayer)
    SnapshotSurvivalHunger(akPlayer)

    if bBusy
        return
    endif

    Race curRace = akPlayer.GetRace()
    if !bInitObservedRace
        LastObservedRace = curRace
        bInitObservedRace = true
        if !IsBeastOrNonNPCRace(akPlayer) && AcaQ_IsWitchForm.GetValue() < 1.0 && !IsPlayerVampire(akPlayer)
            EnsureHumanSkinIfHumanPreset(akPlayer)
            SaveOriginalAppearance(akPlayer, false)
        endif
        return
    endif

    if curRace != LastObservedRace
        LastObservedRace = curRace
        HandleRaceSwitchComplete(akPlayer)
        return
    endif

    ; Self-heal Normal-Form vampire eyes (e.g. if Sacrosanct switched race / PlayerIsVampire asynchronously)
    if !IsBeastOrNonNPCRace(akPlayer) && AcaQ_IsWitchForm.GetValue() < 1.0 && IsPlayerVampire(akPlayer)
        EnsureForms()
        ActorBase kvb = akPlayer.GetActorBase()
        if kvb != None
            HeadPart wantEyes = VampireEyesRedF
            if kvb.GetSex() == 0 && VampireEyesRedM != None
                wantEyes = VampireEyesRedM
            endif
            if wantEyes != None
                HeadPart curEyes = None
                int ec = kvb.GetNumHeadParts()
                int ei = 0
                while ei < ec
                    HeadPart ehp = kvb.GetNthHeadPart(ei)
                    if ehp != None && !ehp.IsExtraPart() && ehp.GetType() == 2
                        curEyes = ehp
                    endif
                    ei += 1
                endwhile
                if curEyes != wantEyes
                    ApplyVampireNormalAppearance(akPlayer)
                    return
                endif
            endif
        endif
    endif

    ; Auto-sync mortal RaceMenu preset changes while NOT vampire and NOT Witch Form
    if !IsBeastOrNonNPCRace(akPlayer) && AcaQ_IsWitchForm.GetValue() < 1.0 && !IsPlayerVampire(akPlayer)
        ActorBase kb = akPlayer.GetActorBase()
        if kb != None
            HeadPart curFace = None
            HeadPart curHair = None
            int hc = kb.GetNumHeadParts()
            int hi = 0
            while hi < hc
                HeadPart hp = kb.GetNthHeadPart(hi)
                if hp != None && !hp.IsExtraPart()
                    int ht = hp.GetType()
                    if ht == 1
                        curFace = hp
                    elseif ht == 3
                        curHair = hp
                    endif
                endif
                hi += 1
            endwhile
            if curFace != None && !IsDawnguardVampireHead(curFace)
                if curFace != OrigFace || (curHair != None && curHair != OrigHair)
                    EnsureHumanSkinIfHumanPreset(akPlayer)
                    SaveOriginalAppearance(akPlayer, true)
                endif
            endif
        endif
    endif
EndFunction

Function ApplyVampireNormalAppearance(Actor akPlayer)
    if akPlayer == None || bBusy
        return
    endif
    if IsBeastOrNonNPCRace(akPlayer) || AcaQ_IsWitchForm.GetValue() >= 1.0 || !IsPlayerVampire(akPlayer)
        return
    endif
    bBusy = true
    EnsureForms()
    DumpHeadDebug("ApplyVamp_IN", akPlayer)

    ActorBase kBase = akPlayer.GetActorBase()
    if kBase != None
        EnsureHumanSkinIfHumanPreset(akPlayer)

        HeadPart humanHead = Game.GetFormFromFile(0x0008B0, "AcalyphaAppearance.esp") as HeadPart
        HeadPart targetFace = OrigFace
        if targetFace == None
            int hc = kBase.GetNumHeadParts()
            int hi0 = 0
            while hi0 < hc
                HeadPart hp0 = kBase.GetNthHeadPart(hi0)
                if hp0 != None && !hp0.IsExtraPart() && (hp0 == humanHead || hp0 == WitchFace)
                    targetFace = hp0
                endif
                hi0 += 1
            endwhile
            if targetFace == None && humanHead != None
                targetFace = humanHead
            endif
        endif
        if targetFace == humanHead && OrigHeadTex == None
            OrigHeadTex = Game.GetFormFromFile(0x0008B7, "AcalyphaAppearance.esp") as TextureSet ; AcaPl_HumanHeadTex
        endif
        HeadPart targetMouth = OrigMouth
        if targetMouth == None && targetFace == humanHead
            targetMouth = WitchMouth
        endif
        HeadPart targetBrows = OrigBrows
        if targetBrows == None && targetFace == humanHead
            targetBrows = WitchBrows
        endif
        HeadPart targetHair = OrigHair
        if targetHair == None && targetFace == humanHead
            targetHair = WitchHair
        endif

        ; Check whether kBase already has a clean single face slot (no Dawnguard vampire head, no duplicate face)
        int faceCount = 0
        HeadPart curFace = None
        bool hasVampHead = false
        int fchk = 0
        int fnum = kBase.GetNumHeadParts()
        while fchk < fnum
            HeadPart fhp = kBase.GetNthHeadPart(fchk)
            if fhp != None && !fhp.IsExtraPart() && fhp.GetType() == 1
                faceCount += 1
                curFace = fhp
                if IsDawnguardVampireHead(fhp)
                    hasVampHead = true
                endif
            endif
            fchk += 1
        endwhile
        bool needFaceFix = hasVampHead || (faceCount != 1) || (targetFace != None && curFace != targetFace)

        if needFaceFix
            RestoreMortalHeadAndMorphs(akPlayer, kBase)
            if targetFace != None
                SetSingleHeadPartByType(akPlayer, kBase, 1, targetFace)
                ReplaceAllVampireAndVanillaHeads(akPlayer, targetFace)
            endif
            if targetMouth != None
                SetSingleHeadPartByType(akPlayer, kBase, 0, targetMouth)
                ReplaceBeastAndDefaultMouths(akPlayer, targetMouth)
            endif
            if targetBrows != None
                SetSingleHeadPartByType(akPlayer, kBase, 6, targetBrows)
            endif
            if targetHair != None
                SetSingleHeadPartByType(akPlayer, kBase, 3, targetHair)
            endif
        endif

        HeadPart acaHumanEyes = Game.GetFormFromFile(0x0008B1, "AcalyphaAppearance.esp") as HeadPart
        HeadPart vampEyes = VampireEyesRedF
        if kBase.GetSex() == 0 && VampireEyesRedM != None
            vampEyes = VampireEyesRedM
        endif
        if vampEyes != None
            SetSingleHeadPartByType(akPlayer, kBase, 2, vampEyes)
            ReplaceVanillaVampireEyes(akPlayer, vampEyes)
            if OrigEyes != None && OrigEyes != vampEyes
                akPlayer.ReplaceHeadPart(OrigEyes, vampEyes)
            endif
            if acaHumanEyes != None && acaHumanEyes != vampEyes
                akPlayer.ReplaceHeadPart(acaHumanEyes, vampEyes)
            endif
        endif

        if needFaceFix
            ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, targetFace, vampEyes)
        else
            ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, None, vampEyes)
        endif
        int paleARGB = ComputeVampirePaleARGB()
        ApplyNativeSkinTone(akPlayer, paleARGB)
        Game.UpdateTintMaskColors()
        if needFaceFix
            ReplaceOverlayHeadParts(akPlayer, kBase, targetMouth, targetFace, vampEyes)
        else
            ReplaceOverlayHeadParts(akPlayer, kBase, None, None, vampEyes)
        endif
        Game.UpdateHairColor()
        akPlayer.QueueNiNodeUpdate()

        Utility.Wait(0.35)
        if OrigHeadTex != None
            kBase.SetFaceTextureSet(OrigHeadTex)
        endif
        if needFaceFix && targetFace != None
            ReplaceAllVampireAndVanillaHeads(akPlayer, targetFace)
        endif
        if needFaceFix && targetMouth != None
            ReplaceBeastAndDefaultMouths(akPlayer, targetMouth)
        endif
        if vampEyes != None
            akPlayer.ChangeHeadPart(vampEyes)
            ReplaceVanillaVampireEyes(akPlayer, vampEyes)
            if OrigEyes != None && OrigEyes != vampEyes
                akPlayer.ReplaceHeadPart(OrigEyes, vampEyes)
            endif
            if acaHumanEyes != None && acaHumanEyes != vampEyes
                akPlayer.ReplaceHeadPart(acaHumanEyes, vampEyes)
            endif
        endif
        Game.UpdateTintMaskColors()
    endif

    DumpHeadDebug("ApplyVamp_OUT", akPlayer)
    LastObservedRace = akPlayer.GetRace()
    bInitObservedRace = true
    bWasVampire = true
    bBusy = false
EndFunction

Function HandleRaceSwitchComplete(Actor akPlayer)
    if akPlayer == None || bBusy
        return
    endif
    EnsureForms()

    if IsBeastOrNonNPCRace(akPlayer)
        Race ww = Game.GetFormFromFile(0x000CDD84, "Skyrim.esm") as Race
        Race vl = Game.GetFormFromFile(0x0200283A, "Dawnguard.esm") as Race
        Race r = akPlayer.GetRace()
        if r != ww && r != vl
            ; Third-party beast race (e.g. Undeath Lich): temporarily clear WNAM skin override so form is visible
            ActorBase kb = akPlayer.GetActorBase()
            if kb != None
                kb.SetSkin(None)
                bClearedSkinForThirdPartyBeast = true
                akPlayer.QueueNiNodeUpdate()
            endif
        endif
        return
    endif

    if bClearedSkinForThirdPartyBeast
        ActorBase kbRest = akPlayer.GetActorBase()
        if kbRest != None
            if AcaQ_IsWitchForm.GetValue() >= 1.0 && WitchSkin != None
                kbRest.SetSkin(WitchSkin)
            elseif bSavedOriginal
                kbRest.SetSkin(OrigSkin)
            endif
        endif
        bClearedSkinForThirdPartyBeast = false
    endif

    if AcaQ_IsWitchForm.GetValue() >= 1.0
        ; Returning from Werewolf/VL or becoming Vampire while in Witch Form:
        ; Keep Witch appearance overriding vampire visuals, and keep NordRaceVampire if Vampire for Sacrosanct.
        ApplyWitchForm(akPlayer, false)
    else
        bool isVamp = IsPlayerVampire(akPlayer)
        if isVamp
            ApplyVampireNormalAppearance(akPlayer)
            RefreshHungerEffects(akPlayer)
        elseif bWasVampire
            ; Cured of vampirism: restore mortal eyes & strip pale tint
            bBusy = true
            ActorBase kBase = akPlayer.GetActorBase()
            if kBase != None
                if OrigEyes != None
                    SetSingleHeadPartByType(akPlayer, kBase, 2, OrigEyes)
                    if VampireEyesRedF != None && VampireEyesRedF != OrigEyes
                        akPlayer.ReplaceHeadPart(VampireEyesRedF, OrigEyes)
                    endif
                    if VampireEyesRedM != None && VampireEyesRedM != OrigEyes
                        akPlayer.ReplaceHeadPart(VampireEyesRedM, OrigEyes)
                    endif
                    ReplaceVanillaVampireEyes(akPlayer, OrigEyes)
                    akPlayer.ChangeHeadPart(OrigEyes)
                endif
                if bSavedSkinTint0
                    ApplyNativeSkinTone(akPlayer, OrigSkinTint0)
                    Game.UpdateTintMaskColors()
                else
                    PO3_SKSEFunctions.ResetActor3D(akPlayer, "PO3_SKINTINT")
                endif
                akPlayer.QueueNiNodeUpdate()
            endif
            bWasVampire = false
            RefreshHungerEffects(akPlayer)
            bBusy = false
        endif
    endif
EndFunction

Function HandleRaceMenuClosed(Actor akPlayer)
    if akPlayer == None || bBusy
        return
    endif
    EnsureForms()

    if IsBeastOrNonNPCRace(akPlayer)
        return
    endif

    if AcaQ_IsWitchForm.GetValue() >= 1.0
        ApplyWitchForm(akPlayer, false)
    else
        ; Re-snapshot any player edits made inside RaceMenu
        EnsureHumanSkinIfHumanPreset(akPlayer)
        SaveOriginalAppearance(akPlayer, true)
        if IsPlayerVampire(akPlayer)
            ApplyVampireNormalAppearance(akPlayer)
        endif
    endif
EndFunction

; ---------------------------------------------------------------------------
; Witch Gear Gating & Transformations
; ---------------------------------------------------------------------------
Function UnequipAllWitchGear(Actor akPlayer)
    if akPlayer == None
        return
    endif

    if WitchArmorsList != None
        int nA = WitchArmorsList.GetSize()
        int i = 0
        while i < nA
            Form f = WitchArmorsList.GetAt(i)
            if f != None && akPlayer.IsEquipped(f)
                akPlayer.UnequipItem(f, false, true)
            endif
            i += 1
        endwhile
    endif

    if WitchWeaponsList != None
        int nW = WitchWeaponsList.GetSize()
        int j = 0
        while j < nW
            Form fw = WitchWeaponsList.GetAt(j)
            if fw != None && akPlayer.IsEquipped(fw)
                akPlayer.UnequipItem(fw, false, true)
            endif
            j += 1
        endwhile
    endif

    if WitchSpellsList != None
        int nS = WitchSpellsList.GetSize()
        int k = 0
        while k < nS
            Spell sp = WitchSpellsList.GetAt(k) as Spell
            if sp != None
                akPlayer.UnequipSpell(sp, 0)
                akPlayer.UnequipSpell(sp, 1)
            endif
            k += 1
        endwhile
    endif
EndFunction

Function ApplyWitchForm(Actor akPlayer, bool abDramatic = false)
    if akPlayer == None || bBusy
        return
    endif
    bBusy = true
    EnsureForms()

    if !IsBeastOrNonNPCRace(akPlayer)
        SaveOriginalAppearance(akPlayer, false)
    endif

    if BurstExplosion != None
        akPlayer.PlaceAtMe(BurstExplosion, 1, false, false)
    endif
    if VortexShader != None
        if abDramatic
            VortexShader.Play(akPlayer, 2.2)
        else
            VortexShader.Play(akPlayer, 1.2)
        endif
    endif

    if abDramatic
        Game.ShakeCamera(akPlayer, 0.45, 1.5)
        Utility.Wait(0.5)
    endif

    bool bIsVamp = IsPlayerVampire(akPlayer)
    Race targetRace = WitchRace
    if bIsVamp
        targetRace = GetVampireRaceFor(WitchRace) ; NordRaceVampire so Sacrosanct stays fully functional
    endif

    if targetRace != None && akPlayer.GetRace() != targetRace
        akPlayer.SetRace(targetRace)
        Utility.Wait(0.35)
    endif

    ActorBase kSexBase = akPlayer.GetActorBase()
    if kSexBase != None && kSexBase.GetSex() == 0 && ConsoleUtil.GetVersion() > 0
        ConsoleUtil.ExecuteCommand("player.sexchange")
        Utility.Wait(0.35)
    endif

    ActorBase kBase = akPlayer.GetActorBase()
    if kBase != None
        kBase.SetWeight(0.0)
        if WitchSkin != None
            kBase.SetSkin(WitchSkin)
        endif
        if WitchHeadTex != None
            kBase.SetFaceTextureSet(WitchHeadTex)
        endif

        ; Reset all 18 race face morph sliders and set exact Acalypha preset indices [0, -1, 0, 0]
        int m = 0
        while m < 18
            kBase.SetFaceMorph(0.0, m)
            m += 1
        endwhile
        kBase.SetFacePreset(0, 0)
        kBase.SetFacePreset(-1, 1)
        kBase.SetFacePreset(0, 2)
        kBase.SetFacePreset(0, 3)

        ; Strictly deduplicate EVERY HeadPart type (eliminates double faces & Argonian/Khajiit horns/snouts)
        SetSingleHeadPartByType(akPlayer, kBase, 0, WitchMouth)
        SetSingleHeadPartByType(akPlayer, kBase, 1, WitchFace)
        SetSingleHeadPartByType(akPlayer, kBase, 2, WitchEyes)
        SetSingleHeadPartByType(akPlayer, kBase, 3, WitchHair)
        SetSingleHeadPartByType(akPlayer, kBase, 4, WitchNoBeard)
        SetSingleHeadPartByType(akPlayer, kBase, 5, WitchNoScar)
        SetSingleHeadPartByType(akPlayer, kBase, 6, WitchBrows)
        ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, WitchFace, WitchEyes)
        ReplaceOverlayHeadParts(akPlayer, kBase, WitchMouth, WitchFace, WitchEyes)

        if WitchFace != None
            ReplaceAllVampireAndVanillaHeads(akPlayer, WitchFace)
        endif
        if WitchEyes != None
            ReplaceVanillaVampireEyes(akPlayer, WitchEyes)
            if VampireEyesRedF != None
                akPlayer.ReplaceHeadPart(VampireEyesRedF, WitchEyes)
            endif
            if VampireEyesRedM != None
                akPlayer.ReplaceHeadPart(VampireEyesRedM, WitchEyes)
            endif
        endif
        ReplaceBeastAndDefaultMouths(akPlayer, WitchMouth)
        if WitchHairColor != None
            kBase.SetHairColor(WitchHairColor)
        endif
        ; Native SkinTone tinting (NEVER call PO3_SKSEFunctions.SetSkinColor — causes RaceSexMenu CTD)
        ApplyNativeSkinTone(akPlayer, -7030063) ; 0xFF94BAD1 exact Acalypha porcelain SkinTone
        Game.UpdateTintMaskColors()
        Game.UpdateHairColor()
        akPlayer.QueueNiNodeUpdate()

        Utility.Wait(0.35)
        if WitchHeadTex != None
            kBase.SetFaceTextureSet(WitchHeadTex)
        endif
        if WitchFace != None
            akPlayer.ChangeHeadPart(WitchFace)
            ReplaceAllVampireAndVanillaHeads(akPlayer, WitchFace)
        endif
        if WitchHair != None
            akPlayer.ChangeHeadPart(WitchHair)
        endif
        if WitchBrows != None
            akPlayer.ChangeHeadPart(WitchBrows)
        endif
        ReplaceBeastAndDefaultMouths(akPlayer, WitchMouth)
        if WitchEyes != None
            akPlayer.ChangeHeadPart(WitchEyes)
            ReplaceVanillaVampireEyes(akPlayer, WitchEyes)
        endif
        ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, WitchFace, WitchEyes)
        ReplaceOverlayHeadParts(akPlayer, kBase, WitchMouth, WitchFace, WitchEyes)
        Game.UpdateTintMaskColors()
    endif

    DumpHeadDebug("ApplyWitch_OUT", akPlayer)
    LastObservedRace = akPlayer.GetRace()
    bInitObservedRace = true
    bWasVampire = bIsVamp
    AcaQ_IsWitchForm.SetValue(1.0)
    bBusy = false
EndFunction

Function ApplyNormalForm(Actor akPlayer)
    if akPlayer == None || bBusy
        return
    endif
    bBusy = true
    EnsureForms()

    UnequipAllWitchGear(akPlayer)
    Utility.Wait(0.15)

    if BurstExplosion != None
        akPlayer.PlaceAtMe(BurstExplosion, 1, false, false)
    endif

    ; Strip PO3_SKINTINT before race revert so kFaceGenRGBTint is never stuck on Normal Form
    PO3_SKSEFunctions.ResetActor3D(akPlayer, "PO3_SKINTINT")

    bool bIsVamp = IsPlayerVampire(akPlayer)
    Race baseMortal = OrigMortalRace
    if baseMortal == None
        baseMortal = GetMortalRaceFor(OrigRace)
    endif
    Race targetRace = baseMortal
    if bIsVamp
        targetRace = GetVampireRaceFor(baseMortal)
    endif

    if targetRace != None && akPlayer.GetRace() != targetRace
        akPlayer.SetRace(targetRace)
        Utility.Wait(0.35)
    endif

    ActorBase kSexBase = akPlayer.GetActorBase()
    if bSavedRaceSex && kSexBase != None && kSexBase.GetSex() != OrigSex && ConsoleUtil.GetVersion() > 0
        ConsoleUtil.ExecuteCommand("player.sexchange")
        Utility.Wait(0.35)
    endif

    ActorBase kBase = akPlayer.GetActorBase()
    if kBase != None
        if bSavedOriginal
            kBase.SetSkin(OrigSkin)
        endif

        RestoreMortalHeadAndMorphs(akPlayer, kBase)
        if OrigFace != None
            akPlayer.ChangeHeadPart(OrigFace)
            ReplaceAllVampireAndVanillaHeads(akPlayer, OrigFace)
        endif
        if OrigMouth != None
            ReplaceBeastAndDefaultMouths(akPlayer, OrigMouth)
        endif
        if OrigHair != None
            akPlayer.ChangeHeadPart(OrigHair)
        endif

        if bIsVamp
            HeadPart vampEyes = VampireEyesRedF
            if kBase.GetSex() == 0 && VampireEyesRedM != None
                vampEyes = VampireEyesRedM
            endif
            if vampEyes != None
                SetSingleHeadPartByType(akPlayer, kBase, 2, vampEyes)
                ReplaceVanillaVampireEyes(akPlayer, vampEyes)
            endif
            ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, OrigFace, vampEyes)
            ApplyNativeSkinTone(akPlayer, ComputeVampirePaleARGB())
            Game.UpdateTintMaskColors()
            ReplaceOverlayHeadParts(akPlayer, kBase, OrigMouth, OrigFace, vampEyes)
            Game.UpdateHairColor()
            akPlayer.QueueNiNodeUpdate()

            Utility.Wait(0.35)
            if OrigHeadTex != None
                kBase.SetFaceTextureSet(OrigHeadTex)
            endif
            if OrigFace != None
                ReplaceAllVampireAndVanillaHeads(akPlayer, OrigFace)
            endif
            if OrigMouth != None
                ReplaceBeastAndDefaultMouths(akPlayer, OrigMouth)
            endif
            if OrigHair != None
                akPlayer.ChangeHeadPart(OrigHair)
            endif
            if OrigMouth != None && WitchMouth != None && OrigMouth != WitchMouth
                akPlayer.ReplaceHeadPart(WitchMouth, OrigMouth)
            endif
            if vampEyes != None
                ReplaceVanillaVampireEyes(akPlayer, vampEyes)
            endif
            ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, OrigFace, vampEyes)
            ReplaceOverlayHeadParts(akPlayer, kBase, OrigMouth, OrigFace, vampEyes)
            Game.UpdateTintMaskColors()
        else
            if OrigEyes != None
                SetSingleHeadPartByType(akPlayer, kBase, 2, OrigEyes)
            endif
            ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, OrigFace, OrigEyes)
            if bSavedSkinTint0
                ApplyNativeSkinTone(akPlayer, OrigSkinTint0)
                Game.UpdateTintMaskColors()
            else
                PO3_SKSEFunctions.ResetActor3D(akPlayer, "PO3_SKINTINT")
            endif
            ReplaceOverlayHeadParts(akPlayer, kBase, OrigMouth, OrigFace, OrigEyes)
            Game.UpdateHairColor()
            akPlayer.QueueNiNodeUpdate()

            Utility.Wait(0.35)
            if OrigHeadTex != None
                kBase.SetFaceTextureSet(OrigHeadTex)
            endif
            if OrigFace != None
                ReplaceAllVampireAndVanillaHeads(akPlayer, OrigFace)
            endif
            if OrigMouth != None
                ReplaceBeastAndDefaultMouths(akPlayer, OrigMouth)
            endif
            if OrigHair != None
                akPlayer.ChangeHeadPart(OrigHair)
            endif
            if OrigMouth != None && WitchMouth != None && OrigMouth != WitchMouth
                akPlayer.ReplaceHeadPart(WitchMouth, OrigMouth)
            endif
            ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, OrigFace, OrigEyes)
            ReplaceOverlayHeadParts(akPlayer, kBase, OrigMouth, OrigFace, OrigEyes)
            if bSavedSkinTint0
                Game.UpdateTintMaskColors()
            endif
        endif
    endif
    EnsureHumanSkinIfHumanPreset(akPlayer)

    DumpHeadDebug("ApplyNormal_OUT", akPlayer)
    LastObservedRace = akPlayer.GetRace()
    bInitObservedRace = true
    bWasVampire = bIsVamp
    AcaQ_IsWitchForm.SetValue(0.0)
    Debug.Notification("Your mortal form returns. The Covenant's relics fall dormant.")
    bBusy = false
EndFunction

Function ToggleWitchForm(Actor akPlayer)
    if akPlayer == None
        return
    endif
    if AcaQ_UnlockTier.GetValue() < 1.0
        return
    endif
    if AcaQ_IsWitchForm.GetValue() >= 1.0
        ApplyNormalForm(akPlayer)
    else
        ApplyWitchForm(akPlayer, false)
        Debug.Notification("You invoke the Aspect of the Witch.")
    endif
EndFunction

Function EnforceNormalFormLoadCheck(Actor akPlayer)
    if akPlayer == None
        return
    endif
    EnsureForms()

    ; Ensure existing Witch saves immediately receive Devour Soul Gem power
    if AcaQ_UnlockTier.GetValue() >= 1.0 && DevourSoulGemSpell != None && !akPlayer.HasSpell(DevourSoulGemSpell)
        akPlayer.AddSpell(DevourSoulGemSpell, true)
    endif

    if !IsBeastOrNonNPCRace(akPlayer)
        ; ALWAYS purge any leftover PO3_SKINTINT baked into older saves (permanently prevents RaceSexMenu CTD)
        PO3_SKSEFunctions.ResetActor3D(akPlayer, "PO3_SKINTINT")

        if AcaQ_IsWitchForm.GetValue() < 1.0
            EnsureHumanSkinIfHumanPreset(akPlayer)
            if !bSavedOriginal
                SaveOriginalAppearance(akPlayer, false)
            endif
            if IsPlayerVampire(akPlayer)
                ApplyVampireNormalAppearance(akPlayer)
            endif
            UnequipAllWitchGear(akPlayer)
        else
            ; In Witch Form on load: ensure native porcelain tinting is active (zero PO3_SKINTINT)
            bWasVampire = IsPlayerVampire(akPlayer)
            ApplyNativeSkinTone(akPlayer, -7030063)
            Game.UpdateTintMaskColors()
            akPlayer.QueueNiNodeUpdate()
            Utility.Wait(0.35)
            Game.UpdateTintMaskColors()
        endif
    endif

    LastObservedRace = akPlayer.GetRace()
    bInitObservedRace = true

    ; Initialize hunger tracking timestamps cleanly without spurious spikes
    if !bInitHungerTime
        LastHungerGameDays = Utility.GetCurrentGameTime()
        bInitHungerTime = true
    endif
    if !bInitNecks
        LastNecksBitten = Game.QueryStat("Necks Bitten")
        bInitNecks = true
    endif
    SnapshotSurvivalHunger(akPlayer)
    RefreshHungerEffects(akPlayer)
EndFunction

; ---------------------------------------------------------------------------
; Hunger System, Blood Feeding, Vampire Food Block & Devour Soul Gem
; ---------------------------------------------------------------------------
bool Function IsHungerSystemActive(Actor akPlayer)
    if akPlayer == None
        return false
    endif
    if AcaQ_UnlockTier.GetValue() >= 1.0 || IsPlayerVampire(akPlayer)
        return true
    endif
    return false
EndFunction

Function SnapshotSurvivalHunger(Actor akPlayer)
    GlobalVariable svEn = Game.GetFormFromFile(0x00000826, "ccQDRSSE001-SurvivalMode.esl") as GlobalVariable
    if svEn != None && svEn.GetValue() >= 1.0
        GlobalVariable svHung = Game.GetFormFromFile(0x00000816, "ccQDRSSE001-SurvivalMode.esl") as GlobalVariable
        if svHung != None
            LastSurvHunger = svHung.GetValue()
        endif
    endif
EndFunction

Function AdjustSurvivalHunger(float afDelta)
    GlobalVariable svEn = Game.GetFormFromFile(0x00000826, "ccQDRSSE001-SurvivalMode.esl") as GlobalVariable
    if svEn == None || svEn.GetValue() < 1.0
        return
    endif
    GlobalVariable svHung = Game.GetFormFromFile(0x00000816, "ccQDRSSE001-SurvivalMode.esl") as GlobalVariable
    if svHung == None
        return
    endif
    float v = svHung.GetValue() + afDelta
    if v < 0.0
        v = 0.0
    elseif v > 960.0
        v = 960.0
    endif
    svHung.SetValue(v)
    LastSurvHunger = v
EndFunction

Function RefreshHungerEffects(Actor akPlayer)
    if akPlayer == None || AcaQ_HungerValue == None
        return
    endif
    EnsureForms()

    if !IsHungerSystemActive(akPlayer)
        if HungerAbStage0 != None && akPlayer.HasSpell(HungerAbStage0)
            akPlayer.RemoveSpell(HungerAbStage0)
        endif
        if HungerAbStage2 != None && akPlayer.HasSpell(HungerAbStage2)
            akPlayer.RemoveSpell(HungerAbStage2)
        endif
        if HungerAbStage3 != None && akPlayer.HasSpell(HungerAbStage3)
            akPlayer.RemoveSpell(HungerAbStage3)
        endif
        if HungerAbStage4 != None && akPlayer.HasSpell(HungerAbStage4)
            akPlayer.RemoveSpell(HungerAbStage4)
        endif
        LastHungerStage = -1
        return
    endif

    float h = AcaQ_HungerValue.GetValue()
    if h < 0.0
        h = 0.0
        AcaQ_HungerValue.SetValue(0.0)
    elseif h > 100.0
        h = 100.0
        AcaQ_HungerValue.SetValue(100.0)
    endif

    int stage = 1
    if h < 25.0
        stage = 0
    elseif h < 50.0
        stage = 1
    elseif h < 75.0
        stage = 2
    elseif h < 90.0
        stage = 3
    else
        stage = 4
    endif

    if stage == 0
        if HungerAbStage0 != None && !akPlayer.HasSpell(HungerAbStage0)
            akPlayer.AddSpell(HungerAbStage0, false)
        endif
    elseif HungerAbStage0 != None && akPlayer.HasSpell(HungerAbStage0)
        akPlayer.RemoveSpell(HungerAbStage0)
    endif

    if stage == 2
        if HungerAbStage2 != None && !akPlayer.HasSpell(HungerAbStage2)
            akPlayer.AddSpell(HungerAbStage2, false)
        endif
    elseif HungerAbStage2 != None && akPlayer.HasSpell(HungerAbStage2)
        akPlayer.RemoveSpell(HungerAbStage2)
    endif

    if stage == 3
        if HungerAbStage3 != None && !akPlayer.HasSpell(HungerAbStage3)
            akPlayer.AddSpell(HungerAbStage3, false)
        endif
    elseif HungerAbStage3 != None && akPlayer.HasSpell(HungerAbStage3)
        akPlayer.RemoveSpell(HungerAbStage3)
    endif

    if stage == 4
        if HungerAbStage4 != None && !akPlayer.HasSpell(HungerAbStage4)
            akPlayer.AddSpell(HungerAbStage4, false)
        endif
    elseif HungerAbStage4 != None && akPlayer.HasSpell(HungerAbStage4)
        akPlayer.RemoveSpell(HungerAbStage4)
    endif

    if LastHungerStage >= 0 && stage > LastHungerStage
        if stage == 2
            Debug.Notification("You grow hungry. Feed on blood or devour a Soul Gem.")
        elseif stage == 3
            Debug.Notification("You are famished! Your reserves recover slowly.")
        elseif stage == 4
            Debug.Notification("You are starving! Sate your hunger immediately.")
        endif
    endif
    LastHungerStage = stage
EndFunction

Function TickHunger(Actor akPlayer)
    if akPlayer == None || AcaQ_HungerValue == None
        return
    endif
    EnsureForms()

    float now = Utility.GetCurrentGameTime()
    if !bInitHungerTime
        LastHungerGameDays = now
        bInitHungerTime = true
        return
    endif

    CheckSacrosanctBloodFeed(akPlayer)

    if IsHungerSystemActive(akPlayer) && !IsBeastOrNonNPCRace(akPlayer)
        float hours = (now - LastHungerGameDays) * 24.0
        if hours > 0.0
            if hours > 10.0
                hours = 10.0 ; cap per tick so long fast-travel doesn't instant-starve
            endif
            float cur = AcaQ_HungerValue.GetValue() + (hours * 4.0)
            if cur > 100.0
                cur = 100.0
            endif
            AcaQ_HungerValue.SetValue(cur)
            RefreshHungerEffects(akPlayer)
        endif
    endif
    LastHungerGameDays = now
EndFunction

Function CheckSacrosanctBloodFeed(Actor akPlayer)
    if akPlayer == None || AcaQ_HungerValue == None
        return
    endif
    int curNecks = Game.QueryStat("Necks Bitten")
    if !bInitNecks
        LastNecksBitten = curNecks
        bInitNecks = true
        return
    endif
    if curNecks > LastNecksBitten
        LastNecksBitten = curNecks
        float h = AcaQ_HungerValue.GetValue() - 60.0
        if h < 0.0
            h = 0.0
        endif
        AcaQ_HungerValue.SetValue(h)
        AdjustSurvivalHunger(-200.0)
        RefreshHungerEffects(akPlayer)
        Debug.Notification("Warm blood sates your hunger.")
    endif
EndFunction

Function HandleFoodConsumed(Actor akPlayer, Form akFood)
    if akPlayer == None || akFood == None || AcaQ_HungerValue == None
        return
    endif
    EnsureForms()

    if IsPlayerVampire(akPlayer)
        ; Vampires (and Vampire-Witches) may still eat mortal food, but it does NOT satisfy hunger
        float nowReal = Utility.GetCurrentRealTime()
        if (nowReal - LastFoodMsgRealTime) >= 5.0
            LastFoodMsgRealTime = nowReal
            Debug.Notification("Mortal food cannot sate your vampiric hunger.")
        endif
        ; Bridge: if CC Survival Mode is active, undo any hunger reduction caused by this food
        float prevSurv = LastSurvHunger
        if prevSurv >= 0.0
            Utility.Wait(0.25)
            GlobalVariable svEn = Game.GetFormFromFile(0x00000826, "ccQDRSSE001-SurvivalMode.esl") as GlobalVariable
            if svEn != None && svEn.GetValue() >= 1.0
                GlobalVariable svHung = Game.GetFormFromFile(0x00000816, "ccQDRSSE001-SurvivalMode.esl") as GlobalVariable
                if svHung != None && svHung.GetValue() < prevSurv
                    svHung.SetValue(prevSurv)
                endif
            endif
        endif
    elseif IsHungerSystemActive(akPlayer)
        ; Pure Witch: food gives minor satiety (Soul Gems give major satiety + Magicka)
        float h = AcaQ_HungerValue.GetValue() - 15.0
        if h < 0.0
            h = 0.0
        endif
        AcaQ_HungerValue.SetValue(h)
        RefreshHungerEffects(akPlayer)
    endif
EndFunction

bool Function TryConsumeFilledGem(Actor akPlayer, int aiFilledFid, int aiEmptyFid, bool abIsBlack, float afHungerAmt, float afSurvAmt)
    Form filledForm = Game.GetFormFromFile(aiFilledFid, "Skyrim.esm")
    Form emptyForm = Game.GetFormFromFile(aiEmptyFid, "Skyrim.esm")
    bool consumed = false
    float restoreAmt = afHungerAmt
    float survAmt = afSurvAmt

    if filledForm != None && akPlayer.GetItemCount(filledForm) > 0
        akPlayer.RemoveItem(filledForm, 1, true)
        consumed = true
    elseif emptyForm != None && akPlayer.GetItemCount(emptyForm) > 0
        ; Player-soul-trapped gems share the empty base FormID and store soul size in ExtraSoul
        ObjectReference dropped = akPlayer.DropObject(emptyForm, 1)
        if dropped != None
            int soulSz = PO3_SKSEFunctions.GetStoredSoulSize(dropped)
            if soulSz > 0
                dropped.Disable()
                dropped.Delete()
                consumed = true
                if !abIsBlack
                    if soulSz == 1
                        restoreAmt = 15.0
                        survAmt = 50.0
                    elseif soulSz == 2
                        restoreAmt = 25.0
                        survAmt = 85.0
                    elseif soulSz == 3
                        restoreAmt = 40.0
                        survAmt = 140.0
                    elseif soulSz == 4
                        restoreAmt = 60.0
                        survAmt = 210.0
                    else
                        restoreAmt = 85.0
                        survAmt = 300.0
                    endif
                endif
            else
                akPlayer.AddItem(dropped, 1, true)
            endif
        endif
    endif

    if !consumed
        Debug.Notification("No filled Soul Gem of that tier found (empty gems cannot be devoured).")
        return false
    endif

    Sound sfx = Game.GetFormFromFile(0x00056AC6, "Skyrim.esm") as Sound ; MAGMysticismSoulTrapCapture
    if sfx != None
        sfx.Play(akPlayer)
    endif
    EffectShader fx = Game.GetFormFromFile(0x000506D7, "Skyrim.esm") as EffectShader ; SoulTrapFXShader
    if fx != None
        fx.Play(akPlayer, 1.8)
    endif

    float h = AcaQ_HungerValue.GetValue() - restoreAmt
    if h < 0.0
        h = 0.0
    endif
    AcaQ_HungerValue.SetValue(h)
    akPlayer.RestoreActorValue("Magicka", restoreAmt)
    AdjustSurvivalHunger(-survAmt)
    RefreshHungerEffects(akPlayer)
    Debug.Notification("You devour the trapped soul. Hunger sated (-" + (restoreAmt as int) + ").")
    return true
EndFunction

Function OpenDevourSoulGemMenu(Actor akPlayer)
    if akPlayer == None
        return
    endif
    EnsureForms()
    if AcaQ_UnlockTier.GetValue() < 1.0
        Debug.Notification("Only a Witch can devour Soul Gems.")
        return
    endif
    if DevourSoulGemMenu == None || AcaQ_HungerValue == None
        return
    endif

    int nPetty = 0
    int nLesser = 0
    int nCommon = 0
    int nGreater = 0
    int nGrand = 0
    int nBlack = 0

    Form fPetty = Game.GetFormFromFile(0x0002E4E3, "Skyrim.esm")
    Form fLesser = Game.GetFormFromFile(0x0002E4E5, "Skyrim.esm")
    Form fCommon = Game.GetFormFromFile(0x0002E4F3, "Skyrim.esm")
    Form fGreater = Game.GetFormFromFile(0x0002E4FB, "Skyrim.esm")
    Form fGrand = Game.GetFormFromFile(0x0002E4FF, "Skyrim.esm")
    Form fBlack = Game.GetFormFromFile(0x0002E504, "Skyrim.esm")

    if fPetty != None
        nPetty = akPlayer.GetItemCount(fPetty)
    endif
    if fLesser != None
        nLesser = akPlayer.GetItemCount(fLesser)
    endif
    if fCommon != None
        nCommon = akPlayer.GetItemCount(fCommon)
    endif
    if fGreater != None
        nGreater = akPlayer.GetItemCount(fGreater)
    endif
    if fGrand != None
        nGrand = akPlayer.GetItemCount(fGrand)
    endif
    if fBlack != None
        nBlack = akPlayer.GetItemCount(fBlack)
    endif

    int choice = DevourSoulGemMenu.Show(AcaQ_HungerValue.GetValue(), nPetty as float, nLesser as float, nCommon as float, nGreater as float, nGrand as float, nBlack as float)
    if choice == 0
        TryConsumeFilledGem(akPlayer, 0x0002E4E3, 0x0002E4E2, false, 15.0, 50.0)
    elseif choice == 1
        TryConsumeFilledGem(akPlayer, 0x0002E4E5, 0x0002E4E4, false, 25.0, 85.0)
    elseif choice == 2
        TryConsumeFilledGem(akPlayer, 0x0002E4F3, 0x0002E4E6, false, 40.0, 140.0)
    elseif choice == 3
        TryConsumeFilledGem(akPlayer, 0x0002E4FB, 0x0002E4F4, false, 60.0, 210.0)
    elseif choice == 4
        TryConsumeFilledGem(akPlayer, 0x0002E4FF, 0x0002E4FC, false, 85.0, 300.0)
    elseif choice == 5
        TryConsumeFilledGem(akPlayer, 0x0002E504, 0x0002E500, true, 100.0, 380.0)
    endif
EndFunction

; ---------------------------------------------------------------------------
; Quest Acts
; ---------------------------------------------------------------------------
Function TriggerAct1Ritual(Actor akPlayer)
    if akPlayer == None
        return
    endif
    if GetStage() >= 20
        Debug.Notification("The broken circle lingers with fading embers, its seal already bound to you.")
        return
    endif

    SetObjectiveCompleted(10, true)
    SetStage(20)
    SetObjectiveDisplayed(20, true)
    AcaQ_UnlockTier.SetValue(1.0)

    ApplyWitchForm(akPlayer, true)

    if AspectToggleSpell != None && !akPlayer.HasSpell(AspectToggleSpell)
        akPlayer.AddSpell(AspectToggleSpell, true)
    endif
    if DevourSoulGemSpell != None && !akPlayer.HasSpell(DevourSoulGemSpell)
        akPlayer.AddSpell(DevourSoulGemSpell, true)
    endif
    if SpellStranglehold != None && !akPlayer.HasSpell(SpellStranglehold)
        akPlayer.AddSpell(SpellStranglehold, true)
    endif
    if RewardWitchOutfit != None
        akPlayer.AddItem(RewardWitchOutfit, 1, false)
    endif
    if Book1Grimoire != None
        akPlayer.AddItem(Book1Grimoire, 1, false)
    endif

    RefreshHungerEffects(akPlayer)
    Debug.Notification("The incomplete seal binds to your blood! You have become a Witch.")
EndFunction

Function TriggerAct2Reliquary(Actor akPlayer)
    if akPlayer == None
        return
    endif
    if GetStage() < 20
        Debug.Notification("Dormant runes line the pedestal. An unfinished ritual beneath Anise's Cabin calls first.")
        return
    endif
    if GetStage() >= 30
        Debug.Notification("The Coven Reliquary stands empty, its power absorbed into your blood.")
        return
    endif
    if AcaQ_IsWitchForm.GetValue() < 1.0
        Debug.Notification("The reliquary rejects your mortal guise. Invoke Aspect of the Witch first.")
        return
    endif

    if BurstExplosion != None
        akPlayer.PlaceAtMe(BurstExplosion, 1, false, false)
    endif
    if VortexShader != None
        VortexShader.Play(akPlayer, 1.5)
    endif
    Game.ShakeCamera(akPlayer, 0.35, 1.0)

    AcaQ_UnlockTier.SetValue(2.0)

    if RewardShearlingOutfit != None
        akPlayer.AddItem(RewardShearlingOutfit, 1, false)
    endif
    if RewardRoyalOutfit != None
        akPlayer.AddItem(RewardRoyalOutfit, 1, false)
    endif
    if SpellUmbralMass != None && !akPlayer.HasSpell(SpellUmbralMass)
        akPlayer.AddSpell(SpellUmbralMass, true)
    endif
    if Book2Ledger != None
        akPlayer.AddItem(Book2Ledger, 1, false)
    endif

    SetObjectiveCompleted(20, true)
    SetStage(30)
    SetObjectiveDisplayed(30, true)
    Debug.Notification("The Coven's vestments and gravity magic awaken within you.")
EndFunction

Function TriggerAct3Altar(Actor akPlayer)
    if akPlayer == None
        return
    endif
    if GetStage() < 30
        Debug.Notification("The marsh altar sleeps beneath cold mist. The Glenmoril Coven's reliquary remains unclaimed.")
        return
    endif
    if GetStage() >= 100
        Debug.Notification("The Ominous Ritual is already sealed.")
        return
    endif
    if AcaQ_IsWitchForm.GetValue() < 1.0
        Debug.Notification("The altar refuses your mortal guise. Invoke Aspect of the Witch to seal the ritual.")
        return
    endif

    if BurstExplosion != None
        akPlayer.PlaceAtMe(BurstExplosion, 1, false, false)
    endif
    if VortexShader != None
        VortexShader.Play(akPlayer, 2.5)
    endif
    Game.ShakeCamera(akPlayer, 0.5, 1.8)

    AcaQ_UnlockTier.SetValue(3.0)

    if RewardStaff != None
        akPlayer.AddItem(RewardStaff, 1, false)
    endif
    if SpellPrismaticBeam != None && !akPlayer.HasSpell(SpellPrismaticBeam)
        akPlayer.AddSpell(SpellPrismaticBeam, true)
    endif
    if Book3Chronicle != None
        akPlayer.AddItem(Book3Chronicle, 1, false)
    endif

    SetObjectiveCompleted(30, true)
    SetStage(100)
    Debug.Notification("The Incomplete Ritual is sealed. The Skull of the Ominous King is yours.")
EndFunction
