"""gnclab - an interactive GNC / flight-dynamics learning program.

Use it from the terminal (``gnclab next``) or from a lesson notebook::

    from gnclab import check, derive
    check("m01.L1")                       # run the auto-grader for a lesson
    derive("m01.D1")                      # show the task of a hand derivation
    derive("m01.D1", "...")               # check your final expression
    try_it("m01.elementary")              # quick check: one problem, then the answer
"""

# Modules such as ``gnclab.state`` read it.
__version__ = "0.19.0"

__all__ = ["check", "derive", "try_it", "__version__"]


def __getattr__(name):
    """Load ``check``, ``derive`` and ``try_it`` on first use: the command line starts
    without importing scipy and sympy (AUD-57)."""
    if name == "check":
        from gnclab.grading import check
        return check
    if name == "derive":
        from gnclab.derive import derive
        return derive
    if name == "try_it":
        from gnclab.drills import try_it
        return try_it
    raise AttributeError(f"module 'gnclab' has no attribute {name!r}")
