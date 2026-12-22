# Changelog

## v0.3.1-husband (Física Faster HDT-SMP nas Roupas + Colisão de Coxa e Capuz)
- **Física Faster HDT-SMP restaurada em todos os outfits de `items/`:**
  - Portados todos os 16 NIFs UNP com ossos de física HDT-SMP para `items/meshes/KNMPlayable/armor1..3/` + 12 XMLs de física em `items/meshes/KNMPlayable/physics/` (`WitchCloak.xml`, `Hood.xml`, `ShoulderCape.xml`, `WitchSkirt.xml`, `Mantle.xml`, `Robe.xml`, `Feathers.xml`, `SplitSkirt.xml`, `Tunic.xml`, etc.).
- **Correção de clipping da coxa ao correr/agachar (`Witch's outfit` e `Royal outfit`):**
  - Adicionado `BodyCollision.xml` (`<per-triangle-shape name="Body">`, tag `AcalyphaBodyCol`) em `femalebody_0/1.nif` de ambos os mods.
  - Atualizados `SplitSkirt.xml` e `WitchSkirt.xml` para colidir com `AcalyphaBodyCol` e ampliado o limite angular/linear frontal dos painéis da saia.
- **Correção de clipping do cabelo com o capuz (`Shearling outfit`):**
  - Reforçado `Hood.xml` com colisores de triângulo tanto em `Hood` quanto em `FurHood` (`margin 0.28`) contra `AcalyphaHair`.

## v0.3.0-husband (UNP / BHUNP Nativo)
- **Migração completa de CBBE → UNP / BHUNP nativo:**
  - Removidas todas as configurações e pastas `CalienteTools/` (CBBE BodySlide) de `appearance/` e `items/`.
  - Restaurado o corpo 4K UNP original da Acalypha (`femalebody_0/1.nif`, `femalehands_0/1.nif`, `femalefeet_0/1.nif` e texturas 4K UNP originais sem bake) mantendo o recorte das unhas de bruxa para punho fechado.
  - Atualizado `AcalyphaHairSwitch.pex` / `.psc` para disparar automaticamente a variante *drape* (Faster HDT-SMP) ao equipar os sets `Royal outfit*` e `Shearling outfit*` de `AcalyphaItems.esp`.
  - Corrigidos os índices globais de ossos SSE (`NiSkinPartition`) em 21 NIFs de `appearance/` e `items/` (incluindo `shouldercape.nif`, `HHChest`, `Heavy_T1__Cloak`, `LIGHT_T1_TORSO`, `Sis`, `scarletdawn_boots`, `femalebody` e `femalehands`).
  - Atualizados `fomod/info.xml`, `fomod/ModuleConfig.xml` e `README.md` para UNP / BHUNP.
  - Preservadas todas as correções de multiplayer (`AcalyphaPeer168.dll`, `AcalyphaPeerAppearance.pex`, `femalehead.nif stype=4` e 6 presets `.jslot` limpos).

## v0.2.1
- Sliders CBBE / BodySlide completos para todos os 14 outfits da pasta `items/`.

## v0.2.0-beta
- Substituído `mod2_outfits_spells/` por `items/` (`AcalyphaItems.esp`) como Mod 2 oficial.

## v0.1.13-beta
- Marco estável do Mod 1: restaurado `stype=4` no `femalehead.nif` (zero crash RaceMenu + cor rosto/corpo casada), `NOP` em `QueueNiNodeUpdate()` (zero Dark Face no multiplayer), `AcalyphaPeer168.dll` corrigida (`-3`), corpo CBBE Body Physics + bake 3D completo + unhas de bruxa corrigidas.
