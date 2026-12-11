# Conventions

The course uses the conventions of Markley & Crassidis (M&C) for attitude
and of Vallado for orbits. Other books and libraries use other ones. This
page lists the conventions and names the lesson section that teaches each
one. It does not explain them: read the lesson. The header of each
`workspace/mXX_*.py` file states the conventions that its graders enforce.

**Rule:** before you use an equation or a library function from another
source, find its convention and convert. A sign or order error at the
interface between two conventions gives a plausible but wrong number.

## Attitude

| Item | Course convention | Taught in |
| --- | --- | --- |
| Attitude matrix | `A` = `A_BN`, passive: it maps N components to B components, `r_B = A @ r_N` (M&C Eq. 2.99). | M01 L1 |
| Principal rotation | Axis `e`, angle `phi`. M&C write the angle ϑ (vartheta). | M01 L1, "Notation" |
| Euler angles | 3-2-1 sequence, `A = R1(phi) @ R2(theta) @ R3(psi)`: yaw `psi`, pitch `theta`, roll `phi`. M&C §2.9.6 use the opposite names: their φ is our yaw, their ψ is our roll. | M01 L2, "Notation" |
| Quaternion storage | `[q1, q2, q3, q4]`, scalar **last**. | M01 L3 |
| Quaternion product | M&C product: `A(q ⊗ p) = A(q) @ A(p)` (M&C Eq. 2.133). It is not the Hamilton product. | M01 L3, "The product and its convention" |
| Angular velocity | `omega`: rate of B relative to N, in B components, rad/s. | M01 L4 |
| Attitude error | Defined per module in the workspace header. | M06 L4, M07 |

### `phi` has two meanings

The name `phi` stands for two different angles. The workspace keeps both
names (no rename).

| Where | `phi` is |
| --- | --- |
| Axis-angle functions and quaternions (M01 L1, L3) | the **principal rotation angle** about axis `e` |
| Euler-angle functions (M01 L2), the drone labs (for example `labs/m09_guided_landing.md`) | the **roll angle** of the 3-2-1 sequence |

Read it from the function: a function that takes an axis and an angle uses
the principal angle. A function that takes three Euler angles uses roll.

### Other sources

| Source | What to check before you reuse it |
| --- | --- |
| M&C | Same conventions as the course, except the Euler angle names (see above) and the symbol ϑ for the principal angle. |
| Hamilton convention (robotics: Eigen, ROS, Ceres; Solà 2017) | A different quaternion product. See M01 L3. |
| `scipy.spatial.transform.Rotation` | Scalar last by default (scipy ≥ 1.14 has `scalar_first=True`). Read the scipy documentation for its active or passive sense before you compare its matrices with `A`. |
| Basilisk (`pip install bsk`) | Euler parameters (quaternions) are scalar **first**. Find the other differences yourself: the M01 project asks for them. |

## Frames

| Frame | Course convention | Taught in |
| --- | --- | --- |
| ECI | Earth-centred, z along the spin axis. With the simple GMST rotation it acts as a frame of date, not J2000/GCRF. | M03 L4 |
| ECEF | ECI turned by GMST about z (the simple model of M03 L4). | M03 L4 |
| TEME | Output frame of SGP4. | M04 L4 |
| RIC | Radial, in-track, cross-track. Vallado calls it RSW (also called the Hill frame). Module 8 relative motion uses RIC. | M03 L4, M08 L5 |
| LVLH | The M&C definition (M&C §2.6.4). It is **not** RIC: several "LVLH" definitions exist, so always state the axes. | M03 L4 |
| NED / FRD | Drone world frame north-east-down; body frame forward-right-down, origin at the centre of mass. Gravity is `+g` along world z. | M06 L2, M07 L5, M10 L1 |
| ROS and other robotics code | Often FLU body and ENU world frames, or z up. Convert. | M10 L1 |

Frame DCMs are passive, as in Module 1.

## Time

| Item | Course convention | Taught in |
| --- | --- | --- |
| UT1 | Set equal to UTC (error below 0.9 s). | M03 L4 |
| Julian date | Counts days from noon. J2000.0 = JD 2451545.0 = 2000-01-01 12:00 TT. | M03 L4 |
| GMST | IAU-82 model (Vallado). | M03 L4 |
| Kalman filter steps | Step 0 holds the initial values and has no measurement. | M05 L2, "Indexing convention for this course" |

## Units

| Item | Course convention |
| --- | --- |
| Code | SI everywhere: m, s, kg, rad, N. Angles in radians, unless a name ends in `_deg`. |
| Orbits | Metres and m/s in code. Some drills use km and km/s, and they say so. A function that takes `mu` must use the `mu` it gets. |

The workspace header of each module gives the full list for that module.
