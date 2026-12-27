# Witchy — Acalypha All-in-One (`v0.8.0`)

Adaptação jogável da follower **Acalypha** para **Skyrim Special Edition / Anniversary Edition** (`1.7.104` Steam / `SKSE64 2.3.1`), em **pacote único FOMOD** (`witchy/`) com corpo **UNP / BHUNP 4K nativo** e sincronização completa no **Skyrim Together Reborn `1.8.4`** **sem precisar de `AcalyphaPeer168.dll`**. O mod **Hunger** fica separado na pasta `hungry/` (standalone).

---

## Principais novidades da `v0.8.0`

- **Bug #1 (`Royal outfit` sem marca preta nas costas):** `WWTorso_0/1.nif` tiveram a malha de pele embutida (`BodyFemaleBigCompleteBody`) removida e as peças de roupa movidas para o **Slot `52`**, permitindo que a pele real (`Slot 32`) apareça naturalmente (lisa pré-ritual, cicatrizes pálidas pós-ritual humano, marca preta na Forma de Bruxa).
- **Bug #2 (Tom de pele unificado cabeça/pescoço/corpo/mãos/pés):** `ApplyNativeSkinTone()` sincroniza `NiOverride` `Key=7` (`ShaderTintColor`) com o mesmo RGB exato da cabeça no corpo, mãos e pés (zero chamadas a `PO3_SKSEFunctions.SetSkinColor()`).
- **Bug #3 (Chifres exclusivos da Forma de Bruxa):** chifres removidos de **todas** as 4 roupas (`Shearling`, `Shearling hoodless`, `Witch's outfit`, `Witch's outfit unshod`) e movidos para `AcaQ_WitchHorns_ARMO` (Slot `51`), equipado automaticamente somente enquanto *Aspect of the Witch* estiver ativo.
- **Bug #4 (Zero frames pelada ao destransformar):** vampiro equipa `Royal outfit` **antes** de remover as roupas de bruxa; humano não-vampiro restaura a roupa anterior **antes** de remover as roupas de bruxa.
- **Bug #5 (Sem manchas roxas aleatórias no rosto humano):** `EnsureCleanHumanHeadTexture()` trava `AcaPl_HumanHeadTex` (`0x030008B7`) sempre que o rosto humano estiver ativo fora da Forma de Bruxa.
- **Névoa sombria editável (`Docs/TransformFog`):** substitui o efeito de choque elétrico por névoa roxo-escura densa (`AcaQ_TransformFogFXS` + `AcaQ_TransformFogBurst`). Duração ajustável no console (`set AcaQ_TransformFogDuration to 2.5`) e cor/densidade/fade editáveis em [`witchy/docs/TransformFog/fog_config.json`](witchy/docs/TransformFog/fog_config.json) + `python apply_fog_config.py`.
- **Multiplayer STR `1.8.4` reformulado (zero `AcalyphaPeer168.dll`):**
  - Estados (`Human`, `Vampire`, `Witch`), chifres e peças de corpo (`Slot 32/33/37`) sincronizados via `ARMO`s Non-Playable nativos do STR (incluindo 3 beacons invisíveis no Slot `61`).
  - `AcalyphaPeerAppearance` reescrito 100% em Papyrus + `NiOverride` (`skee64.dll`), sem `QueueNiNodeUpdate()` em proxies remotos — sincroniza rosto, olhos (azul rúnico brilhante / vermelho vampiro / humano), tom de pele e cabelo preto `#000000` sem acionar o Smart App Control (`000011C7`).
  - `Shift+F8` força atualização e exibe o estado detectado do outro jogador.

---

## Requisitos
- **Skyrim SE/AE** `1.7.104` (Steam)
- **SKSE64** `2.3.1`
- **SkyUI**, **XPMSSE**, **RaceMenu** (`skee64.dll` obrigatório para sincronia visual), **FSMP - Faster HDT-SMP**, **BHUNP**
- **Skyrim Together Reborn** `1.8.4` *(para co-op)*

## Ordem de carga no MO2
1. `AcalyphaAppearance.esp`
2. `AcalyphaItems.esp`
3. `AcalyphaSpells.esp`
4. `AcalyphaWitchQuest.esp`
5. *(Separado/opcional)* `Hunger.esp` (`hungry/`)
