Scriptname AcalyphaPeerAppearance extends ReferenceAlias

; Witchy v0.8.0 — 100% Papyrus + RaceMenu NiOverride multiplayer appearance sync.
; Zero external DLL required (eliminates Windows 11 Smart App Control 000011C7 errors).
; Zero QueueNiNodeUpdate() on remote 0xFFxxxxxx proxies (eliminates Dark Face bug).
; Reads natively synchronized equipment/beacons from Skyrim Together Reborn 1.8.4.

Armor WitchHorns
Armor SyncTorsoPlain
Armor SyncTorsoHuman
Armor SyncTorsoWitch
Armor SyncHandsHuman
Armor SyncHandsWitch
Armor BeaconHuman
Armor BeaconVamp
Armor BeaconWitch

TextureSet WitchHeadTex
TextureSet HumanHeadTex
TextureSet WitchEyeBlueTex
TextureSet VampEyeRedTex
TextureSet HumanEyeTex
Keyword VampireKW

Bool Enabled = False
Bool Refreshing = False
Int Cursor = 0
Float NextManual = 0.0

; Tracks last applied state per remote FormID (up to 16 simultaneous peers)
Int[] PeerIds
Int[] PeerStates
Float[] PeerApplyTime
Int PeerSlotCount = 0

Event OnInit()
    Initialize()
EndEvent

Event OnPlayerLoadGame()
    Initialize()
EndEvent

Function Initialize()
    Enabled = False
    UnregisterForUpdate()
    UnregisterForCrosshairRef()
    UnregisterForKey(66)
    Refreshing = False
    Cursor = 0
    NextManual = 0.0
    PeerIds = new Int[16]
    PeerStates = new Int[16]
    PeerApplyTime = new Float[16]
    PeerSlotCount = 0

    If !Game.IsPluginInstalled("SkyrimTogether.esp")
        Return
    EndIf

    String questEsp = "AcalyphaWitchQuest.esp"
    String appEsp = "AcalyphaAppearance.esp"

    WitchHorns = Game.GetFormFromFile(0x000890, questEsp) as Armor
    SyncTorsoPlain = Game.GetFormFromFile(0x000891, questEsp) as Armor
    SyncTorsoHuman = Game.GetFormFromFile(0x000892, questEsp) as Armor
    SyncTorsoWitch = Game.GetFormFromFile(0x000893, questEsp) as Armor
    SyncHandsHuman = Game.GetFormFromFile(0x000894, questEsp) as Armor
    SyncHandsWitch = Game.GetFormFromFile(0x000895, questEsp) as Armor
    BeaconHuman = Game.GetFormFromFile(0x000897, questEsp) as Armor
    BeaconVamp = Game.GetFormFromFile(0x000899, questEsp) as Armor
    BeaconWitch = Game.GetFormFromFile(0x00089A, questEsp) as Armor

    WitchHeadTex = Game.GetFormFromFile(0x000803, appEsp) as TextureSet
    HumanHeadTex = Game.GetFormFromFile(0x0008B7, appEsp) as TextureSet
    WitchEyeBlueTex = Game.GetFormFromFile(0x000804, appEsp) as TextureSet
    VampEyeRedTex = Game.GetFormFromFile(0x000860, questEsp) as TextureSet
    HumanEyeTex = Game.GetFormFromFile(0x000899B0, "Skyrim.esm") as TextureSet
    VampireKW = Game.GetFormFromFile(0x000A82BB, "Skyrim.esm") as Keyword

    Enabled = True
    RegisterForCrosshairRef()
    RegisterForKey(66) ; Shift+F8 manual force refresh
    RegisterForSingleUpdate(1.0)
EndFunction

Bool Function IsTemporaryRemote(Actor peer)
    If !peer || peer == Game.GetPlayer()
        Return False
    EndIf
    Int id = peer.GetFormID()
    If !(id < 0 && id >= -16777216)
        Return False
    EndIf
    Return SkyrimTogetherUtils.IsRemotePlayer(peer)
EndFunction

Bool Function IsBeastForm(Actor peer)
    If !peer
        Return False
    EndIf
    Race r = peer.GetRace()
    If !r
        Return False
    EndIf
    Race ww = Game.GetFormFromFile(0x000CDD84, "Skyrim.esm") as Race
    Race vl = Game.GetFormFromFile(0x0200283A, "Dawnguard.esm") as Race
    Return (r == ww || r == vl)
EndFunction

; Returns: 0 = not Acalypha / beast, 1 = Human Normal, 2 = Vampire Normal, 3 = Witch Form
Int Function DetectPeerState(Actor peer)
    If !peer || IsBeastForm(peer)
        Return 0
    EndIf
    If (BeaconWitch && peer.IsEquipped(BeaconWitch)) || (WitchHorns && peer.IsEquipped(WitchHorns)) || (SyncTorsoWitch && peer.IsEquipped(SyncTorsoWitch)) || (SyncHandsWitch && peer.IsEquipped(SyncHandsWitch))
        Return 3
    EndIf
    If BeaconVamp && peer.IsEquipped(BeaconVamp)
        Return 2
    EndIf
    If (BeaconHuman && peer.IsEquipped(BeaconHuman)) || (SyncTorsoHuman && peer.IsEquipped(SyncTorsoHuman)) || (SyncTorsoPlain && peer.IsEquipped(SyncTorsoPlain)) || (SyncHandsHuman && peer.IsEquipped(SyncHandsHuman))
        If VampireKW && (peer.HasKeyword(VampireKW) || (peer.GetRace() && peer.GetRace().HasKeyword(VampireKW)))
            Return 2
        EndIf
        Return 1
    EndIf
    Return 0
EndFunction

Int Function FindPeerSlot(Int refId)
    Int i = 0
    While i < PeerSlotCount
        If PeerIds[i] == refId
            Return i
        EndIf
        i += 1
    EndWhile
    Return -1
EndFunction

Function RecordPeerState(Int refId, Int stateVal, Float now)
    Int slot = FindPeerSlot(refId)
    If slot < 0
        If PeerSlotCount < 16
            slot = PeerSlotCount
            PeerSlotCount += 1
        Else
            slot = 0
        EndIf
        PeerIds[slot] = refId
    EndIf
    PeerStates[slot] = stateVal
    PeerApplyTime[slot] = now
EndFunction

Function ApplyHairColorBlack(Actor peer, Bool isFemale)
    ; Apply jet black (#000000) to all known Acalypha hair shapes
    String[] knownHair = new String[23]
    knownHair[0] = "AcaPl_Hair1_HP"
    knownHair[1] = "AcaPl_Hair2_HP"
    knownHair[2] = "AcaPl_Hair3_HP"
    knownHair[3] = "AcaPl_Hair1HL_HP"
    knownHair[4] = "AcaPl_Hair2HL_HP"
    knownHair[5] = "AcaPl_Hair3HL_HP"
    knownHair[6] = "AcaPl_Hair1Scalp_HP"
    knownHair[7] = "AcaPl_Hair2Scalp_HP"
    knownHair[8] = "AcaPl_Hair3Scalp_HP"
    knownHair[9] = "AcaPl_Drape1_HP"
    knownHair[10] = "AcaPl_Drape2_HP"
    knownHair[11] = "AcaPl_Drape3_HP"
    knownHair[12] = "AcalyphaHair1"
    knownHair[13] = "AcalyphaHair2"
    knownHair[14] = "AcalyphaHair3"
    knownHair[15] = "AcalyphaDrape1"
    knownHair[16] = "AcalyphaDrape2"
    knownHair[17] = "AcalyphaDrape3"
    knownHair[18] = "Hairline11"
    knownHair[19] = "groupname"
    knownHair[20] = "group_0"
    knownHair[21] = "newsea sims2 hair j05"
    knownHair[22] = "hairspotlight"
    Int h = 0
    While h < 23
        String sn = knownHair[h]
        If NetImmerse.HasNode(peer, sn, False)
            NiOverride.AddNodeOverrideInt(peer, isFemale, sn, 7, -1, 0x000000, False)
        EndIf
        h += 1
    EndWhile

    ; Also dynamically paint any active Hair HeadPart (type=3) and its ExtraParts (guard FormID == 0 proxy ActorBase)
    ActorBase kb = peer.GetLeveledActorBase()
    If !kb
        kb = peer.GetBaseObject() as ActorBase
    EndIf
    If kb && kb.GetFormID() != 0
        Int count = kb.GetNumHeadParts()
        Int i = 0
        While i < count
            HeadPart hp = kb.GetNthHeadPart(i)
            If hp && (hp.GetType() == 3 || hp.IsExtraPart())
                String pn = hp.GetPartName()
                If pn != "" && NetImmerse.HasNode(peer, pn, False)
                    NiOverride.AddNodeOverrideInt(peer, isFemale, pn, 7, -1, 0x000000, False)
                EndIf
            EndIf
            i += 1
        EndWhile
    EndIf
    NiOverride.AddSkinOverrideInt(peer, isFemale, False, 0x02, 7, -1, 0x000000, False) ; Hair slot 31
    NiOverride.AddSkinOverrideInt(peer, isFemale, False, 0x0800, 7, -1, 0x000000, False) ; LongHair slot 41
EndFunction

Function ApplyTextureToNodes(Actor peer, Bool isFemale, String[] nodes, TextureSet tex)
    If !tex
        Return
    EndIf
    Int i = 0
    While i < nodes.Length
        String n = nodes[i]
        If n != "" && NetImmerse.HasNode(peer, n, False)
            NetImmerse.SetNodeTextureSet(peer, n, tex, False)
            NiOverride.AddNodeOverrideTextureSet(peer, isFemale, n, 6, -1, tex, False)
        EndIf
        i += 1
    EndWhile
EndFunction

Function ApplyPeerVisualState(Actor peer, Int stateVal)
    If !peer || !peer.Is3DLoaded() || stateVal <= 0
        Return
    EndIf
    ; STR remote proxies have FormID == 0 ActorBase (no native Papyrus handle): never call kb.GetSex()!
    Bool isFemale = !NetImmerse.HasNode(peer, "MaleHead", False)

    TextureSet headTex = HumanHeadTex
    TextureSet eyeTex = HumanEyeTex
    Int skinRGB = 0x00D3CDBD ; Human default (Witch - Human.jslot)
    Float eyeEmissive = 0.0
    Int eyeEmissiveCol = 0x000000

    If stateVal == 3
        headTex = WitchHeadTex
        eyeTex = WitchEyeBlueTex
        skinRGB = 0x0094BAD1 ; Witch porcelain blue
        eyeEmissive = 3.5
        eyeEmissiveCol = 0x0066EEFF
    ElseIf stateVal == 2
        headTex = HumanHeadTex
        eyeTex = VampEyeRedTex
        skinRGB = 0x00DFE0E3 ; Vampire pale (matches ComputeVampirePaleARGB)
        eyeEmissive = 0.0
        eyeEmissiveCol = 0x000000
    EndIf

    ; 1. Head texture — use ONLY NetImmerse.SetNodeTextureSet on kFaceGen head nodes!
    ; NEVER call NiOverride.AddNodeOverrideTextureSet or AddNodeOverrideInt(Key=7) on head nodes:
    ; skee64.dll's NIOVTaskSetShaderProperty crashes in BSLightingShaderMaterialFacegenTint on SSE 1.7.104!
    String[] headNodes = new String[6]
    headNodes[0] = "FemaleHead"
    headNodes[1] = "AcaPl_Head_HP"
    headNodes[2] = "AcaPl_HeadHuman_HP"
    headNodes[3] = "FemaleHeadNord"
    headNodes[4] = "FemaleHeadNordVampire"
    headNodes[5] = "MaleHead"
    If headTex
        Int hiTex = 0
        While hiTex < headNodes.Length
            String htn = headNodes[hiTex]
            If htn != "" && NetImmerse.HasNode(peer, htn, False)
                NetImmerse.SetNodeTextureSet(peer, htn, headTex, False)
            EndIf
            hiTex += 1
        EndWhile
    EndIf

    ; 2. Eye texture + emissive glow (Witch blue glowing vs Vampire red vs Human blue)
    String[] eyeNodes = new String[8]
    eyeNodes[0] = "DawnEyesFemaleV2"
    eyeNodes[1] = "EyesFemale"
    eyeNodes[2] = "FemaleEyesHuman"
    eyeNodes[3] = "FemaleEyesHumanVampire"
    eyeNodes[4] = "AcaPl_EyesBlue_HP"
    eyeNodes[5] = "AcaPl_EyesWhite_HP"
    eyeNodes[6] = "AcaPl_EyesHuman_HP"
    eyeNodes[7] = "AcaQ_VampireEyesRedF_HP"
    ApplyTextureToNodes(peer, isFemale, eyeNodes, eyeTex)
    Int ei = 0
    While ei < eyeNodes.Length
        String en = eyeNodes[ei]
        If NetImmerse.HasNode(peer, en, False)
            NiOverride.AddNodeOverrideInt(peer, isFemale, en, 0, -1, eyeEmissiveCol, False)
            NiOverride.AddNodeOverrideFloat(peer, isFemale, en, 1, -1, eyeEmissive, False)
        EndIf
        ei += 1
    EndWhile

    ; 3. Unified skin tint on kSkinTint body/hands/feet ONLY (never on kFaceGen head nodes!)
    String[] bodyNodes = new String[9]
    bodyNodes[0] = "Body"
    bodyNodes[1] = "Litheria V4_0"
    bodyNodes[2] = "Litheria V4_1"
    bodyNodes[3] = "for ALL_0 V8-g WITCH"
    bodyNodes[4] = "for ALL_1 V8-g WITCH"
    bodyNodes[5] = "phygitfeet_0"
    bodyNodes[6] = "phygitfeet_1"
    bodyNodes[7] = "FemaleHands"
    bodyNodes[8] = "FemaleFeet"
    Int bi = 0
    While bi < bodyNodes.Length
        String bn = bodyNodes[bi]
        If NetImmerse.HasNode(peer, bn, False)
            NiOverride.AddNodeOverrideInt(peer, isFemale, bn, 7, -1, skinRGB, False)
        EndIf
        bi += 1
    EndWhile
    NiOverride.AddSkinOverrideInt(peer, isFemale, False, 0x04, 7, -1, skinRGB, False) ; Body
    NiOverride.AddSkinOverrideInt(peer, isFemale, False, 0x08, 7, -1, skinRGB, False) ; Hands
    NiOverride.AddSkinOverrideInt(peer, isFemale, False, 0x80, 7, -1, skinRGB, False) ; Feet

    ; 4. Jet black hair (#000000) across any equipped hair mesh
    ApplyHairColorBlack(peer, isFemale)

    ; Commit all overrides cleanly WITHOUT calling QueueNiNodeUpdate() (zero Dark Face!)
    NiOverride.ApplyNodeOverrides(peer)
    NiOverride.ApplySkinOverrides(peer)
EndFunction

String Function StateLabel(Int s)
    If s == 3
        Return "Witch"
    ElseIf s == 2
        Return "Vampire"
    ElseIf s == 1
        Return "Human"
    EndIf
    Return "None"
EndFunction

Function ProcessPeer(Actor peer, Bool force)
    If !Enabled || !peer || !peer.Is3DLoaded() || !IsTemporaryRemote(peer)
        Return
    EndIf
    Int refId = peer.GetFormID()
    Float now = Utility.GetCurrentRealTime()
    Int slot = FindPeerSlot(refId)
    Int stateVal = DetectPeerState(peer)
    If stateVal <= 0
        If slot >= 0 && PeerStates[slot] > 0
            NiOverride.RemoveAllReferenceNodeOverrides(peer)
            NiOverride.RemoveAllReferenceSkinOverrides(peer)
            NiOverride.ApplyOverrides(peer)
            RecordPeerState(refId, 0, now)
            Debug.Trace("[WitchySync] Cleared overrides on peer=" + refId)
        EndIf
        Return
    EndIf
    ; Re-apply on state change, first sight, manual refresh, or periodic 6s safety refresh
    If force || slot < 0 || PeerStates[slot] != stateVal || (now - PeerApplyTime[slot]) >= 6.0
        Bool isTransition = (force || slot < 0 || PeerStates[slot] != stateVal)
        ApplyPeerVisualState(peer, stateVal)
        RecordPeerState(refId, stateVal, now)
        If isTransition
            Bool isFemale = !NetImmerse.HasNode(peer, "MaleHead", False)
            Debug.Trace("[WitchySync] Applied state=" + StateLabel(stateVal) + " isFemale=" + isFemale + " to peer=" + refId)
        EndIf
    EndIf
EndFunction

Event OnCrosshairRefChange(ObjectReference ref)
    If Enabled && ref && !Refreshing && !Utility.IsInMenuMode()
        Actor target = ref as Actor
        If target
            Refreshing = True
            ProcessPeer(target, False)
            Refreshing = False
        EndIf
    EndIf
EndEvent

Event OnKeyDown(Int keyCode)
    ; Shift + F8: manual force refresh on crosshair target or nearby remote player
    If keyCode != 66 || !Enabled || Utility.IsInMenuMode() || !(Input.IsKeyPressed(42) || Input.IsKeyPressed(54))
        Return
    EndIf
    Float now = Utility.GetCurrentRealTime()
    If now < NextManual || Refreshing
        Return
    EndIf
    NextManual = now + 2.0
    Refreshing = True
    Actor target = Game.GetCurrentCrosshairRef() as Actor
    If !target || !IsTemporaryRemote(target)
        Actor player = Game.GetPlayer()
        Cell area = player.GetParentCell()
        If area
            Int n = area.GetNumRefs(43)
            Int i = 0
            While i < n && !target
                Actor cand = area.GetNthRef(i, 43) as Actor
                If cand && IsTemporaryRemote(cand) && DetectPeerState(cand) > 0
                    target = cand
                EndIf
                i += 1
            EndWhile
        EndIf
    EndIf
    If target
        Int s = DetectPeerState(target)
        ProcessPeer(target, True)
        Debug.Notification("Witchy Sync - " + target.GetDisplayName() + ": " + StateLabel(s))
    Else
        Debug.Notification("Witchy Sync - nenhum jogador Acalypha encontrado")
    EndIf
    Refreshing = False
EndEvent

Event OnUpdate()
    If !Enabled
        Return
    EndIf
    Actor player = Game.GetPlayer()
    If player && player.Is3DLoaded() && !Utility.IsInMenuMode() && !Refreshing
        Refreshing = True
        Actor xhair = Game.GetCurrentCrosshairRef() as Actor
        If xhair
            ProcessPeer(xhair, False)
        EndIf
        Cell area = player.GetParentCell()
        If area
            Int total = area.GetNumRefs(43)
            If Cursor >= total
                Cursor = 0
            EndIf
            Int budget = 10
            While Cursor < total && budget > 0
                Actor cand = area.GetNthRef(Cursor, 43) as Actor
                Cursor += 1
                budget -= 1
                If cand
                    ProcessPeer(cand, False)
                EndIf
            EndWhile
            If Cursor >= total
                Cursor = 0
            EndIf
        EndIf
        Refreshing = False
    EndIf
    If Enabled
        RegisterForSingleUpdate(1.0)
    EndIf
EndEvent
