"""gnclab - an interactive GNC / flight-dynamics learning program.

Use it from the terminal (``gnclab next``) or from a lesson notebook::

    from gnclab import check, derive
    check("m01.L1")                       # run the auto-grader for a lesson
    derive("m01.D1")                      # show the task of a hand derivation
    derive("m01.D1", "...")               # check your final expression
    try_it("m01.elementary")              # quick check: one problem, then the answer
    worked_example("m01.L1")              # worked example, then steps for you
    recall("m01.L2")                      # recall first: what the lesson builds on
"""

# Modules such as ``gnclab.state`` read it.
__version__ = "0.21.1"

__all__ = ["check", "derive", "try_it", "worked_example", "recall", "__version__"]


def __getattr__(name):
    """Load ``check``, ``derive``, ``try_it``, ``worked_example`` and ``recall`` on first use: the
    command line starts without importing scipy and sympy (AUD-57)."""
    if name == "check":
        from gnclab.grading import check
        return check
    if name == "derive":
        from gnclab.derive import derive
        return derive
    if name == "try_it":
        from gnclab.drills import try_it
        return try_it
    if name == "recall":
        from gnclab.drills import recall
        return recall
    if name == "worked_example":
        from gnclab.worked import run
        return run
    raise AttributeError(f"module 'gnclab' has no attribute {name!r}")
