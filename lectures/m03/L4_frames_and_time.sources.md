# m03.L4 Frames and time: claims table (v7)

Lecture: `L4_frames_and_time.py`, script: `L4_frames_and_time.script.md` (119 passages, 80 with a source).
v7 (December 2026) is a complete rewrite: longer, context first, every term explained before it is used.

**M&C** = Markley & Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014.
**Vallado** = Vallado, *Fundamentals of Astrodynamics and Applications*.
Pages are printed page numbers. 

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.5 | Time is critical in astrodynamics because objects move so far so quickly. | Vallado §3.5, p. 174 |
| clocks.2 | Sidereal and solar time are based on the rotation of the Earth. The day was the interval of time from ancient times. | Vallado §3.5, p. 175 and p. 177 |
| clocks.3 | The second is 9 192 631 770 periods of the radiation of cesium-133. Atomic time is the most precise standard. | Vallado §3.5, p. 177; §3.5.3, p. 190 |
| clocks.4 | Seasonal and irregular variations of the rotation were discovered in the 1930s. | Vallado §3.5, p. 177 |
| clocks.5 | UT1 comes from the observed rotation of the Earth. | Vallado §3.5.1, pp. 179–180 |
| clocks.6 | UTC comes from atomic clocks, is on ordinary clocks and gets leap seconds. | Vallado §3.5.1, p. 180 |
| clocks.7 | UTC follows UT1 within ±0.9 s. The curve joins the 25 values of the table that are used. The steps are the leap seconds of the same table. | Vallado §3.5.1, p. 180; §3.5.4, p. 191, Table 3-4 |
| clocks.9 | The rate of rotation of the Earth. | Vallado §3.2, p. 132 |
| clocks.10 | TT = TAI + 32.184 s. TT is the time scale of apparent geocentric ephemerides. | Vallado §3.5.4, p. 190, Eq. (3-49) |
| clocks.11 | GPS time has no leap seconds. GPS − UTC = ΔAT − 19 s, with ΔAT = 34 s on 1 January 2009. | Vallado §3.5.1, p. 181; §3.5.4, pp. 190–191, Table 3-4 |
| clocks.12 | Repeats clocks.5 and clocks.7. | Vallado §3.5.1, pp. 179–180 |
| julian.2 | The calendar has periodic steps, the Julian date is continuous. | Vallado §3.5.1, p. 182 |
| julian.3 | Days from 1 January 4713 BC, 12:00. | Vallado §3.5.1, p. 182 |
| julian.4 | The start at noon helps astronomers, who often work at night. | Vallado §3.5.1, p. 182 |
| julian.6 | The count starts at noon. The modified Julian date starts at midnight and differs by a value with .5. | Vallado §3.5.1, p. 183 |
| julian.7 | The first term of Algorithm 14 (= M&C Eq. (2.68)). | Vallado §3.5.1, p. 183, Algorithm 14 |
| julian.8 | The second term. The sum of both terms per year is our own arithmetic. | Vallado §3.5.1, p. 183, Algorithm 14 |
| julian.9 | The other terms. INT is a real truncation. | Vallado §3.5.1, pp. 182–183, Algorithm 14 |
| julian.11 | 2 instead of 14 hours is probably the most common error. | Vallado §3.5.1, p. 184 |
| julian.12 | J2000.0 = 2 451 545.0 = 1 January 2000, 12:00 TT. T = (JD − 2 451 545)/36 525. | Vallado §3.5.1, pp. 183–184, Eq. (3-42) |
| julian.14 | Repeats julian.2, julian.4 and julian.12. | Vallado §3.5.1, pp. 182–184 |
| star.2 | A sidereal day is 23 h 56 min 4.0905 s. | Vallado §3.5, p. 176; §3.5.1, p. 180 |
| star.3 | Solar day: until the Sun is at the same place for the observer again. | Vallado §3.5, p. 176, Fig. 3-21 |
| star.4 | After a sidereal day the Earth has moved along its orbit. | Vallado §3.5, p. 176, Fig. 3-21 |
| star.5 | The Sun moves by roughly one degree per day against the stars. | Vallado §3.5, p. 176 |
| star.6 | The Earth must turn almost one degree more. The sidereal day is about four minutes shorter. | Vallado §3.5, p. 176 |
| star.9 | 1 solar day = 1.002 737 909 350 795 sidereal days. For one year this gives one more turn. | Vallado §3.5.1, p. 180 |
| star.10 | Repeats star.6. | Vallado §3.5, p. 176 |
| angle.1 | The angle between the vernal equinox and the Greenwich meridian. | Vallado §3.5.2, p. 185, Fig. 3-23; M&C §2.6.3, p. 32 |
| angle.2 | GMST, positive to the east. | Vallado §3.5.2, pp. 184–185; M&C §2.6.3, p. 32 |
| angle.4 | 1 h = 15 degrees. | Vallado §3.5, p. 175, Eq. (3-37) |
| angle.5 | GMST in seconds is divided by 240 to get degrees. | M&C §2.6.3, p. 34 |
| angle.6 | The first number of the IAU-82 formula. | Vallado §3.5.2, p. 188, Eq. (3-47) |
| angle.7 | The rate: one turn for each day. | Vallado §3.5.2, p. 188, Eq. (3-47) |
| angle.8 | The rate: the extra turns. | Vallado §3.5.2, p. 188, Eq. (3-47) |
| angle.12 | The Sun crosses the equator at the vernal equinox about March 21. The passage uses this as a check of our example. | Vallado §3.2.1, pp. 146–147, Fig. 3-7 |
| angle.13 | The apparent Sun and the mean Sun differ by −14 to +16 minutes in a year. | Vallado §3.5.1, pp. 177–178 |
| angle.14 | Repeats angle.1, angle.5 and angle.6. | Vallado §3.5.2, p. 188, Eq. (3-47); M&C §2.6.3, p. 34 |
| ground.1 | ECI and ECEF. The book calls the first one pseudo-inertial. | Vallado §3.3.2, pp. 151–153; M&C §2.6.3, p. 32 |
| ground.2 | x through the prime meridian, z along the axis, y completes the set. | M&C §2.6.3, p. 32 |
| ground.4 | r_ECEF = R3(θ) r_ECI. The sign of the sines was read from the page image. | M&C §2.6.3, p. 32, Eq. (2.67) |
| ground.8 | The first two rows of the same matrix. | M&C §2.6.3, p. 32, Eq. (2.67) |
| ground.10 | The same equation. The way back is the transpose, because the matrix is orthogonal. | M&C §2.6.3, p. 32, Eq. (2.67) |
| speed.5 | v_inertial = v_rot + ω × r (without a velocity of the origin). | Vallado §3.4.2, p. 167, Eq. (3-25) |
| speed.6 | ω = 7.292 115·10⁻⁵ rad/s. | Vallado §3.2, p. 132; §3.4.2, p. 167, Eq. (3-25) |
| speed.8 | Repeats speed.5. | Vallado §3.4.2, p. 167, Eq. (3-25) |
| honest.2 | Luni-solar precession: like a spinning top, about 26 000 years. | Vallado §3.7, p. 206, Fig. 3-25 |
| honest.3 | General precession: about 50 arc seconds per year in longitude. | Vallado §3.7, p. 206 |
| honest.4 | Nutation: main period about 18.6 years, up to about 17 arc seconds in longitude. | Vallado §3.7, pp. 206–207 |
| honest.5 | Polar motion: the axis moves with respect to the crust, roughly a circular spiral, up to about 9 m. Values come from tables. | Vallado §3.7, pp. 207–209, Table 3-5 |
| honest.6 | r_GCRF = P N R W r_ITRF. R uses the apparent sidereal time, the course uses the mean one. | Vallado §3.7, p. 204, Eq. (3-57); p. 208, Fig. 3-26 |
| honest.8 | 50 arc seconds per year. The product is computed. | Vallado §3.7, p. 206 |
| honest.9 | Proper treatment of the frames is needed for highly accurate simulations. | Vallado §3.7, p. 205 |
| honest.10 | Repeats honest.6 and honest.8. | Vallado §3.7, p. 204, Eq. (3-57), and p. 206 |
| shape.2 | Flattening about 1/298, about 21 km between the two radii. | Vallado §3.2.2, pp. 134–135, Fig. 3-2; M&C §2.6.3, p. 34 |
| shape.3 | The ellipsoid of revolution. WGS-84: a = 6 378 137.0 m, b = 6 356 752.3142 m. | Vallado §3.2.2, p. 134; M&C §2.6.3, p. 34 |
| shape.4 | Geocentric latitude. | Vallado §3.2.2, p. 134, Fig. 3-3 |
| shape.5 | Geodetic latitude: the angle of the normal to the ellipsoid. | Vallado §3.2.2, p. 134, Fig. 3-3 |
| shape.7 | The latitude on most maps is geodetic. | Vallado §3.2.2, p. 134 |
| shape.8 | At most 12 arc minutes. Errors up to about 20 km. | M&C §2.6.3, p. 35; Vallado §3.4.4, p. 170 |
| shape.9 | N is the distance along the normal from the z axis to the ellipsoid. | M&C §2.6.3, p. 35, Eq. (2.73) |
| shape.10 | x and y. The course writes φ for the latitude and λ for the longitude, M&C the other way round. | M&C §2.6.3, p. 35, Eqs. (2.74a) and (2.74b) |
| shape.12 | The conversion needs an iteration. Closed solutions exist. | Vallado §3.4.4, pp. 170–172, Algorithm 12; M&C §2.6.3, p. 35, Eq. (2.77) |
| shape.13 | Near the poles the book uses another formula for the height. | Vallado §3.4.4, pp. 171–172, Algorithm 12 |
| shape.14 | Repeats shape.5 and shape.7. | Vallado §3.2.2, p. 134; M&C §2.6.3, p. 34 |
| local.2 | The satellite frame is made for relative motion. | Vallado §3.3.3, pp. 155–156 |
| local.3 | R points from the Earth through the satellite. | Vallado §3.3.3, p. 156 |
| local.4 | The third axis is normal to the orbit. | Vallado §3.3.3, p. 156 |
| local.5 | The axis along the track completes the set. | Vallado §3.3.3, pp. 156–157, Fig. 3-15 |
| local.7 | It is along the velocity only for circular orbits and at perigee and apogee. | Vallado §3.3.3, p. 156 |
| local.8 | RSW and NTW. In-track is reserved for the direction of the velocity. | Vallado §3.3.3, pp. 156–157, Fig. 3-15 |
| local.9 | z to the centre of the Earth, y against the orbit normal, x completes the set. | M&C §2.6.4, p. 36, Eq. (2.78) |
| local.10 | LVLH is also used as a name for RSW, and other organizations define it in another way. | Vallado §3.3.3, pp. 156–157 |
| local.11 | M&C put the axes into the columns of the matrix from orbit to inertial. The rows here are its transpose. | M&C §2.6.4, p. 36, Eq. (2.79) |
| local.12 | RSW for orbit errors, LVLH for spacecraft that point to the Earth. | Vallado §3.3.3, p. 156; M&C §2.6.4, p. 36 |
| local.13 | Repeats local.5, local.9 and local.10. | Vallado §3.3.3, pp. 156–157; M&C §2.6.4, p. 36 |
| recap.1 | Repeats clocks.7 and julian.4. | Vallado §3.5.1, pp. 180–184 |
| recap.2 | Repeats angle.1 and star.6. | Vallado §3.5.2, pp. 185–188 |
| recap.3 | Repeats ground.4. | M&C §2.6.3, p. 32, Eq. (2.67) |
| recap.4 | Repeats shape.5 and shape.9. | M&C §2.6.3, pp. 34–35 |

## Numbers computed for the lecture

| where | numbers | from |
|---|---|---|
| open.4, clocks.9 | ground at the equator: ω R = 465 m/s. In 0.9 s: 419 m | ω and R of the Earth |
| open.5, clocks.11 | circular speed at 400 km: 7.67 km/s. In 15 s: 115 km | μ and R |
| julian.10 | 743 542 − 3547 + 91 + 20 + 1 721 013.5 + 0.6042 = 2 461 120.1042 | Algorithm 14, and the calendar of Python |
| julian.13 | 9575.104 days, T = 0.2622 | the same |
| star.7 | 3.93 minutes per day, 118 minutes in 30 days | length of the sidereal day |
| star.10 | 360.99° in one solar day | the same |
| angle.6–10 | 67 310.5 s = 280.46°, 8 640 184.8 s = 100.002 turns, T² term 0.0064 s, θ = 829 621 353 s = 9602 turns + 8553 s = 35.64° | Vallado, Eq. (3-47). The code also gives Example 3-5 (152.579°) |
| angle.12, angle.13 | θ at noon: 358.0°. 2.5 h later 35.6°, the rough check gives 37.5° | the same |
| ground.5–9 | (5689, −4079, 0) km, 35.6° west | R3(θ) |
| speed.2–6 | radius with the period of one turn of the Earth: 42 164 km, speed 3.07 km/s | μ and ω |
| honest.8 | 50″ · 25 = 0.347°, 42 km at 7000 km | arithmetic |
| shape.2 | a − b = 21.38 km. A ball of 30 cm: 0.50 mm at each pole | WGS-84 |
| shape.8 | largest difference 0.192° near 45°, 21.4 km on the ground | the ellipse |
| shape.9 | N at the pole is 21.46 km longer than at the equator | M&C Eq. (2.73) |

## Pictures

The continents come from "Land, 1:110m" of Natural Earth (public domain), simplified to about one degree. They are only for the eye. The ellipses are drawn far too flat, and the screen says so. The three numbers of the station in local.1 are an invented position.

## Not shown on purpose

The z coordinate of a geodetic point (derivation D8), the components of the velocity in the RIC frame, the place where the in-track axis and the velocity differ most, the shift of a ground track from orbit to orbit, and the answers to the check-yourself questions.
