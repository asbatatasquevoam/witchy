# Acalypha · Folder guide

This folder is the source for one Mod Organizer 2 installer (**Witchy v0.7.0-husband**). To rebuild the ZIP, select the nine top-level folders together. The ZIP should open directly to those folders, including `fomod/`. Install through MO2 and use only one copy of the mod at a time.

## Where to make changes

| Folder | Contents |
| --- | --- |
| `items` | Outfits, horns, wearable body, recipes and AcalyphaItems.esp |
| `human_appearance` | Human head, eyes, body, hands, skin, Witch - Human preset and Human starting plugin |
| `witch_appearance` | Witch body, runic eyes, face, sculpt, Witch preset and Witch starting plugin. The shared subfolder contains hair, physics, brows, mouth, feet, shared skin maps, the hair-switch script and the appearance startup file. |
| `spells` | AcalyphaSpells.esp, spell tomes, magic effects, gravity scripts, staff meshes and textures |
| `questline` | AcalyphaWitchQuest.esp, the eight scripts (and `Source/Scripts`) for The Incomplete Ritual, neutralized `VampireMorph` `.tri` meshes, and the `AcaGemMeals.dll` inventory helper for soul gems |
| `hunger` | Standalone ESL plugin `Hunger.esp` (`Hunger 1.1.2`), HUD bar (`Fullness.swf`), `GrHungerPlayer.pex`/`psc`, `Hunger.seq`, and `Docs/Hunger.md` |
| `docs` | This guide, the original item notes and multiplayer/soul-gem build references. The item notes describe an older standalone release. |
| `multiplayer` | The co-op viewer starting plugin and the runtime folder with the peer DLL, compiled appearance script and script source |
| `fomod` | Installer options, mod information and preview images |

## Installation choices

MO2 installs both sets of appearance assets, the shared files and multiplayer support on every selection. This lets the transformation quest use both forms. Choose **Human** to start the story in human form, **Witch** to start with the witch body, or **Co-op Viewer** to keep your own character's body.

Each choice installs exactly one version of AcalyphaAppearance.esp. Keep that name intact because scripts, RaceMenu presets and the quest use it. Keep AcalyphaWitchQuest.esp after AcalyphaAppearance.esp, AcalyphaItems.esp and AcalyphaSpells.esp in the load order.

## Maintaining the package

Keep game paths inside each asset folder intact. If a top-level folder moves, update its source path in fomod/ModuleConfig.xml. The installer places the assets directly under Skyrim's Data directory. The eight organizing folder names stay outside the game.

The AcaGemMeals directory contains rebuild notes for the inventory feature. This guide stays in the package. Only the original documentation files are installed under Data/Docs.

## Spell and outfit update · 0.6.1-aio.2

The three spell tomes now teach Ominousness, Ragnarök and Umbral. Existing spell IDs, effects and learning links are unchanged.

The base Royal outfit can be worn as a vampire or in Witch form. The first confirmed vampire conversion grants it if needed. Act II checks the same reward flag to avoid duplicates. Curing vampirism removes the outfit from the equipped slot if the player is human. It stays in inventory. The capeless and peltless variants keep their existing restrictions.

The ritual grants Witch's outfit and Witch's outfit unshod. On an older save, entering Witch form supplies a missing version on the first check. Both variants move to a private container outside Witch form. They return unequipped. Their crafting recipes are also hidden outside Witch form.

## Checking in game

1. Make a separate save, install the ZIP in MO2 and enable only one copy of the all-in-one package. Keep the quest plugin after its three masters.
2. Check each spell name in the magic menu. The spell tome title should match.
3. Test a completed vampire conversion. A bite that causes only disease is not a completed conversion. Allow one update cycle of about five seconds after the game registers vampirism. Check that the Royal outfit appears once and can be worn outside Witch form.
4. Enter Witch form, equip one of the two outfits, and switch back. Both should leave the inventory. Save, reload, and transform again. Confirm that the two outfits return without auto-equipping or multiplying.
5. Before removing the updated mod or reverting to an earlier build, return to Witch form to retrieve any stored outfits. Keep a separate pre-update save for rollback.

## Standalone Hunger update · 0.6.1-aio.3

Witchy no longer runs a hunger timer or modifies food, feeding, Survival hunger or regeneration. Loading an older save removes the four obsolete Witchy hunger abilities. Their IDs remain reserved so the save can identify them.

Install Hunger separately on each computer to get the gray fullness bar. Turn off other hunger systems, including Survival Mode, if you want only Hunger and Sacrosanct handling feeding. Sacrosanct still manages its vampire stages. Press F8 in gameplay to test starvation. Shift+F8 keeps its multiplayer function.

Make a separate save before upgrading. Disable the four older standalone Acalypha packages and previous all-in-one versions before enabling this build. Keep your existing appearance choice and plugin order.

## Eating filled soul gems

After the Act I ritual unlocks the Witch transformation, highlight a filled soul gem in your inventory and press **E** when the bottom action bar shows **[E] Eat** in place of **[E] Use**. The item card shows the percentage restored. The option stays available after you return to human form, including if you are a vampire. There is no need to equip a power or press Z.

Each press consumes one gem, including its shell. It restores the listed percentage of maximum Magicka. With Hunger 1.1.1 enabled, it also restores the same number of fullness points. Both meters stop at their maximum. A soul gem never advances Sacrosanct's blood feeding or vampire stages.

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

- Make a separate save before upgrading. Use Acalypha All in One 0.6.1-aio.5 with Hunger 1.1.1, SkyUI, Steam Skyrim SE 1.7.104 and SKSE64 2.3.1. The inventory helper is specific to that game and SKSE build. It is included in Witchy under `SKSE/Plugins/AcaGemMeals.dll` after installation.
- Keep the same appearance selection. Disable earlier all-in-one and standalone Acalypha packages. Install the same two updates on each co-op computer. The old Devour power is removed on load. Aspect of the Witch keeps working as before.
- For the first check, carry an empty gem and a filled one of the same type. Confirm that only the filled one offers **[E] Eat** after the unlock. Spend some Magicka, then eat it. Confirm that exactly one filled gem disappears, the empty gem remains, and both meters rise. Switch forms and repeat.
- For a test from empty, prepare a full Black Soul Gem, spend your Magicka, and press **F8** outside the menu to empty the gray meter. This starts starvation damage. Open the inventory promptly and eat the gem. Use the pre-update save if you need to roll back.
