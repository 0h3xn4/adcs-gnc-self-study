# Drone track — hardware plan

**Status:** checked against German shops on 30 Nov 2026. Nothing to buy
before Module 2. Every part is available from German shops without
marketplaces (no Amazon, eBay or AliExpress): see
[sourcing-germany.md](sourcing-germany.md) for shop, product, link and
price of each item, the points to check before you order, and the German
rules for flying.

## Why a quadcopter

A quadcopter is the cheapest real 6-DOF vehicle with the same GNC chain as
a lander: IMU → attitude estimator → cascaded attitude/rate control →
thrust allocation → guidance for altitude, hover and landing. It is
unstable without control, so bugs show at once. That makes it a good
teacher.

## Principle: you write the flight code, not the motor code

You write the firmware on the **flight controller**: sensor drivers,
estimator, controllers, mode logic, logging. The ESCs keep their stock
firmware (AM32; BLHeli_32 is discontinued) and receive motor commands over DShot.
Motor commutation is not GNC, and the old course spent many weeks on it.

## Bill of materials (≈ €1,000–1,300 in total, plus shipping)

The drone itself is about €600–720. The rest is the debug probe, sensors,
a current-limited bench supply, safety gear, the self-built test stands
and basic tools. Concrete German sources: [sourcing-germany.md](sourcing-germany.md).

| Part | What to look for | Why | Approx. € |
| --- | --- | --- | --- |
| Flight controller | STM32F405, F722 or H743; **ICM-42688-P** or **BMI088** IMU; barometer; SWD pads (check the pin-out) | Flight-grade hardware; flash your own code over DFU, debug over SWD | 90–100 (or 217 as a stack with the ESC) |
| 4-in-1 ESC | 30.5 mm mount, DShot, **AM32** firmware (50–80 A is fine) | Stock firmware, you only send commands | 105–120 |
| Frame | 5-inch, stiff carbon | Room for sensors; replace arms after crashes | 70–75 |
| Motors (×4) | 2207, about 2400–2500 KV for 4S (not the 1750 KV 6S variants) | | 72–90 |
| Props | 5-inch, CW and CCW, many spares | You will break them | 15 |
| Batteries + charger | 3 × 4S 1500 mAh LiPo, balance charger, **LiPo safety bag** | | 120–195 |
| RC link | ExpressLRS **EU-LBT** receiver and radio | **Manual kill switch** and mode switch; non-negotiable | 100–115 |
| Debug probe | ST-LINK V3MINIE | Flash and step through your code | 27–36 |
| Magnetometer | GNSS module with an I2C compass (IST8310 or QMC5883L), on a mast away from motor currents | Heading reference for the Module 6 MEKF; without it, yaw is unobservable | 25–38 |
| Range sensor (Module 9) | VL53L1X breakout | Altitude for guided hover and landing | 23 |
| Optical flow (Modules 9–10) | Matek 3901-L0X (PMW3901 flow + range, UART) | Horizontal velocity for hover | 43 |
| Bench supply | 0–30 V, 0–5 A with current limit; smoke stopper for the first power-up | First powered tests without fire risk | 85–92 |
| Safety | EN 166 safety glasses; optional polycarbonate shield | Props at full speed cut | 10–130 |
| Stands and tools | 608 bearings, 8 mm shaft, M8 rod end, 2 clamps, 5 kg / 1 g scale, tether, ground anchor, soft mat, multimeter, USB-C cable | Self-built 1-DOF and 3-DOF stands, thrust curve, tethered flights | 185–205 |

## Test stands before free flight

1. **Bench, props off.** All software and logging tests. Always remove
   props when the battery is connected at the desk.
2. **1-DOF hinge stand.** Drone on a rod through two bearings. Tune the
   roll loop safely.
3. **3-DOF ball-joint stand.** Full attitude control, no translation.
4. **Tethered hover**, indoors, with the kill switch in hand.
5. Free flight only after the stand tests pass their criteria.

## Rules and safety

- Before any free flight in Germany: LBA operator registration (drones
  of 250 g or more, which includes this 5-inch quad), the A1/A3 pilot
  competency, liability insurance, and subcategory A3 only (a self-built
  drone has no class label). Details and sources:
  [sourcing-germany.md](sourcing-germany.md#rules-in-germany-check-the-sources-yourself).
  Stand tests avoid this; ask the LBA or your insurer whether indoor
  tethered flights count.
- LiPo batteries: charge in the safety bag, never unattended, never
  damaged cells.
- Kill switch tested at the start of every session.

## When each part is needed

| Module | Drone task | Parts needed |
| --- | --- | --- |
| 2 | Order parts, assemble frame without flying | all except Module 9 sensors |
| 3–4 | Bring-up: read the IMU at a fixed rate, log over USB, Allan variance | FC, debug probe |
| 6 | Your MEKF on the FC; compare with logs replayed in Python | FC, magnetometer |
| 7 | Rate and attitude loops on the hinge stand, then the ball-joint stand | all |
| 9 | Altitude hold, guided landing | ToF + optical flow |
| 10 | Autonomous take-off, hover, land; SIL/HIL against your 6-DOF sim | all |
