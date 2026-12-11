"""gnclab - an interactive GNC / flight-dynamics learning program.

Use it from the terminal (``gnclab next``) or from a lesson notebook::

    from gnclab import check, derive
    check("m01.L1")                       # run the auto-grader for a lesson
    derive("m01.D1")                      # show the task of a hand derivation
    derive("m01.D1", "...")               # check your final expression
"""

# Set before the imports below: modules such as ``gnclab.state`` read it.
__version__ = "0.10.5"

from gnclab.grading import check  # noqa: E402
from gnclab.derive import derive  # noqa: E402

__all__ = ["check", "derive", "__version__"]
