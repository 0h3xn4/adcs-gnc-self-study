# Drone track — hardware plan

**Status:** low-cost kit, researched on 9 Dec 2026 (it replaces the
5-inch kit of 30 Nov 2026). Nothing to buy before Module 2. Every part is
available from German shops without marketplaces (no Amazon, eBay or
AliExpress): see [sourcing-germany.md](sourcing-germany.md) for shop,
product, link and price of each item, the points to check before you
order, and the German rules for flying.

## Why a small whoop

A quadcopter is the cheapest real 6-DOF vehicle with the same GNC chain as
a lander: IMU → attitude estimator → cascaded attitude/rate control →
thrust allocation → guidance for altitude, hover and landing. It is
unstable without control, so bugs show at once. That makes it a good
teacher.

The course uses a **1S whoop** (75 mm, about 50 g with battery), not a
5-inch quad. The GNC chain is the same. The differences:

- **Cost.** The whole kit is about €375 instead of €1,000–1,300.
- **Safety.** Ducted 45 mm props on a 50 g vehicle. Indoor flight over a
  blanket is normal practice. You need no bench supply and no shield.
- **Rules.** Under 250 g and without a camera, the EU rules ask much less
  (see [sourcing-germany.md](sourcing-germany.md#rules-in-germany-check-the-sources-yourself)).
- **Limits.** Little payload (a few grams of sensors), short flights
  (about 3–4 min per pack), and the magnetometer sits close to motor
  currents. The labs are written for these limits.

## Principle: you write the flight code, not the motor code

You write the firmware on the **flight controller**: sensor drivers,
estimator, controllers, mode logic, logging. The ESC keeps its stock
firmware (Bluejay or BLHeli_S) and receives motor commands over DShot.
Motor commutation is not GNC, and the old course spent many weeks on it.

## Bill of materials (≈ €375 in total, plus ≈ €25–40 shipping)

Concrete German sources and prices: [sourcing-germany.md](sourcing-germany.md).

| Part | What to look for | Why | Approx. € |
| --- | --- | --- | --- |
| AIO flight controller | Flywoo GOKU F405 HD 1-2S 12A ELRS AIO V2, **ICM42688 version**: STM32F405, ICM-42688-P IMU, barometer, 8 MB log flash, built-in ELRS receiver, 4-in-1 ESC (DShot), SDA/SCL pads, boot button for USB DFU | Flight-grade MCU and IMU on one 5 g board; flash your own code over USB | 79 |
| Frame | 75 mm whoop frame with 25.5 mm FC mount (BetaFPV Meteor75 Pro) | Ducts protect props, people and furniture | 10 |
| Motors (×4) | 1102, about 14000 KV, for 1S | Check the KV before you buy: BetaFPV lists its 1102 14000 KV motor for a 2S quad, and its own 1S Meteor75 Pro uses 1102 22000 KV. Lower KV gives less thrust on 1S (maker product pages, not checked against a thrust table) | 42 |
| Props | 45 mm 3-blade, 1.5 mm shaft, two sets | You will break them | 4 |
| Batteries, charger, bag | 4 × 1S 580 mAh (BT2.0), 1S USB charger, LiPo safety bag | Small packs; the charger runs from USB | 58 |
| RC link | ELRS radio sold as **EU-LBT**, with a 2-position switch for the kill switch, plus 2 × 18650 cells | **Manual kill switch** and mode switch; non-negotiable | 95 |
| Magnetometer | QMC5883L breakout (GY-271) on I2C | Heading reference for the Module 6 MEKF; without it, yaw is unobservable | 4 |
| Optical flow and range | Matek 3901-L0X: PMW3901 flow + VL53L0X range (0.08–2 m), UART | Altitude (Module 9) and horizontal velocity (Modules 9–10) in one 2–5 g sensor | 43 |
| Stands and tools | Two 3 × 8 mm bearings, a 5 mm ball joint, multimeter, EN 166 safety glasses | Self-built 1-DOF and 3-DOF stands; checks before power-up | 40 |

**Optional, not in the total:**

- **Debug probe.** No whoop board in the research has documented SWD
  pads, so you flash over USB DFU. To learn step debugging, buy a Nucleo
  board (about €15); it has its own ST-LINK and can also debug a board
  with SWD pads.
- **Kitchen scale** (5 kg / 1 g) for the thrust curve, if you do not have
  one (about €21).
- Leave out the multimeter (about €22) if you already have one.

**Not needed any more:** bench supply, 4S charger, smoke stopper,
polycarbonate shield, large mat, ground anchor, logic analyser, GNSS
module, separate VL53L1X.

## Test stands before free flight

1. **Bench, props off.** All software and logging tests. The flight
   controller runs from USB. Remove the props before you connect a battery
   at the desk.
2. **1-DOF hinge stand.** A 3 mm rod through the frame and two 3 × 8 mm
   bearings in a small wooden block. Tune the roll loop safely.
3. **3-DOF ball-joint stand.** A 5 mm RC ball joint under the centre of
   mass, on a post. Full attitude control, no translation.
4. **Tethered hover**, indoors, over a blanket, with the kill switch in
   hand. A thin string to a heavy object is enough for a 50 g vehicle.
5. Free flight only after the stand tests pass their criteria.

## Rules and safety

- Indoors and tethered, the flight stages of this course stay away from
  people and property. If you ever fly outdoors, check the rules first:
  [sourcing-germany.md](sourcing-germany.md#rules-in-germany-check-the-sources-yourself).
  Liability insurance is mandatory in Germany for every drone, also under
  250 g.
- LiPo batteries: charge in the safety bag, never unattended, never
  damaged cells. The packs are LiHV: use the LiHV setting if the charger
  has one.
- Kill switch tested at the start of every session.
- Eye protection whenever props are on.

## When each part is needed

| Module | Drone task | Parts needed |
| --- | --- | --- |
| 2 | Order parts, assemble frame without flying | all except Module 9 sensors |
| 3–4 | Bring-up: read the IMU at a fixed rate, log over USB, Allan variance | FC, USB cable |
| 6 | Your MEKF on the FC; compare with logs replayed in Python | FC, magnetometer |
| 7 | Rate and attitude loops on the hinge stand, then the ball-joint stand | all except Module 9 sensors |
| 9 | Altitude hold, guided landing | flow and range sensor |
| 10 | Autonomous take-off, hover, land; SIL/HIL against your 6-DOF sim | all |

The Module 10 simulator models a heavier 5-inch quad by default. For the
lab, replace its parameters with the values of your own whoop (mass,
inertia, arm length, thrust curve from your kitchen-scale test).
