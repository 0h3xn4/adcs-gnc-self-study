"""Grader m10.L4 - Verification and validation.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy import stats

from graders.m10._support import arr, fmt, ws

RNG = np.random.default_rng(4040)

SPEC = {"mass_pct": 10.0, "inertia_pct": 15.0, "motor_pct": 5.0,
        "gyro_bias_sigma": 0.01, "accel_bias_sigma": 0.1}
ZERO = {"mass_pct": 0.0, "inertia_pct": 0.0, "motor_pct": 0.0,
        "gyro_bias_sigma": 0.0, "accel_bias_sigma": 0.0}


def _pair(x, name):
    a = arr(x, (2,), name)
    return float(a[0]), float(a[1])


def test_clopper_pearson():
    """clopper_pearson: each bound puts exactly (1 - conf)/2 binomial tail beyond it"""
    for n, k, conf in [(10, 7, 0.95), (50, 48, 0.9), (200, 191, 0.99), (30, 15, 0.8),
                       (1000, 999, 0.95), (7, 1, 0.95)]:
        lo, hi = _pair(ws.clopper_pearson(k, n, conf), "clopper_pearson")
        a = (1 - conf) / 2
        tail_lo = stats.binom.sf(k - 1, n, lo)      # P(X >= k | p = lo)
        tail_hi = stats.binom.cdf(k, n, hi)         # P(X <= k | p = hi)
        if not (np.isclose(tail_lo, a, rtol=1e-6) and np.isclose(tail_hi, a, rtol=1e-6)):
            hint = ""
            if np.isclose(tail_lo, 2 * a, rtol=1e-6):
                hint = "  The bounds are one-sided (1 - conf), not two-sided ((1 - conf)/2)."
            pytest.fail(f"k = {k}, n = {n}, conf = {conf}: got ({lo:.5f}, {hi:.5f}); tail masses "
                        f"{tail_lo:.4g} and {tail_hi:.4g}, expected {a:.4g} each.{hint}",
                        pytrace=False)


def test_clopper_pearson_edges():
    """clopper_pearson: k = 0 gives lo = 0, k = n gives hi = 1 (no NaN)"""
    lo, hi = _pair(ws.clopper_pearson(0, 20, 0.95), "clopper_pearson")
    if lo != 0.0 or not np.isclose(stats.binom.cdf(0, 20, hi), 0.025, rtol=1e-6):
        pytest.fail(f"k = 0, n = 20: got ({lo}, {hi})", pytrace=False)
    lo, hi = _pair(ws.clopper_pearson(20, 20, 0.95), "clopper_pearson")
    if hi != 1.0 or not np.isclose(lo, 0.025 ** (1 / 20), rtol=1e-6):
        pytest.fail(f"k = n = 20: got ({lo}, {hi})", pytrace=False)


def test_wilson_interval():
    """wilson_interval: bounds solve (p_hat - p)^2 = z^2 p (1 - p) / n"""
    for n, k, conf in [(10, 7, 0.95), (50, 50, 0.9), (200, 191, 0.99), (30, 0, 0.95), (1, 1, 0.8)]:
        lo, hi = _pair(ws.wilson_interval(k, n, conf), "wilson_interval")
        z = stats.norm.isf((1 - conf) / 2)
        ph = k / n
        # (1 + z^2/n) p^2 - (2 ph + z^2/n) p + ph^2 = 0
        roots = np.sort(np.roots([1 + z * z / n, -(2 * ph + z * z / n), ph * ph]).real)
        if not np.allclose([lo, hi], roots, atol=1e-10):
            hint = ""
            if np.allclose([lo, hi], [ph - z * np.sqrt(ph * (1 - ph) / n),
                                      ph + z * np.sqrt(ph * (1 - ph) / n)], atol=1e-10):
                hint = "  This is the Wald interval."
            pytest.fail(f"k = {k}, n = {n}, conf = {conf}: expected {fmt(roots)}, got "
                        f"[{lo:.5f}, {hi:.5f}].{hint}", pytrace=False)


def test_success_run_n():
    """success_run_n: smallest zero-failure test count for a reliability claim"""
    for p_req, conf in [(0.9, 0.9), (0.95, 0.9), (0.99, 0.95), (0.999, 0.9), (0.5, 0.75),
                        (0.97, 0.8), (0.9, 0.99)]:
        n = int(np.squeeze(ws.success_run_n(p_req, conf)))
        m = np.arange(1, 20000)
        ok = m[stats.binom.pmf(m, m, p_req) <= 1 - conf + 1e-15]
        if n != ok[0]:
            hint = "  Off by one." if abs(n - ok[0]) == 1 else ""
            pytest.fail(f"p_req = {p_req}, conf = {conf}: expected {ok[0]}, got {n}.{hint}",
                        pytrace=False)


def test_sample_dispersions_format():
    """sample_dispersions: keys, shapes, reproducible with the seed"""
    d1 = ws.sample_dispersions(50, 7, SPEC)
    d2 = ws.sample_dispersions(50, 7, SPEC)
    d3 = ws.sample_dispersions(50, 8, SPEC)
    for key, shape in [("mass_scale", (50,)), ("inertia_scale", (50, 3)), ("motor_scale", (50, 4)),
                       ("gyro_bias", (50, 3)), ("accel_bias", (50, 3))]:
        if key not in d1:
            pytest.fail(f"key {key!r} is missing", pytrace=False)
        arr(d1[key], shape, key)
        if not np.array_equal(d1[key], d2[key]):
            pytest.fail(f"{key}: the same seed gives different samples", pytrace=False)
        if np.array_equal(d1[key], d3[key]):
            pytest.fail(f"{key}: seeds 7 and 8 give the same samples", pytrace=False)


def test_sample_dispersions_statistics():
    """sample_dispersions: bounds, means, standard deviations, independence (n = 20000)"""
    n = 20000
    d = {k: np.asarray(v, float) for k, v in ws.sample_dispersions(n, 3, SPEC).items()}
    for key, pct in [("mass_scale", SPEC["mass_pct"]), ("inertia_scale", SPEC["inertia_pct"]),
                     ("motor_scale", SPEC["motor_pct"])]:
        x = d[key]
        b = pct / 100
        if x.min() < 1 - b - 1e-12 or x.max() > 1 + b + 1e-12:
            pytest.fail(f"{key} leaves [1 - {b}, 1 + {b}]", pytrace=False)
        sd = b / np.sqrt(3)
        if np.any(np.abs(np.atleast_2d(x.T).mean(axis=-1) - 1) > 5 * sd / np.sqrt(n)):
            pytest.fail(f"{key}: mean is not 1", pytrace=False)
        got = np.atleast_2d(x.T).std(axis=-1)
        if np.any(np.abs(got / sd - 1) > 0.05):
            hint = "  Looks normal, not uniform." if np.all(np.abs(got / b - 1) < 0.05) else ""
            pytest.fail(f"{key}: standard deviation {fmt(got)}, expected {sd:.4f} "
                        f"(uniform +/- {pct}%).{hint}", pytrace=False)
    for key, sig in [("gyro_bias", SPEC["gyro_bias_sigma"]), ("accel_bias", SPEC["accel_bias_sigma"])]:
        x = d[key]
        if np.any(np.abs(x.mean(axis=0)) > 5 * sig / np.sqrt(n)):
            pytest.fail(f"{key}: mean is not zero", pytrace=False)
        if np.any(np.abs(x.std(axis=0) / sig - 1) > 0.05):
            pytest.fail(f"{key}: standard deviation {fmt(x.std(axis=0))}, expected {sig}",
                        pytrace=False)
        if stats.kstest(x[:, 0] / sig, "norm").pvalue < 1e-4:
            pytest.fail(f"{key} is not normally distributed", pytrace=False)
    allcols = np.column_stack([d["mass_scale"], d["inertia_scale"], d["motor_scale"],
                               d["gyro_bias"], d["accel_bias"]])
    c = np.corrcoef(allcols.T) - np.eye(allcols.shape[1])
    if np.abs(c).max() > 0.05:
        pytest.fail(f"dispersions are correlated (max |rho| = {np.abs(c).max():.2f}); they must be "
                    "independent", pytrace=False)


def _check_mc(res, n):
    for key in ("n", "k", "max_err", "pass", "ci"):
        if key not in res:
            pytest.fail(f"result key {key!r} is missing", pytrace=False)
    err = arr(res["max_err"], (n,), "max_err")
    ok = np.asarray(res["pass"], bool)
    if ok.shape != (n,):
        pytest.fail(f"pass has shape {ok.shape}, expected ({n},)", pytrace=False)
    if not np.array_equal(ok, err <= 0.1):
        pytest.fail("pass does not equal max_err <= 0.1 m", pytrace=False)
    if int(res["k"]) != int(ok.sum()) or int(res["n"]) != n:
        pytest.fail(f"k = {res['k']}, n = {res['n']} do not match the pass flags", pytrace=False)
    lo, hi = _pair(res["ci"], "ci")
    k = int(ok.sum())
    lo_ref = 0.0 if k == 0 else stats.beta.ppf(0.025, k, n - k + 1)
    hi_ref = 1.0 if k == n else stats.beta.ppf(0.975, k + 1, n - k)
    if not np.allclose([lo, hi], [lo_ref, hi_ref], atol=1e-9):
        pytest.fail(f"ci = ({lo:.4f}, {hi:.4f}) is not the 95% Clopper-Pearson interval for k = {k}, "
                    f"n = {n}", pytrace=False)
    return err


def test_monte_carlo_consistency():
    """monte_carlo: result format, pass flags, k and the 95% Clopper-Pearson interval"""
    res = ws.monte_carlo(3, 21, SPEC, t_end=4.0)
    _check_mc(res, 3)


def test_monte_carlo_reproduces_run():
    """monte_carlo: run 1 equals run_sil with dispersion sample 1 and seed + 2"""
    res = ws.monte_carlo(2, 31, SPEC, t_end=3.5)
    err = _check_mc(res, 2)
    d = ws.sample_dispersions(2, 31, SPEC)
    sc = ws.default_scenario()
    sc["t_end"] = 3.5
    pl = sc["plant"]
    pl["m"] = pl["m"] * float(np.asarray(d["mass_scale"])[1])
    pl["J"] = pl["J"] @ np.diag(np.asarray(d["inertia_scale"])[1])
    pl["motor_scale"] = np.asarray(d["motor_scale"])[1]
    sc["sensors"]["gyro_bias"] = np.asarray(d["gyro_bias"])[1]
    sc["sensors"]["accel_bias"] = np.asarray(d["accel_bias"])[1]
    log = ws.run_sil(sc, 31 + 2)
    t = np.asarray(log["t"])
    expected = float(np.max(np.abs(np.asarray(log["p"])[t >= 3.0] - sc["p_ref"])))
    if not np.isclose(err[1], expected, rtol=1e-12, atol=1e-15):
        pytest.fail(f"max_err[1] = {err[1]:.6f} m, but the documented run gives {expected:.6f} m",
                    pytrace=False)


def test_monte_carlo_nominal_passes():
    """monte_carlo: with zero dispersion every run meets the hover requirement"""
    res = ws.monte_carlo(2, 5, ZERO, t_end=4.0)
    _check_mc(res, 2)
    if int(res["k"]) != 2:
        pytest.fail(f"nominal runs fail the hover requirement: max_err = {fmt(res['max_err'])}",
                    pytrace=False)


def test_trace_matrix():
    """trace_matrix finds uncovered requirements, orphan tests and the coverage"""
    reqs = ["R-01", "R-02", "R-03", "R-04"]
    tests = {"T-10": ["R-01"], "T-11": ["R-01", "R-03"], "T-12": [], "T-13": ["R-09"],
             "T-14": ["R-03", "R-07"]}
    r = ws.trace_matrix(reqs, tests)
    if list(r.get("uncovered", [None])) != ["R-02", "R-04"]:
        pytest.fail(f"uncovered: expected ['R-02', 'R-04'], got {r.get('uncovered')}", pytrace=False)
    if list(r.get("orphans", [None])) != ["T-12", "T-13", "T-14"]:
        pytest.fail(f"orphans: expected ['T-12', 'T-13', 'T-14'], got {r.get('orphans')}",
                    pytrace=False)
    if not np.isclose(float(r.get("coverage", -1)), 0.5):
        pytest.fail(f"coverage: expected 0.5, got {r.get('coverage')}", pytrace=False)
    r = ws.trace_matrix(["A"], {"t": ["A"]})
    if list(r["uncovered"]) != [] or list(r["orphans"]) != [] or not np.isclose(r["coverage"], 1.0):
        pytest.fail("a fully traced set must give no findings and coverage 1.0", pytrace=False)
