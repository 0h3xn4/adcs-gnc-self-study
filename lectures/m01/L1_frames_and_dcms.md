---
id: m01.L1
title: Frames and direction cosine matrices
---

## Title
Lecture for Module 1 · Lesson 1 — about 10 minutes

```say
Welcome to the first lecture of the course. Today we build the foundation that everything else stands on: reference frames, and the matrix that connects two of them, the direction cosine matrix. By the end of this lecture you will know what an attitude matrix does to the components of a vector, how to write the three elementary rotations from memory, how to chain rotations in the right order, and how to get the rotation axis and angle back out of a matrix, without falling into the two classic numerical traps.
```

## One vector, many descriptions
- A physical vector exists **once**: the Sun direction, a velocity, a force.
- Every frame gives it **different components**.
- GNC uses many frames: inertial $N$, body $B$, sensor frames, orbit frames.

```say
Start with a simple observation. A physical vector, say the direction from your spacecraft to the Sun, exists only once. It does not care how you look at it. But the moment you want to put numbers on it, you have to pick a set of axes, and every set of axes gives you a different triple of numbers. A guidance, navigation and control system juggles many of these frames at the same time. There is an inertial frame, which we call N. There is the body frame, B, fixed to the vehicle. Every sensor has its own frame, and the orbit gives us more frames still. Most practical bugs in attitude software are not deep mathematical mistakes. They are mix-ups between these descriptions.
```

## The attitude matrix
$$\mathbf r_B = A_{BN}\,\mathbf r_N$$

- Read the subscripts **right to left**: from $N$ to $B$.
- The vector does not move. Only its description changes.
- This is the **passive** convention (Markley & Crassidis).

```say
The tool that converts between two descriptions is a three by three matrix. We call it the attitude matrix, or direction cosine matrix, and write it A, with subscripts B N. Multiply it with the components of a vector in the N frame, and you get the components of the same vector in the B frame. Read the subscripts from right to left: the matrix takes you from N to B. Notice what is not happening here. Nothing rotates the vector. The arrow stays exactly where it is in space. We only change the set of axes we use to describe it. This is called the passive convention, and it is the convention of Markley and Crassidis, which this course follows throughout.
```

## Where the name comes from
$$A_{ij} = \mathbf b_i \cdot \mathbf n_j = \cos\theta_{ij}$$

- Each element is the cosine of the angle between two axes.
- **Row $i$** of $A_{BN}$: body axis $\mathbf b_i$ written in $N$ components.
- **Column $j$**: reference axis $\mathbf n_j$ written in $B$ components.

```say
Why direction cosine matrix? Look at a single element. The element in row i and column j is the dot product of body axis i with reference axis j. Both are unit vectors, so this dot product is simply the cosine of the angle between them. Nine elements, nine cosines. This gives you a very practical way to read the matrix. Row i is the body axis b i, written in the components of the N frame. Column j is the reference axis n j, written in the components of the B frame. If someone hands you an attitude matrix and asks where the body x axis points, you read the first row. Keep that picture in mind. It will save you many times.
```

## Properties you can check
$$A^T A = I, \qquad \det A = +1$$

- 9 numbers, 6 constraints, **3 degrees of freedom**.
- Inverse = transpose: $A_{NB} = A_{BN}^T$.
- $\det A = -1$ would be a reflection: never an attitude.

```say
Because both frames are orthonormal and right handed, the matrix has two properties you can always test. First, A transpose times A is the identity: the matrix is orthogonal. Second, its determinant is plus one. A determinant of minus one would mean a reflection, a mirror image, which no physical rotation can produce. Count the constraints. The orthogonality condition gives six independent equations for nine numbers, which leaves three degrees of freedom. That matches our intuition: an attitude has three degrees of freedom. And because the matrix is orthogonal, its inverse is just its transpose. Going back from B to N costs nothing but a transpose.
```

## Active versus passive
- **Active:** rotate the vector inside one frame.
- **Passive:** keep the vector, change the frame.
- Same angle → the two matrices are **transposes** of each other.
- scipy, graphics, many robotics libraries: active. This course: passive.

```say
Here is the most common trap in the whole field. There are two ways to think about a rotation matrix. In the active view, the matrix rotates the vector itself, inside one fixed frame. In the passive view, which we use, the vector stays and the frame changes. For the same angle about the same axis, the two matrices are transposes of each other. Both views are correct, but they are not interchangeable. Python's scipy library, most graphics code and many robotics libraries are active. Our textbook and much spacecraft code are passive. If you mix them, the result usually looks perfectly plausible, it is just rotated the wrong way. The defence is simple: write your convention down, and test it with a ninety degree case you can draw by hand.
```

## Deriving an elementary rotation
```figure
fig, ax = plt.subplots(figsize=(5.6, 5.2))
a = np.radians(30)
for vec, lab, col in [((1, 0), r"$\mathbf{n}_1$", "0.45"), ((0, 1), r"$\mathbf{n}_2$", "0.45"),
                      ((np.cos(a), np.sin(a)), r"$\mathbf{b}_1$", "tab:blue"),
                      ((-np.sin(a), np.cos(a)), r"$\mathbf{b}_2$", "tab:red")]:
    ax.annotate("", xy=vec, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", lw=3, color=col))
    ax.text(1.12 * vec[0], 1.12 * vec[1], lab, fontsize=22, color=col, ha="center", va="center")
t = np.linspace(0, a, 30)
ax.plot(0.42 * np.cos(t), 0.42 * np.sin(t), color="k", lw=1.5)
ax.text(0.5, 0.12, r"$a$", fontsize=22)
ax.set_xlim(-0.75, 1.3); ax.set_ylim(-0.2, 1.3); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Rotate N by a about axis 3 (out of the page)", fontsize=15)
```

$\mathbf b_1 = \cos a\,\mathbf n_1 + \sin a\,\mathbf n_2$

$\mathbf b_2 = -\sin a\,\mathbf n_1 + \cos a\,\mathbf n_2$

```say
Now let's build our first matrix from scratch. Take the N frame and rotate it by an angle a about its third axis, which points out of the page. The new axis b one makes the angle a with n one, so in N components it is cosine a along n one plus sine a along n two. The new axis b two is perpendicular to it: minus sine a along n one, plus cosine a along n two. The third axis does not change at all. And now remember the rule from two slides ago. The rows of the attitude matrix are the body axes, written in N components. So we already have the matrix. We only need to stack these three rows.
```

## The three elementary rotations
$$R_3(a)=\begin{bmatrix}\cos a&\sin a&0\\-\sin a&\cos a&0\\0&0&1\end{bmatrix}$$

- $R_1$, $R_2$: same projection, about axes 1 and 2.
- Rule: $+\sin$ sits at the **cyclic** position (1,2), (2,3) or (3,1).
- So in $R_2$ the $+\sin$ is **below** the diagonal.

```say
Stacking the rows gives R three of a. Cosine a on the first two diagonal places, a one in the corner for the axis we rotate about, plus sine a in row one, column two, and minus sine a in row two, column one. The rotations about axes one and two follow from exactly the same projection argument. There is one memory rule that removes all sign doubts. The plus sine always sits at a cyclic position: row one column two, row two column three, or row three column one. The minus sine is at the mirror position. That rule has a surprise in it. For R two, the cyclic position three, one is below the diagonal, so R two has its plus sine below the diagonal, unlike the other two. People who memorise a pattern instead of the rule get R two wrong.
```

## Chaining rotations
$$A_{CN} = A_{CB}\,A_{BN}$$

- Inner subscripts cancel: $C\,\cancel{B}\,\cancel{B}\,N$.
- The **newest** rotation stands on the **left**.
- Matrix multiplication does **not** commute: order matters.

```say
Real problems chain several rotations. The camera is mounted on the body, the body is rotated relative to the orbit frame, and the orbit frame moves relative to inertial space. The rule for chaining is pleasantly mechanical. The attitude of C relative to N is the attitude of C relative to B, times the attitude of B relative to N. Write the subscripts next to each other and the inner ones cancel, like units. A consequence: the newest rotation always stands on the left. And because matrix products do not commute, the order is not a detail. Rotating ninety degrees about x and then about z ends somewhere completely different from doing it the other way round. Try it with a book on your desk.
```

## Euler's rotation theorem
Any attitude change is **one** rotation by $\varphi$ about **one** fixed axis $\mathbf e$.

$$A\mathbf e = \mathbf e$$

- $\mathbf e$ has the same components in both frames.
- It is the eigenvector of $A$ for eigenvalue $1$.

```say
In seventeen seventy-five, Leonhard Euler proved something surprising. However complicated the sequence of rotations that took you from N to B, the end result can always be reached by a single rotation, by some angle phi, about one fixed axis e. That axis is called the principal axis, or Euler axis. Here is the key property. Because the rotation happens about e, the axis itself is not moved, so it has the same components in both frames. In matrix language: A times e equals e. The principal axis is the eigenvector of the attitude matrix that belongs to the eigenvalue one. Every proper rotation matrix has such an eigenvector, and that is Euler's theorem in one line.
```

## Axis and angle → matrix
$$A(\mathbf e,\varphi)=\cos\varphi\,I-\sin\varphi\,[\mathbf e\times]+(1-\cos\varphi)\,\mathbf e\mathbf e^T$$

- $[\mathbf e\times]$: cross-product matrix, $[\mathbf e\times]\mathbf w = \mathbf e\times\mathbf w$.
- Minus sign on $\sin\varphi$: the passive convention.
- Check: $A\mathbf e = \cos\varphi\,\mathbf e + (1-\cos\varphi)\,\mathbf e = \mathbf e$.

```say
Given the axis and the angle, the matrix is this formula, often called the Euler Rodrigues formula. Three terms. Cosine phi times the identity. Minus sine phi times the cross product matrix of e, which is the matrix that performs the cross product with e when you multiply it with a vector. And one minus cosine phi times e times e transpose. The minus sign in front of the sine term is the signature of the passive convention: an active formula would have a plus there. You can check the formula in your head. Multiply it with e. The cross product of e with itself is zero, so the middle term vanishes, and the other two add up to exactly e. The axis stays where it is, as it must.
```

## Matrix → angle: the trace
$$\operatorname{tr}A = 1 + 2\cos\varphi$$

- The trace depends **only** on the angle, not on the axis.
- Derivation D1: take the trace of each term.

```say
Now the inverse problem. Somebody gives you a matrix, you want the angle. Take the trace, the sum of the diagonal elements. The cross product matrix has a zero diagonal, so it contributes nothing. The identity contributes three times cosine phi. And e e transpose has trace one, because e is a unit vector. Add it up and you get one plus two cosine phi. The trace depends only on the angle, not on the axis. That is a nice fact, and it is the first derivation in this lesson. Do it on paper before you check it with the tool.
```

## Trap 1: tiny angles
```figure
phi = np.logspace(-9, -1, 200)
c = np.cos(phi)
eps = np.finfo(float).eps
naive = np.arccos(np.clip(np.round(c / eps) * eps, -1, 1))
fig, ax = plt.subplots(figsize=(6.2, 4.6))
ax.loglog(phi, np.abs(naive - phi) / phi + 1e-17, lw=2.5, label="arccos of the trace")
ax.loglog(phi, np.full_like(phi, 1e-16), lw=2.5, label="atan2 form")
ax.set_xlabel("true angle (rad)"); ax.set_ylabel("relative error")
ax.legend(); ax.grid(True, which="major", alpha=0.3)
```

- Near $0$, $\cos$ is flat: arccos loses **half** the digits.
- Use $\varphi = \operatorname{atan2}(\sin\varphi, \cos\varphi)$ instead.

```say
Two numerical traps hide in this inverse problem, and the grader tests both. The first is tiny angles. Near zero, the cosine curve is almost flat. A round off error in the trace, at the level of machine precision, turns into an angle error of the order of the square root of machine precision, about ten to the minus eight radians. The plot shows the consequence. The relative error grows as the angle shrinks: at one microradian it is already a few parts in a hundred thousand, and below about ten nanoradians the cosine rounds to exactly one, so arc cosine returns exactly zero. For a star tracker with arc second accuracy that is not academic. The fix is to compute both the sine and the cosine of the angle, from the antisymmetric and the symmetric part of the matrix, and use the two argument arc tangent.
```

## Trap 2: angles near 180°
$$A - A^T = -2\sin\varphi\,[\mathbf e\times]$$
$$\tfrac12(A + A^T) - \cos\varphi\,I = (1-\cos\varphi)\,\mathbf e\mathbf e^T$$

- Near $180°$: $\sin\varphi \to 0$, the first form fails.
- The second form is **largest** exactly there.

```say
The second trap sits at the other end, at one hundred and eighty degrees. The usual way to get the axis is the antisymmetric part of the matrix, A minus A transpose, which equals minus two sine phi times the cross product matrix of e. Divide by two sine phi, read off e. But near one hundred and eighty degrees the sine goes to zero, and you divide round off error by almost zero. The way out is the symmetric part. Half of A plus A transpose, minus cosine phi times the identity, equals one minus cosine phi times e e transpose. Near one hundred and eighty degrees this term is as large as it can be, so the axis is well determined there. A robust function uses whichever part is better conditioned. In Lesson 3 you will see an even cleaner route through quaternions.
```

## Summary
- $\mathbf r_B = A_{BN}\mathbf r_N$; rows of $A_{BN}$ are body axes in $N$.
- $A^TA = I$, $\det A = +1$; inverse = transpose.
- $R_1, R_2, R_3$: $+\sin$ at the cyclic position.
- Chain: $A_{CN} = A_{CB}A_{BN}$.
- $\operatorname{tr}A = 1+2\cos\varphi$; beware $0°$ and $180°$.

**Next:** open the L1 notebook, implement the Lesson 1 functions, run `gnclab check m01.L1`.

```say
Let's summarise. The attitude matrix converts components from N to B, and its rows are the body axes written in N. It is orthogonal with determinant plus one, so its inverse is its transpose. The elementary rotations follow from one projection argument, with the plus sine at the cyclic position. Rotations chain like units, with the newest rotation on the left. And the angle comes from the trace, as long as you respect the two traps at zero and one hundred and eighty degrees. Now it is your turn. Open the Lesson 1 notebook, implement the functions, and let the grader tell you what holds. For further reading, chapter two of Markley and Crassidis covers this material in depth. See you in the next lecture, on Euler angles and gimbal lock.
```
