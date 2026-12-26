# m07.L1 Linear systems

## open | Opening

[open.1 | normal | -]
Take a broom, turn it upside down, and put the end of the stick on your open hand. Now let go with the other hand. If you don't move, the broom falls. A moment later, it's on the floor. If you move your hand a little, all the time, it stays up.

[open.2 | normal | FBS §3.2, Example 3.2, p. 3-12]
Children do this for fun. Engineers do it with rockets. A rocket has its weight high up, and it's pushed from below. So it stands on its engine like the broom stands on your hand. The engine can swivel a little to the sides. That's the hand that moves.

[open.3 | normal | -]
In the last two modules, we asked where the spacecraft is, and which way it points. We measured, and we estimated. But we never touched anything. From today on, that changes. Now we push. This is called control.

[open.4 | question | -]
Before you push something, you should know what it does on its own. Does it calm down, or does it fall over? And how fast? Can you answer that without trying it out? With a rocket, you'd rather not try.

[open.5 | plain | -]
Yes, you can. A few numbers tell you the whole story. They're hidden in the equations, and today we take them out. It's the same trick for a broom, a car, a rocket and a kitchen scale.

[open.6 | key | -]
After this lecture, you can replace a curved model by a straight one, and you know where you may trust it. You can tell from a few numbers if a system is stable. You know what a transfer function is. And you can read a step response.

## words | Four words

[words.1 | normal | -]
We need four words first. You know some of them already. Let's take a car on a flat road. You sit inside, and your foot is on the pedal.

[words.2 | normal | -]
The first word is input. That's what you can choose. In the car, it's the pedal. In a rocket, it's the angle of the engine. In a satellite, it's the torque of the wheels. We call the input u.

[words.3 | normal | FBS §3.2, p. 3-14]
The second word is state. That's the list of numbers that you need to predict the future. For our car, it's the speed. For the broom, it's the angle, and also how fast the angle is changing. We call the state x, as in the last two modules.

[words.4 | normal | -]
The third word is output. That's what you look at. In the car, it's the speedometer. The output is called y. Often it's a part of the state, but not always.

[words.5 | normal | FBS §6.4, p. 6-29, Eq. (6.33)]
And the fourth word is model. The model is a rule. You tell it the state and the input, and it tells you how the state is changing right now. We write x dot equals f of x and u. The dot means, how fast it changes. And f is the rule.

[words.6 | normal | FBS §4.1, p. 4-3]
Here's the rule for our car. The engine pushes it forward. The air pushes it back. If the engine is stronger, the car gets faster. If the air is stronger, it gets slower. And divided by the mass, you get the change of the speed.

[words.7 | question | -]
Now you drive at a constant speed. What does the model say then?

[words.8 | normal | FBS §6.4, p. 6-30]
It says zero. The push of the engine and the push of the air are the same, so nothing changes. A point where nothing changes has a name. It's called an equilibrium. It's a pair, a state and an input that belong together.

[words.9 | key | -]
The input is what you choose. The state is what you need to predict the future. The model tells you how the state changes. And at an equilibrium, nothing changes.

## zoom | Curves that look straight

[zoom.1 | normal | FBS §4.1, p. 4-3]
Now let's look at the air. The force of the air grows with the square of the speed. For a normal car, it's about one half times the speed squared. So at twenty metres per second, that's one half times four hundred. Two hundred newtons.

[zoom.2 | normal | -]
Here's the picture. To the right, the speed. Upwards, the force of the air. It's a curve, and it gets steeper and steeper. And curves are hard. For almost every curved model, nobody can write down a formula for what happens next.

[zoom.3 | normal | -]
But look at the earth. It's round like a ball. Still, the map of your town is flat, and nobody complains. The town is so small that you don't see the bend. We can do the same with our curve. We go very close to one point, and there, it looks like a straight line.

[zoom.4 | normal | FBS §6.4, p. 6-30]
Which point do we take? The equilibrium. That's the place where we want to stay anyway. So we draw the line that touches the curve at twenty metres per second. This is called linearization. We replace the curve by its line.

[zoom.5 | normal | -]
How steep is the line? The slope of one half v squared is v. So at twenty, the slope is twenty. For each metre per second more, the air pushes with twenty newtons more. That's all you have to know near this point. One single number.

[zoom.6 | normal | -]
Let's test it. You drive at twenty one instead of twenty. The line says two hundred and twenty newtons. The curve says two hundred and twenty and a half. That's really good.

[zoom.7 | question | -]
And at forty metres per second? Do you think the line is still good?

[zoom.8 | normal | -]
The line says six hundred newtons. But the real air pushes with eight hundred. A quarter of the force is missing. You left the town, but you're still using the map of the town.

[zoom.9 | plain | FBS §6.4, p. 6-30]
So the line isn't wrong, and it isn't right. It's right here, and it's wrong over there. Every linear model has a place where it lives. When somebody gives you one, always ask for the place.

[zoom.10 | key | -]
A linear model is the line that touches the curve at the equilibrium. Close to that point, it's very good. Far away, it can be badly wrong.

## boxes | A and B

[boxes.1 | normal | -]
Our car had only one number in its state. Real systems have more. So let's make the car a bit more honest. When you press the pedal, the engine doesn't answer immediately. It takes about half a second. So now the push of the engine is a second number in the state.

[boxes.2 | normal | FBS §6.4, p. 6-30]
We stay near our equilibrium, with twenty metres per second and two hundred newtons. And now comes a small trick with the names. We don't write down the speed itself. We only write down how far away we are. We put a small delta in front. Delta v is one, if you're one metre per second too fast.

[boxes.3 | plain | -]
That's how people talk anyway. In a hot shower, you don't think, I need thirty eight degrees. You think, it's a bit too cold, so a bit more. Control is almost always about the difference.

[boxes.4 | normal | -]
Now we nudge the numbers, one after the other, and we look at what happens. First, the speed. You're one metre per second too fast, and everything else is as it was. Then the air pushes with twenty newtons more. The car has one thousand kilograms. So it slows down by zero point zero two, in each second.

[boxes.5 | normal | -]
And the engine? It doesn't care about the speed. So the second number is zero. We write the two answers below each other. That's one column.

[boxes.6 | normal | -]
Second, the engine. It pushes with one newton too much. Then the car speeds up by zero point zero zero one. And the engine itself goes back to what the pedal says, quite quickly, with minus two. That's the second column.

[boxes.7 | normal | FBS §6.4, p. 6-30, Eq. (6.35)]
Put the two columns next to each other, and you have a matrix. It's called A. Each column answers one question. If I nudge this state a little, how do all the rates change? In mathematics, this is called a Jacobian matrix. You know it from the extended Kalman filter.

[boxes.8 | normal | FBS §6.4, p. 6-30, Eq. (6.35)]
Then we do the same with the input. We nudge the pedal, and we look at the rates. The speed doesn't change at first. The engine starts to follow. This column is the matrix B.

[boxes.9 | normal | FBS §6.4, p. 6-30, Eq. (6.34)]
And that's the whole model. Delta x dot equals A times delta x, plus B times delta u. A is what the system does on its own. B is what your hand can do. Every linear model in this module has this form.

[boxes.10 | question | FBS §5.3, Example 5.7, p. 5-14]
One more question. The broom has two equilibria. One is upright on your hand. Can you find the other one?

[boxes.11 | normal | FBS §5.3, Example 5.7, p. 5-14]
It's when the broom hangs down. There, nothing changes either. But if you nudge it, it comes back, and the upright broom doesn't. It's the same broom, with the same equations. But at two different points, you get two different matrices. So an A without its point is worth nothing.

[boxes.12 | key | -]
Nudge one state, write down how all the rates change, and you have one column of A. Do the same with the input, and you have B. A is the system on its own, and B is your hand.

## nudge | Small, but not too small

[nudge.1 | normal | -]
In the notebook, you'll find A and B in two ways. The first is with paper and pencil. That's exact, and you see where each number comes from. The second is to let the computer do the nudging. That's perfect for checking the first one.

[nudge.2 | normal | Shi et al. §1, p. 2, Eq. (1.2)]
The computer does exactly what we did. It calls the rule f at a point. Then it goes one small step to the side, and it calls f again. The difference, divided by the step, is the slope. The step is called h.

[nudge.3 | question | -]
So how large should h be? The smaller the better, right?

[nudge.4 | normal | -]
Let's go hiking and find out. You're on a mountain path, and you want to know how steep it is, right here. You have a watch that shows the altitude. But the watch isn't perfect. It wiggles by about one metre.

[nudge.5 | normal | -]
First try. You walk for one kilometre, and you look at the watch again. But the path went over a hill, and it's already going down again. So your answer has nothing to do with the place where you started. The step was too large.

[nudge.6 | normal | -]
Second try. You make one single step. You're ten centimetres higher now. But the watch wiggles by a metre. It may even tell you that you went down. The step was too small.

[nudge.7 | normal | TM-86382 pp. 1–2, Eqs. (2) and (3); Shi et al. §2, p. 4, Eq. (2.1)]
A computer has both problems. If the step is large, the curve bends away from the line. This error shrinks with h. It's called truncation error. And the computer's numbers wiggle too, in about the sixteenth digit. This is round-off. It's divided by h, so it grows when h gets small.

[nudge.8 | normal | -]
I tried it with the sine curve. To the right, the step gets smaller. Upwards is the error. At first, it goes down, exactly as we hoped. Then, at about ten to the minus eight, it turns around. With the smallest step in the picture, the error is thirty five times larger than with a step of zero point zero zero one.

[nudge.9 | normal | Shi et al. §3, p. 9, Eq. (3.11)]
There's a better way to step. You go one step ahead, and one step back, and you take the difference between these two. Then you divide by two h. This is the central difference. Its truncation error shrinks with the square of h. So a step ten times smaller makes it one hundred times smaller.

[nudge.10 | plain | -]
It has a best step too, but it isn't the same one. I won't tell you where it is. You'll look for it in the notebook. It only takes a few minutes, and you'll never forget it.

[nudge.11 | key | TM-86382 p. 3, Eq. (8)]
Too large, and the curve bends away. Too small, and the round-off wins. The best step is in between, where the two errors are in balance.

## modes | Calm down or fall over

[modes.1 | normal | -]
Now we have A. And I promised you that a few numbers tell the whole story. Let's take them out. We take our hand off, so there's no input. The car is five metres per second too fast. What happens now?

[modes.2 | normal | -]
The air slows it down. Each second, it loses two percent of what's left. Not two percent of five, but two percent of the rest. So it's fast at the beginning, and then it gets slower and slower. After fifty seconds, about thirty seven percent are left.

[modes.3 | normal | FBS §5.3, p. 5-12]
This curve is an exponential. We write e to the lambda t. Lambda is the number that says how fast. Here, lambda is minus zero point zero two. And there's a simple way to read it. One divided by zero point zero two is fifty. That's your fifty seconds.

[modes.4 | normal | FBS §5.3, p. 5-12]
Our car has two numbers in its state, so it also has two lambdas. The second one is minus two. That's the engine. After half a second, most of its error is gone. So the car has a slow part and a fast part. Each part is called a mode.

[modes.5 | normal | FBS §5.3, p. 5-12]
You know these lambdas already. They're the eigenvalues of A. For our car, you can read them directly, because one corner of the matrix is zero. Then they stand on the diagonal. For all other matrices, the computer finds them for you.

[modes.6 | normal | -]
How good is all this? I let the real car roll too, with the curved air. After fifty seconds, the straight model says twenty one point eight. The real one says twenty one point seven. For a model with so few numbers, I like that.

[modes.7 | question | -]
Now the important question. Both lambdas were negative. What happens if one of them is positive?

[modes.8 | normal | FBS §9.2, p. 9-4, Fig. 9.2]
Then the exponential grows. It starts very small, and you don't see it at first. Then it doubles, and doubles again. That's the broom on your hand. You put it there perfectly, and it still falls. A little bit of wind is enough, and the growing mode does the rest.

[modes.9 | normal | FBS §9.2, p. 9-4, Fig. 9.2]
And sometimes, there's an imaginary part in lambda. Don't be afraid of that word. It only means that the thing swings. The imaginary part says how fast it swings. And the real part still says if the swing gets smaller or larger. Think of a child on a swing, when nobody pushes.

[modes.10 | normal | FBS §5.3, p. 5-13, Theorem 5.1]
So we can draw a map. Left and right is the real part. Up and down is the imaginary part. Each lambda is a cross on this map. If all crosses are on the left side, everything dies out. Then the system is asymptotically stable. A single cross on the right side is enough, and it falls over.

[modes.11 | question | -]
And exactly on the line in the middle? The real part is zero. It doesn't grow, and it doesn't shrink. So is that good enough?

[modes.12 | normal | FBS §5.3, p. 5-13; §6.2, p. 6-11, Proposition 6.3]
Not really. At best, it swings forever. And it can be worse. Think of a satellite that turns very slowly, and nothing stops it. Both of its lambdas are zero. But the angle grows and grows, a bit more every minute. After an hour, the antenna points somewhere else.

[modes.13 | key | -]
Each eigenvalue of A gives you one mode of the system. A negative real part dies out, and a positive one grows. The system is only asymptotically stable if all of them are on the left side.

## clock | Time in steps

[clock.1 | normal | FBS §3.2, p. 3-14]
There's a second world, and you'll meet it very soon. A computer doesn't know time that flows. It works in steps. It reads the sensors, it calculates, it gives a command, and then it waits for the next round. Between two rounds, it's blind.

[clock.2 | normal | -]
Take a ball that you drop on the floor. After each bounce, it comes up to only half of the height. One metre, then fifty centimetres, then twenty five. We don't ask what happens in between. We only count the bounces. And in each round, we multiply by one half.

[clock.3 | normal | M&C §12.1.3, p. 436, Eq. (12.49a)]
That's a model in steps. The next state is a matrix times the state now. We call this matrix A with a small d, for discrete. After ten rounds, you've multiplied by it ten times. So here, it isn't an exponential. It's a power.

[clock.4 | question | -]
For the ball, lambda is plus one half. It's a positive number. So does the ball jump higher and higher?

[clock.5 | normal | -]
Of course not. You've seen that it calms down. One half, a quarter, an eighth. That's the trap. The same number means two different things. In flowing time, plus one half grows. In steps, one half shrinks.

[clock.6 | normal | M&C §12.1.3, p. 436]
So in steps, the question is a different one. Is the factor smaller than one? For a complex number, we take its distance from zero. So on the map, it's no longer the left side that's good. It's the inside of a circle, with the radius one.

[clock.7 | normal | M&C §12.1.3, p. 436, Example 12.1]
Can you go from one world to the other? Yes. Markley and Crassidis have a nice little example. A system has the two lambdas minus one and zero. The computer makes a step every tenth of a second. Then the two factors are zero point nine zero, and exactly one.

[clock.8 | normal | M&C §12.1.3, p. 435, Eq. (12.47a)]
Look at how that fits. The factor is e to the lambda, times the length of the step. Minus one is on the left side, and its factor is inside the circle. Zero is exactly on the line, and its factor is exactly on the circle. So the edge becomes the edge.

[clock.9 | plain | -]
If you ever see a stable system that your program calls unstable, check this first. Maybe you've taken the test from the wrong world. That's a mistake that is easy to make.

[clock.10 | key | -]
In flowing time, all real parts must be negative. In steps, all distances from zero must be less than one. So first ask which world you're in.

## scale | The kitchen scale

[scale.1 | normal | -]
So far, we took our hand off. Now we push, and we look at the answer. For this, we go to the kitchen. On the table, there's an old scale with a pointer. You put a bag of flour on it. The pointer jumps up, it swings a few times, and then it stops.

[scale.2 | normal | FBS §3.2, Example 3.1, pp. 3-11 to 3-12]
Inside, there's a spring, and a bit of friction. The push of the flour is the input. The pointer is the output. Let's take simple numbers. The mass is one, the friction is one, and the spring has four. Then the acceleration, plus the speed, plus four times the position, is the push.

[scale.3 | normal | FBS §9.1, p. 9-2; §9.2, p. 9-3]
Now comes one of the best ideas in control. We send in a special signal, an exponential, e to the s t. Why this one? Because a linear system cannot change its shape. After the start has died out, the same exponential comes out again. It's only larger or smaller.

[scale.4 | plain | -]
It's a bit like a window with coloured glass. You send in red light, and red light comes out. It may be weaker, but it's still red. So for each colour, one number is enough. How much of it comes through.

[scale.5 | normal | FBS §9.2, p. 9-4, Eq. (9.4)]
This number is called the transfer function. We write G of s. The s says which exponential you send in. And G says how much of it comes out.

[scale.6 | normal | -]
For the scale, we can find G on one line. When you take the change of an exponential, you get the same thing, times s. So the speed is s times the position. The acceleration is s times s times the position. And now it's no longer a problem with rates. It's simple school algebra.

[scale.7 | normal | -]
So s squared, plus s, plus four, all times the position, is the push. Divide, and you have it. G is one, divided by s squared plus s plus four. The whole scale is in this one small fraction.

[scale.8 | normal | FBS §9.2, p. 9-4, Eq. (9.4)]
And if you have a model with the matrices A and B, there's a formula for it. It's on the screen. You don't have to learn it by heart. In the notebook, you'll write a function that does it.

[scale.9 | question | FBS §9.5, p. 9-24]
Now look below the line. What happens if s has a value that makes the bottom zero?

[scale.10 | normal | FBS §9.5, p. 9-24]
Then you divide by zero, and G goes to infinity. Such a value is called a pole. For our scale, there are two of them. The real part is minus one half, and the imaginary parts are plus and minus one point nine four. And now calculate the eigenvalues of A. You get the same two numbers.

[scale.11 | normal | -]
That's no accident. At a pole, you get an answer without pushing. And that's exactly what a mode is. It's the motion that a system does on its own. So the poles tell you, this scale swings, and it calms down.

[scale.12 | normal | FBS §6.3, p. 6-20, Eq. (6.22)]
And there's a second value that you can read directly. Take s equals zero. That's an exponential that never changes. So it's a constant push, like the flour that stays on the scale. Put zero into G, and only the four is left. One quarter. That's where the pointer stops.

[scale.13 | key | FBS §9.5, pp. 9-23 to 9-24]
The transfer function says how much of each exponential comes out. Its poles are eigenvalues of A. And for a stable system, G at zero is the final value for a constant push of one.

## step | Reading a step

[step.1 | normal | -]
What we did with the flour has a name. We went from no push to a constant push, in one moment. That's called a step. And the answer is the step response. It's the most common test in all of control. You give a sudden order, and you watch.

[step.2 | normal | -]
Think of a satellite with a camera. You tell it to turn to a new target, now. You cannot take the picture while it's still swinging. So the customer doesn't ask for your eigenvalues. The customer asks, how long do I have to wait? For this, we need three words.

[step.3 | normal | FBS §6.3, p. 6-21, Fig. 6.9]
The first is rise time. How long does it take to get there for the first time? We don't start at zero, and we don't wait for the end. We measure from ten percent to ninety percent of the final value. For our scale, that's about six tenths of a second.

[step.4 | question | -]
So can you read the scale after one second?

[step.5 | normal | -]
Better not. After about one second, the pointer goes past the right value. But it doesn't stop there. It goes on, and it shows you too much flour. Then it comes back, and it shows you too little.

[step.6 | normal | FBS §6.3, p. 6-21, Fig. 6.9]
That gives us the second word, overshoot. How far does it go above the final value? We say it in percent of the final value. On a scale, it doesn't hurt anybody. But when a robot arm stops in front of a window, you really want to know it.

[step.7 | normal | FBS §6.3, p. 6-21, Fig. 6.9]
The third word is settling time. We draw a narrow band around the final value, two percent up and two percent down. And we ask, from when on does the pointer stay inside? Our scale needs about seven seconds. That's more than ten times longer than the rise.

[step.8 | plain | -]
And be careful with one word. It must stay inside. The pointer goes through the band many times before that. If your program stops at the first time, it's wrong. You'll write this program yourself, so remember the pointer.

[step.9 | key | -]
Rise time says how fast it gets there. Overshoot says how far it goes past. And settling time says when it stays. You can read all three from one curve.

## dials | Two dials

[dials.1 | normal | -]
Our scale has a mass, a spring and some friction. A car on its springs has the same three. So does a heavy door with a door closer. They all have the same kind of equation. So it's a good idea to learn it once, and then you know all of them.

[dials.2 | normal | FBS §7.3, p. 7-17, Eq. (7.22)]
Engineers write it with two numbers. The first is omega n, the natural frequency. That's how fast it would swing without any friction. The second is zeta, the damping ratio. That's how much friction there is, compared with the swinging.

[dials.3 | normal | -]
Let's find them for our scale. In the standard form, the last number is omega n squared. We have four there, so omega n is two. The number in the middle is two times zeta times omega n. We have one there. So zeta is one quarter. That's not much damping.

[dials.4 | normal | FBS §7.3, p. 7-18]
Now take the door. If zeta is zero, there's no friction at all. The door swings back and forth, forever. If zeta is small, it still swings a few times. If zeta is one, it doesn't swing anymore. It simply closes. And if zeta is even larger, it creeps, and you stand there and wait.

[dials.5 | question | -]
Now leave zeta alone, and make omega n twice as large. Does the pointer go further past the final value?

[dials.6 | normal | FBS §7.3]
No. The curve looks exactly the same. It only happens in half the time. It's like a film that you play at double speed. The story doesn't change. So omega n is the speed, and zeta is the shape.

[dials.7 | normal | FBS §7.3]
That means that the overshoot depends only on zeta. There's a short formula for it, and it's beautiful. But I won't show it to you. It's one of your two derivations in this lesson. You have everything that you need.

[dials.8 | normal | FBS §7.3, p. 7-18; p. 7-21]
You can see both dials on our map, too. The distance of the poles from the centre is omega n. And zeta is the angle. If the poles are close to the vertical line, there's little damping. If they come down to the horizontal line, there's more. So with a little practice, you look at the crosses, and you see the curve.

[dials.9 | normal | FBS §7.3]
There's also a quick rule for the settling time. It's about four, divided by zeta times omega n. For our scale, that's four divided by one half. Eight seconds. And we measured seven. So the rule is good for a first guess, and no more than that.

[dials.10 | normal | FBS §7.3, p. 7-21]
And what about systems with more than two poles? Very often, the ones closest to the vertical line decide. Remember our car. The engine was done after a second, and after that, you only saw the slow part. Still, for a real system, don't trust the rule. Measure the curve.

[dials.11 | key | -]
Zeta sets the shape, and omega n sets the speed. The overshoot depends only on zeta. Rules help you to guess, but the curve itself decides.

## recap | What stays

[recap.1 | normal | -]
Let's put the broom away, and look at what we have. You had a curved model, and you took the line that touches it at the equilibrium. That gave you A and B. And you know that the line only lives near its point.

[recap.2 | normal | -]
Then you took the eigenvalues of A. In flowing time, they must be on the left side. In steps, they must be inside the circle. And if you let the computer find A, the step must be small, but not too small.

[recap.3 | normal | -]
Then you pushed. The transfer function tells you what comes out. Its poles are the same numbers again. And with a step, you see how fast, how far past, and how long until it stays.

[recap.4 | plain | -]
Now it's your turn. In the notebook, there's a cart with a stick on top. That's your broom, on wheels. You'll find its A and its B, first on paper, and then with the computer. And then you'll see for yourself which number makes it fall.

[recap.5 | plain | -]
But we still haven't saved the broom. We only know that it falls. In the next lecture, we close the loop. We look at the error, and we push against it. It's a very old idea, with only three letters, and it runs in almost every machine around you. See you there.
