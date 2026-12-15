"""Module 6 exam statement sets.

SPOILER WARNING: this file holds the answers of exam questions. Do not read
it while you study Module 6.
"""

from gnclab.model import ConceptCheck as C

CHECKS = [
    C("m06.C1", "m06.L1", "The extended Kalman filter",
      "You build an EKF for a nonlinear tracking problem.",
      [(True, "The EKF linearises the models at the current estimate."),
       (True, "Central finite differences approximate a Jacobian more accurately than "
              "one-sided differences, but need more function evaluations."),
       (True, "The EKF works well when the nonlinearity is mild over the size of the "
              "uncertainty."),
       (False, "The EKF is the optimal estimator for nonlinear models."),
       (False, "The EKF needs no Jacobians."),
       (False, "A large initial error has no effect on whether the EKF converges.")]),
    C("m06.C2", "m06.L2", "Gyro noise and the Allan variance",
      "You have a 6-hour static gyro log, an Allan deviation plot of it, and a discrete "
      "gyro simulation.",
      [(True, "On the plot, white rate noise (ARW) gives a slope of -1/2."),
       (True, "Flicker noise gives a flat part (slope 0) in an Allan deviation plot."),
       (True, "In the simulation, the per-sample white rate noise std is the noise density "
              "divided by sqrt(dt)."),
       (False, "The per-sample rate noise std should be the same for every sample rate."),
       (False, "The Allan variance is the ordinary variance of the raw samples."),
       (False, "A one-minute log is enough to read the rate random walk.")]),
    C("m06.C3", "m06.L2", "The accelerometer as a gravity reference",
      "A drone attitude filter uses a gyro and an accelerometer only.",
      [(True, "Gravity gives roll and pitch, but not yaw."),
       (True, "Each unit-vector measurement carries only two independent pieces of "
              "attitude information."),
       (True, "A magnetometer, GNSS heading or vision can make yaw observable."),
       (True, "The accelerometer measures specific force, not gravity alone."),
       (False, "When the drone is level, the accelerometer gives yaw."),
       (False, "Yaw becomes observable if the filter runs fast enough."),
       (False, "The accelerometer is a good gravity reference during hard manoeuvres.")]),
    C("m06.C4", "m06.L3", "Static attitude determination and its accuracy",
      "You determine attitude from vector measurements, e.g. a Sun sensor and a "
      "magnetometer.",
      [(True, "TRIAD trusts the first vector completely, so it is not optimal."),
       (True, "The q-method takes the eigenvector of Davenport's K matrix with the largest "
              "eigenvalue."),
       (True, "Two nearly parallel vectors give a large error about their common "
              "direction."),
       (True, "A star tracker is much less accurate about its boresight than across it."),
       (False, "QUEST and the q-method solve different optimisation problems."),
       (False, "TRIAD accepts any number of vectors."),
       (False, "The attitude error depends only on the sensor noise, not on the "
               "geometry.")]),
    C("m06.C5", "m06.L4", "The multiplicative EKF",
      "Your attitude filter is a multiplicative EKF (MEKF) with a gyro bias state.",
      [(True, "The attitude error state is a small rotation with three parameters."),
       (True, "After each update the correction goes into the quaternion and the attitude "
              "error state is reset to zero."),
       (True, "An additive update of the four quaternion components breaks the unit "
              "norm."),
       (True, "The quaternion is propagated with the bias-corrected gyro rate."),
       (False, "The attitude part of the MEKF covariance is a 4x4 matrix."),
       (False, "The bias estimate is reset to zero after each update."),
       (False, "The three-parameter error representation is singular for small errors.")]),
    C("m06.C6", "m06.L4", "Filter consistency without truth",
      "Your attitude filter runs on real flight data, with no truth reference.",
      [(True, "The innovations should be zero mean and white."),
       (True, "In a consistent linear Kalman filter, the NIS of an m-dimensional "
              "measurement follows a chi-square distribution with m degrees of freedom."),
       (True, "Innovations that are correlated from step to step show that the filter is "
              "not consistent."),
       (False, "An NIS that is too small means the filter is overconfident."),
       (False, "Without truth there is no way to check the filter's consistency."),
       (False, "Innovations with a non-zero mean are normal for a well-tuned filter.")]),
    C("m06.C7", "m06.L5", "The unscented Kalman filter",
      "You replace an EKF with a UKF.",
      [(True, "The UKF propagates 2n+1 sigma points and needs no Jacobians."),
       (True, "The unscented transform is exact for linear functions."),
       (True, "beta = 2 is the suggested value for a Gaussian prior."),
       (True, "Like the EKF, the UKF rests on a Gaussian assumption."),
       (False, "A negative lambda always keeps the covariance positive definite."),
       (False, "The UKF handles multi-peaked posteriors as well as a particle filter."),
       (False, "alpha has no effect on the spread of the sigma points.")]),
]
