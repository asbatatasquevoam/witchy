# Hunger 1.1.2

A thin gray bar above stamina shows how full your character is. It starts full on the first load and shrinks from the right. An empty bar disappears. Opening a menu hides the meter, even in co-op when the game keeps running. It returns with the current fullness after you leave the last menu.

## Install with Mod Organizer 2

1. Make a separate save. Install the Hunger ZIP as a mod and enable both the mod and `Hunger.esp`. Launch your game with SKSE64 for your Skyrim Special Edition or Anniversary Edition runtime. The ESP uses a light plugin slot and has only Skyrim.esm as a master.
2. If you play with Witchy, use **Acalypha – All in One 0.6.1-aio.5**. Disable the four separate Acalypha packages and any earlier all-in-one copy. Select the same appearance option as before. Keep the quest ESP after the appearance, items and spells plugins.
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

- Open the Tab menu and then the inventory. Eat a meal. Close the inventory and return to gameplay. The updated gauge should stay hidden until all menus close. Press Esc to check that the journal also hides it.

- Keep a meal or a way to feed handy. Press **F8** with no modifiers during gameplay. The meter should disappear and health should start falling immediately. **Shift+F8** stays available to Witchy's multiplayer feature.
- Eat a cooked meal or, as a vampire, finish a feed that Sacrosanct accepts. Check that the meter returns and damage stops. F8 only empties this meter. It does not change vampire stages.
- Compare sleeping for six hours with waiting for six hours. Sleeping preserves the meter and waiting spends a quarter of a full bar. Check save and reload, sprint, spells and weapon attacks.
- If nothing appears even after eating, check SKSE64, the active plugin, and whether MO2 shows the script, SEQ and SWF from Hunger. The console command `sqv GrHungerQuest` can help check the running quest and player alias. The meter uses its original length and half the original thickness. It is centered at (1073, 655) on the 1280 by 720 HUD canvas, 22 units above the right-aligned TrueHUD stamina bar. The position is fixed and will stay there if you move stamina in the HUD settings.

For rollback, restore your previous mod setup and use your pre-install save. The Papyrus source is in `Source/Scripts/GrHungerPlayer.psc`. Recompile it to change the gameplay values.

## Eating filled soul gems

After the Act I ritual unlocks the Witch transformation, highlight a filled soul gem in your inventory and press **E** when the bottom action bar shows **[E] Eat** in place of **[E] Use**. The item card shows the percentage restored. The option stays available after you return to human form, including if you are a vampire. There is no need to equip a power or press Z.

Each press consumes one gem, including its shell. It restores the listed percentage of maximum Magicka. With Hunger 1.1.2 enabled, it also restores the same number of fullness points. Both meters stop at their maximum. A soul gem never advances Sacrosanct's blood feeding or vampire stages.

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

- Make a separate save before upgrading. Use Acalypha All in One 0.6.1-aio.5 with Hunger 1.1.2, SkyUI, Steam Skyrim SE 1.7.104 and SKSE64 2.3.1. The inventory helper is specific to that game and SKSE build. It is included in Witchy under `SKSE/Plugins/AcaGemMeals.dll` after installation.
- Keep the same appearance selection. Disable earlier all-in-one and standalone Acalypha packages. Install the same two updates on each co-op computer. The old Devour power is removed on load. Aspect of the Witch keeps working as before.
- For the first check, carry an empty gem and a filled one of the same type. Confirm that only the filled one offers **[E] Eat** after the unlock. Spend some Magicka, then eat it. Confirm that exactly one filled gem disappears, the empty gem remains, and both meters rise. Switch forms and repeat.
- For a test from empty, prepare a full Black Soul Gem, spend your Magicka, and press **F8** outside the menu to empty the gray meter. This starts starvation damage. Open the inventory promptly and eat the gem. Use the pre-update save if you need to roll back.
