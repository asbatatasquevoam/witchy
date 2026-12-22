# Acalypha — Witchy (CBBE + BodySlide + Skyrim Together Reborn)

Estrutura separada em **dois mods independentes** para Skyrim Special Edition / AE e **Skyrim Together Reborn**:

## Estrutura do Repositório

### 1. `mod1_appearance_body/` — Acalypha: Aparência e Corpo (CBBE BodySlide)
- **Corpo oficial `CBBE Body Physics`** ajustado matematicamente às proporções da Acalypha original, com bake 3D completo UNP→CBBE (pele porcelana, tanquinho, coluna 3D, pés porcelana, antebraços e mãos escuras) e costuras `NeckSeam`/`WristSize`/`AnkleSize` fechadas.
- **Unhas longas de bruxa** enxertadas nas mãos CBBE (sem clipping em punho fechado e preservadas no Batch Build via `AcalyphaHandsNails.nif`).
- **BodySlide oficial (137 sliders):** `Acalypha - Body (CBBE).osp`, grupo `Acalypha Body` e preset `Acalypha - Original Proportions (CBBE)` registrado em todos os grupos vanilla CBBE e HDT-SMP.
- **Rosto (`stype=4`, zero crash no RaceMenu), 6 presets limpos (cabelo preto `0x202424`), 3 cabelos (+ Drape) com física Faster HDT-SMP e visibilidade universal no Skyrim Together Reborn** (`AcalyphaPeer168.dll` + `AcalyphaPeerAppearance.pex`, zero Dark Face Bug).

### 2. `items/` — Acalypha: Roupas, Cajado e Magias (`AcalyphaItems.esp`)
- Substitui o antigo `mod2_outfits_spells/` pelo pacote `items/` (`AcalyphaItems.esp`, `Docs/Acalypha Items.txt`, roupas, cajado e magias).
- 100% independente do Mod 1 para facilitar instalação e manutenção no MO2.
