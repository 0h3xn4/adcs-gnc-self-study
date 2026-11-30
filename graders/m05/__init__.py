"""Module 5 graders.

The checks use many small matrices. Multi-threaded BLAS only adds overhead
there and can make a grader very slow on a busy machine, so limit it to one
thread (this works when numpy is not imported yet).
"""

import os

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")
