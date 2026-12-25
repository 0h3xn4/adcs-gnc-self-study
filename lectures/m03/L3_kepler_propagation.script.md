# m03.L3 Kepler's equation and propagation

## open | Where will it be in three hours?

[open.1 | normal | Vallado §9.9.2, p. 714; Table 9-4, p. 726]
Do you remember the satellite Molniya from lecture one? Its orbit is long and thin. At the lowest point, it's eighteen hundred kilometres above the ground. At the highest point, over Russia, it's almost forty thousand. And one round takes twelve hours.

[open.2 | question | -]
Now you work at a ground station, and you have to point an antenna at this satellite. It went through its lowest point exactly three hours ago. In which direction do you turn the antenna?

[open.3 | normal | -]
Three hours out of twelve, that's a quarter of the time. So perhaps it has flown a quarter of the way around, ninety degrees. That sounds reasonable. But you would point the antenna into empty space.

[open.4 | normal | -]
The satellite isn't at ninety degrees. It's at one hundred and fifty four degrees. It has almost reached the far side of its orbit, although it still needs three more hours to get to the top.

[open.5 | normal | Vallado §2.1, pp. 41–42]
More than four hundred years ago, Johannes Kepler had the same problem with the planet Mars. He had found out that the orbit is an ellipse. But he also wanted to know where Mars is on this ellipse on a certain day. And that turned out to be a question of its own.

[open.6 | normal | -]
In this lecture, we answer it. You give me a time, and I tell you the place. And at the end, you can take any position and velocity, and compute where the satellite will be in one hour, in one week, or where it was yesterday. This is called propagation. It's a tool that almost every space program in the world has inside.

[open.7 | normal | -]
You need three things from before. The law of equal areas from lecture one. The true anomaly, nu, which is the angle from the lowest point to the satellite. And the period, which depends only on the semi major axis.

[open.8 | key | -]
By the end, you will be able to do three things. Explain the three angles that are called anomalies, and why we need three. Solve Kepler's equation, and say when the usual method fails. And carry position and velocity forward in time.

## uneven | 1 · Why the obvious way fails

[uneven.1 | normal | Vallado §2.2, p. 43, Eq. (2-2)]
Let's look at our orbit from above, and put a mark every hour. Close to the Earth, the marks are far apart. Far away from the Earth, they're close together. That's the law of equal areas. Close to the Earth, the line to the satellite is short, so it has to turn fast.

[uneven.2 | normal | -]
Look at the numbers. In the first hour, the satellite turns by one hundred and fourteen degrees. In the second hour, by twenty six degrees. In the third hour, only by fourteen. So the true anomaly doesn't grow evenly with time. Not even roughly.

[uneven.3 | normal | -]
And that explains why Russia liked this orbit so much. The upper half of the ellipse is only half of the way. But the satellite spends more than eight and a half of its twelve hours there. It hangs above the country, and it hardly moves.

[uneven.4 | question | -]
Could we just write a formula with the time on one side, and the true anomaly on the other side?

[uneven.5 | normal | Vallado §1.3.3, p. 24, Eq. (1-18)]
You can try. We know how fast nu changes. The angular momentum h, divided by the square of the distance. But the distance depends on nu, and nu depends on the time that we're looking for. To get from the speed to the angle, you'd have to add up over all the time in between.

[uneven.6 | normal | Vallado §2.2, p. 43]
Kepler couldn't do that either. Calculus didn't exist yet. But he had his law of equal areas. And he had a brilliant idea. Don't ask how the angle changes with time. Ask how the area changes with time. Because the area grows evenly.

[uneven.7 | key | Vallado §2.2, p. 43, Eq. (2-2)]
So the true anomaly runs fast near the Earth, and slowly far away. But the area that the line sweeps grows evenly. And that's our door to the time.

## clock | 2 · An even clock

[clock.1 | normal | Vallado §2.2, pp. 45–46, Eqs. (2-5) and (2-6)]
Let's first build a clock. Imagine a hand that turns around once per orbit, always with the same speed. At the lowest point, it stands at zero. When the satellite is back at the lowest point, the hand has gone around once, and it's back at zero as well.

[clock.2 | normal | Vallado §2.2, pp. 45–46, Eqs. (2-4) and (2-6)]
The angle of this hand has a name. It's called the mean anomaly, capital M. The word mean stands for average here. And it's really only a clock. If one quarter of the period is over, M is ninety degrees. If half of the period is over, M is one hundred and eighty degrees.

[clock.3 | normal | Vallado §2.2, p. 45, Eq. (2-5)]
The speed of the hand is called the mean motion, small n. One full turn, divided by the period. And with the formula for the period, that's the square root of mu, divided by a to the power of three. So it only depends on the size of the orbit.

[clock.4 | normal | Vallado §2.2, p. 46, Eq. (2-6)]
Then M is simply n times the time since the lowest point. For our satellite, the hand turns by thirty degrees per hour. After three hours, it stands at ninety.

[clock.5 | question | -]
Look at the picture. The hand of the clock points to ninety degrees. Is there anything at this place in space?

[clock.6 | normal | Vallado §2.2, p. 46]
No, there's nothing. The satellite is somewhere else. M is not a direction to anything. It's time, written as an angle. That's what makes it so confusing for many people, and that's also what makes it so useful.

[clock.7 | normal | Vallado §2.2, p. 46]
There are exactly two places where the clock and the satellite agree. At the lowest point, both are zero. And at the highest point, both are one hundred and eighty degrees, because half of the period is over, and half of the area as well. Everywhere else, they're different. On the way up, the satellite is ahead of the clock. On the way down, it's behind.

[clock.8 | key | Vallado §2.2, pp. 45–46, Eqs. (2-5) and (2-6)]
So the mean anomaly is time in the form of an angle. It grows evenly, with the mean motion n. Time gives you M at once. What we still need is the way from M to the real place.

## circle | 3 · The trick with the circle

[circle.1 | normal | Vallado §2.2, p. 44, Fig. 2-2]
Now comes the trick. An ellipse is hard, but a circle is easy. So we draw a circle around the ellipse. It has the same centre, and it touches the ellipse at the lowest and at the highest point. Its radius is the semi major axis, a.

[circle.2 | normal | Vallado §2.2, p. 44, Fig. 2-2; §1.2.1, Eq. (1-5)]
How do the two belong together? If you press the circle flat, you get the ellipse. Every point of the circle moves straight down towards the long axis, always by the same factor. That's the short half axis b, divided by a.

[circle.3 | normal | Vallado §2.2, p. 44, Fig. 2-2]
So every point on the ellipse has a partner on the circle. Take the satellite, and go straight up, at a right angle to the long axis, until you hit the circle. That's the partner.

[circle.4 | normal | Vallado §2.2, p. 44, Fig. 2-2]
And now look at the partner from the centre of the circle. Not from the Earth, but from the centre. The angle from the lowest point to the partner is called the eccentric anomaly, capital E.

[circle.5 | question | -]
So now we have three angles. Why on earth do we need a third one?

[circle.6 | normal | Vallado §2.2, pp. 47–48, Eqs. (2-8) and (2-11)]
Because with E, everything becomes simple. Measured from the centre, the partner is at a times cosine E, and at a times sine E. Now shift by the distance to the Earth, which is a times e. And press the height flat, with the factor b over a. And you have the position of the satellite.

[circle.7 | normal | Vallado §2.2, p. 48, Eq. (2-11)]
And the distance from the Earth is a times one minus e cosine E. Let's test it. At the lowest point, E is zero, and the cosine is one. That gives a times one minus e. That's right. At the highest point, it gives a times one plus e. That's right as well.

[circle.8 | normal | Vallado §2.2, pp. 47–48]
If you know E, you also know nu. There's a very elegant formula with half angles for that, and you'll find it yourself in derivation D five. One rule helps you to check it. All three angles are always in the same half of the orbit. On the way up, all three are below one hundred and eighty degrees. On the way down, all three are above.

[circle.9 | key | Vallado §2.2, p. 44, Fig. 2-2; pp. 47–48]
So the eccentric anomaly is an angle at the centre, and it belongs to the partner on the circle. If you know E, you know the place. Now we only need the connection between E and the time.

## area | 4 · Kepler's equation

[area.1 | normal | Vallado §2.2, p. 43, Eq. (2-2)]
And now we put the two halves together. The time is an area. And on a circle, we can compute areas. We want the area that the line from the Earth to the satellite has swept since the lowest point.

[area.2 | normal | Vallado §2.2, pp. 44–45]
We do it on the circle first, and we press it flat at the end. Pressing makes every area smaller by the same factor. So it doesn't matter for the share of the whole.

[area.3 | normal | Vallado §2.2, pp. 44–45]
Look at the slice of cake with its tip in the centre. The angle is E. For a circle with radius a, its area is one half, times a squared, times E. That's the formula for a piece of a circle.

[area.4 | normal | Vallado §2.2, pp. 44–45, Eq. (2-3)]
But we don't look from the centre. We look from the Earth. So this triangle is too much. Its base is the distance from the centre to the Earth, a times e. Its height is a times sine E. So its area is one half, times a squared, times e sine E.

[area.5 | normal | Vallado §2.2, p. 45]
We take the triangle away from the slice. What's left is one half, times a squared, times the bracket E minus e sine E. That's the area seen from the Earth.

[area.6 | normal | Vallado §2.2, p. 45, Eqs. (2-2) and (2-4)]
And now we use the law of equal areas. The full circle belongs to a full turn of the clock. So the area belongs to M, in the same way. The one half and the a squared cancel. And M is E minus e sine E. That's Kepler's equation.

[area.7 | normal | -]
Take a moment and look at it. On the left side, there's the time. On the right side, there's the place. And in between, there's only one small correction, e sine E. It's exactly the triangle.

[area.8 | question | -]
What happens to this equation if the orbit is a circle?

[area.9 | normal | Vallado §2.3.1, p. 81]
Then e is zero, and the triangle disappears. The Earth is in the centre. E is equal to M, and also equal to nu. A satellite on a circle is its own clock.

[area.10 | normal | -]
Let's test it with our satellite. When E is ninety degrees, where is the clock? The sine is one. So we have to subtract e, that's zero point six nine. But careful, that's in radians. In degrees, it's about forty. Ninety minus forty is fifty. So the clock stands at fifty degrees, and that's one hour and forty minutes after the lowest point.

[area.11 | normal | Vallado §2.2.5, p. 66]
This is the most common mistake with Kepler's equation, by the way. E and M must be in radians. If you put in degrees, you'd subtract zero point six nine degrees instead of forty. The result looks perfectly normal, and it's completely wrong.

[area.12 | key | Vallado §2.2, pp. 45–46, Eqs. (2-4) and (2-6)]
So Kepler's equation says that M is E minus e sine E. It connects the time with the place. The first part is a slice of a circle, and the second part is a triangle.

## newton | 5 · The wrong way around

[newton.1 | normal | Vallado §2.2.5, p. 63]
There's only one problem. We have the equation the wrong way around. If you know E, then you find M at once. You put E in, and you're done. But at the ground station, we know the time, so we know M. And we want E.

[newton.2 | normal | Vallado §2.2.5, p. 63; §2.3, p. 79]
Try to solve it for E. E is there once by itself, and once inside the sine. You can't get it out with algebra. It doesn't matter how good you are. Mathematicians have worked on this for centuries, and there are hundreds of published methods. But a simple formula doesn't exist.

[newton.3 | normal | -]
So we do what an engineer does. We guess. And then we use the mistake to make a better guess.

[newton.4 | normal | -]
For this, we write the equation in a slightly different way. We put everything on one side. Capital F of E is E minus e sine E minus M. If our E is right, F is zero. If it's wrong, F tells us how wrong it is.

[newton.5 | normal | Vallado §2.2.5, pp. 64–65, Eq. (2-51)]
Now look at the curve of F. We're looking for the place where it crosses the zero line. We stand at our guess, and we know two things. The height of the curve, and its slope. So we pretend that the curve is a straight line, and we follow it down to zero. There, we have a new guess. This is Newton's method.

[newton.6 | normal | Vallado §2.2.5, p. 65]
The slope of our curve is one minus e cosine E. You can write the whole step in one line, and that's derivation D six. I'll show you what it does with the numbers.

[newton.7 | normal | -]
Three hours, so M is ninety degrees. As a first guess, we simply take E equal to M, ninety degrees. After one step, we have one hundred and twenty nine point seven. After the second step, one hundred and twenty three point three. After the third step, one hundred and twenty three point one nine. And then nothing changes anymore.

[newton.8 | normal | Vallado §2.2.5, p. 63]
That's the charm of this method. When you're close, the number of correct digits roughly doubles with every step. For most orbits, three or four steps are enough for eight digits.

[newton.9 | normal | -]
And now we go the last piece of the way. From E, we get the position. And the direction is one hundred and fifty four degrees. That's the direction, seen from the centre of the Earth. The satellite is there, about thirty thousand kilometres above the ground.

[newton.10 | key | Vallado §2.2.5, pp. 63–65]
So from the place to the time, you just compute. From the time to the place, you guess, and you follow the slope, until nothing changes anymore.

## fail | 6 · When Newton jumps too far

[fail.1 | normal | Vallado §2.2.5, p. 74, Fig. 2-10]
That sounds as if it always works. But it doesn't. There's an area where it becomes dangerous. Very long orbits, with an eccentricity close to one, and a satellite that has just passed its lowest point.

[fail.2 | normal | -]
Let's take an eccentricity of zero point nine nine. And M is very small, only about three degrees. We start again with E equal to M. Now look at the curve. Close to the lowest point, it's almost flat. The slope is one minus e. That's zero point zero one.

[fail.3 | question | Vallado §2.2.5, p. 65]
Newton follows a straight line down to zero. What happens if this line is almost flat?

[fail.4 | normal | Vallado §2.2.5, p. 65]
Then it hits the zero line very far away. The right answer is thirty seven degrees. But the first step lands at two hundred and fifty five degrees. The satellite would be on the other side of the orbit. The method only works if the curve looks almost like a straight line, and here it doesn't.

[fail.5 | normal | -]
In this case, we're lucky. The next steps jump back and forth, from two hundred and fifty five to ten, and then to one hundred and sixteen. And after about nine steps, it arrives. But with other numbers, it can take much longer, or it runs away. And you can't build a mission on luck.

[fail.6 | normal | Vallado §2.2.5, p. 65]
The cure is a better first guess. One that's safe for every M and every e. Which one? That's your task in this lesson. There's a picture of the curve that you can play with. Look at the way it bends. And look from which side you can walk to the solution without ever jumping over it.

[fail.7 | normal | Vallado §2.2.5, p. 65; §2.2, p. 46, Eq. (2-7)]
And there's a second thing. M is a clock, and a clock can run for a long time. After two days, it isn't at ninety degrees, but at four full turns and something. So first you take away the full turns. You solve the equation for the rest. And at the end, you put the turns back on E.

[fail.8 | normal | Vallado §2.2.5, p. 65]
The last thing is, when do you stop? When the step is so small that it doesn't matter anymore. And in addition, you count the steps. If there are too many, you stop with a clear error message. A program that runs forever in space is much worse than a program that says, I couldn't do it.

[fail.9 | key | Vallado §2.2.5, p. 65; p. 74, Fig. 2-10]
So Newton's method is fast, but only if you start in the right area. The dangerous case is a long orbit near its lowest point. Choose a safe start, take away the full turns, and limit the number of steps.

## hyper | 7 · Orbits that never come back

[hyper.1 | normal | Vallado §2.2.3, p. 53]
Until now, our satellite always came back. But a probe on its way to Mars leaves the Earth on a hyperbola. It comes close once, and then never again. Where is it after three hours?

[hyper.2 | normal | Vallado §2.2.3, p. 54]
Our trick needs a partner curve, but now a circle doesn't help, because a circle is closed. So we take the simplest hyperbola as the partner. The number that belongs to it is called the hyperbolic anomaly, H.

[hyper.3 | normal | Vallado §2.2.3, p. 54, Fig. 2-4]
Here, you have to be careful with the picture in your head. H is not an angle. It measures an area, between the axis and the curve. And that's why H can grow and grow, without an end.

[hyper.4 | normal | Vallado §2.2.3, p. 57, Eqs. (2-38) and (2-39); p. 55, Eq. (2-33)]
And now it's really nice. Kepler's equation looks almost the same. Sine becomes the hyperbolic sine, and the two parts change places. M is e times the hyperbolic sine of H, minus H. And the distance is a times one minus e times the hyperbolic cosine of H. And remember, the size a is negative here.

[hyper.5 | question | Vallado §2.2.3, p. 57, Eq. (2-39)]
Do we have to take away full turns here as well?

[hyper.6 | normal | -]
No. There are no turns. The probe never comes back, so M is no longer an angle on a clock face. It can be any number, as large as you like.

[hyper.7 | normal | -]
And here is the trap for Newton. The hyperbolic sine grows incredibly fast. If M is ten, and e is two, then H is about two point five. If M is twice as large, H is only three point one. So a large M belongs to a small H.

[hyper.8 | normal | Vallado §2.2.5, p. 71 and p. 74]
Now imagine that your first step jumps too far, and lands at H equal to twenty. Then the hyperbolic sine is already more than two hundred million. Newton then walks back, but slowly, only about one unit per step. And if you land at eight hundred, the computer gives up, because the number is too large for it. So here you need a good first guess as well.

[hyper.9 | key | Vallado §2.2.3, pp. 54–57]
So for a hyperbola, there's the same idea with hyperbolic functions. H is an area, not an angle. There are no full turns. And the first guess is even more important.

## move | 8 · Carrying a state forward

[move.1 | normal | Vallado §2.3, p. 79]
Now we have everything for the big task. You know the position and the velocity now, r zero and v zero. You want to know both at a later time. In the literature, this is called Kepler's problem. And in every control centre, this is done all day long.

[move.2 | normal | Vallado §2.3.1, pp. 80–81, Algorithm 7]
One way is clear. You compute the six elements, as in the last lecture. You move the clock forward, you solve Kepler's equation, and you go back to position and velocity. That works. But then you have all the special cases with circles and with the equator again.

[move.3 | question | -]
Is there a way without any angles for the plane?

[move.4 | normal | Vallado §2.3.1, pp. 82–83, Eq. (2-58)]
There is. The satellite stays in one plane, the plane of r zero and v zero. So every later position is in this plane too. And in a plane, you can reach every point with two arrows. A certain amount of r zero, plus a certain amount of v zero.

[move.5 | normal | Vallado §2.3.1, p. 83, Eq. (2-58)]
These two amounts are called f and g. The new position is f times r zero, plus g times v zero. And for the velocity, there's the same with f dot and g dot. So the whole motion is in four simple numbers. No matter how the orbit lies in space.

[move.6 | normal | -]
Let's get a feeling for them. At the start, f is one and g is zero. After one minute, f is still almost one, and g is almost sixty seconds. So the new position is r zero, plus sixty seconds times v zero. That's simply flying straight ahead.

[move.7 | normal | -]
After ten minutes, it looks different. F has gone down to zero point eight eight. That's gravity. It pulls the satellite back towards the Earth, and so it takes away a part of r zero. And after three hours, f is minus four. The satellite is on the other side of the Earth, four times as far away.

[move.8 | normal | Vallado §2.3.1, p. 84, Eq. (2-64)]
The formulas for f and g are short. If you know how far the true anomaly has turned, they look like this. You don't have to learn them by heart. But look at what's in them. Only distances, one angle, and the constant p.

[move.9 | normal | Vallado §2.3.1, p. 85, Eq. (2-65)]
You can also write them with the change in the eccentric anomaly. Then even p and nu disappear. And that fits perfectly, because E is what comes out of Kepler's equation. You'll find f in this form in derivation D seven.

[move.10 | normal | Vallado §2.3.1, pp. 83–84, Eq. (2-63)]
And these four numbers give you a present. F times g dot, minus f dot times g, is always exactly one. At every time, for every orbit. Behind this is one of our constants from lecture one. Which one, you'll find out in the lesson.

[move.11 | key | Vallado §2.3.1, pp. 83–84, Eqs. (2-58) and (2-63)]
So the new state is a mixture of the old position and the old velocity. The amounts are called f and g. And there's a check that must always give one.

## tool | 9 · Your own propagator

[tool.1 | normal | Vallado §2.3.1, p. 81, Algorithm 7; p. 85, Eq. (2-65)]
Let's put it together. This is what you'll build in the workspace, in four steps. First, from position and velocity, you compute a, e, and the anomaly at the start. Nothing else.

[tool.2 | normal | Vallado §2.3.1, p. 81]
Second, you move the clock. The new M is the old M, plus n times the time. If the time is negative, you go into the past. The formula doesn't care.

[tool.3 | normal | Vallado §2.3.1, p. 81 and p. 85, Eq. (2-65)]
Third, you solve Kepler's equation for the new anomaly. That's the only step with a loop. And fourth, you compute f, g, f dot and g dot, and with them the new position and the new velocity.

[tool.4 | normal | -]
Think about how powerful that is. A simulation has to go step by step, and one week has a lot of steps. Your propagator jumps. One hour or one hundred years, it's the same work. Of course, that's only true for a round Earth, without any other forces. We'll come back to that in Module four.

[tool.5 | question | -]
You have a formula, so the result must be right. Or not?

[tool.6 | normal | -]
A formula is right. But a program is written by a person. So we test it. The first test is the number one from before. The second test is a round trip. Fly six hours forward, and then six hours back. You must arrive where you started.

[tool.7 | normal | -]
The third test is the strongest one. You compute the same flight in a completely different way, with a numerical integration, step by step, as in lecture one. The two programs have nothing in common. If both give the same result, it's hard to believe that both are wrong. And in the lesson, you'll meet a case in which they don't agree. Then you have to find out why.

[tool.8 | key | Vallado §2.3.1, pp. 81–85]
So a propagator has four steps. State to anomaly, move the clock, solve Kepler's equation, and new state with f and g. And you only trust it after you have tested it.

## recap | The whole story in two minutes

[recap.1 | normal | -]
Let's walk through it once more. A satellite doesn't turn evenly around the Earth. Close to the Earth, it's fast, and far away, it's slow. So you can't get the place from the time with a simple rule of three.

[recap.2 | normal | Vallado §2.2, pp. 43–46]
But the area grows evenly. That gave us a clock, the mean anomaly, M. And the circle around the ellipse gave us an angle for the place, the eccentric anomaly, E.

[recap.3 | normal | Vallado §2.2, pp. 45–46, Eqs. (2-4) and (2-6)]
Kepler's equation connects the two. M is E minus e sine E. A slice of cake, minus a triangle.

[recap.4 | normal | Vallado §2.2.5, pp. 63–65]
From E to M, you just compute. From M to E, you need Newton's method. It's fast, but it needs a good start, above all for long orbits near the lowest point.

[recap.5 | normal | Vallado §2.3.1, pp. 83–84]
And with f and g, you carry position and velocity forward, in one jump, without any angles for the plane.

[recap.6 | normal | -]
Now it's your turn. Before you start, draw it once by hand. The ellipse, the circle, the partner, and the three angles. If you can explain this picture to somebody else, you've understood the lesson. Then come the derivations D five, D six and D seven, and your own propagator.

[recap.7 | normal | -]
And then there's one more step. You now know where the satellite is, in a frame that stands still among the stars. But your antenna doesn't stand among the stars. It stands on the Earth, and the Earth turns under the satellite, all the time. So how do you find out if it's above you? For that, we need a very good clock. That's the next lecture. See you there.
