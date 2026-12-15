# Glossary

This page spells out abbreviations and names used in the lessons, labs and
project briefs. It gives no derivations, formulas or solution paths: how a
method works is in its lesson and in the cited source. For sign and frame
conventions, see [conventions.md](conventions.md).

The glossary of the retired 27-week course is in
[archive/course-v1/glossary.md](../archive/course-v1/glossary.md).

## Reference literature

| Key | Work |
| --- | --- |
| **M&C** | F. L. Markley, J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer, 2014. Main textbook for Modules 1–7. |
| **Vallado** | D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013. |
| **NFBP** | J. R. Carpenter, C. N. D'Souza (eds.), *Navigation Filter Best Practices*, NASA/TP-2018-219822, 2018 (free). |

Full source rules and other open sources: [sources-policy.md](sources-policy.md).

## Domain abbreviations

| Term | Meaning |
| --- | --- |
| ADCS | Attitude Determination and Control System |
| AOCS | Attitude and Orbit Control System. Largely the same as ADCS; the common term in European/ESA use, and it often covers orbit control too. |
| GNC | Guidance, Navigation and Control |
| DCM | Direction Cosine Matrix: orientation as a 3×3 rotation matrix. In this course, the attitude matrix A. |
| Euler parameters | Another name for the unit attitude quaternion (M&C, Basilisk). |
| Tait-Bryan angles | Euler angles about three different axes, for example 3-2-1 (yaw, pitch, roll). |
| TRIAD | Classic method for static attitude determination from two vector measurements. |
| Wahba's problem | The optimisation problem behind static attitude determination from two or more vector measurements. |
| QUEST | QUaternion ESTimator: a solution method for Wahba's problem. |
| EKF | Extended Kalman Filter: the Kalman filter for nonlinear models. |
| MEKF | Multiplicative EKF: an EKF for attitude, with the attitude error applied to the reference quaternion by quaternion multiplication. |
| UKF | Unscented Kalman Filter |
| NEES / NIS | Normalised Estimation Error Squared / Normalised Innovation Squared: filter consistency tests. |
| ARW | Angle Random Walk: the white-noise part of a gyro error. |
| Allan variance | A statistical method that shows how sensor noise and bias behave over different averaging times. Used to find gyro noise parameters. |
| RK4 | Fourth-order Runge-Kutta method for numerical integration. |
| ODE | Ordinary Differential Equation |
| ZOH | Zero-Order Hold: an input held constant over one sample period. |
| Polhode | The curve that the angular-velocity vector traces in body axes during torque-free rotation. |
| J2 | The second zonal harmonic of the Earth's gravity field: the term that models the Earth's oblateness, and the largest term after the central force (Vallado §8.6.1, p. 547). |
| Sun-synchronous orbit | An orbit whose inclination makes the J2 drift of its RAAN match the Earth's motion around the Sun. |
| RAAN | Right Ascension of the Ascending Node: one of the six classical orbital elements. |
| TLE | Two-Line Element set: the standard format for published orbital elements (for example from celestrak.org). |
| SGP4 | Simplified General Perturbations 4: the propagator that TLEs are made for. |
| ECI / ECEF | Earth-Centred Inertial / Earth-Centred, Earth-Fixed frame. |
| TEME | True Equator, Mean Equinox: the frame of SGP4 output. |
| GMST | Greenwich Mean Sidereal Time |
| RIC / RSW | Radial, In-track, Cross-track: a local orbital frame. Vallado calls it RSW. |
| LVLH | Local Vertical, Local Horizontal. Several definitions exist; see [conventions.md](conventions.md). |
| NED / FRD | North-East-Down world frame / Forward-Right-Down body frame. |
| Lambert's problem | The boundary-value problem: find the orbit that connects two position vectors in a given time of flight. |
| Hohmann transfer | The two-burn, minimum-ΔV transfer between two coplanar circular orbits. |
| Bi-elliptic transfer | A three-burn transfer through a higher ellipse. It can need less ΔV than a Hohmann transfer for large radius ratios, but takes longer. |
| ΔV / delta-v | The velocity change that a manoeuvre needs: the standard measure of propellant demand. |
| CW equations | Clohessy-Wiltshire equations: linearised relative motion of two spacecraft near a circular reference orbit. |
| V-bar / R-bar | Rendezvous approach directions: along the target's velocity vector / along its radius vector. |
| PID | Proportional-Integral-Derivative controller |
| LQR | Linear-Quadratic Regulator |
| Gain margin / phase margin | Stability margins of a feedback loop, read from its open-loop frequency response (Bode plot). |
| Control allocation | Mapping the wanted forces and torques to the individual actuator commands (for example rotor thrusts). |
| Gravity turn | An ascent with the thrust along the velocity vector, so that gravity alone turns the trajectory. |
| PEG | Powered Explicit Guidance: the closed-loop ascent guidance of the Space Shuttle. |
| Powered descent guidance | Guidance for a propulsive landing. Module 9 solves it as a convex problem. |
| SOCP | Second-Order Cone Program: a class of convex optimisation problem. |
| Monte Carlo | Many simulation runs with random dispersions, to find the statistics of the result. |
| SIL / HIL | Software-in-the-Loop / Hardware-in-the-Loop testing. |
| V&V | Verification and Validation |
| ECSS | European Cooperation for Space Standardization: the European spaceflight standards. |
| GNSS | Global Navigation Satellite System (GPS, Galileo, …) |

## Drone and embedded abbreviations

| Term | Meaning |
| --- | --- |
| IMU | Inertial Measurement Unit: gyroscope and accelerometer, often with a magnetometer. |
| MCU | Microcontroller Unit |
| STM32 | A family of ARM microcontrollers; the course flight controller uses an STM32F405. |
| ESC | Electronic Speed Controller: the motor driver. The course drone uses the stock 4-in-1 ESC of its flight controller board (see [hardware/drone.md](../hardware/drone.md)). |
| DShot | A digital protocol from the flight controller to the ESC. |
| ELRS | ExpressLRS: an open radio-control link. |
| MSP | MultiWii Serial Protocol: a serial message format used by some sensors and flight controllers. |
| DFU | Device Firmware Upgrade: flashing a microcontroller over USB. |
| GPIO | General Purpose Input/Output: a microcontroller pin used as a digital input or output. |
| ISR | Interrupt Service Routine: the code that runs when a hardware interrupt fires. |
| SPI / I2C / UART | Serial buses for sensors and other chips. |
| CoM | Centre of Mass |
| RMS | Root Mean Square: a standard measure of the size of an error or signal. |
| CI | Continuous Integration: tests that run automatically on every change. |

Missing a term? Add it when it first appears in a lesson, lab or brief.
