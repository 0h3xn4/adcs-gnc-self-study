"""Module 7 exam statement sets.

SPOILER WARNING: this file holds the answers of exam questions. Do not read
it while you study Module 7.
"""

from gnclab.model import ConceptCheck as C

CHECKS = [
    C("m07.C1", "m07.L1", "Linear models and their limits",
      "You linearise a nonlinear vehicle model about an equilibrium and design a controller "
      "on the linear model.",
      [(True, "The linear model holds only near the equilibrium."),
       (True, "A continuous-time linear system is asymptotically stable when all "
              "eigenvalues of A have negative real parts."),
       (True, "Before hardware tests, check the design in a nonlinear simulation with "
              "actuator limits, delays, noise and parameter errors."),
       (False, "Good linear margins prove that large-angle manoeuvres work."),
       (False, "A system with one eigenvalue at +0.1 1/s is stable if all the others are "
               "negative."),
       (False, "The linear model keeps the effect of actuator saturation.")]),
    C("m07.C2", "m07.L2", "Gain margin, phase margin and sensitivity",
      "You check the robustness of a single-loop design with its loop transfer function "
      "L(s).",
      [(True, "The gain margin is the factor by which the loop gain can grow at the phase "
              "crossover before the loop goes unstable."),
       (True, "With one gain crossover, the phase margin in radians divided by the gain "
              "crossover frequency gives the delay margin."),
       (True, "Both margins can look good while L(jw) still passes close to -1; the "
              "sensitivity peak Ms shows it."),
       (True, "1/Ms is the shortest distance from the Nyquist curve to -1."),
       (False, "A large gain margin alone guarantees robustness to time delay."),
       (False, "The phase margin is read where the phase of L reaches -180 deg."),
       (False, "A sensitivity peak Ms of 10 indicates a robust design.")]),
    C("m07.C3", "m07.L2", "PID implementation and discretisation",
      "You implement a PID controller in flight software, with a saturating actuator and a "
      "fixed sample rate.",
      [(True, "During saturation the integrator keeps integrating an error that the actuator "
              "cannot remove."),
       (True, "Back-calculation or clamping prevents integrator windup."),
       (True, "A pure derivative amplifies high-frequency noise; a low-pass filter on the "
              "derivative term limits it."),
       (True, "A derivative on the measurement, not on the error, avoids the derivative kick "
              "at setpoint steps."),
       (False, "Windup is a problem of the derivative term."),
       (False, "A zero-order hold adds no phase lag at a fixed sample rate."),
       (False, "Tustin discretisation can turn a stable continuous controller into an "
               "unstable one.")]),
    C("m07.C4", "m07.L3", "State feedback, LQR and the separation principle",
      "You design full-state feedback for a linear plant and add an observer.",
      [(True, "Pole placement fixes the eigenvalues, but not the size of the inputs or the "
              "robustness."),
       (True, "LQR trades state error against control effort through Q and R."),
       (True, "Bryson's rule, with weights from the inverse squares of the largest "
              "acceptable values, is a good start for Q and R."),
       (True, "The separation principle lets you design the controller and the observer "
              "eigenvalues independently."),
       (False, "LQG (LQR plus a Kalman filter) has the same guaranteed margins as LQR."),
       (False, "Pole placement works for any pair (A, B), controllable or not."),
       (False, "With the observer in the loop, the closed-loop eigenvalues differ from both "
               "designed sets.")]),
    C("m07.C5", "m07.L4", "Quaternion attitude control",
      "Your spacecraft attitude controller uses the PD law tau = -Kp dq_v - Kd omega.",
      [(True, "Without the sign of dq4, the body can rotate the long way round before it "
              "stops."),
       (True, "With sign(dq4) in the law, the controller takes the short rotation."),
       (True, "Near a 180 deg error, sign(dq4) can chatter with noise; hysteresis helps."),
       (True, "The gyroscopic term omega x (J omega) does no work, so the regulation law "
              "converges without cancelling it."),
       (False, "Unless the gyroscopic term is cancelled, the PD law cannot converge."),
       (False, "Cancelling omega x (J omega) works well even with a wrong inertia "
               "estimate."),
       (False, "The gyroscopic term grows linearly with the body rate.")]),
    C("m07.C6", "m07.L5", "Cascaded loops, mixer and saturation",
      "A quadrotor uses an inner rate loop, an outer attitude loop and a motor mixer.",
      [(True, "The inner rate loop must be much faster than the outer loop, else the loops "
              "interact."),
       (True, "The rate loop rejects torque disturbances early."),
       (True, "Yaw authority from rotor drag torque is small compared with roll and pitch "
              "authority."),
       (True, "When a motor saturates, the allocator of this module gives up yaw torque "
              "before roll and pitch torque."),
       (False, "The outer loop should have a higher bandwidth than the inner loop."),
       (False, "Clipping each torque axis on its own keeps the direction of the torque "
               "vector."),
       (False, "Yaw has the highest priority because it sets the thrust direction.")]),
]
