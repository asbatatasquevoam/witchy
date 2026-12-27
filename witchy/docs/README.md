# Acalypha · Folder guide (Witchy v0.8.0)

This folder is the source for one Mod Organizer 2 installer (**Witchy v0.8.0**). To rebuild the ZIP, select the eight top-level folders together (`docs`, `fomod`, `human_appearance`, `items`, `multiplayer`, `questline`, `spells`, `witch_appearance`). The `Hunger` mod is distributed separately (`hungry/`).

## Highlights in `v0.8.0`

- **Royal outfit back fix:** `WWTorso_0/1.nif` no longer embed `BodyFemaleBigCompleteBody`; clothing uses Slot `52` so the player's real Slot `32` skin shows cleanly (smooth pre-ritual, scarred post-ritual human, dark witch mark in Witch Form).
- **Unified skin tone:** `ApplyNativeSkinTone()` matches body/hands/feet (`NiOverride` `Key=7`) to the head/neck tint RGB with zero `PO3_SKSEFunctions.SetSkinColor()`.
- **Horns exclusive to transformation:** `KNMP_WearHornsAA` and Slot `51` removed from all 4 outfits and moved to `AcaQ_WitchHorns_ARMO` (`0x06000890`).
- **Seamless outfit swaps:** Vampire equips `Royal outfit` and non-vampire human restores prior equipped armor *before* unequipping Witch gear.
- **Editable dark fog (`docs/TransformFog/`):** replaces the shock effect during transformations; tweak `fog_config.json` and run `python apply_fog_config.py`, or change `AcaQ_TransformFogDuration` live in console.
- **Zero-DLL Skyrim Together Reborn `1.8.4` sync:** `AcalyphaPeerAppearance` rewritten in pure Papyrus + `NiOverride` reading natively synced `AcaQ_Sync*` armor/beacons (`0x06000890`–`0x0600089A`) — no `AcalyphaPeer168.dll` needed (eliminating Windows 11 Smart App Control `000011C7`).


This folder is the source for one Mod Organizer 2 installer (**Witchy v0.7.4-local**). To rebuild the ZIP, select the eight top-level folders together. The ZIP should open directly to those folders, including `fomod/`. Install through MO2 and use only one copy of the mod at a time.

> **Standalone Hunger:** The `Hunger` mod is distributed separately as a standalone mod and is **not** bundled inside Witchy (`v0.7.1-husband+`). Witchy still keeps legacy hunger stubs and strips the four obsolete Witchy hunger abilities and old Devour power on load for save compatibility.

## Upgrading to v0.7.4-local

This full installer includes the eye and outfit changes. Disable any separate Vampire Eyes Fix when installing it.

- **Vampire eyes.** Leave Pocky's Quirk Eyes enabled. Vampires, including Sacrosanct characters, use `Quirk\Eyes\32_Red.dds` outside Witch Form. The female vampire eye mesh has no rune glow. Witch Form uses its original glowing blue eyes. The quest refreshes the visible eyes after a transformation and when loading a save.
- **Royal outfits.** Standard, capeless and peltless Royal outfits now leave slot 51 free and have no horns. If you saved with a Royal outfit equipped, unequip it and put it back on once to refresh the model. Witch and Shearling outfits retain their horns.

Install the full archive once in MO2. Replace the previous all-in-one installation and disable the separate **Peach Tones and Black Body Hair** patch. Keep a save from before the upgrade. Choose **Human** for the smooth back before the ritual. The **Witch** starting option deliberately keeps its original marked body.

- **Appearance.** The 1.0.1 colors, black body hair and restored original pink tips are included. The human body texture belongs under `human_appearance/assets`, the transformed body under `witch_appearance/assets` and the body built into outfits under `items`. All three are already installed by the FOMOD.
- **Back.** The human skin uses `BodySmooth_1_msn.dds` until the player knows **Aspect of the Witch**. Learning the Z power restores the original scar on the human back. The Witch skin keeps its original normal map. All three appearance plugins define the additional human skin so their record IDs agree.
- **Hair.** Choose a hairstyle and color in RaceMenu. Transforming uses that choice. Keep any mod supplying the hairstyle enabled.
- **Spells.** Learned **Ominousness**, **Ragnarök** and **Umbral** appear in Witch Form. The quest remembers them while human, including spells from earlier saves and tomes. The Z power remains accessible. Skyrim may clear favorites or hotkeys when spells leave the list.
- **Outfits.** Entering Witch Form equips the booted Witch's outfit once. You can then change clothes freely. Returning to normal equips the base Royal outfit for a vampire, including Sacrosanct vampires. Other characters keep the previous return behavior. Keep the reward outfits in your inventory so they are available to equip.

The form rules live in the quest and player alias scripts under `questline/Source/Scripts`. Package the matching compiled files under `questline/scripts`. The spell records and tome links in `spells` are unchanged. Use the existing SKSE and powerofthree's Papyrus Extender requirements.

## Where to make changes

| Folder | Contents |
| --- | --- |
| `items` | Outfits, horns, wearable body, recipes and `AcalyphaItems.esp` |
| `human_appearance` | Human head, eyes, body, hands, skin, `Witch - Human` preset and Human starting plugin |
| `witch_appearance` | Witch body, runic eyes, face, sculpt, `Witch` preset and Witch starting plugin. The `shared` subfolder contains hair, physics, brows, mouth, feet, shared skin maps, the hair-switch script and the appearance startup file. |
| `spells` | `AcalyphaSpells.esp`, spell tomes, magic effects, gravity scripts, staff meshes and textures |
| `questline` | `AcalyphaWitchQuest.esp`, the eight scripts (and `Source/Scripts`) for The Incomplete Ritual, neutralized `VampireMorph` `.tri` meshes, and the optional `AcaGemMeals.dll` inventory helper for soul gems |
| `docs` | This guide, the original item notes and multiplayer/soul-gem build references. The item notes describe an older standalone release. |
| `multiplayer` | The co-op viewer starting plugin and the runtime folder with the optional peer DLL, compiled appearance script and script source |
| `fomod` | Installer options, mod information and preview images |

## Installation choices

MO2 installs both sets of appearance assets, the shared files and multiplayer scripts on every selection. This lets the transformation quest use both forms. Choose **Human** to start the story in human form, **Witch** to start with the witch body, or **Co-op Viewer** to keep your own character's body.

Each choice installs exactly one version of `AcalyphaAppearance.esp`. Keep that name intact because scripts, RaceMenu presets and the quest use it. Keep `AcalyphaWitchQuest.esp` after `AcalyphaAppearance.esp`, `AcalyphaItems.esp` and `AcalyphaSpells.esp` in the load order.

### Optional SKSE DLLs & Windows error `000011C7`

The second FOMOD group lets you choose whether to install the two unsigned freestanding SKSE DLLs (both built specifically for Steam Skyrim SE `1.7.104` + SKSE64 `2.3.1`):

- **`AcaGemMeals.dll` (`[E] Eat` soul gems)** — Recommended. Consumes filled soul gems in the SkyUI inventory to restore Magicka (and sends `AcaGemEaten` for standalone `Hunger` if installed).
- **`AcalyphaPeer168.dll` (Co-op Viewer)** — Optional. Only needed on the **Co-op Viewer** PC in Skyrim Together Reborn (not needed on Acalypha's own PC).

If SKSE reports **`couldn't load plugin (000011C7)`** (Win32 error `4551`: *An Application Control policy has blocked this file*), Windows 11 **Smart App Control** is blocking unsigned downloaded DLLs:
1. Uncheck the blocked DLL in the Witchy FOMOD installer (Witchy itself runs normally without `AcalyphaPeer168.dll` on the Acalypha PC), **or**
2. Right-click the downloaded `.zip` → **Properties** → check **Unblock** before extracting/installing in MO2. If Windows 11 Smart App Control itself still blocks unsigned DLLs, it only allows them when turned off in *Windows Security → App & browser control → Smart App Control*.

## Maintaining the package

Keep game paths inside each asset folder intact. If a top-level folder moves, update its source path in `fomod/ModuleConfig.xml`. The installer places the assets directly under Skyrim's `Data` directory. The eight organizing folder names stay outside the game.

The `AcaGemMeals` directory contains rebuild notes for the inventory feature. This guide stays in the package. Only the original documentation files are installed under `Data/Docs`.

## Changes in `v0.7.1-husband`

- Removed bundled `hunger/` folder (now maintained as a standalone mod).
- Fixed invisible neck gap after toggling Witch Form ↔ Normal Form multiple times (`AcaQ_QuestScript.psc` now skips `IsExtraPart()` hair sub-parts in head-part deduplication, syncs `UpdateWeight(neckDelta)` on weight changes, and avoids leaving raw `ChangeHeadPart()` calls after `QueueNiNodeUpdate()`).
- Updated `femalehead.nif` and `femalehead_human.nif` (`BSDismemberSkinInstance` partition 0 changed from `230` to `130`, matching multi-partition head safety).
- Made `AcaGemMeals.dll` and `AcalyphaPeer168.dll` optional checkboxes in the FOMOD with guidance for Windows 11 error `000011C7`.

## Spell and outfit update · 0.6.1-aio.2

The three spell tomes now teach **Ominousness**, **Ragnarök** and **Umbral**. Existing spell IDs, effects and learning links are unchanged.

The base Royal outfit can be worn as a vampire or in Witch form. The first confirmed vampire conversion grants it if needed. Act II checks the same reward flag to avoid duplicates. Curing vampirism removes the outfit from the equipped slot if the player is human. It stays in inventory. The capeless and peltless variants keep their existing restrictions.

The ritual grants Witch's outfit and Witch's outfit unshod. On an older save, entering Witch form supplies a missing version on the first check. Both variants move to a private container outside Witch form. When the player transforms again, both variants return and the booted version equips automatically. Their crafting recipes are also hidden outside Witch form.

## Eating filled soul gems

After the Act I ritual unlocks the Witch transformation, highlight a filled soul gem in your inventory and press **E** when the bottom action bar shows **[E] Eat** in place of **[E] Use**. The item card shows the percentage restored. The option stays available after you return to human form, including if you are a vampire. There is no need to equip a power or press Z.

Each press consumes one gem, including its shell. It restores the listed percentage of maximum Magicka. With standalone **Hunger** enabled, it also restores the same number of fullness points. Both meters stop at their maximum. A soul gem never advances Sacrosanct's blood feeding or vampire stages.

| Gem | Petty soul | Lesser soul | Common soul | Greater soul | Grand soul |
| --- | ---: | ---: | ---: | ---: | ---: |
| Petty | 12% | 20% | 31% | 45% | 64% |
| Lesser | 15% | 25% | 36% | 50% | 69% |
| Common | 18% | 28% | 40% | 55% | 74% |
| Greater | 22% | 32% | 44% | 62% | 80% |
| Grand | 26% | 36% | 48% | 68% | 85% |
| Black | 30% | 40% | 54% | 75% | **100%** |
