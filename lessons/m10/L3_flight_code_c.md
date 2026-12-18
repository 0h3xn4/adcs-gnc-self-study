# M10 · L3 — Flight code in C

**Read:** ~10 min · **Work:** 3–4 h · **Grader:** `gnclab check m10.L3`

**After this lesson you can:**

1. Write C99 flight functions with fixed-size data, status codes and no allocation.
2. Implement a rate PID with conditional-integration anti-windup and output limits.
3. Test C code back-to-back against a Python model, including edge inputs.

---

## Read

**Recall first.** One problem for each idea from earlier lessons that
this lesson uses. Answer from memory.

```python
from gnclab import recall
recall("m10.L3")   # recall first: the answer and the reason come after
```

### From design model to flight code

Your Python functions from Lesson 2 are the **design model**: easy to plot,
easy to change. The flight code is often C: for example, the LADEE
spacecraft's control software was C code generated from Simulink models
(Gundy-Burlet 2013). The question to answer: does the flight code do
**exactly** what the design model does? Lesson 3 moves three pieces to C:

* quaternion product and normalisation,
* one step of the complementary filter,
* one step of the rate PID.

The files:

* `workspace/m10_c/gnc.h` — the **contract**: types, function signatures,
  return codes, and the exact algorithms. Read it first. Do not edit it.
* `workspace/m10_c/gnc.c` — **your** implementation. The stub compiles,
  but every function returns `GNC_ERR_NOT_IMPLEMENTED` (−99).

### Rules for flight code

The first two rules are in MISRA C:2012 (Dir 4.12, Rules 21.3 and 17.2;
see Bagnara et al. 2021, §III-G). The "Power of Ten" rules of the NASA/JPL
Laboratory for Reliable Software (Holzmann) contain them too: no direct
or indirect recursion (Rule 1), a fixed upper bound for every loop
(Rule 2), and no dynamic memory allocation after initialization (Rule 3). The others are rules of this course's
contract. Each one has a reason:

| Rule | Reason |
| --- | --- |
| No `malloc`/`free` (MISRA C Dir 4.12, Rule 21.3) | Out-of-memory failures, fragmentation and variable allocation time are hard to rule out. Some standards allow allocation at start-up only (Bagnara et al. 2021). |
| Fixed-size arrays, no recursion (MISRA C Rule 17.2) | Recursion makes the maximum stack size hard to bound (Bagnara et al. 2021). |
| No mutable global or `static` data in algorithms | The function result depends only on its inputs and the state you pass. Same inputs, same outputs; two instances cannot disturb each other. |
| No I/O, no libc beyond `<math.h>` | The function needs no operating-system services. |
| Every function returns a status | The caller must know when an output is a fallback, not a result. |
| Never output NaN or Inf | A NaN fed into the next step of the loop corrupts every result computed from it. |

The PID keeps memory between steps (integrator, last measurement). That
memory lives in a **state struct that the caller owns**
(`gnc_pid_state_t`). The function changes only what you pass to it.

### Defensive inputs

Sensors fail. A bus error can deliver NaN, a timer glitch can give
$\Delta t = 0$. The contract says what to do in each case. Read it
carefully:

* Check inputs for NaN and ±Inf. C99 `<math.h>` has the classification
  macro `isfinite`: it is true only for zero, subnormal and normal values,
  not for infinities or NaN (ISO/IEC 9899:TC3, draft N1256, §7.12.3.2).
* A zero-length quaternion cannot be normalised: return the identity and
  `GNC_ERR_BAD_INPUT`.
* In the filter, an accelerometer sample that fails the gate is not an
  error. It is simply not used.
* On bad input the PID leaves its state **unchanged** and outputs zero
  torque. Ask yourself why "unchanged" is safer than "reset".

Also watch **aliasing**: `gnc_quat_mult(q, p, q)` must work. Compute into
local variables first, then copy.

### The PID, exactly

The contract fixes every detail: derivative on the **measurement** (no
"kick" when the command jumps), the integrator updated before use, and
**conditional integration**. If the output would saturate *and* the error
pushes further into saturation, the integrator does not grow. This
prevents **windup**: without it, the integrator fills up during a long
saturation, and the output stays saturated long after the error has
changed sign (Feedback Systems §11.4, p. 11-15). Conditional integration
(integrator clamping) is one of the common cures (Caparroz et al. 2026,
§3). Derivation **D6** gives the transfer function of the integral path.
A running sum, written with the shift operator $z^{-1}$, is treated in
Chen et al. 2026, §II-A (rectangle rules for discretising an integrator).

Derivative on the measurement is the setpoint-weighting choice $\gamma = 0$
of Feedback Systems (§11.5, p. 11-20): it avoids the large control peak
that a step in the reference would cause.

```python
from gnclab import try_it
try_it("m10.pid-discrete")   # quick check: the answer and the reason come after
```

### Floating point

The contract uses `double`. If your target only computes fast in
`float`, know the cost: IEEE binary32 has a 24-bit significand (unit
roundoff about $6\times10^{-8}$, so about 7 decimal digits); binary64 has
53 bits (Benner & Liu 2026, Table 1.1). A trap: a flight-time counter in
`float` seconds. After a day its spacing is $2^{-7}$ s ≈ 7.8 ms, so adding
1 ms gives the same number back (this is called *absorption*: Bagnara et
al. 2021b, §1.3, p. 6, Def. 1). Use integer ticks for time.

Two runs of the same C code with the same inputs must give
**bit-identical** results. Your Python model and your C code will
usually **not** agree to the last bit: the order of operations, compiler
transformations and math libraries differ (Bagnara et al. 2021b, §1). So
back-to-back tests need a tolerance. Choose it with care: too loose, and
it hides real bugs (a float32 implementation); too tight, and it fails
on round-off. The grader uses $10^{-9}$ in float64.

Compilers may transform floating-point code in ways that change the
result; some compilers have options that forbid this (Bagnara et al.
2021b, §1). Two gcc examples (GCC manual, "Options That Control
Optimization"): `-ffp-contract=fast` lets gcc form fused multiply-add
operations where the target has them, and `-ffp-contract=off` disables
this contraction. `-ffast-math` enables, among others,
`-ffinite-math-only`, which lets gcc assume that no value is NaN or ±Inf;
the manual warns that it can give incorrect output for programs that
depend on exact IEEE or ISO rules. The grader fixes the options. It compiles with

```
gcc -std=c99 -O2 -Wall -Wextra -pedantic -ffp-contract=off -fno-stack-protector -fPIC
```

and treats every warning as a failure.

```python
from gnclab import try_it
try_it("m10.numerics")   # quick check: the answer and the reason come after
```

### Back-to-back testing

The grader builds your `gnc.c` into a shared library in a temporary
folder, calls it from Python through `ctypes`, and feeds the same input
sequences into the C code and a Python reference: 2000 filter steps
through the gate, 2000 PID steps in and out of saturation, and a list of
edge inputs. It also checks the object file: only allowed headers, no
undefined symbols outside `libm` (except a few helpers that the compiler
may call, such as `memcpy`), no writable global data.

Model-based projects compare their code with the model in the same
spirit: LADEE tested its auto-generated C code in processor-in-the-loop
and hardware-in-the-loop test beds and kept its unit tests as a permanent
regression suite (Gundy-Burlet 2013, §§V–VI). Your test vectors become
part of the code's verification record (Lesson 4).

---

## See it

Call **your** C code from Python. The cell compiles `gnc.c` into a temporary
folder and calls `gnc_quat_mult`. While the stub is in place, it prints
status −99. `gnclab.cbuild` finds your C compiler (gcc, clang, or `zig cc`
on Windows) and names the library for your system (`libgnc.so` or
`gnc.dll`):

```python
import ctypes, tempfile, pathlib
from gnclab import cbuild
from gnclab.paths import repo_root

src = repo_root() / "workspace" / "m10_c" / "gnc.c"
cc = cbuild.find_compiler()
res = cbuild.build_shared(src, pathlib.Path(tempfile.mkdtemp()), compiler=cc,
                          flags=["-std=c99", "-O2", "-Wall", "-Wextra", "-pedantic", "-fPIC"])
print(res.log or f"compiled with {cc.name}")
lib = ctypes.CDLL(str(res.path))
D4 = ctypes.c_double * 4
q, p, r = D4(0, 0, 0.7071067811865476, 0.7071067811865476), D4(0.7071067811865476, 0, 0, 0.7071067811865476), D4()
status = lib.gnc_quat_mult(q, p, r)
print("status", status, "q (x) p =", list(r))
```

Before you implement it: what should $q\otimes p$ be for these two 90 deg
rotations? Use your Module 1 notes.

---

## Do it

Implement every function in `workspace/m10_c/gnc.c` against the contract in
`workspace/m10_c/gnc.h`. Build it yourself first (`gcc -std=c99 -Wall
-Wextra -pedantic -c gnc.c`; on Windows `python -m ziglang cc` instead of
`gcc`) and write a few test vectors with your
Lesson 2 Python functions.

```python
from gnclab import check
check("m10.L3")
```

---

## Derive it (paper first)

**D5.** Give the first-order Taylor polynomial of $1/\sqrt{s}$ about
$s = 1$. (It gives a way to renormalise $q$ without a square root.)

**D6.** Ignore the clamps. Give the transfer function $I(z)/E(z)$ of the
integral path in `gnc_rate_pid_step`. (Background: Chen et al. 2026, §II-A.)

```python
from gnclab import derive
derive("m10.D5", "...")   # symbol: s
derive("m10.D6", "...")   # symbols: ki, dt, z
```

---

## Drill it

`gnclab drill m10.L3` in a terminal.

---

## Check yourself (answer aloud, no notes)

Type your answers, then compare with the key points: `gnclab selfcheck m10.L3`.

1. Why is a `static` variable inside a filter function a problem for a
   redundant flight computer?
2. Your C and Python outputs differ by 3e-8. Bug or round-off? How do you
   decide?
3. The rate command jumps from 0 to 5 rad/s. Why does derivative-on-
   measurement help?

After the lesson (optional): what was hardest, and what will you do about it?
Write it down with `gnclab reflect m10.L3`. It comes back at your next review.

## Go deeper (optional)

* R. Bagnara, A. Bagnara, P. M. Hill, "A rationale-based classification
  of MISRA C guidelines", arXiv:2112.12823.
* G. J. Holzmann, "The Power of Ten — Rules for Developing Safety
  Critical Code", NASA/JPL Laboratory for Reliable Software,
  https://spinroot.com/gerard/pdf/P10.pdf.
* S. Chen et al., "A novel αβ-approximation method based on numerical
  integration for discretizing continuous systems", arXiv:2601.09549.
* Åström & Murray, "Feedback Systems", 2nd ed., §§11.4–11.5 (windup,
  implementation of PID controllers).
* M. Caparroz, K. Soltesz, T. Hägglund, J. L. Guzmán, "Anti-windup in PID
  control: review, analysis, and new tuning directions", arXiv:2606.01959.
* R. Bagnara et al., "Correct approximation of IEEE 754 floating-point
  arithmetic for program verification", arXiv:1903.06119.
