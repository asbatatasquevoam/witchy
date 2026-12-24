Scriptname AcaQ_QuestScript extends Quest

GlobalVariable Property AcaQ_UnlockTier Auto
GlobalVariable Property AcaQ_IsWitchForm Auto

Armor Property WitchSkin Auto
Race Property WitchRace Auto
HeadPart Property WitchFace Auto
HeadPart Property WitchMouth Auto
HeadPart Property WitchEyes Auto
HeadPart Property WitchBrows Auto
HeadPart Property WitchHair Auto
HeadPart Property WitchNoScar Auto
TextureSet Property WitchHeadTex Auto
ColorForm Property WitchHairColor Auto
ColorForm Property WitchSkinColor Auto
ColorForm Property SavedOrigSkinColor Auto

Spell Property AspectToggleSpell Auto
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
bool bBusy = false

Race OrigRace
int OrigSex = 1
float OrigWeight = 0.0
Armor OrigSkin
TextureSet OrigHeadTex
ColorForm OrigHairColor
int OrigSkinRGBInt = -1
HeadPart OrigFace
HeadPart OrigMouth
HeadPart OrigEyes
HeadPart OrigBrows
HeadPart OrigHair
HeadPart OrigScar
float[] OrigMorphs
int[] OrigPresets
int[] OrigTints
int OrigTintCount = 0

Function SaveOriginalAppearance(Actor akPlayer)
    if akPlayer == None
        return
    endif

    ActorBase kBase = akPlayer.GetActorBase()
    if kBase == None
        return
    endif

    if !bSavedRaceSex && AcaQ_IsWitchForm.GetValue() < 1.0
        OrigRace = akPlayer.GetRace()
        OrigSex = kBase.GetSex()
        OrigWeight = kBase.GetWeight()
        bSavedRaceSex = true
    endif

    if !bSavedFaceDetails && AcaQ_IsWitchForm.GetValue() < 1.0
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

        int nt = Game.GetNumTintMasks()
        if nt > 128
            nt = 128
        endif
        OrigTintCount = nt
        OrigTints = new int[128]
        int ti = 0
        while ti < nt
            OrigTints[ti] = Game.GetNthTintMaskColor(ti)
            ti += 1
        endwhile

        int[] rgb = PO3_SKSEFunctions.GetSkinRGB(akPlayer)
        if rgb.Length >= 3
            OrigSkinRGBInt = (rgb[0] * 65536) + (rgb[1] * 256) + rgb[2]
        endif
        bSavedFaceDetails = true
    endif

    if bSavedOriginal
        return
    endif

    Armor curSkin = kBase.GetSkin()
    if curSkin != WitchSkin
        OrigSkin = curSkin
    else
        OrigSkin = None
    endif

    OrigHairColor = kBase.GetHairColor()

    int count = kBase.GetNumHeadParts()
    int i = 0
    while i < count
        HeadPart hp = kBase.GetNthHeadPart(i)
        if hp != None
            int hpType = hp.GetType()
            if hpType == 0
                OrigMouth = hp
            elseif hpType == 1
                OrigFace = hp
            elseif hpType == 2
                OrigEyes = hp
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

Function ApplyWitchTintMasks()
    int nt = Game.GetNumTintMasks()
    int i = 0
    while i < nt
        if i == 0
            Game.SetNthTintMaskColor(i, -7030063)    ; 0xFF94BAD1 SkinTone (exact Acalypha porcelain)
        elseif i == 1
            Game.SetNthTintMaskColor(i, -11842741)   ; 0xFF4B4B4B UpperEyeSocket
        elseif i == 2
            Game.SetNthTintMaskColor(i, -16777216)   ; 0xFF000000 LowerEyeSocket
        elseif i == 3
            Game.SetNthTintMaskColor(i, -534430917)  ; 0xE0253B3B Cheeks
        elseif i == 4
            Game.SetNthTintMaskColor(i, 1765999617)  ; 0x69430401 Cheeks2
        elseif i == 6
            Game.SetNthTintMaskColor(i, -8176999)    ; 0xFF833A99 Lips
        elseif i == 11
            Game.SetNthTintMaskColor(i, -16777216)   ; 0xFF000000 EyeLiner
        else
            Game.SetNthTintMaskColor(i, 16777215)    ; 0x00FFFFFF transparent (clear warpaint/dirt)
        endif
        i += 1
    endwhile
    Game.UpdateTintMaskColors()
EndFunction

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

    SaveOriginalAppearance(akPlayer)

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

    if WitchRace != None && akPlayer.GetRace() != WitchRace
        akPlayer.SetRace(WitchRace)
        Utility.Wait(0.25)
    endif

    ActorBase kSexBase = akPlayer.GetActorBase()
    if kSexBase != None && kSexBase.GetSex() == 0 && ConsoleUtil.GetVersion() > 0
        ConsoleUtil.ExecuteCommand("player.sexchange")
        Utility.Wait(0.25)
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

        ; Reset all 18 race face morph sliders and presets to Acalypha 4.jslot exact values
        int m = 0
        while m < 18
            kBase.SetFaceMorph(0.0, m)
            m += 1
        endwhile
        kBase.SetFacePreset(0, 0)
        kBase.SetFacePreset(-1, 1)
        kBase.SetFacePreset(0, 2)
        kBase.SetFacePreset(0, 3)

        if WitchFace != None
            akPlayer.ChangeHeadPart(WitchFace)
        endif
        if WitchMouth != None
            akPlayer.ChangeHeadPart(WitchMouth)
        endif
        if WitchEyes != None
            akPlayer.ChangeHeadPart(WitchEyes)
        endif
        if WitchBrows != None
            akPlayer.ChangeHeadPart(WitchBrows)
        endif
        if WitchHair != None
            akPlayer.ChangeHeadPart(WitchHair)
        endif
        if WitchNoScar != None
            akPlayer.ChangeHeadPart(WitchNoScar)
        endif
        if WitchHairColor != None
            kBase.SetHairColor(WitchHairColor)
        endif
        if WitchSkinColor != None
            PO3_SKSEFunctions.SetSkinColor(akPlayer, WitchSkinColor)
        endif
        ApplyWitchTintMasks()
        Game.UpdateHairColor()
        akPlayer.QueueNiNodeUpdate()

        ; Second pass after engine finishes SetRace/sexchange facegen rebuild
        Utility.Wait(0.2)
        if WitchSkinColor != None
            PO3_SKSEFunctions.SetSkinColor(akPlayer, WitchSkinColor)
        endif
        ApplyWitchTintMasks()
        akPlayer.QueueNiNodeUpdate()
    endif

    AcaQ_IsWitchForm.SetValue(1.0)
    bBusy = false
EndFunction

Function ApplyNormalForm(Actor akPlayer)
    if akPlayer == None || bBusy
        return
    endif
    bBusy = true

    UnequipAllWitchGear(akPlayer)
    Utility.Wait(0.15)

    if BurstExplosion != None
        akPlayer.PlaceAtMe(BurstExplosion, 1, false, false)
    endif

    if OrigRace != None && akPlayer.GetRace() != OrigRace
        akPlayer.SetRace(OrigRace)
        Utility.Wait(0.25)
    endif

    ActorBase kSexBase = akPlayer.GetActorBase()
    if bSavedRaceSex && kSexBase != None && kSexBase.GetSex() != OrigSex && ConsoleUtil.GetVersion() > 0
        ConsoleUtil.ExecuteCommand("player.sexchange")
        Utility.Wait(0.25)
    endif

    ActorBase kBase = akPlayer.GetActorBase()
    if kBase != None
        if bSavedRaceSex
            kBase.SetWeight(OrigWeight)
        endif
        kBase.SetSkin(OrigSkin)
        if bSavedFaceDetails
            kBase.SetFaceTextureSet(OrigHeadTex)
            int m = 0
            while m < 18
                kBase.SetFaceMorph(OrigMorphs[m], m)
                m += 1
            endwhile
            int pr = 0
            while pr < 4
                kBase.SetFacePreset(OrigPresets[pr], pr)
                pr += 1
            endwhile
        endif
        if OrigFace != None
            akPlayer.ChangeHeadPart(OrigFace)
        endif
        if OrigMouth != None
            akPlayer.ChangeHeadPart(OrigMouth)
        endif
        if OrigEyes != None
            akPlayer.ChangeHeadPart(OrigEyes)
        endif
        if OrigBrows != None
            akPlayer.ChangeHeadPart(OrigBrows)
        endif
        if OrigHair != None
            akPlayer.ChangeHeadPart(OrigHair)
        endif
        if OrigScar != None
            akPlayer.ChangeHeadPart(OrigScar)
        endif
        if OrigHairColor != None
            kBase.SetHairColor(OrigHairColor)
        endif
        if OrigSkinRGBInt >= 0 && SavedOrigSkinColor != None
            SavedOrigSkinColor.SetColor(OrigSkinRGBInt)
            PO3_SKSEFunctions.SetSkinColor(akPlayer, SavedOrigSkinColor)
        endif
        if bSavedFaceDetails && OrigTintCount > 0
            int nt = Game.GetNumTintMasks()
            if nt > OrigTintCount
                nt = OrigTintCount
            endif
            int ti = 0
            while ti < nt
                Game.SetNthTintMaskColor(ti, OrigTints[ti])
                ti += 1
            endwhile
            Game.UpdateTintMaskColors()
        endif
        Game.UpdateHairColor()
        akPlayer.QueueNiNodeUpdate()
    endif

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
    if AcaQ_IsWitchForm.GetValue() < 1.0
        ActorBase kBase = akPlayer.GetActorBase()
        if kBase != None && WitchSkin != None && kBase.GetSkin() == WitchSkin
            kBase.SetSkin(None)
            akPlayer.QueueNiNodeUpdate()
        endif
        UnequipAllWitchGear(akPlayer)
    endif
EndFunction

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
    if RewardWitchOutfit != None
        akPlayer.AddItem(RewardWitchOutfit, 1, false)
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
