# BN61 · Curvas de circuíto aberto en Gen4 · 12 dec 2026

**Resultado experimental offline.** Hai evidencia de seis bloques de tres polinomios cúbicos. Falta confirmar os puntos de cambio e a selección de curva no firmware. Non se xerou un perfil, unha imaxe nin un ficheiro de instalación. O ensaio non autoriza carga.

## Lectura

En 416 bytes, interpretar palabras de 16 bits little-endian desde cero. Para cada inicio en 62, 75, 88, 163, 177 e 190, ler tres cuartetos consecutivos para SOC alto, medio e baixo. A hipótese é V = a + bx + cx² + dx³, con x entre 0 e 1. O primeiro termo usa a palabra completa dividida por 2048. Para os seguintes, a mantisa de 11 bits con signo divídese por 512 e multiplícase por 2 elevado a un expoñente de 5 bits con signo. Os expoñentes están nos bits altos doutras palabras. Ver EXP e decode no [programa](ocv_segments.py). Os cortes 7 % e 50 % son decisións da proba. Este modelo é compatible coa idea xeral da [patente de Qualcomm](https://patents.google.com/patent/US9201119B2/en), que non especifica estas posicións.

Comparación exploratoria con QG, 41 puntos por curva do 10 ao 90 % a 25 °C. Erro absoluto en mV.

| Referencia | Rama | Inicio | Media | Máximo | Media intercambiando ramas |
|---|---|---:|---:|---:|---:|
| alium | V1 | 177 | 4.539 | 14.123 | 19.033 |
| alium | V2 | 75 | 5.663 | 18.904 | 21.699 |
| mlp | V1 | 177 | 4.211 | 13.575 | 23.617 |
| mlp | V2 | 75 | 4.961 | 10.255 | 26.254 |

A asignación de temperatura e rama é tentativa. Alium ten a mesma data de caracterización, MLP difire en catro días. Ambos se usaron ao explorar o modelo. O control con expoñentes locais empata en MLP V2 e empeora nos outros tres casos. A 0 °C Alium V2 chega a 25,973 mV de media central. En Alium os bloques 62 e 190 dan a mesma curva, o que impide xeneralizar a asignación. Nos doce Sony PDX203/206 os seis valores ao 100 % crecen coa serie de límites. Isto comproba a orde, non a tensión física. A recuantización comproba valores numéricos, non reconstrúe os 416 bytes. Hai ficheiros repetidos entre os 27 controis.

## Operación inversa sobre M703 ATL

O axuste independente de tres cúbicas produce saltos de −149,766 e −205,232 mV ao 7 % a 25 °C. A alternativa usa controis Bézier ordenados, redondeo e corrección da pendente mínima e das unións. Os 42 axustes completos (dúas ramas, tres temperaturas, sete cortes) son monótonos, cun salto máximo de 0,4578 mV. Ao omitir cada punto interior por quenda, mantendo 0 e 100 % como áncoras, o corte do 4 % dá medias centrais de 5,104 e 5,697 mV a 25 °C. V2 chega a 92,763 mV ao 1 %. Comparáronse os cortes sobre os mesmos datos. Non é unha validación independente nin unha marxe de erro da NOHON.

## Repetición

Python 3.10+ sen dependencias. Situar os ficheiros cos nomes indicados abaixo xunto ao programa. Para a URL de Git blob gardar o contido descodificado de base64. Conservar os finais de liña. Executar `python -B ocv_segments.py . > repeticion.json` e comparar os obxectos JSON co [rexistro de resultados e SHA-256](OCV-SEGMENTS-2026-12-12.json). En PowerShell 7.4+ a redirección nativa conserva os bytes. SHA-256 do programa `cc0c17490e87592070fdb483668742509e29762b9f10e02aa7db3c1cf06882ca`. SHA-256 do JSON local con finais de liña de Windows `7c2b62a12bcfd0784f385981f203b33c38216272ab304edecdc292a99058a974`.

## Pendentes

1. Obter exportacións onde cambie só unha curva ou un punto de corte e repetir cunha batería allea ao axuste. A suma qcom,checksum segue sen identificar.
2. Obter datos independentes da NOHON XM-X3 BN61 exacta, incluíndo OCV, capacidade, temperatura, resistencia e resposta temporal. A etiqueta de 4,45 V e a telemetría histórica non identifican a tensión física.
3. Antes de probar carga, contrastar a tensión da célula con fabricante ou laboratorio, documentar incerteza e verificar límites efectivos, six-pin, FFC e JEITA no destino. Segue vixente a [avaliación do proxecto](../BN61-Gen4-Assessment.md).

## Entradas

- [paired-alium-gen4-jun15.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/4f30ff4bf5c6f2c4ff58347cea083249f15ef721/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
- [paired-alium-qg-jun15.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/7455841d61dc4601b1c6f37deea90c881d785d72/arch/arm64/boot/dts/qcom/qg-batterydata-alium-3600mah.dtsi)
- [paired-mlp-gen4-sept24.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/1b0169fd008131dbc4c1c7fffb488ef269812602/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-mlp466076-3250mah.dtsi)
- [paired-mlp-qg-sept28.dtsi](https://api.github.com/repos/LineageOS/android_kernel_xiaomi_surya/git/blobs/30a355683891f1d7a8e01738a15706813a596299)
- [Goertek6100.dtsi](https://github.com/LineageOS/android_kernel_sony_sm8250/blob/13be394703f92866a699cd8e83b60ef03b4e8786/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-goertek-6100mah.dtsi)
- [J3S.dtsi](https://github.com/PocoF3Releases/kernel_xiaomi_sm8250/blob/e26284f541876a3f3f9611740db500f00c7f3aea/arch/arm64/boot/dts/vendor/qcom/fg-gen4-batterydata-alioth-sun-5000mah.dtsi)
- [Nabu.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_sm8150/blob/59220a048d04516e7fe1dfc094507930166a1e60/arch/arm64/boot/dts/qcom/xiaomi/overlay/common/battery/fg-gen4-batterydata-nabu-sunwoda-8720mah.dtsi)
- [M703.dtsi](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/5e0a8dada006832d3c0511fdc7903c68474cad87/arch/arm64/boot/dts/qcom/batterydata-M703-ATL-6000mah.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx203-tdk-4400mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx203-tdk-4400mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx203-tdk-4370mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx203-tdk-4370mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx203-tdk-4340mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx203-tdk-4340mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx203-tdk-4300mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx203-tdk-4300mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx203-tdk-4250mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx203-tdk-4250mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx203-tdk-4200mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx203-tdk-4200mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx206-tdk-4400mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx206-tdk-4400mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx206-tdk-4370mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx206-tdk-4370mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx206-tdk-4340mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx206-tdk-4340mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx206-tdk-4300mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx206-tdk-4300mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx206-tdk-4250mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx206-tdk-4250mv.dtsi)
- [controlled-pairs/fg-gen4-batterydata-pdx206-tdk-4200mv.dtsi](https://github.com/sonyxperiadev/kernel/blob/fc22b9b3cd047f42b7a01692a6e724a65164e919/arch/arm64/boot/dts/somc/fg-gen4-batterydata-pdx206-tdk-4200mv.dtsi)
- [controlled-pairs/alium-feb7.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/e12729bbaddde9e0d41f78b0f36c5a321875e043/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
- [controlled-pairs/alium-jun15.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/780330162348e550d0ba10d8d4745daf2b49e95c/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
- [controlled-pairs/alium-aug6.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/db9b28b0f7d2d4c2a89263e7e22a7b65381c8326/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
- [controlled-pairs/alium-sept24-before.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/c1732fc087dccd433c80ecf5fdf86fa9ce04bfb5/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
- [controlled-pairs/alium-sept24.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/bfeee3e32332d9f7bb31ae81a5fc43f6d3fc3c8f/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
- [controlled-pairs/alium-sept24-later.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/21aca2e848f6697311ad801176e4c4aa4ddc52c7/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
- [controlled-pairs/mlp-mar27.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/ec453551453b43bb7903ff9fa50534adc6905af6/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-mlp466076-3250mah.dtsi)
- [controlled-pairs/mlp-sept24.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/1b0169fd008131dbc4c1c7fffb488ef269812602/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-mlp466076-3250mah.dtsi)
- [controlled-pairs/alium-jeita-before.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/0947518c6292d02f8478e691a34ce877c5272a15/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
- [controlled-pairs/alium-jeita-after.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/170c190d0251b09293439a4591bb87873c48e997/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
- [controlled-pairs/alium-step-before.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/6c21ab563f51c441c6e1607017749aee040c7a8d/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
- [controlled-pairs/alium-step-after.dtsi](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/9f9a1050d8676339b98c31fd73117adeddf74c7a/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi)
