"""Check the final result of a hand derivation with sympy.

You derive on paper. You type only the final expression. The checker tells
you right or wrong. It never shows the target expression.
"""

from __future__ import annotations

import sys
import types

import numpy as np
import sympy as sp

from gnclab import content, safeparse, state

_FUNCS = {name: getattr(sp, name) for name in
          ("sin", "cos", "tan", "asin", "acos", "atan", "atan2", "sqrt", "exp", "log", "pi")}


def _parse(expr: str, names: list[str]) -> sp.Expr:
    local = dict(_FUNCS)
    local.update({n: sp.Symbol(n, real=True) for n in names})
    parsed = safeparse.parse(expr, local)
    unknown = {str(s) for s in parsed.free_symbols} - set(names)
    if unknown:
        raise safeparse.ParseError(
            f"unknown symbol(s) {', '.join(sorted(unknown))}; use only {', '.join(names)}")
    return parsed


def _has_decimals(expr: sp.Expr) -> bool:
    return bool(expr.atoms(sp.Float))


def is_correct(item_id: str, expr: str, samples: int = 25, seed: int = 0) -> bool:
    item = content.derivation(item_id)
    given = _parse(expr, item.symbols)
    target = _parse(item.target, item.symbols)
    if item.mode == "exact":
        return sp.expand(given - target) == 0
    f_given = sp.lambdify([sp.Symbol(n, real=True) for n in item.symbols], given, "numpy")
    f_target = sp.lambdify([sp.Symbol(n, real=True) for n in item.symbols], target, "numpy")
    rng = np.random.default_rng(seed)
    for _ in range(samples):
        point = item.sampler(rng)
        args = [point.get(n, 0.0) for n in item.symbols]
        a, b = complex(f_given(*args)), complex(f_target(*args))
        if not np.isclose(a, b, rtol=1e-9, atol=1e-9):
            return False
    return True


def derive(item_id: str, expr: str | None = None, record: bool = True) -> bool | None:
    """Show the task (no ``expr``) or check your final expression."""
    item = content.derivation(item_id)
    item_id = item.id
    if expr is None or expr.strip() in {"", "..."}:
        if expr is not None:
            print("Replace \"...\" with your final expression.\n")
        print(f"{item.id}: {item.prompt}")
        print(f"Allowed symbols: {', '.join(item.symbols)}. Write Python/sympy syntax, "
              "e.g. 2*sin(phi)**2.")
        return None
    if item.mode == "exact":
        try:
            if _has_decimals(_parse(expr, item.symbols)):
                print(f"✗ {item_id}: this item is checked exactly. Use exact fractions "
                      "such as z/24, not decimals such as 0.0417*z. This try is not recorded.")
                return False
        except safeparse.ParseError:
            pass                       # reported below
    try:
        ok = is_correct(item_id, expr)
    except safeparse.ParseError as exc:
        print(f"✗ Could not read the expression: {exc}. This try is not recorded.")
        return False
    except (sp.SympifyError, ValueError, TypeError, AttributeError, KeyError,
            OverflowError, ZeroDivisionError) as exc:
        print(f"✗ Could not evaluate the expression ({type(exc).__name__}). "
              "Check the brackets and the function names. This try is not recorded.")
        return False
    if record:
        state.record_derivation(item_id, ok)
    if ok:
        print(f"✓ {item_id} correct.")
    else:
        hint = (" (Exact mode: give the truncated polynomial, not the closed form.)"
                if item.mode == "exact" else "")
        print(f"✗ {item_id} not equal to the expected result. Check signs, factors of 2 "
              f"and the convention.{hint} A wrong try is a normal step: try again, there is "
              "no penalty.")
    return ok


class _CallableModule(types.ModuleType):
    """``gnclab.derive`` is both this module and the function ``derive``.

    ``gnclab/__init__.py`` loads ``derive`` on first use (so the command
    line starts without sympy). Python then sets the attribute
    ``gnclab.derive`` to this module, so ``from gnclab import derive`` can
    return the module. Calling the module calls the function.
    """

    def __call__(self, *args, **kwargs):
        return derive(*args, **kwargs)


sys.modules[__name__].__class__ = _CallableModule
