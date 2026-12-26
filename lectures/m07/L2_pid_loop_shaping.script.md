# m07.L2 PID and loop shaping

## open | Opening

[open.1 | normal | -]
You're in a hotel, and you want to take a shower. You turn on the water, and it's cold. So you turn the tap towards hot. Nothing happens. You turn it further. Still cold. You turn it all the way. And then the hot water arrives, and you jump out of the shower.

[open.2 | normal | -]
So you turn it back to cold. Quite a lot. And ten seconds later, you're standing in ice water. Hot, cold, hot, cold. Everybody has done this. And you've done nothing stupid. You looked at the error, and you corrected it. But the answer came too late, and you pushed too hard.

[open.3 | normal | -]
In the last lecture, we only watched a system. We found out if it calms down on its own, or falls over. Now we take the tap in our hand. We measure, we compare, and we correct, again and again. That's called feedback.

[open.4 | normal | FBS §11, p. 11-1]
And there's one recipe for it that runs almost everywhere. In refineries and paper mills, somebody counted more than eleven thousand controllers. Ninety seven percent of them used this recipe. It has three letters. P, I, D.

[open.5 | question | -]
The recipe fits on one line. But the shower shows that feedback can also make things worse. So how do you know that your loop will calm down? And how far away are you from the ice water?

[open.6 | key | -]
After this lecture, you know what P, I and D do, and you know three traps between the textbook and the real machine. You can say how far a loop is from trouble, with a few numbers. And you know what happens when a computer does the job in steps.

## loop | Around the loop

[loop.1 | normal | -]
Let's go back to our car. It should drive at twenty metres per second, and a computer holds the pedal. That's called cruise control. Let's follow the signal once around.

[loop.2 | normal | FBS §11.1, p. 11-2]
The driver gives a target. We call it r, for reference. The speedometer tells us the real speed, y. The computer takes r minus y. That's the error, e. If e is positive, we're too slow.

[loop.3 | normal | -]
The error goes into the controller, C. It decides what to do, and that's the push, u. The push goes into the car. We call the car the plant, G. That word sounds strange, but it comes from factories. The plant is the thing that you control.

[loop.4 | normal | -]
And out of the car comes the new speed. It goes back to the start, and it's compared again. So it's a circle. That's why we call it a loop. And look at the minus sign. If we're too fast, the push gets smaller. The loop always works against the error.

[loop.5 | plain | -]
That small minus is the most important sign in this whole module. Turn it into a plus, and the car gets faster because it's too fast. I promise you, one day you'll have this mistake in your code. It's easy to see. The first test runs away at once.

[loop.6 | normal | FBS §10.1, p. 10-2]
One more letter. If you go once around, you go through the controller and through the plant. So you multiply the two. C times G is called L, the loop transfer function. Almost everything in this lecture is a question about L.

[loop.7 | key | -]
Measure, compare, push, and again. The error is the target minus the measurement. And once around the loop, that's L, the controller times the plant.

## letters | Three letters

[letters.1 | normal | FBS §11.1, p. 11-1]
Now the three letters. P stands for proportional. It looks at the error now. If you're one metre per second too slow, it gives some push. If you're two too slow, it gives twice as much. The factor is called k p.

[letters.2 | normal | -]
Let's try it. Our car comes to a hill. It's not steep, three degrees. But the hill pulls the car back with more than five hundred newtons. We take five hundred newtons of push for each metre per second of error. What does the car do?

[letters.3 | normal | -]
It gets slower, and then it holds. But it holds at nineteen. Not at twenty. It never comes back. And if you think about it, it cannot. At twenty, the error would be zero, and then P gives nothing. But the hill still pulls. So P needs a small error, just to do its work.

[letters.4 | question | -]
You could make k p larger. With twice as much, half of the error is left. But it never becomes zero. So what's missing?

[letters.5 | normal | FBS §11.1, p. 11-1]
Memory. That's the second letter, I, for integral. It adds up all the errors of the past. As long as the car is too slow, the sum grows, and so the push grows. It only stops growing when the error is zero.

[letters.6 | normal | -]
Now the car dips to about nineteen point two. Then it climbs back, and it stays at exactly twenty. And look at I. It has found out how hard the hill pulls, all by itself. About five hundred and thirteen newtons. Nobody told it about the hill.

[letters.7 | normal | FBS §11.1, p. 11-1]
And the third letter? D stands for derivative. It looks at how fast the error is changing. So it looks a little bit into the future. When you come to a red light, you don't brake at the line. You see how fast it comes closer, and you ease off early. That's D.

[letters.8 | normal | -]
You really need it for a satellite. It should turn a camera to a target, and nothing slows it down. With P alone, it behaves like a mass on a spring. It arrives with full speed, it goes past, it comes back, and so on, forever.

[letters.9 | normal | -]
Now add D. As long as it turns, D pushes against the turning. It works like friction. So the satellite comes in, and it slows down, and it stops. In the words of the last lecture, D moves the poles to the left.

[letters.10 | normal | FBS §11.1, p. 11-2, Eq. (11.1)]
Put the three together, and you have the whole recipe. The push is k p times the error, plus k i times the sum of the errors, plus k d times the change of the error. That's PID.

[letters.11 | key | -]
P looks at now. I remembers the past, and it takes away the last error. D looks at what comes next, and it calms the motion.

## noise | Two problems with D

[noise.1 | normal | -]
On paper, we're finished. In a real machine, the trouble starts now. Let's begin with D, because it has two bad habits.

[noise.2 | normal | FBS §11.5, p. 11-19]
The first one is noise. No speedometer is perfect. Let's say it shakes by one tenth of a metre per second, ten times in each second. You'd never notice it. For P, that's a push of fifty newtons, up and down. Nothing.

[noise.3 | question | -]
And for D? It doesn't ask how large the shaking is. It asks how fast it changes. What do you think, is that more or less than for P?

[noise.4 | normal | -]
Much more. With a k d of five hundred, it's more than three thousand newtons, up and down, ten times in a second. That doesn't help the car at all, and it's bad for the engine. The faster the noise, the louder D shouts.

[noise.5 | normal | FBS §11.5, p. 11-19]
So the D part gets a pair of soft gloves. Before it looks at the signal, a small filter smooths the fast shaking. Slow changes pass, and fast ones don't get any larger from a certain point on. In our example, only two hundred and fifty newtons are left.

[noise.6 | normal | FBS §11.5, p. 11-19]
The filter has a time constant, tau d. A usual choice is to take k d divided by k p, and to divide that by a number between five and twenty. A small number means more smoothing, but D also answers later. Nothing is free.

[noise.7 | normal | FBS §11.5, p. 11-20]
The second bad habit is the kick. The driver presses a button, and the target jumps from twenty to twenty one. For D, that's a jump in the error. An infinitely fast change. So it hits the pedal like a hammer. Even with the filter, the first push is six times as large as with P alone.

[noise.8 | normal | FBS §11.5, p. 11-20, Eq. (11.15)]
The cure is simple. D doesn't look at the error. It looks at the measurement only, with a minus in front. The real speed cannot jump, so there's no kick. And against wind, hills and noise, the loop works exactly as before.

[noise.9 | key | -]
D makes noise louder, so give it a filter. And D kicks when the target jumps, so let it look at the measurement, and not at the error.

## windup | The memory that never forgets

[windup.1 | normal | FBS §11.4, p. 11-15]
The next trap is the letter I. And this one is nasty, because everything works well in the tests. Then one day, the machine comes to a limit. Every motor has one. A pedal cannot go further down than to the floor.

[windup.2 | normal | FBS §11.4, pp. 11-15 to 11-16, Example 11.5]
Take our car again. Now the hill is steep, six degrees, and it takes one minute to climb it. The engine gives everything it has, one thousand two hundred newtons. That isn't quite enough. So the car gets slower, and it stays too slow.

[windup.3 | question | -]
The pedal is on the floor. There's nothing more to give. But the letter I doesn't know that. What does it do in this minute?

[windup.4 | normal | -]
It keeps adding. The car is too slow, so more. Still too slow, so even more. It asks for two thousand newtons, three thousand, four thousand. Nobody can deliver that, but the sum keeps growing. This is called windup. It's like a rubber band that gets longer and longer.

[windup.5 | normal | -]
Then you reach the top, and the road is flat again. The car should ease off now. But I still has this huge sum. So the pedal stays on the floor for seven more seconds. The car shoots up to more than twenty six metres per second. That's a speeding ticket.

[windup.6 | normal | FBS §11.4, p. 11-16]
How do you prevent it? You tell the memory the truth. The controller asks for something, and the pedal gives something. If the two aren't the same, you know that you're at the limit. Then you use this difference to push the sum back. That's called back calculation.

[windup.7 | normal | FBS §11.4, p. 11-16]
With that, the sum stays close to what the engine can really do. As soon as the car is fast enough, the pedal comes up. In our simulation, the speed goes to about twenty point seven. And then it's back at twenty.

[windup.8 | normal | FBS §11.4, Exercise 11.11, p. 11-26]
There's a second way, and it's even simpler. When a certain condition is true, you just stop adding. In your notebook, you'll do that when the pedal is on the floor, and the error wants to push it even further down.

[windup.9 | plain | -]
Think of a satellite with small wheels, and you ask it to turn very far. The wheels are at their limit for minutes. Without this protection, it would swing past the target again and again. So whenever there's an I, there must be an answer to windup.

[windup.10 | key | -]
Every actuator has a limit. At the limit, the integral keeps growing, and later you pay for it. So tell the integral what the actuator really did, or stop adding.

## shape | Slow things and fast things

[shape.1 | normal | -]
Now we know the parts. Let's step back, and look at the whole loop. We ask two questions. How well does it follow the target? And how much of the noise gets through?

[shape.2 | normal | FBS §6.3, p. 6-23]
We need waves for that. Send a slow, smooth wave into a linear system, and wait a moment. The same wave comes out. It has the same speed, but another height, and it comes a bit late. That's our coloured glass from the last lecture. So we can ask our question for each speed of the wave.

[shape.3 | normal | FBS §12.1, p. 12-3, Eq. (12.2)]
How much of the target's wave is left as an error? The answer is called S, the sensitivity. It's one, divided by one plus L. If L is large, S is small. So a strong loop follows well.

[shape.4 | normal | FBS §12.3, p. 12-14]
Let's put in a number. If L is one hundred, about one percent of the error is left. So you'd say, make L as large as you can, everywhere. Right?

[shape.5 | normal | FBS §12.1, p. 12-3, Eq. (12.2); p. 12-4]
Now ask the other question. How much of the sensor's noise gets into the real motion? That's T. It's L, divided by one plus L. If L is large, T is almost one. So the car follows the target, but it also follows every wrong number of the speedometer.

[shape.6 | question | FBS §12.1, p. 12-4]
And here's the bad news. Add S and T, and you always get one. So you cannot make both small. If you win on one side, you lose on the other. Is there a way out?

[shape.7 | normal | FBS §12.3, p. 12-14]
Yes, because the two come at different speeds. The things that you want to follow are slow. A hill, the wind, a new target. The noise is fast. So we make L large for slow waves, and small for fast ones. We pay on each side only where it doesn't hurt.

[shape.8 | normal | FBS §12.3, p. 12-14]
Draw it, and you get a slope. High on the left, low on the right. This is called loop shaping. Somewhere on the way, L goes through one. That place is the gain crossover. To the left of it, the loop works. To the right of it, the loop has given up. So this place tells you how fast your system is.

[shape.9 | key | -]
S is what's left of the error, and T is what follows the target and the noise. Together, they're always one. So make L large for slow things, and small for fast things.

## minus | The dangerous point

[minus.1 | normal | -]
Now back to the shower. Why did it go hot, cold, hot, cold? Because the answer came late. So in the middle of the slope, where L goes through one, it's not enough to look at the height. We have to look at the delay, too.

[minus.2 | normal | -]
How do we measure the delay of a wave? As an angle. One full wave is three hundred and sixty degrees. If the answer comes half a wave late, that's one hundred and eighty degrees. And then, up becomes down.

[minus.3 | question | FBS §10.1, p. 10-2]
Now think of our small minus sign. It turns the wave around as well. So what happens if the loop is half a wave late, and then the minus turns it around again?

[minus.4 | normal | FBS §10.1, p. 10-2, Eq. (10.1)]
Then the two cancel. The wave comes back exactly as you sent it. The correction pushes in the wrong moment, and it makes the error larger. And if the wave comes back with the same height, it goes round and round forever. You have built a machine that shakes.

[minus.5 | normal | FBS §10.1, p. 10-2, Eq. (10.1)]
In numbers, that's one single point. Half a wave late, with the same height. That's minus one. So the danger has an address. If L is minus one, then one plus L is zero, and you divide by zero.

[minus.6 | normal | FBS §10.3, pp. 10-14 to 10-15]
So we make a picture. For each speed of the wave, L has a height and an angle. That's one dot. Do it for all speeds, and the dots make a curve. This is called the Nyquist plot. And our only question is, how close does this curve come to minus one?

[minus.7 | normal | FBS §10.3, p. 10-15, Eq. (10.5)]
There are three ways to measure that. First, we look where the curve crosses the axis on the left. There, the wave is half a wave late. In this example, the height there is about a quarter. So you could make the controller four times stronger, and only then you hit minus one. This factor is the gain margin.

[minus.8 | normal | FBS §10.3, p. 10-15, Eq. (10.6)]
Second, we look where the height is exactly one. It's not half a wave late yet. In our example, there are fifty four degrees left. So the answer could come fifty four degrees later. This is the phase margin.

[minus.9 | question | FBS §10.3, p. 10-15]
Now somebody wants a faster system, and doubles the gain. What happens to the picture?

[minus.10 | normal | FBS §10.3, p. 10-15]
Every dot moves away from the centre, twice as far. So the curve comes closer to minus one. The gain margin goes from four point three to two point one. And of the fifty four degrees, only twenty five are left. It's still stable. But it's the hotel shower, and it will swing for a long time.

[minus.11 | normal | FBS §10.3, p. 10-17]
How much is enough? The book has a simple recommendation. A phase margin between thirty and sixty degrees. And a gain margin between two and five. These are reserves, for all the things that you didn't put into your model.

[minus.12 | key | -]
A delay of half a wave, with the same height, that's minus one. The margins tell you how far your loop is away from this point.

## near | One number for both

[near.1 | normal | -]
Two margins, then. If both of them are good, are you safe? Usually, yes. But not always.

[near.2 | normal | FBS §10.3, Example 10.8, pp. 10-16 to 10-17]
The book shows an example with a phase margin of seventy degrees. And its curve never crosses the axis on the left, so the gain margin has no limit at all. That sounds perfect. But if you give this system a step, it rings for a very long time.

[near.3 | normal | FBS §10.3, Example 10.8, pp. 10-16 to 10-17]
Look at the curve. Where we measure the margins, it's far away from minus one. But in between, it makes a small loop, and it comes quite close. Imagine that you check the distance to a wall at the front and at the back of your car. And then you scratch it in the middle.

[near.4 | normal | FBS §10.3, pp. 10-14 to 10-16]
So the third way is the honest one. Take the shortest distance between the curve and minus one, wherever it is. And you already know this number. The distance is one plus L. And S is one divided by it. So where the curve is closest, S has its peak.

[near.5 | normal | FBS §10.3, pp. 10-16 to 10-17, Eq. (10.7)]
This peak is called M s, the sensitivity peak. Keep it below two, and you get something for free. The gain margin is at least two, and the phase margin is at least twenty nine degrees. So one number takes care of both.

[near.6 | plain | -]
You might think, a peak of two, is that bad? It means that at this one speed, the loop makes the error twice as large. Without control, you'd be better off there. Almost every loop has a zone like this. Your job is to keep it small.

[near.7 | key | -]
Two margins measure at two places. The sensitivity peak looks everywhere. It's one divided by the shortest distance to minus one.

## steps | The computer takes over

[steps.1 | normal | FBS §11.5, p. 11-22]
So far, our controller worked all the time, without a break. A computer cannot do that. It wakes up, it reads the sensor, it calculates, and it sends the push. Then it sleeps until the next round. And until then, the push stays as it was.

[steps.2 | normal | -]
So you have to turn your controller into steps. The sum is easy to imagine. You take the area under a curve, and you cut it into stripes. But how high is each stripe? There are three popular answers.

[steps.3 | normal | Chen et al. §II-A, p. 2, Eq. (7)]
You can take the height at the beginning of each stripe. That's called forward Euler. You can take the height at the end. That's backward Euler. Or you take a straight line between the two. That's the Tustin method. In the notebook, you'll find a small formula for each of them.

[steps.4 | question | -]
They look almost the same, and for small stripes, they are. So why should you care which one you take?

[steps.5 | normal | -]
Because one of them can blow up. Take something fast that dies out, with a pole at minus thirty. It's perfectly stable. Now do it with forward Euler, with a step of one tenth of a second. The factor for each step is one, minus thirty times one tenth. That's minus two.

[steps.6 | normal | -]
You remember the circle from the last lecture. In steps, the factor must be inside. Minus two is outside. So in each round, the value gets twice as large, and it changes its sign. The real thing dies out, and your program explodes. The step was too long for it.

[steps.7 | normal | Chen et al. §II-B, pp. 3–4, Eqs. (14) and (15)]
What about the other two? Look at our map. The whole left side is stable. Backward Euler puts all of it into a small disc, inside the circle. So it's always stable. Tustin fills the circle exactly. Stable stays stable, and unstable stays unstable.

[steps.8 | normal | Chen et al. §II-C, p. 4, Eqs. (16) and (19)]
The Tustin method is a good friend. But it has one habit that you should know. It bends the frequencies. Slow waves are fine. But very fast ones end up in the wrong place. If one frequency is important to you, you can correct it. That's called pre-warping.

[steps.9 | normal | FBS §6.3, p. 6-27, Eqs. (6.27) and (6.28)]
And for the plant, there's an exact way. Our push stays constant during each step. So nothing is unknown, and you can calculate the next state exactly, with the exponential of the matrix A. You've met it in module five. This is called the zero order hold.

[steps.10 | key | -]
Forward Euler is simple, but it can turn a stable thing into an unstable one. Backward Euler and Tustin cannot. And for a push that stays constant, there's an exact answer.

## price | What the steps cost

[price.1 | normal | -]
Let's put the last two ideas together. A computer holds its push until the next round. So the push is always a bit old. And what does old mean for a loop? It's the hotel shower again. A late answer costs phase margin.

[price.2 | normal | NTRS 19760023114, §1.1, pp. 2–3]
In the nineteen seventies, researchers studied this for NASA. They took the autopilot of a jet with four engines. It was an analog machine, without any steps. And they asked, what happens if we replace it by a computer?

[price.3 | normal | NTRS 19760023114, Tables 1.1 and 1.2, p. 13]
With one hundred rounds per second, almost nothing changed. But with ten rounds per second, the phase margin went from twenty seven down to twenty one degrees. And the overshoot went from twenty seven up to forty one percent. The same controller, with the same numbers. It only got slower eyes.

[price.4 | normal | NTRS 19760023114, §1.0, p. 2]
Their advice is still good today. First decide how much phase margin you can afford to lose. From that, you get the speed of your computer. And not the other way around.

[price.5 | plain | -]
So never test only the smooth version of your controller. Put in the steps, put in the time that the computer needs to think, and then measure the margins again. That's the loop that will really fly.

[price.6 | key | -]
A computer always answers a bit late. That costs phase margin. So check the margins with the steps and the delays inside.

## recap | What stays

[recap.1 | normal | -]
Let's go once around the loop again. You measure, you compare, and you push. P does it for now. The I part does it for the past. And D does it for the future.

[recap.2 | normal | -]
You know three traps. D makes noise louder, so it gets a filter. D kicks when the target jumps, so it only looks at the measurement. And I keeps adding at the limit, so somebody must stop it.

[recap.3 | normal | -]
Then you looked at the whole loop. L is large for slow things, and small for fast things. In between, stay away from minus one. And if you want only one number, take the peak of S.

[recap.4 | plain | -]
Now it's your turn. In the notebook, you write your own PID, with all of these protections. You turn it into steps, and you measure its margins. And next time you're in a hotel, you know what to do. Turn the tap just a bit, and wait.

[recap.5 | plain | -]
There's one thing that we've ignored. Our car had one number to control, and one pedal. But the broom has an angle, and a speed, and a hand that shouldn't run away. Do we need a PID for each of them? In the next lecture, we take all states at once. See you there.
