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

bool acqLearnedOminousness = false
bool acqLearnedRagnarok = false
bool acqLearnedUmbral = false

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

bool acqWardrobeBusy = false
int acqDressPending = 0
bool acqEyeFollowup = false
bool acqRoyalGranted = false
bool acqWitchPairGranted = false

Armor SavedNormalBodyArmor
Armor SavedNormalHandsArmor
Armor SavedNormalFeetArmor
Armor SavedNormalHeadArmor
bool bSavedNormalArmor = false

; ---------------------------------------------------------------------------
; Form hydration & safe fallbacks (ensures existing saves always work)
; ---------------------------------------------------------------------------
Function EnsureForms()
    if AspectToggleSpell == None
        AspectToggleSpell = Game.GetFormFromFile(0x000811, "AcalyphaWitchQuest.esp") as Spell
    endif
    if SpellStranglehold == None
        SpellStranglehold = Game.GetFormFromFile(0x011836, "AcalyphaSpells.esp") as Spell
    endif
    if SpellUmbralMass == None
        SpellUmbralMass = Game.GetFormFromFile(0x00F099, "AcalyphaSpells.esp") as Spell
    endif
    if SpellPrismaticBeam == None
        SpellPrismaticBeam = Game.GetFormFromFile(0x00C8C5, "AcalyphaSpells.esp") as Spell
    endif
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
    ; Always refresh dark fog records so existing StartGameEnabled saves never stay stuck on old shock FormIDs
    EffectShader fogFX = Game.GetFormFromFile(0x000880, "AcalyphaWitchQuest.esp") as EffectShader
    if fogFX != None
        VortexShader = fogFX
    endif
    Form fogEx = Game.GetFormFromFile(0x000881, "AcalyphaWitchQuest.esp")
    if fogEx != None
        BurstExplosion = fogEx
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
    ; Match body/hands/feet ShaderTintColor (NiOverride Key=7) to the exact same RGB as head/neck!
    int rgb = Math.LogicalAnd(aiARGB, 0x00FFFFFF)
    bool isFemale = true
    ActorBase kb = akPlayer.GetActorBase()
    if kb != None
        isFemale = (kb.GetSex() == 1)
    endif
    NiOverride.AddSkinOverrideInt(akPlayer, isFemale, false, 0x04, 7, -1, rgb, false)
    NiOverride.AddSkinOverrideInt(akPlayer, isFemale, false, 0x08, 7, -1, rgb, false)
    NiOverride.AddSkinOverrideInt(akPlayer, isFemale, false, 0x80, 7, -1, rgb, false)
    NiOverride.AddSkinOverrideInt(akPlayer, isFemale, true, 0x08, 7, -1, rgb, false)
    NiOverride.AddNodeOverrideInt(akPlayer, isFemale, "Body", 7, -1, rgb, false)
    NiOverride.ApplyNodeOverrides(akPlayer)
    NiOverride.ApplySkinOverrides(akPlayer)
EndFunction

Function EnsureCleanHumanHeadTexture(Actor akPlayer, ActorBase akBase)
    if akPlayer == None || akBase == None
        return
    endif
    if AcaQ_IsWitchForm == None || AcaQ_IsWitchForm.GetValue() >= 1.0 || IsBeastOrNonNPCRace(akPlayer)
        return
    endif
    HeadPart humanHead = Game.GetFormFromFile(0x0008B0, "AcalyphaAppearance.esp") as HeadPart
    TextureSet humanTex = Game.GetFormFromFile(0x0008B7, "AcalyphaAppearance.esp") as TextureSet
    if humanHead == None || humanTex == None
        return
    endif
    bool hasHumanHead = false
    int n = akBase.GetNumHeadParts()
    int i = 0
    while i < n
        HeadPart hp = akBase.GetNthHeadPart(i)
        if hp == humanHead
            hasHumanHead = true
        endif
        i += 1
    endwhile
    if !hasHumanHead
        return
    endif
    if OrigHeadTex == None || OrigHeadTex == WitchHeadTex
        OrigHeadTex = humanTex
    endif
    if akBase.GetFaceTextureSet() == None || akBase.GetFaceTextureSet() == WitchHeadTex
        akBase.SetFaceTextureSet(humanTex)
    endif
    if akPlayer.Is3DLoaded()
        bool isFemale = (akBase.GetSex() == 1)
        NetImmerse.SetNodeTextureSet(akPlayer, "FemaleHead", humanTex, false)
        NetImmerse.SetNodeTextureSet(akPlayer, "AcaPl_HeadHuman_HP", humanTex, false)
        NiOverride.AddNodeOverrideTextureSet(akPlayer, isFemale, "FemaleHead", 6, -1, humanTex, false)
        NiOverride.AddNodeOverrideTextureSet(akPlayer, isFemale, "AcaPl_HeadHuman_HP", 6, -1, humanTex, false)
        NiOverride.ApplyNodeOverrides(akPlayer)
    endif
EndFunction

Function PlayTransformFog(Actor akPlayer, bool abDramatic = false)
    if akPlayer == None
        return
    endif
    GlobalVariable fogDur = Game.GetFormFromFile(0x000882, "AcalyphaWitchQuest.esp") as GlobalVariable
    float dur = 1.9
    if fogDur != None && fogDur.GetValue() > 0.3
        dur = fogDur.GetValue()
    endif
    if abDramatic
        dur += 0.7
    endif
    EffectShader fogFX = Game.GetFormFromFile(0x000880, "AcalyphaWitchQuest.esp") as EffectShader
    if fogFX == None
        fogFX = VortexShader
    else
        VortexShader = fogFX
    endif
    Form fogEx = Game.GetFormFromFile(0x000881, "AcalyphaWitchQuest.esp")
    if fogEx == None
        fogEx = BurstExplosion
    else
        BurstExplosion = fogEx
    endif
    if fogEx != None
        akPlayer.PlaceAtMe(fogEx, 1, false, false)
    endif
    if fogFX != None
        fogFX.Play(akPlayer, dur)
    endif
    ; Wait so the dark fog fully engulfs the character before swapping textures/outfits!
    Utility.Wait(0.35)
EndFunction

bool Function IsSyncArmor(Form akItem)
    if akItem == None
        return false
    endif
    int id = Math.LogicalAnd(akItem.GetFormID(), 0x00FFFFFF)
    return (id >= 0x000890 && id <= 0x00089A)
EndFunction

Function AcqEnsureSyncItem(Actor p, Armor item, bool shouldWear)
    if p == None || item == None
        return
    endif
    if shouldWear
        if p.GetItemCount(item) < 1
            p.AddItem(item, 1, true)
        endif
        if !p.IsEquipped(item)
            ; NEVER set abPreventRemoval=true — it locks Slots 32/33/37 so no outfit can equip!
            p.EquipItem(item, false, true)
        endif
    else
        if p.IsEquipped(item)
            p.UnequipItem(item, false, true)
        endif
    endif
EndFunction

Function AcqUnlockAllSyncItems(Actor p)
    if p == None
        return
    endif
    int fid = 0x000890
    while fid <= 0x00089A
        Armor item = Game.GetFormFromFile(fid, "AcalyphaWitchQuest.esp") as Armor
        if item != None && p.IsEquipped(item)
            p.UnequipItem(item, false, true)
        endif
        fid += 1
    endwhile
EndFunction

Function AcqUnlockBodySyncItems(Actor p)
    if p == None
        return
    endif
    int fid = 0x000891
    while fid <= 0x000896
        Armor item = Game.GetFormFromFile(fid, "AcalyphaWitchQuest.esp") as Armor
        if item != None && p.IsEquipped(item)
            p.UnequipItem(item, false, true)
        endif
        fid += 1
    endwhile
EndFunction

Function AcqSyncMultiplayerBodyAndHorns(Actor akPlayer)
    if akPlayer == None || AcaQ_IsWitchForm == None
        return
    endif
    Armor horns = Game.GetFormFromFile(0x000890, "AcalyphaWitchQuest.esp") as Armor
    Armor torsoPlain = Game.GetFormFromFile(0x000891, "AcalyphaWitchQuest.esp") as Armor
    Armor torsoHuman = Game.GetFormFromFile(0x000892, "AcalyphaWitchQuest.esp") as Armor
    Armor torsoWitch = Game.GetFormFromFile(0x000893, "AcalyphaWitchQuest.esp") as Armor
    Armor handsHuman = Game.GetFormFromFile(0x000894, "AcalyphaWitchQuest.esp") as Armor
    Armor handsWitch = Game.GetFormFromFile(0x000895, "AcalyphaWitchQuest.esp") as Armor
    Armor feetShared = Game.GetFormFromFile(0x000896, "AcalyphaWitchQuest.esp") as Armor
    Armor beaconHuman = Game.GetFormFromFile(0x000897, "AcalyphaWitchQuest.esp") as Armor
    Armor beaconVamp = Game.GetFormFromFile(0x000899, "AcalyphaWitchQuest.esp") as Armor
    Armor beaconWitch = Game.GetFormFromFile(0x00089A, "AcalyphaWitchQuest.esp") as Armor

    if IsBeastOrNonNPCRace(akPlayer)
        AcqEnsureSyncItem(akPlayer, horns, false)
        AcqEnsureSyncItem(akPlayer, beaconHuman, false)
        AcqEnsureSyncItem(akPlayer, beaconVamp, false)
        AcqEnsureSyncItem(akPlayer, beaconWitch, false)
        AcqEnsureSyncItem(akPlayer, torsoPlain, false)
        AcqEnsureSyncItem(akPlayer, torsoHuman, false)
        AcqEnsureSyncItem(akPlayer, torsoWitch, false)
        AcqEnsureSyncItem(akPlayer, handsHuman, false)
        AcqEnsureSyncItem(akPlayer, handsWitch, false)
        AcqEnsureSyncItem(akPlayer, feetShared, false)
        return
    endif

    bool isWitch = (AcaQ_IsWitchForm.GetValue() >= 1.0)
    bool isVamp = IsPlayerVampire(akPlayer)
    bool hasRitual = (AspectToggleSpell != None && akPlayer.HasSpell(AspectToggleSpell))

    ActorBase sb = akPlayer.GetActorBase()
    Armor curSkin = None
    if sb != None
        curSkin = sb.GetSkin()
    endif
    Armor markedSkin = Game.GetFormFromFile(0x0008B6, "AcalyphaAppearance.esp") as Armor
    Armor plainSkin = Game.GetFormFromFile(0x0008BA, "AcalyphaAppearance.esp") as Armor
    bool isAcaNormal = (curSkin != None && (curSkin == markedSkin || curSkin == plainSkin))

    ; Do NOT force female Acalypha sync body/hands/feet/beacons onto non-Acalypha characters in Normal Form
    if !isWitch && !isAcaNormal
        AcqEnsureSyncItem(akPlayer, horns, false)
        AcqEnsureSyncItem(akPlayer, beaconHuman, false)
        AcqEnsureSyncItem(akPlayer, beaconVamp, false)
        AcqEnsureSyncItem(akPlayer, beaconWitch, false)
        AcqEnsureSyncItem(akPlayer, torsoPlain, false)
        AcqEnsureSyncItem(akPlayer, torsoHuman, false)
        AcqEnsureSyncItem(akPlayer, torsoWitch, false)
        AcqEnsureSyncItem(akPlayer, handsHuman, false)
        AcqEnsureSyncItem(akPlayer, handsWitch, false)
        AcqEnsureSyncItem(akPlayer, feetShared, false)
        return
    endif

    ; Horns belong exclusively to Witch Form
    AcqEnsureSyncItem(akPlayer, horns, isWitch)

    ; Invisible state beacons (Slot 61) synced natively by Skyrim Together Reborn
    AcqEnsureSyncItem(akPlayer, beaconWitch, isWitch)
    AcqEnsureSyncItem(akPlayer, beaconVamp, !isWitch && isVamp)
    AcqEnsureSyncItem(akPlayer, beaconHuman, !isWitch && !isVamp)

    ; Body/Hands/Feet sync pieces (only occupy slots that are empty or already hold a sync piece)
    Form worn32 = akPlayer.GetWornForm(0x04)
    bool slot32Free = (worn32 == None || IsSyncArmor(worn32))
    if isWitch
        AcqEnsureSyncItem(akPlayer, torsoPlain, false)
        AcqEnsureSyncItem(akPlayer, torsoHuman, false)
        if slot32Free
            AcqEnsureSyncItem(akPlayer, torsoWitch, true)
        endif
    else
        AcqEnsureSyncItem(akPlayer, torsoWitch, false)
        if (markedSkin != None && curSkin == markedSkin) || hasRitual
            AcqEnsureSyncItem(akPlayer, torsoPlain, false)
            if slot32Free
                AcqEnsureSyncItem(akPlayer, torsoHuman, true)
            endif
        else
            AcqEnsureSyncItem(akPlayer, torsoHuman, false)
            if slot32Free
                AcqEnsureSyncItem(akPlayer, torsoPlain, true)
            endif
        endif
    endif

    Form worn33 = akPlayer.GetWornForm(0x08)
    bool slot33Free = (worn33 == None || IsSyncArmor(worn33))
    if isWitch
        AcqEnsureSyncItem(akPlayer, handsHuman, false)
        if slot33Free
            AcqEnsureSyncItem(akPlayer, handsWitch, true)
        endif
    else
        AcqEnsureSyncItem(akPlayer, handsWitch, false)
        if slot33Free
            AcqEnsureSyncItem(akPlayer, handsHuman, true)
        endif
    endif

    Form worn37 = akPlayer.GetWornForm(0x80)
    bool slot37Free = (worn37 == None || IsSyncArmor(worn37))
    if slot37Free
        AcqEnsureSyncItem(akPlayer, feetShared, true)
    endif
EndFunction

Function SaveNormalOutfitBeforeWitch(Actor akPlayer)
    if akPlayer == None
        return
    endif
    Armor royal = RewardRoyalOutfit
    Armor royalCL = Game.GetFormFromFile(0x001109, "AcalyphaItems.esp") as Armor
    Armor royalPL = Game.GetFormFromFile(0x00110A, "AcalyphaItems.esp") as Armor

    SavedNormalBodyArmor = None
    SavedNormalHandsArmor = None
    SavedNormalFeetArmor = None
    SavedNormalHeadArmor = None

    Form w52 = akPlayer.GetWornForm(0x00400000)
    if w52 != None && !IsSyncArmor(w52) && (w52 == royal || w52 == royalCL || w52 == royalPL)
        SavedNormalBodyArmor = w52 as Armor
    else
        Form w32 = akPlayer.GetWornForm(0x04)
        if w32 != None && !IsSyncArmor(w32) && (WitchArmorsList == None || !WitchArmorsList.HasForm(w32))
            SavedNormalBodyArmor = w32 as Armor
        endif
    endif
    Form w33 = akPlayer.GetWornForm(0x08)
    if w33 != None && !IsSyncArmor(w33) && (WitchArmorsList == None || !WitchArmorsList.HasForm(w33))
        SavedNormalHandsArmor = w33 as Armor
    endif
    Form w37 = akPlayer.GetWornForm(0x80)
    if w37 != None && !IsSyncArmor(w37) && (WitchArmorsList == None || !WitchArmorsList.HasForm(w37))
        SavedNormalFeetArmor = w37 as Armor
    endif
    Form w30 = akPlayer.GetWornForm(0x01)
    if w30 != None && !IsSyncArmor(w30) && (WitchArmorsList == None || !WitchArmorsList.HasForm(w30))
        SavedNormalHeadArmor = w30 as Armor
    endif
    bSavedNormalArmor = true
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

; The Z power controls the human back even on older saves and after a cure.
; Leave external skins, the viewer, and the actual Witch skin alone.
Armor Function AcqHumanSkin(Actor p, Armor current)
    if current == None || AspectToggleSpell == None
        return current
    endif
    Armor marked = Game.GetFormFromFile(0x0008B6, "AcalyphaAppearance.esp") as Armor
    Armor plain = Game.GetFormFromFile(0x0008BA, "AcalyphaAppearance.esp") as Armor
    if marked == None || plain == None || (current != marked && current != plain)
        return current
    endif
    if p.HasSpell(AspectToggleSpell)
        return marked
    endif
    return plain
EndFunction

Function AcqSyncHumanBack(Actor p)
    if p == None || AcaQ_IsWitchForm.GetValue() >= 1.0 || IsBeastOrNonNPCRace(p)
        return
    endif
    ActorBase baseNPC = p.GetActorBase()
    if baseNPC == None
        return
    endif
    Armor current = baseNPC.GetSkin()
    Armor wanted = AcqHumanSkin(p, current)
    if current != wanted
        OrigSkin = wanted
        baseNPC.SetSkin(wanted)
        p.QueueNiNodeUpdate()
        AcqRoyalBack(p)
    endif
EndFunction

; A pre-ritual vampire can already wear Royal. Its bodice has its own
; skin material. Change only its normal on this player after the mesh loads.
Function AcqRoyalBack(Actor p)
    ; Obsolete in v0.8.0: Royal outfit now uses Slot 52 with its embedded skin mesh detached,
    ; so the player's real Slot 32 body renders automatically with zero back-mark bleed!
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
            humanSkin = AcqHumanSkin(akPlayer, humanSkin)
            kBase.SetSkin(humanSkin)
            OrigSkin = humanSkin
            akPlayer.QueueNiNodeUpdate()
        endif
    endif
    AcqSyncHumanBack(akPlayer)
    if AcaQ_IsWitchForm.GetValue() < 1.0 && !IsBeastOrNonNPCRace(akPlayer) && akPlayer.GetActorBase() != None
        EnsureCleanHumanHeadTexture(akPlayer, akPlayer.GetActorBase())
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
; Only read hair from a player choice, never a transient beast or race swap.
; Updating the human face snapshot while transformed would bake in the witch face.
Function AcqRememberPlayerHair(Actor akPlayer)
    ActorBase hairBase = akPlayer.GetActorBase()
    if hairBase == None || IsBeastOrNonNPCRace(akPlayer)
        return
    endif
    int idx = hairBase.GetNumHeadParts()
    while idx > 0
        idx -= 1
        HeadPart part = hairBase.GetNthHeadPart(idx)
        if part != None && !part.IsExtraPart() && part.GetType() == 3
            OrigHair = part
            OrigHairColor = hairBase.GetHairColor()
            return
        endif
    endwhile
EndFunction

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
        AcqRememberPlayerHair(akPlayer)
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
        if curHp != None && !curHp.IsExtraPart() && curHp.GetType() == aiType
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
        if curHp != None && !curHp.IsExtraPart()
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
        elseif curHp != None && IsDawnguardVampireHead(curHp)
            if WitchNoScar != None
                akBase.SetNthHeadPart(WitchNoScar, i)
                akPlayer.ReplaceHeadPart(curHp, WitchNoScar)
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

Function ApplyWeightSafe(Actor akPlayer, ActorBase akBase, float afNewWeight)
    if akPlayer == None || akBase == None
        return
    endif
    float oldWeight = akBase.GetWeight()
    float neckDelta = (oldWeight / 100.0) - (afNewWeight / 100.0)
    akBase.SetWeight(afNewWeight)
    akPlayer.UpdateWeight(neckDelta)
EndFunction

bool Function HasSingleExpectedHeadPart(ActorBase akBase, int aiType, HeadPart akExpected)
    if akBase == None || akExpected == None
        return true
    endif
    int matches = 0
    int totalOfType = 0
    int n = akBase.GetNumHeadParts()
    int i = 0
    while i < n
        HeadPart hp = akBase.GetNthHeadPart(i)
        if hp != None && !hp.IsExtraPart() && hp.GetType() == aiType
            totalOfType += 1
            if hp == akExpected
                matches += 1
            endif
        endif
        i += 1
    endwhile
    return (totalOfType == 1 && matches == 1)
EndFunction

Function RestoreMortalHeadAndMorphs(Actor akPlayer, ActorBase akBase)
    if akPlayer == None || akBase == None
        return
    endif
    if bSavedRaceSex
        ApplyWeightSafe(akPlayer, akBase, OrigWeight)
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
            elseif ot == 2 && akNewEyes != None && ovHp != akNewEyes && !ovHp.IsExtraPart()
                akPlayer.ReplaceHeadPart(ovHp, akNewEyes)
            endif
        endif
        oi += 1
    endwhile
EndFunction

; The saved eye slot and the eye mesh can disagree after a race overlay or
; a weight rebuild. Update only the player's eyes after the last rebuild.
HeadPart Function AcqRedEyes(ActorBase baseNPC)
    if baseNPC.GetSex() == 0 && VampireEyesRedM != None
        return VampireEyesRedM
    endif
    return VampireEyesRedF
EndFunction

bool Function AcqCanRefreshEyes(Actor p, bool witch)
    if p == None || bBusy || AcaQ_IsWitchForm == None || witch != (AcaQ_IsWitchForm.GetValue() >= 1.0)
        return false
    endif
    if !p.Is3DLoaded() || p.IsDead() || IsBeastOrNonNPCRace(p) || !IsPlayerVampire(p)
        return false
    endif
    return !UI.IsMenuOpen("RaceSex Menu") && !UI.IsMenuOpen("RaceSexMenu")
EndFunction

Function AcqFinishEyes(Actor p, bool witch)
    if !AcqCanRefreshEyes(p, witch)
        return
    endif
    ActorBase baseNPC = p.GetActorBase()
    if baseNPC == None
        return
    endif
    HeadPart red = AcqRedEyes(baseNPC)
    HeadPart target = red
    TextureSet eyeTex = None
    if witch
        target = WitchEyes
        eyeTex = Game.GetFormFromFile(0x000804, "AcalyphaAppearance.esp") as TextureSet
    else
        eyeTex = Game.GetFormFromFile(0x000860, "AcalyphaWitchQuest.esp") as TextureSet
    endif
    if target == None
        return
    endif
    if !HasSingleExpectedHeadPart(baseNPC, 2, target)
        SetSingleHeadPartByType(p, baseNPC, 2, target)
    endif

    ; ReplaceHeadPart affects the loaded mesh even if the base is already right.
    if witch
        if red != None && red != target
            p.ReplaceHeadPart(red, target)
        endif
    else
        if WitchEyes != None && WitchEyes != target
            p.ReplaceHeadPart(WitchEyes, target)
        endif
        HeadPart white = Game.GetFormFromFile(0x000813, "AcalyphaAppearance.esp") as HeadPart
        if white != None && white != target
            p.ReplaceHeadPart(white, target)
        endif
    endif
    ReplaceOverlayHeadParts(p, baseNPC, None, None, target)

    ; SKSE queues the mesh change. Recheck the form before touching its texture.
    Utility.Wait(0.10)
    if eyeTex != None && AcqCanRefreshEyes(p, witch)
        p.SetEyeTexture(eyeTex)
        ; Some FaceGen overlays keep the source shape name after the swap.
        ; SetNodeTextureSet ignores missing shapes and only edits the loaded 3D.
        if !witch && baseNPC.GetSex() == 1
            NetImmerse.SetNodeTextureSet(p, "DawnEyesFemaleV2", eyeTex, false)
            NetImmerse.SetNodeTextureSet(p, "AcaPl_EyesBlue_HP", eyeTex, false)
            NetImmerse.SetNodeTextureSet(p, "AcaPl_EyesWhite_HP", eyeTex, false)
            NetImmerse.SetNodeTextureSet(p, "AcaQ_VampireEyesRedF_HP", eyeTex, false)
        endif
    endif
EndFunction

Function AcqAfterEyeRebuild(Actor p, bool witch)
    if !IsPlayerVampire(p)
        return
    endif
    ; Wait until the outfit and face have both finished switching.
    Utility.Wait(0.30)
    if bBusy || witch != (AcaQ_IsWitchForm.GetValue() >= 1.0)
        return
    endif
    AcqFinishEyes(p, witch)
    ; One follow-up on the existing player-alias update handles late 3D loads.
    acqEyeFollowup = true
EndFunction

Function PollPlayerState(Actor akPlayer)
    if akPlayer == None
        return
    endif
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

    AcqSyncHumanBack(akPlayer)
    if AcaQ_IsWitchForm.GetValue() < 1.0 && !IsBeastOrNonNPCRace(akPlayer) && akPlayer.GetActorBase() != None
        EnsureCleanHumanHeadTexture(akPlayer, akPlayer.GetActorBase())
    endif

    if acqEyeFollowup && akPlayer.Is3DLoaded()
        acqEyeFollowup = false
        AcqFinishEyes(akPlayer, AcaQ_IsWitchForm.GetValue() >= 1.0)
        return
    endif

    ; A later Sacrosanct conversion can also change the base eye slot.
    if !IsBeastOrNonNPCRace(akPlayer) && AcaQ_IsWitchForm.GetValue() < 1.0 && IsPlayerVampire(akPlayer)
        EnsureForms()
        ActorBase kvb = akPlayer.GetActorBase()
        if kvb != None
            HeadPart wantEyes = AcqRedEyes(kvb)
            if wantEyes != None && !HasSingleExpectedHeadPart(kvb, 2, wantEyes)
                ApplyVampireNormalAppearance(akPlayer)
                return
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
    acqEyeFollowup = false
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
        HeadPart vampEyes = AcqRedEyes(kBase)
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
        bool repairedV = false
        if needFaceFix && targetFace != None && !HasSingleExpectedHeadPart(kBase, 1, targetFace)
            SetSingleHeadPartByType(akPlayer, kBase, 1, targetFace)
            ReplaceAllVampireAndVanillaHeads(akPlayer, targetFace)
            repairedV = true
        endif
        if needFaceFix && targetMouth != None && !HasSingleExpectedHeadPart(kBase, 0, targetMouth)
            SetSingleHeadPartByType(akPlayer, kBase, 0, targetMouth)
            ReplaceBeastAndDefaultMouths(akPlayer, targetMouth)
            repairedV = true
        endif
        if vampEyes != None && !HasSingleExpectedHeadPart(kBase, 2, vampEyes)
            SetSingleHeadPartByType(akPlayer, kBase, 2, vampEyes)
            ReplaceVanillaVampireEyes(akPlayer, vampEyes)
            if OrigEyes != None && OrigEyes != vampEyes
                akPlayer.ReplaceHeadPart(OrigEyes, vampEyes)
            endif
            if acaHumanEyes != None && acaHumanEyes != vampEyes
                akPlayer.ReplaceHeadPart(acaHumanEyes, vampEyes)
            endif
            repairedV = true
        endif
        if kBase.GetNumOverlayHeadParts() > 0
            if needFaceFix
                ReplaceOverlayHeadParts(akPlayer, kBase, targetMouth, targetFace, vampEyes)
            else
                ReplaceOverlayHeadParts(akPlayer, kBase, None, None, vampEyes)
            endif
            repairedV = true
        endif
        if repairedV
            if needFaceFix
                ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, targetFace, vampEyes)
            else
                ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, None, vampEyes)
            endif
            akPlayer.UpdateWeight(0.0)
            akPlayer.QueueNiNodeUpdate()
            Utility.Wait(0.2)
            Game.UpdateTintMaskColors()
        else
            akPlayer.UpdateWeight(0.0)
            Game.UpdateTintMaskColors()
        endif
    endif

    AcqRoyalBack(akPlayer)
    DumpHeadDebug("ApplyVamp_OUT", akPlayer)
    LastObservedRace = akPlayer.GetRace()
    bInitObservedRace = true
    bWasVampire = true
    bBusy = false
    AcqAfterEyeRebuild(akPlayer, false)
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
            AcqSyncOutfits(akPlayer)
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
            bBusy = false
            AcqSyncOutfits(akPlayer)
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
        AcqRememberPlayerHair(akPlayer)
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
                AcqStripArmor(akPlayer, f)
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
    acqEyeFollowup = false
    EnsureForms()

    if !IsBeastOrNonNPCRace(akPlayer)
        SaveOriginalAppearance(akPlayer, false)
        SaveNormalOutfitBeforeWitch(akPlayer)
    endif

    PlayTransformFog(akPlayer, abDramatic)

    if abDramatic
        Game.ShakeCamera(akPlayer, 0.45, 1.5)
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
        ApplyWeightSafe(akPlayer, kBase, 0.0)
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
        if OrigHair != None && !HasSingleExpectedHeadPart(kBase, 3, OrigHair)
            SetSingleHeadPartByType(akPlayer, kBase, 3, OrigHair)
        endif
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
        if OrigHairColor != None
            kBase.SetHairColor(OrigHairColor)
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
        bool repairedW = false
        if WitchMouth != None && !HasSingleExpectedHeadPart(kBase, 0, WitchMouth)
            SetSingleHeadPartByType(akPlayer, kBase, 0, WitchMouth)
            ReplaceBeastAndDefaultMouths(akPlayer, WitchMouth)
            repairedW = true
        endif
        if WitchFace != None && !HasSingleExpectedHeadPart(kBase, 1, WitchFace)
            SetSingleHeadPartByType(akPlayer, kBase, 1, WitchFace)
            ReplaceAllVampireAndVanillaHeads(akPlayer, WitchFace)
            repairedW = true
        endif
        if WitchEyes != None && !HasSingleExpectedHeadPart(kBase, 2, WitchEyes)
            SetSingleHeadPartByType(akPlayer, kBase, 2, WitchEyes)
            ReplaceVanillaVampireEyes(akPlayer, WitchEyes)
            repairedW = true
        endif
        if OrigHair != None && !HasSingleExpectedHeadPart(kBase, 3, OrigHair)
            SetSingleHeadPartByType(akPlayer, kBase, 3, OrigHair)
            repairedW = true
        endif
        if WitchBrows != None && !HasSingleExpectedHeadPart(kBase, 6, WitchBrows)
            SetSingleHeadPartByType(akPlayer, kBase, 6, WitchBrows)
            repairedW = true
        endif
        if kBase.GetNumOverlayHeadParts() > 0
            ReplaceOverlayHeadParts(akPlayer, kBase, WitchMouth, WitchFace, WitchEyes)
            repairedW = true
        endif
        if repairedW
            ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, WitchFace, WitchEyes)
            akPlayer.UpdateWeight(0.0)
            akPlayer.QueueNiNodeUpdate()
            Utility.Wait(0.2)
            Game.UpdateTintMaskColors()
        else
            akPlayer.UpdateWeight(0.0)
            Game.UpdateTintMaskColors()
        endif
    endif

    DumpHeadDebug("ApplyWitch_OUT", akPlayer)
    LastObservedRace = akPlayer.GetRace()
    bInitObservedRace = true
    bWasVampire = bIsVamp
    acqDressPending = 0
    AcaQ_IsWitchForm.SetValue(1.0)
    AcqSyncSpells(akPlayer)
    bBusy = false
    AcqUnlockBodySyncItems(akPlayer)
    AcqSyncOutfits(akPlayer)
    if RewardWitchOutfit != None && akPlayer.GetItemCount(RewardWitchOutfit) > 0 && !akPlayer.IsEquipped(RewardWitchOutfit)
        akPlayer.EquipItem(RewardWitchOutfit, false, true)
    endif
    AcqSyncMultiplayerBodyAndHorns(akPlayer)
    AcqAfterEyeRebuild(akPlayer, true)
EndFunction

Function ApplyNormalForm(Actor akPlayer)
    if akPlayer == None || bBusy
        return
    endif
    bBusy = true
    acqEyeFollowup = false
    EnsureForms()

    ; Play dark fog FIRST so it fully hides texture/outfit swaps (zero naked frames!)
    PlayTransformFog(akPlayer, false)

    bool bIsVamp = IsPlayerVampire(akPlayer)

    ; Unlock any body/hands/feet sync pieces before equipping destination outfit
    AcqUnlockBodySyncItems(akPlayer)

    ; Equip destination outfit BEFORE unequipping Witch gear so the player is NEVER naked
    if bIsVamp
        if RewardRoyalOutfit != None
            AcqGiveRoyal(akPlayer)
            if akPlayer.GetItemCount(RewardRoyalOutfit) > 0 && !akPlayer.IsEquipped(RewardRoyalOutfit)
                akPlayer.EquipItem(RewardRoyalOutfit, false, true)
            endif
        endif
    elseif bSavedNormalArmor
        if SavedNormalBodyArmor != None && akPlayer.GetItemCount(SavedNormalBodyArmor) > 0
            akPlayer.EquipItem(SavedNormalBodyArmor, false, true)
        endif
        if SavedNormalHandsArmor != None && akPlayer.GetItemCount(SavedNormalHandsArmor) > 0
            akPlayer.EquipItem(SavedNormalHandsArmor, false, true)
        endif
        if SavedNormalFeetArmor != None && akPlayer.GetItemCount(SavedNormalFeetArmor) > 0
            akPlayer.EquipItem(SavedNormalFeetArmor, false, true)
        endif
        if SavedNormalHeadArmor != None && akPlayer.GetItemCount(SavedNormalHeadArmor) > 0
            akPlayer.EquipItem(SavedNormalHeadArmor, false, true)
        endif
    endif

    UnequipAllWitchGear(akPlayer)
    Armor horns = Game.GetFormFromFile(0x000890, "AcalyphaWitchQuest.esp") as Armor
    if horns != None && akPlayer.IsEquipped(horns)
        akPlayer.UnequipItem(horns, false, true)
    endif

    ; Strip PO3_SKINTINT before race revert so kFaceGenRGBTint is never stuck on Normal Form
    PO3_SKSEFunctions.ResetActor3D(akPlayer, "PO3_SKINTINT")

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
            OrigSkin = AcqHumanSkin(akPlayer, OrigSkin)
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
            HeadPart vampEyes = AcqRedEyes(kBase)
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
            bool repairedNV = false
            if OrigMouth != None && !HasSingleExpectedHeadPart(kBase, 0, OrigMouth)
                SetSingleHeadPartByType(akPlayer, kBase, 0, OrigMouth)
                ReplaceBeastAndDefaultMouths(akPlayer, OrigMouth)
                if WitchMouth != None && OrigMouth != WitchMouth
                    akPlayer.ReplaceHeadPart(WitchMouth, OrigMouth)
                endif
                repairedNV = true
            endif
            if OrigFace != None && !HasSingleExpectedHeadPart(kBase, 1, OrigFace)
                SetSingleHeadPartByType(akPlayer, kBase, 1, OrigFace)
                ReplaceAllVampireAndVanillaHeads(akPlayer, OrigFace)
                repairedNV = true
            endif
            if vampEyes != None && !HasSingleExpectedHeadPart(kBase, 2, vampEyes)
                SetSingleHeadPartByType(akPlayer, kBase, 2, vampEyes)
                ReplaceVanillaVampireEyes(akPlayer, vampEyes)
                repairedNV = true
            endif
            if OrigHair != None && !HasSingleExpectedHeadPart(kBase, 3, OrigHair)
                SetSingleHeadPartByType(akPlayer, kBase, 3, OrigHair)
                repairedNV = true
            endif
            if OrigBrows != None && !HasSingleExpectedHeadPart(kBase, 6, OrigBrows)
                SetSingleHeadPartByType(akPlayer, kBase, 6, OrigBrows)
                repairedNV = true
            endif
            if kBase.GetNumOverlayHeadParts() > 0
                ReplaceOverlayHeadParts(akPlayer, kBase, OrigMouth, OrigFace, vampEyes)
                repairedNV = true
            endif
            if repairedNV
                ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, OrigFace, vampEyes)
                akPlayer.UpdateWeight(0.0)
                akPlayer.QueueNiNodeUpdate()
                Utility.Wait(0.2)
                Game.UpdateTintMaskColors()
            else
                akPlayer.UpdateWeight(0.0)
                Game.UpdateTintMaskColors()
            endif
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
            bool repairedNM = false
            if OrigMouth != None && !HasSingleExpectedHeadPart(kBase, 0, OrigMouth)
                SetSingleHeadPartByType(akPlayer, kBase, 0, OrigMouth)
                ReplaceBeastAndDefaultMouths(akPlayer, OrigMouth)
                if WitchMouth != None && OrigMouth != WitchMouth
                    akPlayer.ReplaceHeadPart(WitchMouth, OrigMouth)
                endif
                repairedNM = true
            endif
            if OrigFace != None && !HasSingleExpectedHeadPart(kBase, 1, OrigFace)
                SetSingleHeadPartByType(akPlayer, kBase, 1, OrigFace)
                ReplaceAllVampireAndVanillaHeads(akPlayer, OrigFace)
                repairedNM = true
            endif
            if OrigEyes != None && !HasSingleExpectedHeadPart(kBase, 2, OrigEyes)
                SetSingleHeadPartByType(akPlayer, kBase, 2, OrigEyes)
                repairedNM = true
            endif
            if OrigHair != None && !HasSingleExpectedHeadPart(kBase, 3, OrigHair)
                SetSingleHeadPartByType(akPlayer, kBase, 3, OrigHair)
                repairedNM = true
            endif
            if OrigBrows != None && !HasSingleExpectedHeadPart(kBase, 6, OrigBrows)
                SetSingleHeadPartByType(akPlayer, kBase, 6, OrigBrows)
                repairedNM = true
            endif
            if kBase.GetNumOverlayHeadParts() > 0
                ReplaceOverlayHeadParts(akPlayer, kBase, OrigMouth, OrigFace, OrigEyes)
                repairedNM = true
            endif
            if repairedNM
                ScrubDuplicateFaceAndEyeSlots(akPlayer, kBase, OrigFace, OrigEyes)
                akPlayer.UpdateWeight(0.0)
                akPlayer.QueueNiNodeUpdate()
                Utility.Wait(0.2)
                if bSavedSkinTint0
                    Game.UpdateTintMaskColors()
                endif
            else
                akPlayer.UpdateWeight(0.0)
                if bSavedSkinTint0
                    Game.UpdateTintMaskColors()
                endif
            endif
        endif
    endif

    DumpHeadDebug("ApplyNormal_OUT", akPlayer)
    LastObservedRace = akPlayer.GetRace()
    bInitObservedRace = true
    bWasVampire = bIsVamp
    acqDressPending = 0
    AcaQ_IsWitchForm.SetValue(0.0)
    EnsureHumanSkinIfHumanPreset(akPlayer)
    if akPlayer.GetActorBase() != None
        EnsureCleanHumanHeadTexture(akPlayer, akPlayer.GetActorBase())
    endif
    AcqSyncSpells(akPlayer)
    Debug.Notification("Your mortal form returns. The Covenant's relics fall dormant.")
    bBusy = false
    AcqUnlockBodySyncItems(akPlayer)
    AcqSyncOutfits(akPlayer)
    ; Re-verify normal/royal outfit is equipped after SetRace/sexchange
    if bIsVamp
        if RewardRoyalOutfit != None && akPlayer.GetItemCount(RewardRoyalOutfit) > 0 && !akPlayer.IsEquipped(RewardRoyalOutfit)
            akPlayer.EquipItem(RewardRoyalOutfit, false, true)
        endif
    elseif bSavedNormalArmor
        if SavedNormalBodyArmor != None && akPlayer.GetItemCount(SavedNormalBodyArmor) > 0 && !akPlayer.IsEquipped(SavedNormalBodyArmor)
            akPlayer.EquipItem(SavedNormalBodyArmor, false, true)
        endif
        if SavedNormalHandsArmor != None && akPlayer.GetItemCount(SavedNormalHandsArmor) > 0 && !akPlayer.IsEquipped(SavedNormalHandsArmor)
            akPlayer.EquipItem(SavedNormalHandsArmor, false, true)
        endif
        if SavedNormalFeetArmor != None && akPlayer.GetItemCount(SavedNormalFeetArmor) > 0 && !akPlayer.IsEquipped(SavedNormalFeetArmor)
            akPlayer.EquipItem(SavedNormalFeetArmor, false, true)
        endif
        if SavedNormalHeadArmor != None && akPlayer.GetItemCount(SavedNormalHeadArmor) > 0 && !akPlayer.IsEquipped(SavedNormalHeadArmor)
            akPlayer.EquipItem(SavedNormalHeadArmor, false, true)
        endif
    endif
    AcqSyncMultiplayerBodyAndHorns(akPlayer)
    AcqAfterEyeRebuild(akPlayer, false)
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

    ; Remove obsolete Devour Soul Gem power (replaced by AcaGemMeals [E] Eat in inventory)
    if DevourSoulGemSpell != None && akPlayer.HasSpell(DevourSoulGemSpell)
        akPlayer.RemoveSpell(DevourSoulGemSpell)
    endif

    if !IsBeastOrNonNPCRace(akPlayer)
        ; ALWAYS purge any leftover PO3_SKINTINT baked into older saves (permanently prevents RaceSexMenu CTD)
        PO3_SKSEFunctions.ResetActor3D(akPlayer, "PO3_SKINTINT")

        if AcaQ_IsWitchForm.GetValue() < 1.0
            EnsureHumanSkinIfHumanPreset(akPlayer)
            if akPlayer.GetActorBase() != None
                EnsureCleanHumanHeadTexture(akPlayer, akPlayer.GetActorBase())
            endif
            if !bSavedOriginal
                SaveOriginalAppearance(akPlayer, false)
            else
                AcqRememberPlayerHair(akPlayer)
            endif
            if IsPlayerVampire(akPlayer)
                ApplyVampireNormalAppearance(akPlayer)
            else
                int humanTone = -2896451
                if bSavedSkinTint0 && OrigSkinTint0 != 0
                    humanTone = OrigSkinTint0
                endif
                ApplyNativeSkinTone(akPlayer, humanTone)
                Game.UpdateTintMaskColors()
            endif
            UnequipAllWitchGear(akPlayer)
        else
            ; In Witch Form on load: ensure native porcelain tinting is active (zero PO3_SKINTINT)
            bWasVampire = IsPlayerVampire(akPlayer)
            ActorBase hairBase = akPlayer.GetActorBase()
            if hairBase != None
                if OrigHair != None && !HasSingleExpectedHeadPart(hairBase, 3, OrigHair)
                    SetSingleHeadPartByType(akPlayer, hairBase, 3, OrigHair)
                endif
                if OrigHairColor != None && hairBase.GetHairColor() != OrigHairColor
                    hairBase.SetHairColor(OrigHairColor)
                    Game.UpdateHairColor()
                endif
            endif
            ApplyNativeSkinTone(akPlayer, -7030063)
            Game.UpdateTintMaskColors()
            akPlayer.QueueNiNodeUpdate()
            Utility.Wait(0.35)
            Game.UpdateTintMaskColors()
            AcqAfterEyeRebuild(akPlayer, true)
        endif
    endif

    AcqUnlockAllSyncItems(akPlayer)
    AcqSyncMultiplayerBodyAndHorns(akPlayer)
    LastObservedRace = akPlayer.GetRace()
    bInitObservedRace = true

    ; Strip the four obsolete Witchy hunger abilities (replaced by standalone Hunger.esp)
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
EndFunction

; ---------------------------------------------------------------------------
; Legacy Hunger / Devour Stubs (replaced by standalone Hunger 1.1.2 + AcaGemMeals)
; Kept with original signatures for save compatibility.
; ---------------------------------------------------------------------------
bool Function IsHungerSystemActive(Actor akPlayer)
    return false
EndFunction

Function SnapshotSurvivalHunger(Actor akPlayer)
EndFunction

Function AdjustSurvivalHunger(float afDelta)
EndFunction

Function RefreshHungerEffects(Actor akPlayer)
EndFunction

Function TickHunger(Actor akPlayer)
EndFunction

Function CheckSacrosanctBloodFeed(Actor akPlayer)
EndFunction

Function HandleFoodConsumed(Actor akPlayer, Form akFood)
EndFunction

bool Function TryConsumeFilledGem(Actor akPlayer, int aiFilledFid, int aiEmptyFid, bool abIsBlack, float afHungerAmt, float afSurvAmt)
    return false
EndFunction

Function OpenDevourSoulGemMenu(Actor akPlayer)
EndFunction

; ---------------------------------------------------------------------------
; AIO Outfit / Private Wardrobe Management (Royal for Vampires, Witch Pair Stash)
; ---------------------------------------------------------------------------
bool Function AcqRejectArmor(Actor p, Form gear, FormList restricted)
    if gear == RewardRoyalOutfit && IsPlayerVampire(p)
        return false
    endif
    return restricted.HasForm(gear)
EndFunction

Function AcqStripArmor(Actor p, Form gear)
    if gear == RewardRoyalOutfit && IsPlayerVampire(p)
        return
    endif
    p.UnequipItem(gear, false, true)
EndFunction

Function AcqGiveRoyal(Actor p)
    if p == None || RewardRoyalOutfit == None || acqRoyalGranted
        return
    endif
    acqRoyalGranted = true
    if p.GetItemCount(RewardRoyalOutfit) < 1
        p.AddItem(RewardRoyalOutfit, 1, false)
    endif
EndFunction

Function AcqExplainRestriction(Form gear)
    if gear == RewardRoyalOutfit
        Debug.Notification("The Royal outfit requires vampirism or Witch Form.")
    else
        Debug.Notification("Only in Witch Form can you bear the Covenant's relics.")
    endif
EndFunction

Function AcqMoveOutfit(Actor p, ObjectReference wardrobe, Armor piece, bool witch, bool first)
    if piece == None
        return
    endif
    int carried = p.GetItemCount(piece)
    if witch
        if wardrobe == None
            return
        endif
        int stored = wardrobe.GetItemCount(piece)
        if stored > 0
            wardrobe.RemoveItem(piece, stored, true, p)
        elseif first && carried == 0
            p.AddItem(piece, 1, false)
        endif
    elseif carried > 0
        if p.IsEquipped(piece)
            p.UnequipItem(piece, false, true)
        endif
        if wardrobe != None
            p.RemoveItem(piece, carried, true, wardrobe)
        endif
    endif
EndFunction

; Run once, after both pieces have moved out of (or into) the wardrobe.
; A maintenance pass or RaceMenu repair must not undo a manual outfit change.
Function AcqDressAfterChange(Actor p, bool witch, bool vampire)
    if acqDressPending == 0 || bBusy || witch != (AcaQ_IsWitchForm.GetValue() >= 1.0)
        return
    endif
    int request = acqDressPending
    acqDressPending = 0
    Armor piece = None
    if request == 1 && witch
        piece = RewardWitchOutfit
    elseif request == 2 && !witch && vampire
        piece = RewardRoyalOutfit
    endif
    if piece == None || IsBeastOrNonNPCRace(p)
        return
    endif
    ; Allow a delayed inventory transfer to finish, without creating a duplicate.
    int tries = 0
    while p.GetItemCount(piece) < 1 && tries < 3
        Utility.Wait(0.10)
        tries += 1
    endwhile
    if !bBusy && witch == (AcaQ_IsWitchForm.GetValue() >= 1.0) && p.GetItemCount(piece) > 0 && !p.IsEquipped(piece)
        p.EquipItem(piece, false, true)
    endif
EndFunction

Function AcqSyncOutfits(Actor p)
    if p == None || bBusy || acqWardrobeBusy || AcaQ_IsWitchForm == None
        return
    endif
    acqWardrobeBusy = true
    bool witch = AcaQ_IsWitchForm.GetValue() >= 1.0
    bool vampire = IsPlayerVampire(p)
    if vampire
        AcqGiveRoyal(p)
    elseif !witch && RewardRoyalOutfit != None && p.IsEquipped(RewardRoyalOutfit)
        p.UnequipItem(RewardRoyalOutfit, false, true)
    endif
    Armor unshod = Game.GetFormFromFile(0x00110B, "AcalyphaItems.esp") as Armor
    ObjectReference wardrobe = Game.GetFormFromFile(0x000900, "AcalyphaWitchQuest.esp") as ObjectReference
    bool first = !acqWitchPairGranted
    AcqMoveOutfit(p, wardrobe, RewardWitchOutfit, witch, first)
    AcqMoveOutfit(p, wardrobe, unshod, witch, first)
    if witch && wardrobe != None && unshod != None && RewardWitchOutfit != None
        acqWitchPairGranted = true
    endif
    AcqDressAfterChange(p, witch, vampire)
    acqWardrobeBusy = false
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
    if SpellStranglehold != None && !akPlayer.HasSpell(SpellStranglehold)
        akPlayer.AddSpell(SpellStranglehold, true)
    endif
    AcqSyncSpells(akPlayer)
    if RewardWitchOutfit != None
        AcqSyncOutfits(akPlayer)
    endif
    if Book1Grimoire != None
        akPlayer.AddItem(Book1Grimoire, 1, false)
    endif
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

    PlayTransformFog(akPlayer, false)
    Game.ShakeCamera(akPlayer, 0.35, 1.0)

    AcaQ_UnlockTier.SetValue(2.0)

    if RewardShearlingOutfit != None
        akPlayer.AddItem(RewardShearlingOutfit, 1, false)
    endif
    if RewardRoyalOutfit != None
        AcqGiveRoyal(akPlayer)
    endif
    if SpellUmbralMass != None && !akPlayer.HasSpell(SpellUmbralMass)
        akPlayer.AddSpell(SpellUmbralMass, true)
    endif
    AcqSyncSpells(akPlayer)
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

    PlayTransformFog(akPlayer, true)
    Game.ShakeCamera(akPlayer, 0.5, 1.8)

    AcaQ_UnlockTier.SetValue(3.0)

    if RewardStaff != None
        akPlayer.AddItem(RewardStaff, 1, false)
    endif
    if SpellPrismaticBeam != None && !akPlayer.HasSpell(SpellPrismaticBeam)
        akPlayer.AddSpell(SpellPrismaticBeam, true)
    endif
    AcqSyncSpells(akPlayer)
    if Book3Chronicle != None
        akPlayer.AddItem(Book3Chronicle, 1, false)
    endif

    SetObjectiveCompleted(30, true)
    SetStage(100)
    Debug.Notification("The Incomplete Ritual is sealed. The Skull of the Ominous King is yours.")
EndFunction

; Remember each learned spell before hiding it. This also migrates existing saves
; and handles tomes read out of order. Aspect of the Witch remains usable.
Function AcqSyncSpells(Actor akPlayer)
    if akPlayer == None || AcaQ_IsWitchForm == None
        return
    endif
    bool visible = AcaQ_IsWitchForm.GetValue() >= 1.0 && !IsBeastOrNonNPCRace(akPlayer)
    if SpellStranglehold != None && (acqLearnedOminousness || akPlayer.HasSpell(SpellStranglehold))
        acqLearnedOminousness = true
        AcqSetSpellVisible(akPlayer, SpellStranglehold, visible)
    endif
    if SpellUmbralMass != None && (acqLearnedRagnarok || akPlayer.HasSpell(SpellUmbralMass))
        acqLearnedRagnarok = true
        AcqSetSpellVisible(akPlayer, SpellUmbralMass, visible)
    endif
    if SpellPrismaticBeam != None && (acqLearnedUmbral || akPlayer.HasSpell(SpellPrismaticBeam))
        acqLearnedUmbral = true
        AcqSetSpellVisible(akPlayer, SpellPrismaticBeam, visible)
    endif
EndFunction

Function AcqSetSpellVisible(Actor akPlayer, Spell akArt, bool abShow)
    if abShow
        if !akPlayer.HasSpell(akArt)
            akPlayer.AddSpell(akArt, false)
        endif
    elseif akPlayer.HasSpell(akArt)
        akPlayer.UnequipSpell(akArt, 0)
        akPlayer.UnequipSpell(akArt, 1)
        akPlayer.RemoveSpell(akArt)
    endif
EndFunction
