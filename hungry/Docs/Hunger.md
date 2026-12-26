# Hunger 1.2.3

The gray meter above stamina shows how much fullness you have left. Its right edge stays in place as the fill shrinks with hunger and grows when you eat. The dark part shows how much you can restore.

The meter starts hidden when you load a save. When the fill moves by a visible step, the meter fades in over 0.25 seconds, starts fading out at 5 seconds and disappears at 6 seconds. This matches the dynamic health, Magicka and stamina bars in TrueHUD 1.1.10. Another visible change refreshes the timer without repeating the fade-in. A refill that reaches 100% briefly shows the full bar. At zero the meter hides immediately and starvation starts.

The meter has 245 steps. Small amounts of hunger accumulate until the displayed fill changes. At the default game speed, normal activity costs one step about every 18 seconds. Sprinting and combat make it move more frequently. The feeding rules and your saved fullness are unchanged.

Tab, Esc and other menus hide the meter immediately. After you close the last menu, a change while the menus were open shows the updated fill. Opening and closing a menu by itself keeps the meter hidden.

The gray fill uses TrueHUD’s frame, outline, color layer, overlay, shine and shadow with a base of `#606164`. Players without TrueHUD get a shaded standalone meter with the same dimensions.

## Install with Mod Organizer 2

1. Make a separate save. Install the Hunger ZIP as a mod. If updating a standalone Hunger installation, choose **Replace** for that mod so the display and script update together. Enable Hunger and `Hunger.esp`. Launch your game with SKSE64 for your Skyrim Special Edition or Anniversary Edition runtime. The ESP uses a light plugin slot and has only Skyrim.esm as a master.
2. Keep TrueHUD enabled for matching artwork. If an installed Witchy package includes an older copy of Hunger, put this standalone Hunger mod below it in the MO2 left pane. Enable the single Hunger.esp shown in Plugins. The meter reads TrueHUD's assets at runtime and leaves its files unchanged.
3. Keep Sacrosanct enabled for its vampire features. Hunger also runs independently. Leave Survival Mode and other hunger systems off if you only want Hunger and Sacrosanct to apply feeding rules.
4. In Skyrim Together, install matching copies and load orders on every computer. Each person has a separate meter saved with their character. The plugin runs locally, with no server component, shared bar or NPC food timer.

## Rules

| Action | Effect |
| --- | --- |
| Normal activity | Full to empty over 24 waking game hours |
| Wait or fast travel | Elapsed game time counts at the normal rate |
| Sleep, including interrupted sleep | No hunger cost or starvation damage during sleep |
| Sprint | 1.75 times normal drain |
| Combat | 2.25 times normal drain with any fighting style |
| Sprint in combat | 3 times normal drain |
| Eat as a non-vampire | Restore 30 points, or 15 for raw food, up to 100 |
| Feed as a vampire | Restore the whole bar after a successful feed |

The combat multiplier applies while in combat and for three seconds after a detected weapon swing, bow release, bash, spell or scroll. This includes utility spells. Food uses the game's food flag. Poisons and Gourmet's drug category are excluded.

Ordinary meals cannot feed vampires. Blood and unlocked Witchy soul gems can fill the gray bar. Only blood counts for Sacrosanct. A successful bite or accepted blood potion counts when the game records a new **Necks Bitten** event. This mod reads that counter and leaves Sacrosanct in charge of its feeding rules, thirst stages and powers. Becoming a vampire or curing vampirism keeps the existing meter.

At zero, each active one-second update deals 1.5% of maximum health before regeneration. Strong healing can offset damage. Starvation can kill. Damage never stacks into a large single hit after waiting. Eating or feeding stops the damage but does not refund lost health.

## Try it on a separate save

- Start full and wait six in-game hours. The gray fill should cover roughly three quarters of the track on the right. Wait six more hours and it should cover about half. Open Tab or Esc to check that the frame and fill disappear together.
- Eat enough to reach full or complete a successful vampire feed. Close the inventory and return to gameplay. Check that the full gray bar appears, then fades away after six seconds.
- Keep a meal or a way to feed handy. Press **F8** with no modifiers during gameplay. The meter should disappear and health should start falling immediately. **Shift+F8** stays available to Witchy's multiplayer feature.
- Eat a cooked meal or, as a vampire, finish a feed that Sacrosanct accepts. Check that the damage stops. Both partial and full refills show the updated meter briefly. F8 only empties this meter. It does not change vampire stages.
- Compare sleeping for six hours with waiting for six hours. Sleeping preserves the meter and waiting spends a quarter of a full bar. Check save and reload, sprint, spells and weapon attacks.
- Check a partial refill with stamina visible. On the 1280 × 720 HUD canvas, the gray frame measures 283 × 18, with a 245 × 10 fill. The center is at (1073, 656.8), giving a two-unit gap above the stamina frame. This position matches the separate TrueHUD bars at scale 1. Custom position, width or scale changes in the TrueHUD MCM do not move the Hunger meter.
- If the meter does not appear after a visible change, check that MO2 is loading this version's script and both SWFs. Check the running quest and alias with the console command `sqv GrHungerQuest`.

For rollback, restore your previous mod setup and use your pre-install save. The Papyrus source is in `Source/Scripts/GrHungerPlayer.psc`. Recompile it to change the gameplay values.

## Eating filled soul gems

After the Act I ritual unlocks the Witch transformation, highlight a filled soul gem in your inventory and press **E** when the bottom action bar shows **[E] Eat** in place of **[E] Use**. The item card shows the percentage restored. The option stays available after you return to human form, including if you are a vampire. There is no need to equip a power or press Z.

Each press consumes one gem, including its shell. It restores the listed percentage of maximum Magicka. With Hunger enabled, it also restores the same number of fullness points. Both meters stop at their maximum. A soul gem never advances Sacrosanct's blood feeding or vampire stages.

| Gem | Petty soul | Lesser soul | Common soul | Greater soul | Grand soul |
| --- | ---: | ---: | ---: | ---: | ---: |
| Petty | 12% | 20% | 31% | 45% | 64% |
| Lesser | 15% | 25% | 36% | 50% | 69% |
| Common | 18% | 28% | 40% | 55% | 74% |
| Greater | 22% | 32% | 44% | 62% | 80% |
| Grand | 26% | 36% | 48% | 68% | 85% |
| Black | 30% | 40% | 54% | 75% | **100%** |

Only a Black Soul Gem carrying a Grand soul can refill both meters from empty in one use. Skyrim represents a full black soul at Grand strength. Some combinations require other mods that let a gem hold a soul above its normal capacity. This feature leaves soul trapping and capacity rules alone.

The six ordinary gem types are supported, whether found filled or filled by the player. Empty gems, quest-specific forms, Azura's Star, the Black Star and new gem types from other plugins are excluded. If the selected stack cannot be verified, the helper skips it.

### Installation and first test

- Make a separate save before upgrading. For soul gem eating, the Witchy inventory helper requires its matching Skyrim SE and SKSE64 versions. The inventory helper is specific to that game and SKSE build. It is included in Witchy under `SKSE/Plugins/AcaGemMeals.dll` after installation.
- If using Witchy, keep the same appearance selection and install matching versions of Hunger and Witchy on each co-op computer.
- For the first check, carry an empty gem and a filled one of the same type. Confirm that only the filled one offers **[E] Eat** after the unlock. Spend some Magicka, then eat it. Confirm that exactly one filled gem disappears, the empty gem remains, and both meters rise. Switch forms and repeat.
- For a test from empty, prepare a full Black Soul Gem, spend your Magicka, and press **F8** outside the menu to empty the gray meter. This starts starvation damage. Open the inventory promptly and eat the gem. Use the pre-update save if you need to roll back.
