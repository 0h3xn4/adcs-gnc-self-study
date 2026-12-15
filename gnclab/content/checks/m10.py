"""Module 10 exam statement sets.

SPOILER WARNING: this file holds the answers of exam questions. Do not read
it while you study Module 10.
"""

from gnclab.model import ConceptCheck as C

CHECKS = [
    C("m10.C1", "m10.L1", "The 6-DOF quadrotor model",
      "You write the 6-DOF equations of a quadrotor in NED, with an FRD body frame.",
      [(True, "The rotor thrust acts along the body z axis."),
       (True, "A common state is position, velocity, attitude quaternion and body rates: 13 "
              "numbers."),
       (True, "State the conventions (NED or ENU, FRD or FLU, quaternion order and product) "
              "before anything else."),
       (True, "The yaw moment comes from the rotor drag torques."),
       (False, "The thrust direction is fixed in the world frame."),
       (False, "Body rates are the time derivatives of the Euler angles."),
       (False, "In FRD the body z axis points up.")]),
    C("m10.C2", "m10.L2", "Specific force and the complementary filter",
      "A quadrotor flies, and its complementary filter uses the accelerometer for tilt.",
      [(True, "The accelerometer measures specific force, not gravity."),
       (True, "With rotor thrust only, the accelerometer reading points along the body z axis "
              "at any tilt, also while the vehicle accelerates sideways."),
       (True, "The filter treats the accelerometer tilt only as a weak 'probably level' hint, "
              "so it uses it with a small gain and a gate."),
       (True, "The gyro gives the short-term attitude; the accelerometer corrects the "
              "long-term drift."),
       (False, "The accelerometer measures gravity in body axes at all times."),
       (False, "A constant gyro bias has no effect on the filter output."),
       (False, "A higher accelerometer gain is always better in aggressive flight.")]),
    C("m10.C3", "m10.L2", "Cascaded loops on a multirotor",
      "You tune the cascaded position, attitude and rate loops of a multirotor.",
      [(True, "Tune from the inside out."),
       (True, "Each inner loop must be much faster than the loop around it."),
       (True, "With integrators, the outer loop must know when the inner loop saturates."),
       (False, "Tune the position loop first, then the rate loop."),
       (False, "Inner and outer loops can have the same bandwidth without problems."),
       (False, "Cascaded loops need no anti-windup.")]),
    C("m10.C4", "m10.L3", "Flight code in C",
      "You write the controller's flight code in C for a small flight computer.",
      [(True, "MISRA C forbids dynamic memory allocation and recursion."),
       (True, "Recursion makes the maximum stack size hard to bound."),
       (True, "At t = 1e5 s, time stored in float32 has a spacing of about 8 ms, so 1 ms "
              "steps are lost; an integer tick counter avoids this."),
       (True, "Back-to-back tests compare the C code with the design model on the same "
              "inputs, with a stated tolerance."),
       (False, "float32 has about 16 significant decimal digits."),
       (False, "Dynamic allocation inside the control loop is fine if the memory is freed in "
               "the same step."),
       (False, "Code that passes on the host (SIL) needs no test on the target "
               "processor.")]),
    C("m10.C5", "m10.L4", "Verification levels and requirements",
      "You verify the integrated flight software before the first flight.",
      [(True, "SIL runs the flight software on a workstation in a closed loop with the "
              "simulated plant."),
       (True, "HIL runs the real flight avionics against the simulator."),
       (True, "The same scenarios and pass criteria at each level let a difference point to "
              "its cause."),
       (True, "A verifiable requirement is quantitative and states its conditions."),
       (False, "Timing results from SIL also hold on the target processor."),
       (False, "A traceability matrix must link tests to requirements, but not requirements "
               "to tests."),
       (False, "Once a failed test is fixed, it should be left out of the test report.")]),
    C("m10.C6", "m10.L4", "Monte Carlo claims and dispersions",
      "You use a Monte Carlo campaign to claim a success probability for the landing.",
      [(True, "The claim holds for the dispersed model, not for reality; it is only as good "
              "as the dispersions."),
       (True, "With failures among the runs, an exact binomial bound needs more runs for the "
              "same claim."),
       (True, "Report the confidence interval, not only the pass fraction."),
       (True, "Investigate every failed run and every outlier."),
       (False, "If a run fails, rerun it with a new seed and keep the pass."),
       (False, "When the distribution of a parameter is unknown, a narrow normal "
               "distribution is the conservative choice."),
       (False, "Correlations between parameters can always be ignored.")]),
    C("m10.C7", "m10.L4", "Model validation from flight logs",
      "Your flight logs show 10 % more hover throttle than your SIL predicts.",
      [(True, "Measure the model inputs again: mass, centre of mass, and the motor and "
              "propeller thrust curve."),
       (True, "Check the sensor and actuator scaling (units, throttle mapping)."),
       (True, "Record the difference as a model-validation finding and re-run the campaign "
              "with measured values."),
       (False, "Raise the controller gains until the logs match; the model is fine."),
       (False, "A thrust-curve error cannot cause a 10 % throttle difference."),
       (False, "A SIL that matches the design requirements needs no comparison with flight "
               "data.")]),
]
