# Drone track — hardware plan

**Status:** proposal. Nothing to buy before Module 2. Prices are rough
ranges, not quotes. Check current listings before you order. As in the old
course, avoid marketplaces: German RC specialist shops and electronics
distributors carry all of this.

## Why a quadcopter

A quadcopter is the cheapest real 6-DOF vehicle with the same GNC chain as
a lander: IMU → attitude estimator → cascaded attitude/rate control →
thrust allocation → guidance for altitude, hover and landing. It is
unstable without control, so bugs show at once. That makes it a good
teacher.

## Principle: you write the flight code, not the motor code

You write the firmware on the **flight controller**: sensor drivers,
estimator, controllers, mode logic, logging. The ESCs keep their stock
firmware (BLHeli_32/AM32/Bluejay) and receive motor commands over DShot.
Motor commutation is not GNC, and the old course spent many weeks on it.

## Bill of materials (≈ €210–365)

| Part | What to look for | Why | Approx. |
| --- | --- | --- | --- |
| Flight controller | STM32F405 or F722 board, **ICM-42688-P** or **BMI088** IMU, barometer, SWD pads | Real flight-grade hardware; flash your own code over DFU/SWD | €35–60 |
| 4-in-1 ESC | 30–45 A, DShot, matching mounting pattern | Stock firmware, you only send commands | €35–60 |
| Frame | 5-inch, stiff carbon (or 3.5-inch for indoor) | Room for sensors; replace arms after crashes | €25–45 |
| Motors (×4) | 2207/2306 class for 5-inch, matching kV for 4S | | €40–70 |
| Props | Many spares | You will break them | €10 |
| Battery + charger | 2–3 × 4S LiPo, balance charger, **LiPo safety bag** | | €60–100 |
| RC link | ExpressLRS receiver + any ELRS transmitter | **Manual kill switch** and mode switch; non-negotiable | €40–80 |
| Debug probe | ST-LINK V3 mini (or a Nucleo board's on-board ST-LINK) | Flash and step through your code | €10–25 |
| Magnetometer | I2C breakout (e.g. IST8310 or QMC5883L), mounted on a mast away from motor currents | Heading reference for the Module 6 MEKF; without it, yaw is unobservable | €5–15 |
| Later (Module 9) | VL53L1X time-of-flight range sensor, PMW3901 optical flow | Altitude and velocity for guided hover and landing | €25–40 |

You already plan a multimeter and basic tools from the old list.

## Test stands before free flight

1. **Bench, props off.** All software and logging tests. Always remove
   props when the battery is connected at the desk.
2. **1-DOF hinge stand.** Drone on a rod through two bearings. Tune the
   roll loop safely.
3. **3-DOF ball-joint stand.** Full attitude control, no translation.
4. **Tethered hover**, indoors, with the kill switch in hand.
5. Free flight only after the stand tests pass their criteria.

## Rules and safety

- Before any outdoor flight, check the current EU/EASA "open category"
  rules and the German registration duties (Luftfahrt-Bundesamt). Weight
  and camera decide what applies. Stand tests and indoor tethered tests
  avoid most of this.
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
