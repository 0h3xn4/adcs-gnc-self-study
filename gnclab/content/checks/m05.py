"""Module 5 exam statement sets.

SPOILER WARNING: this file holds the answers of exam questions. Do not read
it while you study Module 5.
"""

from gnclab.model import ConceptCheck as C

CHECKS = [
    C("m05.C1", "m05.L1", "Least squares, conditioning and covariance",
      "You solve a weighted least-squares problem with a tall, poorly scaled matrix H.",
      [(True, "Forming H^T H squares the condition number."),
       (True, "QR or SVD on H is the preferred direct method."),
       (True, "Scaling the states (choice of units) can improve the conditioning."),
       (True, "A positive definite covariance matrix always has a Cholesky factor."),
       (False, "The normal equations and QR lose the same number of digits."),
       (False, "Strongly correlated variables can give a covariance matrix with negative "
               "eigenvalues."),
       (False, "Weighting each row by its inverse measurement variance makes the condition "
               "number irrelevant.")]),
    C("m05.C2", "m05.L2", "Kalman filter optimality and the Joseph form",
      "You implement a linear Kalman filter for a navigation problem.",
      [(True, "With Gaussian noises and the right model, it gives the minimum-variance "
              "estimate."),
       (True, "The Joseph form of the covariance update is valid for any gain."),
       (True, "The short form (I - KH) P is valid only for the optimal gain."),
       (True, "The filter is optimal only if F, H, Q and R are right."),
       (False, "The filter stays optimal with a wrong Q, because the measurements correct "
               "it."),
       (False, "The Joseph form needs fewer multiplications than the short form."),
       (False, "The covariance P depends on the measured values.")]),
    C("m05.C3", "m05.L2", "Batch, recursive least squares and the Kalman filter",
      "You compare batch least squares, recursive least squares and a Kalman filter on the "
      "same problem with a constant state.",
      [(True, "Recursive least squares processes one measurement at a time and gives the "
              "same result as batch."),
       (True, "A Kalman filter with Q = 0 is recursive least squares with the prior as a "
              "pseudo-measurement."),
       (True, "Batch processing is natural for orbit determination; recursive processing for "
              "real-time navigation."),
       (False, "Recursive least squares is less accurate than batch because it forgets old "
               "data."),
       (False, "With Q > 0, a Kalman filter gives the same estimate as batch least squares "
               "of a constant state."),
       (False, "Batch least squares needs a dynamic model with process noise.")]),
    C("m05.C4", "m05.L3", "Continuous to discrete noise models",
      "You convert a continuous-time noise model to the discrete model of a filter with a "
      "fixed step dt.",
      [(True, "Van Loan's method gives Phi and Q_d from one matrix exponential."),
       (True, "The first-order Q_d ≈ G Qc G^T dt misses the correlations between the "
              "states."),
       (True, "Qc is a spectral density and Q_d a covariance, so their units differ."),
       (True, "A first-order Gauss-Markov process has a bounded steady-state variance; a "
              "random walk does not."),
       (False, "Qc and Q_d have the same units."),
       (False, "The first-order approximation is exact for the double integrator."),
       (False, "A random walk has a bounded variance.")]),
    C("m05.C5", "m05.L4", "Tuning Q and R with NEES and NIS",
      "You tune Q and R of a new Kalman filter.",
      [(True, "Take R from sensor data first (lab tests, datasheets, Allan deviation), then "
              "tune Q."),
       (True, "NEES needs the truth, so you use it in Monte Carlo simulation."),
       (True, "NIS needs only the innovations, so it also works on real data."),
       (True, "An average NIS above the chi-square bound means that the filter is "
              "overconfident."),
       (False, "You can compute NEES from flight data without a truth reference."),
       (False, "An average NIS far below the bound means that Q or R is too small."),
       (False, "Q represents physical noise only, never model errors.")]),
    C("m05.C6", "m05.L4", "Observability and smoothing",
      "A filter estimates position from velocity measurements only. You also plan a "
      "smoother for post-flight analysis.",
      [(True, "Absolute position is unobservable with velocity measurements only."),
       (True, "An unobservable state keeps its prior covariance, or it grows with Q."),
       (True, "A smoother uses all the data and its covariance is no larger than the "
              "filter's."),
       (True, "At the last time step the smoothed estimate equals the filter estimate."),
       (False, "A smoother can run in real time with past data only."),
       (False, "More velocity measurements make the absolute position observable."),
       (False, "An RTS smoother needs no stored filter output.")]),
    C("m05.C7", "m05.L4", "A confident but wrong filter",
      "The filter's covariance looks small, but the estimates drift away from the truth.",
      [(True, "P comes from the model only, so a wrong model gives a confident but wrong "
              "P."),
       (True, "An unmodelled sensor bias can cause this; estimating it as a state can fix "
              "it."),
       (True, "Innovations that are not white point to a model error."),
       (False, "A small P proves that the estimate is accurate."),
       (False, "Making Q smaller is the usual fix."),
       (False, "Wrong time tags on the measurements cannot cause this.")]),
]
