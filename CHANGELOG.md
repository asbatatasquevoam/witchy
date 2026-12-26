# Changelog

## v0.7.1-husband (Hunger Standalone + Fix Pescoço Invisível + DLLs Opcionais no FOMOD)
- **`hunger/` removido do pacote AIO:** o mod **Hunger** volta a ser distribuído separadamente como mod standalone. Os stubs no-op de fome legada e a remoção das 4 abilities antigas + poder *Devour Soul Gem* permanecem no `AcaQ_QuestScript` para compatibilidade com saves antigos.
- **Fix do pescoço invisível após alternar Forma de Bruxa ↔ Normal várias vezes:**
  - `AcaQ_QuestScript.psc`/`.pex` (`56,057 B`, EOF exato, `object.size` corrigido, zero `SetSkinColor`): `SetSingleHeadPartByType()` e `ScrubDuplicateFaceAndEyeSlots()` agora ignoram `!curHp.IsExtraPart()` (preservando `AcaPl_Hair3Scalp_HP`/`AcaPl_Hair3HL_HP` que reportam `type=0, extra=TRUE` e evitando remoção de `AcaPl_Mouth_HP`); adicionado `ApplyWeightSafe()` chamando `Actor.UpdateWeight(neckDelta)` em `ApplyWitchForm()` e `RestoreMortalHeadAndMorphs()`; adicionado `HasSingleExpectedHeadPart()` pós-`Utility.Wait(0.35)` evitando deixar `ChangeHeadPart()` cru após `QueueNiNodeUpdate()`.
  - `femalehead.nif` e `femalehead_human.nif`: partição 0 de `BSDismemberSkinInstance` alterada de `230` (`SBP_230_NECK`) para `130` (`SBP_130_HEAD`).
- **DLLs SKSE opcionais no FOMOD (`000011C7` — Windows 11 Smart App Control):**
  - `fomod/ModuleConfig.xml` agora oferece um segundo grupo (`SelectAny`) para **`AcaGemMeals.dll`** (`Recommended`) e **`AcalyphaPeer168.dll`** (`Optional` — necessária apenas no PC **Co-op Viewer**), evitando bloquear o jogo em PCs onde o Controle Inteligente de Aplicativos bloqueia DLLs sem assinatura (`4551`).
  - Documentado erro `000011C7` e passos legítimos em `docs/README.md`, `README.md` e `fomod/info.xml`.

## v0.7.0-husband (Mod Único All-in-One + Hunger 1.1.2 + AcaGemMeals + Todos os Fixes v0.6.x)
- **Reestruturação completa em mod único (`Witchy`):** pastas reorganizadas exatamente conforme o pacote unificado (`docs/`, `fomod/`, `human_appearance/`, `hunger/`, `items/`, `multiplayer/`, `questline/`, `spells/`, `witch_appearance/`), com um único instalador FOMOD (`fomod/ModuleConfig.xml` corrigido para caminhos com `_` e incluindo `hunger/`).
- **Novo sistema `Hunger 1.1.2` (`hunger/Hunger.esp` ESL):**
  - Substitui 100% a mecânica de fome anterior do Mod 4 (funções antigas viram *no-op stubs* compatíveis com saves e as 4 abilities + poder *Devour Soul Gem* antigos são removidos ao carregar).
  - Barra HUD cinza acima da Stamina (`Fullness.swf`), drenagem em 24h acordado (`1.75x` sprint, `2.25x` combate, `3x` ambos, dormir não consome fome), comida `+30`/`+15` só para não-vampiros, sangue via `Necks Bitten` (Sacrosanct) restaura 100%, tecla `F8` para testar fome (`Shift+F8` preservado para co-op).
- **`AcaGemMeals` (`[E] Eat` em gemas de alma cheias):** integrado ao inventário SkyUI via `AcaGemMeals.dll` + `AcaQ_PlayerAliasScript` após o Ato I, restaurando Magicka e disparando `AcaGemEaten` para o `Hunger 1.1.2`.
- **Atualizações AIO preservadas:** magias renomeadas (**Ominousness**, **Ragnarök**, **Umbral**) em `spells/`, `questline/` e `BOOK 0x06000821..23`; *Royal outfit* liberado para vampiros e Forma de Bruxa; *Witch's outfit* (+ *unshod*) guardado no guarda-roupa privado (`REFR 0x06000900`) fora da Forma de Bruxa com 2 CTDAs nas receitas `0x04001302`/`0x0400130E`.
- **Todos os fixes `v0.6.0`–`v0.6.7` aplicados no pacote unificado (`questline/`):**
  - Werewolf (`0x000CDD87`) e Vampire Lord (`0x020023F4`) visíveis nos 3 `AcalyphaAppearance.esp`.
  - 8 raças `*RaceVampire` humanoides com `Overlay Head Part List` (`0x04000000`) desativado, `FULL`/`DESC` UTF-8 limpos, `TINL`/`HCLF`/`HEAD`/`MPAV`/`DFTF` mortais e keyword `Vampire` (`0x000A82BB`).
  - `VampireMorph` neutralizado em `questline/meshes/actors/character/character assets/femaleheadchargen.tri` e `maleheadcustomizations.tri`.
  - 10 `HDPT`s únicos de olhos vampiros (`0x06000861` `DATA=0x05`, `0x06000862` `DATA=0x03`, `FULL="Vampire Red Eyes"`, `EyesFemale/Male.nif` + Eye 128 `Quirk\Eyes\32_Red.dds`).
  - `AcaQ_PlayerAliasScript` com `RegisterForUpdate(1.5)` → `PollPlayerState(p)` + `AcqSyncOutfits(p)` (sem `OnRaceSwitchComplete` falso em `ReferenceAlias`).
  - `AcaQ_QuestScript` com zero chamadas a `PO3_SKSEFunctions.SetSkinColor()` (zero CTD no `showracemenu`), `!hp.IsExtraPart()`, presets exatos `[0, -1, 0, 0]`, troca cirúrgica e auto-correção do Eye 128, restauração limpa ao curar vampirismo e `DumpHeadDebug()`.

## v0.6.4-husband (Fix Definitivo de Cabeça Dupla — Deduplicação Estrita de `HeadParts[]` por Tipo)
- **Causa comprovada no close-up:** o corte diagonal simétrico nas bochechas, fenda vertical no rosto, queixo duplicado e pálpebra cobrindo os olhos vermelhos eram **duas malhas `Type_Face (1)` renderizadas ao mesmo tempo** (`FemaleHeadNordVampire` + `AcaPl_HeadHuman_HP`).
  - `RestoreMortalHeadAndMorphs()` gravava `akBase.SetNthHeadPart(OrigHeadParts[hi], hi)` pelo índice bruto `hi` após `SetRace(NordRaceVampire)` reorganizar o array `HeadParts[]` (de 5/6 slots em `NordRace` para 3 slots em `NordRaceVampire`), criando entradas duplicadas de `Type_Face (1)`.
- **Correção (`AcaQ_QuestScript`):**
  - Removido completamente o loop cego por índice `SetNthHeadPart(OrigHeadParts[hi], hi)`.
  - Adicionado **`SetSingleHeadPartByType(akPlayer, akBase, aiType, akPart)`**: garante estritamente **1 único slot por tipo**, substituindo duplicatas pelo slot vazio `WitchNoScar` (`0x000EC1B2`).
  - Adicionado **`ScrubDuplicateFaceAndEyeSlots(akPlayer, akBase, akKeepFace, akKeepEyes)`**: varredura final antes do `QueueNiNodeUpdate()` garantindo no máximo 1 rosto e 1 olho, e limpando qualquer `HDPT` vampiro do Dawnguard sobrando em `HeadParts[]`.
  - Aplicado em `RestoreMortalHeadAndMorphs`, `ApplyVampireNormalAppearance`, `ApplyWitchForm` e `ApplyNormalForm` (com fallbacks `OrigMouth -> WitchMouth` e `OrigBrows -> WitchBrows` para saves carregados já como vampiro).

## v0.6.3-husband (Fix Distorção de Pálpebras/Queixo/Bochecha no `NordRaceVampire` + Sobreposição de Boca)
- **Causa (bit a bit em `Skyrim.esm` vs `Dawnguard.esm`):**
  - Em `NordRace (0x00013746)`, os `MPAV[0/2/3]` femininos têm **bit 0 = `0`** (`0x3E`, `0x3E`, `0x7E`), então `FacePreset = 0` nos presets `Witch.jslot` / `Witch - Human.jslot` (`[0, -1, 0, 0]`) significa **desligado**.
  - Em `NordRaceVampire (0x00088794)`, os `MPAV[0/1/2/3]` femininos têm **bit 0 = `1`** (`0xFF`), fazendo `SetFacePreset(0, 0/2/3)` ativar o morph `0` do `FemaleHeadCharGen.tri` nas **pálpebras (olhos caídos), queixo/boca e bochechas**.
- **Correção (`AcaQ_QuestScript`):**
  - `ApplyWitchForm()` agora define `SetFacePreset(-1, 0..3)` (desliga todos os presets `CharGen.tri` em `NordRace` e `NordRaceVampire`).
  - `RestoreMortalHeadAndMorphs()` detecta cabeças esculpidas da Acalypha (`0x03000810` / `0x030008B0`) forçando `morphs = 0.0` e `presets = -1`, e em qualquer outro rosto vampiro converte `OrigPresets[pr] == 0` → `-1` para impedir ativação acidental do morph `0`.
  - `ApplyVampireNormalAppearance()` e `ApplyNormalForm()` agora executam `ReplaceBeastAndDefaultMouths(akPlayer, OrigMouth)` e reaplicam `OrigHeadTex` **antes e depois** de `QueueNiNodeUpdate()`.

## v0.6.2-husband (Fix Olhos Amarelos de Vampiro + Polling Real de Troca de Raça + Overlay HeadParts)
- **Olhos amarelos brilhantes ao virar vampiro:**
  - **Causa:** os 6 `HDPT`s de olho vampiro do `Dawnguard.esm` (`0x02006F90`, `0x02006F88`, `0x0200D6D3`–`0x0200D6D6`) usam `EyesFemaleVampire.nif` / `EyesMaleVampire.nif`, que embutem shader emissivo amarelo na própria malha NIF.
  - **Correção (`witch_quest/build.py`):** todos os 8 `HDPT`s de olho vampiro (`Skyrim.esm` + `Dawnguard.esm`) agora sobrescrevem **`MODL` + `MODT`** para `EyesFemale.nif` / `EyesMale.nif` **e `TNAM`** para `0x06000860` (`Quirk\Eyes\32_Red.dds`, Eye 128).
- **Rosto voltando para Nord vanilla ao virar vampiro:**
  - **Causa:** `ReferenceAlias` no Skyrim SE **não** recebe `Event OnRaceSwitchComplete()` (existe apenas em `Actor`/`ActiveMagicEffect`), então `HandleRaceSwitchComplete()` e `ApplyVampireNormalAppearance()` nunca disparavam quando o Sacrosanct chamava `SetRace(NordRaceVampire)`.
  - **Correção:** removido `OnRaceSwitchComplete` falso de `ReferenceAlias.psc` e `AcaQ_PlayerAliasScript.psc`; substituído por `RegisterForUpdate(1.5)` chamando `MainQuest.PollPlayerState(p)` (detecta troca de raça em ≤ 1,5s, auto-sincroniza mudanças de preset mortal no RaceMenu e mantém verificação de sangue/Survival Mode).
  - Adicionado `ReplaceOverlayHeadParts()` para substituir `Mouth`/`Face`/`Eyes` em `GetNumOverlayHeadParts()` em `ApplyWitchForm`, `ApplyVampireNormalAppearance` e `ApplyNormalForm`, e dupla passada de `Game.UpdateTintMaskColors()`.

## v0.6.1-husband (Fix Definitivo RaceMenu CTD + Rosto/Cabelo de Vampiro e Vampiro+Bruxa + Corpo Humano Limpo Padrão)
- **Bug 1 — Braços/mãos pretas e cicatriz nas costas no preset humano:**
  - **Causa:** o FOMOD do Mod 1 tinha `01_PlayerBody` (corpo de bruxa com braços pretos e cicatriz) como opção padrão `Recommended`, e o Mod 4 não alternava para `AcaPl_HumanSkin_ARMO` (`0x030008B6`) ao usar `AcaPl_HeadHuman_HP` (`0x030008B0`).
  - **Correção:** `03_HumanBody` agora é a **1ª opção `Recommended`** no FOMOD do Mod 1 (e sincronizado imediatamente no MO2 ativo); adicionado `EnsureHumanSkinIfHumanPreset()` no Mod 4 para trocar `WitchSkin` → `AcaPl_HumanSkin_ARMO` automaticamente em Forma Normal quando `AcaPl_HeadHuman_HP` estiver equipado.
- **Bug 2 — Rosto deformado (lábio leporino, bochechas afundadas, nariz de morcego) e perda de cabelo em Vampiro / Vampiro+Bruxa:**
  - **Causa:** `TXST 0x02006F9C` (`SkinHeadFemaleVampire`) e `0x02006F83` (`SkinHeadMaleDarkElfVampire`) do `Dawnguard.esm` aplicam texturas/normal maps deformados nos 16 `HDPT`s `*Head*Vampire`, e o script só chamava `ChangeHeadPart()` sem `ReplaceHeadPart()` nesses `HDPT`s (além de não reaplicar cabelo após `QueueNiNodeUpdate()`).
  - **Correção:** overrides em `AcalyphaWitchQuest.esp` limpando `TXST 0x02006F9C` / `0x02006F83` (para `FemaleHead.dds`/`_msn.dds` e `MaleHead.dds`/`_msn.dds`) e apontando os 4 `HDPT`s de olho vampiro vanilla/Dawnguard (`0x02006F90`, `0x02006F88`, `0x0007291E`, `0x000E7AEB`) diretamente para **Eye 128 (`0x06000860`)**. Adicionado `ReplaceAllVampireAndVanillaHeads()` (16 rostos vampiros + Nord M/F) e `IsDawnguardVampireHead()` com dupla passada de rosto/cabelo/boca/olhos antes e depois de `QueueNiNodeUpdate()`.
- **Bug 3 — CTD ao abrir `RaceSexMenu` (`showracemenu`) durante a quest da Witch:**
  - **Causa (`crash-2026-12-24-13-17-40.log`):** `PO3_SKSEFunctions.SetSkinColor()` substitui o material facial por `BSLightingShaderMaterialFacegenTint` (`kFaceGenRGBTint`), onde `RaceSexMenu::ProcessMessage(kShow)` lê os floats RGB como `NiSourceTexture*` **antes** do `OnMenuOpen` do Papyrus rodar.
  - **Correção definitiva:** **removidas 100% das chamadas a `PO3_SKSEFunctions.SetSkinColor()`** em `AcaQ_QuestScript`. Agora usa tinting nativo seguro (`ApplyNativeSkinTone` via `Game.SetTintMaskColor(argb, 6, 0)` + `PO3_SKSEFunctions.ResetActor3D(akPlayer, "PO3_SKINTINT")` em todo load/troca de forma para expurgar `PO3_SKINTINT` de saves antigos, e `Game.UpdateTintMaskColors()` apenas após o rebuild).

## v0.6.0-husband (Lobisomem/Vampire Lord Visíveis + Coexistência Vampirismo/Sacrosanct + Fome & Devour Soul Gem)
- **Mod 1 (`appearance/`): Correção de Lobisomem e Vampire Lord invisíveis (`AcalyphaAppearance.esp` nas 3 variantes `01_PlayerBody`, `02_CoopMode`, `03_HumanBody`):**
  - Adicionados os `ARMA`s `NakedTorsoWerewolfBeast` (`0x000CDD87`, `Skyrim.esm`) e `DLC1NakedVampireLord` (`0x020023F4`, `Dawnguard.esm`) em `AcaPl_NakedSkin_ARMO` (`0x03000823`) e `AcaPl_HumanSkin_ARMO` (`0x030008B6`), pois o `NPC_ 0x07 WNAM` sobrescreve o `RACE.WNAM` durante transformações.
  - Atualizados `SNAM` e FOMOD (`info.xml` e `ModuleConfig.xml`) para **`0.6.0-husband`**.
- **Mod 4 (`witch_quest/`): Coexistência Vampirismo/Sacrosanct + Aparência Pálida + Eye 128 (`Quirk_Eyes_Red`):**
  - Adicionados `CLFM 0x06000809` (`AcaQ_VampirePaleColor`), `TXST 0x06000860` (`Quirk\Eyes\32_Red.dds` sem hard-master no `Quirk Eyes.esp`), `HDPT 0x06000861`/`0x06000862` (não jogáveis no RaceMenu, `RNAM=0x000A803F`).
  - **`AcaQ_QuestScript` & `AcaQ_PlayerAliasScript`:**
    - `OnRaceSwitchComplete()`: protege raças bestiais/não-NPC (limpeza temporária de `WNAM` se for raça bestial de terceiros como Lich).
    - Em **Forma Normal + Vampiro/Sacrosanct:** preserva rosto, corpo, cabelo, morphs, presets e peso do personagem; aplica **pele mais pálida** (blend 35% para alabastro `RGB 235, 238, 244`) e **Olho 128 (`Quirk_Eyes_Red`)**, substituindo os 8 olhos vampiros vanilla de `Skyrim.esm`/`Dawnguard.esm`.
    - Em **Forma de Bruxa + Vampiro/Sacrosanct:** mantém `NordRaceVampire` para todas as mecânicas do Sacrosanct continuarem funcionando normalmente, mas **aplica 100% da aparência de Bruxa** (`#94BAD1`, olhos rúnicos azuis, rosto/cabelo Witch), ignorando o visual vampírico.
    - Ao ser curado do vampirismo: restaura olhos originais e limpa `PO3_SKINTINT`.
    - Ao fechar `RaceSexMenu` (`OnMenuClose`): atualiza snapshot mortal em Forma Normal e reaplica visual correto (Bruxa ou Vampiro).
- **Mod 4 (`witch_quest/`): Sistema de Fome + `Devour Soul Gem` + Sangue Sacrosanct + Bloqueio de Comida para Vampiros + Ponte CC Survival Mode:**
  - Adicionados `GLOB 0x0600080A` (`AcaQ_HungerValue` `0–100`), `MGEF 0x06000812` + `SPEL 0x06000813` (`Devour Soul Gem`, Lesser Power), `MESG 0x06000870` (menu `Petty → Grand/Black`) e 4 Abilities visíveis em *Active Effects* (`Satiated`, `Hungry`, `Famished`, `Starving` — `MGEF 0x06000814..0x06000817`, `SPEL 0x06000818..0x0600081B`).
  - **Soul Gems (apenas cheias):** `Devour Soul Gem` (novo script `AcaQ_DevourSoulGemScript.psc`) consome gemas pré-preenchidas ou preenchidas pelo jogador (via `DropObject` + `PO3_SKSEFunctions.GetStoredSoulSize`), escala de `-15` (Petty) a `-100` (Black), restaura Magicka e toca VFX/som `SoulTrap`.
  - **Sacrosanct / Sangue:** detecta alimentação de sangue via `Game.QueryStat("Necks Bitten")` (inclui poções de sangue do Sacrosanct/Dawnguard), reduzindo `-60` de fome.
  - **Comida mortal:** vampiros (e vampiro-bruxas) ainda podem comer, mas **não sacia a fome** (mostra notificação e desfaz redução de fome no CC Survival Mode caso ativo).
  - **Ponte automática CC Survival Mode:** se `ccQDRSSE001-SurvivalMode.esl` estiver ativo, sincroniza reduções de sangue e Soul Gems em `Survival_HungerNeedValue` (sem dependência obrigatória de master).
  - FOMOD (`info.xml` / `ModuleConfig.xml`) e `SNAM` atualizados para **`0.6.0-husband`**.
- **Mod 4 (`witch_quest/`): Travas de skin/HeadParts destravadas (debugging):**
  - `M1_HIDE_HDPTS = ()`: removidos os overrides de `HDPT` do Mod 1 (`0x03000812` e `0x03000813`) em `AcalyphaWitchQuest.esp` — todos os olhos/peças da Acalypha ficam 100% liberados no RaceMenu.
  - Removido o override `NPC_ 0x00000007 (Player)` em `AcalyphaWitchQuest.esp`, deixando o Mod 4 respeitar exatamente a skin selecionada no Mod 1 (`01_PlayerBody`, `02_CoopMode` ou `03_HumanBody`).
  - `AcaQ_QuestScript`: removida a troca forçada de `WitchSkin` → `AcaPl_HumanSkin_ARMO` em `EnforceNormalFormLoadCheck`, `ApplyVampireNormalAppearance`, `ApplyNormalForm`, `SaveOriginalAppearance` e `HandleRaceSwitchComplete`.

## v0.5.9-husband (Mod 4: Presets Humanos Liberados Sem Quest)
- **`witch_quest/build.py`:**
  - `M1_HIDE_HDPTS` agora oculta **apenas os 2 olhos brilhantes sobrenaturais da bruxa** (`0x03000812` e `0x03000813`) antes da quest, liberando `AcaPl_Head_HP`, `AcaPl_HeadHuman_HP`, `AcaPl_EyesHuman_HP`, `AcaPl_Mouth_HP`, `AcaPl_Brows_HP` e `Hair 1/2/3` para os presets **`Witch - Human`** e **`Witch Human Fixed`** funcionarem imediatamente no RaceMenu sem precisar fazer a quest.
  - `NPC_ 0x00000007 (Player)` passa a iniciar com **`WNAM = AcaPl_HumanSkin_ARMO` (`0x030008B6`)** (corpo 4K humano limpo sem braços pretos, marca nas costas ou garras, preservando corpos masculinos e raças bestiais).
  - Forma de Bruxa, olhos brilhantes, outfits do Mod 2 e magias/cajado do Mod 3 continuam travados pela quest.
- **`AcaQ_QuestScript`:** em `EnforceNormalFormLoadCheck()`, ao sair de `WitchSkin` em Forma Normal, restaura `AcaPl_HumanSkin_ARMO` (`0x030008B6`) com fallback para `None`.
- FOMOD do Mod 4 (`info.xml` e `ModuleConfig.xml`) e `SNAM` atualizados para **`0.5.9-husband`**.

## v0.5.8-husband (Unificação dos 4 Mods + Preset `Witch` Padrão + Fix FOMOD)
- **Preset humano standalone no Mod 1 (`Witch - Human.jslot`, baseado no `Witch Human Fixed`) + variante `03_HumanBody`:**
  - `femalehead_human.dds` (4K DXT1, 13 mips): removidas a mancha escura do olho esquerdo e todas as veias/rachaduras escuras ao redor dos olhos, têmporas e bochechas, preservando poros, sardas leves, cílios, lábios e a pinta natural. Conectada a `femalehead_human.nif`, `TXST 0x030008B7` (`AcaPl_HumanHeadTex`), `HDPT 0x030008B0` (`AcaPl_HeadHuman_HP`) e `Witch - Human.jslot`.
  - `Witch - Human.jslot` atualizado com a configuração exata do `Witch Human Fixed` (`AcaPl_HeadHuman_HP`, `AcaPl_EyesHuman_HP`, `AcaPl_Hair3_HP`, `SkinTone 0xFFD3CDBD`, `Lips 0x60A95452`, demais tint masks limpos).
  - Geradas texturas DXT1 4K/2K limpas (`femalebody_human_1.dds` sem braços pretos e sem marca preta nas costas; `femalehands_human_1.dds` no tom exato dos pulsos) e malhas sem garras (`femalebody_human_0/1.nif` e `femalehands_human_0/1.nif` sem `Block 7`).
  - Adicionados `TXST 0x030008B2`–`0x030008B3`, `ARMA 0x030008B4`–`0x030008B5` e `ARMO 0x030008B6` (`AcaPl_HumanSkin_ARMO`) nos ESPs do Mod 1 + nova opção `03_HumanBody` no FOMOD (**Humano — Corpo 4K sem braços pretos nem unhas longas**).
- **Preset `Witch` e malhas faciais portados da branch `princess` (`088e727`):**
  - Removidos os 6 presets antigos (`Acalypha 1..6*.jslot`) e adicionado o preset único **`Witch.jslot`** (`Hair 3`, cabelo preto `#000000`, olhos rúnicos azuis, pele porcelana `#94BAD1`, peso `0.0`).
  - Atualizadas as 5 malhas faciais SSE no Mod 1 (`femalehead.nif`, `femalemouth.nif`, `femalebrows.nif`, `marieye_blue.nif`, `marieye_white.nif`).
- **Mod 4 (`AcalyphaWitchQuest.esp`) agora aplica o visual `Witch` por padrão:**
  - `WitchHair` alterado para **`AcaPl_Hair3_HP` (`0x0300081B`)**.
  - Adicionado `CLFM 0x06000808` (`AcaQ_WitchHairColor`, **`RGB 0, 0, 0`**) vinculado a `WitchHairColor` (fallback `HairColor12BlackTrue` `0x000F7565`).
  - `EnsureForms()` em `AcaQ_QuestScript` sempre aplica o Cabelo 3 + cor preta `#000000`, inclusive em saves antigos.
- **Unificação de versão (`v0.5.8-husband`) e correção de FOMOD em todos os 4 mods:**
  - Todos os 4 mods (`AcalyphaAppearance.esp` Player/Co-op, `AcalyphaItems.esp`, `AcalyphaSpells.esp`, `AcalyphaWitchQuest.esp`) e seus `fomod/info.xml` / `SNAM` foram unificados para **`0.5.8-husband`**.
  - Adicionados **`fomod/ModuleConfig.xml`** (`ModConfig5.0.xsd`) nos Mods 2, 3 e 4 (e atualizado no Mod 1) para o MO2 exibir o nome completo e a descrição de cada mod no instalador, em vez de truncar tudo para `Acalypha`.
- **Correção de CTD no `showracemenu` — Limpeza de `PO3_SKINTINT` (incluído na `v0.5.8-husband`):**
- **Causa do crash (`crash-2026-12-23-23-08-39.log`):** `ApplyNormalForm()` ainda chamava `PO3_SKSEFunctions.SetSkinColor(akPlayer, SavedOrigSkinColor)` ao voltar para a Forma Normal, deixando `ExtraData "PO3_SKINTINT"` (`kFaceGenRGBTint`) ativo no rosto vanilla e causando `EXCEPTION_ACCESS_VIOLATION` ao abrir `RaceSexMenu` (`showracemenu`).
- **Correção:**
  - `witch_quest/compiler_stubs/PO3_SKSEFunctions.psc`: adicionado `ResetActor3D(Actor akActor, string asFolderName)`.
  - `AcaQ_QuestScript`: `ApplyNormalForm()` remove `SetSkinColor(akPlayer, SavedOrigSkinColor)` e executa `PO3_SKSEFunctions.ResetActor3D(akPlayer, "PO3_SKINTINT")` antes do `SetRace`, antes do `QueueNiNodeUpdate()` e após `0.35s`. `EnforceNormalFormLoadCheck()` também limpa `PO3_SKINTINT` ao carregar saves em Forma Normal.
  - `AcaQ_PlayerAliasScript`: registra `RaceSexMenu` em `OnInit()` / `OnPlayerLoadGame()` e limpa `PO3_SKINTINT` no `OnMenuOpen("RaceSexMenu")`.

## v0.5.7-husband (Lookup Dinâmico `GetFormFromFile` + Remoção de Bocas Bestiais via `ReplaceHeadPart`)
- **Compatibilidade total com saves antigos (`StartGameEnabled`):** adicionado `EnsureForms()` em `AcaQ_QuestScript` com fallback `Game.GetFormFromFile(...)` para todas as 13 propriedades (`WitchRace`, `WitchSkin`, `HeadPart`s, `WitchHeadTex`, `WitchHairColor`, `WitchNoBeard`, `WitchNoScar`, `WitchSkinColor`, `SavedOrigSkinColor`).
- **Focinho/boca roxa de Argonian/Khajiit/Orc:** `ChangeHeadPart()` ignora `Type_Misc = 0`; adicionado `ReplaceBeastAndDefaultMouths()` com `Actor.ReplaceHeadPart()` nas 8 bocas vanilla e em `GetNthOverlayHeadPart()`, executado antes e depois de `QueueNiNodeUpdate()`.
- **Cor porcelana exata `#94BAD1`:** `PO3_SKSEFunctions.SetSkinColor(akPlayer, WitchSkinColor)` aplicado antes e depois de `QueueNiNodeUpdate()` (sem chamar `Game.UpdateTintMaskColors()`).

## v0.5.6-husband (Limpeza Total de HeadParts de Raças Bestiais + Ordem Correta de `SetSkinColor`)
- **Chifres/focinho de Argonian/Khajiit atravessando o rosto:**
  - Adicionada propriedade `WitchNoBeard` (`HumanBeard00NoBeard`, `0x000F5009`, `PNAM=4` vazio) ao `QUST VMAD` (`31` props).
  - `AcaQ_QuestScript` agora itera **todos** os slots de `kBase.GetNthHeadPart(hi)` e substitui cada tipo via `SetNthHeadPart` (além de `ChangeHeadPart`), eliminando slots extras de chifre/focinho/crista. Na forma normal, restaura o array completo `OrigHeadParts[]`.
- **Cor verde/amarela voltando após o ritual:**
  - Atualiza `Game.SetNthTintMaskColor(0, -7030063)` (`0xFF94BAD1` apenas em RAM — **sem** chamar `Game.UpdateTintMaskColors()`, mantendo 0 risco de CTD em `kFaceGenRGBTint`), executa `QueueNiNodeUpdate()`, aguarda `0.35s` e **só então** chama `PO3_SKSEFunctions.SetSkinColor(akPlayer, WitchSkinColor)` (sem `QueueNiNodeUpdate()` depois). Mesmo fluxo seguro na restauração da forma mortal.

## v0.5.5-husband (Correção de CTD em `SKSETaskUpdateTintMasks` ao Ativar o Ritual)
- **Causa do crash (`crash-2026-12-23-22-00-33.log`):** o `femalehead.nif` do Mod 1 usa `BSLightingShaderMaterialFacegenTint` (`stype=4`, `kFaceGenRGBTint`), onde o *offset* de ponteiro de textura guarda o `float3` da cor RGB (`0x3F149495 = 148/255`, `0x3F3ABABB = 186/255` — confirmando que o `PO3_SKSEFunctions.SetSkinColor` já funcionou). Chamar `Game.UpdateTintMaskColors()` fazia o `SKSETaskUpdateTintMasks` interpretar esses floats como `NiSourceTexture*`, causando `EXCEPTION_ACCESS_VIOLATION`.
- **Correção:** removidas todas as chamadas de `TintMask` (`ApplyWitchTintMasks`, `Game.GetNumTintMasks`, `Game.GetNthTintMaskColor`, `Game.SetNthTintMaskColor`, `Game.UpdateTintMaskColors`) de `AcaQ_QuestScript.psc`, mantendo 100% da cor porcelana (`#94BAD1` via `PO3_SKSEFunctions.SetSkinColor`), `SetFaceTextureSet`, `18` morphs zerados, `4` presets, `MarksFemaleHumanoid00NoGash`, `HairColor04HoneyBlond` e `QueueNiNodeUpdate()`.

## v0.5.4-husband (Cor de Pele Porcelana Exata, Reset de Morphs e TintMasks da Acalypha)
- **Corrigida pele amarela/esverdeada e rosto deformado ao transformar de qualquer raça/sexo (ex.: High Elf/Orc) para Witch:**
  - Adicionados `CLFM 0x06000806 AcaQ_WitchSkinColor` (**`RGB(148, 186, 209)` / `#94BAD1`**, tom porcelana exato do `KNM_AcalyphaFollower.esp`) e `CLFM 0x06000807 AcaQ_SavedOrigSkinColor` (restaura a cor de pele original na forma normal via `PO3_SKSEFunctions.SetSkinColor`).
  - **`AcaQ_QuestScript.psc`:** zera todos os `18` `FaceMorph`s (`0.0`), define `FacePreset = [0, -1, 0, 0]`, aplica `SetFaceTextureSet(AcaPl_HeadTex)`, `AcaPl_Head_HP (0x03000810)`, `MarksFemaleHumanoid00NoGash (0x000EC1B2)`, `HairColor04HoneyBlond (0x000A042E)` e os `TintMasks` exatos do `Acalypha 4.jslot` (limpando *warpaints*, sujeira e tint de pele élfico/orc).
  - Executada segunda passada de `SetSkinColor` + `ApplyWitchTintMasks` + `QueueNiNodeUpdate()` após `0.2s` para evitar reversão pelo motor após `SetRace`/`player.sexchange`.
  - Na volta para **Forma Normal**, restaura integralmente raça, sexo, peso, pele, `TextureSet`, `18` morphs, `4` presets, `HeadPart`s, cor do cabelo, cor de pele RGB e `TintMasks` originais.
- Adicionado stub `witch_quest/compiler_stubs/PO3_SKSEFunctions.psc` (usa o `powerofthree's Papyrus Extender` já ativo no MO2).

## v0.5.3-husband (Troca Automática para Nord + Feminino + Weight 0.0 na Forma de Bruxa)
- **`AcaQ_QuestScript.psc` / `.pex` + `AcalyphaWitchQuest.esp`:**
  - Adicionada propriedade `Race Property WitchRace` vinculada a **`NordRace (0x00013746)`**.
  - Ao entrar em **Forma de Bruxa** (no ritual do Ato I **ou** ao usar o poder `Aspect of the Witch`), salva raça, sexo e peso originais (se ainda não salvos em forma mortal) e aplica automaticamente **`SetRace(NordRace)`**, **`player.sexchange`** para Feminino (via **`ConsoleUtilSSE NG`** se o player for masculino) e **`SetWeight(0.0)`** antes de aplicar pele, rosto, olhos rúnicos, sobrancelhas e cabelo.
  - Ao voltar para a **Forma Normal**, restaura automaticamente raça, sexo, peso, pele, `HeadPart`s e cor do cabelo originais.
- Adicionado stub `witch_quest/compiler_stubs/ConsoleUtil.psc` para compilação limpa com `Caprica v0.3.0`.

## v0.5.2-husband (Polimento Final das Posições e Remoção de Sobreposição — Mod 4)
- **Ato I (`AnisesCabin01`):** compensado o deslocamento local (`Y = -62.5`) de `MiddenSummonCircle01`, movendo o círculo para `(1915, -630, 3982)` (`scale = 0.25`) para centralizar a runa no chão do porão.
- **Ato II (`GlenmorilCoven01`):** *Coven Reliquary* movido para fora da tenda Hagraven na clareira plana `(-7515, 7640, -1852)`; círculo compensado em `(-7515, 7654, -1850.5)` (`scale = 0.22`) para ficar perfeitamente centralizado sob o pedestal; luz em `Z = -1775`.
- **Ato III (`DoomstoneTundraMarsh01`):** removido o disco extra sobreposto `MiddenSummonCircle01` (`FID_REFR_ACT3_CIRC`) e movido o *Altar of the Ominous King* (`MS06NecromanticAltarStatic`) para fora do tronco da árvore na clareira aberta `(-56080, 79545, -13888)` com `scale = 0.65`; luz em `Z = -13805`.

## v0.5.1-husband (Ajuste de Altura e Escala dos Altares do Mod 4)
- Corrigida a elevação (`Z` baseado no `NAVM` caminhável real do `Skyrim.esm`) e a escala (`XSCL`) dos 3 locais rituais em `witch_quest/build.py` para evitar atravessar chão, paredes ou bancadas:
  - **Ato I (`AnisesCabin01`):** círculo (`MiddenSummonCircle01`, tamanho nativo `520×645`) reduzido para `scale=0.25` em `(1915, -645, 3982)`; *Torn Covenant Page* em `(1965, -595, 3982.5)`; luz em `Z=4050`.
  - **Ato II (`GlenmorilCoven01`):** *Coven Reliquary* em `(-7535, 7525, -1844)`; círculo em `(-7535, 7525, -1842)` com `scale=0.22`; luz em `Z=-1765`.
  - **Ato III (`DoomstoneTundraMarsh01`):** *Altar of the Ominous King* (`MS06NecromanticAltarStatic`) em `(-56045, 79615, -13885)` com `scale=0.45`; círculo em `(-56045, 79615, -13892)` com `scale=0.28`; luz em `Z=-13810`.

## v0.5.0-husband (Mod 4: *The Incomplete Ritual* — Questline de Transformação em Witch)
- **Novo módulo `witch_quest/` (`AcalyphaWitchQuest.esp` — requer Mods 1, 2 e 3):**
  - **Mods 1, 2 e 3 permanecem 100% independentes e inalterados.** Todas as travas e progressões são aplicadas via *overrides* limpos do Mod 4.
  - **Quest ambiental curta em inglês (0 NPCs customizados, compatível com Co-op):**
    - **Ato I — Porão de Anise's Cabin (`AnisesCabin01`):** *Torn Covenant Page* + *Incomplete Ritual Circle* com luz roxa sombria. Ao interagir com o círculo, aplica **toda a aparência da Witch automaticamente** (corpo, mãos/unhas, rosto esculpido, olhos rúnicos azuis, sobrancelhas e cabelo 1), entrega o poder **`Aspect of the Witch`** (alternar Forma de Bruxa ↔ Forma Normal), o traje **`Witch's outfit`**, **`Stranglehold`** e **`The Incomplete Grimoire`** (libera Tier 1 na Tanning Rack).
    - **Ato II — Glenmoril Coven (`GlenmorilCoven01`):** *Coven Reliquary* junto ao baú chefe. Exige Forma de Bruxa; entrega **`Shearling outfit`**, **`Royal outfit`**, **`Umbral Mass`** e **`Bloodstained Coven Ledger`** (libera Tier 2 na Tanning Rack).
    - **Ato III — Pântano de The Apprentice Stone (`DoomstoneTundraMarsh01`):** *Altar of the Ominous King*. Exige Forma de Bruxa; entrega **`Skull of the Ominous King`**, **`Prismatic Beam`** e **`Chronicle of the Ominous King`** (libera Tier 3 na Tanning Rack e conclui a quest).
  - **Restrição estrita em Forma Normal:**
    - `NPC_ 0x00000007` começa sem `WNAM` da Acalypha; `HDPT`s da Acalypha ficam ocultos no RaceMenu (`DATA &= ~0x01`).
    - `AcaQ_PlayerAliasScript` desequipa automaticamente qualquer outfit do Mod 2, o cajado `Skull of the Ominous King` ou qualquer magia do Mod 3 se o player estiver em Forma Normal.
    - Os 3 `SPEL` do Mod 3 recebem condição `CTDA` (`GetGlobalValue AcaQ_IsWitchForm == 1.0`) em todos os efeitos e os 11 `COBJ` recebem `CTDA` (`GetGlobalValue AcaQ_UnlockTier >= Tier`).
  - **Toolchain reproduzível:** 7 scripts `.psc` compilados com `Caprica v0.3.0 --game skyrim` (+ correção de endianness/inclusão de tamanho no `osize` de PEX v3.2) e ESP construído via `witch_quest/build.py`.

## v0.4.5-husband (Animação de Fade-Out e Dissipação do Orbe de Umbral Mass)
- **`scripts/_knm_aca_magic_um_script.pex` (`OnEffectFinish()`):**
  - Alterado `TheOrb.Disable(False)` → **`TheOrb.Disable(True)`** (latente no Papyrus), fazendo a singularidade 3D desaparecer suavemente com *fade-out* em vez de sumir em 1 frame antes do `SetPosition` / `Delete`.
  - Adicionada auto-property `form Property _knm_aca_magic_explodiss` e chamada `TheOrb.PlaceAtMe(_knm_aca_magic_explodiss, 1, False, False)` logo após `Stop(TheOrb)` para disparar o efeito de colapso sombrio na posição exata do orbe.
- **`AcalyphaSpells.esp` (`EXPL 0x0300F09A` + `MGEF 0x0300F08C` + `EFSH 0x0300F097`):**
  - Criado `EXPL 0x0300F09A` (`KNMPlayable_magic_explodiss`) puramente visual usando `explosion_ilmaasi_negasphere.nif` e áudio sombrio `0x0300C8BF`, com **`force = 0.0`, `damage = 0.0`, `isRadius = 0.0`**, sem `MNAM` e sem decal no chão.
  - Vinculado `_knm_aca_magic_explodiss = 0x0300F09A` no `VMAD` de `MGEF 0x0300F08C`.
  - Aumentado `partBirthRampDown` de `EFSH 0x0300F097` (`0.50s → 1.40s`) para alinhar a dissipação das partículas sugadas com o `fadeOut` de `1.50s`.
- **Metadados:** `AcalyphaSpells.esp` (`SNAM`) e `fomod/info.xml` atualizados para `v0.4.5-husband`.

## v0.4.4-husband (Upgrade Visual do Orbe de Umbral Mass — Singularidade 3D Animada)
- **`miscitem_ilmaasi_umbralorb.nif`:**
  - Ativado bit `Animated` em `BSXFlags` (`0xCA → 0xCB`) e corrigidos os 3 controladores de UV (`flags = 0x0008` sem `ManagerControlled`, corrigido `cvar` duplicado em `Whirls` para puxada radial `V`).
  - Adicionada rotação contínua + pulsação gravitacional (`NiTransformController`) em `ShockRing`, `RingGlow`, `Whirls`, esfera central `Hole` (com UV *caustic* animado) e disco de acreção 3D inclinado em `Rotator` (`28°`).
  - Mantido `bhkRigidBody` fixo sem gravidade (`mass = 0`, `gravityFactor = 0`, `MO_SYS_FIXED`).
- **`AcalyphaSpells.esp` (`MGEF 0x0300F08C` + `EFSH 0x0300F097`):**
  - `EFSH 0x0300F097` configurado com partículas sendo **sugadas para dentro** (`persistBirthCount = 95`, `life = 0.55s`, `speedNormal = -55`, `accelNormal = -90`, escala `42 → 6`).
  - `MGEF 0x0300F08C` agora aplica luz roxa/escura (`0x0300F092`) e efeito de energia escura no NPC puxado (`hit_art = 0x03011838`, `art_ilmaasi_buff.nif`).

## v0.4.3-husband (Opção A — Mod 2 100% Estático UNP, Zero Física, Pele Oculta Mascarada)
- **Removidos 100% da física de roupas (`meshes/KNMPlayable/physics/`) e BodySlide (`CalienteTools/`)** do Mod 2 (`AcalyphaItems.esp`) — não precisa mais rodar BodySlide.
- **Restaurados os 26 NIFs UNP estáticos limpos** (`armor1..3/`) com índices globais de ossos SSE corrigidos e zero `HDT Skinned Mesh Physics Object`.
- **Corpo interno estático UNP (23 ossos, sem física 3BBB):** `Body/femalebody_0/1.nif` restaurado completo (sem triângulos mascarados, mantendo as costas 100% visíveis no `Witch's outfit`) com texturas 4K UNP da Acalypha.
- **Coxa direita corrigida em modo estático:** pesos limpos e folga radial suave reaplicados em `HHChest_0/1.nif` e `LIGHT_T1_TORSO_0/1.nif`.

## v0.4.2-husband (Conversão Completa do Mod 2 para BHUNP 3BBB + BodySlide)
- **Todos os 14 outfits + corpo interno BHUNP 3BBB Ver 4 (`AcalyphaItems.esp`) com suporte completo a BodySlide:**
  - Adicionados `CalienteTools/BodySlide/SliderSets/Acalypha - Gear (BHUNP 3BBB).osp`, `ShapeData/AcalyphaGearBHUNP/*.nif` & `*.osd`, `SliderGroups/Acalypha Gear (BHUNP).xml` e `SliderPresets/Acalypha - BHUNP UNP.xml`.
  - Todos os **183 sliders oficiais do BHUNP 3BBB** projetados nas 14 peças de roupa (+ slider extra **`Acalypha - Anti-Clipping Inflate`** para dar folga extra de até `+1.5` caso qualquer preset customizado clipe).
  - Base NIFs deslocadas para o espaço zerado do BHUNP (reconstruindo o shape UNP original com `BHUNP - UNP` / `UNP High = 100`).
  - Corpo interno `meshes/KNMPlayable/Body/femalebody_0/1.nif` pré-construído em **BHUNP 3BBB** (`UNP Low` / `UNP High`) mantendo as texturas 4K UNP da Acalypha e colisão `BodyCollision.xml` atualizada para `BaseShape`.

## v0.4.1-husband (Correção de Levitação em Stranglehold e Orbe Sombrio em Umbral Mass)
- **`miscitem_ilmaasi_umbralorb.nif` (`UmbralOrb`):** `bhkRigidBody` corrigido para `mass = 0.0`, `gravityFactor = 0.0`, `motionSystem = MO_SYS_FIXED (7)` e `qualityType = MO_QUAL_FIXED (1)`, fazendo o orbe flutuar parado no ar em vez de cair no chão.
- **`Stranglehold` (`MGEF 0x03011835` / `SPEL 0x03011836`):**
  - Substituído `AcalyphaGravityEffect` (que falhava usando `SetPosition` em um `FXEmptyActivator` sem 3D e interrompia a puxada contínua) por `_knm_aca_magic_darkforce_script` (baseado em `MoveTo` + `PushActorAway` contínuo).
  - Propriedades ajustadas para levitação real no SSE: `SV3_Push = -6.5`, `SV3_DangleZ = 256.0`, `SV3_DistanceInFront = 200.0`, `SV3_UpdateRate = 0.1`.
  - Tempo de carga reduzido: `SPEL charge 5.0s → 1.0s` e `MGEF cast_time 2.5s → 0.8s`.
- **`Umbral Mass` (`MGEF 0x0300F08C` / `SPEL 0x0300F099`):**
  - Substituído `AcalyphaGravityEffect` por `_knm_aca_magic_um_script` (`MoveTo` + shader do orbe + `PushActorAway` contínuo).
  - Propriedades ajustadas para ativação imediata mesmo em alvos parados: `SV3_Height = 190.0`, `SV3_MinDist = 0.0`, `SV3_UpdateRatePing = 0.05`, `SV3_UpdateRate = 0.1`, `SV3_PushForce = -7.0`.
  - Tempo de carga reduzido (`charge 5.0s → 1.0s`, `cast_time 2.5s → 0.8s`), removida flag `NoArea`, adicionadas `FXPersist | NoDeathDispel` e `area = 8` (sem `EXPL 0x0300C8BE`, que empurraria os alvos para longe).
- **`Prismatic Beam` (`0x0300C8C5`) e `Skull of the Ominous King` (`0x03006E9D`):** auditados e confirmados íntegros.

## v0.4.0-husband (Arquitetura em 3 Mods Independentes: Corpo + Gear + Spells da Branch `princess`)
- **Mod 1 (`appearance/` — `AcalyphaAppearance.esp`):** mantido 100% UNP 4K nativo com cabelos `SBP_131_HAIR` corrigidos e visibilidade co-op (FOMOD atualizado para `v0.4.0-husband`).
- **Mod 2 (`items/` — `AcalyphaItems.esp`) limpo para 100% Gear & Outfits:**
  - Removidos todos os registros de magias, efeitos mágicos, buffs/debuffs, encantamentos, tomos, cajado, scripts Papyrus (`scripts/_knm_aca_magic_*.pex`), meshes (`magic/`, `StaffScull.nif`) e texturas mágicas/arma.
  - Mantidos exclusivamente os 7 outfits UNP (34 registros: `TXST`, `ARMA`, `ARMO`, 7 `COBJ` na Tanning Rack) com os mesmos FormIDs originais.
- **Mod 3 (`spells/` — `AcalyphaSpells.esp`) criado como módulo 100% standalone a partir da branch `princess`:**
  - Incorporados `AcalyphaGravityEffect.pex` / `.psc` (correção de **Stranglehold** e **Umbral Mass**), scripts mágicos, meshes, texturas, `spells/records.json` e `spells/build.py` (atualizado para gerar o ESP standalone completo).
  - Contém 73 registros (64 registros mágicos + 3 Spell Tomes + cajado encantado `Skull of the Ominous King` + 4 receitas na Tanning Rack), sem dependência do Mod 1 ou Mod 2.

## v0.3.6-husband (Correção definitiva dos Cabelos da Acalypha `SBP_131_HAIR` + `HHChest` Estático)
- **Cabelos da Acalypha (`hair1/2/3`, normais e `drape/`):**
  - Corrigido o `BSDismemberSkinInstance` de `31 (0x001F — slot de armadura/peruca)` para **`131 (0x0083 — SBP_131_HAIR)`** em `hair1`, `hair2` e variantes `hairHL`/`drape`. Agora todos os cabelos da Acalypha são ocultados/recortados corretamente por qualquer capuz/capacete (inclusive no **Hood Mode** do Dynamic Helmet Hair), igual aos cabelos vanilla e KS Hairdos.
- **Vestido `Shearling outfit` (`HHChest_0.nif` e `HHChest_1.nif`):**
  - Removida a física HDT-SMP (`Robe.xml`) de `HHChest_0/1.nif` e remapeados 100% dos pesos de `AcaRobe*` diretamente nos ossos do esqueleto (`NPC R Thigh`, `NPC L Thigh`, `NPC Pelvis`), eliminando o clipping na coxa direita ao andar, correr e agachar.

## v0.3.5-husband (Slots `31 Hair` + `41 LongHair` no Capuz do Shearling Outfit)
- **`AcalyphaItems.esp`:** adicionados os slots `31 (Hair)` e `41 (LongHair)` (mantendo o slot `59`) no `BOD2` de `KNMP_Armor2` (`Shearling outfit`) e `KNMP_HoodAA` (`HHHoodOn_0/1.nif`), sem afetar `KNMP_Armor4` (`Shearling outfit hoodless`).
  - Ativa o **Hood Mode** nativo do **Dynamic Helmet Hair** (mantém a franja/frente do rosto dentro do capuz e corta 100% da parte traseira do cabelo em qualquer cabelo) e o ocultamento vanilla quando sem Dynamic Helmet Hair.

## v0.3.4-husband (Re-rig Completo da Coxa Direita no `HHChest_0/1.nif` — Shearling Outfit)
- **Pesos e ossos refeitos em todos os 6 shapes da saia de `HHChest_0/1.nif`** (`UNP_chest`, `UNP_fur`, `UNP_furBack`, `UNP_chainFront`, `UNP_chainBack`, `UNP_chainRings`):
  - Removidos 100% dos pesos de `NPC R Calf` / `AcaRobeEnd0/1` (que puxavam a saia para trás através da coxa ao agachar) e pesos cruzados de `NPC L Thigh` / `AcaRobeLeft0/1`.
  - Parte superior/média da coxa direita (`46 <= Z < 61`) travada 1:1 em `NPC R Thigh [RThg]` e barra inferior (`Z < 46`) mesclada suavemente em `AcaRobePanel1/2` (mantendo a física na ponta da saia).
  - Folga radial unificada aplicada em vestido + pele + correntes douradas sobre corpo e meia rendada.
- **`Robe.xml` + `BodyCollision.xml` + `StockingsCollision.xml`:**
  - Adicionada colisão `AcalyphaRobe` ↔ `AcalyphaBodyCol` e reduzido `gravity-factor` (`0.22 → 0.08`) para a inclinação ao agachar não empurrar o tecido para dentro da coxa.

## v0.3.3-husband (Re-pesagem Real da Coxa Direita + Cabelo Traseiro Recolhido no Capuz)
- **Coxa direita no `Witch's outfit` (`LIGHT_T1_TORSO_0/1.nif`):**
  - Removidos pesos cruzados (`NPC L Thigh`, `AcaSplitSkirtL1/L2`, `NPC Spine`) e arrasto de pelve nos vértices frontais sobre a coxa direita (`Low_Skirt02`), transferindo diretamente para `NPC R Thigh [RThg]` para a saia subir 1:1 com a perna ao andar, correr e agachar.
- **Cabelo sob o capuz (`hair1/2/3/drape/`):**
  - Mechas traseiras (`Y > 3.0, Z < 111.0`) dos 3 cabelos `drape/` recolhidas suavemente para dentro do capuz, mantendo 100% da franja e das mechas frontais intactas e preservando o cabelo longo normal quando sem capuz/capa.

## v0.3.2-husband (Correção Cirúrgica de Clipping na Coxa Direita e Capuz)
- **Coxa direita no `Witch's outfit` (`LIGHT_T1_TORSO_0/1.nif` + `SplitSkirt.xml` + `BrownStockings`):**
  - Folga radial suave aplicada em `Low_Skirt02` sobre a coxa direita (`min_gap >= 1.35` sobre corpo + meia rendada).
  - Pesos de `AcaSplitSkirtFront*`/`SkirtFBone03` nos vértices frontais da coxa direita transferidos para `NPC R Thigh [RThg]` para a saia acompanhar a perna ao agachar.
  - Adicionado `StockingsCollision.xml` em `BrownStockings_0/1.nif` (`tag AcalyphaBodyCol`, `margin 0.35`) e suavizado `SplitSkirt.xml` (`angularStiffness 42 → 14`, limite angular `±1.35 rad`).
- **Cabelo atrás do capuz (`HHHoodOn_0/1.nif` + `Hood.xml` + `Feathers.xml` + `AcalyphaHairSwitch.pex`):**
  - Expandida suavemente a parte traseira do capuz (`+1.4` em `+Y`), reforçado `Hood.xml` (`margin 0.42`) e adicionada colisão contra `AcalyphaHair` em `Feathers.xml`.
  - Incluído `Witch's outfit` (`0x1103`) no `AcalyphaHairSwitch.pex` para ativar o cabelo `drape/` automaticamente nos 3 sets.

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
