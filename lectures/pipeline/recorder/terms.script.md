# m00.L0 Words and formulas for the narrator voice

## terms | Words and formulas

[terms.1 | normal | -]
Let me read the matrix product slowly. r in B equals A B N, times r in N. Row one is cosine a, sine a, zero. Row two is minus sine a, cosine a, zero. And row three is zero, zero, one.

[terms.2 | normal | -]
You can write an attitude as a direction cosine matrix, as three Euler angles, or as a quaternion. A quaternion has four components, and its norm is always one. If you multiply two quaternions, you combine two rotations. And the axis of a rotation is an eigenvector of the attitude matrix, with the eigenvalue one.

[terms.3 | normal | -]
How fast the spacecraft turns is its angular velocity, which we call omega. The inertia matrix describes how the mass is distributed around the principal axes. Multiply the two, and you get the angular momentum. To change it you need a torque, for example from thrusters or from magnetorquers.

[terms.4 | normal | -]
Now to orbits. The semi-major axis and the eccentricity give the size and the shape. The inclination, the right ascension of the ascending node and the argument of perigee tell you how the orbit lies in space. And the true anomaly tells you where the satellite is. The closest point is the periapsis, and the farthest one is the apoapsis.

[terms.5 | normal | -]
A Kalman filter carries two things, an estimate and its covariance. The covariance is a matrix, and it says how uncertain the estimate is. When a measurement arrives, the filter compares it with its prediction, and the difference is called the innovation. If the model is nonlinear, we linearise it, and the derivatives go into a matrix called the Jacobian.

[terms.6 | normal | -]
A gyroscope measures the angular rate, but it drifts, because its bias changes slowly. The controller takes the error, and turns it into a torque for the reaction wheels. We check its stability with a Lyapunov function, or with the gain margin and the phase margin in a Bode plot.

[terms.7 | normal | -]
Here are some numbers. Zero point eight seven. Minus one half. One hundred and twenty degrees. Ten to the minus eight radians. Seven thousandths of an arcsecond. Seven point eight kilometres per second.

[terms.8 | normal | -]
And here are some names. The two books behind this course are by Markley and Crassidis, and by Vallado. You will also meet Rodrigues, Shepperd, Wahba, Kepler, Lambert, Hohmann, Cholesky, and of course Runge and Kutta.

[terms.9 | question | -]
So what do you do when your result and the reference don't agree? Stop here for a moment, and think about it.

[terms.10 | key | -]
Check the frames first, then the signs, and then the units. And test your code with a case that you can check by hand.
