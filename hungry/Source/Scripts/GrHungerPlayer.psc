Scriptname GrHungerPlayer extends ReferenceAlias

; One quest alias on the local player. Skyrim serializes these fields in each save.
Float fullness = 100.0
Float lastDay
Float activeUntil
Int lastBites
Bool started
Bool sleeping
Int loadDelay
Bool relativePath
String hud = "HUD Menu"
String clip = "_root.GrHungerMeter"
String[] hudBlockers
Bool menuHidden
Int menuRevision
Bool standaloneArt
Int lastMeterWidth
Float meterUntil

Event OnInit()
    StartMonitoring()
EndEvent

Event OnPlayerLoadGame()
    StartMonitoring()
EndEvent

Function StartMonitoring()
    Actor p = Game.GetPlayer()
    If !started
        lastDay = Utility.GetCurrentGameTime()
        lastBites = Game.QueryStat("Necks Bitten")
        started = True
    EndIf
    If sleeping || p.GetSleepState() >= 3
        lastDay = Utility.GetCurrentGameTime()
        sleeping = p.GetSleepState() >= 3
    EndIf
    activeUntil = 0.0
    loadDelay = 0
    relativePath = False
    standaloneArt = False
    ; Loading a save establishes the baseline, without reporting a meal or drain.
    lastMeterWidth = MeterWidth()
    HideMeter()
    UnregisterForUpdate()
    RegisterForSleep()
    RegisterForKey(66)
    RegisterForMenu(hud)
    RegisterForModEvent("AcaGemEaten", "GrSoulMeal")
    ListenForAttacks(p)
    WatchMenus()
    RegisterForSingleUpdate(1.0)
EndFunction

Function ListenForAttacks(Actor p)
    RegisterForAnimationEvent(p, "weaponSwing")
    RegisterForAnimationEvent(p, "weaponLeftSwing")
    RegisterForAnimationEvent(p, "bowRelease")
    RegisterForAnimationEvent(p, "bashStart")
EndFunction

Event OnRaceSwitchComplete()
    ListenForAttacks(Game.GetPlayer())
EndEvent

Event OnAnimationEvent(ObjectReference akSource, String asEventName)
    activeUntil = Utility.GetCurrentRealTime() + 3.0
EndEvent

Event OnSpellCast(Form akSpell)
    If (akSpell as Spell) || (akSpell as Scroll)
        activeUntil = Utility.GetCurrentRealTime() + 3.0
    EndIf
EndEvent

; One full meter lasts one awake game day. Charge time skips at the resting rate.
Function AdvanceClock(Actor p, Float dayNow)
    Float days = dayNow - lastDay
    lastDay = dayNow
    If days <= 0.0 || sleeping || p.GetSleepState() >= 3 || fullness <= 0.0
        Return
    EndIf
    Float rate = 1.0
    If days <= 0.00138889
        If p.IsSprinting()
            rate += 0.75
        EndIf
        If p.IsInCombat() || Utility.GetCurrentRealTime() < activeUntil
            rate += 1.25
        EndIf
    EndIf
    fullness -= days * 100.0 * rate
    If fullness < 0.0
        fullness = 0.0
    EndIf
EndFunction

Event OnSleepStart(Float afSleepStartTime, Float afDesiredSleepEndTime)
    AdvanceClock(Game.GetPlayer(), afSleepStartTime)
    sleeping = True
    activeUntil = 0.0
EndEvent

Event OnSleepStop(Bool abInterrupted)
    lastDay = Utility.GetCurrentGameTime()
    sleeping = False
EndEvent

Bool Function IsVampire(Actor p)
    GlobalVariable status = Game.GetFormFromFile(0xED06D, "Skyrim.esm") as GlobalVariable
    If status && status.GetValue() > 0.0
        Return True
    EndIf
    Keyword vamp = Game.GetFormFromFile(0xA82BB, "Skyrim.esm") as Keyword
    Return vamp && (p.HasKeyword(vamp) || p.GetRace().HasKeyword(vamp))
EndFunction

Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
    Potion meal = akBaseObject as Potion
    If !meal || !meal.IsFood() || meal.IsPoison()
        Return
    EndIf
    ; Gourmet marks some drugs as food. No Gourmet master is required.
    Keyword drug = Keyword.GetKeyword("MAG_FoodTypeDrugs")
    If drug && meal.HasKeyword(drug)
        Return
    EndIf
    Actor p = Game.GetPlayer()
    If p.IsDead() || IsVampire(p)
        Return
    EndIf
    AdvanceClock(p, Utility.GetCurrentGameTime())
    If meal.HasKeyword(Game.GetFormFromFile(0xA0E56, "Skyrim.esm") as Keyword)
        fullness += 15.0
    Else
        fullness += 30.0
    EndIf
    If fullness > 100.0
        fullness = 100.0
    EndIf
    DrawMeter()
EndEvent

; Sacrosanct increments this stat only after accepting a feed. Do not advance
; its stages or trigger its scripts. A successful blood potion follows this path too.
Function CheckBloodFeed()
    Int bites = Game.QueryStat("Necks Bitten")
    If bites > lastBites
        fullness = 100.0
    EndIf
    lastBites = bites
EndFunction

Function Starve(Actor p)
    Float current = p.GetActorValue("Health")
    Float fraction = p.GetActorValuePercentage("Health")
    If current > 0.0 && fraction > 0.0 && fullness <= 0.0
        p.DamageActorValue("Health", (current / fraction) * 0.015)
    EndIf
EndFunction

Event OnUpdate()
    Actor p = Game.GetPlayer()
    If !p.IsDead() && !sleeping && p.GetSleepState() < 3 && !Utility.IsInMenuMode()
        AdvanceClock(p, Utility.GetCurrentGameTime())
        CheckBloodFeed()
        If fullness <= 0.0
            Starve(p)
        EndIf
        DrawMeter()
    EndIf
    RegisterForSingleUpdate(1.0)
EndEvent

Event OnKeyDown(Int keyCode)
    ; Do not consume Witchy's Shift+F8 or menu/text shortcuts.
    If keyCode != 66 || sleeping || Utility.IsInMenuMode() || UI.IsTextInputEnabled()
        Return
    EndIf
    If Input.IsKeyPressed(42) || Input.IsKeyPressed(54) || Input.IsKeyPressed(29) || Input.IsKeyPressed(157) || Input.IsKeyPressed(56) || Input.IsKeyPressed(184)
        Return
    EndIf
    Actor p = Game.GetPlayer()
    If p.IsDead() || p.GetSleepState() >= 3 || !Game.IsMovementControlsEnabled()
        Return
    EndIf
    lastBites = Game.QueryStat("Necks Bitten")
    lastDay = Utility.GetCurrentGameTime()
    fullness = 0.0
    DrawMeter()
    Starve(p)
EndEvent

; Menus can stop game-time updates, and co-op menus may leave time running.
; Use SKSE's open/close events, not the physical key that opened a menu.
Function WatchMenus()
    menuRevision += 1
    menuHidden = True
    hudBlockers = new String[26]
    hudBlockers[0] = "TweenMenu"
    hudBlockers[1] = "Journal Menu"
    hudBlockers[2] = "InventoryMenu"
    hudBlockers[3] = "MagicMenu"
    hudBlockers[4] = "MapMenu"
    hudBlockers[5] = "StatsMenu"
    hudBlockers[6] = "FavoritesMenu"
    hudBlockers[7] = "ContainerMenu"
    hudBlockers[8] = "Dialogue Menu"
    hudBlockers[9] = "BarterMenu"
    hudBlockers[10] = "GiftMenu"
    hudBlockers[11] = "Book Menu"
    hudBlockers[12] = "Crafting Menu"
    hudBlockers[13] = "Sleep/Wait Menu"
    hudBlockers[14] = "Training Menu"
    hudBlockers[15] = "Lockpicking Menu"
    hudBlockers[16] = "Quantity Menu"
    hudBlockers[17] = "MessageBoxMenu"
    hudBlockers[18] = "Console"
    hudBlockers[19] = "LevelUp Menu"
    hudBlockers[20] = "RaceSex Menu"
    hudBlockers[21] = "Loading Menu"
    hudBlockers[22] = "Main Menu"
    hudBlockers[23] = "CustomMenu"
    hudBlockers[24] = "Mod Manager Menu"
    hudBlockers[25] = "Tutorial Menu"
    Int i = 0
    While i < hudBlockers.Length
        RegisterForMenu(hudBlockers[i])
        i += 1
    EndWhile
    SyncVisibility(menuRevision)
EndFunction

Function HideMeter()
    meterUntil = 0.0
    If UI.IsMenuOpen(hud)
        UI.SetBool(hud, clip + "._visible", False)
        UI.InvokeInt(hud, clip + ".gotoAndStop", 1)
    EndIf
EndFunction

; Check the live menu stack only when loading or leaving menus. A newer
; transition wins if another menu opens while this one is closing.
Function SyncVisibility(Int revision)
    Int i = 0
    While i < hudBlockers.Length
        If revision != menuRevision
            Return
        EndIf
        If UI.IsMenuOpen(hudBlockers[i])
            If revision == menuRevision
                menuHidden = True
                HideMeter()
            EndIf
            Return
        EndIf
        i += 1
    EndWhile
    If revision == menuRevision
        menuHidden = False
        DrawMeter()
    EndIf
EndFunction

Event OnMenuOpen(String menuName)
    If menuName == hud
        loadDelay = 0
        relativePath = False
        standaloneArt = False
        HideMeter()
        DrawMeter()
    Else
        menuRevision += 1
        menuHidden = True
        HideMeter()
    EndIf
EndEvent

Event OnMenuClose(String menuName)
    If menuName != hud
        menuRevision += 1
        Int revision = menuRevision
        Utility.WaitMenuMode(0.08)
        SyncVisibility(revision)
    EndIf
EndEvent

; Use whole units of the existing 245-unit fill. Sub-unit passive drain must
; accumulate before it can restart the display timer. At full, show all 245.
Int Function MeterWidth()
    If fullness <= 0.0
        Return 0
    EndIf
    Int width = 245 - (((100.0 - fullness) * 2.45) as Int)
    If width < 1
        Return 1
    ElseIf width > 245
        Return 245
    EndIf
    Return width
EndFunction

Function DrawMeter()
    If !UI.IsMenuOpen(hud)
        Return
    EndIf
    ; A food or soul gem event can request a redraw inside InventoryMenu.
    If menuHidden || Utility.IsInMenuMode()
        HideMeter()
        Return
    EndIf
    Int width = MeterWidth()
    If width == 0
        If lastMeterWidth != 0 || meterUntil != 0.0
            lastMeterWidth = 0
            HideMeter()
        EndIf
        Return
    EndIf
    ; A new movie starts blank. Defer committing a change until the HUD is
    ; ready so that refills made during loading or a menu appear on return.
    If UI.GetFloat(hud, clip + "._totalframes") == 246.0
        loadDelay = 0
        Float now = Utility.GetCurrentRealTime()
        If width == lastMeterWidth
            ; The movie fades at render speed. Release its artwork and also
            ; cover HUD replacements that suppress the movie's frame handler.
            If meterUntil > 0.0 && now >= meterUntil
                HideMeter()
            EndIf
            Return
        EndIf
        If menuHidden || Utility.IsInMenuMode()
            HideMeter()
            Return
        EndIf
        ; TrueHUD starts its fade at 5s and ends at 6s. Updating an active
        ; bar resumes from the end of its 0.25s fade-in, or earlier.
        If meterUntil <= now
            meterUntil = now + 6.0
        ElseIf meterUntil < now + 5.75
            meterUntil = now + 5.75
        EndIf
        lastMeterWidth = width
        UI.InvokeInt(hud, clip + ".gotoAndStop", width + 1)
        UI.SetBool(hud, clip + "._visible", True)
    ElseIf loadDelay > 0
        loadDelay -= 1
    Else
        ; The vanilla HUD and a replacement HUD can have different base paths.
        String[] args = new String[2]
        args[0] = "GrHungerMeter"
        args[1] = "-989"
        UI.InvokeStringA(hud, "_root.createEmptyMovieClip", args)
        If !standaloneArt
            ; The SWF sits beside the TrueHUD libraries so its imports resolve.
            If relativePath
                UI.InvokeString(hud, clip + ".loadMovie", "../GrHungerBar.swf")
                standaloneArt = True
            Else
                UI.InvokeString(hud, clip + ".loadMovie", "GrHungerBar.swf")
            EndIf
        ElseIf relativePath
            UI.InvokeString(hud, clip + ".loadMovie", "Hunger/Fullness.swf")
        Else
            UI.InvokeString(hud, clip + ".loadMovie", "exported/Hunger/Fullness.swf")
        EndIf
        relativePath = !relativePath
        loadDelay = 2
    EndIf
EndFunction


; Witchy handles the inventory item and Magicka. Hunger only handles fullness.
Event GrSoulMeal(String eventName, String strArg, Float numArg, Form sender)
    If eventName != "AcaGemEaten" || numArg <= 0.0 || numArg > 100.0 || !(sender as SoulGem)
        Return
    EndIf
    Actor p = Game.GetPlayer()
    If !p.IsDead()
        AdvanceClock(p, Utility.GetCurrentGameTime())
        fullness += numArg
        If fullness > 100.0
            fullness = 100.0
        EndIf
        DrawMeter()
    EndIf
EndEvent
