Scriptname AcalyphaPeerAppearance extends ReferenceAlias

; The observer is attached to the local PlayerRef. Only a separate
; Skyrim Together remote player's temporary actor base may be changed.
Armor PeerSkin
Armor OriginalSkin
HeadPart AcalyphaFace
HeadPart LegacyFace
HeadPart BlueEyes
HeadPart WhiteEyes
HeadPart Brow
FormList CompatibleRaces
Bool Enabled
Int Cursor
TextureSet FaceTextures
Int[] RefreshIds
Float[] RetryAt
Int NextId
Float NextManual
Bool Refreshing
Int PendingRef
Int ReplyCode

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
    UnregisterForModEvent("AcalyphaPeerResult168")
    PendingRef = 0
    ReplyCode = 0
    RefreshIds = New Int[32]
    RetryAt = New Float[32]
    NextId = 0
    NextManual = 0.0
    Refreshing = False
    Cursor = 0
    If !Game.IsPluginInstalled("SkyrimTogether.esp")
        Return
    EndIf
    String plugin = "AcalyphaAppearance.esp"
    FaceTextures = Game.GetFormFromFile(0x803, plugin) as TextureSet
    OriginalSkin = Game.GetFormFromFile(0x823, plugin) as Armor
    PeerSkin = Game.GetFormFromFile(0x8A4, plugin) as Armor
    AcalyphaFace = Game.GetFormFromFile(0x810, plugin) as HeadPart
    LegacyFace = Game.GetFormFromFile(0x890, plugin) as HeadPart
    BlueEyes = Game.GetFormFromFile(0x812, plugin) as HeadPart
    WhiteEyes = Game.GetFormFromFile(0x813, plugin) as HeadPart
    Brow = Game.GetFormFromFile(0x814, plugin) as HeadPart
    If !OriginalSkin || !PeerSkin || !AcalyphaFace
        Return
    EndIf
    CompatibleRaces = AcalyphaFace.GetValidRaces()
    If !CompatibleRaces
        Return
    EndIf
    Enabled = True
    RegisterForModEvent("AcalyphaPeerResult168", "OnPeerResult168")
    RegisterForCrosshairRef()
    RegisterForKey(66)
    RegisterForSingleUpdate(1.5)
EndFunction

; SKSE returns signed IDs. FF denotes a temporary form. Never write
; to a plugin NPC, a shared race or either installation's local Player.
Bool Function Temporary(Form item)
    If !item
        Return False
    EndIf
    Int id = item.GetFormID()
    Return id < 0 && id >= -16777216
EndFunction

HeadPart Function Part(ActorBase who, Int kind)
    Int index = who.GetIndexOfHeadPartByType(kind)
    If index >= 0
        Return who.GetNthHeadPart(index)
    EndIf
    Return None
EndFunction

Bool Function AcalyphaHair(Actor peer)
    ; FaceGen can use the head part EditorID in place of the NIF shape name.
    If NetImmerse.HasNode(peer, "AcaPl_Hair1_HP", False) || NetImmerse.HasNode(peer, "AcaPl_Hair2_HP", False) || NetImmerse.HasNode(peer, "AcaPl_Hair3_HP", False)
        Return True
    EndIf
    If NetImmerse.HasNode(peer, "AcaPl_Drape1_HP", False) || NetImmerse.HasNode(peer, "AcaPl_Drape2_HP", False) || NetImmerse.HasNode(peer, "AcaPl_Drape3_HP", False)
        Return True
    EndIf
    If NetImmerse.HasNode(peer, "AcalyphaHair1", False) || NetImmerse.HasNode(peer, "AcalyphaHair2", False) || NetImmerse.HasNode(peer, "AcalyphaHair3", False)
        Return True
    EndIf
    Return NetImmerse.HasNode(peer, "AcalyphaDrape1", False) || NetImmerse.HasNode(peer, "AcalyphaDrape2", False) || NetImmerse.HasNode(peer, "AcalyphaDrape3", False)
EndFunction

Bool Function HasAppearance(ActorBase who, Actor peer)
    HeadPart head = Part(who, 1)
    If head && (head == AcalyphaFace || head == LegacyFace)
        Return True
    EndIf
    HeadPart eyes = Part(who, 2)
    Bool knownEyes = eyes && (eyes == WhiteEyes || eyes == BlueEyes)
    Bool knownBrows = Brow && Part(who, 6) == Brow
    If knownEyes && knownBrows
        Return True
    EndIf
    ; The head can be a race default or not yet present in the base array.
    ; Require another identifying part if relying on the texture set.
    If (knownEyes || knownBrows) && FaceTextures && who.GetFaceTextureSet() == FaceTextures
        Return True
    EndIf
    If NetImmerse.HasNode(peer, "AcaPl_Head_HP", False) || NetImmerse.HasNode(peer, "AcaPl_PresetFace_HP", False)
        Return True
    EndIf
    Bool eyeMesh = NetImmerse.HasNode(peer, "DawnEyesFemaleV2", False) || NetImmerse.HasNode(peer, "AcaPl_EyesBlue_HP", False) || NetImmerse.HasNode(peer, "AcaPl_EyesWhite_HP", False)
    Return eyeMesh || AcalyphaHair(peer)
EndFunction

ActorBase Function ModelBase(Actor peer)
    ActorBase resolved = peer.GetLeveledActorBase()
    If resolved
        Return resolved
    EndIf
    Return peer.GetBaseObject() as ActorBase
EndFunction

Bool Function PrivateBase(ActorBase who, Actor player)
    If !who || !player || who == player.GetBaseObject() || who == player.GetLeveledActorBase()
        Return False
    EndIf
    Return who.GetFormID() == 0 || Temporary(who)
EndFunction

; Hilda is the confirmed name in this pair's save. This fallback is
; restricted to a viewer with a different name and ordinary local skin.
; The caller must also verify the private base and Together player flag.
Bool Function NamedPeer(Actor peer)
    If !peer || peer.GetDisplayName() != "Hilda"
        Return False
    EndIf
    Actor viewer = Game.GetPlayer()
    If !viewer || peer == viewer || viewer.GetDisplayName() == "Hilda"
        Return False
    EndIf
    ActorBase own = viewer.GetBaseObject() as ActorBase
    Return own && own.GetSkin() != PeerSkin
EndFunction

Bool Function Matches(Actor peer, ActorBase who, ActorBase original, Bool direct)
    If NamedPeer(peer)
        Return True
    EndIf
    If HasAppearance(who, peer) || (original != who && HasAppearance(original, peer))
        Return True
    EndIf
    ; A direct request can use a visible female head and Acalypha hair
    ; if the game omitted the individual eye and face data.
    If direct && AcalyphaHair(peer)
        Return NetImmerse.HasNode(peer, "FemaleHead", False) || who.GetSex() == 1
    EndIf
    Return False
EndFunction

Bool Function SafeToRefresh(Actor peer)
    Return peer && peer.Is3DLoaded() && !peer.IsDisabled() && !peer.IsDead() && !peer.IsOnMount() && !peer.IsInKillMove() && peer.GetSitState() == 0 && peer.GetSleepState() == 0
EndFunction

Function Remember(Int id)
    ; Allow one delayed automatic retry if the skin is overwritten or
    ; the exposed hand mesh is still missing after the initial load.
    Int slot = RefreshIds.Find(id)
    If slot >= 0
        RetryAt[slot] = -1.0
        Return
    EndIf
    RefreshIds[NextId] = id
    RetryAt[NextId] = Utility.GetCurrentRealTime() + 4.0
    NextId += 1
    If NextId >= 32
        NextId = 0
    EndIf
EndFunction

Bool Function NailsPresent(Actor peer)
    ; Third-person shape names from the two shipped hand meshes.
    Return NetImmerse.HasNode(peer, "for ALL_0 V8-g WITCH", False) || NetImmerse.HasNode(peer, "for ALL_1 V8-g WITCH", False)
EndFunction

Function OnPeerResult168(String eventName, String token, Float result, Form sender)
    If Enabled && PendingRef != 0 && sender && sender.GetFormID() == PendingRef && eventName == "AcalyphaPeerResult168"
        ReplyCode = result as Int
    EndIf
EndFunction

; Only Hilda, only on the viewing PC. The SKSE receiver resolves the live
; Actor and returns its own readback independent of the VM's base handle.
Int Function LiveSkin(Actor peer, String operation)
    If SKSE.GetPluginVersion("AcalyphaPeer168") != 168
        Return -9
    EndIf
    Int packed = PeerSkin.GetFormID() + 33554432
    If packed < 0 || packed > 16777215
        Return -5
    EndIf
    If !Enabled || !SafeToRefresh(peer) || !Temporary(peer) || !SkyrimTogetherUtils.IsRemotePlayer(peer) || Utility.IsInMenuMode()
        Return -1
    EndIf
    PendingRef = peer.GetFormID()
    ReplyCode = 0
    peer.SendModEvent("AcalyphaPeerRequest168", operation, packed as Float)
    Int tries = 24
    While ReplyCode == 0 && tries > 0 && Enabled && PendingRef != 0
        Utility.Wait(0.08)
        tries -= 1
    EndWhile
    PendingRef = 0
    Return ReplyCode
EndFunction

String Function BridgeError(Int code)
    If code == -9
        Return "viewer DLL missing or wrong version"
    ElseIf code == 0
        Return "viewer DLL did not reply"
    ElseIf code == -5
        Return "check appearance plugin and skin"
    ElseIf code == -6
        Return "skin replaced after refresh"
    ElseIf code == -7
        Return "another custom skin is active"
    ElseIf code == -8
        Return "live skin write failed"
    EndIf
    Return "live target check failed " + code
EndFunction

String Function Inspect(Actor peer, Bool manual)
    If !Enabled || !PeerSkin || !CompatibleRaces
        Return "observer inactive"
    EndIf
    Actor player = Game.GetPlayer()
    If !player || GetReference() != player || Utility.IsInMenuMode()
        Return "close menus and try again"
    EndIf
    If !peer
        Return "aim at your friend up close"
    EndIf
    If peer == player || !Temporary(peer)
        Return "target is not a temporary remote actor"
    EndIf
    Int refId = peer.GetFormID()
    ActorBase original = peer.GetBaseObject() as ActorBase
    ActorBase who = ModelBase(peer)
    If !PrivateBase(original, player) || !PrivateBase(who, player)
        Return "protected shared actor base"
    EndIf
    Bool nativePath = original.GetFormID() == 0
    If !manual
        Int slot = RefreshIds.Find(refId)
        If slot >= 0
            If RetryAt[slot] < 0.0 || Utility.GetCurrentRealTime() < RetryAt[slot]
                Return "already checked"
            EndIf
            If (nativePath || original.GetSkin() == PeerSkin) && peer.Is3DLoaded() && (peer.GetWornForm(8) || NailsPresent(peer))
                Return "already visible or covered"
            EndIf
        EndIf
    EndIf
    If !SafeToRefresh(peer)
        Return "stand on foot with menus closed"
    EndIf
    Race species = peer.GetRace()
    If !species || !CompatibleRaces.HasForm(species)
        Return "unsupported race or transformation"
    EndIf
    If who.GetNumOverlayHeadParts() > 0
        Int overlay = who.GetIndexOfOverlayHeadPartByType(1)
        If overlay >= 0
            HeadPart displayed = who.GetNthOverlayHeadPart(overlay)
            If displayed && displayed != Part(who, 1) && displayed != AcalyphaFace && displayed != LegacyFace
                Return "transformed face active"
            EndIf
        EndIf
    EndIf
    ; GetBaseObject supplies the actor's skin. The second base can help
    ; identify a face, but writing to it alone can miss the visible body.
    Armor prior = original.GetSkin()
    Armor resolvedSkin = who.GetSkin()
    Bool identified = Matches(peer, who, original, manual)
    If !manual && !identified
        Return "face data not matched"
    EndIf
    ; A temporary actor is not necessarily a player. Always require
    ; both an identity match and Together's confirmation.
    If !peer || !SkyrimTogetherUtils.IsRemotePlayer(peer)
        Return "remote player not confirmed"
    EndIf
    If !identified
        Return "no Acalypha match"
    EndIf
    If !manual && prior && prior != PeerSkin && prior != OriginalSkin && prior != species.GetSkin()
        Return "another custom skin is active"
    EndIf
    If !manual && resolvedSkin && resolvedSkin != PeerSkin && resolvedSkin != OriginalSkin && resolvedSkin != species.GetSkin()
        Return "another custom skin is active"
    EndIf
    If !Enabled || !SafeToRefresh(peer) || !original || !who || peer.GetBaseObject() != original || ModelBase(peer) != who || peer.GetRace() != species || original.GetSkin() != prior || who.GetSkin() != resolvedSkin || Utility.IsInMenuMode()
        Return "target changed, try again"
    EndIf
    If !PrivateBase(who, player) || !PrivateBase(original, player) || !Matches(peer, who, original, manual)
        Return "target changed, try again"
    EndIf
    If !peer || !SkyrimTogetherUtils.IsRemotePlayer(peer) || !SafeToRefresh(peer) || !original || !who || peer.GetBaseObject() != original || ModelBase(peer) != who || peer.GetRace() != species || original.GetSkin() != prior || who.GetSkin() != resolvedSkin || Utility.IsInMenuMode()
        Return "target changed, try again"
    EndIf
    If nativePath
        String op = "Hilda.apply"
        If manual
            op = "Hilda.manual"
        EndIf
        Int result = LiveSkin(peer, op)
        If result != 1 && result != 2
            Remember(refId)
            Return BridgeError(result)
        EndIf
        If !Enabled || !SafeToRefresh(peer) || peer.GetFormID() != refId || !SkyrimTogetherUtils.IsRemotePlayer(peer) || peer.GetRace() != species || Utility.IsInMenuMode()
            Return "target changed before refresh"
        EndIf
    Else
        If prior != PeerSkin
            original.SetSkin(PeerSkin)
        EndIf
        If !original || original.GetSkin() != PeerSkin
            Remember(refId)
            If original && original.GetFormID() == 0
                Return "skin write failed on base 0"
            EndIf
            Return "skin write failed"
        EndIf
    EndIf
    ; The skin pointer alone cannot prove the currently loaded meshes match.
    ; Refresh once even for preassigned skins and after a deliberate retry.
    If !peer || !peer.Is3DLoaded() || peer.IsOnMount() || peer.GetBaseObject() != original || ModelBase(peer) != who
        Return "waiting for character model"
    EndIf
    If !manual && prior == PeerSkin && NailsPresent(peer)
        Remember(refId)
        Return "nail mesh present"
    EndIf
    Remember(refId)
    ; peer.QueueNiNodeUpdate() omitted to preserve remote FaceGen tint on 0xFF actors
    If !manual
        Return "refresh requested"
    EndIf
    Utility.Wait(1.2)
    If !peer || !peer.Is3DLoaded() || peer.GetBaseObject() != original || ModelBase(peer) != who
        Return "target left view"
    EndIf
    If nativePath
        Int verified = LiveSkin(peer, "Hilda.verify")
        If verified != 2
            Return BridgeError(verified)
        EndIf
        If !peer || !peer.Is3DLoaded() || peer.GetFormID() != refId
            Return "target left view"
        EndIf
    ElseIf !original || original.GetSkin() != PeerSkin
        Return "another change replaced the skin"
    EndIf
    If NailsPresent(peer)
        Return "nail mesh detected"
    EndIf
    If peer.GetWornForm(8)
        Return "skin set, hand slot occupied"
    EndIf
    Return "skin set, nail mesh unconfirmed"
EndFunction

; Some clients do not let the crosshair pick another player. Only use
; a nearby fallback if exactly one confirmed Acalypha matches in range.
Actor Function NearbyMatch()
    Actor player = Game.GetPlayer()
    If !player || GetReference() != player
        Return None
    EndIf
    Cell area = player.GetParentCell()
    If !area
        Return None
    EndIf
    Int count = area.GetNumRefs(43)
    If count > 48
        Return None
    EndIf
    Actor found = None
    While count > 0 && Enabled
        count -= 1
        Actor candidate = area.GetNthRef(count, 43) as Actor
        If candidate && candidate != player && Temporary(candidate) && candidate.Is3DLoaded() && player.GetDistance(candidate) < 512.0
            ActorBase original = candidate.GetBaseObject() as ActorBase
            ActorBase who = ModelBase(candidate)
            If PrivateBase(original, player) && PrivateBase(who, player) && Matches(candidate, who, original, False) && candidate && SkyrimTogetherUtils.IsRemotePlayer(candidate)
                If found && candidate != found
                    Return None
                EndIf
                found = candidate
            EndIf
        EndIf
    EndWhile
    Return found
EndFunction

Function CheckPeer(Actor peer)
    If !Enabled || !peer || Refreshing || !Temporary(peer)
        Return
    EndIf
    Refreshing = True
    Inspect(peer, False)
    Refreshing = False
EndFunction

Event OnKeyDown(Int keyCode)
    ; Shift + F8. No equipment changes, no console commands.
    If keyCode != 66 || !Enabled || Utility.IsInMenuMode() || !(Input.IsKeyPressed(42) || Input.IsKeyPressed(54))
        Return
    EndIf
    Float stamp = Utility.GetCurrentRealTime()
    If stamp < NextManual
        Return
    EndIf
    If Refreshing
        Debug.Notification("Acalypha - still checking, try again")
        Return
    EndIf
    NextManual = stamp + 3.0
    Refreshing = True
    Actor target = Game.GetCurrentCrosshairRef() as Actor
    If !target || target == Game.GetPlayer() || !Temporary(target) || !SkyrimTogetherUtils.IsRemotePlayer(target)
        Actor nearby = NearbyMatch()
        If nearby
            target = nearby
        EndIf
    EndIf
    String label = ""
    String details = ""
    If target
        label = target.GetDisplayName() + " "
        ActorBase original = target.GetBaseObject() as ActorBase
        ActorBase active = ModelBase(target)
        If original && active
            label = label + "[" + original.GetSex() + "/" + active.GetSex() + "] "
            details = " ref=" + target.GetFormID() + " base=" + original.GetFormID() + " active=" + active.GetFormID() + " named=" + NamedPeer(target)
        EndIf
    EndIf
    String status = Inspect(target, True)
    Refreshing = False
    Debug.Notification("Acalypha - " + label + status)
    Debug.Trace("Acalypha 1.6.7 " + label + status + details, 0)
EndEvent

Event OnCrosshairRefChange(ObjectReference ref)
    If Enabled && ref && !Utility.IsInMenuMode()
        CheckPeer(ref as Actor)
    EndIf
EndEvent

; Check at most ten character references per pass. No retained references
; to transient players, no effects on NPCs, no inventory or network writes.
Event OnUpdate()
    If !Enabled
        Return
    EndIf
    Actor player = Game.GetPlayer()
    Float delay = 3.0
    If player && GetReference() == player && player.Is3DLoaded() && !Utility.IsInMenuMode()
        CheckPeer(Game.GetCurrentCrosshairRef() as Actor)
        ; Cover nearby exterior actors across a cell edge as well.
        Actor nearby = Game.FindRandomActor(player.GetPositionX(), player.GetPositionY(), player.GetPositionZ(), 1000.0)
        If nearby
            CheckPeer(nearby)
        EndIf
        Cell area = player.GetParentCell()
        If area
            Int total = area.GetNumRefs(43)
            If Cursor >= total
                Cursor = 0
            EndIf
            Int left = 10
            While Cursor < total && left > 0 && Enabled
                Actor candidate = area.GetNthRef(Cursor, 43) as Actor
                Cursor += 1
                left -= 1
                If candidate
                    CheckPeer(candidate)
                EndIf
            EndWhile
            If Cursor < total
                delay = 1.5
            Else
                Cursor = 0
            EndIf
        EndIf
    EndIf
    If Enabled
        RegisterForSingleUpdate(delay)
    EndIf
EndEvent


