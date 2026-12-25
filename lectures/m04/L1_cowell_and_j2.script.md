# m04.L1 Cowell's method and the J2 acceleration

## open | Eleven hundred kilometres off

[open.1 | normal | -]
It's morning in a control room. Yesterday, at the same time, somebody measured the position and the velocity of a satellite. It flies four hundred and twenty kilometres above the ground. Now you want to know where it is today.

[open.2 | normal | -]
You have everything that you need. In Module three, you wrote a program for exactly this. You put in yesterday's position and velocity, you let it run for one day, and it gives you a new position. The orbit is a perfect circle, and the mathematics is correct.

[open.3 | normal | -]
So you turn your antenna to this place in the sky, and you listen. And there's nothing. The satellite isn't there. It's more than eleven hundred kilometres away.

[open.4 | question | -]
That's farther than from Berlin to Paris. And your program had no bug. So what went wrong?

[open.5 | normal | Vallado §8.2, p. 519]
The program solved the wrong problem. It took the Earth as one single point. But the real Earth is a little bit thicker at the equator, and the extra mass there also pulls. If you leave this out, you can't say where a satellite will be after a long time.

[open.6 | normal | -]
In this module, we repair that. We add the forces that Module three left out, one after the other. The biggest one comes today. And with it comes a method that's so simple that you can use it for every other force as well.

[open.7 | normal | -]
From before, you need the equation of two bodies, with the pull of mu over r squared. You need the state with its six numbers. And you need the frame that stands still among the stars.

[open.8 | key | -]
By the end, you will be able to do three things. Write the pull of the thick equator as the slope of one function. Let a computer fly the orbit, and know how far you can trust it. And name the two quantities that stay constant, even on the real Earth.

## miss | 1 · What the point leaves out

[miss.1 | normal | Vallado §8.2, p. 519]
Let's collect what pulls and pushes on a real satellite. First, the Earth isn't a perfect ball. Then there's still a little bit of air. The Sun and the Moon pull. The light of the Sun pushes. And if the satellite has an engine, that pushes too.

[miss.2 | normal | Vallado §8.2, p. 519]
Each of these is called a perturbation. The word means that something disturbs the ideal motion. The orbit is still almost an ellipse. But it's not exactly an ellipse any more, and the difference grows with time.

[miss.3 | question | -]
Which one of them is the biggest? Take a satellite a few hundred kilometres above the ground, and make a guess.

[miss.4 | normal | Vallado §8.6.2, p. 551]
Close to the Earth, it's the shape of the Earth. The air comes second. But that order isn't fixed. In the last few turns, before a satellite burns up, the air can become stronger than the shape. And far away from the Earth, the Sun, the Moon and the light are more important than both.

[miss.5 | normal | Vallado §3.2.2, p. 135, Fig. 3-2]
So how far is the Earth from being a ball? Its radius at the equator is about twenty one kilometres larger than at the poles. In the picture, I've made this much bigger than it is. If I drew it to scale, you couldn't see any difference from a circle.

[miss.6 | normal | -]
Think of it as a ball that wears a belt. The belt lies around the equator, and it's made of rock and water. It's thin, but it goes all the way around the Earth.

[miss.7 | question | -]
Twenty one kilometres out of more than six thousand. Why should a satellite care about something so small?

[miss.8 | normal | -]
Because it never stops. The belt pulls in every second, on every turn, and a low satellite makes more than fifteen turns per day. A tiny push that comes back again and again can add up to something large. After one day, we were eleven hundred kilometres off.

[miss.9 | normal | -]
To be honest, that number depends on where you start. In our example, the satellite starts above the equator. If I start the same circle farther north, the difference after one day is only about three hundred kilometres. But it's never small enough to forget.

[miss.10 | key | Vallado §8.2, p. 519; §8.6.2, p. 551]
So the point is only the beginning. Close to the Earth, the largest correction is the thick equator, and the next one is the air.

## cowell | 2 · One equation for everything

[cowell.1 | question | -]
Now we have a list of forces. How do we get them into the orbit? The ellipse was a formula. Do we need a new formula for each force?

[cowell.2 | normal | Vallado §8.4, p. 525, Eq. (8-3)]
There's a much simpler way. Go back to the equation of motion. The acceleration is minus mu over r cubed, times the arrow r. Now just add the other accelerations on the right side. The thick equator is one term, the air is one term, the Moon is one term. That's all.

[cowell.3 | normal | Vallado §8.1, p. 518; §8.4, p. 526]
This is called Cowell's formulation, and in everyday language, Cowell's method. Philip Cowell used it more than one hundred years ago. He followed a small moon of Jupiter, step by step. And together with a colleague, he calculated when Halley's comet comes back.

[cowell.4 | normal | Vallado §8.4, p. 526]
For the computer, we write it as six equations of first order, as we did before. The state is the position and the velocity. The position changes with the velocity. And the velocity changes with the sum of all accelerations.

[cowell.5 | normal | -]
Look at how little you have to change in your program. The state stays the same. The solver stays the same. You only write one new function that takes a position, and gives back an acceleration. Then you put a plus sign in front of it.

[cowell.6 | normal | Vallado §8.6.1, p. 549]
There's one rule that you must not forget. All of this happens in the frame that stands still, in E C I. If a force is easier to describe in the frame of the Earth, you compute it there, and then you turn the arrow back into E C I, before you add it.

[cowell.7 | question | -]
But isn't that a waste? The pull of the point is almost everything, and we know its solution. Why do we compute the whole motion again, and not only the small rest?

[cowell.8 | normal | Vallado §8.1, p. 518; §8.3, p. 523]
You can do that. It's called Encke's method. You let the ellipse run along as a reference, and you only add up the small difference. When people had very little computing power, this was a big advantage. Today, a computer does the whole thing so quickly that the simple way is usually the better one.

[cowell.9 | normal | Vallado §8.2, pp. 519–520]
The simple way also has a price. The result is one path, for one satellite, from one starting point. If you change the start by a metre, you have to compute everything again. A formula can tell you why something happens. Steps only tell you what happens. In the next lecture, we'll need the why.

[cowell.10 | key | Vallado §8.4, p. 525, Eq. (8-3)]
So Cowell's method is one equation for everything. Take the pull of the point, add each other acceleration, and go forward step by step.

## steps | 3 · How a computer walks

[steps.1 | normal | -]
Step by step. We've said that a few times now, but what does a computer really do there? It's worth a closer look, because this is the place where good equations give bad orbits.

[steps.2 | normal | Vallado §8.2, pp. 520–521, Examples 8-1 and 8-2]
Let's take the easiest example from the book. A quantity starts at zero. Its rate of change is the cosine of the time. We want the value after half a second. Here we know the true answer. It's the sine of one half, and that's zero point four seven nine.

[steps.3 | normal | Vallado §8.2, p. 521, Example 8-2]
Now we act as if we didn't know it. At the start, the rate is one. So we go straight forward with this rate, for the whole half second. We arrive at zero point five. That's too much, because the curve bends down, and we haven't noticed it.

[steps.4 | normal | Vallado §8.2, p. 521, Example 8-2]
Next, we take five small steps. After each step, we look at the rate again, and we correct the direction. Now we arrive at zero point four eight five. It's still too much, but the error is almost four times smaller.

[steps.5 | question | -]
So smaller steps are better. Why don't we simply take a billion of them?

[steps.6 | normal | Vallado §8.2, pp. 520–521]
For two reasons. It takes much more time. And a computer keeps only a limited number of digits. Every step rounds a little bit, and after very many steps, these small errors add up as well. At some point, more steps don't help you any more.

[steps.7 | normal | Vallado §8.5, pp. 528–529, Eq. (8-6), Fig. 8-2]
The better idea is to take cleverer steps. That's what the Runge Kutta method does. Before it moves, it looks at the rate in four places. At the start, twice in the middle, and at the end. Then it takes an average, and goes one step with that.

[steps.8 | normal | Vallado §8.5, p. 536]
How long may a step be for an orbit? There's an old rule of thumb. For a nearly circular orbit, take about one hundred steps for each turn. In a low orbit, that's about one step per minute.

[steps.9 | question | Vallado §8.5, p. 536]
And here are real numbers. Two satellites called Landsat, about eight hundred kilometres high. With steps of one minute, the error was about forty seven metres. Now somebody is in a hurry, and takes steps of three minutes. How big is the error now? Three times bigger?

[steps.10 | normal | Vallado §8.5, p. 536]
It's nine hundred and thirty six metres. The steps are three times longer, but the error is twenty times larger. So a step that's only a bit too long doesn't make your orbit a bit worse. It can ruin it.

[steps.11 | normal | Vallado §8.5, p. 527 and p. 536]
And what about a long ellipse? Down at the lowest point, the satellite races around the Earth, and the direction of the pull changes quickly. Far out, it almost stands still for hours. One fixed step can't fit both. It's too long at the bottom, and it's a waste of time at the top.

[steps.12 | key | Vallado §8.5, p. 527 and p. 536]
So the step decides how good your orbit is. For a circle, one step length is fine. For a long ellipse, the step has to change on the way.

## trust | 4 · Small steps where it's fast

[trust.1 | question | -]
How can a program find the right step on its own? It doesn't know the true answer. So how should it know that its step was too long?

[trust.2 | normal | Vallado §8.5, p. 530]
There's a beautiful trick. The program makes each step twice, with two methods of different quality. Then it compares the two answers. If they agree, the step was fine. If they don't, the step was too long, and it tries again with a shorter one.

[trust.3 | normal | -]
Here's a satellite on a long ellipse, from five hundred up to thirty nine thousand kilometres. Each dot is one step of such a program. Near the Earth, it takes a step every few minutes. Far away, one step takes almost an hour. Nobody told it to do that.

[trust.4 | normal | SciPy 1.18 documentation, solve_ivp]
You only tell the program how close the two answers have to be. That's called a tolerance, and you give two of them. The relative tolerance is a share of the value itself. The absolute tolerance is a fixed amount. The error of each number may be as large as both together.

[trust.5 | normal | SciPy 1.18 documentation, solve_ivp]
Now comes the most common trap of this whole module. If you don't say anything, the solver in Python takes its own values. The relative tolerance is one part in a thousand. That sounds fine, doesn't it? Think about what it means for an orbit.

[trust.6 | normal | -]
Our satellite is about six thousand eight hundred kilometres away from the centre. One part in a thousand of that is almost seven kilometres. So in each single step, the solver is happy with an error of seven kilometres. And the next step starts from this wrong place.

[trust.7 | normal | -]
I've tried it. The orbit is a circle at four hundred and twenty kilometres, and there's no force except the pull of the point. After eighty minutes, the computed satellite is lower than one hundred kilometres. And after less than two and a half hours, it's under the ground.

[trust.8 | normal | -]
The equations were correct. The start was correct. There was no error message. Only the tolerance was wrong. So never use a solver for orbits without setting the tolerances yourself.

[trust.9 | normal | -]
The absolute tolerance has another trap. It's a number without a unit, so it takes the units of your state. If you work in metres, it means metres. If you work in kilometres, the same number is a thousand times more generous. And it counts for the velocity as well.

[trust.10 | question | -]
So how small is small enough? I could give you two numbers now. But that wouldn't help you with your next orbit. How can you find out on your own?

[trust.11 | normal | -]
You can ask your program. Compute the orbit, and then compute it again, with both tolerances cut in half. If the end point moves by more than you can accept, you weren't there yet. And later in this lecture, you'll get a second test that's even better.

[trust.12 | key | Vallado §8.5, p. 530; SciPy 1.18 documentation, solve_ivp]
So a good solver chooses its steps on its own. But you choose the tolerance. The default values are made for a quick look at some curve, and not for orbits.

## hill | 5 · A pull is a slope

[hill.1 | normal | -]
Now we need the new term itself, the pull of the belt. We could cut the belt into a million small pieces, and add a million small arrows. That would work. But there's a much more elegant way, and it's used everywhere in physics.

[hill.2 | normal | Vallado §8.2, p. 522]
Think of a map of the mountains. For each place, the map gives you one number, the height. From this single number, you can find an arrow. It points where the ground goes up most steeply. And its length tells you how steep it is.

[hill.3 | normal | Vallado §8.2, p. 522]
This arrow is called the gradient. In space, we have three directions, so it has three parts. How much does the number grow if you go a little bit along x? How much along y? How much along z?

[hill.4 | normal | Vallado §8.2, pp. 522–523]
Gravity has such a map too. For each place around the Earth, there's one number, and it's called the potential. For a point, it's as simple as it can be. It's mu divided by r. And its gradient is the acceleration.

[hill.5 | normal | -]
Let's test that with real numbers. At a height of five hundred kilometres, mu over r is fifty seven point nine five one eight. One kilometre higher, it's fifty seven point nine four three four. So over one kilometre, it falls by zero point zero zero eight four.

[hill.6 | normal | -]
In metres, that's eight point four metres per second squared. And that's exactly the gravity of the Earth at this height. We've found the acceleration, and we only used two numbers from the map.

[hill.7 | question | -]
The number is larger near the Earth. So the map has a high peak, with the Earth inside. But a ball rolls down a hill. Why does the satellite fall towards the peak?

[hill.8 | normal | Vallado §8.2, p. 522]
Because of a choice of sign. In this book and in our course, the potential is the energy of height with the opposite sign. So here, the force points uphill. Other books don't change the sign, and then the force points downhill. Both are correct. But if you mix them, your satellite flies away from the Earth.

[hill.9 | question | -]
And why is one number better than an arrow?

[hill.10 | normal | Vallado §8.6.1, p. 538]
Because numbers are easy to add. For an Earth with a strange shape, each piece gives a number, and the potential is just the sum. You only have to think about directions once, at the very end, when you take the gradient.

[hill.11 | key | Vallado §8.2, pp. 522–523, Eqs. (8-1) and (8-2)]
So the potential is a map with one number for each place. Its gradient is the acceleration. For the Earth as a point, the number is mu over r.

## belt | 6 · What the belt does

[belt.1 | question | -]
Before we look at the formula, let's guess what it has to say. Imagine that you hang above the equator, and then above a pole. The distance to the centre is the same. Where does the thick Earth pull harder?

[belt.2 | normal | -]
Let's replace the belt by a ring of small weights, and we compare it with the same weight in one point at the centre. First, you're above the equator, in the plane of the ring. One side of the ring is closer to you than the centre. The other side is farther away.

[belt.3 | normal | -]
You might think that this cancels out. But gravity gets weaker with the square of the distance. So the close side wins more than the far side loses. If the ring reaches out to three tenths of your distance, it pulls seven percent harder than the point.

[belt.4 | normal | -]
Now go above the pole, and look down at the ring. Every single weight is farther away from you than the centre is. And every weight also pulls a bit to the side, and these parts cancel. So the ring pulls less than the point. In our example, it's twelve percent less.

[belt.5 | normal | -]
So the effect has two faces. Over the equator, the belt adds something to the pull, and the extra arrow points in, to the Earth. Over the poles, something is missing. We draw that as an extra arrow that points out.

[belt.6 | normal | Vallado §8.6.1, p. 545, Eq. (8-21); p. 540]
Here's the same picture, computed for the real Earth. Every arrow is only the extra part, so the pull of the point isn't in it. Over the equator, it points in. Over the poles, it points out, and it's twice as long. And in between, it turns.

[belt.7 | question | -]
Wait a moment. If you stand on the ground at the North Pole, a scale shows more than at the equator. We've just said that gravity is weaker there. Is that a contradiction?

[belt.8 | normal | -]
It isn't. At the pole, you stand about twenty one kilometres closer to the centre, and that counts more than the missing part. And at the equator, the Earth also turns under you, and that takes a little from your weight. In our picture, we've always compared places with the same distance from the centre.

[belt.9 | normal | -]
And now look at the places in between. There, the extra arrow doesn't point straight to the centre, and it doesn't point straight away from it. It pulls the satellite towards the plane of the equator. Keep this sideways pull in mind. In the next lecture, it will turn the whole orbit.

[belt.10 | key | -]
So the belt pulls harder over the equator, and weaker over the poles, twice as strongly. And in between, it pulls towards the equator.

## formula | 7 · Reading the formula

[formula.1 | normal | Vallado §8.6.1, p. 545, Eq. (8-21)]
Now we're ready for the formula. This is the part of the potential that comes from the belt. It looks long. But it's only a product of four things, and you can read them one after the other.

[formula.2 | normal | Vallado §8.6.1, p. 545, Eq. (8-21)]
The first one is mu over r. That's the potential of the point. So everything else just says which share of it the belt adds or takes away.

[formula.3 | normal | Vallado §8.6.1, pp. 545–547, Eqs. (8-20) and (8-23); constants table]
The second one is J two. It's a pure number, and it says how strong the belt is. For the Earth, it's about zero point zero zero one zero eight. It's a measured value. People found it by watching how satellites move.

[formula.4 | normal | Vallado §8.6.1, p. 545, Eq. (8-21)]
The third one is the radius of the Earth, divided by r, and squared. This makes the belt fade away with height. The pull of the point gets weaker too, but the belt gets weaker much faster. From very far away, any planet looks like a point.

[formula.5 | normal | Vallado §8.6.1, p. 540 and p. 545]
The fourth one is called P two, and it's one of the polynomials of Legendre. It only asks for z over r. That's the sine of your latitude, as seen from the centre of the Earth. So it says how far north or south you are.

[formula.6 | normal | Vallado §8.6.1, p. 540, Eq. (8-11)]
Let's put in two places. On the equator, z is zero, and P two is minus one half. Over a pole, z over r is one, and P two is plus one. So it changes its sign on the way, and at the pole, it's twice as large. That fits what we've seen with the ring.

[formula.7 | question | -]
Why J two? What happened to J zero and J one?

[formula.8 | normal | Vallado §8.6.1, p. 545 and p. 547]
The formula is part of a long list. The term with number zero is the point itself. Number one is zero, because we've put the origin into the centre of mass. Number two is the belt. Then come three, four, five, with finer and finer bands around the Earth.

[formula.9 | normal | Vallado, constants table, inside back cover]
But J two is by far the largest. If you divide it by J three, you get more than four hundred. That's why the first correction is also the most important one.

[formula.10 | normal | -]
So how strong is it in the end? Take a height of five hundred kilometres, above the equator. The extra pull is one point four parts in a thousand of the normal pull. If a person weighs seventy kilograms, the belt is like an extra one hundred grams in the pocket.

[formula.11 | normal | -]
What's still missing is the acceleration itself. For that, you take the gradient of this formula, in x, y and z. You do that yourself, in derivation D one. And you already have two checks for your result. In over the equator, out over the poles, and twice as strong.

[formula.12 | key | Vallado §8.6.1, p. 545, Eq. (8-21)]
So the belt is one extra term in the potential. J two says how strong it is. R over r squared lets it fade with height. And P two says what your latitude does.

## spin | 8 · Why the spin doesn't matter

[spin.1 | question | -]
There's something that should make you nervous. The Earth turns. Our formula is for the Earth, and we use it in a frame that stands still. In the last lecture, we needed a matrix with the angle of the Earth for that. Where is this angle now?

[spin.2 | normal | Vallado §8.6.1, p. 547]
We don't need it, and the reason is simple. Turn a wheel that's perfectly round, and take one picture before and one after. You can't tell them apart. Our belt is like that. It looks the same from each longitude. So it doesn't matter how far the Earth has turned.

[spin.3 | normal | -]
You can see that in the formula as well. There's r, and there's z. There's no longitude in it, and there's no time in it. For a satellite, the field of the belt stands completely still.

[spin.4 | normal | Vallado §3.7, pp. 206–207]
But this only works if z points along the axis of the Earth. In this module, we also say that this axis doesn't move. Really, it wanders very slowly, by about fifty seconds of arc per year, and it nods a little. For a few days, we can leave that out.

[spin.5 | question | -]
And what if the Earth also has a bump on one side only? Not a belt around everything, but one heavy region at one longitude?

[spin.6 | normal | Vallado §8.6.1, pp. 548–549]
There are such regions, and there are terms for them. Some of them look like the slices of an orange, and some look like the tiles of a floor. These patterns turn together with the Earth. So for them, you do need the angle of the Earth, and their field changes with time.

[spin.7 | normal | Vallado §8.6.1, p. 549]
In this course, we only keep the belt. But a program for real missions uses many of these terms. At each step, it turns the position into the frame of the Earth, computes the force there, and turns it back.

[spin.8 | key | Vallado §8.6.1, p. 547]
So the belt is the same all the way around. That's why its field doesn't change with time, as long as z is the axis of the Earth.

## keep | 9 · What still stays constant

[keep.1 | normal | -]
In Module three, we had three wonderful constants. The energy, the vector h, and the eccentricity vector. We used them to test our program. Now the Earth isn't a point any more. So let's look at what's left of them.

[keep.2 | normal | -]
We begin with the energy, half of v squared, minus mu over r. Here it is over three turns, computed with the belt. It isn't constant any more. It goes up and down, twice in each turn.

[keep.3 | question | -]
Is energy being lost here? Or did we forget something?

[keep.4 | normal | Vallado §8.2, pp. 521–522]
We forgot something. Gravity doesn't waste any energy, and the belt is gravity too. When the satellite moves through the field of the belt, the belt also gives and takes some energy. So we have to put it into our sum.

[keep.5 | normal | Vallado §8.2, pp. 521–522]
The energy of height is the potential with a minus sign. So we subtract the potential of the point, and we also subtract the potential of the belt. Now look at the new sum. It's a flat line. In my computation, it stays the same for more than twelve digits.

[keep.6 | normal | -]
This also has a strange effect on the size of the orbit. You know that we get the semi major axis from the energy of two bodies. If that energy goes up and down, then the size does it too. For our satellite, it swings by twelve kilometres, twice in each turn.

[keep.7 | normal | -]
The orbit doesn't really grow and shrink like a balloon. At each moment, we ask which ellipse would fit, if the belt vanished right now. And the answer changes a little all the time. In the next lecture, this will get its own name.

[keep.8 | question | -]
Now the vector h. It stands at a right angle to the orbit. It changes when something pulls the satellite sideways. Does the belt do that?

[keep.9 | normal | -]
Yes, it does. We've seen that the belt pulls the satellite towards the equator. So the vector h can't stay where it is. The plane of the orbit slowly turns.

[keep.10 | normal | Vallado §8.6.1, p. 550, Eq. (8-25)]
But one part of h survives. The belt looks the same from all sides, so it can't pull to the left or to the right around the axis of the Earth. Its pull always goes towards the axis, or along it. And a pull like that can't turn anything around this axis.

[keep.11 | normal | -]
So the z part of h stays exactly the same. You can imagine it like this. The tip of h moves sideways, but it always keeps the same height above the plane of the equator.

[keep.12 | normal | Vallado §8.2, pp. 521–522; §8.6.2, p. 551]
But be careful, both constants need our two assumptions. The field must not change with time, and there must be no force that wastes energy. As soon as you add the bumps that turn with the Earth, or the air, the energy isn't constant any more.

[keep.13 | key | -]
So with the belt, two things stay constant. The energy, if you count the belt in. And the z part of h. The old energy, the size, and the direction of h all move.

## test | 10 · Can I trust my own program?

[test.1 | question | -]
Back to the control room. You've added the belt to your program, and it gives you a new position. Who says that it's right this time?

[test.2 | normal | -]
Now you have your second test. You don't need another program for it, and you don't need a true orbit. Compute the energy with the belt at every step, and compute the z part of h. Then look at how much they move.

[test.3 | question | -]
Let's say that the energy of your satellite slowly drifts away. What could be the reason?

[test.4 | normal | -]
There are two suspects. Either the tolerance is too loose. Then the drift gets much smaller when you make it tighter. Or there's a mistake in your new function. Then the drift stays, no matter how small the steps are. So the test even tells you where to look.

[test.5 | normal | -]
But there is a blind spot. Imagine that you've typed a wrong value for J two, and you use it everywhere, in the acceleration and in the energy. Then your energy is perfectly constant, and the orbit is still wrong. So a constant energy says that your program fits together. It doesn't say that your numbers are right.

[test.6 | normal | -]
For that, you need simple cases that you can check by hand. Set J two to zero, and you must get your old circle back. Go above the equator, and the new arrow must point in. Go above the pole, and it must point out, twice as long.

[test.7 | normal | -]
And there are two classic mistakes. The first one is the units. If mu is in kilometres, and the radius of the Earth is in metres, the belt becomes a million times too strong. The second one is the axis. The z in the formula is the axis of the Earth, and not some other z.

[test.8 | key | -]
So test it in three ways. Tighten the tolerance, and see if the end point moves. Watch the two constants. And check the cases where you already know the answer.

## recap | The whole story in two minutes

[recap.1 | normal | Vallado §8.2, p. 519]
Let's go back to the empty sky above the antenna. The program flew around a point. The real Earth has a belt around its equator, about twenty one kilometres thick, and this belt pulls in every second.

[recap.2 | normal | Vallado §8.4, p. 525, Eq. (8-3)]
So we took Cowell's method. One equation, and each force is one more term. The computer goes forward step by step. It finds the step on its own, but you have to choose the tolerance.

[recap.3 | normal | Vallado §8.6.1, p. 545, Eq. (8-21)]
The belt came as a potential, one number for each place. Its size is J two. It fades with height, and it depends on the latitude. Its slope is the pull. In over the equator, and out over the poles.

[recap.4 | normal | Vallado §8.2, pp. 521–522]
And because the belt looks the same from all sides, two things stay constant. The energy with the belt in it, and the z part of h. They're the best test that your program can get.

[recap.5 | normal | -]
Now it's your turn. In derivation D one, you take the gradient. In D two, you show why the energy stays constant. Then you add the belt to your propagator. In the lesson, you'll also compare two solvers with different tolerances. Before you run that, draw the curves that you expect.

[recap.6 | normal | -]
And after that, you'll have an orbit that wobbles, and a plane that slowly turns. But the steps only tell you that it happens. How fast does the plane turn? And can we choose an orbit that turns exactly as fast as we want? There's a formula for that, and whole missions are built on it. That's the next lecture.
