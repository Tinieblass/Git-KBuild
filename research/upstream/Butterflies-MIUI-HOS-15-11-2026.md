# Auditoría: Butterflies MIUI/HOS do 15/11/2026

Estado: investigación documental; **non é unha build nin unha release**.

## Telegram: evidencia directa

Grupo: [vanilla's hide out](https://t.me/vanillasecrettouch). Subcanles visibles no grupo:

- [yapping place](https://t.me/vanillasecrettouch/1)
- [AOSP KERNEL](https://t.me/vanillasecrettouch/6)
- [MIUI/HOS KERNEL (EXPERIMENTAL)](https://t.me/vanillasecrettouch/2424)
- [kernel notes and stuff](https://t.me/vanillasecrettouch/75)

A publicación MIUI/HOS do 15/11/2026 ofrece `butterflies-orchid_MIUI-HOS_15-11.zip` (26,4 MB), etiquetado `#EXPERIMENTAL #MIUI #HOS`. No mesmo día, AOSP publica `butterflies-sunflower_AOSP-CLO_15-11.zip` (26,4 MB), etiquetado `#STABLE #AOSP #CLO`. Son variantes distintas; o ZIP por si só non identifica a fonte nin o commit compilado.

No chat principal, o autor apunta a [rezadinosaurus/android_kernel_qcom_sm8250](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250) e avisa de *force push* e dunha base “close to stock”. A descrición distingue:
- `lineage-latte`: AOSP/CLO.
- `lineage-mocca`: MIUI/HOS.
- `lineage-base`: admite Clang e GCC; as outras ramas descríbense como GCC-only.

O HEAD actual observado de `lineage-mocca` é `b198d5fc1647d73687467281455f17db7ddf7ba8` (28/11/2026; cambio de configuración de thermal dimming). **Non é o SHA da build do 15/11**. As ramas actuais `lineage-mocca` e `lineage-latte` diverxen: mocca ten 53 commits non compartidos e queda 182 detrás de latte na comparación actual. Esa comparación non se debe aplicar retroactivamente ao ZIP do día 15.

## Notas e changelog

O subcanle [kernel notes and stuff](https://t.me/vanillasecrettouch/75) contén:
- Changelog do 06/08: merge de LineageOS SM8250 e do tag CLO `LA.UM.9.15.2.c29-01300-KAMORTA.QISI14c26.0`; Eva GCC bleeding-edge, FULL LTO, O2; uname falso 5.15; CASS, UCLAMP, ntsync, cambios de memoria/RCU, backports e optimizacións GCC. Tamén enumera cambios de GPU e parámetros de CPU: **non se portan nin se consideran seguros por aparecer no changelog**.
- Nota do 17/08: proxecto centrado en batería/QOL, próximo a LineageOS stock; soporte A13–A17; Eva GCC, FULL LTO, opción experimental de ntsync, perfil 5K, WireGuard, xxksu e NoMount; MIUI/HOS aínda experimental.
- Nota do 26/08: para MIUI/HOS, reverter dma-buf e os cambios de display dimming e engadir soporte para optimizacións de memoria en runtime de MIUI.

O post público atribuído ao autor para 15/11 di que actualizou xxksu e Eva GCC e fixo pequenos arranxos. Non hai no material visible comando de compilación completo, versión identificable do toolchain Eva, configuración usada, hash do ZIP nin SHA da source do artefacto.

## Comparación con Flash-Kernel

Rama obxectivo: [Tinieblass/Git-KBuild — Flash-Kernel](https://github.com/Tinieblass/Git-KBuild/tree/Flash-Kernel). HEAD observado na comparación: `f374e5aac9dbb63b942113b09e2563527ec607c6`.

O README desta rama fixa POCO F3 `alioth`, Linux 4.19.325, HyperOS 3/Android 16, KowSU/backslashxx, NoMount 2.2.0, perfil stock FMT/GY 4520 mAh e DTBO J3S Sun 5000 mAh separado. BN61 -6K segue reservada. A documentación di que os workflows existentes son de build/validación e que non deben producir publicacións; mantéñase esa fronteira.

Butterflies parte da familia LineageOS/CLO e ten unha variante MIUI/HOS propia. Flash-Kernel ten unha base Raikiri e integracións propias. Sen SHA do build Butterflies do 15/11, ZIP autenticado e comparación de árbores, non hai base segura para cherry-pick, merge ou substitución de source. **Non se trasladan cambios eléctricos, perfís Gen4, DTS/DTBO, undervolt, límites de carga nin valores de corrente/tensión.**

## Decisión e pasos que quedan

1. Manter a base e os perfís actuais de Flash-Kernel. A evidencia de Telegram abonda para documentar a separación de variantes, non para actualizar o kernel ao snapshot publicado o 15/11.
2. Non crear un perfil BN61 -6K nin reutilizar o payload J3S 5K. A valoración Gen4 existente indica que non hai conversión validada de QG a Gen4 nin payload auténtico da BN61.
3. Para reproducir a build 15/11 fan falta o ZIP orixinal e SHA-256, o commit completo da rama `lineage-mocca` compilado, versión/URL exacta de Eva GCC e os comandos/configuración MIUI.
4. Unha vez recibidos, comparar commits e DTS/DTBO/configuración fóra da rama estable; só integrar cambios non eléctricos despois dunha revisión de compatibilidade e validación de compilación.

Non se fixo compilación nin proba no teléfono. Este documento só rexistra evidencia e condicións de avance.


## Actualización da investigación e da compilación — 30/11/2026

- Na rama `lineage-mocca`, o último commit anterior ao 15/11 observado é [`abd144b185f864e4892adadc9fcdd585fe8e0b0e`](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/commit/abd144b185f864e4892adadc9fcdd585fe8e0b0e), do 14/11/2026 ás 14:12 UTC. É o mellor candidato temporal dispoñible, **non** evidencia de que ese fose o commit co que se xerou o ZIP MIUI/HOS publicado o 15/11.
- Ese snapshot non trae `arch/arm64/configs/vendor/xiaomi`, nin DTS de alioth baixo `arch/arm64/boot/dts/vendor/qcom`, nin `drivers/kernelsu`. - A listaxe de perfís Gen4 de `arch/arm64/boot/dts/vendor/qcom` tampouco contén un perfil 5000mAh nin un payload para alioth. O `kona_defconfig` revisado tampouco activa configuración Xiaomi/alioth. Non se pode substituír a fonte do workflow actual cun cambio simple de URL/SHA: antes hai que adaptar e verificar configuración alioth, device tree, KSU e empaquetado.
- O run equivocado [#68](https://github.com/Tinieblass/Git-KBuild/actions/runs/46463723078) usaba `Sayemx18/kernel_xiaomi_sm8250` commit `4d8105023e3d1474323f4118abc3b4ce6485070d` (10/09, `Raikiri-V1.7`) e quedou **cancelado**. Non xerou artefactos nin release.
- O commit [`60f44b6`](https://github.com/Tinieblass/Git-KBuild/commit/60f44b608a6f693c16acccdeb04434889ab307f2), na rama `Flash-Kernel`, corrixe unicamente as dúas continuacións de liña do `curl` de noroiSU. O run asociado cancelouse ao detectar que non usaba a base MIUI pedida.
- Non se alterou a base do kernel, DTS/DTBO nin ningún límite eléctrico. BN61 -6K segue reservada; non hai perfil nin artefacto -6K.

**Estado:** fonte e rama MIUI identificadas; commit exacto do ZIP, compatibilidade da source co builder de alioth e migración verificable aínda pendentes. Non iniciar outra compilación ata validar eses elementos.


## ZIP MIUI -5K inspeccionado, 30/11/2026

Ficheiro achegado: butterflies-orchid_MIUI-HOS_15-11-5k.zip.

- SHA-256 do ZIP: 36cb36f33e190c533944c8c08adf609e15f4b8740a762adec49440e134498b8c.
- AnyKernel declara alioth/aliothin e activa a variante 5K polo nome do ZIP; copia 5k/dtb e 5k/dtbo.img sobre os ficheiros normais. Este nome activa esa ruta.
- Image SHA-256: 1707388dbf7108d9a9b68c2a28847c589a671579ea1367713447d356b8835480. Release incorporado: 4.19.325-qti-kinoue64-g8ceb7724ea48; compilación 15/11/2026 21:10:40 WIB, Eva GCC 17.0.0 Bleeding Edge.
- O ZIP identifica a variante de batería como J3S Sun 5000mAh Gen4. 5k/dtb é byte por byte igual a dtb (SHA-256 ccd3a6d76834423dbaebafc32333916a28e26bb142240f8d2bb96366dec5103d); os DTBO son distintos. 5k/dtbo.img SHA-256 874738660aafd89065d0ed2922a801c05b2731b54124e1ab9e7fb0bd35664430; dtbo.img SHA-256 41da5f450b4a063307134fa364f946a1d6fa08db9f3cd3898a928ca385021378.
- A abreviatura g8ceb7724ea48 non resolve como commit accesible no repo público actual. O candidato pre-15/11 abd144b185f864e4892adadc9fcdd585fe8e0b0e segue sen ser autenticado como source do binario; a reescritura da rama fai que o HEAD presente tampouco reproduza o artefacto.
- O workflow de Flash-Kernel xa prevé descargar e verificar o APK noroiSU do release 2026.11.26-191506 (SHA-256 44ccbba1af441a9ec7909929fee260548f936f8aecd28d8fd7b2775b1f4f33ff) como manager opcional. O APK é userspace; non engade nin substitúe o driver KernelSU no kernel. O run #68 que o incluía cancelouse antes de xerar artefactos porque usaba a base Raikiri.
- Non se tocou o payload eléctrico J3S, o DTBO, nin o ZIP achegado. Non se fixo flash nin se publicou release. Non se pode afirmar unha recompilación actualizada de Butterflies ata recuperar e validar a source exacta, a configuración MIUI/alioth e o toolchain correspondente.


## ZIP de comprobación con noroiSU, 30/11/2026

Preparouse localmente unha copia do ZIP MIUI -5K achegado polo usuario e engadiuse na raíz o APK oficial noroiSU 2026.11.26. O APK é opcional e non se executa nin se instala desde AnyKernel; a instalación no teléfono non foi probada.

- O SHA-256 do APK (`44ccbba1af441a9ec7909929fee260548f936f8aecd28d8fd7b2775b1f4f33ff`) coincide co publicado no release oficial.
- O SHA-256 da copia resultante é `6d01b10695957e82ed628f13a4090579d7d6ded6c7ccab96ca068eac04c492f5`.
- Verificouse a integridade do ZIP, unicamente unha copia do APK, igualdade byte por byte dos 18 membros de entrada e igualdade dos hashes do Image e do DTBO 5K.
- É un empaquetado local do binario Butterflies do 15/11, non unha recompilación nin unha actualización do kernel. Non se publicou release nin se fixo flash.
- O workflow de empaquetado da rama xa copia o APK ao ZIP normal e ao ZIP 5K e verifica o seu hash (`flash-kernel-package.yml`, pasos de empaquetado/verificación). O build #68 non chegou a ese empaquetado porque a source Raikiri estaba equivocada.


## Contexto das imaxes de Telegram e conversas asociadas — 30/11/2026

- Na galería de Dreamweaver, a tarxeta/imaxe do 17/09 identifica o kernel qti-kinoue64 para alioth/aliothin e separa sunflower (AOSP/CLO) de orchid (MIUI/HOS). As capturas de sistema de agosto e novembro amosan a versión 4.19.325-kinoue64 e GCC 17/Eva; serven para identificar a familia e o toolchain, pero non conteñen comandos de compilación nin o SHA completo da source. O post de índice enlaza as notas, o changelog, as canles MIUI/AOSP e o repositorio actual.
- A captura do builder compartida no yapping place o 21/11 mostra o repositorio antigo `rezadinosaurus/butterflies_xiaomi_sm8250`, `lineage-latte`, `vendor/alioth_defconfig` e `master` como rama de KSU. Lida xunto coa conversa posterior, non se debe copiar como configuración actual: o 22/11 a imaxe e os comentarios confirman que ese repositorio quedara arquivado o 07/10; despois Reza enlaza o repositorio novo e aclara que `lineage-latte` é AOSP/CLO, `lineage-mocca` MIUI/HOS e `lineage-base` admite GCC e Clang.
- A conversa das notas de compilación recomenda `lineage-mocca` para MIUI/HOS e explica o sufixo `-5k` no nome do ZIP. Iso describe o fluxo e o selector do empaquetado; non demostra por si só que o snapshot do 15/11 se poida compilar co builder alioth de Flash-Kernel.
- A revisión visual inclúe as cinco imaxes de Dreamweaver e as dúas capturas do yapping place que resolven a selección de repo/rama. Outras imaxes multimedia non relacionadas co kernel non se usaron como evidencia.
- Comprobación adicional: o hash de versión que aparece no `Image` achegado, `g8ceb7724ea48`, devolve “No commit found” na API de commits do repositorio novo; a busca global de commits tampouco devolve coincidencias. Polo tanto, a imaxe do ZIP identifica o build, pero non permite reconstruír o commit nin a source exacta tras a reescritura da rama.

**Conclusión:** as capturas e as conversas concordan coa rama MIUI correcta (`lineage-mocca`) e coa source nova, mais tamén explican por que o formulario antigo non serve como receita. Sen recuperar o commit/hash correspondente ao binario e a súa configuración de build alioth, non hai actualización compilable que se poida verificar con seguridade.
