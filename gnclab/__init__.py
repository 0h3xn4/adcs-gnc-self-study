"""gnclab - an interactive GNC / flight-dynamics learning program.

Use it from the terminal (``gnclab next``) or from a lesson notebook::

    from gnclab import check, derive
    check("m01.L1")                       # run the auto-grader for a lesson
    derive("m01.D1", "1 + 2*cos(phi)")    # check a hand derivation
"""

from gnclab.grading import check
from gnclab.derive import derive

__all__ = ["check", "derive"]
__version__ = "0.10.0"
