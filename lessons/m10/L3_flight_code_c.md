# M10 · L3 — Flight code in C

**Read:** ~10 min · **Work:** 3–4 h · **Grader:** `gnclab check m10.L3`

**After this lesson you can:**

1. Write C99 flight functions with fixed-size data, status codes and no allocation.
2. Implement a rate PID with conditional-integration anti-windup and output limits.
3. Test C code back-to-back against a Python model, including edge inputs.

---

## Read

### From design model to flight code

Your Python functions from Lesson 2 are the **design model**: easy to plot,
easy to change. A flight controller runs C (or C++, Ada). The question
every GNC team must answer: does the flight code do **exactly** what the
design model does? Lesson 3 moves three pieces to C:

* quaternion product and normalisation,
* one step of the complementary filter,
* one step of the rate PID.

The files:

* `workspace/m10_c/gnc.h` — the **contract**: types, function signatures,
  return codes, and the exact algorithms. Read it first. Do not edit it.
* `workspace/m10_c/gnc.c` — **your** implementation. The stub compiles,
  but every function returns `GNC_ERR_NOT_IMPLEMENTED` (−99).

### Rules for flight code

These rules come from flight-software coding standards (for example the
JPL "Power of Ten" rules and MISRA C). Each one has a reason:

| Rule | Reason |
| --- | --- |
| No `malloc`/`free` after start-up | Memory use and timing must be known before flight. No fragmentation, no allocation failure in the air. |
| Fixed-size arrays, no recursion | Stack depth and loop bounds are provable. |
| No mutable global or `static` data in algorithms | The function result depends only on its inputs. You can test it and run two copies (redundancy). |
| No I/O, no libc beyond `<math.h>` | The function runs on any target, also without an operating system. |
| Every function returns a status | The caller must know when an output is a fallback, not a result. |
| Never output NaN or Inf | One NaN in a control loop spreads to every state in one step. |

The PID keeps memory between steps (integrator, last measurement). That
memory lives in a **state struct that the caller owns**
(`gnc_pid_state_t`). The function changes only what you pass to it.

### Defensive inputs

Sensors fail. A bus error can deliver NaN, a timer glitch can give
$\Delta t = 0$. The contract says what to do in each case. Read it
carefully:

* `isfinite()` from `<math.h>` (C99) catches NaN and ±Inf.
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
changed sign. Derivation **D6** gives the transfer function of the
integral path. Note: the extra factor $z$ means "no delay".

### Floating point

The contract uses `double`. Many flight controllers only have a
single-precision FPU, so real code often uses `float`. Know the cost:
`float` has a 24-bit significand, about 7 decimal digits. Classic trap:
a flight-time counter in `float` seconds. After a day its spacing is
about 8 ms, so adding 1 ms does nothing (drill). Use integer ticks for
time.

Two runs of the same C code with the same inputs must give
**bit-identical** results. Your Python model and your C code will
**not** agree to the last bit: the order of operations differs. So
back-to-back tests need a tolerance. Choose it with care: too loose, and
it hides real bugs (a float32 implementation); too tight, and it fails
on round-off. The grader uses $10^{-9}$ in float64.

The compiler can also change results: `-ffp-contract=fast` (fused
multiply-add) or `-ffast-math` break bit-exact reproducibility and
`isfinite()`. The grader compiles with

```
gcc -std=c99 -O2 -Wall -Wextra -pedantic -ffp-contract=off -fno-stack-protector
```

and treats every warning as a failure.

### Back-to-back testing

The grader builds your `gnc.c` into a shared library in a temporary
folder, calls it from Python through `ctypes`, and feeds the same input
sequences into the C code and a Python reference: 2000 filter steps
through the gate, 2000 PID steps in and out of saturation, and a list of
edge inputs. It also checks the object file: only allowed headers, no
undefined symbols outside `libm`, no writable global data.

This is the same method used to qualify auto-generated or hand-written
flight code against a Simulink or Python model. The test vectors become
part of the code's verification record (Lesson 4).

---

## See it

Call **your** C code from Python. The cell compiles `gnc.c` into a temporary
folder and calls `gnc_quat_mult`. While the stub is in place, it prints
status −99:

```python
import ctypes, subprocess, tempfile, pathlib
from gnclab.paths import repo_root

src = repo_root() / "workspace" / "m10_c"
tmp = pathlib.Path(tempfile.mkdtemp())
out = subprocess.run(["gcc", "-std=c99", "-O2", "-Wall", "-Wextra", "-pedantic", "-fPIC",
                      "-shared", f"-I{src}", str(src / "gnc.c"), "-o", str(tmp / "libgnc.so"), "-lm"],
                     capture_output=True, text=True)
print(out.stderr or "compiled")
lib = ctypes.CDLL(str(tmp / "libgnc.so"))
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
-Wextra -pedantic -c gnc.c`) and write a few test vectors with your
Lesson 2 Python functions.

```python
from gnclab import check
check("m10.L3")
```

---

## Derive it (paper first)

**D5.** Give the first-order Taylor polynomial of $1/\sqrt{s}$ about
$s = 1$. (Flight code uses it to renormalise $q$ without a square root.)

**D6.** Ignore the clamps. Give the transfer function $I(z)/E(z)$ of the
integral path in `gnc_rate_pid_step`.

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

1. Why is a `static` variable inside a filter function a problem for a
   redundant flight computer?
2. Your C and Python outputs differ by 3e-8. Bug or round-off? How do you
   decide?
3. The rate command jumps from 0 to 5 rad/s. Why does derivative-on-
   measurement help?

## Go deeper (optional)

* G. J. Holzmann, "The Power of Ten — Rules for Developing Safety-Critical
  Code", IEEE Computer, 2006.
* Åström & Murray, "Feedback Systems", the chapter on PID control
  (windup and its cures).
* D. Goldberg, "What Every Computer Scientist Should Know About
  Floating-Point Arithmetic", ACM Computing Surveys, 1991.
