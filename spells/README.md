# Mod 3 — Acalypha Spells & Staff (`AcalyphaSpells.esp`)

Módulo **100% standalone** (não depende do Mod 1 nem do Mod 2) contendo as 3 magias da Acalypha corrigidas para Skyrim SE/AE (`v0.4.1-husband`) e o cajado encantado **`Skull of the Ominous King`**.

## Conteúdo (4 receitas na Mesa de Curtimento — 1 Leather Strip cada)
- **`Spell tome: Umbral`** → ensina **Prismatic Beam** *(dano escalável 10 → 200 via `FLST 0x0300C8C7`, carga instantânea)*
- **`Spell tome: Ominousness`** → ensina **Stranglehold** *(`_knm_aca_magic_darkforce_script` via `MoveTo` + `PushActorAway` contínuo, `SV3_Push = -6.5`, `SV3_DangleZ = 256.0`, carga `1.0s` — ergue e levita o alvo à frente do conjurador)*
- **`Spell tome: Ragnarök`** → ensina **Umbral Mass** *(`_knm_aca_magic_um_script` + orbe fixo sem gravidade `miscitem_ilmaasi_umbralorb.nif`, `SV3_Height = 190.0`, `SV3_MinDist = 0.0`, `SV3_PushForce = -7.0`, `area = 8`, carga `1.0s` — invoca o orbe sombrio flutuante e puxa alvos imediatamente para cima)*
- **`Skull of the Ominous King`** → cajado encantado com **Prismatic Beam**

## Instalação no MO2
1. Instale o ZIP do **Mod 3 (`Acalypha - 3. Spells & Staff`)** diretamente no MO2.
2. Requer **SKSE64** (com scripts da mesma versão do jogo).
3. No **Skyrim Together Reborn**, use os mesmos arquivos e a mesma ordem de plugins nos dois PCs.

## Manutenção
- Na raiz do repositório, execute `python spells/build.py` para reconstruir `spells/data/AcalyphaSpells.esp` a partir de `spells/records.json`.
