# Changelog

## v0.1.7-beta
- **Auditoria completa ponta-a-ponta (0 erros):**
  - Corrigidos os 6 presets RaceMenu `.jslot`: `hairColor` ajustado para preto carvão (`0x202424`) e removidas as 3 pinturas de guerra vanilla indesejadas (`WarPaint_01`, `WarPaint_03` e `BothiahTattoo_01`).
  - Confirmada paridade 100% byte-a-byte nos arquivos de corpo/mãos/pés compartilhados entre Mod 1 e Mod 2, fechamento total de texturas/meshes/ESPs e cobertura total de shapes nos arquivos `.osp`/`.osd`.

## v0.1.6-beta
- Incluído `AcalyphaHandsNails.nif` no `ShapeData/AcalyphaBody/` do BodySlide para preservar as unhas de bruxa após Batch Build.

## v0.1.5-beta
- Preset `Acalypha - Original Proportions (CBBE)` registrado para todos os grupos de armaduras vanilla CBBE e HDT-SMP (`CBBE Vanilla Outfits`, `CBBE Vanilla Outfits Physics`, `HDT-SMP Vanilla Armors 3BA`).

## v0.1.4-beta
- Comprimento das pontas das unhas de bruxa ajustado ao longo do eixo local `Z` de cada dedo para eliminar clipping nas costas da mão ao fechar o punho em combate.

## v0.1.3-beta
- Corpo `CBBE Body Physics` nu ajustado matematicamente (`fit_cbbe_to_acalypha.py`) para as proporções exatas da Acalypha original + bake 3D completo UNP→CBBE dos 8 mapas (diffuse, normal map `_msn` com tanquinho e coluna 3D, specular `_s`, subsurface `_sk` e pés porcelana).

## v0.1.2-beta
- Bake 3D UNP→CBBE de diffuse do corpo e mãos escuras + enxerto das unhas de bruxa (`for ALL_0/1 V8-g WITCH`) nas mãos CBBE + pesos `_0/_1` reais do CBBE.

## v0.1.1-beta
- Separação em dois mods independentes (`mod1_appearance_body` e `mod2_outfits_spells`) em CBBE + BodySlide.

## v0.1-beta
- Reinício de versionamento baseado no pacote SE 1.6.8 com visibilidade universal no Skyrim Together Reborn (`AcalyphaPeer168.dll` em `00_Core` + patch `AcalyphaPeerAppearance.pex`), correção de `Acalypha_Sculpt.nif` e `hairHL` XMLs.
