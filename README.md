# Witchy — Acalypha Jogável (Skyrim SE / AE • CBBE BodySlide • Skyrim Together Reborn)

Adaptação jogável da follower **Acalypha** para **Skyrim Special Edition / Anniversary Edition**, dividida em **dois mods independentes** para facilitar instalação, manutenção e uso no **BodySlide** e no **Skyrim Together Reborn**.

> **Downloads prontos para MO2:** acesse a aba [**Releases**](https://github.com/asbatatasquevoam/witchy/releases/latest) e baixe os dois arquivos `.zip`.

---

## Requisitos

### Obrigatórios
- **Skyrim Special Edition / AE** `1.7.104` (Steam)
- **SKSE64** `2.3.1` *(exigido pelo plugin `AcalyphaPeer168.dll` no co-op)*
- **CBBE** (*Caliente's Beautiful Bodies Enhancer*)
- **XP32 Maximum Skeleton Special Extended (XPMSE)**
- **RaceMenu** *(para carregar o preset `Witch.jslot`)*
- **Faster HDT-SMP** *(física dos cabelos)*

### Recomendados / Opcionais
- **BodySlide and Outfit Studio** *(para ajustar proporções e dar Batch Build nas roupas e armaduras vanilla)*
- **CBPC - Physics with Collisions** *(se quiser física corporal nos seios/glúteos usando o corpo `CBBE Body Physics`)*
- **Skyrim Together Reborn** *(para jogar em co-op — mesmo pacote e ordem de carga em todos os PCs)*
- **Dynamic Helmet Hair** *(melhor encaixe de cabelos com capuzes)*

---

## Estrutura do Projeto 

### 1. `appearance/` — Aparência, Corpo CBBE e preset Witch (`AcalyphaAppearance.esp`)
- **Corpo `CBBE Body Physics` ajustado** matematicamente para as proporções da Acalypha original, com costuras de `NeckSeam`, `WristSize` e `AnkleSize` calibradas para Weight 0–100.
- **Texturas 3D bakeadas (UNP → CBBE):** pele porcelana, tanquinho e relevo 3D da coluna no normal map (`_msn`), pés porcelana e antebraços/mãos escuras.
- **Unhas longas de bruxa** enxertadas nas mãos CBBE (pontas calibradas para não atravessar a mão em punho fechado e preservadas no Batch Build via `AcalyphaHandsNails.nif`).
- **Rosto, olhos rúnicos brilhantes (azul e branco), sobrancelhas e 3 estilos de cabelo (+ variantes *drape*)** com física Faster HDT-SMP.
- **Preset Witch para RaceMenu** com o rosto de [Witch](https://github.com/capuccinoaddict/witch), cabelo 3 preto e olhos azuis. As malhas já incluem os ajustes dos olhos e dos lábios.
- **BodySlide oficial (137 sliders):** grupo `Acalypha Body` e preset `Acalypha - Original Proportions (CBBE)` registrado em todos os grupos vanilla CBBE e HDT-SMP.
- **Suporte nativo a Skyrim Together Reborn:** `AcalyphaPeer168.dll` + `AcalyphaPeerAppearance.pex` inclusos no núcleo (`00_Core`) para visibilidade entre jogadores sem Dark Face Bug e sem crash no RaceMenu.

### 2. `items/` — Roupas, Cajado e Magias (`AcalyphaItems.esp`)
- **100% independente do Mod 1** (pode ser ativado ou testado separadamente).
- **11 receitas na Mesa de Curtimento (*Tanning Rack*)** — cada item custa **1 Leather Strip**:
  - **Outfits:** `Royal outfit`, `Royal outfit capeless`, `Royal outfit peltless`, `Shearling outfit`, `Shearling outfit hoodless`, `Witch's outfit`, `Witch's outfit unshod`
  - **Arma:** `Skull of the Ominous King` *(cajado encantado)*
  - **Tomos de Magia:**
    - `Spell tome: Umbral` → ensina **Prismatic Beam**
    - `Spell tome: Ominousness` → ensina **Stranglehold**
    - `Spell tome: Ragnarök` → ensina **Umbral Mass**
- **Suporte CBBE BodySlide completo:** 14 peças de outfit com 31 sliders oficiais do CBBE no grupo **`Acalypha Items`** (`Acalypha - Items (CBBE BodySlide).osp` + `.osd` + preset incluso).

---

## Instalação no MO2

1. Ao atualizar no MO2, substitua a instalação anterior de `appearance` para remover os seis presets antigos. Desative/remova versões antigas da Acalypha (não misture `AcalyphaGear.esp` antigo com `AcalyphaItems.esp`).
2. Instale os **dois ZIPs** da última Release no MO2:
   - **Mod 1 (`appearance`):** no instalador FOMOD, escolha:
     - **Eu jogo como Acalypha (Solo e Co-op)** → no PC de quem joga com a personagem.
     - **Eu jogo com outro personagem (Co-op Viewer)** → nos PCs dos amigos (mantém o corpo deles intacto e exibe a Acalypha nos jogadores remotos).
   - **Mod 2 (`items`):** instalação direta.
3. Na aba **Plugins** (lado direito do MO2), mantenha `AcalyphaAppearance.esp` acima de `AcalyphaItems.esp` na **mesma ordem em todos os PCs**.
4. No jogo, abra o RaceMenu (`showracemenu`), aba **Presets** (`F9`), e carregue **Witch** em uma personagem nórdica com peso 0. Não é preciso importar `Acalypha_Sculpt.nif`.

---

## BodySlide (Batch Build)

Os meshes já funcionam direto após a instalação, mas se quiser alinhar **todas as armaduras vanilla CBBE** e os outfits de `items/` ao mesmo shape da Acalypha (ou usar seu próprio preset CBBE):

1. Abra o **BodySlide** pelo MO2.
2. Em **Preset**, selecione **`Acalypha - Original Proportions (CBBE)`** (ou o preset CBBE de sua preferência).
3. Clique em **Batch Build**, marque os grupos desejados (**`Acalypha Body`**, **`Acalypha Items`**, `CBBE Vanilla Outfits`, `CBBE Vanilla Outfits Physics`, etc.) e clique em **Build**.
   - As unhas de bruxa continuam preservadas automaticamente após o Batch Build em `Acalypha - Hands (CBBE)`.

---

## Skyrim Together Reborn (Co-op)

- Instale a **mesma versão** dos dois mods e mantenha a **mesma ordem de plugins** nos dois PCs.
- A detecção remota reconhece qualquer jogador conectado usando os olhos brilhantes ou cabelos da Acalypha (mesmo se ambos os jogadores estiverem jogando de Acalypha).
- Após a skin remota ser gravada silenciosamente pela DLL, o corpo/mãos escuras/unhas atualizam sem causar Dark Face assim que o jogador remoto equipa/desequipa qualquer peça de roupa/luva ou atravessa uma porta.
- **Diagnóstico manual:** mire no outro jogador com menus fechados e aperte **`Shift + F8`** para exibir o status no canto superior esquerdo.

---

## Estrutura de Pastas do Repositório

```text
witchy/
├── appearance/   # Mod 1: AcalyphaAppearance.esp, corpo CBBE, texturas, cabelos HDT-SMP, preset Witch, DLL/scripts co-op e FOMOD
├── items/        # Mod 2: AcalyphaItems.esp, outfits, cajado, 3 magias e projeto CBBE BodySlide (14 peças)
├── tools/        # Scripts Python de conversão, bake 3D UNP→CBBE, ajuste de sliders, build e verificação
└── CHANGELOG.md  # Histórico de versões
```

---

## Créditos
- Assets originais da follower **Acalypha** por **Teylin** e **Mr.Cat** (*KumoNekoMods*) — [Nexus Mods #80283](https://www.nexusmods.com/skyrim/mods/80283).
- **CBBE** e **BodySlide and Outfit Studio** por **Ousnius** e **Caliente**.
