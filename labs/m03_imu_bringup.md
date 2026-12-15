# M03 drone lab — IMU bring-up at a fixed rate

**Time:** 6–10 h (spread over the three weeks) · **Stage:** bench, **props
off** (stage 1 in `hardware/drone.md`) · **Hardware:** flight controller
(the STM32F405 AIO with ICM-42688-P of `hardware/drone.md`), USB cable;
optional: a Nucleo board for step debugging · **Result:** your own firmware streams time-stamped IMU samples at
1 kHz, and you can prove the timing

## Why this lab

Every estimator from Module 5 on needs sensor data with **known** timing.
The attitude increment of each gyro sample is the angular rate times the
time between samples (Kok, Hol & Schön, arXiv:1704.06053, §3.5,
Eq. 3.57), so a wrong or jittery time stamp gives a wrong attitude
increment. This lab builds the data path you will use until Module 10:
sensor → your driver → time stamp → USB → Python log → analysis. Module 4
uses these logs for the Allan variance.

## Safety

- **Props off.** They stay off for the whole lab. This lab never needs
  them.
- Power the board from USB only. Do not connect a LiPo; the ESCs stay
  unpowered. If your board can only boot with battery power, remove the
  props, connect the battery in the LiPo bag area, and never leave it
  unattended.
- Do not flash the ESCs. Their stock firmware stays untouched
  (`hardware/drone.md`, "you write the flight code, not the motor code").
- Before you flash: save the stock flight-controller firmware or note
  its version, so you can always go back.

## Rules

- You write the firmware in C yourself: clock setup, SPI driver, IMU
  configuration, interrupt handling, time stamps, USB packets. Vendor
  start-up code, CMSIS headers and a USB CDC device stack (e.g. the ST
  USB device library or libopencm3) are allowed. Flight-stack code
  (Betaflight, PX4, ArduPilot drivers) is not.
- Read the IMU datasheet and the board schematic or pin-out yourself. Note
  in your log which sections you used.

## Tasks

1. **Toolchain and blink.** Build with `arm-none-eabi-gcc` and a Makefile
   or CMake. Flash over USB DFU: hold the boot button while you plug in
   USB, then use `dfu-util` (or another method that your MCU reference
   manual documents). A LED blinks at 1 Hz from a hardware timer, not
   from a busy loop. If you have SWD access (pads on your board, or a
   Nucleo board), step through `main` with the debugger once.
2. **SPI driver.** Talk to the IMU over SPI. Read the device-ID register
   that your datasheet names (WHO_AM_I or chip ID) at boot and stop with a
   clear error code (LED pattern) if the value is wrong. Write and read back one configuration register.
3. **Configure the IMU** for a 1 kHz output data rate. Choose and write
   down the full-scale ranges and the on-chip filter settings, with the
   reason and the datasheet section you used.
   Enable the data-ready interrupt. Check the rate tables in your
   datasheet: if the accelerometer has no 1 kHz setting, run the gyro at
   1 kHz as the master and read the latest accelerometer sample with each
   gyro sample. Write down the accelerometer's own rate.
4. **Time stamps.** Run a free-running hardware timer at 1 MHz (use a
   32-bit timer if your MCU reference manual offers one).
   In the data-ready interrupt, latch the timer value first, then read the
   sample (burst read of all axes in one SPI transaction). Explain in
   your write-up why the latch comes first.
5. **Packet format and USB stream.** Define a binary packet: sync bytes,
   sequence counter, time stamp, raw gyro and accelerometer values, and a
   CRC. Buffer packets in a ring buffer in the interrupt, send them from
   the main loop over USB CDC. Count overruns of the ring buffer in a
   status packet once per second.
6. **Python logger.** A script that reads the serial port, checks sync and
   CRC, writes raw packets to a binary file, and converts to SI units
   (rad/s, m/s²) with the datasheet scale factors in a separate step.
7. **Sensor-to-body frame.** Define the body frame of your drone (write
   the convention down, e.g. x forward, y right, z down). Find the IMU
   mounting from the board and the datasheet axes, and write the passive
   DCM `A_BS` (sensor → body components, Module 1 convention). Verify it
   with three tilt tests by hand: nose down, right side down, upside down.
8. **Timing analysis.** Log 10 minutes on a still desk. In Python compute:
   the distribution of sample intervals (histogram), mean rate, standard
   deviation and maximum of the interval error, lost sequence numbers, and
   the ratio of the IMU's own data rate to your MCU timer over the full
   log (two independent clocks: which one is right?).
9. **Static sanity check.** From the same log: gyro mean (bias) and
   standard deviation per axis, accelerometer mean and the norm of the
   mean specific force. At rest the gyro output is mainly bias and noise,
   and the accelerometer measures the specific force, which is then
   mainly gravity (Kok, Hol & Schön, arXiv:1704.06053, §2.3, Eq. 2.3, and
   Example 2.3).

## Acceptance criteria

- [ ] WHO_AM_I check at boot; a wrong value gives a visible error state.
- [ ] 10-minute log at 1 kHz nominal with **zero** lost sequence numbers
      and zero ring-buffer overruns.
- [ ] Sample-interval jitter (standard deviation of the interval minus its
      mean) ≤ 5 µs; no interval outside ±20 % of the mean.
- [ ] Measured mean sample rate reported with the clock ratio from task 8;
      the write-up states which clock you treat as reference and why.
- [ ] Norm of the mean accelerometer reading on a level desk within 2 % of
      9.81 m/s² (no calibration yet; theoretical gravity on the WGS-84
      ellipsoid is 9.780 m/s² at the equator and 9.832 m/s² at the
      poles, Vallado 4th ed., Eq. 3-12, p. 141); gyro means and standard deviations
      reported per axis in rad/s.
- [ ] `A_BS` verified: all three tilt tests show gravity on the expected
      body axis with the expected sign.
- [ ] Firmware, logger and analysis notebook committed under
      `projects/m03/imu_bringup/` with a short README (wiring, build,
      flash, log, analyse).

## Review

Add the lab to your project review (`projects/m03/REVIEW.md`): be ready to
explain interrupt latency, why the time stamp is latched first, the
two-clock problem and your `A_BS`. Optional: with Claude Code, run
`/examine m03 project` and mention that the lab is done; it asks about
these points and does not debug your firmware.
