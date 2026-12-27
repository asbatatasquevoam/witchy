# Changelog

## v0.8.0 (Todos os 5 Bugs Locais + Reformulação STR 1.8.4 Zero-DLL + Fog Editável)
- **Bug #1 — `Royal outfit` sem marca preta nas costas:**
  - `WWTorso_0.nif` e `WWTorso_1.nif`: malha de pele embutida `BodyFemaleBigCompleteBody` removida dos filhos do `NiNode` raiz e marcada oculta; as 5 malhas de roupa restantes movidas para partição **`52`**.
  - `AcalyphaItems.esp`: `KNMP_BodiceAA` (`0x03001033`) e os 3 `Royal outfit` (`0x03001101`, `0x03001109`, `0x0300110A`) movidos de Slot `32/38` para Slot **`52`**, liberando o Slot `32` para exibir a pele real da personagem (lisa pré-ritual, cicatrizes pálidas pós-ritual humano, marca preta na Forma de Bruxa).
- **Bug #2 — Tom de pele unificado cabeça / pescoço / corpo / mãos / pés:**
  - `ApplyNativeSkinTone()` agora aplica `NiOverride` `Key=7` (`ShaderTintColor`) com o mesmo RGB exato da cabeça no corpo, mãos e pés (inclusive em 1ª pessoa), mantendo zero chamadas a `PO3_SKSEFunctions.SetSkinColor()`.
- **Bug #3 — Chifres exclusivos da transformação `Aspect of the Witch`:**
  - Removidos `KNMP_WearHornsAA` (`0x03001023`) e Slot `51` de todos os 4 outfits (`Shearling`, `Shearling hoodless`, `Witch's outfit`, `Witch's outfit unshod`).
  - Criado `AcaQ_WitchHorns_ARMO` (`0x06000890`, Non-Playable, Slot `51`) equipado automaticamente apenas na Forma de Bruxa (e sincronizado nativamente no STR).
- **Bug #4 — Zero frames pelada ao alternar Bruxa ↔ Humano/Vampiro:**
  - `ApplyWitchForm()` salva a roupa normal atual antes de transformar; `ApplyNormalForm()` equipa o `Royal outfit` (se vampiro) ou restaura a roupa anterior (se humano não-vampiro) **antes** de desequipar as roupas de bruxa, tudo escondido atrás da nova névoa sombria.
- **Bug #5 — Fim do vazamento da textura facial de bruxa na forma humana/vampira:**
  - Adicionado `EnsureCleanHumanHeadTexture()` garantindo `AcaPl_HumanHeadTex` (`0x030008B7`) sempre que `AcaPl_HeadHuman_HP` estiver ativo fora da Forma de Bruxa.
- **Efeito de Fog Sombrio Editável (substitui o choque elétrico):**
  - Novos registros `EFSH 0x06000880` (`AcaQ_TransformFogFXS`), `EXPL 0x06000881` (`AcaQ_TransformFogBurst`, `force=0`, `damage=0`) e `GLOB 0x06000882` (`AcaQ_TransformFogDuration = 1.9`).
  - Configurável via `witchy/docs/TransformFog/fog_config.json` + `apply_fog_config.py` (ou duração ao vivo no console: `set AcaQ_TransformFogDuration to X`).
- **Reformulação total do Multiplayer (Skyrim Together Reborn `1.8.4` — Zero `AcalyphaPeer168.dll`):**
  - Criados `ARMO`s Non-Playable sincronizados nativamente pelo STR (`0x06000891`–`0x0600089A`: torso Plain/Human/Witch, mãos Human/Witch, pés e 3 beacons invisíveis Slot `61`).
  - `AcalyphaPeerAppearance.psc`/`.pex` reescrito 100% em Papyrus + `NiOverride` (`skee64.dll`) + `NetImmerse` (zero `QueueNiNodeUpdate()`, zero dependência de `AcalyphaPeer168.dll`, fim do erro `000011C7` do Smart App Control no outro PC): sincroniza pele, rosto, olhos, brilho e cabelo preto `#000000` em qualquer jogador remoto!
- **FOMOD (`v0.8.0`):** removida opção obsoleta `AcalyphaPeer168.dll`; `Docs/TransformFog` incluído; `AcaGemMeals.dll` mantido como opcional.

## v0.2.1
- **Sliders CBBE / BodySlide completos para todos os 14 outfits da pasta `items/`:**
  - Adicionados `CalienteTools/BodySlide/SliderSets/Acalypha - Items (CBBE BodySlide).osp`, `ShapeData/AcalyphaItems/*.nif` e `*.osd` (31 sliders do CBBE incluindo todos os sliders do preset `Acalypha - Original Proportions (CBBE)` + `NeckSeam`, `WristSize` e `AnkleSize`), `SliderGroups/Acalypha Items.xml` e cópia do preset em `SliderPresets/`.
  - Adicionado `<Group name="Acalypha Items"/>` ao preset `Acalypha - Original Proportions (CBBE)` no Mod 1.

## v0.2.0-beta
- Substituído `mod2_outfits_spells/` por `items/` (`AcalyphaItems.esp`) como Mod 2 oficial.

## v0.1.13-beta
- Marco estável do Mod 1: restaurado `stype=4` no `femalehead.nif` (zero crash RaceMenu + cor rosto/corpo casada), `NOP` em `QueueNiNodeUpdate()` (zero Dark Face no multiplayer), `AcalyphaPeer168.dll` corrigida (`-3`), corpo CBBE Body Physics + bake 3D completo + unhas de bruxa corrigidas.
