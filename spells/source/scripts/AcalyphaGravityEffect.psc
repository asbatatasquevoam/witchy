Scriptname AcalyphaGravityEffect extends ActiveMagicEffect

; Each cast owns its own marker. The visible orb is optional and never
; supplies the force, so a moving Havok prop cannot redirect the pull.
Activator Property FXEmptyActivator Auto
MiscObject Property UmbralOrb Auto
EffectShader Property OrbShader Auto

Actor victim
Actor sourceActor
ObjectReference anchor
ObjectReference visual
Bool finished = False
Bool visualFixed = False

Bool Function ValidPair()
    If finished || !victim || !sourceActor || victim == sourceActor
        Return False
    EndIf
    If victim.IsDead() || sourceActor.IsDead() || victim.IsDisabled() || sourceActor.IsDisabled()
        Return False
    EndIf
    If !victim.Is3DLoaded() || !sourceActor.Is3DLoaded()
        Return False
    EndIf
    Return !victim.IsInKillMove() && !victim.IsOnMount() && !victim.IsBeingRidden()
EndFunction

Function RemoveTemporary(ObjectReference temporary)
    If temporary
        temporary.DisableNoWait()
        temporary.Delete()
    EndIf
EndFunction

Function StopGravity()
    If finished
        Return
    EndIf
    finished = True
    ObjectReference oldAnchor = anchor
    ObjectReference oldVisual = visual
    anchor = None
    visual = None
    If oldVisual && OrbShader && visualFixed
        OrbShader.Stop(oldVisual)
    EndIf
    RemoveTemporary(oldVisual)
    RemoveTemporary(oldAnchor)
EndFunction

Float impactZ
Float focusX
Float focusY
Float focusZ
Float previousZ
Bool trackPelvis = False

; Prefer the live ragdoll center to the actor's possibly stale origin.
Float Function CenterHeight(Float rootZ)
    If trackPelvis
        Float z = NetImmerse.GetNodeWorldPositionZ(victim, "NPC Pelvis [Pelv]", False)
        If z > rootZ - 196.0 && z < rootZ + 640.0
            Return z
        EndIf
    EndIf
    Return rootZ + 64.0
EndFunction

; Keep the force marker separate from the visible ball. A turn must not
; instantly sweep the marker across the caster or pitch it into a slope.
Function FollowCaster()
    Float facing = sourceActor.GetAngleZ()
    Float dx = sourceActor.GetPositionX() + 192.0 * Math.Sin(facing) - focusX
    Float dy = sourceActor.GetPositionY() + 192.0 * Math.Cos(facing) - focusY
    Float stepXY = Math.Sqrt(dx * dx + dy * dy)
    If stepXY > 36.0
        dx = dx * 36.0 / stepXY
        dy = dy * 36.0 / stepXY
    EndIf
    focusX += dx
    focusY += dy
    Float floorZ = sourceActor.GetPositionZ()
    If floorZ < impactZ
        floorZ = impactZ
    EndIf
    focusZ = floorZ + 224.0
EndFunction

Function Lift(ObjectReference marker, Bool initial)
    Float x = victim.GetPositionX()
    Float y = victim.GetPositionY()
    Float z = victim.GetPositionZ()
    Float center = CenterHeight(z)
    Float rise = center - previousZ
    previousZ = center
    Float gap = focusZ - center
    ; Coast on the way up. Release above the target instead of reversing
    ; the pull. The next update catches the enemy as it starts to descend.
    If !initial && (gap <= 0.0 || (rise > 0.0 && rise * 2.0 >= gap))
        Return
    EndIf
    Float dx = focusX - x
    Float dy = focusY - y
    Float lateral = Math.Sqrt(dx * dx + dy * dy)
    Float reach = 156.0
    If center < impactZ + 112.0
        reach = 52.0
    EndIf
    If lateral > reach
        dx = dx * reach / lateral
        dy = dy * reach / lateral
    EndIf
    Float pullZ = focusZ
    If pullZ < center + 76.0
        pullZ = center + 76.0
    EndIf
    If pullZ < z + 128.0
        pullZ = z + 128.0
    EndIf
    Float force = -3.4
    If gap > 96.0 || initial
        force = -5.25
        If UmbralOrb
            force = -6.25
        EndIf
    ElseIf gap > 42.0 || rise < -10.0 || lateral > 80.0
        force = -4.4
        If UmbralOrb
            force = -5.0
        EndIf
    ElseIf UmbralOrb
        force = -4.0
    EndIf
    If finished || !marker
        Return
    EndIf
    marker.SetPosition(x + dx, y + dy, pullZ)
    ; A delayed or grounded marker must never drag the target down.
    If finished || !anchor || !ValidPair()
        Return
    EndIf
    Float rootNow = victim.GetPositionZ()
    Float bodyNow = CenterHeight(rootNow)
    If finished || !anchor
        Return
    EndIf
    Float actualZ = marker.GetPositionZ()
    If actualZ > bodyNow + 32.0 && actualZ > rootNow + 72.0 && !finished
        marker.PushActorAway(victim, force)
    EndIf
EndFunction

Event OnEffectStart(Actor akTarget, Actor akCaster)
    victim = akTarget
    sourceActor = akCaster
    If !FXEmptyActivator || !ValidPair()
        StopGravity()
        Return
    EndIf
    impactZ = victim.GetPositionZ()
    focusX = victim.GetPositionX()
    focusY = victim.GetPositionY()
    trackPelvis = NetImmerse.HasNode(victim, "NPC Pelvis [Pelv]", False)
    previousZ = CenterHeight(impactZ)
    focusZ = impactZ + 224.0
    If UmbralOrb
        Float dx = sourceActor.GetPositionX() - focusX
        Float dy = sourceActor.GetPositionY() - focusY
        Float distanceXY = Math.Sqrt(dx * dx + dy * dy)
        Float fraction = 0.5
        If distanceXY > 448.0
            fraction = 224.0 / distanceXY
        EndIf
        focusX += dx * fraction
        focusY += dy * fraction
        focusZ = impactZ + 264.0
    EndIf
    ObjectReference spawned = victim.PlaceAtMe(FXEmptyActivator)
    If finished || !spawned
        RemoveTemporary(spawned)
        StopGravity()
        Return
    EndIf
    anchor = spawned
    Lift(spawned, True)
    If finished
        Return
    EndIf
    If UmbralOrb
        ObjectReference orb = spawned.PlaceAtMe(UmbralOrb)
        If finished
            RemoveTemporary(orb)
            Return
        EndIf
        visual = orb
        If orb
            orb.BlockActivation(True)
        EndIf
    EndIf
    If !finished
        RegisterForSingleUpdate(0.085)
    EndIf
EndEvent

Event OnUpdate()
    ObjectReference current = anchor
    If !current || !ValidPair()
        StopGravity()
        Return
    EndIf
    If UmbralOrb
        ObjectReference orb = visual
        If orb && !visualFixed && orb.Is3DLoaded()
            orb.SetMotionType(4, False)
            If finished
                Return
            EndIf
            orb.SetPosition(focusX, focusY, focusZ)
            If finished
                Return
            EndIf
            If OrbShader
                OrbShader.Play(orb, -1.0)
            EndIf
            visualFixed = True
        EndIf
    Else
        FollowCaster()
    EndIf
    If finished || !anchor
        Return
    EndIf
    Lift(current, False)
    If !finished
        RegisterForSingleUpdate(0.085)
    EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
    StopGravity()
EndEvent
