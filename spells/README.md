# Stranglehold e Umbral Mass

O patch `AcalyphaSpells.esp` altera só os dois efeitos de gravidade de
`AcalyphaItems.esp`. As magias aprendidas, os tomos, o dano, a duração e o
tempo de carga continuam iguais. Cada magia afeta um alvo por lançamento.

## Instalação no MO2

1. Mantenha o mod `items` instalado e use o SKSE com os scripts da mesma versão.
2. Instale o conteúdo de `spells/data` como um mod separado. Ao criar um ZIP,
   coloque `AcalyphaSpells.esp` e a pasta `scripts` na raiz.
3. Ative `AcalyphaSpells.esp` depois de `AcalyphaItems.esp`. No Skyrim Together,
   use os mesmos arquivos e a mesma ordem nos dois PCs.

Teste primeiro em um save separado, em campo aberto, contra um bandido a pé.
**Stranglehold** deve erguer o alvo e mantê-lo à frente de quem lançou a magia.
**Umbral Mass** deve puxar o alvo atingido em direção a uma esfera fixa,
mesmo que ele esteja parado. Alvos imunes ao empurrão continuam protegidos.

## Manutenção

Na raiz do repositório, execute `python spells/build.py` para gerar o patch
a partir de `records.json`. O script Papyrus está em
`source/scripts/AcalyphaGravityEffect.psc`. Se editar esse arquivo, recompile-o
com os scripts do SKSE e atualize `data/scripts/AcalyphaGravityEffect.pex`.
