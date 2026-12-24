# Witchy — Acalypha Jogável (Skyrim SE / AE • UNP / BHUNP • Skyrim Together Reborn)

Adaptação jogável da follower **Acalypha** para **Skyrim Special Edition / Anniversary Edition**, dividida em **três mods 100% independentes** com corpo **UNP 4K nativo** (compatível com **BHUNP / UUNP** e **Faster HDT-SMP**), sem dependência de CBBE.

> **Pre-release da branch `husband` (checkpoint estável pronto para MO2):** [**v0.4.3-husband**](https://github.com/asbatatasquevoam/witchy/releases/tag/v0.4.3-husband)
> - **Mod 1 (Aparência + Corpo UNP 4K):** [Acalypha.-.1.Appearance.UNP-BHUNP.v0.4.3-husband.zip](https://github.com/asbatatasquevoam/witchy/releases/download/v0.4.3-husband/Acalypha.-.1.Appearance.UNP-BHUNP.v0.4.3-husband.zip)
> - **Mod 2 (Roupas e Gear UNP Estático — zero física/BodySlide):** [Acalypha.-.2.Gear.Outfits.UNP.Static.Clean.v0.4.3-husband.zip](https://github.com/asbatatasquevoam/witchy/releases/download/v0.4.3-husband/Acalypha.-.2.Gear.Outfits.UNP.Static.Clean.v0.4.3-husband.zip)
> - **Mod 3 (Magias Corrigidas + Cajado — Standalone):** [Acalypha.-.3.Spells.Staff.v0.4.3-husband.zip](https://github.com/asbatatasquevoam/witchy/releases/download/v0.4.3-husband/Acalypha.-.3.Spells.Staff.v0.4.3-husband.zip)

---

## Requisitos e Links de Download (Nexus Mods)

### Obrigatórios (Base)
- **Skyrim Special Edition / AE** `1.7.104` (Steam)
- [**SKSE64**](https://skse.silverlock.org/) `2.3.1` *(exigido pelo plugin `AcalyphaPeer168.dll` no co-op e pelos scripts de gravidade das magias)*
- [**XP32 Maximum Skeleton Special Extended (XPMSSE)**](https://www.nexusmods.com/skyrimspecialedition/mods/1988)
- [**RaceMenu**](https://www.nexusmods.com/skyrimspecialedition/mods/19080) *(para os 6 presets `.jslot`)*
- [**FSMP - Faster HDT-SMP**](https://www.nexusmods.com/skyrimspecialedition/mods/57339) *(física dos cabelos e roupas)*

### Ecossistema UNP / BHUNP + Física Corporal
- [**BHUNP (UUNP Next Generation) SSE**](https://www.nexusmods.com/skyrimspecialedition/mods/31126) *(corpo base UNP com física 3BBB/SMP para NPCs e armaduras)*
- [**CBPC - Physics with Collisions for SSE and VR**](https://www.nexusmods.com/skyrimspecialedition/mods/21224) *(física corporal leve e suave; opcional se escolher SMP puro no FOMOD do BHUNP)*
- [**BodySlide and Outfit Studio**](https://www.nexusmods.com/skyrimspecialedition/mods/201) *(para dar Batch Build no BHUNP e em eventuais pacotes de armaduras BHUNP)*

### Recomendados (Co-op e Cabelos com Capuzes)
- [**Skyrim Together Reborn**](https://www.nexusmods.com/skyrimspecialedition/mods/69993) *(co-op — manter a mesma versão e ordem de carga em todos os PCs)*
- [**Dynamic Helmet Hair**](https://www.nexusmods.com/skyrimspecialedition/mods/201462) *(Hood Mode mantém a franja visível e corta o cabelo traseiro sob capuzes)*
- [**Hair Suppression Fix**](https://www.nexusmods.com/skyrimspecialedition/mods/179400) *(corrige ocultação de cabelos SMP multi-slot sob elmos/capuzes)*

---

## Estrutura dos 3 Mods Independentes

### 1. `appearance/` — Mod 1: Corpo, Texturas, Cabelos e Presets (`AcalyphaAppearance.esp`)
- **Corpo 4K UNP nativo da Acalypha:** proporções exatas da follower original, pele porcelana, tanquinho e relevo 3D da coluna (`_msn`), pés porcelana, antebraços/mãos escuras e **unhas de bruxa aparadas** para não atravessar os dedos em punho fechado.
- **3 estilos de cabelo (+ variantes *drape*) com física Faster HDT-SMP:** `BSDismemberSkinInstance` corrigido para **`131 (SBP_131_HAIR)`** em `hair1`, `hair2` e `hair3` para funcionar perfeitamente com capuzes e com o **Hood Mode** do Dynamic Helmet Hair.
- **6 presets RaceMenu (`.jslot`)** limpos (cabelo preto carvão `0x202424`, sem warpaints vanilla).
- **Suporte nativo a Skyrim Together Reborn:** `AcalyphaPeer168.dll` + `AcalyphaPeerAppearance.pex` inclusos no núcleo (`00_Core`) sem Dark Face Bug e sem crash no RaceMenu.

### 2. `items/` — Mod 2: Roupas e Gear UNP Estático (`AcalyphaItems.esp`)
- **100% limpo — apenas roupas e gear estáticos** *(zero magias, buffs, debuffs, encantamentos, scripts mágicos, cajado, física nas roupas ou necessidade de BodySlide)*.
- **Corpo interno UNP estático (23 ossos)** completo (mesmo esqueleto das roupas, zero física 3BBB nos seios/barriga e sem buracos nas costas abertas do *Witch's outfit*).
- **7 receitas na Mesa de Curtimento (*Tanning Rack*)** — cada outfit custa **1 Leather Strip**:
  - `Royal outfit`, `Royal outfit capeless`, `Royal outfit peltless`
  - `Shearling outfit` *(capuz com slots `31 Hair + 41 LongHair` para Hood Mode; vestido `HHChest_0/1.nif` estático com coxa direita corrigida)*, `Shearling outfit hoodless`
  - `Witch's outfit`, `Witch's outfit unshod`
- Todos os NIFs SSE com índices globais de ossos corrigidos.

### 3. `spells/` — Mod 3: Magias Corrigidas e Cajado (`AcalyphaSpells.esp`)
- **100% standalone** *(não depende do Mod 1 nem do Mod 2)* — inclui `spells/build.py` e `spells/records.json`.
- **4 receitas na Mesa de Curtimento (*Tanning Rack*)** — cada item custa **1 Leather Strip**:
  - `Spell tome: Umbral` → ensina **Prismatic Beam** *(dano escalável 10 → 200)*
  - `Spell tome: Ominousness` → ensina **Stranglehold** *(`_knm_aca_magic_darkforce_script`, `SV3_Push = -6.5`, carga `1.0s` — ergue e levita o alvo à frente do conjurador)*
  - `Spell tome: Ragnarök` → ensina **Umbral Mass** *(`_knm_aca_magic_um_script` + orbe singularidade 3D animado com fade-out/dissipação suave, `SV3_Height = 190.0`, `SV3_MinDist = 0.0`, carga `1.0s` — puxa alvos imediatamente para cima)*
  - `Skull of the Ominous King` → cajado encantado com **Prismatic Beam**

### 4. `witch_quest/` — Mod 4: *The Incomplete Ritual* (`AcalyphaWitchQuest.esp`, **Requer Mods 1, 2 e 3**)
- **Questline ambiental em inglês (0 NPCs customizados, compatível com Co-op)** que trava aparência, outfits, magias e cajado até a progressão:
  - **Ato I — Porão de Anise's Cabin:** leia a *Torn Covenant Page* ou ative o *Incomplete Ritual Circle* para se transformar automaticamente em Witch (corpo, rosto, olhos rúnicos, cabelo), receber o poder **`Aspect of the Witch`** (alternar Forma de Bruxa ↔ Forma Normal), o **`Witch's outfit`** e **`Stranglehold`** *(Tier 1 na Tanning Rack)*.
  - **Ato II — Glenmoril Coven:** reivindique o *Coven Reliquary* (em Forma de Bruxa) para receber **`Shearling outfit`**, **`Royal outfit`** e **`Umbral Mass`** *(Tier 2 na Tanning Rack)*.
  - **Ato III — Pântano de The Apprentice Stone:** sele o *Altar of the Ominous King* (em Forma de Bruxa) para receber **`Skull of the Ominous King`** e **`Prismatic Beam`** *(Tier 3 na Tanning Rack)*.
- **Restrição em Forma Normal:** roupas do Mod 2, cajado e magias do Mod 3 são bloqueados/desequipados automaticamente fora da Forma de Bruxa.
- **Ordem obrigatória:** `AcalyphaAppearance.esp` → `AcalyphaItems.esp` → `AcalyphaSpells.esp` → `AcalyphaWitchQuest.esp`.

---

## Instalação no MO2

1. **Desative todos os mods CBBE** (`CBBE`, `HDT-SMP Vanilla Armors CBBE fix`, presets/outputs CBBE e versões antigas da Acalypha).
2. **Instale o ecossistema UNP / BHUNP** ([**BHUNP #31126**](https://www.nexusmods.com/skyrimspecialedition/mods/31126) + [**CBPC #21224**](https://www.nexusmods.com/skyrimspecialedition/mods/21224) opcional).
3. **Instale os 3 ZIPs da pré-release [`v0.4.3-husband`](https://github.com/asbatatasquevoam/witchy/releases/tag/v0.4.3-husband):**
   - **Mod 1 (`Appearance`):** no FOMOD, escolha **Eu jogo como Acalypha (Solo e Co-op)** no PC da jogadora e **Co-op Viewer** no PC dos amigos.
   - **Mod 2 (`Gear & Outfits`):** instalação direta.
   - **Mod 3 (`Spells & Staff`):** instalação direta.
4. **Ordem de Plugins (lado direito do MO2):** mantenha `AcalyphaAppearance.esp`, `AcalyphaItems.esp` e `AcalyphaSpells.esp` na **mesma ordem em todos os PCs**.
5. **No jogo:** abra o RaceMenu (`showracemenu`), aba **Presets** (`F9`), e carregue um dos 6 presets `Acalypha 1..6` (Nord, feminino, peso 0).

---

## Skyrim Together Reborn (Co-op)

- Instale a **mesma versão** dos 3 mods e mantenha a **mesma ordem de plugins** nos dois PCs.
- **Diagnóstico manual:** mire no outro jogador com menus fechados e aperte **`Shift + F8`**.

---

## Créditos
- Assets originais da follower **Acalypha** por **Teylin** e **Mr.Cat** (*KumoNekoMods*) — [Nexus Mods #80283](https://www.nexusmods.com/skyrim/mods/80283).
- Correções de gravidade **Stranglehold / Umbral Mass** (`AcalyphaGravityEffect`) portadas da branch `princess`.
