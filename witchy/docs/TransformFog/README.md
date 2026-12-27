# Transform Fog (Névoa de Transformação — Witchy v0.8.0)

O efeito elétrico antigo da transformação (`Aspect of the Witch`) foi substituído por uma **névoa sombria/roxa-escura densa** (`AcaQ_TransformFogFXS` + `AcaQ_TransformFogBurst`) feita para encobrir a troca de texturas, roupas e chifres.

## Como ajustar rápido no jogo (sem fechar o Skyrim)
Para alterar a **duração** da névoa ao vivo, abra o console (`~`) e digite:
```text
set AcaQ_TransformFogDuration to 2.5
```
*(Padrão: `1.9` segundos. Na transformação dramática do Ato I o script adiciona `+0.7s`.)*

## Como editar cor, densidade, tamanho e fade
1. Abra [`fog_config.json`](fog_config.json) em qualquer editor de texto.
2. Ajuste os valores desejados:
   - `membrane_color_rgb` / `edge_color_rgb`: cor `[R, G, B]` (0–255) da aura escura.
   - `particles.birth_rate`: densidade da névoa (ex.: `140` bem densa, `80` mais leve).
   - `particles.scale_start` / `particles.scale_end`: tamanho das nuvens de fumaça.
   - `particles.color_1_rgb`, `color_2_rgb`, `color_3_rgb` e `*_alpha`: paleta e opacidade da névoa.
   - `duration_seconds`: duração padrão da névoa.
   - `fill_texture` / `particle_texture`: textura `.dds` da fumaça (padrão vanilla: `Effects\SmokeInky01.dds`).
   - `burst.model`: NIF da explosão inicial de névoa (padrão vanilla: `Magic\ExplosionIlusionDark01.nif`, com `force=0`, `damage=0`, sem empurrão e sem decal).
3. Rode na pasta `Docs/TransformFog` (ou `witchy/docs/TransformFog`):
   ```powershell
   python apply_fog_config.py
   ```
   O script atualiza automaticamente `EFSH 0x06000880`, `EXPL 0x06000881` e `GLOB 0x06000882` dentro de `AcalyphaWitchQuest.esp`.
