# Acalypha — Witchy (CBBE + BodySlide + Skyrim Together Reborn)

Estrutura separada em **dois mods 100% independentes** para facilitar o debugging e permitir **Batch Build** completo no **BodySlide / Outfit Studio** sobre **CBBE Body Physics** + **Faster HDT-SMP**.

## Estrutura do Repositório

### 1. `mod1_appearance_body/` — Acalypha: Aparência e Corpo (CBBE BodySlide)
- **Corpo oficial CBBE Body Physics** (`femalebody_0/1.nif`, `femalehands_0/1.nif`, `femalefeet_0/1.nif`) com texturas porcelana alinhadas à UV do CBBE (zero distorção de UV e zero costura no pescoço/pulsos).
- **BodySlide oficial (137 sliders):** `SliderSets/Acalypha - Body (CBBE).osp`, `SliderGroups/Acalypha Body.xml` e `SliderPresets/Acalypha - Original Proportions (CBBE).xml`.
- **Rosto, Olhos, Sobrancelhas, 6 Presets RaceMenu, `Acalypha_Sculpt.nif` corrigido e 3 Cabelos (+ Drape) com física Faster HDT-SMP** (`Hair1..3.xml` e `Drape1..3.xml` com shapes `hairHL`).
- **Visibilidade Universal no Skyrim Together Reborn:** `AcalyphaPeer168.dll` no núcleo (`00_Core`) + `AcalyphaPeerAppearance.pex` corrigido para exibir qualquer jogador usando os presets da Acalypha (atalho **Shift + F8**).

### 2. `mod2_outfits_spells/` — Acalypha: Roupas, Cajado e Magias (CBBE BodySlide)
- **Totalmente independente do Mod 1** (pode ser ativado/desativado separadamente no MO2 para testes).
- Todas as peças modulares com física **Faster HDT-SMP** intacta (capas, mantos, saias, plumas, capuz) e corpo embutido atualizado para `CBBE Body Physics`.
- **BodySlide completo para todas as 13 peças ajustáveis:** `SliderSets/Acalypha - Outfits (CBBE BodySlide).osp` + `ShapeData/AcalyphaOutfits/*.nif` e `*.osd` + `SliderGroups/Acalypha Outfits.xml`.
- Inclui `AcalyphaGear.esp`, Cajado Sombrio, Livro das Sombras e as 3 magias da Acalypha.

## Como usar no MO2 + BodySlide
1. Instale ambos os ZIPs no MO2 (desative versões anteriores).
2. Mantenha `AcalyphaAppearance.esp` acima de `AcalyphaGear.esp` nos dois PCs do co-op.
3. No **BodySlide**:
   - Filtre pelo grupo **`Acalypha Body`** e/ou **`Acalypha Outfits`**.
   - Selecione o preset **`Acalypha - Original Proportions (CBBE)`** (ou qualquer preset CBBE seu) e clique em **Batch Build** para ajustar proporções ou corrigir qualquer clipping.
