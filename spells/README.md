# Mod 3 — Acalypha Spells & Staff (`AcalyphaSpells.esp`)

Módulo **100% standalone** (não depende do Mod 1 nem do Mod 2) contendo as 3 magias da Acalypha com os efeitos de gravidade corrigidos da branch `princess` (**`AcalyphaGravityEffect.pex`**) e o cajado encantado **`Skull of the Ominous King`**.

## Conteúdo (4 receitas na Mesa de Curtimento — 1 Leather Strip cada)
- **`Spell tome: Umbral`** → ensina **Prismatic Beam**
- **`Spell tome: Ominousness`** → ensina **Stranglehold** *(efeito de gravidade corrigido via `AcalyphaGravityEffect.pex` — ergue e mantém o alvo à frente do conjurador)*
- **`Spell tome: Ragnarök`** → ensina **Umbral Mass** *(efeito de gravidade corrigido via `AcalyphaGravityEffect.pex` — puxa o alvo para a esfera fixa mesmo parado)*
- **`Skull of the Ominous King`** → cajado encantado com **Prismatic Beam**

## Instalação no MO2
1. Instale o ZIP do **Mod 3 (`Acalypha - 3. Spells & Staff`)** diretamente no MO2.
2. Requer **SKSE64** (com scripts da mesma versão do jogo).
3. No **Skyrim Together Reborn**, use os mesmos arquivos e a mesma ordem de plugins nos dois PCs.

## Manutenção
- Na raiz do repositório, execute `python spells/build.py` para reconstruir `spells/data/AcalyphaSpells.esp` a partir de `spells/records.json`.
- O código-fonte Papyrus está em `spells/source/scripts/AcalyphaGravityEffect.psc`.
