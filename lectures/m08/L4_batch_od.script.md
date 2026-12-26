# m08.L4 Batch orbit determination

## open | Ten measurements, or fifty

[open.1 | normal | Vallado §10.4, Example 10-4, pp. 769–771]
In January nineteen ninety five, a satellite with the name GEOS Three flies over Hawaii. A station on the ground follows it and measures. You take ten of these measurements, and you calculate the orbit. The result comes with an uncertainty, about four hundred and seventy metres.

[open.2 | normal | Vallado §10.4, Example 10-4, p. 772]
In a real experiment with the same satellite, one station took thirty to fifty measurements in every pass. The models behind the calculation were more precise as well. And the accuracy was about ten metres.

[open.3 | question | -]
Where does this come from? No single measurement got better. There were just more of them, and somebody used them well. How can you squeeze ten metres out of a pile of numbers, when every one of them is wrong?

[open.4 | normal | -]
That's the big idea of today. You take all measurements together, and you ask one question. Which orbit explains all of them best? This isn't new for you. It's least squares, from Module five. Only this time, the thing that we look for is an orbit.

[open.5 | key | -]
By the end of this lecture, you'll know what a ground station measures, and how you predict it. You'll know how a small error at the start grows along the orbit. You'll know how all measurements vote on one start. You'll know why we have to do it several times. And you'll know when you can trust the result.

## car | A car on a long road

[car.1 | normal | -]
Before we fly, we drive. Imagine a long, straight road, and a car that goes with constant speed. You stand at the side with a laser, and every five seconds, you measure how far away the car is. Your laser isn't very good. Its error is typically six metres.

[car.2 | normal | -]
You don't know where the car was when you started your clock, and you don't know its speed. These are two unknown numbers. If you know them, you know everything. You can say where the car is at any time.

[car.3 | question | -]
You have thirteen measurements after one minute. Two unknown numbers, so two measurements should be enough. Why don't we just take the first two, and throw the other eleven away?

[car.4 | normal | -]
Let's try it. In my example, the first two measurements give a speed of twenty six point three metres per second. The truth is twenty five. That doesn't look bad. But after one minute, the car is already seventy six metres away from the place that you've calculated.

[car.5 | normal | Vallado §10.2, p. 734]
Now we take all thirteen, and we look for the one straight line that fits best. The errors go up and down, and they mostly cancel out. Now, the speed is wrong by only one tenth of a metre per second. And after one minute, we're wrong by four metres.

[car.6 | normal | -]
There's one more thing to see here. Each measurement tells you something about the start, even the last one. If the car had started one metre further away, the last measurement would be one metre larger. And if the car had been one metre per second faster, the last one would be sixty metres larger.

[car.7 | question | -]
So here's a riddle. Somebody guessed, the car starts at zero, and drives with twenty metres per second. Compared to this guess, the first measurement is thirty metres too large. The last one is about three hundred and twenty metres too large. What was wrong with the guess, the place or the speed?

[car.8 | normal | -]
Both. At the start, the clock shows zero, so the speed cannot be guilty yet. The thirty metres come from the place. But then the difference grows, about five metres in every second. That's the speed. So the pattern of the differences tells you how to repair the guess.

[car.9 | plain | -]
Keep this picture in mind. You have a guess, you look at the differences, and you ask which small change at the start would explain them. An orbit isn't a straight line, and it has six unknown numbers, not two. But the plan is exactly the same.

## see | What a station sees

[see.1 | normal | -]
Now to the satellite. In our example, it flies five hundred kilometres high, and one round takes a bit less than ninety five minutes. On the ground, there's one single station. For twelve hours, it measures whenever the satellite is high enough above the horizon.

[see.2 | normal | -]
What do you think, how often does it see the satellite? In twelve hours, there are six passes. The longest ones take seven minutes, and the short ones only three. So most of the time, the station sees nothing at all. We measure every thirty seconds, and at the end, we have seventy five moments.

[see.3 | normal | Vallado §4.4, Algorithm 26, p. 260]
In every one of these moments, the station measures two things. The first one is the range, that's just the distance between the station and the satellite. We write it as rho. You know this letter from the last lecture.

[see.4 | normal | Vallado §4.4, Algorithm 26, p. 260]
How do you calculate it? You take the arrow r, from the centre of the Earth to the satellite. And you take away the arrow capital R, from the centre of the Earth to the station. What's left is an arrow from the station to the satellite. Its length is the range.

[see.5 | question | -]
The second one is the range rate. That's how fast the distance changes. A satellite flies with more than seven kilometres per second. So is that what the station measures?

[see.6 | normal | Vallado §4.4, Algorithm 26, p. 260]
No, only a part of it. Think of an ambulance that drives past you. When it comes straight towards you, the distance gets smaller quickly. In the moment when it's right next to you, it's still just as fast. But for a short moment, the distance doesn't change at all.

[see.7 | normal | Vallado §4.4, Algorithm 26, p. 260]
So the range rate is only the part of the velocity that points along the line of sight. That's a dot product, divided by the range. And watch out, it's the velocity compared to the station. So you have to take away the velocity of the station first.

[see.8 | normal | Vallado §6.4, Eq. (6-14), p. 339]
Does the station have a velocity? It does. It's fixed to the ground, but the ground turns with the Earth. The velocity is omega cross capital R. For our station, that's more than three hundred metres per second. If you forget it, your orbit will never fit.

[see.9 | normal | -]
Here's one pass from our example. The range starts at more than sixteen hundred kilometres, it goes down to about six hundred, and up again. The range rate starts at minus six and a half kilometres per second. It goes through zero, and it ends at plus six point four.

[see.10 | question | -]
Look at the two curves. In which moment does the range rate go through zero, and why just there?

[see.11 | normal | -]
In the moment when the range is smallest. Before that, the satellite comes closer, so the rate is negative. After that, it flies away, and the rate is positive. In between, it has to be zero. It's a simple test for your code, and it costs you nothing.

[see.12 | normal | Vallado §4.2.1, p. 246; §10.8.5–10.8.6, pp. 827–828]
A real station has more trouble. The air slows the signal down. The device may always show a few metres too much. And perhaps nobody knows exactly where the station stands. We leave all of that out here. Our only trouble is noise, ten metres in the range, and five centimetres per second in the range rate.

[see.13 | key | -]
So, two numbers in every moment, the range and the range rate. If you have an orbit, you can predict both. And the measurement minus the prediction is what we work with.

## tiny | A small error at the start

[tiny.1 | normal | -]
With the car, it was easy to see what a small change at the start does later. How is it with a satellite? Let's just try it. We take our orbit, and then a second one. At the start, the second satellite sits only a hundred metres further outside. The velocity is the same.

[tiny.2 | question | -]
Now we let both of them fly one round. How far are they apart, when they come back? Still a hundred metres, or something else? Take a guess.

[tiny.3 | normal | -]
One thousand eight hundred and eighty eight metres. That's nearly nineteen times more, after one single round. So a small error at the start doesn't stay small. And that's bad news and good news at the same time.

[tiny.4 | normal | -]
The bad news is clear. If your start is a little bit wrong, your prediction gets wrong very soon. But turn it around. If a tiny change at the start makes such a big difference later, then a late measurement tells you a lot about the start. Just like the last measurement of the car.

[tiny.5 | normal | Vallado §10.6, Eqs. (10-23) and (10-26), p. 779]
We need a tool that carries small changes from the start to a later time. We call the small change at the start delta x zero. It has six numbers, three for the place, and three for the velocity. And the change at a later time is a matrix, times delta x zero.

[tiny.6 | normal | Vallado §10.6, Eq. (10-26), p. 779]
This matrix has the name state transition matrix, and we write it as a big Phi. You can read it like a table with six rows and six columns. Each entry answers one question. If I change this number at the start, how much does that number change later?

[tiny.7 | question | -]
But this is a straight rule for a world that's bent. If we double the change at the start, the matrix says that the gap later is doubled as well. Is that really true for an orbit?

[tiny.8 | normal | -]
We can test it. With a hundred metres at the start, the matrix is wrong by twenty six centimetres after one round. With one kilometre, it's wrong by twenty six metres. And with ten kilometres, by two point six kilometres. So for ten times the change, you get a hundred times the error.

[tiny.9 | normal | Vallado §10.6, pp. 779–780]
So the matrix is excellent for small changes, and poor for large ones. Remember that, we'll need it soon.

[tiny.10 | normal | Vallado §10.6, Eqs. (10-25) and (10-27), pp. 779–780]
Where do we get this matrix from? At the start, it's easy. No time has passed, so nothing has changed. That's the identity matrix. And then it grows along the orbit, by its own equation of motion. Phi dot is A times Phi.

[tiny.11 | normal | Vallado §10.7, p. 805]
And what's A? It says how the motion reacts to a small change, right now, at this place. It has four blocks. A change of the velocity changes how the place moves. That's the identity block at the top right. And a change of the place changes the gravity. That's the block with the name G, at the bottom left.

[tiny.12 | normal | -]
G is the gravity gradient. If you move a little bit, gravity gets a little bit stronger or weaker, and its direction turns a little. You'll derive one element of it on paper. That's your derivation, D five.

[tiny.13 | normal | Vallado §10.6, p. 780]
So now you let two things run together. The six equations of the orbit, and the thirty six numbers of the matrix. That's forty two equations, in one single run. Why you should do it together is one of the questions at the end of the lesson.

[tiny.14 | question | -]
Forty two equations, and one wrong sign somewhere. The result will still look like a matrix full of numbers. How would you ever find out that it's wrong?

[tiny.15 | normal | Vallado §10.4.1, p. 763]
There are two good tests. The first one is what we've just done. Nudge the start a little, fly the real orbit, and compare. You do that for all six numbers. Choose the nudge with care. If it's too large, the world is bent. If it's too small, you only measure the rounding errors of the computer.

[tiny.16 | normal | Cunningham, Margolis and Woffinden, AAS 26-795, Eqs. (9)–(11), p. 4]
The second test is beautiful. Imagine a small cloud of possible starts. While it flies, it gets longer and thinner, like dough that you roll out. But there's never more dough, and never less. In numbers, the determinant of Phi is always one. In our example, it's one to ten decimal places.

[tiny.17 | key | -]
Phi carries a small change at the start to any later time. It only works for small changes. Test it with a nudge, and test that the determinant is one.

## vote | Every measurement gets a vote

[vote.1 | normal | -]
Now we put it together. We've got a guess for the start, for example from the methods of the last lecture. We let this guess fly, and we predict every measurement. Then we compare. The measurement minus the prediction, that's the residual. We call it y.

[vote.2 | normal | Vallado §10.4.1, p. 762]
Each residual asks the same question. Which small change at the start would explain me? To answer it, we go two steps. The first step we know already. Phi carries the change from the start to the moment of the measurement.

[vote.3 | normal | Vallado §10.4.1, Eq. (10-16), p. 763]
The second step goes from the state to the measurement. If the satellite is a bit further to the left right now, how much do range and range rate change? That's another small matrix, with two rows and six columns. We call it H with a wave on top. One of its elements is your derivation, D six.

[vote.4 | normal | Vallado §10.4.1, Eq. (10-16), p. 763]
Now multiply the two. H, with the wave, times Phi. The result is H, without the wave. It goes the whole way in one step, from a change at the start to a change in this measurement. For the car, that was so easy that we did it in our heads. One metre for the place, and sixty metres for the speed.

[vote.5 | question | -]
Now look at this. The first residual is one metre in the range. The second one is one metre per second in the range rate. Which one should worry you more?

[vote.6 | normal | Vallado §10.4, p. 771]
You cannot say that before you've looked at the noise. In the range, ten metres are normal. So one metre is nothing. In the range rate, five centimetres per second are normal. So one metre per second is twenty times more than normal. That one is loud.

[vote.7 | normal | Vallado §10.3, Eq. (10-14), p. 757]
So we never count in metres. We divide each residual by its normal noise. In the matrices, this is the weight, W, and it's the inverse of the noise covariance. A good measurement gets a loud voice, and a poor one gets a quiet voice. You know that from Module five.

[vote.8 | normal | Vallado §10.3, p. 756]
And what do we want? We square these numbers, and we add them all up. Then we look for the change at the start that makes this sum as small as possible. That's least squares.

[vote.9 | normal | Vallado §10.3, Eq. (10-14), p. 757]
Here's the equation that comes out. On the right side, there's a sum over all measurements. H transposed, times W, times y. Here, every measurement gives its vote. It says in which direction we should change the start, and how much.

[vote.10 | normal | Vallado §10.3, Eq. (10-14), p. 757]
On the left side, there's a second sum, H transposed, times W, times H. We call it capital Lambda, the information matrix. There's no residual in it. It only counts how much you've learned about each direction of the start.

[vote.11 | normal | -]
And look how small it stays. We have seventy five moments, and two numbers in each one. That's a hundred and fifty measurements. But Lambda has only six rows and six columns, because we look for six numbers. You go through the data once, you add everything up, and you solve six equations.

[vote.12 | plain | -]
A small trap with the letters. In this lesson, the capital R is the place of the station, and it's also the covariance of the noise. Both are common in the books. Look at what stands next to it, then you know which one it is.

[vote.13 | key | -]
So each measurement tells, through H, which change at the start it would like to have. The weights say how loud its voice is. And one small system of equations gives you the best answer for all of them.

## again | And then again

[again.1 | question | -]
So we solve the equations, we get the change, and we add it to our guess. Are we done now? Think of what you know about Phi.

[again.2 | normal | Vallado §10.3, p. 756]
We aren't, because Phi and H only work for small changes. Our guess may be some kilometres wrong, and that isn't small. So we've got a better start, but not the best one. What do we do? We fly again with the new start. New predictions, new residuals, new matrices, and a new change.

[again.3 | normal | Vallado §10.3, p. 756]
That's called differential correction. You correct the start with small differences, again and again. It's the walk in the fog from the last lecture. At every step, you feel the ground under your feet, and you go down.

[again.4 | question | Vallado §10.3, p. 756]
But when do you stop? The changes get smaller and smaller, but they never get exactly zero. What would you look at?

[again.5 | normal | Vallado §10.3, Eq. (10-13), p. 757; §10.4, Eq. (10-18), p. 768]
We look at one single number for the whole fit. Take all residuals, each one divided by its noise. Square them, take the average, and then the square root. It's called the RMS, root mean square. When this number doesn't change any more, we stop.

[again.6 | normal | -]
Let's watch it in our example. Our guess is two point seven kilometres wrong, and two point seven metres per second. That doesn't sound too bad. But ten hours later, the range that it predicts is up to a hundred and seventy kilometres wrong. The RMS is more than twelve thousand.

[again.7 | normal | -]
After the first correction, it's two thousand four hundred. Then two thousand. Then thirty four. Then two. And after the fifth correction, it's zero point nine nine. One more correction changes nothing. We've arrived.

[again.8 | normal | -]
And now something surprising. After the first correction, the RMS was much smaller. But I know the truth here, because I made the example. The start was now wrong by forty nine kilometres. That's much worse than before. The first step was far too long, because the world is bent.

[again.9 | normal | Vallado §10.3, p. 757]
The next steps repaired it. At the end, our start is only four metres away from the truth. So don't believe a single step, only look at the end. Usually, six or seven rounds are enough, if the first guess is good.

[again.10 | question | -]
And if it isn't good? I've done the same thing with a guess that's five times further away. That's more than thirteen kilometres. What happens to the RMS?

[again.11 | normal | Vallado §10.3, p. 756]
It explodes. Fifty seven thousand, then five hundred thousand, then thirty three million. Each step makes it worse. So now you see why we needed the last lecture. Somebody has to put us into the right valley first.

[again.12 | key | -]
Fly the guess, take the residuals, solve, correct, and fly again. Stop when the RMS doesn't change any more. And start with a good guess, or it can run away.

## trust | How good is the answer?

[trust.1 | normal | -]
We have an answer, and it's four metres away from the truth. But that's only known to me, because I made up the example. In real life, nobody tells you the truth. So how do you know how good your orbit is?

[trust.2 | normal | Vallado §10.3, Eq. (10-14), p. 757]
You have it already. It's hidden in Lambda. Lambda counts how much you've learned. Turn it around, and you know how much you still don't know. So the inverse of Lambda is the covariance of your start. We call it P zero.

[trust.3 | normal | -]
In our example, the sigmas for the place are about four, five, and eight metres. All together, that's ten metres. So our error of four metres fits well to that. And remember, every single range measurement had a noise of ten metres, and the first guess was wrong by kilometres.

[trust.4 | question | Vallado §10.3, p. 757]
Here's a question that surprises many people. In which moment can you calculate this covariance for the first time? After the last measurement? Or after the first pass?

[trust.5 | normal | Vallado §10.3, p. 757]
Before the satellite flies at all. Look at Lambda again. There are the matrices H, and the weights. But no measured number. It only depends on the planned orbit, on when and from where you measure, and on how good your devices are. So people use it to plan a mission. Do we need one station, or three?

[trust.6 | question | -]
That's very useful. But there's a danger in it, too. If the covariance doesn't look at your data, what happens if something's wrong with your data?

[trust.7 | normal | Vallado §10.3, p. 757]
It doesn't notice. It still says ten metres, and it's wrong. These numbers are only true if your models are true. So you need a second look, and this one has to use the data.

[trust.8 | normal | Vallado §10.4, Eq. (10-18), p. 768]
The first check is the RMS at the end. You've divided each residual by its normal noise. So if everything's right, a typical value is one. Our result was zero point nine nine. The orbit fits as well as it can with this noise.

[trust.9 | normal | -]
And now I cheat. I make the noise three times larger, and I don't tell the computer. The fit still works, and the covariance is still small. But the RMS is now three. So this number says, somebody lied to me. Either the noise is larger than you said, or your model of the motion is wrong.

[trust.10 | normal | Chen et al., arXiv 1807.08855, Eq. (18), p. 2; Chen et al., arXiv 2306.07225, Eqs. (7), (10), (11), p. 6]
The second check only works in a simulation, where you know the truth. You make the whole thing a thousand times, with new noise each time. Then you measure each error with the ruler of the covariance. That's the test from Module five, with the name NEES.

[trust.11 | normal | Chen et al., arXiv 2306.07225, Eq. (11), p. 6]
We estimate six numbers. So if the covariance is honest, the average should be six. In our thousand runs, it's six point zero two. So when this fit says ten metres, you can believe it.

[trust.12 | normal | Vallado §10.8.4, p. 825; §10.8.5, p. 827]
But only inside of our simple world. Imagine that your station stands five hundred metres away from the place on your map. Then your orbit is wrong by at least that much, unless you look for this error. And even a perfect start gets worse with time, because our model of the forces is never perfect.

[trust.13 | key | -]
The covariance tells you how good the orbit would be, if your models are right. The RMS tells you if you may believe that. Always look at both.

## enough | When is it enough?

[enough.1 | question | -]
One last question. We've had six passes in twelve hours. What if we don't want to wait that long? Is one pass enough?

[enough.2 | normal | -]
Let's count. We look for six numbers. In the first pass, there are seven moments, with two numbers each. That's fourteen numbers for six unknown ones. It sounds like more than enough.

[enough.3 | normal | Vallado §10.3, p. 757; §10.8, p. 816]
But it isn't. You can move the start by a whole kilometre in one certain direction, and change the velocity a little bit, so that it fits. And then the range in this pass changes by less than one metre. The noise is ten metres. So this pass simply cannot see it. The information matrix is practically singular.

[enough.4 | normal | -]
How can that be? Think of the car again. Thirteen measurements within one tenth of a second tell you very well where the car is. But they tell you nearly nothing about the speed. They're many numbers, but they all say the same thing. What you need are measurements that say something different.

[enough.5 | normal | -]
Now we add the second pass, a bit more than one and a half hours later. And suddenly, the start is known to a hundred and eleven metres. After three passes, it's fifty seven. After four, twenty eight. After five, it's eleven. And with the sixth one, we get our ten metres.

[enough.6 | normal | Vallado §10.3, p. 757]
The name for this is observability. Can you see all six numbers in your data, or are some of them hidden? Lambda tells you that. And you can ask it before you buy a second station.

[enough.7 | question | -]
So why don't we measure for a whole month, and get down to a few millimetres?

[enough.8 | normal | Vallado §10.8, p. 816]
Because our model isn't perfect. The longer you let the orbit fly, the more the small errors of the model add up. At some time, the fit gets worse, not better. So there's a good length somewhere in the middle, and it's hard to find.

[enough.9 | plain | -]
In the project of this module, you'll do that with your own data. The lesson asks you to predict something first. With only one station, which direction of the start will be known worst? I don't tell you. Think about it, write it down, and then let your covariance answer.

## recap | What stays

[recap.1 | normal | -]
What stays? A station measures the range and the range rate, and both are a little bit wrong. We look for the one start that explains all measurements best.

[recap.2 | normal | -]
The matrix Phi carries a small change at the start to any later time. H tells you what it does to a measurement. The residuals vote, and the weights say how loud they are.

[recap.3 | key | -]
Phi is only good for small changes. So we correct the start, fly again, and correct again, until the RMS doesn't change any more. And we need a good first guess.

[recap.4 | normal | -]
The inverse of the information matrix tells you how good the orbit is. But only if your models are right. An RMS close to one says that it fits together.

[recap.5 | normal | -]
In the notebook, you'll build all of it. The gravity gradient, the forty two equations, the range and the range rate, and the loop around them. On paper, there are the two derivations, D five and D six.

[recap.6 | normal | -]
And now you know where a satellite is, and how well you know it. But what if there are two satellites, and one of them wants to visit the other? If you step on the gas there, you can fall behind. That's the last lecture of this module. See you there.
