# m08.L2 Two points and a time

## open | Be there in forty minutes

[open.1 | normal | -]
Two satellites fly around the Earth. The first one is yours. The second one needs help. And the message says, meet it at this point, in exactly forty minutes.

[open.2 | normal | -]
Last time, we could take the cheapest way, and the way decided how long it takes. Now it's the other way around. First, the time is fixed. The start is fixed, because that's where you are. The end is fixed, because that's where the other one will be.

[open.3 | question | -]
So you know two points and a time. What you don't know is the orbit between them. In which direction, and how fast, do you have to leave?

[open.4 | normal | Vallado §7.6, p. 467]
This question is more than two hundred and fifty years old. Lambert found the first solution in seventeen sixty one, long before anybody could fly there. Today, we use it for spacecraft, and it still carries his name. Lambert's problem.

[open.5 | normal | Vallado §12.3, p. 954]
And it's everywhere. A flight to a space station. A flight to Mars. If you've ever seen a map that shows when to launch to Mars, then every point on this map is one answer to Lambert's question.

[open.6 | key | -]
After this lecture, you can say what Lambert's problem asks, and why there are two answers. You know one number that describes every kind of orbit, and why the computer gets it wrong close to zero. You can say how the solution is searched, and how you check it. And you can read a map for the launch.

## throw | One throw fits

[throw.1 | normal | -]
Let's start on the ground. A friend stands ten metres away, and you throw a ball. The friend will catch it, but only when a clock says now. You can choose the direction and the speed of your throw.

[throw.2 | normal | -]
If there's very little time, you throw hard and flat. If there's a lot of time, you throw high into the air, so that the ball needs longer. For every time, there's a throw that fits. And it's exactly one.

[throw.3 | normal | -]
In space, it's the same idea. Only the paths are different. The ball flies along a small curve above a flat ground. The satellite flies around the Earth, on a conic. An ellipse, or a hyperbola if it's very fast.

[throw.4 | normal | -]
Here's our example. We start seven thousand kilometres from the centre of the Earth. The meeting point is at twelve thousand kilometres, and it's one hundred and ten degrees further around.

[throw.5 | question | -]
Let's try some times. Twenty seven minutes, forty minutes, seventy minutes, two hours. What do you expect? What do the paths look like, from the short time to the long time?

[throw.6 | normal | -]
Two hours give a high throw. The satellite climbs far above the meeting point, and falls back to it. With seventy minutes, the path is lower. With forty minutes, it's nearly direct. And with twenty seven minutes, we have to be so fast that we would leave the Earth for ever. That's a hyperbola.

[throw.7 | normal | Vallado §7.6.1, pp. 470 and 472]
Somewhere in this family, there's a special one. The ellipse with the smallest size. A smaller one cannot reach both points. It's called the transfer with minimum energy. How large it is, that's something you'll find on paper, with a beautiful piece of geometry.

[throw.8 | plain | -]
So two points alone don't give you an orbit. There's a whole family. The time picks one of them.

## ways | There are two ways around

[ways.1 | question | -]
I've said that the time picks exactly one. That's not completely honest. On the ground, you'd never think of it. But the Earth is round. Can you see the second way?

[ways.2 | normal | Vallado §7.6, p. 468, Fig. 7-8]
You can also go around the other side. One way sweeps one hundred and ten degrees. The other one sweeps the rest of the circle, two hundred and fifty. The short way, and the long way. Both start here, both end there, and both take the same time.

[ways.3 | normal | -]
In forty minutes, the long way is a wild idea. The satellite would have to dive down towards the Earth, and race around it. And look at the path. It goes less than three thousand kilometres from the centre. But the Earth has a radius of more than six thousand.

[ways.4 | normal | Vallado §7.7, p. 499]
The mathematics doesn't care. It knows a point with gravity, and it has never heard of rock. So a Lambert solver happily gives you a path through the Earth. You have to check that yourself.

[ways.5 | normal | Vallado §7.6, p. 469, Eq. (7-33)]
How do you tell the computer which way you mean? You need the angle between the two points. In Module one, you learned how to find it. The dot product gives you the cosine, and then you take the arc cosine.

[ways.6 | question | -]
And there's the trap from Module three again. The arc cosine only gives angles from zero to one hundred and eighty degrees. What does it say for our long way, with two hundred and fifty?

[ways.7 | normal | -]
It says one hundred and ten. The cosine is the same for both. So the arc cosine cannot tell you which way is which. You need a second piece of information, and that's the direction in which you want to go around.

[ways.8 | normal | -]
Take the cross product of the two positions. It points up, or it points down, and that tells you the direction of the short way. Compare that with the direction you want. If they agree, take the angle. If they don't, take three hundred and sixty minus the angle.

[ways.9 | normal | Vallado §7.6, p. 468]
One case is left, and it's an ugly one. If the two points are exactly opposite, one hundred and eighty degrees apart, then the plane is gone. Two points and the centre lie on one line, and you can turn a plane around a line as you like. Most methods fail there.

[ways.10 | key | -]
So two points, a time, and a direction. That makes one orbit. Keep away from exactly one hundred and eighty degrees, and check that your path stays above the ground.

## plan | A plan for the search

[plan.1 | normal | -]
How do we find it? There's no formula for it, just like there was none for Kepler's equation. So we have to search. Let's make a plan first.

[plan.2 | normal | -]
We can already do the opposite. If somebody gives us a place and a velocity, we can fly the satellite forward, and say where it is after forty minutes. That was the work of Module three.

[plan.3 | normal | -]
So here's a simple idea. Guess an orbit through the two points. Calculate how long it takes. Too short? Take the next one. Too long? Go back. And so on, until it's forty minutes.

[plan.4 | question | -]
But there's a problem on the way. In Module three, we had one formula for the ellipse, and a different one for the hyperbola. What happens if our search runs from one kind of orbit into the other?

[plan.5 | normal | -]
The program would have to jump from one formula to another one, in the middle of the search. And just at the border, both of them become bad. You remember, there the size of the orbit grows without limit.

[plan.6 | normal | Vallado §2.2.4, p. 58]
So we want one description that works for every orbit. It exists. It goes back to an idea by Karl Sundman, from nineteen twelve. It's called the universal variable.

[plan.7 | plain | -]
So the plan has two parts. First, we build one tool that flies every orbit. And then we use the same parts to search for the right one.

## chi | One number for every orbit

[chi.1 | normal | -]
What makes orbits difficult is the uneven speed. Close to the Earth, everything happens quickly. Far out, hardly anything happens. If you walk along with a normal clock, you take giant steps down here, and tiny steps out there.

[chi.2 | normal | Vallado §2.2.4, p. 58, Eq. (2-40)]
So we build a clock that fits the satellite. When it's close to the Earth, this clock runs fast. When it's far out, it runs slowly. Half the distance, twice the speed. What this clock shows is a new variable. It's the Greek letter chi.

[chi.3 | normal | Vallado §2.2.4, p. 62]
You know an old relative of it. The eccentric anomaly from Module three. On an ellipse, chi is just the change of this angle since the start, times the square root of a. But chi also works when there's no ellipse at all.

[chi.4 | normal | Vallado §2.3, p. 93]
Then we need one number that says which kind of orbit it is. We take one over a, and call it alpha. For an ellipse, it's positive. For a hyperbola, it's negative. And in between, it goes smoothly through zero. Nothing explodes there.

[chi.5 | question | -]
Why do we take one over a, and not the size itself? Think of an ellipse that gets longer and longer.

[chi.6 | normal | -]
The size a runs away to infinity. And on the other side, for the hyperbola, it comes back from minus infinity. That's a terrible number for a computer. But one divided by a just gets small, and passes through zero, quietly.

[chi.7 | normal | -]
Now put the two together. Alpha times chi squared. That's our key number, and it's called z. Positive means ellipse, zero means parabola, negative means hyperbola. On an ellipse, it's the change of the eccentric anomaly, squared.

[chi.8 | normal | Vallado §2.2.4, p. 62, Eq. (2-49)]
In the formulas, z appears in two helper functions, capital C and capital S. For positive z, there's a cosine and a sine in them. For negative z, there are their hyperbolic brothers. They look complicated.

[chi.9 | normal | Vallado §2.2.4, p. 63]
But look at the curves. They're the most peaceful curves in this course. No jump, no corner, no pole. At zero, C is one half, and S is one sixth. An ellipse turns into a hyperbola, and you don't notice anything.

[chi.10 | plain | -]
So chi is a clock that fits the satellite. And z says which orbit it is. With C and S, one single formula works for all of them.

## near | The trouble close to zero

[near.1 | normal | -]
There's only one place where you have to be careful, and it's just at the border. At zero itself. Look at the formula for C. One minus the cosine of the root of z, divided by z.

[near.2 | question | -]
On paper, everything is fine. Close to zero, it's one half. Now let a computer calculate it, with a very small z. One divided by a million, and then divided by a million again. What do you get?

[near.3 | normal | -]
You get zero point five zero zero zero four four. That's not one half. The computer normally knows sixteen digits. Here, only the first four are right. Where have the others gone?

[near.4 | normal | -]
Look inside. The cosine of such a tiny angle is almost one. Zero point nine nine nine, and so on, and somewhere far behind, there's a five. The computer has to cut it off after sixteen digits.

[near.5 | normal | -]
Then we subtract it from one. All the nines disappear. What's left are the last few digits, and they were just the ones that had been cut. So we've thrown away the good part, and kept the dirt.

[near.6 | normal | -]
It's like weighing a letter by weighing a truck. First the truck with the letter, then the truck without it, and then you subtract. The letter gets lost in the error of the scale.

[near.7 | normal | Vallado §2.2.4, p. 63]
The way out is simple. Close to zero, don't subtract. There, you write C and S as a series, a short sum of simple terms, and calculate that. How many terms, and from which z on, that's your decision in the notebook. And the terms themselves are your derivation.

[near.8 | key | -]
Remember this, because you'll meet it again and again. If you subtract two numbers that are nearly the same, you lose digits. So look for a formula without this subtraction.

## fly | Flying forward

[fly.1 | normal | Vallado §2.2.4, p. 62, Eq. (2-50)]
Now we have all the parts for the first tool. The universal Kepler equation connects the time with chi. On the left, there's the time. On the right, there are three terms, with chi, and with our functions C and S. You don't have to remember them.

[fly.2 | normal | Vallado §2.3, pp. 93 to 94]
We know the time, and we want chi. So it's the same game as in Module three. We take a first guess, and improve it with Newton's method. Follow the slope, down to the axis. And here the slope is something nice. Apart from a constant, it's the distance from the Earth.

[fly.3 | normal | -]
A test. A satellite at seven thousand kilometres, with eight point seven kilometres per second, and forty minutes. The first guess is one hundred and forty three. Then one hundred and sixty one point nine. Then one hundred and sixty one point four, and there it stays.

[fly.4 | question | -]
So now we have chi. But we want a place and a velocity. How do we get back? Think about the plane of the orbit. We have two arrows in it, the old position and the old velocity.

[fly.5 | normal | Vallado §2.3, p. 94]
Every point in this plane can be reached with these two arrows. Take a piece of the first one, and a piece of the second one, and add them. So the new position is f times the old position, plus g times the old velocity.

[fly.6 | normal | -]
In our test, f is minus zero point five one. And g is about one thousand four hundred seconds. Go backwards along the position, by one half of its length. Then follow the velocity, for one thousand four hundred seconds. And there's the satellite.

[fly.7 | normal | Vallado §2.3, p. 94]
The new velocity works in the same way, with two more numbers, f dot and g dot. All four come from chi, C and S. The formulas are in the lesson.

[fly.8 | normal | Vallado §2.3.1, pp. 83 to 84, Eq. (2-63)]
And there's a free check. F times g dot, minus f dot times g, is always one. That's the angular momentum, which cannot change on the way. If your code gives you something else, there's a mistake in it.

[fly.9 | plain | -]
So we have a machine. Put in a place, a velocity and a time, and you get the new place and the new velocity. For every kind of orbit.

## knob | One knob to turn

[knob.1 | normal | -]
Back to Lambert. Write down the same sentence again. The second position is f times the first position, plus g times the first velocity. But this time, we know both positions. What we don't know is the velocity.

[knob.2 | question | -]
If somebody gave us f and g, could we find the velocity?

[knob.3 | normal | -]
Yes. Then there's one equation, and only one thing in it that we don't know. So the whole problem has become smaller. We don't search for an arrow with three numbers. We only have to find f and g.

[knob.4 | normal | Vallado §7.6.4, pp. 490 to 491]
And now something wonderful happens. For two given points and a given direction, f and g depend on one single number. It's z, our old friend. If you know z, you know the whole orbit. So z is a knob, and we can turn it.

[knob.5 | normal | Vallado §7.6.4, pp. 490 to 491]
For every position of this knob, you can calculate a time of flight. There are two steps. First a helper, called y. Then the time. Both are in the lesson, with C and S in them again.

[knob.6 | normal | Vallado §7.6.4, p. 492, Fig. 7-13]
Let's turn it, for our two points. On the left, z is negative. Hyperbolas, very fast, a few minutes. At zero, there's the parabola, with twenty eight minutes. And on the right, the ellipses. Forty minutes, one hour, two hours, and more.

[knob.7 | question | -]
What do you notice about this curve? Is there anything that makes our life easy?

[knob.8 | normal | -]
It only goes up. No hills, no valleys. A larger z always means a longer flight. So if you're too early, you know at once in which direction to turn. You never get lost.

[knob.9 | normal | Vallado §7.6.4, p. 493]
And that makes the search very simple. Take a range where the answer must be. Try the middle. Too short? Then throw away the left half. Too long? Throw away the right half. That's called bisection. It's like looking up a word in a dictionary.

[knob.10 | normal | -]
For our forty minutes, the first tries are forty nine, twenty eight, thirty seven, forty three, and forty. After thirty one steps, we're right to one millionth of a second. And z is about two and a half. That's positive, so it's an ellipse.

[knob.11 | normal | Vallado §7.6.4, p. 491]
Would Newton be faster? A little. But this curve is very steep on one side, and very flat on the other, and there Newton sometimes jumps away. You remember that from Module three. Bisection always arrives, and it's only about five per cent slower.

[knob.12 | normal | Vallado §7.6.4, p. 493]
One thing can still go wrong. If you turn the knob too far to the left, the helper y becomes negative. Then there's no such orbit, and the root in the formula fails. So move the left end of your range, until y is positive.

[knob.13 | key | -]
So Lambert's problem has one knob, and that's z. Turn it until the time is right. Then you have f and g, and with them the velocity.

## check | Don't believe it, fly it

[check.1 | normal | -]
Now we have a velocity. Eight point nine kilometres per second, and a bit outwards. Is it right? You've written a lot of formulas, and there are a hundred places for a wrong sign.

[check.2 | question | -]
How would you check it, without looking at the formulas once more? You already have everything that you need.

[check.3 | normal | -]
Fly it. Take the place where you start, take the velocity, put them into our first machine, and wait for forty minutes. If you arrive at the meeting point, it's right. In our example, we miss it by three millimetres.

[check.4 | normal | -]
That's a very strong test. The machine that flies knows nothing about Lambert. It doesn't know where it should arrive. If both agree, it's very unlikely that both are wrong.

[check.5 | plain | -]
Many problems are like that. The solution is hard to find, but easy to test. So always write the test. The grader for this lesson does exactly the same with your code.

## map | A map for the launch

[map.1 | normal | -]
Now we can answer the question for one time. But who says that it must be forty minutes? Maybe the other satellite can wait a little. What does each time cost?

[map.2 | normal | -]
Let's say that we come from a circle, and we want to stay on a circle at the end. Then we need two kicks. One to get onto the path, and one at the meeting point, to match the other satellite. You know how to do that. What I want, minus what I have.

[map.3 | normal | -]
With forty minutes, the two kicks cost three point seven kilometres per second. With fifty minutes, it's only three. And with ninety minutes, it's more than seven. So ten minutes of patience save a lot of fuel, and too much patience costs even more.

[map.4 | normal | Vallado §12.3, pp. 954 to 955, Fig. 12-7]
And you can also start later. So there are two things that you can choose. When you leave, and when you arrive. Put one on each axis, and you get a map. Every point is one Lambert problem, and the colour is what it costs.

[map.5 | normal | Vallado §12.3, p. 954]
The curves on such a map have a funny shape. Somebody thought that it looks like a piece of meat, so it's called a porkchop plot. For a flight to Mars, it shows the good dates at one look.

[map.6 | normal | Vallado §1.3.3, p. 27 and §12.2, p. 950]
On these maps, you'll often find a letter with a number, C three. It says how hard you leave the Earth. Imagine that you've escaped, and you're far away. You still have some speed left. C three is this speed squared.

[map.7 | normal | Vallado §12.3, p. 956]
For Mars in twenty eighteen, the best short transfers had a C three of about seven point seven. Take the root, and you have two point eight. So far away from the Earth, the spacecraft still flies with two point eight kilometres per second.

[map.8 | question | -]
In the notebook, you'll draw such a map yourself, for two satellites close to the Earth. Before you run it, make a guess. Where will the cheap valleys be, and where the expensive mountains?

[map.9 | plain | -]
So one Lambert solution is one point. Solve it a thousand times, and you see the whole country. Then you can choose.

## recap | What stays

[recap.1 | normal | -]
Let's look back. Two points, and one fixed time. That's Lambert's question. Together with a direction, it has one answer, and only you can check that the path doesn't go through the Earth.

[recap.2 | normal | -]
To find it, we needed a language for every orbit. Chi, a clock that fits the satellite. And z, which says ellipse, parabola or hyperbola. Close to zero, use a series, because the subtraction eats your digits.

[recap.3 | normal | -]
Then came f and g, which carry a satellite from one place to the next. Going forward, they come from chi. For Lambert, they come from one knob. Turn it until the time is right, and then fly the result to check it.

[recap.4 | plain | -]
Now it's your turn. In the notebook, you'll write C and S, the machine that flies every orbit, and your own Lambert solver. On paper, there's the ellipse with minimum energy, and the series for C.

[recap.5 | plain | -]
But all of this starts with positions that somebody has given us. In real life, there's a telescope, and in the telescope, there's a small dot. How do you get an orbit from a few looks at the sky? That's the next lecture. See you there.
