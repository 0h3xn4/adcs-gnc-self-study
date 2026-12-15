# Buying the hardware in Germany

**Researched:** 9 Dec 2026 (low-cost whoop kit). **Rule:** German shops
only, no marketplaces (no Amazon, eBay, AliExpress, and no partner-seller
listings inside shops).

**How reliable is this?** The shop pages could not be opened from the
research environment. Every price and stock state comes from a
search-engine snapshot of the shop's own product page. Snapshots are often
old, and some disagree (both values are shown). Only the board facts of the
Flywoo GOKU AIO were read directly (ArduPilot board README and pin-out).
**Open each link and check price, stock and the exact variant before you
order.** Prices include 19 % VAT, without shipping. Where a shop showed a
net price only, the gross value was calculated (× 1.19).

## Drone

| Part | Shop | Product | € | Alternative |
| --- | --- | --- | --- | --- |
| AIO flight controller | [n-factory.de](https://n-factory.de/Flywoo-GOKU-F405-HD-1-2S-12A-ELRS-AIO-V2-ICM42688_1) | Flywoo GOKU F405 HD 1-2S 12A ELRS AIO V2, **ICM42688** version: STM32F405, ICM-42688-P, DPS310/SPL06 baro, 8 MB flash, ELRS on USART1, 12 A ESC (BLHeli_S/Bluejay, DShot), SDA/SCL and UART4 pads, boot button, 4.9 g | 78.94 (79.94 also seen; stock unclear) | [Flywoo GOKU F405 HD 1S 5A AIO V2 ICM42688](https://www.fpv24.com/en/flywoo/flywoo-goku-f405-hd-1s-5a-aio-v2-flight-controller-icm42688-with-elrs) (fpv24, 68.90; 5 A ESC, marginal for 1102 motors) |
| Frame, 75 mm | [n-factory.de](https://n-factory.de/BetaFPV-Meteor75-Pro-Frame-Black_1) | BetaFPV Meteor75 Pro frame, 25.5 mm FC mount | 9.90 (5.95 also seen) | |
| Motors ×4 (1S) | [n-factory.de](https://n-factory.de/BetaFPV-LAVA-1102-14000KV-Brushless-Motor-en) | BetaFPV 1102 14000KV, 4-pack (listed on this page). Check the KV first: see the motor row in drone.md (BetaFPV's own 1S Meteor75 Pro uses 22000 KV) | 41.95 / 4 | LAVA 1102 14000KV, 13.95 each |
| Props, 45 mm, 2 sets | [n-factory.de](https://n-factory.de/Whoop-Props) | HQProp 45 mm 3-blade, 1.5 mm shaft | 1.99 / set | Gemfan 45 mm-3 ([fpv24](https://www.fpv24.com/en/gemfan/catalog), 3.90 / set) |
| LiPo 1S ×4 | [n-factory.de](https://n-factory.de/BetaFPV-LAVA-Series-1S-II-95c-Battery-BT20-580mAh-4PCS) | BetaFPV LAVA II 1S 580 mAh 95C, BT2.0, LiHV, 4 pcs | 26.95 (24.95 also seen) | [BetaFPV BT2.0 450 mAh, 4 pcs](https://www.fpv24.com/en/betafpv/betafpv-lipo-bt2-0-450mah-1s-30c-4-pieces) (fpv24, 16.90–20.90) |
| Charger, 1S, USB | [n-factory.de](https://n-factory.de/BetaFPV-1S-LiPo-V2-Ladegeraet-BT20-PH20-USB-C) | BetaFPV 6-port 1S charger V2, BT2.0/PH2.0, USB-C | 22.95 (23.90 also seen) | [VIFLY WhoopStor V3](https://n-factory.de/VIFLY-WhoopStor-V3-1S-Charger-Discharger-BT20PH20) (n-factory, 33.95–36.95; adds storage discharge) |
| LiPo safety bag | [n-factory.de](https://n-factory.de/n-Factoryde-Black-Battery-Safe-Bag-en) | n-Factory Black Battery Safe Bag 23 × 30 cm | 7.95 (6.69 also seen) | [TBS LiPo Bag](https://n-factory.de/TBS-LiPo-Bag) (n-factory, 8.98) |
| ELRS radio (kill switch) | [n-factory.de](https://n-factory.de/RadioMaster-Pocket-Crush-ELRS-Remote-Control-EU-LBT) | RadioMaster Pocket Crush ELRS **EU-LBT**, EdgeTX (needs 2 × 18650 cells, not included) | 77.95 | [RadioMaster Pocket ELRS EU-LBT](https://n-factory.de/RadioMaster-Pocket-ELRS-Remote-Control-EU-LBT) (n-factory, 84.94) |
| 18650 cells ×2 | [berrybase.de](https://www.berrybase.de/en/digibuddy-akku-18650-sanyo-zelle-li-ion-2550-mah-3-7-v-pcb-geschuetzt-2er-pack) | digibuddy 18650 Sanyo 2550 mAh, PCB-protected, 2-pack | 16.90 | [Panasonic NCR18650GA](https://www.berrybase.de/en/panasonic-ncr18650ga-lithium-ion-battery-3450mah-flat-top), unprotected (BerryBase, 6.90 each) |

The receiver is part of the AIO board. There is no separate receiver.

## Sensors

| Part | Shop | Product | € | Alternative |
| --- | --- | --- | --- | --- |
| Magnetometer (Module 6) | [berrybase.de](https://www.berrybase.de/en/gy-271-qmc5883-magnetic-field-meter-compass-module) | GY-271 compass module, QMC5883L, I2C | 3.80 | [Adafruit MMC5603](https://eckstein-shop.de/Adafruit-Triple-Axis-Magnetometer-MMC5603-Module-STEMMA-QT-Qwiic-EN) (Eckstein, 7.95) |
| Optical flow and range (Modules 9–10) | [premium-modellbau.de](https://www.premium-modellbau.de/matek-3901-l0x-optical-flow-und-lidar-sensor-fuer-inav) | Matek 3901-L0X: PMW3901 flow + VL53L0X range 0.08–2 m, UART (MSP v2), 4.5–5.5 V, 2–4.5 g | 42.90 | [Holybro PMW3901](https://www.premium-modellbau.de/holybro-pmw3901-optical-flow-sensor-19005) (flow only, 29.90) |

## Stands, tools and safety

| Part | Shop | Product | € | Alternative |
| --- | --- | --- | --- | --- |
| Hinge stand: 2 bearings | [conrad.de](https://www.conrad.de/de/reely-miniaturkugellager-chromstahl-innen-durchmesser-3-mm-aussen-durchmesser-8-mm-drehzahl-max-65000-umin-221994.html) | Reely miniature bearing 3 × 8 mm | 2.99 each | [623 2RS, 3 × 10 × 4](https://www.kugellager-shop.net/623-2rs-623rs-kugellager-3x10x4-10x3x4-mm-miniaturlager.html) (kugellager-shop.net, 1.00 each) |
| 3-DOF stand: ball joint | [modellbau-berlinski.de](https://www.modellbau-berlinski.de/rc-fahrzeuge-und-zubehoer/autos-und-zubehoer/ersatz--und-tuningteile/tamiya/tt-02/kugelkOEpfe-5-mm-_10) + [socket](https://www.modellbau-berlinski.de/rc-fahrzeuge-und-zubehoer/autos-und-zubehoer/ersatz--und-tuningteile/tamiya/tt-02/6-einstellstuecke-5-mm) | Tamiya 50592 5 mm ball, M3 (10) + Tamiya 50596 5 mm socket (6) | 5.35 + 3.00 | |
| Multimeter (skip if you have one) | [conrad.de](https://www.conrad.de/de/p/voltcraft-vc130-1-hand-multimeter-digital-cat-iii-250-v-anzeige-counts-2000-1090519.html) | Voltcraft VC130-1 | ≈ 21.99 (20.16 also seen) | [PeakTech 1035](https://m.reichelt.de/multimeter-digital-2000-counts-peaktech-1035-p75319.html) (reichelt, 19.80) |
| Safety glasses (EN 166) | [conrad.de](https://www.conrad.de/de/p/toolcraft-1781068-schutzbrille-klar-din-en-1781068.html) | Toolcraft, clear | ≈ 3.99 | [uvex x-fit](https://www.obi.de/p/1079664/uvex-schutzbrille-x-fit) (OBI, 10.49) |

From home: a 3 mm rod or M3 threaded rod, a small wooden block and base,
thin string for the tether, a blanket as landing surface, a USB-C cable.

## Optional

| Part | Shop | Product | € |
| --- | --- | --- | --- |
| Debug probe (step debugging) | [reichelt.de](https://www.reichelt.de/nucleo-64-arm-cortex-m0-stm32-f0-serie-nucleo-f030r8-p154273.html) | NUCLEO-F030R8 (on-board ST-LINK, can also debug an external SWD target) | 14.30 |
| Debug probe, stand-alone | [eckstein-shop.de](https://eckstein-shop.de/stlink-v3minie_1) | STLINK-V3MINIE | 35.69 |
| Thrust measurement | [conrad.de](https://www.conrad.de/de/soehnle-page-evolution-white-kuechenwaage-digital-waegebereich-max5-kg-weiss-1020781.html) | Soehnle Page Evolution kitchen scale, 5 kg / 1 g | 20.99 |

## Budget

| Group | € |
| --- | --- |
| Drone (AIO FC, frame, motors, props) | ≈ 135 |
| Power (4 packs, USB charger, bag) | ≈ 58 |
| Radio with EU-LBT and 2 cells | ≈ 95 |
| Sensors (magnetometer, flow and range) | ≈ 47 |
| Stands, multimeter, glasses | ≈ 40 |
| **Total** | **≈ 375** |
| Shipping from 5 shops (estimate) | ≈ 25–40 |

Without the multimeter: ≈ 353. The previous 5-inch kit cost about
€1,000–1,300 (see the git history of this file before v0.6.0).

**Cheaper still, with risks:**

- **BetaFPV Meteor75 Pro II without the DJI O4 unit**
  ([n-factory](https://n-factory.de/BetaFPV-Meteor75-Pro-DJI-O4-Brushless-Whoop-ELRS-en),
  93.95–99.95, ready built) instead of the four drone rows saves about
  €31. Risks: no documented I2C pads, so the magnetometer may not
  connect; new stock has a BMI270 IMU; no barometer listed.
- **BetaFPV LiteRadio 3 ELRS**
  ([fpv24](https://www.fpv24.com/en/betafpv/betafpv-lite-radio-3-radio-remote-control-elrs),
  37.90, built-in battery) instead of the Pocket Crush and cells saves
  about €57. Risk: no source shows that it can run the EU-LBT firmware.
  Do not use a radio without EU-LBT in Germany.

## Before you order: check these points

1. **IMU version.** The GOKU AIO exists with an MPU6000 and with an
   ICM-42688-P. Buy the **ICM42688** version.
2. **5 V for the flow sensor.** The Matek 3901-L0X needs 4.5–5.5 V at
   about 40 mA. Check on the GOKU pin-out that a 5 V pad can supply it
   on 1S.
3. **Fit.** Check that the 1102 motors and the GOKU (25.5 mm mount) fit
   the Meteor75 Pro frame, and that the props match the motor shaft
   (1.5 mm). Ask the shop if unsure.
4. **ELRS domain.** Flash the AIO's ELRS receiver to the EU domain
   (`EU_CE_2400`, LBT) with the ExpressLRS Configurator. Radio and
   receiver must use the same domain and the same ELRS major version.
5. **SWD.** No SWD pads are documented on the GOKU (top side). Plan to
   flash over USB DFU (hold the boot button while you plug in USB).
6. **Magnetometer chip.** Old GY-271 boards carry an HMC5883L, new ones a
   QMC5883L. The registers differ. Check the chip marking on arrival.
7. **18650 cells.** Protected cells are a few millimetres longer. Check
   that they fit the radio, or use flat-top unprotected cells with care.
8. **LiHV.** The LAVA II packs are LiHV (4.35 V per cell). Charge them
   only with a charger that supports LiHV.

## Rules in Germany (check the sources yourself)

- **Operator registration** at the Luftfahrt-Bundesamt (LBA) is required
  for drones of **250 g or more**, or lighter drones **with a camera** (a
  sensor that can capture personal data). This whoop is about 50 g and has
  no camera, so registration should not be needed. If you add a camera,
  register. [LBA](https://www.lba.de/DE/Drohnen/UAS_Betreiberregistrierung/UAS_Betreiberregistrierung_node.html)
- **Pilot competency:** privately built drones under 250 g may fly in
  subcategory A1; check whether a competency proof is needed for your
  case. [LBA](https://www.lba.de/DE/Drohnen/Fernpiloten/Anforderungen_Fernpiloten_node.html),
  [EASA FAQ](https://www.easa.europa.eu/en/the-agency/faqs/i-build-my-own-drones-privately-built-open-category)
- **Liability insurance is mandatory** for every drone in Germany
  (§ 43 LuftVG), also under 250 g; carry the proof.
  [DFS](https://uas-betrieb.dfs.de/homepage/en/information/general/minimum-age-and-mandatory-insurance/)
- **Radio:** 2.4 GHz is limited to 100 mW EIRP. Use **EU-LBT** ELRS
  hardware and firmware. [BNetzA](https://bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Frequenzen/Allgemeinzuteilungen/start.html)
- Whether these rules apply to **indoor, tethered** test flights (the
  course's flight stages) was not verified. Ask the LBA or your insurer
  before the first free hover.
