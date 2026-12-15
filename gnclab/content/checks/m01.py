"""Module 1 exam statement sets.

SPOILER WARNING: this file holds the answers of exam questions. Do not read
it while you study Module 1.
"""

from gnclab.model import ConceptCheck as C

CHECKS = [
    C("m01.C1", "m01.L1", "DCM properties and the passive convention",
      "Your code stores A_BN, the attitude matrix of frame B relative to frame N, in the "
      "course convention: r_B = A_BN r_N.",
      [(True, "The rows of A_BN are the B axes written in N components."),
       (True, "A_NB is the transpose of A_BN."),
       (True, "The attitude of C relative to N is A_CN = A_CB A_BN."),
       (False, "The columns of A_BN are the B axes written in N components."),
       (False, "A matrix with A^T A = I and det(A) = -1 is also a valid attitude matrix."),
       (False, "A DCM has 9 numbers and 3 constraints, so it has 6 degrees of freedom.")]),
    C("m01.C2", "m01.L1", "Axis and angle from a DCM",
      "You must extract the principal axis e and angle phi from a DCM, for every angle "
      "from 0 to 180 deg, in double precision.",
      [(True, "The axis e is the eigenvector of the DCM with eigenvalue 1."),
       (True, "Computing phi with arccos of a trace expression is badly conditioned for "
              "very small angles."),
       (True, "At exactly 180 deg the antisymmetric part of the DCM is zero, so the axis "
              "must come from the symmetric part."),
       (False, "The antisymmetric part A - A^T gives the axis reliably at every angle, "
               "including 180 deg."),
       (False, "In double precision, arccos returns angles down to about 1e-15 rad "
               "correctly."),
       (False, "Euler's rotation theorem holds only for rotations smaller than 180 deg.")]),
    C("m01.C3", "m01.L1", "Active versus passive rotations",
      "A colleague's simulator 'rotates vectors by the attitude'. For test rotations about "
      "one coordinate axis, your attitude code and theirs disagree by a sign in every "
      "off-diagonal term.",
      [(True, "The active and the passive matrix for the same axis and angle are transposes "
              "of each other."),
       (True, "In the passive convention the physical vector stays the same; only its "
              "components change to a new frame."),
       (True, "A hand-made 90 deg rotation about one axis is a good unit test of the "
              "convention."),
       (False, "Active and passive rotations by the same angle give the same matrix."),
       (False, "The passive matrix rotates the vector inside one fixed frame."),
       (False, "If both matrices are orthogonal with determinant +1, both codes must use "
               "the same convention.")]),
    C("m01.C4", "m01.L2", "Gimbal lock",
      "A spacecraft uses 3-2-1 Euler angles (yaw psi, pitch theta, roll phi) both for "
      "telemetry and inside its attitude propagation.",
      [(True, "At theta = +/-90 deg only the sum or the difference of psi and phi is "
              "defined."),
       (True, "Near theta = +/-90 deg, the Euler angle rates for a finite body rate can "
              "grow without bound."),
       (True, "For a strapdown spacecraft, gimbal lock is a property of the "
              "parameterisation, not of the hardware."),
       (False, "For 3-2-1 angles, gimbal lock occurs at theta = 0."),
       (False, "Another 3-parameter set, e.g. the rotation vector or MRPs, avoids "
               "singular points for all attitudes."),
       (False, "Gimbal lock on a strapdown spacecraft means that a gyro loses one of its "
               "measurement axes.")]),
    C("m01.C5", "m01.L3", "Quaternion product conventions",
      "A star tracker delivers Hamilton quaternions, scalar first. Your flight code uses "
      "the course (M&C) convention: scalar last, A(q ⊗ p) = A(q) A(p).",
      [(True, "Moving the scalar from first to last place does not, alone, convert a "
              "Hamilton quaternion product to the M&C product."),
       (True, "With the M&C product, quaternions compose in the same order as the DCM "
              "chain."),
       (True, "Mixing the two product conventions reverses the order of compositions."),
       (False, "The Hamilton and M&C quaternion conventions differ only in where the "
               "scalar is stored."),
       (False, "Eigen stores the scalar last, so Eigen uses the JPL (Shuster) convention."),
       (False, "A unit test with one rotation about a single axis catches every product "
               "convention error.")]),
    C("m01.C6", "m01.L3", "The double cover and the attitude error",
      "An attitude controller computes the error quaternion dq between the estimate q and "
      "the command q_c and feeds back the vector part of dq.",
      [(True, "q and -q give the same attitude matrix."),
       (True, "If dq4 < 0 and the controller ignores the sign, it can turn the long way "
              "round (unwinding)."),
       (True, "For small errors the rotation angle is about twice the norm of the vector "
              "part of dq."),
       (False, "2 acos(dq4) is the most precise way to compute a very small error angle."),
       (False, "q and -q describe two attitudes that are 180 deg apart."),
       (False, "Normalising dq removes the sign ambiguity.")]),
    C("m01.C7", "m01.L4", "Attitude integration and norm drift",
      "Your flight software propagates the attitude quaternion from gyro rates sampled at "
      "100 Hz.",
      [(True, "The exact kinematics keep |q| = 1, so norm drift comes from the numerical "
              "method."),
       (True, "For a rate held constant over a step, the closed-form update is a product "
              "of unit quaternions and keeps the norm."),
       (True, "Two axes that oscillate out of phase (coning) cause an attitude error in a "
              "simple update, even with perfect gyros."),
       (False, "RK4 keeps the quaternion norm exactly at 1 for any step size."),
       (False, "Halving the RK4 step halves its global error."),
       (False, "Normalising after each step makes the integration exact.")]),
]
