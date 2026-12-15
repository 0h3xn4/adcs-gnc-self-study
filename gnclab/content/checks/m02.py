"""Module 2 exam statement sets.

SPOILER WARNING: this file holds the answers of exam questions. Do not read
it while you study Module 2.
"""

from gnclab.model import ConceptCheck as C

CHECKS = [
    C("m02.C1", "m02.L1", "Physical inertia matrices and principal axes",
      "You receive an inertia matrix from CAD and must use it in the attitude simulator.",
      [(True, "A physical inertia matrix is symmetric and positive semi-definite."),
       (True, "Each principal moment is at most the sum of the other two."),
       (True, "If two principal moments are nearly equal, a small change of the matrix can "
              "turn the principal axes a lot."),
       (True, "An eigenvector may need a sign flip so that the principal frame is "
              "right-handed."),
       (False, "Positive diagonal elements in the CAD frame prove that the matrix is "
               "physical."),
       (False, "Every textbook and CAD tool uses the same sign convention for the products "
               "of inertia."),
       (False, "An inertia matrix about any reference point can go into Euler's equations "
               "without change.")]),
    C("m02.C2", "m02.L2", "Spin stability and energy dissipation",
      "A spacecraft with three different principal moments spins about one principal axis. "
      "No external torque acts.",
      [(True, "For a rigid body, spin about the intermediate axis is unstable."),
       (True, "With energy dissipation (fuel slosh, flexible antennas), |H| stays constant "
              "while the kinetic energy decreases."),
       (True, "With energy dissipation, only spin about the major axis is stable in the long "
              "run."),
       (False, "Spin about the minor axis stays stable when energy dissipates."),
       (False, "For a perfectly rigid body, spin about the major axis is the only stable "
               "spin."),
       (False, "Energy dissipation inside the spacecraft turns the angular momentum vector "
               "in inertial space.")]),
    C("m02.C3", "m02.L2", "Euler's equations with reaction wheels",
      "You add reaction wheels with total stored momentum h to a rigid-body simulator.",
      [(True, "The total angular momentum about the centre of mass is H = I omega + h."),
       (True, "The omega x h term couples the stored wheel momentum to the body rate."),
       (True, "In the course form of Euler's equations, a change of the stored wheel "
              "momentum h enters the body equation as -dh/dt."),
       (False, "Internal wheel torques change the total angular momentum of the "
               "spacecraft."),
       (False, "Stored wheel momentum has no effect on the body motion while the wheel "
               "speeds stay constant."),
       (False, "Euler's equations hold in the body frame without the transport theorem "
               "term because the body frame turns with the body.")]),
    C("m02.C4", "m02.L2", "Polhode and the tennis-racket effect",
      "Telemetry of a torque-free spacecraft shows the body rate vector moving in the body "
      "frame.",
      [(True, "The path of the body rate on the inertia ellipsoid, seen in the body frame, "
              "is the polhode."),
       (True, "H_B stays on the sphere |H_B| = H, and the energy constraint cuts that sphere "
              "along the path of H_B."),
       (True, "Near the intermediate axis the body can make repeated half-turn flips while H "
              "stays fixed in inertial space."),
       (False, "In the tennis-racket effect the angular momentum vector flips in inertial "
               "space."),
       (False, "The polhode is the path of H seen in the inertial frame."),
       (False, "A polhode near the separatrix proves that an external torque acts.")]),
    C("m02.C5", "m02.L3", "Axisymmetric torque-free motion",
      "An axisymmetric spacecraft (two equal transverse moments) is torque-free and has a "
      "small nutation angle.",
      [(True, "The rate about the symmetry axis stays constant."),
       (True, "The nutation angle stays constant."),
       (True, "In inertial space the symmetry axis cones about the fixed angular momentum "
              "vector."),
       (False, "In inertial space the angular momentum vector cones about the symmetry "
               "axis."),
       (False, "The nutation angle grows slowly even without torque or energy loss."),
       (False, "The transverse rate component has a constant direction in the body "
               "frame.")]),
    C("m02.C6", "m02.L3", "Gyroscopic stiffness",
      "A spin-stabilised spacecraft with a large angular momentum H meets a small constant "
      "disturbance torque.",
      [(True, "H moves in the direction of the torque vector, not of the force that makes "
              "the torque."),
       (True, "For the same torque, a larger |H| makes the spin axis drift more slowly."),
       (True, "The price of the stiffness: re-pointing the spin axis needs a large torque or "
              "a long time."),
       (False, "The spin axis turns in the direction of the force that causes the torque."),
       (False, "At a high enough spin rate the drift stops completely."),
       (False, "Spin stabilisation keeps all three axes stable without active control.")]),
    C("m02.C7", "m02.L4", "Numerical health checks of a simulator",
      "The kinetic energy in your torque-free rigid-body simulation slowly grows.",
      [(True, "Forward Euler adds energy to an oscillation, so it can cause this growth."),
       (True, "With RK4 in its convergent range, halving the step should cut the attitude "
              "error by about a factor of 16."),
       (True, "The drift of the inertial H vector, not only of |H|, also tests the coupling "
              "with the attitude kinematics."),
       (False, "A conserved energy proves that the simulator is correct."),
       (False, "Energy growth always means that the inertia matrix is not physical."),
       (False, "RK4 is stable for every step size.")]),
    C("m02.C8", "m02.L4", "The gravity-gradient torque",
      "A spacecraft in a circular low Earth orbit feels the gravity-gradient torque.",
      [(True, "The torque is zero when the nadir direction is along a principal axis."),
       (True, "The torque is perpendicular to the nadir direction."),
       (True, "The torque grows with the differences between the principal moments."),
       (True, "A stable equilibrium has the minor axis along nadir."),
       (False, "A body with three equal principal moments gets the largest torque."),
       (False, "The stable gravity-gradient attitude has the major axis along nadir."),
       (False, "Gravity-gradient torque is negligible for every spacecraft in LEO.")]),
]
