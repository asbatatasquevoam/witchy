# Witchy — Acalypha Jogável (Skyrim SE / AE • UNP / BHUNP • Skyrim Together Reborn)

Adaptação jogável da follower **Acalypha** para **Skyrim Special Edition / Anniversary Edition**, dividida em **dois mods independentes** com corpo **UNP 4K nativo** (compatível com **BHUNP / UUNP** e **Faster HDT-SMP**), sem dependência de CBBE.

> **Pre-release da branch `husband` (pronta para MO2):** [**v0.3.0-husband**](https://github.com/asbatatasquevoam/witchy/releases/tag/v0.3.0-husband)
> - **Mod 1 (Aparência + Corpo UNP 4K):** [Acalypha.-.1.Appearance.UNP-BHUNP.v0.3.0-husband.zip](https://github.com/asbatatasquevoam/witchy/releases/download/v0.3.0-husband/Acalypha.-.1.Appearance.UNP-BHUNP.v0.3.0-husband.zip)
> - **Mod 2 (Roupas UNP + Cajado + Magias):** [Acalypha.-.2.Items.UNP-BHUNP.v0.3.0-husband.zip](https://github.com/asbatatasquevoam/witchy/releases/download/v0.3.0-husband/Acalypha.-.2.Items.UNP-BHUNP.v0.3.0-husband.zip)

---

## Requisitos e Links de Download (Nexus Mods)

### Obrigatórios (Base)
- **Skyrim Special Edition / AE** `1.7.104` (Steam)
- [**SKSE64**](https://skse.silverlock.org/) `2.3.1` *(exigido pelo plugin `AcalyphaPeer168.dll` no co-op)*
- [**XP32 Maximum Skeleton Special Extended (XPMSSE)**](https://www.nexusmods.com/skyrimspecialedition/mods/1988)
- [**RaceMenu**](https://www.nexusmods.com/skyrimspecialedition/mods/19080) *(para os 6 presets `.jslot`)*
- [**FSMP - Faster HDT-SMP**](https://www.nexusmods.com/skyrimspecialedition/mods/57339) *(física dos cabelos e variantes drape)*

### Ecossistema UNP / BHUNP + Física Corporal
- [**BHUNP (UUNP Next Generation) SSE**](https://www.nexusmods.com/skyrimspecialedition/mods/31126) *(corpo base UNP com física 3BBB/SMP para NPCs e armaduras)*
- [**CBPC - Physics with Collisions for SSE and VR**](https://www.nexusmods.com/skyrimspecialedition/mods/21224) *(física corporal leve e suave; opcional se escolher SMP puro no FOMOD do BHUNP)*
- [**BodySlide and Outfit Studio**](https://www.nexusmods.com/skyrimspecialedition/mods/201) *(para dar Batch Build no BHUNP e em eventuais pacotes de armaduras BHUNP)*
- *(Opcional)* **Armaduras Vanilla para BHUNP:** na própria página do [**BHUNP (#31126)**](https://www.nexusmods.com/skyrimspecialedition/mods/31126), abra **Requirements → Mods requiring this file** ou pesquise [**BHUNP Vanilla Outfits no Nexus**](https://www.nexusmods.com/games/skyrimspecialedition/mods?keyword=BHUNP+Vanilla+Outfits) *(muitos pacotes exigem estar logado com filtro "Adult Content" ativado no Nexus)*.

### Recomendados (Co-op e Cabelos com Capuzes)
- [**Skyrim Together Reborn**](https://www.nexusmods.com/skyrimspecialedition/mods/69993) *(co-op — manter a mesma versão e ordem de carga em todos os PCs)*
- [**Dynamic Helmet Hair**](https://www.nexusmods.com/skyrimspecialedition/mods/201462) *(ajusta o cabelo dinamicamente sob capuzes/elmos abertos)*
- [**Hair Suppression Fix**](https://www.nexusmods.com/skyrimspecialedition/mods/179400) *(corrige ocultação de cabelos SMP multi-slot sob elmos/capuzes)*

---

## Estrutura do Projeto

### 1. `appearance/` — Aparência, Corpo UNP 4K e Presets (`AcalyphaAppearance.esp`)
- **Corpo 4K UNP nativo da Acalypha:** proporções exatas da follower original, pele porcelana, tanquinho e relevo 3D da coluna (`_msn`), pés porcelana, antebraços/mãos escuras e **unhas de bruxa aparadas** para não atravessar os dedos em punho fechado.
- **Zero dependência de CBBE:** como o corpo e as roupas são 100% UNP nativo, não há conflito de UV nem necessidade de bake.
- **Rosto, olhos rúnicos brilhantes (azul e branco), sobrancelhas e 3 estilos de cabelo (+ variantes *drape*)** com física **Faster HDT-SMP**.
- **Troca automática de cabelo (*drape*) corrigida:** `AcalyphaHairSwitch.pex` atualizado para reconhecer os outfits de `AcalyphaItems.esp` (`Royal outfit*` e `Shearling outfit*`), reduzindo clipping do cabelo nas capas e golas.
- **6 presets RaceMenu (`.jslot`)** limpos (cabelo preto carvão `0x202424`, sem warpaints vanilla).
- **Suporte nativo a Skyrim Together Reborn:** `AcalyphaPeer168.dll` + `AcalyphaPeerAppearance.pex` inclusos no núcleo (`00_Core`) para visibilidade entre jogadores sem Dark Face Bug e sem crash no RaceMenu.

### 2. `items/` — Roupas UNP, Cajado e Magias (`AcalyphaItems.esp`)
- **100% independente do Mod 1** e modelado nativamente em **UNP** (encaixe direto no corpo da Acalypha sem clipping de CBBE).
- **Correção de índices globais de ossos SSE** aplicada em todos os NIFs de armadura, capas e mãos (`shouldercape.nif`, `HHChest`, `Heavy_T1__Cloak`, `LIGHT_T1_TORSO`, `Sis`, `scarletdawn_boots`, etc.).
- **11 receitas na Mesa de Curtimento (*Tanning Rack*)** — cada item custa **1 Leather Strip**:
  - **Outfits:** `Royal outfit`, `Royal outfit capeless`, `Royal outfit peltless`, `Shearling outfit`, `Shearling outfit hoodless`, `Witch's outfit`, `Witch's outfit unshod`
  - **Arma:** `Skull of the Ominous King` *(cajado encantado)*
  - **Tomos de Magia:**
    - `Spell tome: Umbral` → ensina **Prismatic Beam**
    - `Spell tome: Ominousness` → ensina **Stranglehold**
    - `Spell tome: Ragnarök` → ensina **Umbral Mass**

---

## Instalação no MO2 (Migração CBBE → UNP / BHUNP)

1. **Desative todos os mods CBBE no MO2:**
   - `Caliente's Beautiful Bodies Enhancer -CBBE-`
   - `HDT-SMP Vanilla Armors CBBE fix`
   - Quaisquer presets ou outputs antigos de BodySlide CBBE (`Different Bodies - CBBE BodySlide Presets`, `BodySlide HDT`, `Acalypha BodySlide Output` e meshes antigos em `Overwrite`).
   - Versões antigas CBBE da Acalypha.
2. **Instale o ecossistema UNP / BHUNP no MO2:**
   - [**BHUNP (UUNP Next Generation) SSE**](https://www.nexusmods.com/skyrimspecialedition/mods/31126) *(no FOMOD, selecione `BHUNP 3BBB` e `SMP` ou `CBPC + SMP`)*.
   - [**CBPC - Physics with Collisions**](https://www.nexusmods.com/skyrimspecialedition/mods/21224) *(se escolheu `CBPC + SMP` no BHUNP)*.
   - *(Opcional)* Se quiser que todas as armaduras vanilla tenham física BHUNP, baixe um pacote de [**BHUNP Vanilla Outfits**](https://www.nexusmods.com/games/skyrimspecialedition/mods?keyword=BHUNP+Vanilla+Outfits) e dê Batch Build no [**BodySlide**](https://www.nexusmods.com/skyrimspecialedition/mods/201) usando o preset `UNP` *(com `HDT-SMP Vanilla Armors`, as armaduras vanilla já funcionam sem precisar desse passo)*.
3. **Instale os dois ZIPs UNP/BHUNP da Acalypha** da pre-release [**v0.3.0-husband**](https://github.com/asbatatasquevoam/witchy/releases/tag/v0.3.0-husband):
   - **Mod 1 (`appearance`):** no FOMOD, escolha **Eu jogo como Acalypha (Solo e Co-op)** no PC da jogadora e **Eu jogo com outro personagem (Co-op Viewer)** no PC dos amigos.
   - **Mod 2 (`items`):** instalação direta.
4. **Ordem de Plugins (lado direito do MO2):** mantenha `AcalyphaAppearance.esp` acima de `AcalyphaItems.esp` na **mesma ordem em todos os PCs**.
5. **No jogo:** abra o RaceMenu (`showracemenu`), aba **Presets** (`F9`), e carregue um dos 6 presets `Acalypha 1..6` (Nord, feminino, peso 0).

---

## Skyrim Together Reborn (Co-op)

- Instale a **mesma versão** dos dois mods e mantenha a **mesma ordem de plugins** nos dois PCs.
- A detecção remota reconhece qualquer jogador conectado usando os olhos brilhantes ou cabelos da Acalypha (mesmo se ambos estiverem jogando de Acalypha).
- **Diagnóstico manual:** mire no outro jogador com menus fechados e aperte **`Shift + F8`**.

---

## Créditos
- Assets originais da follower **Acalypha** por **Teylin** e **Mr.Cat** (*KumoNekoMods*) — [Nexus Mods #80283](https://www.nexusmods.com/skyrim/mods/80283).
