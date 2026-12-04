# BN61 / alioth Gen4 battery-profile research

## Recovered source files

1. **M703 ATL 6000 mAh QG model**
   - Snapshot: `M703-ATL-6000mah.dtsi`
   - Upstream: https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/21aca2e848f6697311ad801176e4c4aa4ddc52c7/arch/arm64/boot/dts/qcom/batterydata-M703-ATL-6000mah.dtsi
   - Blob SHA: `03bbe29811956896b42bbef75a5edad28b99c48d`
   - This is a Qualcomm **QG** profile, not an alioth Gen4 profile.
   - Includes FCC-vs-temperature, OCV `pc-temp-v1/v2`, impedance `pc-temp-z1..z6`, and `pc-temp-y1..y6` LUTs.
   - Header metadata includes 4.45 V max, 4.48 V FFC max, 100 kOhm battery ID, beta 4250, and QG profile version 100. Its battery type is `m703-atl-6000mah`; do not assume this proves the exact Nohon BN61 replacement cell has identical chemistry or characterization.

2. **Alioth J3S Sun 5000 mAh Gen4 reference**
   - Snapshot: `alioth-J3S-Sun-5000mah.dtsi`
   - Upstream: https://github.com/PocoF3Releases/kernel_xiaomi_sm8250/blob/e26284f541876a3f3f9611740db500f00c7f3aea/arch/arm64/boot/dts/vendor/qcom/fg-gen4-batterydata-alioth-sun-5000mah.dtsi
   - Blob SHA: `d95cfc436fd4667d106bd03de6150bf3faf5ca57`
   - Gen4 profile revision 24, 5000 mAh, 4.48 V max, PM855GUI 1.0.0.14, checksum 0xBE8D.
   - Its `qcom,fg-profile-data` contains exactly 416 bytes.

3. **Alioth Gen4 driver reference**
   - Upstream: https://github.com/PocoF3Releases/kernel_xiaomi_sm8250/blob/e26284f541876a3f3f9611740db500f00c7f3aea/drivers/power/supply/qcom/qpnp-fg-gen4.c
   - Driver defines `PROFILE_LEN = 416`, rejects any other length, copies the bytes as an opaque profile payload, and separately parses metadata such as nominal capacity, thermistor coefficients, and rslow coefficients.
   - The driver does not provide a QG-LUT-to-Gen4 profile conversion routine.


### Battery-ID limitation

The previously recorded approximately 100.5 kΩ measurement is consistent with a nominal 100 kΩ battery-ID profile, but it does not prove the BN61 cell identity. The Surya QG selection path documented in the source checks the authenticated DS28E16 page-0 identifier (`61` versus `57`) to choose between the M703 6000 mAh and 5160 mAh variants. A 100 kΩ resistor is not equivalent to that authenticated identifier. Unless the exact Nohon pack is shown to expose the same authenticated page value, M703 remains a relevant 6000 mAh reference, not a confirmed electrical match for that pack.

## Extracted QG data inventory

The M703 source was parsed and all **16 LUTs / 4323 scalar entries** passed row/column dimension checks. The normalized long-form dataset is `M703-ATL-6000mah-LUTs.csv`; the extractor can regenerate per-table CSV files.

| LUT | Rows | Columns | Values |
|---|---:|---:|---:|
| `fcc1-temp-lut` | 1 | 5 | 5 |
| `fcc2-temp-lut` | 1 | 6 | 6 |
| `pc-temp-v1-lut` | 56 | 5 | 280 |
| `pc-temp-v2-lut` | 56 | 6 | 336 |
| `pc-temp-z1-lut` | 56 | 5 | 280 |
| `pc-temp-z2-lut` | 56 | 5 | 280 |
| `pc-temp-z3-lut` | 56 | 5 | 280 |
| `pc-temp-z4-lut` | 56 | 5 | 280 |
| `pc-temp-z5-lut` | 56 | 5 | 280 |
| `pc-temp-z6-lut` | 56 | 5 | 280 |
| `pc-temp-y1-lut` | 56 | 6 | 336 |
| `pc-temp-y2-lut` | 56 | 6 | 336 |
| `pc-temp-y3-lut` | 56 | 6 | 336 |
| `pc-temp-y4-lut` | 56 | 6 | 336 |
| `pc-temp-y5-lut` | 56 | 6 | 336 |
| `pc-temp-y6-lut` | 56 | 6 | 336 |

## Critical device-variant distinction: POCO X3 India (SJGINXM) versus POCO X3 NFC Global

The 6000 mAh POCO X3 India variant and the 5160 mAh POCO X3 NFC Global variant must not be conflated:

- POCO's own community codename list identifies POCO X3 NFC as `surya` and the India-only POCO X3 as `karna`: https://c.po.co/global/post/26914
- Xiaomi's official POCO X3 NFC specification gives 5160 mAh typical, while its Bangladesh product page identifies a separate “POCO X3 6000mAh Edition”: https://www.mi.com/es/poco-x3-nfc/specs/, https://www.mi.com/bd/poco-x3/. The model pages support separating the product families; the official India `SJGINXM` firmware audit in this repository independently identifies the 6000 mAh M703 ATL QG dataset. Neither fact establishes the battery part in every handset or maps it to BN61.
- The NOHON-branded BN61 listing is hosted on Prom.ua and identifies a local seller/contact. It claims 5850 mAh, 22.6 Wh, 3.87 V discharge voltage and 4.45 V charge voltage; it also says some POCO X3 variants may contain BN57 or BN61 and advises matching the old pack marking. Its “Nohon International” maker and “Original” quality fields are seller claims, not independently authenticated manufacturer evidence: https://nohon.com.ua/ua/p2390077415-akkumulyator-dlya-telefona.html. Targeted searches of official NOHON domains surfaced broad catalogs/company material but no BN61-specific technical sheet; this is a bounded search, not proof that no such document exists: https://en.nohon.cn/Company.html.
- The India firmware is distributed as `surya_in_global` / `SURYAINGlobal`, build `V13.0.1.0.SJGINXM`; LineageOS lists this as the India variant separately from Global/EEA surya: https://lineageos.github.io/lineage_wiki/devices/surya/install/

The nomenclature is inconsistent across communities and shared source trees: some device lists call the India model `karna`, while the unified kernel/firmware source uses `surya_in_global`. For firmware selection, use the exact region/build identifier `SJGINXM`, not a codename guess.

The previously audited XBL package `V12.5.8.0.RJGMIXM` was the Global NFC firmware, not the India 6000 mAh build. Its negative result (no `BATTERY.PROVISION` among the extracted RAW sections) must not be generalized to the India firmware. The M703 ATL 6000 mAh QG profile is verified as a reference in the official India 6000 mAh firmware and remains a research lead for the user's similarly rated BN61 replacement. Its DS28E16 selector token `61` and capacity do not establish that this aftermarket cell is electrically identical, or that a handset model/codename determines whether its installed pack is BN61.

A new reproducible audit now targets the official India fastboot ROM `V13.0.1.0.SJGINXM`, expected MD5 `15727cb7de21880a9f0ff788f1e4a035`. It extracts only boot-chain images from the verified archive and inspects XBL/UEFI RAW records without publishing proprietary binaries. Workflow: `.github/workflows/audit-surya-india-fastboot.yml`.

## BN61 data currently known

- User-supplied pack label/specification: NOHON BN61, 5850 mAh rated / 6000 mAh typical, 3.87 V nominal, 4.45 V stated charge limit. The Prom.ua seller listing separately claims 5850 mAh, 3.87 V and 4.45 V. No first-party BN61 technical sheet or independent electrical characterization has been located.
- A third-party mirror of a NOHON replacement-battery manual lists BN61 for the regular POCO X3 (6000 mAh), BN57 for POCO X3 NFC / X3 Pro (5160 mAh), and BM4Y for POCO F3 (4520 mAh). The same mirror gives BN61 values of 3.87 V nominal, 4.45 V stated charge limit, 6000 mAh typical and 5850 mAh rated. Treat these as product-level claims from a secondary mirror, not lot-authenticated cell data: https://manuals.plus/ae/1005005950829288.
- Xiaomi's EU Declaration for POCO X3 Pro model M2102J20SG lists BN57, 3.87 V and 5060 mAh; POCO's official page gives 5160 mAh typical. Some aftermarket listings cross-list BN61 as compatible with X3 Pro, but this does not change the OEM designation or establish electrical compatibility: https://miuiturkiye.net/wp-content/uploads/2022/09/poco-x3-pro.pdf, https://www.po.co/global/product/poco-x3-pro/specs/.
- Prior project notes specify a nominal target of 5850 mAh and an observed battery-ID resistance around 100.5 kOhm. This is not enough to identify cell chemistry or reconstruct dynamic response.
- The M703 file supplies OCV, six impedance tables and temperature-dependent capacity data for a QG profile selected by authenticated DS28E16 page-0 identifier `61`. That authenticated token is not established by the printed aftermarket part name `BN61` or by a 100 kOhm-class resistance measurement. The M703 LUTs are a 6 Ah comparison lead only; they are not a Gen4 conversion source.
- The manual and M703 donor provide useful screening values and a comparison target. Neither provides BN61-specific OCV-vs-SOC, DCIR-vs-SOC/temperature, charge-acceptance curves, verified NTC/ID mapping, or a PM855GUI-generated 416-byte payload for the exact pack/lot.



## Additional source cross-checks

- The M703 numeric LUT arrays were compared against copies in `stormbreaker-project/kernel_xiaomi_surya`, `rd-stuffs/msm-4.14`, and `xiaomi-surya-devs/kernel_xiaomi_surya`. All four copies have identical numeric LUT values; comments and formatting differ.
- The QG selection code in [stormbreaker-project/qpnp-qg.c](https://github.com/stormbreaker-project/kernel_xiaomi_surya/blob/07843c4a74f3fde3df48b941091ce41141fe886d/drivers/power/supply/qcom/qpnp-qg.c) selects `m703-atl-6000mah` when authenticated battery-page bytes 3 and 4 are `61`, and the 5160 mAh M703 profile for `57`. This associates the QG model with battery identifier `61`; it is not proof that every third-party BN61 replacement cell uses the same cell construction or response.
- The J3S reference's [PM855GUI BATTERY.PROVISION2 export](https://github.com/Project-Aloha/mu_aloha_platforms/blob/ecac086b16e8f406e1629913e0f9ab9a7f6bb9d8/Platforms/KonaPkg/Device/xiaomi-umi/Binaries/RawFiles/BATTERY.PROVISION2) identifies PM855GUI 1.0.0.14, profile revision 24, 5000 mAh, 100 kOhm ID, and checksum `BE8D`. Its text register map contains 414 bytes; those match the first 414 bytes of the J3S DTSI's 416-byte payload exactly, with the final two DTSI bytes `00 00`. The checksum matches in both files.
- This PM855GUI export is a known-good format reference only. No public PM855GUI converter or QG-LUT-to-Gen4 conversion routine was located. The Gen4 driver itself only validates the 416-byte length and copies the payload.

## Engineering conclusion

The M703 ATL QG LUTs are now confirmed as the source profile selected for authenticated battery identifier `61`. The user's previously recorded BN61 battery ID of approximately 100.5 kOhm also falls within the 100 kOhm profile's ±15% matching range. This makes M703 the correct recovered QG reference for the BN61 identifier, while still not proving that every third-party Nohon replacement has identical cell chemistry or dynamic response. The J3S 416-byte Gen4 payload is a format/reference example, not a conversion template. The 416-byte block is a PM855GUI-generated Gen4 model. The J3S provision export demonstrates the 414-byte register map that feeds the DTSI payload, but no public PM855GUI generator or documented mapping from the QG OCV/Z/Y tables to those Gen4 registers was found. Changing only nominal capacity, the checksum, or a few header bytes would not produce a validated BN61 profile.

Do not generate or ship a BN61 Gen4 profile/DTBO/flashable ZIP until a BN61-specific characterization or a legitimately generated PM855GUI profile exists and passes independent validation. Keep `-6K` reserved. The stock and J3S profiles remain separate.

## Reproducible QG LUT extraction

Run:

```sh
python3 tools/extract_qg_battery_luts.py research/battery/M703-ATL-6000mah.dtsi /tmp/m703-qg-luts
```

This emits CSV files for each available QG LUT and verifies the declared row/column dimensions. It intentionally does not emit a Gen4 profile.


## Direct alioth source comparison: BM4Y identity verified, Gen4 mapping unresolved

Pinned alioth kernel/device-source snapshot: [LineageOS/android_kernel_xiaomi_sm8250 at 6b34d24765327d746074c8e53b5ad0d24a51acc7](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/tree/6b34d24765327d746074c8e53b5ad0d24a51acc7).

Its [alioth device tree](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/alioth-sm8250.dtsi) includes two PM855B Gen4 profiles in the compiled battery-data node: [K11A FMT 4520 mAh](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/fg-gen4-batterydata-alioth-FMT-4520mah.dtsi) (Git blob SHA `851c0ca746414df679aecc1a29fd1a38532e2b27`) and [K11A GY 4520 mAh](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/fg-gen4-batterydata-alioth-GY-4520mah.dtsi) (Git blob SHA `db9a39dc9759178fdbe445badd1b72584f497e36`). The source names these profiles `K11A_FMT_4520mah` and `K11A_GY_4520mah`; neither DTSI names the profile `BM4Y`.

Xiaomi's official [EU Declaration of Conformity for POCO F3 model M2012K11AG](https://i02.appmifile.com/683_updatepdf_in/30/03/2021/3a9cba39fbea3b8d7dc261a1d9e20d2f.pdf), linked from its [compliance page](https://www.mi.com/global/certification/compliance/), lists battery model `BM4Y`, Li-ion, 3.87 V and 4420 mAh. POCO's [F3 specification page](https://www.po.co/global/poco-f3/specs/) gives 4520 mAh typical. These are the manufacturer's rated/power value and typical capacity respectively; they confirm BM4Y as a POCO F3 battery model. They do **not** map BM4Y to either the K11A FMT or GY Gen4 payload. The precise kernel-profile-to-pack mapping remains unresolved.

| Source profile | Gauge format and capacity | Battery ID / thermistor metadata | Voltage fields in that source |
|---|---|---|---|
| Xiaomi BM4Y battery for POCO F3 (M2012K11AG) | Official DoC lists Li-ion, 3.87 V, 4420 mAh; POCO lists 4520 mAh typical; no QG/Gen4 payload in those documents | DoC does not state battery ID or thermistor coefficients | DoC does not state cell charge-termination voltage |
| M703 ATL 6000 mAh, Surya | QG LUT model, not Gen4; FCC tables give about 5955–5956 mAh at 25 °C | 100 kΩ; beta 4250; selected by authenticated DS28E16 page-0 identifier `61` | Profile max 4.45 V; separate FFC/JEITA entries reach 4.48 V |
| Alioth K11A FMT / GY | Two separate 416-byte PM855GUI Gen4 profiles, each 4520 mAh | Both 100 kΩ; beta 4250; same thermistor coefficient set | Profile max 4.46 V; JEITA float ranges include 4.45/4.46 V; source also has FFC CC/CV thresholds of 4.47 V (FMT) and 4.48 V (GY) |
| Alioth J3S Sun | PM855GUI Gen4 reference, 416 bytes, 5000 mAh, checksum `0xBE8D` | 100 kΩ; beta 4250; same thermistor coefficient set | Profile max 4.48 V |

### Project 113 / E404 source cross-check

The archived E404 kernel source contains [`fg-gen4-batterydata-alioth-sun-5000mah.dtsi`](https://github.com/kvsnr113/xiaomi_sm8250_kernel/blob/main/arch/arm64/boot/dts/vendor/qcom/fg-gen4-batterydata-alioth-sun-5000mah.dtsi). Git blob SHA `d95cfc436fd4667d106bd03de6150bf3faf5ca57` is identical to the pinned J3S Sun 5000 mAh reference above. The recovered header says profile revision 24, `j3ssun_5000mah`, PM855GUI 1.0.0.14, checksum `0xBE8D`, 416-byte payload, `mi,six-pin-battery`, 100 kΩ battery ID, 5000 mAh and 4.48 V profile maximum. The R12 E404 release note advertises a 5000 mAh Alioth profile, so this is a strong source candidate for that feature; no release-to-source commit or exact ZIP build manifest has been tied to it.

This gives us a concrete six-pin Gen4 comparison profile, but it is a 5 Ah J3S Sun pack, not the NOHON BN61. Its 4.48 V maximum also exceeds the NOHON manual's stated 4.45 V limit, and its 6 A fast-charge-current setting is not transferable. The six-pin flag does not document the user's FFC pin mapping. Do not copy this profile or its payload into the BN61 target.

The shared 100 kΩ ID and thermistor metadata do not make the profiles interchangeable. The FMT and GY Gen4 byte arrays differ at 285 of 416 byte positions despite their shared 4520 mAh capacity, battery-ID value, and thermistor coefficient set. Byte differences are measured directly from the pinned source arrays; they do not decode the payload semantics. J3S also remains a format reference, not BN61 characterization.

For the alioth charger node, the same source sets `qcom,fv-max-uv = <4460000>` and `qcom,non-fcc-fv-max-uv = <4450000>`. These are observations about that alioth configuration, not authorization to raise the BN61 limit. The M703 QG source itself has a 4.45 V profile maximum alongside higher FFC/JEITA entries; those higher entries must not be copied into a BN61 profile based on capacity or ID alone.

### QG ↔ Gen4 Rosetta feasibility

A read-only bridge is feasible as a research tool; a profile-generating converter is not established by the available sources.

1. **QG ingest:** the existing `tools/extract_qg_battery_luts.py` extracts named LUTs and checks their declared dimensions. A common representation can preserve source hash, table name, axes, raw values and units. Keep unknown Z/Y units explicitly unknown.
2. **Gen4 ingest:** parse the visible metadata and preserve the exact 416-byte `qcom,fg-profile-data` payload with its hash. The pinned [Gen4 driver](https://github.com/PocoF3Releases/kernel_xiaomi_sm8250/blob/e26284f541876a3f3f9611740db500f00c7f3aea/drivers/power/supply/qcom/qpnp-fg-gen4.c) validates the length and copies the payload as bytes; its source does not document a QG-table decoder or converter.
3. **Comparison:** compare only explicit shared fields (capacity, voltage limits, battery-ID resistance, thermistor metadata) and label mismatches. Do not fill absent Gen4 fields by copying QG values, or infer QG LUTs from an opaque Gen4 payload.
4. **Conversion gate:** QG→Gen4 needs an authoritative mapping or documented PM855GUI generation workflow plus characterization for the exact cell. Gen4→QG needs a documented payload decoder and verified semantics. No such validated bidirectional path has been found.

Any first Rosetta output should be normalized CSV/JSON for offline inspection only, with `gen4_profile_emitted=false` and `safe_to_flash=false`. It can help compare references and expose missing BN61 measurements; it cannot make a donor profile represent BN61.

### Transformation decision

There is still no validated transformation from the M703 QG OCV/FCC/Z/Y tables to the PM855B Gen4 416-byte profile. QG and Gen4 use different profile formats; the alioth Gen4 driver loads the profile body as opaque bytes. Even two alioth profiles with the same stated capacity and nominal ID have substantially different payloads. Therefore no `-6K` Gen4 block, DTBO, or kernel profile is generated from M703, FMT/GY, or J3S. The safe next input is an authentic BN61-specific Gen4/PM855GUI export or a documented Qualcomm characterization workflow and measurements for the exact pack.



## Additional 5800 mAh Gen4 reference: ASUS C11P1901 / ZS660KL

A public ASUS kernel tree contains [`fg-gen4-batterydata-5800mah_4p35V.dtsi`](https://github.com/AOSiP-Devices/kernel_asus_I001/blob/78a648c20d065ab1285bc9a205cd6f58d4aaea50/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-5800mah_4p35V.dtsi), and its [ZS660KL overlay includes it](https://github.com/AOSiP-Devices/kernel_asus_I001/blob/78a648c20d065ab1285bc9a205cd6f58d4aaea50/arch/arm64/boot/dts/qcom/zs660kl-er1-asus-overlay.dts). The profile is corroborated by an identical Git blob in [Kirisakura_Yoda](https://github.com/freak07/Kirisakura_Yoda/blob/1a5c0de543309c813f01a9ab6cedeb92a1142459/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-5800mah_4p35V.dtsi).

- Git blob SHA-1: `dd45f64ecc2d06945798ce4d737d768c2c37ce1f`.
- Profile payload: 416 bytes; SHA-256 `f8bbfa46f2587c9f25fea3e058b0c3e08619131bad8070a66459dc93ab442e66`.
- Metadata: PM855GUI 1.0.0.13, profile revision 24, nominal capacity 5800 mAh, battery type `c11p1901_5800mah_apr29th2019_4p35v`, battery ID 51 kΩ, checksum `0x468F`; the profile DTSI does not set `mi,six-pin-battery`.
- The source names the file/type as 4.35 V, while `qcom,max-voltage-uv` is 4.36 V and `qcom,fg-cc-cv-threshold-mv` is 4.38 V. These are distinct source fields and are not a BN61 charge-voltage authorization. ASUS lists the ZS660KL ROG Phone II battery as 6000 mAh typical, so the 5800 mAh Gen4 nominal profile is capacity-close to the NOHON manual's 5850 mAh rated / 6000 mAh typical claim.

This is the closest-capacity Gen4 comparator found so far, not a BN61 donor: its 51 kΩ battery-ID differs from the approximately 100.5 kΩ reading recorded for the target pack, its stated voltage fields differ from the BN61's 4.45 V claim, and its battery model is C11P1901. Do not transplant or scale its 416-byte payload.

### Profile selection and spoofing boundary

The pinned alioth [Gen4 driver](https://github.com/PocoF3Releases/kernel_xiaomi_sm8250/blob/e26284f541876a3f3f9611740db500f00c7f3aea/drivers/power/supply/qcom/qpnp-fg-gen4.c) under `CONFIG_BATT_VERIFY_BY_DS28E16` selects a profile using the measured battery-ID resistance together with the authenticated DS28E16 ROM/page-0 identity. It then reads `qcom,fg-profile-data`, rejects any payload whose length is not exactly 416 bytes, and copies the payload to the gauge SRAM as-is; the metadata is parsed separately.

That path cannot blend QG OCV/FCC/Z/Y tables into a Gen4 payload or turn a donor identity into BN61 characterization. Spoofing the resistance or authenticated page value would only steer selection toward another pack's existing model; it would not correct the donor curves or validate the target cell. Keep identity and profile selection unchanged during offline research.

## Official POCO X3 India firmware: M703 profile confirmed in stock DTBO

A primary-source audit of Xiaomi's official India fastboot package was completed on 2026-11-02:

- Package: "surya_in_global_images_V13.0.1.0.SJGINXM_20220818.0000.00_12.0_in_15727cb7de.tgz"
- Official Xiaomi CDN URL: https://cdnorg.d.miui.com/V13.0.1.0.SJGINXM/surya_in_global_images_V13.0.1.0.SJGINXM_20220818.0000.00_12.0_in_15727cb7de.tgz
- Expected and actual MD5: 15727cb7de21880a9f0ff788f1e4a035
- Actual firmware SHA-256: 47ddd062f81d708c9c48865295cd365fae17f18d424f2860507e7c812b6e5556
- dtbo.img SHA-256: 4ce6421507b45546374096eb00d1676b69ed329b552c85bf9173d5214cf50a78
- Android DTBO table: 32 FDT entries, version 0, page size 4096.

The official India DTBO decompilation contains both qcom,m703-atl-6000mah and qcom,m703-pm7150b-atl-5160mah battery-data nodes. The 6000 mAh node is present in multiple overlays, including dtbo-03.dtb (SHA-256 975c2fca29dbb9b7a3a8677195f24674ce049869a9f48b28d1368520e81cc30a), dtbo-05.dtb (8ce726cf54b11c29f927c1fe43f75b6b2a3ae1810a61ca2728ea16056833cb01) and dtbo-30.dtb (bc3c6fadd3cf8111ecf39cd2872da1d6f5ac4d466c2cc68461a581103c020abd). The decompiled node confirms:

- qcom,battery-type = "m703-atl-6000mah"
- qcom,batt-id-kohm = <100>
- qcom,battery-beta = <4250>
- qcom,battery-therm-kohm = <100>
- qcom,qg-batt-profile-ver = <100>
- mi,six-pin-battery
- The PM6150 QG node references the battery-data node and enables the external-sense / fast-charge QG configuration.

This proves that Xiaomi's official POCO X3 India firmware carries an M703 ATL 6000 mAh QG profile. It does not prove that a third-party Nohon BN61 replacement has the same cell construction, thermistor curve, authenticated pack ID, or dynamic impedance. The M703 source DTSI identifies 4.45 V profile maximum and a separate 4.48 V FFC maximum; the 4.48 V FFC value must not be copied into a BN61 profile whose stated limit is 4.45 V.

The open Surya QG driver source at Stormbreaker commit 07843c4a74f3fde3df48b941091ce41141fe886d provides an important selection detail: with DS28E16 battery verification enabled, page-0 identifier bytes 57 select m703-pm7150b-atl-5160mah, while 61 select m703-atl-6000mah; unmatched identifiers fall back to the 5160 mAh node. This is a cross-check from that open kernel tree, not proof that the official MIUI boot image contains identical driver code. A 100 kΩ ID reading (including the previously recorded ~100.5 kΩ measurement) cannot substitute for the authenticated 61 identifier.

The India XBL audit found two firmware volumes and 25 RAW sections. No battery-labelled strings were found in those RAW sections. Its QcomChargerCfg.cfg extraction reports LoadBatteryProfile = FALSE, BatteryIdTolerance = 8, RegularBatteryIdMin = 15000, RegularBatteryIdMax = 137000, and thermistor coefficient bytes A1/50/FF. Platform charger configuration also lists different ChgFvMax values for MTP (4350 mV), QRD (4400 mV) and IDP (4480 mV). These are bootloader/platform settings, not a BN61 Gen4 profile or permission to alter alioth charge limits.

The custom parser now inventories all FFS UI names and section types and extracts exposed RAW sections. Run #16 also used the separate deep `uefi_firmware==1.16` parser to inspect nested/compressed XBL content; no BN61/M703/PM855GUI provision payload was found in that XBL pass. The full `super.img` dynamic partitions remain unexamined.

Engineering decision unchanged: M703 is now a confirmed official Surya QG reference, not a BN61 PM855B Gen4 payload. The alioth PM855B Gen4 driver requires a 416-byte PM855GUI profile, while M703 supplies QG OCV/FCC/Z/Y tables. No documented conversion exists. Keep -6K reserved; do not change charge-voltage, current, NTC/ID or Gen4 payload values from this reference alone.


## Official India 6000 mAh fastboot audit — completed 2026-11-03

The dedicated workflow `.github/workflows/audit-surya-india-fastboot.yml` completed successfully on 2026-11-03 (run #13, commit `df27a3824e323b77c4f127dacd3115330b7fbf87`).

- Firmware: `surya_in_global_images_V13.0.1.0.SJGINXM_20220818.0000.00_12.0_in_15727cb7de.tgz`.
- Source selected by the audit: Xiaomi CDN `cdnorg.d.miui.com`, exact URL path `/V13.0.1.0.SJGINXM/<firmware filename>`.
- Expected and actual MD5: `15727cb7de21880a9f0ff788f1e4a035`.
- Firmware archive SHA-256: `47ddd062f81d708c9c48865295cd365fae17f18d424f2860507e7c812b6e5556`.
- Official India DTBO SHA-256: `4ce6421507b45546374096eb00d1676b69ed329b552c85bf9173d5214cf50a78`; Android DTBO table validated with 32 FDT entries, version 0, page size 4096.
- The DTBO scan extracted 22 occurrences of the two M703 QG node families (`m703-atl-6000mah` and/or `m703-pm7150b-atl-5160mah`). The artifact includes `india-M703-profile-manifest.tsv` and `india-M703-profile-details.txt` with the per-node names, byte counts and SHA-256 values. This is QG data, not a PM855B Gen4 profile.
- Extracted XBL SHA-256: `e7b8a33585777098dcd3413438e743c7eb65c820c07af0fed2c063c039321400`. The XBL scanner found 2 firmware volumes, 104 FFS files and 25 RAW sections; there were 0 FFS UI names equal to `BATTERY.PROVISION` and 0 battery-related hits in the exposed section/RAW payloads.
- The XBL `QcomChargerCfg.cfg` RAW record is 12,600 bytes, SHA-256 `1f125e03e748a3e2b4d96a3a4a87d95c4aa63bf4b9100a708e5aae32fe1d1e12`. Its common settings include battery-ID tolerance 8%, generic ID range 15–137 kΩ, unknown-battery behavior 3 and `LoadBatteryProfile=FALSE`. It is generic charger/thermistor configuration, not a BN61 cell model.
- The audit also scanned `uefi_sec.mbn`, `tz.mbn`, `devcfg.mbn`, `boot.img`, `imagefv.elf`, `hyp.mbn`, `dtbo.img`, `xbl_config.elf` and `abl.elf`. No additional BATTERY.PROVISION UI match or battery-related FFS section hit was found; only `imagefv.elf` and `abl.elf` exposed one firmware volume/FFS each, with no RAW records.
- Uploaded audit artifact: `surya-india-6000mah-firmware-audit`, 63,310 bytes; GitHub artifact ZIP SHA-256 digest `971dae1eb77d0e86c0e8b347323f080f74edbe8e5bda5a69c08ec2a745386449`.

### Limits of this negative result

The custom XBL parser inventories FFS UI names and RAW sections but does not itself decompress EFI compression or GUID-defined sections. Audit run #16 added a separate deep pass with the pinned `uefi_firmware==1.16` source distribution; that parser completed with exit status 0 and recursively emitted 385 files from XBL, including a nested 10,074,880-byte firmware volume. The extracted search report contained generic PM855/PM855B ADC paths and a charger-config comment about loading a fuel-gauge profile, but no `BATTERY.PROVISION`, `M703`, `BN61`, `PM855GUI` or `qcom,fg-profile-data` match. This strengthens the negative result for the inspected XBL, but does not prove that all firmware partitions are free of a profile.

The deep parser was run against XBL only. The custom parser also inspected the exposed FFS/RAW inventory in `imagefv.elf` and `abl.elf`, but those two images were not given the same recursive deep-parser pass. Most importantly, the verified fastboot archive contains `images/super.img`, which run #16 did not extract or inspect. The next firmware-side step is to extract the relevant dynamic partitions (vendor/odm, and product if needed) from `super.img`, inventory their filesystems read-only, and search for authentic PM855GUI/Gen4 exports or battery-profile resources. Keep the remaining boot-chain image gap explicit; do not interpret the XBL result as a whole-ROM negative.

### BN61 decision after the India audit

The official India DTBO's M703 nodes strengthen the link between the 6000 mAh India POCO X3 firmware family and the M703 ATL 6000 mAh QG model. They still do not provide the 416-byte PM855B Gen4 payload required by alioth. The M703 QG profile's 4.45 V maximum is relevant evidence, but its 4.48 V FFC maximum remains incompatible with the BN61 replacement documentation's stated 4.45 V limit unless the exact cell maker approves it. No OCV/FCC/Z/Y data is being converted into Gen4 bytes; `-6K` remains reserved and non-flashable.


### Deep XBL audit evidence — 2026-11-03 (run #16)

- Workflow run `41573437689`, source commit `092d72905cc4a8f88563f5952ce94f51cdd3fee2`; job `125711397876` completed successfully.
- Official ROM archive SHA-256: `47ddd062f81d708c9c48865295cd365fae17f18d424f2860507e7c812b6e5556`; official India DTBO SHA-256: `4ce6421507b45546374096eb00d1676b69ed329b552c85bf9173d5214cf50a78`; extracted XBL SHA-256: `e7b8a33585777098dcd3413438e743c7eb65c820c07af0fed2c063c039321400`.
- The custom parser found 2 firmware volumes, 104 FFS files and 25 RAW sections in XBL, with 0 exact `BATTERY.PROVISION` UI-name matches.
- Deep parser source distribution: `uefi_firmware==1.16`, SHA-256 `1626b9930b1006f9ec10b75ef889ffc17c632e0b43a4aba07a1090d9023133ea`; parser exit status 0; 385 extracted files inventoried. The deep search's PM855 hits were generic PMIC/ADC paths and charger configuration text, not a battery profile.
- Uploaded artifact ID `13202491403`, size 107,969 bytes, SHA-256 `f23fe8a06dd96af2067423ecac1eb4fd716ae847a30bb1bd2869d91b653050f6`; the downloaded ZIP was independently hashed and matched the GitHub artifact digest.
- Archive member inventory confirms `images/super.img` exists, but run #16 did not extract or scan it. Vendor/ODM dynamic-partition inspection is the next highest-value firmware lead.


### Quantitative profile comparison validation — 2026-11-04

- Validation workflow run `41757745746`, commit `0acc0075364ab410b0973f095c558286e1293232`, completed successfully. All 16 M703 QG LUT dimensions, the nine-profile PM855B Gen4 comparison, the J3S provision export cross-check and the PM855GUI checksum checks passed.
- M703 ATL 6000 and M703 PM7150B ATL 5160 share the same table axes (16/16) and scalar metadata (4.45 V profile max, 4.48 V FFC max, 100 kΩ battery ID, beta 4250, 100 kΩ thermistor), but their LUT values are not interchangeable. At 25 °C, the 6000 profile's FCC1/FCC2 are 5956/5955 mAh; the 5160 profile's FCC1/FCC2 are 5216/5221 mAh (a 740/734 mAh difference). The 6000 profile's source-native OCV v1/v2 and Z/Y tables remain QG data, not a PM855B Gen4 model.
- The QG Z/Y table units remain unidentified. Some Y/Z surfaces differ substantially between the 6000 and 5160 models; no resistance/ESR unit is inferred and no table is copied into alioth.
- Nine authentic PM855B Gen4 references were parsed: only 82/416 byte positions and 13/208 little-endian words are common across the full set. J3S's 416-byte DTSI payload matches the PM855GUI export for bytes 0–413, with two trailing `00 00` bytes. This validates the reference/provision pipeline, not a BN61 conversion.
- Checksum verification passed for the three matched PM855GUI export pairs. The separate UMI NVT export discrepancy remains flagged: the export declares `0x2F06` but calculates `0x2D06`; the DTSI's `0x2F06` checksum validates. It is not used as BN61 source data.
- Research artifact ID `13288158339`, size 61,204 bytes, SHA-256 `291e1ed347e725a0efcf8ca7df0b409b1ce1595deb3fe878018871ded21285c4`; downloaded ZIP independently matched the GitHub artifact digest.
- Result remains unchanged: no BN61 PM855B Gen4 payload is available, no `-6K` DTBO is generated, and no battery safety/charge limit is altered.


### Exact official M703 QG node fingerprints — 2026-11-04

The official India DTBO artifact from audit run #16 was re-inspected at node level. Its india-M703-profile-manifest.tsv contains 11 occurrences of each of the following decompiled profile nodes (22 rows total across the overlays):

| Official DTBO node | Decompiled DTS node bytes | SHA-256 of decompiled node text |
|---|---:|---|
| qcom,m703-atl-6000mah | 38,714 | d0f6b368d91cbdd618b1bbabc29b05cc1a64c6f49af3e399a0922106fc22f1b1 |
| qcom,m703-pm7150b-atl-5160mah | 38,729 | 683d1a0f706b1914ef385a7bd00ba6a6b338a4888d92c9378bffce7cf970005f |

These hashes identify the extracted DTS text for each node, not the raw DTBO entry. The raw official DTBO SHA-256 remains 4ce6421507b45546374096eb00d1676b69ed329b552c85bf9173d5214cf50a78; the firmware archive SHA-256 remains 47ddd062f81d708c9c48865295cd365fae17f18d424f2860507e7c812b6e5556.

The 6000 mAh ATL node's scalar metadata decodes as:

- qcom,max-voltage-uv = 4,450,000 (4.45 V).
- qcom,ffc-max-voltage-uv = 4,480,000 (4.48 V).
- qcom,fastchg-current-ma = 6000 (6 A).
- qcom,batt-id-kohm = 100 (100 kΩ).
- qcom,battery-beta = 4250.
- qcom,battery-therm-kohm = 100 (100 kΩ).
- qcom,qg-batt-profile-ver = 100, qcom,oem-batt-profile-ver = 6, and mi,six-pin-battery.

The node includes source-native qcom,pc-temp-v1-lut, qcom,pc-temp-v2-lut, qcom,pc-temp-z1-lut through z6, and qcom,pc-temp-y1-lut through y6, plus JEITA FCC/FV ranges. The 5160 mAh profile is a separate node with a different OEM profile revision and different LUT values; its tables must not be substituted for the 6000 mAh profile. The repository copy of the 6000 mAh QG source is research/battery/M703-ATL-6000mah.dtsi (Git blob SHA 03bbe29811956896b42bbef75a5edad28b99c48d).

Important safety boundary: the official 6000 mAh node permits a 4.48 V FFC/JEITA range and advertises a 6 A fast-charge current. Those values are specific to the Surya/PM7150B platform and the ATL profile. They exceed the BN61 replacement documentation's stated 4.45 V limit and are not transferable to alioth/PM855B. The shared 100 kΩ ID/thermistor nominal values and beta value do not prove that an aftermarket BN61 pack uses the same cell chemistry or NTC R/T curve.

The source-code distinction was checked against the exact alioth kernel base commit 4d8105023e3d1474323f4118abc3b4ce6485070d:

- drivers/power/supply/qcom/qpnp-qg.c and qg-battery-profile.c consume the QG qcom,pc-temp-* LUT families and qcom,qg-batt-profile-ver.
- drivers/power/supply/qcom/qpnp-fg-gen4.c defines PROFILE_LEN = 416, requires a qcom,fg-profile-data property of exactly 416 bytes, copies it as an opaque payload into Gen4 SRAM, and reads nominal capacity, float voltage, fast-charge current, thermistor coefficients/pull-up and Rslow coefficients as separate DT properties.
- The official M703 QG node has no Gen4 416-byte qcom,fg-profile-data payload. The Gen4 driver does not decode QG OCV/Z/Y LUTs into that payload. No QG-to-Gen4 conversion has been demonstrated.

The UEFI QcomChargerCfg.cfg observation LoadBatteryProfile=FALSE is also retained: it is generic bootloader charger configuration, not a substitute for the QG profile already embedded in the official DTBO. The XBL/deep-UEFI search still found no BATTERY.PROVISION record. Audit run #22 subsequently verified and inspected super.img and its vendor partition; see the dated run record below. The first pass did not extract product or system_ext, so that remaining scope is being closed by a separate expanded run.

Decision: keep -6K reserved and non-flashable. Do not transplant the M703 4.48 V/6 A settings, do not copy its QG LUTs into Gen4, and do not infer the aftermarket pack's thermistor curve from a 100 kΩ nominal value.


### Official India super.img / vendor audit — run #22 (2026-11-05)

- Workflow: `.github/workflows/audit-surya-india-fastboot.yml`, run `41953362200`, commit `176f1300bbaddf65bca0e32be4adb2daf1ee6022`; job `127002304669` completed successfully.
- The verified fastboot archive and firmware SHA-256 remain `47ddd062f81d708c9c48865295cd365fae17f18d424f2860507e7c812b6e5556`. The extracted sparse `super.img` is 5,850,263,572 bytes with SHA-256 `23eb421ca7a84e90cfab198ac1faf8dde6a93a384f72b7b64be5cbcef436acd5`.
- LP metadata lists four logical partitions: product (1.4 GB), system (2.6 GB), system_ext (546.8 MB), and vendor (1.0 GB). Run #22's reader intentionally selected vendor/odm only; it extracted one vendor image, 1,075,077,120 bytes, SHA-256 `8705ff8ee31f4a12702928c893fddcb9992347ea4dc1c35717733711e0d3c1a7`. The pinned reader source is `soe1hom-arch/lucky-arch` commit `09ba1a6b4b2c8d603fcb1d8bfe7cf167c9e0463b`; the patched reader binary SHA-256 was `0f11b9bae842cd091eef404d1c429bb36c18a1cc1984671d3c780c8429cb6112`. Zero-extent and LP-header checksum tests passed.
- Read-only ext filesystem extraction succeeded for vendor `/etc` and `/firmware`. The extracted file-path search returned zero battery-named paths. A capped 250-line raw-string scan found generic QG/QBG driver messages (for example, QG battery-profile version and QBG profile validation/allocation failures), but no BN61/M703/ATL profile resource name or PM855GUI provision export in the reported vendor hits. This is evidence about the scanned vendor image and extracted directories only, not a negative result for product/system_ext/system or compressed/encrypted payloads.
- XBL inventory: two firmware volumes, 104 FFS files, zero exact `BATTERY.PROVISION` UI-name matches. The deep UEFI parser search found generic PM855/PM855B ADC and thermistor/profile-loading comments, but no `BATTERY.PROVISION`, `M703`, `BN61`, `PM855GUI` or `qcom,fg-profile-data` match in its extracted XBL tree. The custom RAW scanner does not decompress every EFI compression/GUID-defined section; preserve that limitation.
- XBL `QcomChargerCfg.cfg` RAW record: 12,600 bytes, SHA-256 `1f125e03e748a3e2b4d96a3a4a87d95c4aa63bf4b9100a708e5aae32fe1d1e12`. Its generic settings include battery-ID tolerance 8%, regular ID range 15–137 kΩ, `UnknownBatteryBehavior=3`, and `LoadBatteryProfile=FALSE`. Platform-specific sections report `ChgFvMax` values 4.35 V (PlatformMTP), 4.40 V (PlatformQRD), and 4.48 V (PlatformIDP), each with `ChgFccMax=1400`. The audit does not establish which platform section is selected at runtime; these values are not BN61 cell limits and must not be transplanted to alioth.
- Artifact `surya-india-6000mah-firmware-audit`, ID `13381443536`, size 738,370 bytes, GitHub SHA-256 digest `b4e524cd3f2a88c3ba2b1057e8ff5bcf9627343398ab08057b927262040ce8d2`; the downloaded ZIP was independently hashed and matched that digest.
- Follow-up: commit `a8dde813d236be039ba61abd43c18bd52f8a291a` expands the audit reader to include `product` and `system_ext` as well as vendor/odm. Its run #23 is the next check for battery-related files or profile resources outside vendor. The stock DTBO's QG profile remains the only authenticated M703 6000 mAh profile found so far; it is not a PM855B Gen4 payload.

Decision remains unchanged: no BN61 Gen4 payload, no -6K DTBO, no changed charge limits. Do not infer a Gen4 profile from generic QG driver strings or bootloader charger settings.


## User's actual Nohon BN61 pack on alioth — sysfs evidence and driver-semantic audit (2026-11-02)

The user supplied live POCO F3 alioth diagnostics for the complete Nohon BN61 pack **with its own BMS**; the original BM4Y BMS was **not** transferred. These are power-supply/driver reports, not laboratory cell characterization. A follow-up source audit pinned the exact alioth driver implementation to the builder's kernel base commit `4d8105023e3d1474323f4118abc3b4ce6485070d`.

### Physical identity and DS28E16 authentication

- User-confirmed physical pack: Nohon BN61 6000 mAh with its supplied BMS.
- The `batt_verify` device reports model `ds28e16`, `AUTHEN_RESULT=1`, `CHIP_OK=1`, and the BMS reports `AUTHENTIC=1`.
- ROMID: `9f,51,39,14,13,f0,04,20`; DS status: `00,00,08,03,02,00,00,00`.
- Crucially, `PAGEDATA`, `PAGE0_DATA`, and `PAGE1_DATA` were each reported as sixteen `ff` bytes. This does **not** show the page-0 identifier `61` used by the Surya QG M703 selection path. A valid DS28E16 authentication and its ROMID are not equivalent to the M703 profile selector. The exact Nohon pack has therefore not been shown to select the M703 ATL 6000 profile through that path.

- The pinned alioth Maxim driver `drivers/power/supply/maxim/ds28e16.c` (blob SHA `a4de60611b97d315614729b49b8abc2ee43486ad`) implements `POWER_SUPPLY_PROP_PAGE0_DATA` by calling `DS28E16_cmd_readMemory(0, buf)`; it returns `-EAGAIN` if that read fails. The user's reported 16-byte all-`ff` value is therefore consistent with a successful page-0 read containing `ff` bytes, not merely a zero-filled software default. In that implementation, `flag_mi_page0_data` starts at 0 and is set only after the hardware command returns `RESULT_SUCCESS` and the 16 bytes are copied into the cache; later calls may return that cache. Thus an all-`ff` page is evidence of data returned by a successful hardware read (or its successful-read cache), not an uninitialized zero-filled fallback. It is not proof that each diagnostic read was freshly issued to the chip.
- The pinned Surya QG selector (`drivers/power/supply/qcom/qpnp-qg.c`, blob SHA `cf80d81bf44a92ca282710b5e052e09390342f40`) additionally requires `page0[0]` to be ASCII `A` or `N`; it then checks ASCII `57` at bytes 3–4 for the 5160 profile or ASCII `61` for the M703 ATL 6000 profile. All-`ff` page data fails the initial gate and would take the fallback 5160 path in that Surya QG implementation. This is a battery-ID/firmware-selection mismatch, not proof of different cell chemistry, and the Surya QG path is not the alioth PM855B Gen4 path.
- `resistance_id=100500`. In the pinned alioth Gen4 driver, `POWER_SUPPLY_PROP_RESISTANCE_ID` returns the PMIC-derived `fg->batt_id_ohms`; the ADC conversion is expressed in ohms. The reported value is approximately 100.5 kΩ, consistent with a nominal 100 kΩ ID but not unique to BN61.

### Important correction: several apparent “BMS identity/capacity” fields are DT/gauge values

Pinned source files and Git blob SHAs:

- `drivers/power/supply/qcom/qpnp-fg-gen4.c`: `ba1af3dac45de5c1c3a25e066ed07c512d96c3ae`.
- `drivers/power/supply/qcom/fg-util.c`: `71e8765ee6053620215c84f4e4c347552a5eb487`.
- `arch/arm64/boot/dts/vendor/qcom/alioth-sm8250.dtsi`: `c947dd6a715facbd0f358fc4fb07de437ecc2c97`; the alioth node enables `qcom,soc-hi-res`.

The source establishes the following semantics:

- `POWER_SUPPLY_PROP_BATTERY_TYPE` returns `fg->bp.batt_type_str`, loaded from the active DT profile's `qcom,battery-type`. Thus the reported string `Nohon_BN61_6000mAh` is a profile label supplied by the loaded DT/overlay, not an independent model read from the DS28E16 pack.
- `POWER_SUPPLY_PROP_VOLTAGE_MAX_DESIGN` returns `fg->bp.float_volt_uv`, loaded from DT `qcom,max-voltage-uv`. The observed 4.480 V is therefore the active profile's configured metadata, not a direct measurement or manufacturer-confirmed maximum of the physical BN61 cell.
- `POWER_SUPPLY_PROP_CHARGE_FULL_DESIGN` returns `qcom,nom-batt-capacity-mah × 1000` when that DT property is present. The reported 5,850,000 µAh is a configured design value, not a capacity test.
- `POWER_SUPPLY_PROP_CHARGE_FULL` returns the gauge's learned capacity. The observed 5,037,000 µAh is a learned estimate, not a laboratory measurement.
- With `qcom,soc-hi-res` enabled, `CAPACITY_RAW` is a centi-percent SOC value (scaled from monotonic SOC when input is present, or capacity ×100 when it is absent). Therefore the observed `capacity_raw=5998` is approximately 59.98% SOC, **not 5,998 mAh**. This corrects the earlier interpretation of that field.
- `POWER_SUPPLY_PROP_RESISTANCE` calls `fg_get_battery_resistance()`; `fg-util.c` defines it as `ESR (µΩ) + Rslow (µΩ)`. The observed 96,679 is 96.679 mΩ as a gauge-derived ESR+Rslow estimate; another attribute sample of 113,769 corresponds to 113.769 mΩ. These are state-dependent gauge estimates, not direct laboratory DCIR measurements and not an OCV/impedance table.
- `POWER_SUPPLY_PROP_CONSTANT_CHARGE_VOLTAGE` reads the Gen4 SRAM `FG_SRAM_VBATT_FULL`. The reported 4,439,948 µV is the current gauge/FG full-voltage register value.
- `POWER_SUPPLY_PROP_FFC_VBATT_FULL_VOL` returns `fg->bp.ffc_vbatt_full_mv`, loaded from DT `qcom,fg-ffc-cc-cv-threshold-mv`. The reported raw `FFC full voltage=4490` is therefore a 4,490 mV DT threshold, not an independent measurement of the cell's safe charge limit.

### Values supplied by the user and their limits

- BMS/power-supply fields: `capacity_raw=5998`; `charge_full_design=5,850,000 µAh`; learned `charge_full=5,037,000 µAh`; cycle count 485; `resistance_id=100500 Ω`; `resistance=96679 µΩ` (with another sample 113,769 µΩ); OCV field 3,945,562 µV; average-voltage field 4,076,306 µV.
- Profile-derived fields: `battery_type=Nohon_BN61_6000mAh`; `voltage_max_design=4,480,000 µV`; `FFC full voltage=4490 mV`.
- Charger/FG fields: `constant_charge_voltage=4,439,948 µV`; the separate `main` supply reported `max_voltage=4,450,000 µV` and `max_current=6,000,000 µA`.
- The main battery uevent sample reported 63%, 4,039,052 µV, −552,734 µA and temperature raw 377; individual sysfs attributes from the same diagnostic session reported capacity 98%, voltage 4,338,367 µV and temperature raw 275. Charger temperature raw 501 was also reported. These interfaces/samples disagree materially and are not a synchronized measurement set; do not use them as OCV/temperature calibration points.

### Safety and engineering interpretation

1. Hardware evidence confirms an authentic DS28E16 response and a nominal ~100.5 kΩ ID reading, but page 0 is all `ff`; the M703 selector value `61` is not present in the supplied diagnostic.
2. The profile-reported 4.48 V maximum and 4.49 V FFC threshold exceed the BN61 replacement documentation's stated 4.45 V limit. The separate alioth `main` supply reports a 4.45 V maximum and the current FG SRAM full-voltage value was about 4.44 V. Preserve the 4.45 V hardware ceiling; do not raise it to 4.48/4.49 V or transplant Surya M703 FFC/JEITA values. The runtime interaction between the FG threshold and charger cap has not been validated here.
3. The string `Nohon_BN61_6000mAh`, `capacity_raw=5998`, 5850 mAh design capacity and 4.48 V design field must not be treated as independent physical-pack characterization; the pinned driver shows they are profile/gauge-derived values.
4. The ESR+Rslow value is one gauge estimate at one operating state. It cannot reconstruct the BN61's full DCIR-vs-SOC/temperature surface.
5. The user's actual cell's OCV curve, DCIR-vs-SOC/temperature, NTC R/T curve, safe charge termination, and independently measured capacity remain unknown. No Gen4 payload can be derived from these sysfs fields.

These diagnostics materially improve the pack-specific evidence and explain the earlier sysfs fields, but they do **not** justify generating a 416-byte Gen4 profile, changing NTC coefficients, or altering safety thresholds. The only safe current kernel choices remain the separately verified alioth stock profile and J3S 5K reference; BN61 `-6K` remains reserved and non-flashable until a genuine BN61 Gen4/PM855GUI export or validated characterization and mapping exists.

## Cross-validation against official POCO X3 India DTBO and independent source trees

The 2026-11-06 firmware audit extracted the M703 ATL node directly from the
checksum-verified India ROM DTBO. The decompiled FDT node has SHA-256
`d0f6b368d91cbdd618b1bbabc29b05cc1a64c6f49af3e399a0922106fc22f1b1`;
the same profile-node hash occurs in 11 DTBO entries. The companion M703
PM7150B ATL 5160 profile occurs in 11 entries as well.

The official M703 ATL node decodes to:

- `qcom,max-voltage-uv`: 4,450,000 µV.
- `qcom,ffc-max-voltage-uv`: 4,480,000 µV in the extracted DTBO.
- `qcom,fastchg-current-ma`: 6000 mA.
- `qcom,batt-id-kohm`: 100 kΩ.
- `qcom,battery-beta`: 4250.
- `qcom,battery-therm-kohm`: 100 kΩ.
- `qcom,qg-batt-profile-ver`: 100.
- `qcom,oem-batt-profile-ver`: 6.
- `mi,six-pin-battery`: present.

The 4.48 V FFC value and 6 A current are source facts for the original Surya
platform only. They are **not** safe transfer values for alioth or for the
aftermarket Nohon pack. Keep the alioth experiment's charge ceiling at or
below the independently specified 4.45 V until exact cell-maker and hardware
validation exists.

### Independent source comparison

The complete QG LUT block (v1/v2, FCC1/FCC2, Z1–Z6 and Y1–Y6) in this
repository's archived M703 source (blob SHA
`03bbe29811956896b42bbef75a5edad28b99c48d`) was normalized and compared
with three independent Surya kernel trees:

- stormbreaker-project/kernel_xiaomi_surya, blob
  `723007ed5a974d89c3c59ab5f168a7b20c91a389`;
- xiaomi-surya-devs/kernel_xiaomi_surya, blob
  `8c991abadec768a389f55f18252cc70fb97c5452`;
- subhajeetmuhuri/android_kernel_xiaomi_surya, blob
  `03bbe29811956896b42bbef75a5edad28b99c48d`.

All three LUT blocks are byte-for-byte identical after comment/whitespace
normalization. This independently supports the table values recovered from
the official firmware DTBO.

A fourth community tree,
`syahiddrakness/Kernel_Xioami_Surya-OSS`, differs: it reports
`battery-beta=4450`, OEM profile revision 1, and its LUT axes/data block is
not identical. This is a distinct profile revision/variant, not a reason to
average the two versions. The official India DTBO and the three matching
trees support beta 4250 / OEM revision 6 as the stronger reference for the
original M703 ATL 6000 profile.

### Electrical identity caution

The M703 DT node declares both a 100 kΩ battery-ID resistor and a 100 kΩ
thermistor network with beta 4250. These are separate electrical functions;
a measured ~100.5 kΩ ID path does not establish that the NTC has the same
100 kΩ/Beta-4250 response. The user's DS28E16 page-0 read of all `FF`
also does not match the official QG selector's expected authenticated
characters `61`. Consequently, the 100 kΩ ID measurement alone cannot
prove that the Nohon BN61 pack is electrically identical to the original
M703 ATL pack.

### Reverse-engineering consequence

We now have high-confidence QG source tables for the original M703 ATL
reference and an independently confirmed QG table schema. This raises the
confidence of the *reference dataset*, but it does not reveal a QG-to-PM855B
Gen4 encoding. The QG interface exposes Z/Y as generic VAR lookups; the
inspected source does not attach physical units to those 12 tables. They
cannot be relabelled as ESR/DCIR or inserted into Gen4 coefficients without
decoding the consuming QG algorithm and validating the PM855B model.

Next useful reverse-engineering target: extract the Surya vendor executable
trees (`/lib`, `/lib64`, `/bin`) from the official super partitions and
inspect the QG/QBG consumer binaries for table-index semantics and scale
factors. The current firmware audit extracted only `/etc` and
`/firmware` directories from ext filesystems; its empty battery-path list
does not rule out useful data or symbols in vendor libraries.


### Rosetta v0.2 implementation (2026-11-10)

The read-only normalizer is available at [tools/bn61_profile_rosetta.py](https://github.com/Tinieblass/Git-KBuild/blob/Flash-Kernel/tools/bn61_profile_rosetta.py). Run it offline with two source files:

```sh
python3 tools/bn61_profile_rosetta.py path/to/qg-profile.dtsi path/to/gen4-profile.dtsi
```

It prints JSON to stdout, hashes both inputs and the 416-byte Gen4 payload, preserves QG LUT values as raw integers, checks dimensions, and compares explicitly shared declarations. It annotates temperature coordinates, the QG SOC integer scale, OCV values in the source's 10^-4 V (deci-uV) convention, and FCC values in mAh. The Z/Y tables are returned as generic raw VAR values with no inferred physical units. It does not include Gen4 payload bytes, write an output file, access a device, or emit a profile; its report states `gen4_profile_emitted=false` and `safe_to_flash=false`.

This implementation is a structural bridge, not a verified converter. No target BN61 QG or Gen4 source pair has been authenticated, and the script has not been run against device data. A real conversion would still require the Gen4 encoder/decoder semantics and independent characterization of the exact physical pack. Identical BN61 model labels across brands or lots do not establish identical cell chemistry, OCV, impedance, thermistor response, or authenticated pack identity.


### QG lookup semantics from the pinned consumer source

Inspection of the pinned Surya QG implementation narrows the QG side of the Rosetta:

- `qg-battery-profile.c` maps V1/V2 to SOC/OCV lookups, FCC1/FCC2 to capacity lookups that return mAh, and Z1-Z6/Y1-Y6 to a generic `VAR` ioctl path. The OCV path converts microvolts to the source's deci-uV representation (10^-4 V) before table lookup and multiplies by 100 to return microvolts.
- `qg-profile-lib.c` interpolates VAR tables over the supplied SOC and battery-temperature coordinates. It returns an integer VAR and contains no per-Z/Y table unit mapping.
- `qg-defs.h` defines `DEGC_SCALE=10` and `QG_SOC_FULL=10000`. Therefore the Rosetta can preserve the temperature and SOC coordinate conventions, and can label V/FCC values from their consumer paths, but it must leave Z/Y output units unresolved.

Sources: [QG profile consumer](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/21aca2e848f6697311ad801176e4c4aa4ddc52c7/drivers/power/supply/qcom/qg-battery-profile.c), [QG interpolation library](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/21aca2e848f6697311ad801176e4c4aa4ddc52c7/drivers/power/supply/qcom/qg-profile-lib.c), [QG scale definitions](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/21aca2e848f6697311ad801176e4c4aa4ddc52c7/drivers/power/supply/qcom/qg-defs.h).

These findings make QG LUTs more interpretable; they still do not disclose a Gen4 payload encoding, so no bidirectional conversion follows from them.


## New comparison: Zorn and Xiaomi Pad 5 / Nabu (2026-11-25)

### Zorn is a capacity clue, not a Gen4 donor

A public zorn device tree identifies the shared codename with Redmi K80 / POCO F7 Pro: https://github.com/Little-Zorn-ID/android_device_xiaomi_zorn. The official POCO F7 Pro specification lists 6000 mAh typical, close to the BN61's marketed 6000 mAh typical. The official China Redmi K80 page instead lists 6550 mAh typical / 6410 mAh minimum and names Xiaomi Surge G1 as its fuel-gauge chip: https://www.po.co/global/product/poco-f7-pro/specs/, https://www.mi.com/prod/redmi-k80/specs.

Thus the codename spans regional/device variants with different published capacities, and capacity similarity does not show the same cell curves. The Redmi K80's declared G1 fuel gauge is not evidence of a Qualcomm FG Gen4 profile. The POCO F7 Pro page does not publish a Gen4 battery profile, battery-ID resistance, or cell characterization. No zorn Gen4 donor was confirmed in the public sources checked.

### Mi Pad 5 / Nabu is a real Gen4 format reference

Xiaomi's official kernel source lists the `nabu-r-oss` branch for Xiaomi Pad 5: https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/nabu-r-oss. In the LineageOS and crDroid source trees, the Nabu overlay selects `fg-gen4-batterydata-nabu-sunwoda-8720mah.dtsi`; both copies have the same Git blob SHA-1 `c152f8ed1934eaadf91def2c2d170329808bfa66`. These are source-tree references, not a physical-pack teardown.

Pinned profile: https://github.com/LineageOS/android_kernel_xiaomi_sm8150/blob/59220a048d04516e7fe1dfc094507930166a1e60/arch/arm64/boot/dts/qcom/xiaomi/overlay/common/battery/fg-gen4-batterydata-nabu-sunwoda-8720mah.dtsi

- Metadata: K82 Sunwoda, profile revision 24, PM855GUI 1.0.0.14, declared 8720 mAh, battery ID 10 kOhm, beta 3800, max-voltage 4.48 V, fast-charge current 5.9 A, CC/CV thresholds 4.45/4.48 V.
- The Gen4 payload is 416 bytes. SHA-256: `f393cf0efb21ad1cf01045cc10985e1ecb34c883668fcfe35f1b9dda653cd016`. SHA-256 of bytes 0:412: `1dd29d5b7bb66cafc6533a9b4c8fc4c2813e91cb2ad1b12609f4b75582693998`. The existing PM855GUI checksum algorithm recalculates to the declared `0xBEEA`.
- Bytes 412-413 read as little-endian 8688, while the DTSI declares 8720 mAh. This 32 mAh difference is recorded as an unresolved byte/metadata relationship; it is not treated as a corrected capacity or conversion rule.
- The battery profile contains `mi,six-pin-battery`; the separate PM8150B FG node also declares `qcom,five-pin-battery`. The binding describes the latter as an FG time-to-full/Rbatt behavior flag. These are separate properties and do not establish connector pinout equivalence with BN61.

This Nabu example is useful to fingerprint and compare a second PM855GUI Gen4 payload. It is not a BN61 donor: its 8720 mAh / 10 kOhm / beta-3800 / 4.48 V declarations differ materially from the target's 6000 mAh-class / approximately 100 kOhm / claimed 4.45 V pack. The full payload and first-412-byte hashes have been added to the offline rejection validator as known non-NOHON donor fingerprints. The QG↔Gen4 conversion gate remains closed.

## Rosetta pilot results and physical validation

The [pilot results](BN61-Rosetta-Pilot-Results.json) record the exact source URLs, Git blob IDs, SHA-256 hashes and report hashes. Rosetta v0.2 compared M703 with each of the Nabu and J3S profiles twice under Python 3.11.9. Each pair produced identical stdout across runs. Both runs read 16 M703 tables with 4323 values. Reproduce from the pinned inputs with `python tools/bn61_profile_rosetta.py M703.dtsi Nabu.dtsi`, then repeat with `J3S.dtsi`. Preserve source bytes and input base names when comparing report hashes.

| Gen4 reference | DTSI nominal capacity | Unsigned little-endian word at offsets 412–413 |
| --- | ---: | ---: |
| Nabu | 8720 mAh | 8688 |
| J3S | 5000 mAh | 5037 |

The J3S control also differs from its DTSI declaration, in the opposite direction to Nabu. The word is recorded separately from declared nominal capacity. These observations give no basis for a universal correction or an estimate of BN61 model error.

The physical gate remains unmet. Obtain the manufacturer limit for the exact NOHON pack revision or lot and a laboratory record of calibrated terminal voltage with instrument uncertainty, pack identification, current, temperature, timestamp and operating state. When available, pair it with software telemetry recorded under the same conditions. The readings 4.498523 V and 4.228993 V came from different operating states. The latter cannot establish the accuracy of the former. Any measurements that require charging should be determined and conducted by the laboratory under the confirmed pack limits. For an eventual model comparison, keep independent pack measurements outside the calibration dataset and report voltage, capacity and resistance errors with their temperature and SOC ranges.

### Historical module state for the 4.498523 V sample

The user recalls running a module that modified BMS behavior before the audit. The module identity, revision and active state at the capture timestamp remain unverified. Label the capture as historical telemetry with unknown module state and keep it out of the clean baseline.

The recovered local BN61 UI module has a service script with SHA-256 `a9308b95c9e6834e0adcd09ebe6b0e9411f194966ede9d001a97949fba351e78`. It invalidates an Android Settings cache timestamp and its accompanying files supply display metadata and a resource overlay. No direct battery sysfs writes were found in that copy. It cannot account for the reported historical BMS changes without matching the exact module that was active.

Inspect the historical package or logs for changes to charger setpoints, gauge configuration or the path serving `voltage_now`. A setpoint change could affect actual voltage, while a reporting change could affect only the value exposed to software. Preserve these as separate hypotheses. Any future clean baseline should document kernel and module versions, active configuration, operating state and instrument conditions.

### Reference driver cross-check for the historical capture

The owner distinguishes the older BMS-changing module from the later Settings capacity overlay. The archived UI module does not identify the older package. Its name, exact changes and active state on November 8 remain unresolved.

In the [pinned SMB5 reference](https://github.com/PocoF3Releases/kernel_xiaomi_sm8250/blob/e26284f541876a3f3f9611740db500f00c7f3aea/drivers/power/supply/qcom/qpnp-smb5.c), battery VOLTAGE_NOW delegates to the BMS. The [pinned Gen4 reference](https://github.com/PocoF3Releases/kernel_xiaomi_sm8250/blob/e26284f541876a3f3f9611740db500f00c7f3aea/drivers/power/supply/qcom/qpnp-fg-gen4.c#L5603) uses fg_get_battery_voltage for the ordinary voltage read, exposes the SRAM VBATT_FULL field as CONSTANT_CHARGE_VOLTAGE, and returns a boolean for FASTCHARGE_MODE. The historical bms/fastcharge_mode reading of 4440 is inconsistent with that boolean getter. It cannot establish the FFC state or be reinterpreted as millivolts from that property alone. A running kernel with different semantics or a modified reporting path remains possible. The pinned reference does not identify the exact running build.

The 4.489997 V SRAM-derived value under the reference mapping and the 4.498523 V reported voltage are distinct readings. Their 8.526 mV separation is not a calibration offset. The historical capture remains outside the clean baseline pending source or module provenance and calibrated terminal measurements.

### Gen4 payload field mapping

The pinned [profile loader](https://github.com/PocoF3Releases/kernel_xiaomi_sm8250/blob/e26284f541876a3f3f9611740db500f00c7f3aea/drivers/power/supply/qcom/qpnp-fg-gen4.c#L2664) writes 416 bytes from SRAM word 65. With the Gen4 two-byte word addressing, the payload covers words 65 through 272 inclusive.

| SRAM field | Payload byte offsets | Evidence |
|---|---|---|
| `NOM_CAP_WORD` (271) | 412–413 | [Driver](https://github.com/PocoF3Releases/kernel_xiaomi_sm8250/blob/e26284f541876a3f3f9611740db500f00c7f3aea/drivers/power/supply/qcom/qpnp-fg-gen4.c#L769) reads unsigned little-endian mAh and multiplies by 1000 for µAh. The Nabu and J3S controls give 8688 and 5037 mAh. This resolves the field encoding. The reason these values differ from the DTSI nominal declarations remains open. |
| `RSLOW_COEFF_DISCHG_WORD` (78) | 26–29 | [Driver](https://github.com/PocoF3Releases/kernel_xiaomi_sm8250/blob/e26284f541876a3f3f9611740db500f00c7f3aea/drivers/power/supply/qcom/qpnp-fg-gen4.c#L2445) reads four bytes. They match the DTSI normal Rslow coefficient sequence in both controls (Nabu `33 fc e8 12`, J3S `2d fc ba 0b`). This establishes byte placement in these exports. The fitting algorithm and mapping from QG Z/Y remain unknown. |
| Runtime OCV (417 or 425) | Outside payload | The OCV parameter descriptor addresses a runtime value outside the loaded profile. Its scale offers no mapping for the stored OCV curve. |

A search for a published PM855GUI encoder or QG-to-Gen4 conversion did not identify a usable source. To establish the curve encoding, the highest-value reference would be paired source characterization and matching PM855GUI exports for one pack, or controlled exports with one input curve changed at a time. Two unrelated exports cannot isolate the effect of an individual curve.

## Executable Gen4 encoding audit (2026-11-26)

The [Gen4 inspector](../../tools/gen4_profile_inspect.py) parses one DTSI or one addressed UEFI export, decodes the documented fields, re-encodes them in memory and checks the PM855GUI checksum. To compare representations, run `python tools/gen4_profile_inspect.py profile.dtsi --compare BATTERY.PROVISION2`. The [audit JSON](GEN4-ENCODING-AUDIT.json) contains pinned URLs, Git blobs, SHA-256 hashes and detailed outputs for four controls.

The Qualcomm [UEFI header](https://github.com/SwedMlite/BOOT.XF.3.3/blob/55ff7c1920ccf084951b2770d46ffcbe8917864f/QcomPkg/Drivers/PmicDxe/Fg/PmicFgSram.h) defines profile words 65 through 271, or 414 bytes. The [UEFI checksum implementation](https://github.com/SwedMlite/BOOT.XF.3.3/blob/55ff7c1920ccf084951b2770d46ffcbe8917864f/QcomPkg/Drivers/PmicDxe/Fg/PmicFgSram.c#L3108) processes those 207 words. Linux loads 416 bytes, and all four controls end with two zero bytes. The J3S UEFI export matches the complete first 414 Linux bytes.

The UEFI rev1 Rslow-shape function additionally identifies bit 1 of SRAM word 241, corresponding to payload byte 352. Linux applies a rev1 workaround to this bit after loading the profile. The inspector labels the bit's scope explicitly. It maps six full field bytes plus that bit. The OCV curve and QG dynamic-model conversion remain unresolved.

### Same-date Alium QG and Gen4 reference

The [QG profile](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/7455841d61dc4601b1c6f37deea90c881d785d72/arch/arm64/boot/dts/qcom/qg-batterydata-alium-3600mah.dtsi) and [Gen4 profile](https://github.com/LineageOS/android_kernel_xiaomi_surya/blob/4f30ff4bf5c6f2c4ff58347cea083249f15ef721/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-alium-3600mah.dtsi) both identify Alium 860_89032_0000, averaged MasterSlave, Jun15th2018. This improves on comparisons between different characterization dates. Their raw laboratory dataset identity has not been independently established.

The Gen4 internal nominal value is 3588 mAh. At 25 degrees Celsius QG FCC1 is 3581 mAh and FCC2 is 3588 mAh. This is one observed cross-format correspondence. It supplies a control for further reconstruction, while evidence from additional exact pairs is needed to generalize.

### Validation results

Six offline test methods passed. They exercise four genuine 416-byte exports, checksum validation, capacity and Rslow field roundtrips, exact J3S UEFI/Linux correspondence, malformed or duplicate input rejection, range rejection and CLI reproducibility. Tested nominal values are 5037 mAh (J3S), 8688 mAh (Nabu), 3588 mAh (Alium) and 6489 mAh (Goertek).

A genuine PM855GUI 1.0.0.14 [Goertek 6100 mAh export](https://github.com/LineageOS/android_kernel_sony_sm8250/blob/13be394703f92866a699cd8e83b60ef03b4e8786/arch/arm64/boot/dts/qcom/fg-gen4-batterydata-goertek-6100mah.dtsi) expands the comparison corpus. It declares 4.35 V and a 35 kOhm battery ID. Its 6489 mAh internal value also demonstrates why declared and internal capacity must be recorded separately. These offline checks establish file-format consistency. BN61 electrical characterization and curve encoding remain pending.

## Expanded encoding study (2026-12-03)

The [numeric decoder audit](GEN4-NUMERIC-DECODER-AUDIT.json) compares compiled source C with an integer translation for all 65536 possible words in each of two formats. There are zero integer mismatches. The real-valued probe differs by at most 1.562 micro-units for the legacy format and 1 micro-unit for the generic signed format because it omits source integer rounding. The generic function establishes a number representation. Its output unit and use as a Gen4 OCV coefficient remain hypotheses.

The [single-polynomial probe](../../tools/probe_gen4_single_polynomial.py) evaluated 4954656 layouts per QG branch, or 9909312 branch evaluations. It varies degree, byte order, position, stride, numeric representation, SOC coordinates and fixed output scale. It selects with Alium at 25 C, then applies the unchanged hypothesis to MLP. The [experiment summary](GEN4-EXPANDED-OCV-EXPERIMENT.json) records source URLs, hashes and the independent-profile residuals.

The lowest unfiltered Alium residual interprets the known capacity word as an OCV polynomial constant. This is a semantic false positive. Excluding coefficient bytes overlapping mapped Rslow and capacity fields leaves 4648112 layouts per branch. The selected V2 candidate has 127.351 mV RMSE on Alium and 171.159 mV on MLP, with maximum residuals of 494.875 and 395.844 mV. The V1 selection performs substantially worse on MLP and consumes a known Rslow control byte. Joint exploratory selection has 150.854–158.151 mV RMSE across the two references, but uses both datasets to select the layout. No tested single-polynomial layout reconstructs these references precisely. Piecewise and compressed representations remain unresolved.

The [Sony community module audit](SONY-GEN4-PROFILE-COPY-AUDIT.json) checks twelve modified aging-level profiles against their source arrays. Each modification retains the other pack's first 412 bytes and changes only the two capacity bytes at 412–413. Both source 4400 mV profiles match pinned Sony OEM payloads. This module supplies examples of capacity edits and source copying. It supplies no QG-to-Gen4 curve encoder.

The expanded probe's vector decoders were checked against the scalar source-format implementations over all 16-bit words. Additional checks verify polynomial order, source hashes and the known-capacity false positive. All artifacts are offline research reports. Exact-pack BN61 characterization, the profile curve map and a quantified model error remain pending.

## To do da BN61 / Gen4 (2026-12-03)

O obxectivo é saber se se pode obter un perfil Gen4 defendible para a NOHON BN61 no alioth. Hai dúas tarefas que poden avanzar en paralelo: identificar o formato nunha referencia pública e obter datos do pack real. O traballo no repositorio segue sendo offline.

| Orde | Que falta | Como averigualo | Que pecha o paso |
|---|---|---|---|
| 1A | Límite e tensión física do pack | A etiqueta do modelo comprado indica 4,45 V. Verificar a revisión e o lote da unidade, obter a ficha correspondente e pedir ao laboratorio unha lectura calibrada nos bornes. Se o laboratorio reproduce unha condición de funcionamento dentro do límite confirmado, emparellar a medida física e a telemetría por hora, corrente e temperatura. | Informe con límite, instrumento, incerteza e condicións de medida. A captura histórica de 4,498523 V queda separada mentres se descoñeza o estado do módulo BMS anterior. |
| 1B | Unha referencia que permita illar unha curva | Buscar documentación de PM855GUI/PM8150GUI ou dúas exportacións do mesmo pack, coa mesma ferramenta e cun único cambio coñecido na curva. Fixar versión, fontes e hashes antes de comparar. Alium Jun15 serve para explorar con QG, mentres que MLP de datas próximas serve de contraste parcial. | Par controlado con cambio coñecido e rastrexable. |
| 2 | Interpretación OCV e modelo dinámico Gen4 | Comparar as exportacións controladas por enderezo. Anotar posición, orde dos bytes, escala, coordenadas SOC e temperatura. Ensaiar nós non uniformes ou segmentos con bases locais cando haxa evidencia que permita acoutalos. Rastrexar o consumidor QG `BPIOCXVAR` para resolver o significado dos Z/Y ou obter a súa especificación. | A mesma regra reproduce outra exportación reservada e segue explicando que campos cambian e por que. Os residuos publícanse por SOC e temperatura. |
| 3 | Curvas da BN61 exacta | Co límite do pack confirmado, obter do fabricante ou laboratorio OCV en repouso fronte a SOC e temperatura, capacidade, resposta a pulsos ou impedancia e curva NTC. Rexistrar tolerancias, condicións e mostras independentes. | Datos trazables do mesmo pack ou lote, suficientes para axustar e verificar por separado. As curvas M703 quedan como comparación. |
| 4 | Candidato offline e erro | Cun exportador ou mapa validado, reproducir perfís de referencia e comparar o modelo candidato cos puntos BN61 reservados. Medir RMSE, erro máximo e erro de SOC por tramo. Acordar as tolerancias antes de avaliar. | Informe reproducible con fontes, métricas e límites de uso. A validación estrutural soamente acredita o formato. |
| 5 | Revisión do destino | Identificar o kernel e DTBO exactos de Butterflies e seguir a selección do perfil, JEITA, o control do cargador e FFC. Contrastalos co límite verificado e co informe do laboratorio. | Evidencia separada para a calibración e para as proteccións de carga. |
| 6 | Excel mestre | Localizar a copia actual de `Investigacion BN61` na Biblioteca e incorporar as ligazóns e os hashes. | Comprobar que se modificou o mestre correcto. A letra `E:` é a gravadora de CD. |

### Proba nova de táboas e incrementos OCV

O [programa](../../tools/probe_gen4_ocv_tables.py) e o [resultado con hashes](GEN4-OCV-TABLE-EXPERIMENT.json) cobren 719680 combinacións. Proban táboas de tensión de 16 bits, desprazamentos de 8 bits con base de 16 bits e incrementos acumulados con e sen signo. Cada hipótese usa nós equidistantes de SOC, interpolación lineal e escalas fixas. Os bytes xa identificados de Rslow e capacidade quedan excluídos. O programa pódese executar con `python tools/probe_gen4_ocv_tables.py reference-folder`, coas catro entradas fixadas no resultado.

| Curva a 25 °C | RMSE en Alium, onde se escolleu a hipótese | RMSE en MLP coa mesma hipótese | Erro máximo en MLP |
|---|---:|---:|---:|
| V1 | 91,1 mV | 2097,7 mV | 2657,6 mV |
| V2 | 114,2 mV | 115,4 mV | 390,4 mV |

As táboas de valores absolutos e as de desprazamento respecto dunha base non superaron o filtro de forma en Alium. Os mellores incrementos de V1 tampouco superaron ese filtro en MLP. A selección conxunta exploratoria dá 104,0 mV (V1) e 114,8 mV (V2), usando ambas as referencias para escoller. Os controis de decodificación con secuencias coñecidas e a repetición do informe pasaron. O resultado descarta esta familia de táboas equidistantes como reconstrución precisa das curvas publicadas. Os erros pertencen ás hipóteses e referencias do ensaio. O erro do pack BN61 segue por medir.

### Etiqueta NOHON XM-X3 BN61 (2026-12-03)

O comprador identifica o modelo da imaxe como o que adquiriu. A imaxe mostra a variante NOHON `XM-X3`, modelo de batería `BN61`, marcada como `加強版` (versión reforzada).

| Campo | Valor impreso |
|---|---|
| Tensión nominal (`标准电压`) | 3,87 V |
| Límite de tensión de carga (`充电限制电压`) | 4,45 V |
| Capacidade e enerxía asignadas (`额定容量`) | 5850 mAh / 22,6 Wh |
| Capacidade e enerxía típicas (`典型容量`) | 6000 mAh / 23,2 Wh |
| Norma e fabricante impresos | GB 31241-2014 · 深圳市诺希实业有限公司 (Shenzhen NOHON Industrial Co., Ltd.) |

O catálogo comercial de `nohon.co` para Xiaomi X3 tamén publica 3,87 V, 4,45 V e 5850 mAh. A vinculación coa variante exacta e o lote segue pendente. [Ficha comercial](https://nohon.co/product/nohon-replacement-battery-for-xiaomi-x3/?v=d41d8cd98f00).

**Procedencia.** Imaxe achegada polo comprador, PNG de 177145 bytes. SHA-256 `d811632301ea906138fdeb6d7cfaf1d8bb45f6da3270ef0ba23638f5460fed21`. A copia da imaxe queda no espazo de traballo local. O rexistro público conserva a transcrición e o hash. O lote e a revisión da unidade física quedan por comprobar.

**Lectura histórica.** Os 4,498523 V reportados polo BMS están 48,523 mV por riba dos 4,45 V impresos. A diferenza compara telemetría e etiqueta. A tensión física nos bornes e o efecto do módulo BMS anterior seguen por verificar. Mantense pendente a ficha técnica da revisión adquirida e a medición calibrada antes de calquera proba de carga. Os 5850 mAh asignados e os 6000 mAh típicos son datos de etiqueta. A curva OCV–SOC e os parámetros de impedancia requiren a caracterización do pack.

### 1B · Revisión de exportacións Gen4 (2026-12-03)

Comparei 24 instantáneas de fontes fixadas por commit (22 blobs Git e 18 perfís distintos) en 18 pares. O [comparador](../../tools/compare_gen4_source_pairs.py) verificou a identidade Git das fontes e os checksums dos perfís. O [informe](GEN4-SOURCE-PAIR-AUDIT.json) inclúe os SHA-256, as referencias de orixe e o comando de reprodución. A segunda execución devolveu os mesmos bytes no informe.

| Par | Bytes distintos de 416 | Resultado |
|---|---:|---|
| Alium 7 feb. → 15 xuño de 2018 | 28 | Cambios na primeira parte do perfil e en Rslow. Tamén varían a versión da ferramenta e outros metadatos. |
| Alium 15 xuño → 6 ago. de 2018 | 35 | Só cambian os bytes 2–55 (posicións contadas desde cero), nas palabras SRAM 66–69, 71–76 e 84–92. Os bytes 56–415, a palabra de capacidade (3588 mAh) e o Rslow normal coinciden. Cambian a versión de PM855GUI e o metadato de Rslow en frío. |
| Alium 6 ago. → 24 set. de 2018 | 151 | A mesma versión de PM855GUI (1.0.0.10) modifica de novo esas zonas e outras adicionais. Coinciden os bytes 324–415. |
| Alium, dous cambios documentados de JEITA e política de carga | 0 en ambos | Controis negativos. Cambia a configuración no DTSI e mantense íntegro o perfil. |
| MLP 27 mar. → 24 set. de 2018 | 301 | Mudan a ferramenta e a capacidade codificada. |
| Sony OEM pdx203 e pdx206, niveis de envellecemento contiguos | 242–272 | Dez comparacións. Cada paso combina cambios de caracterización e parámetros do perfil. |

Qualcomm documenta que os 24 primeiros bytes iniciais serven para recoñecer o perfil cargado, porque outras palabras poden cambiar despois da carga. A documentación revisada non identifica unha rexión OCV neses primeiros bytes. [Cambio no driver de identificación do perfil](https://github.com/LineageOS/android_kernel_xiaomi_surya/commit/308cb81a9a9501dcc9c60b0f3665e305e4b8e6f9).

Hai tamén catro coincidencias exactas entre exportacións PM855GUI en `BATTERY.PROVISION` e DTSI de Linux. En Alium (24 set. 2018), McNair/MLP (21 xan. 2019), Ascent (28 feb. 2019) e ATL (14 maio 2019) coinciden os 414 bytes do perfil. O DTSI leva os dous bytes finais a cero e o checksum coincide en cada par. A coincidencia McNair/MLP acredita a identidade dos bytes deses ficheiros. [Comparación UEFI/Linux con fontes e hashes](GEN4-UEFI-TRANSPORT-AUDIT.json).

**Estado 1B**. O par Alium de xuño–agosto localiza tres zonas sensibles á revisión, con cambios en máis dunha variable. A busca en fontes públicas revisadas segue sen un mapa oficial de OCV nin un par co cambio de entrada illado. Para pechar o punto fan falta o ficheiro de caracterización base, dúas exportacións idénticas que demostren a repetibilidade e unha exportación coa mesma ferramenta e un único cambio OCV coñecido. Reservar unha segunda variación coñecida para verificar a posición e a escala. Todos estes ensaios son de ficheiros en PC.

## Peche parcial do piloto offline (2026-12-03)

### Telemetría e criterios de medida

O [verificador](../../tools/audit_bn61_terminal_evidence.py) reproduce os 12 casos do piloto de novembro coa matriz histórica fixada por SHA-256. Engade 12 controis sintéticos para a incerteza dunha futura medida nos bornes. Os **24 resultados coincidiron co esperado**, e os 14 tests do piloto orixinal tamén pasaron. A execución repetida devolveu os mesmos bytes. Comprobouse o hash da foto local e que se rexeita un ficheiro co hash incorrecto.

A repetición preserva os **4,498523 V** como lectura histórica do BMS, **48,523 mV** por riba dos **4,45 V impresos**. O estado do módulo na hora da captura segue indeterminado. O informe clasifica esa captura como alerta de telemetría, fóra da referencia limpa. O control da palabra 23 volveu dar **4,439948 V** e **4,489997 V** para 4440/4490 mV. A coincidencia comproba a conversión da referencia e deixa FFC efectivo e tensión física pendentes.

| Evidencia para unha lectura física | Saída do control offline |
|---|---|
| O extremo superior do intervalo está no límite aplicable ou por debaixo | Dentro do límite para ese punto rexistrado |
| O intervalo inclúe o límite e esténdese por riba | Indeterminado pola incerteza |
| O extremo inferior do intervalo está por riba do límite | Por riba do límite para ese punto rexistrado |
| Falta identidade, ficha aplicable, calibración ou incerteza válida | Expediente bloqueado ou incompleto |

O intervalo é o valor medido máis e menos a incerteza expandida declarada polo laboratorio. Os valores dos doce controis son de exemplo. A saída real segue `STOP_NO_PROFILE_NO_CHARGE`.

```text
python tools/audit_bn61_terminal_evidence.py research/battery/BN61-TERMINAL-EVIDENCE-FIXTURE.json
python tools/test_bn61_offline_pilot.py
```

[Entradas e fonte da etiqueta](BN61-TERMINAL-EVIDENCE-FIXTURE.json) · [Informe da execución local](BN61-TERMINAL-EVIDENCE-RUN.json). Co orixinal da foto local, o argumento opcional `--label-image` verifica o seu SHA-256. A saída reproducible sen a foto leva o campo de verificación local a `null`.

| Artefacto | SHA-256 |
|---|---|
| Verificador | `68401ccf638c158e204ceef88acbd6a7972e237832e9cf6c4fdb8c23336b810c` |
| Ficheiro de entradas | `a3946c0962e0266f8a264c16aee2ad83692e0823dac7a71c7aea8c1a61063911` |
| Informe coa foto verificada | `f6df82916c2d6e47142dbc71ad512a83753292dd9abd858e9712f74ac859db4c` |
| Saída sen foto (finais de liña LF) | `7e606de1c02f86697e6a86d1f7e1501ce1c98c1b082249dbebde34bd8d2d11f9` |

### Documentación que pecha a medida física e a caracterización

- **Fabricante.** Modelo interno da célula, revisión e lote do pack; ficha versionada que confirme límite de tensión, correntes e temperaturas permitidas, método de capacidade, pinout, NTC e ID. Un resumo UN 38.3 pode axudar a rastrexar a identidade mediante modelo, laboratorio e número de informe. [Manual de probas da UNECE](https://unece.org/transport/dangerous-goods/rev8-files).
- **Laboratorio.** Medición inicial nos bornes por persoal cualificado, sen cargar, antes de preparar calquera proba de carga. Para verificar o resultado fan falta identificación da unidade e dos puntos medidos, data, estado da célula, temperatura, instrumento, calibración, incerteza expandida e o seu factor de cobertura. Só comparar con telemetría cando ambos rexistros estean emparellados en tempo e condicións.
- **Curvas.** Ficheiros brutos de OCV–SOC e resposta dinámica por temperatura, con condicións e mostras identificadas. Para un Gen4 reproducible, conservar entradas, ferramenta e versión, PMIC aplicable, exportación completa, checksum e par de probas que cambie unha soa variable.

A busca do modelo exacto nas fontes públicas revisadas segue sen localizar unha ficha técnica de célula nin un informe de ensaio XM-X3 BN61 que identifique o lote. O catálogo de `nohon.co` queda como evidencia comercial de afiliación pendente. A etiqueta achegada e os hashes xa están no rexistro.

### Deduplicación das fontes UEFI

O arquivo de Aloha para UMI e o de SwedMlite teñen o mesmo blob `0fa28eacc471caca7b58e0bfd3772ced89d30b83`. Os catro emparellamentos cos DTSI de Linux seguen verificados e engaden cero caracterizacións independentes a partir do espello. [Informe UEFI/Linux actualizado](GEN4-UEFI-TRANSPORT-AUDIT.json).

### Paso 5 · Auditoría da compilación arquivada de Butterflies

Recuperei e recalculei os SHA-256 do ZIP local `Butterflies-MIUI-HOS-15-11-5K-noroiSU-manager.zip` (`6d01b10695957e82ed628f13a4090579d7d6ded6c7ccab96ca068eac04c492f5`), do seu `Image` (`1707388dbf7108d9a9b68c2a28847c589a671579ea1367713447d356b8835480`) e das dúas DTBO. O rexistro gardado de alioth do 02/12 coincide coa cadea de versión e data de compilación do Image (`4.19.325-qti-kinoue64-g8ceb7724ea48`, 15/11). O estado actual e as imaxes aplicadas nese arranque seguen por confirmar.

No FDT marcado como alioth da variante `5k/dtbo.img`, o cargador declara FV máxima de **4,46 V** e FV non-FFC de **4,45 V**. Os pares FV/FCC six-pin son **4,25 V/6,000 A**, **4,45 V/5,400 A** e **4,46 V/3,536 A**. O nodo do perfil contén **J3S Sun de 5000 mAh**, 416 bytes e limiar FFC do gauge de **4490 mV**. A variante principal do ZIP ten os mesmos valores inspeccionados nos nodos equivalentes. A táboa do cargador e o limiar do gauge pertencen a campos distintos e os 4,46 V superan o límite de 4,45 V impreso na NOHON.

A implementación SMB5 de referencia procesa os pares como votos FV/FCC, con control de FFC por estado e condicións de carga. O getter Gen4 de referencia devolve un booleano para `FASTCHARGE_MODE`, polo que os `4440` históricos non identifican FFC efectivo. Os votos efectivos, o pinout físico do pack e a compilación exacta do `-6K` seguen abertos. O [informe do ZIP e dos blobs fonte](BN61-BUTTERFLIES-5K-ARCHIVE-AUDIT.json) recolle os nodos, os hashes e as diferenzas de procedencia das consultas. SHA-256 do informe `91b91feda216912c76219a5dcffe65fbc4deb0a1c4da8be0a98b57468da122b8`.

### Excel mestre

A comprobación das sesións de documento, das páxinas e espazos accesibles e das rutas locais do proxecto non deu acceso ao mestre da Biblioteca. A copia localizada é o snapshot de auditoría de novembro, con SHA-256 `cf143df3e52404e5ef72684c1a9404d23a6cc5a69972902e7a60376f7724290b`. A actualización agarda o acceso á copia canónica.

## Butterflies Orchid (2026-12-04)

### Identidade da compilación e cambios ligados á batería

O propietario comunica que instalou a actualización. Localicei `butterflies-orchid_MIUI-HOS_01-12-5k.zip`, comprobado por CRC e SHA-256 `958e4a50c0705af12175aa4bfb9338400be12f739ce9fc27b8d5d625e5eab3d9`. O `Image` dá `549c13dae68c5c431265b8f4861fd739b10c4aad6943fa2654db2f3e61d62053` e anuncia `4.19.325-qti-kinoue64-g3d57993f58d2` do 01/12/2026. O sufijo resolve ao [commit Orchid de `lineage-mocca`](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/commit/3d57993f58d2f6901c82afd3ac6ad9038f66e113). O do ZIP do 15/11 resolve ao [commit anterior](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/commit/8ceb7724ea4848c56641fa75b349e7601c865873). Os identificadores ligan as fontes e os banners. A reprodución binaria completa e a asociación co arranque actual seguen pendentes.

- **Arquivo.** Entre as entradas comúns só cambia o `Image`. Os dous DTBO, o DTB, o instalador e as ferramentas coinciden byte a byte. A copia anterior trae ademais un APK de xestor. A repetición do informe deu o mesmo SHA-256.
- **Configuración de alioth.** O DTBO idéntico conserva o J3S Sun **5000 mAh**, six-pin, FV **4,45 V sen FFC** e **4,46 V máxima configurada**. O nodo J3S segue declarando **4490 mV** como limiar FFC do gauge. As cifras pertencen a campos distintos e os 4,46 V seguen por riba dos 4,45 V impresos na NOHON.
- **Código.** Comprobáronse os blobs Git de **28 instantáneas de 14 rutas** dos dous commits. Doce rutas coinciden, incluídas SMB5, JEITA, o enum, o código sysfs e os DTSI inspeccionados. A diferenza en Gen4 libera a referencia do nodo ao saír por erro na lectura do Device Tree. A outra diferenza é a retirada de `CONFIG_NOMOUNT=y` deste defconfig. [Cambio Gen4](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/blob/3d57993f58d2f6901c82afd3ac6ad9038f66e113/drivers/power/supply/qcom/qpnp-fg-gen4.c#L6746).
- **Telegram.** A consulta dos temas de [RezzAlioth](https://t.me/rezzalioth) quedou pendente de acceso. A atribución desta compilación baséase no ZIP local e no repositorio fonte do desenvolvedor.

### Resolución do cruzamento dos atributos FFC

`power_supply_show_property()` escolle o enum polo índice de `attr` na táboa. Os mesmos índices producen este mapa nas dúas compilacións auditadas. [Índice no lector](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/blob/3d57993f58d2f6901c82afd3ac6ad9038f66e113/drivers/power/supply/power_supply_sysfs.c#L142) · [Táboa sysfs](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/blob/3d57993f58d2f6901c82afd3ac6ad9038f66e113/drivers/power/supply/power_supply_sysfs.c#L667) · [Enum](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/blob/3d57993f58d2f6901c82afd3ac6ad9038f66e113/include/linux/power_supply.h#L437) · [Getters Gen4](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/blob/3d57993f58d2f6901c82afd3ac6ad9038f66e113/drivers/power/supply/qcom/qpnp-fg-gen4.c#L5378).

| Atributo en `bms` | Índice | Que devolve no código comprobado |
|---|---:|---|
| `fastcharge_mode` | 267 | `VBATT_FULL_VOL`, limiar normal en mV |
| `vbatt_full_vol` | 276 | `FASTCHARGE_MODE`, indicador do gauge 0/1 |
| `fcc_vbatt_full_vol` | 277 | `FFC_VBATT_FULL_VOL`, limiar FFC en mV coa grafía `fcc` |
| `constant_charge_voltage` | 33 | Valor descodificado de `FG_SRAM_VBATT_FULL` |

O par histórico `4440 / 1` é coherente con este cruzamento. A compilación e o módulo activos o 08/11 quedan por identificar. `battery/voltage_now` conserva o índice propio 12. SMB5 delega no BMS e Gen4 le a tensión do gauge cando hai batería presente. A permutación dos nomes FFC deixa aberta a explicación dos **4,498523 V** históricos. [Delegación SMB5](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/blob/3d57993f58d2f6901c82afd3ac6ad9038f66e113/drivers/power/supply/qcom/qpnp-smb5.c#L3096) · [Lectura Gen4](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/blob/3d57993f58d2f6901c82afd3ac6ad9038f66e113/drivers/power/supply/qcom/qpnp-fg-gen4.c#L5248).

O [verificador](../../tools/audit_power_supply_sysfs_order.py) comprobou 297 índices antes do primeiro bloque condicional, repetiu a saída byte a byte, superou o control sintético de ordenación e rexeitou unha táboa cunha entrada perdida. Reprodúcese descargando o header e o fonte sysfs fixados no [informe](BN61-BUTTERFLIES-ORCHID-AUDIT.json) e executando `python tools/audit_power_supply_sysfs_order.py power_supply.h power_supply_sysfs.c`. SHA-256 do informe `c7b1e64f935a1b175122bead301d308d4c38b9ec8e9ac86925352503c6ad0ee0`.

### Comprobación práctica que queda dispoñible

ADB no PC completou a consulta sen dispositivos e sen anuncios ADB sen fíos. A primeira mostra pode facerse só en lectura en Termux, co teléfono xa desconectado do cargador. `usb/online=0` xunto con `battery/status=Discharging` serve de control de contexto. Un dato ausente deixa a condición como indeterminada. Se o kernel coincide e se poden ler os atributos, esta mostra permite asociar o tipo de batería reportado e comprobar se as lecturas cadran coa táboa. A SRAM activa, os votos efectivos de carga e a tensión física requiren evidencia separada. Quedan pendentes o perfil real BN61, a ficha do lote e a medición calibrada antes de calquera proba de carga.

### Changelog do 01/12 e comprobación do Image

O changelog transcrito polo usuario identifica Orchid como MIUI/HOS e anuncia a fusión CLO `LA.UM.9.15.2.c29-02000-KAMORTA.QISI14c26.0`, NoMount 2.3.1 e o cambio de `uname` para certos procesos. A revisión previa do DTBO e das rutas de batería segue sendo a evidencia da configuración de carga. [Changelog indicado na publicación](https://t.me/vanillasecrettouch/75/339).

- **Identificación en execución.** O código do commit fixa o release simulado en 5.15.190 para a opción 5.15. Só o aplica no syscall `newuname` a catro nomes de proceso con UID 0. `/proc/version` le o release UTS por outra ruta. Os dous Image examinados inclúen o literal 5.15.190 e a mensaxe de rexistro do cambio. Para ligar unha captura de Termux ao ZIP, conservar `/proc/version` e o identificador do dispositivo. [Implementación de uname](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/blob/3d57993f58d2f6901c82afd3ac6ad9038f66e113/kernel/sys.c#L1243) · [Implementación de /proc/version](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250/blob/3d57993f58d2f6901c82afd3ac6ad9038f66e113/fs/proc/version.c#L9).
- **Configuración incrustada.** A descompresión directa de IKCONFIG dos dous Image devolveu 172671 bytes idénticos, SHA-256 `1f8c81f20ea5b55de44ced2b9bf588011c56b666f6770a408eaf369c94bfd605`. Ambas conteñen `CONFIG_IKCONFIG=y` e `CONFIG_IKCONFIG_PROC=y`. A opción `CONFIG_NOMOUNT` está ausente no texto incrustado dos dous binarios. Os dous Image conteñen cadeas NoMount e Orchid engade unha cadea de diagnóstico `export_ops`. Isto deixa a versión NoMount 2.3.1 como declaración das notas e a activación como dato que requiriría observar o arranque actual.

### Orde para unha proba real

| Orde | Proba | Criterio de peche |
|---|---|---|
| 1 · Hoxe | Captura sen cargador no POCO F3 | Confirmar `alioth` ou `aliothin` e o banner `g3d57993f58d2` se coincide con Orchid. Gardar `battery_type`, datos crus de tensión, corrente, temperatura, SOC e os tres atributos FFC. Confirmar `Discharging` e USB offline no rexistro. Conservar como indeterminado calquera control de contexto ausente. |
| 2 · Identidade en uso | Contrastar o tipo reportado co DTBO e documentar o módulo BN61 activo | Gardar a versión do módulo e o perfil observado. Se o tipo di `j3ssun_5000mah`, documentar a identificación reportada polo BMS; o hash DT e o contido activo SRAM seguen sendo evidencias distintas. |
| 3 · Seguridade física | Confirmar pack e revisión e medir nos bornes antes de calquera proba de carga | Ficha do fabricante aplicable á unidade e medición por laboratorio con instrumento, incerteza e contexto. Emparellar con sysfs no mesmo instante cando sexa viable. A captura histórica de 4,498523 V permanece como telemetría. |
| 4 · Calibración BN61 | Conseguir unha exportación Gen4 con procedencia da célula ou validar o formato cun ensaio controlado e obter as curvas da unidade | Contrastar OCV–SOC, capacidade, resposta dinámica e NTC cun conxunto de datos independente. Fixar co laboratorio o erro aceptable antes de axustar. Manter as referencias do J3S e M703 como controis. |
| 5 · Revisión previa á proba de carga | Verificar o comportamento de límites, FFC, six-pin e JEITA no destino exacto | Avaliación técnica do pack, perfil e límites, con protocolo de laboratorio e criterio de parada. Estado actual do piloto de carga: bloqueado. |
