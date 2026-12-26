# Witchy — Acalypha All-in-One (`v0.7.0-husband`)

Adaptação jogável da follower **Acalypha** para **Skyrim Special Edition / Anniversary Edition** (`1.7.104` Steam / `SKSE64 2.3.1`), reorganizada em **um único mod AIO com instalador FOMOD** e corpo **UNP / BHUNP 4K nativo** (sem dependência de CBBE), incluindo o novo sistema standalone **`Hunger 1.1.2`**.

> **Release da branch `husband`:** [**Witchy v0.7.0-husband (All-in-One)**](https://github.com/asbatatasquevoam/witchy/releases/tag/v0.7.0-husband)  
> Asset único pronto para Mod Organizer 2: **`Witchy v0.7.0-husband.zip`**

---

## Estrutura do Pacote Único (`v0.7.0-husband`)

| Pasta | Conteúdo |
| --- | --- |
| `human_appearance/` | Corpo humano UNP 4K (mãos sem garras, sem cicatriz nas costas), cabeça/olhos humanos, preset `Witch - Human` e `AcalyphaAppearance.esp` (**Recomendado** para iniciar *The Incomplete Ritual*) |
| `witch_appearance/` | Corpo de bruxa (mãos escuras, cicatriz, garras), olhos rúnicos, preset `Witch`, `AcalyphaAppearance.esp` + `shared/` (3 cabelos com física Faster HDT-SMP, sobrancelhas, boca, pés, texturas compartilhadas e `AcalyphaHairSwitch`) |
| `items/` | Outfits estáticos limpos (`AcalyphaItems.esp`) — *Royal outfit* (liberado para vampiros e Forma de Bruxa), *Shearling outfit*, *Witch's outfit* (+ *unshod*, guardado automaticamente no guarda-roupa privado fora da Forma de Bruxa) |
| `spells/` | `AcalyphaSpells.esp` + scripts de gravidade e cajado com os nomes atualizados: **Ominousness** (*Stranglehold*), **Ragnarök** (*Umbral Mass* com singularidade 3D e fade-out suave) e **Umbral** (*Prismatic Beam*) |
| `questline/` | *The Incomplete Ritual* (`AcalyphaWitchQuest.esp`), 8 scripts + `Source/Scripts`, `AcaGemMeals.dll` (**`[E] Eat`** em gemas de alma cheias no inventário), TRIs com `VampireMorph` neutralizado e todos os fixes da linha `v0.6.x` |
| `hunger/` | Novo sistema standalone **`Hunger 1.1.2`** (`Hunger.esp` **ESL**, barra HUD `Fullness.swf`, `GrHungerPlayer.pex`/`psc`, `Hunger.seq`, `Docs/Hunger.md`) — substitui 100% a mecânica de fome anterior |
| `multiplayer/` | `AcalyphaAppearance.esp` modo **Co-op Viewer** + `runtime/` (`AcalyphaPeer168.dll`, `AcalyphaPeerAppearance.pex`/`.psc`) |
| `fomod/` | Instalador FOMOD com escolha do corpo inicial (**Human**, **Witch** ou **Co-op Viewer**) |
| `docs/` | Guia de pastas, notas originais de itens e referências de build (`AcalyphaPeer168`, `AcaGemMeals`) |

---

## Principais Novidades e Fixes (`v0.7.0-husband`)

- **Mod único All-in-One:** basta instalar um único ZIP no MO2 (desative antes os 4 pacotes separados antigos da Acalypha).
- **Novo sistema `Hunger 1.1.2` (`Hunger.esp` ESL):** barra fina cinza acima da Stamina, drenagem realista em 24h acordado (sprint `1.75x`, combate `2.25x`, sprint+combate `3x`, dormir não gasta fome), comida restaura `+30`/`+15` apenas para não-vampiros, sangue restaura 100% via `Necks Bitten` (compatível com **Sacrosanct**), **`F8`** esvazia a barra para teste (`Shift+F8` mantido para o multiplayer). A fome antiga do Mod 4 foi **completamente descartada** e suas 4 abilities obsoletas são removidas ao carregar o save.
- **`AcaGemMeals` (`[E] Eat` em gemas de alma cheias):** após o Ato I, destaque qualquer gema de alma cheia no inventário SkyUI e pressione **`E`** para consumir (restaura Magicka e a mesma quantidade de saciedade no `Hunger 1.1.2`; remove o antigo poder *Devour Soul Gem* ao carregar o save).
- **Magias renomeadas:** *Stranglehold* → **Ominousness**, *Umbral Mass* → **Ragnarök**, *Prismatic Beam* → **Umbral** (atualizado em `spells/`, `questline/` e nos livros da quest).
- **Outfits da quest atualizados:** *Royal outfit* base agora pode ser usado por **vampiros** ou em Forma de Bruxa; *Witch's outfit* (+ *unshod*) são guardados automaticamente no guarda-roupa privado (`0x06000900`) fora da Forma de Bruxa.
- **Todos os fixes da linha `v0.6.0`–`v0.6.7` incluídos:**
  - **Werewolf & Vampire Lord visíveis** nos 3 `AcalyphaAppearance.esp`.
  - **8 raças `*RaceVampire` humanoides corrigidas:** `Overlay Head Part List` (`0x04000000`) desativado, `FULL`/`DESC` em UTF-8 limpo, `TINL`/`HCLF`/`HEAD`/`MPAV`/`DFTF` alinhados com as raças mortais, mantendo `NAM8` e keyword `Vampire` (`0x000A82BB`).
  - **`VampireMorph` neutralizado** em `femaleheadchargen.tri` e `maleheadcustomizations.tri`.
  - **Eye 128 (`Quirk_Eyes_Red` / `32_Red.dds`) automático e auto-corrigido** (flags Playable `0x05`/`0x03`, 10 `HDPT`s únicos sem brilho amarelo, troca explícita de `AcaPl_EyesHuman_HP`/`OrigEyes` e polling `OnUpdate(1.5)` substituindo o `OnRaceSwitchComplete` inexistente em `ReferenceAlias`).
  - **Zero CTD no `showracemenu` (`RaceSexMenu`):** 100% livre de `PO3_SKSEFunctions.SetSkinColor()`, usando tinting nativo seguro + `ResetActor3D("PO3_SKINTINT")`.
  - **Hair ExtraParts preservados** (`!hp.IsExtraPart()`) e presets exatos `[0, -1, 0, 0]`.

---

## Requisitos e Links de Download (Nexus Mods)

### Obrigatórios
- **Skyrim Special Edition / AE** `1.7.104` (Steam)
- [**SKSE64**](https://skse.silverlock.org/) `2.3.1`
- [**SkyUI**](https://www.nexusmods.com/skyrimspecialedition/mods/12604) *(necessário para `[E] Eat` nas gemas de alma)*
- [**XP32 Maximum Skeleton Special Extended (XPMSSE)**](https://www.nexusmods.com/skyrimspecialedition/mods/1988)
- [**RaceMenu**](https://www.nexusmods.com/skyrimspecialedition/mods/19080)
- [**FSMP - Faster HDT-SMP**](https://www.nexusmods.com/skyrimspecialedition/mods/57339)

### Ecossistema UNP / BHUNP + Física Corporal
- [**BHUNP (UUNP Next Generation) SSE**](https://www.nexusmods.com/skyrimspecialedition/mods/31126)
- [**CBPC - Physics with Collisions for SSE and VR**](https://www.nexusmods.com/skyrimspecialedition/mods/21224)
- [**BodySlide and Outfit Studio**](https://www.nexusmods.com/skyrimspecialedition/mods/201)

### Recomendados (Co-op e Cabelos)
- [**Skyrim Together Reborn**](https://www.nexusmods.com/skyrimspecialedition/mods/69993)
- [**Dynamic Helmet Hair**](https://www.nexusmods.com/skyrimspecialedition/mods/201462)
- [**Hair Suppression Fix**](https://www.nexusmods.com/skyrimspecialedition/mods/179400)

---

## Instalação no MO2

1. Faça um **save separado** antes de atualizar.
2. **Desative** os 4 pacotes antigos separados da Acalypha (e qualquer mod CBBE antigo).
3. Instale **`Witchy v0.7.0-husband.zip`** pelo MO2 e escolha o corpo inicial no FOMOD:
   - **Human / Humano** *(Recomendado)* — começa com `Witch - Human` e corpo humano UNP 4K.
   - **Witch / Bruxa** — começa já com o corpo de bruxa (mãos escuras, cicatriz e garras).
   - **Co-op Viewer** — para outros jogadores verem a Acalypha no Skyrim Together Reborn.
4. **Ordem de carga (lado direito do MO2):**
   - `AcalyphaAppearance.esp`
   - `AcalyphaItems.esp`
   - `AcalyphaSpells.esp`
   - `AcalyphaWitchQuest.esp` *(sempre depois dos três acima)*
   - `Hunger.esp` *(ESL light plugin — deixe ativo)*

---

## Créditos
- Assets originais da follower **Acalypha** por **Teylin** e **Mr.Cat** (*KumoNekoMods*) — [Nexus Mods #80283](https://www.nexusmods.com/skyrim/mods/80283).
- Correções de gravidade **Ominousness / Ragnarök** (`AcalyphaGravityEffect`) portadas da branch `princess`.
