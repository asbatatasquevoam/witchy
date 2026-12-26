# Witchy — Acalypha All-in-One (`v0.7.1-husband`)

Adaptação jogável da follower **Acalypha** para **Skyrim Special Edition / Anniversary Edition** (`1.7.104` Steam / `SKSE64 2.3.1`), reorganizada em **um único mod AIO com instalador FOMOD** e corpo **UNP / BHUNP 4K nativo** (sem dependência de CBBE). O mod **`Hunger`** é mantido e instalado separadamente como mod standalone.

> **Release da branch `husband`:** [**Witchy v0.7.1-husband (All-in-One)**](https://github.com/asbatatasquevoam/witchy/releases/tag/v0.7.1-husband)  
> Asset único pronto para Mod Organizer 2: **`Witchy v0.7.1-husband.zip`**

---

## Estrutura do Pacote Único (`v0.7.1-husband`)

| Pasta | Conteúdo |
| --- | --- |
| `human_appearance/` | Corpo humano UNP 4K (mãos sem garras, sem cicatriz nas costas), cabeça/olhos humanos, preset `Witch - Human` e `AcalyphaAppearance.esp` (**Recomendado** para iniciar *The Incomplete Ritual*) |
| `witch_appearance/` | Corpo de bruxa (mãos escuras, cicatriz, garras), olhos rúnicos, preset `Witch`, `AcalyphaAppearance.esp` + `shared/` (3 cabelos com física Faster HDT-SMP, sobrancelhas, boca, pés, texturas compartilhadas e `AcalyphaHairSwitch`) |
| `items/` | Outfits estáticos limpos (`AcalyphaItems.esp`) — *Royal outfit* (liberado para vampiros e Forma de Bruxa), *Shearling outfit*, *Witch's outfit* (+ *unshod*, guardado automaticamente no guarda-roupa privado fora da Forma de Bruxa) |
| `spells/` | `AcalyphaSpells.esp` + scripts de gravidade e cajado com os nomes atualizados: **Ominousness** (*Stranglehold*), **Ragnarök** (*Umbral Mass* com singularidade 3D e fade-out suave) e **Umbral** (*Prismatic Beam*) |
| `questline/` | *The Incomplete Ritual* (`AcalyphaWitchQuest.esp`), 8 scripts + `Source/Scripts`, `AcaGemMeals.dll` (**opcional** no FOMOD — **`[E] Eat`** em gemas de alma cheias no inventário), TRIs com `VampireMorph` neutralizado e todos os fixes da linha `v0.6.x`/`v0.7.x` |
| `multiplayer/` | `AcalyphaAppearance.esp` modo **Co-op Viewer** + `runtime/` (`AcalyphaPeer168.dll` **opcional** no FOMOD, `AcalyphaPeerAppearance.pex`/`.psc`) |
| `fomod/` | Instalador FOMOD com escolha do corpo inicial (**Human**, **Witch** ou **Co-op Viewer**) e checkboxes opcionais para as DLLs SKSE |
| `docs/` | Guia de pastas, notas originais de itens e referências de build (`AcalyphaPeer168`, `AcaGemMeals`) |

---

## Principais Novidades e Fixes (`v0.7.1-husband`)

- **`hunger/` removido do Witchy AIO:** o mod **Hunger** permanece 100% standalone (instalado separadamente no MO2). Witchy mantém os stubs de compatibilidade e remove as 4 abilities antigas + poder *Devour Soul Gem* ao carregar o save.
- **Fix do pescoço invisível ao alternar Forma de Bruxa ↔ Normal várias vezes:**
  - `AcaQ_QuestScript`: `SetSingleHeadPartByType()` e `ScrubDuplicateFaceAndEyeSlots()` agora ignoram `!curHp.IsExtraPart()` (evitando sobrescrever `AcaPl_Hair3Scalp_HP`/`AcaPl_Hair3HL_HP` que reportam `type=0, extra=TRUE` e apagavam a boca na Normal Form).
  - Adicionado `ApplyWeightSafe()` com `Actor.UpdateWeight(neckDelta)` em toda troca de peso e `HasSingleExpectedHeadPart()` após `Utility.Wait(0.35)` para nunca deixar `ChangeHeadPart()` cru após `QueueNiNodeUpdate()`.
  - `femalehead.nif` e `femalehead_human.nif`: partição 0 de `BSDismemberSkinInstance` alterada de `230` (`SBP_230_NECK`) para `130` (`SBP_130_HEAD`).
- **DLLs SKSE opcionais no FOMOD (`000011C7` — Windows 11 Smart App Control):**
  - `AcaGemMeals.dll` (`Recommended`) e `AcalyphaPeer168.dll` (`Optional`, necessária **apenas** no PC **Co-op Viewer**, não no PC da própria Acalypha) agora são opções independentes no instalador.
  - Se o Windows 11 exibir **`couldn't load plugin (000011C7)`** (`4551` = política de Controle de Aplicativos bloqueando DLL sem assinatura), desmarque a DLL no FOMOD ou desbloqueie o `.zip` em *Propriedades → Desbloquear* (ou ajuste *Controle Inteligente de Aplicativos* nas Configurações de Segurança do Windows).

### Herdado da `v0.7.0-husband` / `v0.6.x`
- **Mod único All-in-One**, **`AcaGemMeals` (`[E] Eat` em gemas de alma cheias)**, magias renomeadas (**Ominousness**, **Ragnarök**, **Umbral**), *Royal outfit* para vampiros, guarda-roupa privado para *Witch's outfit*, **Werewolf & Vampire Lord visíveis**, **8 raças `*RaceVampire` limpas**, **`VampireMorph` neutralizado**, **Eye 128 (`Quirk_Eyes_Red`) automático**, e **zero CTD no `showracemenu`**.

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
3. Instale **`Witchy v0.7.1-husband.zip`** pelo MO2 e escolha o corpo inicial no FOMOD:
   - **Human / Humano** *(Recomendado)* — começa com `Witch - Human` e corpo humano UNP 4K.
   - **Witch / Bruxa** — começa já com o corpo de bruxa (mãos escuras, cicatriz e garras).
   - **Co-op Viewer** — para outros jogadores verem a Acalypha no Skyrim Together Reborn.
   - No segundo grupo do FOMOD, marque as DLLs SKSE desejadas (`AcaGemMeals.dll` recomendada; `AcalyphaPeer168.dll` apenas no PC **Co-op Viewer**). Se o Windows 11 Smart App Control bloquear (`000011C7`), deixe a DLL desmarcada.
4. **Ordem de carga (lado direito do MO2):**
   - `AcalyphaAppearance.esp`
   - `AcalyphaItems.esp`
   - `AcalyphaSpells.esp`
   - `AcalyphaWitchQuest.esp` *(sempre depois dos três acima)*
   - *(Opcional/separado)* `Hunger.esp` (standalone)

---

## Créditos
- Assets originais da follower **Acalypha** por **Teylin** e **Mr.Cat** (*KumoNekoMods*) — [Nexus Mods #80283](https://www.nexusmods.com/skyrim/mods/80283).
- Correções de gravidade **Ominousness / Ragnarök** (`AcalyphaGravityEffect`) portadas da branch `princess`.
