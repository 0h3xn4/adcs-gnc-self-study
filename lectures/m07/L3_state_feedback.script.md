# m07.L3 State feedback

## open | One hand, four numbers

[open.1 | normal | -]
Let's go back to the broom. It stands on your open hand, and you want to keep it there. That's not so hard. You see it lean to the right, and you move your hand to the right.

[open.2 | normal | -]
But now try it in a small room. You save the broom, and save it again, and suddenly there's a wall. You were so busy with the broom that you forgot your hand.

[open.3 | normal | -]
So there are really two jobs. The broom must stay up, and the hand must stay near its place. And there's only one thing you can do. You can push your hand to the left, or to the right.

[open.4 | question | -]
In the last lecture, one controller looked at one number. Here we have several numbers, and only one push. Do we need several controllers that fight for the same hand?

[open.5 | normal | FBS §3.2, Example 3.2, p. 3-12]
No, we don't. And that's good news, because this isn't only a game. A rocket that stands on its engine is the same problem. So is a person on one of those electric scooters with two wheels.

[open.6 | key | -]
By the end of this lecture, you'll know how one push can care for all numbers at once. You'll know how to test if that's possible at all. You'll let the computer find a good balance between speed and effort. And you'll know what to do with the numbers that you cannot measure.

## all | Feed back everything

[all.1 | normal | -]
First, let's collect the numbers. What do you need to know about the broom to predict what happens next? The angle, and how fast the angle changes. And for the hand, its place, and its speed. Four numbers. That's our state, x.

[all.2 | normal | FBS §7.2, p. 7-10, Eq. (7.10)]
Now the idea. Give each of these four numbers its own gain. Multiply, add everything up, and that's your push. The four gains stand in one row, and we call this row K. So the push u is minus K times x.

[all.3 | normal | -]
Look at it with the eyes of the last lecture. The gain on the angle is a P. The gain on the speed of the angle is a D. And the hand has a P and a D as well. So it's like two PD controllers, added together. They don't fight, because somebody chooses all four gains at once.

[all.4 | plain | FBS §7.2, p. 7-10]
The minus sign is only a habit. It reminds us that we push in the opposite direction. Some papers write a plus, and hide the minus in the gain. So when you copy a K from somewhere, always check the sign first.

[all.5 | normal | FBS §7.2, p. 7-10, Eq. (7.11)]
What does this do to our equation? Without control, the change of x is A times x, plus B times u. Now put in our u. Then the change of x is A, minus B times K, all of it times x.

[all.6 | normal | FBS §7.2, p. 7-11]
Take a second to enjoy that. We have a new matrix. The matrix A comes from nature, and B comes from the machine. But K is yours. So you can change the matrix, and with it, the eigenvalues.

[all.7 | normal | -]
Let's watch it. This is the map of the broom, without your hand. One pole sits on the right side. That's the falling. Now we slowly turn up K. The bad pole moves to the left. It crosses the line, and from there on, the broom stands.

[all.8 | normal | -]
How bad is the falling? For a broom of one metre, a small lean doubles about every quarter of a second. That's how much time you have. And with a good K, you can start with a lean of five degrees, and the broom is upright again in less than two seconds.

[all.9 | key | -]
State feedback takes all numbers of the state, and turns them into one push. You choose K, and K changes the eigenvalues.

## reach | Can you reach everything

[reach.1 | normal | -]
That sounds as if you could do anything. But let's be careful. Sometimes, your push just cannot do the job, and no K in the world will help.

[reach.2 | question | FBS §7.1, p. 7-6, Fig. 7.3]
Take two brooms, side by side on the same tray. They're exactly equal. One of them leans a little to the left, the other one a little to the right. Can you save both of them?

[reach.3 | normal | FBS §7.1, p. 7-6]
You cannot. Whatever you do with the tray, you do it to both of them. So you can never bring them together. The difference between the two brooms just grows, and it doesn't care about you at all.

[reach.4 | normal | FBS §7.1, p. 7-4]
We say that this system isn't controllable. Some books say, it isn't reachable. There's a part of the state that your push never reaches.

[reach.5 | normal | -]
How do you see that without building it? Follow the push through the system. The push goes in through B. So B is the first direction that you can move in. A moment later, the system has carried it on. That's A times B. Then A times A times B, and so on.

[reach.6 | normal | FBS §7.1, p. 7-4, Eq. (7.3), Theorem 7.1]
Write all of these directions side by side, one for each number in the state. That's the controllability matrix. If the directions are all really different, you can reach everything. Mathematicians say, the matrix has full rank.

[reach.7 | normal | FBS §7.1, p. 7-6]
For our two equal brooms, the directions always show the same thing twice. Both brooms, together, by the same amount. The direction where only one of them moves is missing. So the rank is too small.

[reach.8 | question | -]
Now make one of the brooms shorter. Can you save both of them now, with the same tray?

[reach.9 | normal | -]
Yes, you can. A short broom falls faster than a long one, so they answer differently to the same push. And that's enough. In our simulation, one broom is only half as long, and a small lean of one degree never grows beyond four degrees.

[reach.10 | plain | FBS §7.1, p. 7-4]
But here's a trap. The test only says yes or no. It doesn't tell you the price. If the second broom is only ten percent shorter, the test still says yes. But the same small lean now grows to more than twenty degrees, and the tray needs a push that's more than six times as hard.

[reach.11 | normal | FBS §14.1, pp. 14-2 to 14-3]
And what if the test says no? Then look at the part that you cannot reach. If it dies out by itself, you can live with it. If it grows, stop. You don't need a better K. You need another motor.

[reach.12 | key | -]
Controllable means that your push reaches every part of the state. If a growing part cannot be reached, no feedback will save you.

## places | Choose the places

[places.1 | normal | -]
Let's say the test was fine. Now we need the numbers in K. How do you find them?

[places.2 | normal | FBS §7.2, p. 7-15, Theorem 7.3]
Here's the first way. If the system is controllable, you can put the poles wherever you like. You just say where. If a place isn't on the real axis, its mirror image has to come along. This is called pole placement.

[places.3 | normal | Müllhaupt §1, p. 4; §3, p. 15, Theorem 2]
And with one input, there's exactly one K for your choice. You get it with Ackermann's formula. It looks a bit wild, but you know all the pieces.

[places.4 | normal | Müllhaupt §3, p. 15, Theorem 2, Eq. (2)]
In the middle, there's the controllability matrix, turned around. So if a direction is missing, the formula breaks. On the right, there's your wish, a polynomial with its zeros at your places. And you put the matrix A into it. On the left, you take only the last row.

[places.5 | plain | FBS §7.2, p. 7-15]
You'll write this formula yourself in the notebook. For small systems, it works well. For large ones, the numbers get shaky, and people use better methods. They're ready in every toolbox.

[places.6 | question | -]
So now you can put the poles anywhere. Then why not put them very far to the left, and have an incredibly fast system?

[places.7 | normal | FBS §7.3, p. 7-22]
Because somebody has to do the work. Take a simple falling stick, and put its poles four times further out. It comes to rest four times sooner. But the largest push is more than eight times as strong.

[places.8 | normal | FBS §7.3, Example 7.7, pp. 7-23 to 7-24]
There's a nice example in the book by Åström and Murray. A person stands on a small balancing cart, and the poles look quite harmless. But then they checked the push. At its peak, it was almost three times the force of gravity. So they made the design about three times slower, and then it was fine.

[places.9 | plain | FBS §7.3, p. 7-24]
And that's the problem with this method. You choose places on a map. But the map doesn't show you the price, and it's hard to guess good places. With four poles, or with ten, it's nearly hopeless.

[places.10 | key | -]
Pole placement puts the poles exactly where you want them. But it doesn't tell you what a good place is, or what it costs.

## price | Write a bill

[price.1 | normal | -]
So let's turn it around. Don't tell the computer where the poles are. Tell it what you care about, and let it find the best K.

[price.2 | normal | -]
You know this from daily life. You want to get home quickly, but you don't want to burn a full tank of fuel. Time costs you something, and fuel costs you something. So you look for the cheapest mix of both.

[price.3 | normal | FBS §7.5, p. 7-28, Eq. (7.29)]
We do the same here. We write a bill, and we call it J. In every moment, you pay for being in the wrong place. And in every moment, you pay for pushing. Add it up over all time.

[price.4 | normal | FBS §7.5, pp. 7-28 to 7-29]
There are two price lists. Q is the price of the state. If you care a lot about the angle, its number in Q is large. And R is the price of the push. If pushing is expensive, because you only have a little fuel, R is large.

[price.5 | normal | -]
Both of them are paid on the square. So twice the error costs four times as much. A small error is almost free, and a large one hurts. That sounds like a good deal.

[price.6 | normal | FBS §7.5, p. 7-28, Eqs. (7.30) and (7.33)]
Now, which K gives the smallest bill? You might expect a long search. But there's an answer in one step. You solve one equation for a matrix P. It's called the Riccati equation. Then K comes straight from P.

[price.7 | normal | FBS Exercise 7.17, p. 7-36; Kashyap §2, p. 2, Proposition 1]
P has a nice meaning. It tells you how much you still have to pay, from wherever you are now. The Riccati equation has several solutions, but only one of them makes the loop stable. That's the one that you want, and the toolbox gives you that one.

[price.8 | normal | FBS §7.5, p. 7-28]
This whole method has a long name, linear quadratic regulator. Linear is the system, quadratic is the bill. Everybody just says L Q R.

[price.9 | question | -]
Let's play with the prices. A cart on rails is one metre away from its place. What happens when we make the push a hundred times cheaper?

[price.10 | normal | FBS §7.5, p. 7-30, Fig. 7.13]
It gets faster, of course. The cart arrives in less than one second, and not in three. But the push at the start is ten times as strong. And if you make the push expensive, the cart takes it easy. So R is like the difference between a race and a Sunday drive.

[price.11 | normal | FBS Exercise 7.16, p. 7-36]
But what numbers do you write into Q and R? There's an old trick, called Bryson's rule. For each number, ask, what's the largest value that I can accept? Then its price is one, divided by the square of that.

[price.12 | normal | -]
For our broom, let's accept ten degrees of lean, and thirty centimetres for the hand. And for the push, five metres per second squared. With these prices, each of them costs exactly one at its limit. So degrees and centimetres can finally be compared.

[price.13 | plain | FBS Exercise 7.16, p. 7-36]
That's a start, not the end. The bill doesn't know your limits. In our simulation, the push still goes above five for a moment. So you look at the result, you change a price, and you try again.

[price.14 | key | -]
With L Q R, you don't choose poles. You choose prices for errors and for effort, and one equation gives you the best K.

## walk | One step to the right

[walk.1 | normal | -]
Now let's have some fun with our K. The broom stands on your hand, all is quiet. And you want to go one metre to the right, with the broom.

[walk.2 | question | -]
Before you listen on, think about it. In which direction do you move your hand first?

[walk.3 | normal | FBS §7.3, p. 7-24, Fig. 7.11]
To the left! Try it at home. If you start to the right, the broom falls behind you. So first, you go a little bit the wrong way. Then the broom leans to the right, and now you can follow it.

[walk.4 | normal | -]
In our simulation, the hand first moves fifteen centimetres to the left. The broom leans forward, by about eleven degrees. Then the hand runs after it. And near the goal, the broom has to lean back a little, so that you can stop.

[walk.5 | normal | -]
There's something funny in the four gains, too. Imagine that the broom is upright, but your hand is too far to the right. What does K say? It pushes the hand even further to the right! That looks like a mistake. But it tips the broom to the left, and only then can both of them go home.

[walk.6 | plain | -]
And the nice thing is, nobody told the computer about that. There's no line in the program that says, first go left. There are only four gains and a target. And they found it by themselves.

[walk.7 | key | -]
If you see a system start in the wrong direction, don't call it a bug right away. With a broom or a rocket, that's how it has to be.

## gift | A present from the bill

[gift.1 | normal | -]
In the last lecture, we worked hard for our margins. We stayed away from the point minus one, and we were happy with a distance of one half. So how far away is our L Q R loop?

[gift.2 | normal | -]
Let's draw it. We cut the loop open at the push, and we send in waves of all speeds. And look at this. There's a circle with a radius of one around the dangerous point. The curve goes around it, and it never gets inside.

[gift.3 | normal | Kashyap §2, p. 2, Eq. (2)]
That's not luck. It's always like that. With one input, and with the whole state measured, every L Q R loop stays out of this circle. It doesn't matter which prices you choose.

[gift.4 | normal | Kashyap §2, p. 2; FBS §13.4, p. 13-23]
And that's a wonderful present. The phase margin is at least sixty degrees. You can make the gain as large as you like. And you can even cut it to one half, and the loop still holds.

[gift.5 | question | FBS §14.5, pp. 14-20 to 14-21]
Do you get the same present with pole placement?

[gift.6 | normal | FBS §14.5, pp. 14-20 to 14-21]
No, there's no such promise. We tried it with our broom. We put the poles at slow, comfortable places. And the curve comes close to minus one, with a distance of only about one quarter. On paper, it's perfectly stable. In real life, it's nervous.

[gift.7 | plain | -]
But please read the small print. The promise only holds for your model, with the whole state, and with no delay. A real motor is a bit slow, and a real computer is a bit late. So take the present, and still check the margins with everything inside.

[gift.8 | key | -]
With one input and the whole state, L Q R comes with good margins for free. Pole placement doesn't.

## wind | The hill comes back

[wind.1 | normal | -]
Do you remember the car on the hill? With P alone, it stayed one metre per second too slow. State feedback has the same weakness, because K times x is only P and D.

[wind.2 | normal | FBS §7.4, p. 7-24]
Take our cart on rails again, and let a steady wind blow against it. The cart moves away from its place until the push is as strong as the wind. And there it stays, half a metre off. With twice the wind, it's a full metre.

[wind.3 | normal | FBS §7.4, p. 7-25, Eq. (7.26)]
You know the medicine. We need a memory. So we invent one more number, and we call it z. It adds up the difference between the output and the target. And now comes the trick. We simply say, z is part of the state.

[wind.4 | normal | FBS §7.4, p. 7-25, Eq. (7.27)]
So the state just got one number longer. A and B get a bit larger, and you'll build them yourself in the notebook. Then you call L Q R again, and you get gains for everything, also for the memory.

[wind.5 | normal | FBS §7.4, pp. 7-25 to 7-26]
Now the same wind. The cart moves away by eighteen centimetres. Then it comes back, and after five seconds, there's almost nothing left of the error. And with twice the wind, it still comes back to zero.

[wind.6 | question | -]
Why are we so sure that it's exactly zero, for any constant wind?

[wind.7 | normal | FBS §7.4, p. 7-25]
Think of the end, when everything is at rest. Then z is at rest, too. But z only rests when the difference is zero. So if the loop is stable, and it comes to rest, then the output is on the target. We don't even need to know the wind.

[wind.8 | key | -]
Add the summed error to the state, and constant pushes disappear. The only condition is that the loop is stable, and that your actuator isn't at its limit.

## guess | The numbers you cannot see

[guess.1 | normal | -]
Until now, we cheated a little. We said, multiply every number of the state with its gain. But do you have every number? Often, there's a sensor for the angle, but none for how fast it changes.

[guess.2 | normal | -]
You could take differences. But you know what that does to noise. There's a better way, and you know it from the last two modules. We let the computer make a good guess.

[guess.3 | normal | FBS §8.2, p. 8-7, Eq. (8.8)]
Build a second broom, inside the computer. It has the same A and the same B, and it gets the same push. So it should do the same thing as the real one. This copy is called an observer. Its state is called x hat. That's our guess.

[guess.4 | normal | FBS §8.2, p. 8-7, Eq. (8.8)]
Of course, the copy starts in the wrong place. So in each moment, we compare. What does the sensor say, and what would the copy say? The difference goes back into the copy, through a gain L, and pulls it towards the truth.

[guess.5 | plain | -]
Careful with the names. This L is a matrix of gains. It has nothing to do with the loop L from the last lecture. The books really do that to us.

[guess.6 | normal | FBS §8.2, p. 8-7]
Is that going to work? Look at the error, the truth minus the guess. Its equation is very short. The change of the error is A, minus L times C, all of it times the error. C is the matrix that says what the sensor sees.

[guess.7 | normal | FBS §8.2, pp. 8-7 to 8-8, Eq. (8.9)]
Doesn't that look familiar? Before, we had A minus B times K. Now we have A minus L times C. It's the same problem, seen in a mirror. So if you have a program that finds K, you can use it to find L. You just turn the matrices on their side. This is called duality.

[guess.8 | question | -]
And there's a mirror of our test, too. Imagine that you're in a car, with your eyes closed, and somebody only reads the speed to you. Can you find out where you are?

[guess.9 | normal | FBS §8.2, p. 8-8, Theorem 8.2]
Not if you didn't know it at the start. Two cars at two places can drive at the same speed, and you'd hear the same numbers. We say that the place isn't observable. If everything is observable, you can make the guess as fast as you like.

[guess.10 | normal | -]
Here's our broom. We measure the angle, and the place of the hand, but no speeds. The guess starts at zero, and the truth doesn't. After less than one second, you cannot tell the two curves apart.

[guess.11 | plain | FBS §13.4, p. 13-23]
How fast should an observer be? If it's slow, your guess is old. If it's very fast, it believes every little noise of the sensor. The Kalman filter of module five has exactly the same form. It just finds the best L from the noise.

[guess.12 | key | -]
An observer is a copy of the system in the computer. The sensor pulls it towards the truth, and it gives you the numbers that you cannot measure.

## both | Put them together

[both.1 | question | -]
Now we have a K that works with the true state, and an observer that only gives a guess. What if we just use the guess, as if it were true? Can they disturb each other, and make the loop unstable?

[both.2 | normal | FBS §8.3, p. 8-12, Eq. (8.18)]
Let's write it down with two things, the state and the error of the guess. The error only depends on itself. It dies out, whatever you do with the hand. And the state gets a small extra kick from the error, as long as there is one.

[both.3 | normal | FBS §8.3, pp. 8-12 to 8-13, Theorem 8.3]
So the poles of the whole thing are easy. You get all the poles of the controller, and all the poles of the observer. Nobody moves the others. So you can design K as if you knew everything. Then you design L, as if there were no control. This is the separation principle.

[both.4 | normal | FBS §13.4, p. 13-23]
It's one of the nicest results in control. If you take K from L Q R, and L from the Kalman filter, then the pair has its own name. It's called L Q G.

[both.5 | normal | -]
But now, the small print. What happened to our present? Let's draw the curve again, with the observer inside. The phase margin was sixty one degrees. Now it's only twenty three. And the curve goes deep into the circle.

[both.6 | normal | Kashyap §2, p. 3; FBS §13.4, p. 13-23]
It's a famous result from nineteen seventy eight. For L Q G, there are no guaranteed margins at all. Two perfect designs together can be a fragile one.

[both.7 | plain | -]
So remember the difference. Separation says that the loop is stable if your model is right. It doesn't say what happens if your model is a little bit wrong. And it always is. So draw the curve, and look at the peak of S.

[both.8 | key | -]
You can design the controller and the observer separately, and the pair is stable. But you have to check the margins together.

## recap | What stays

[recap.1 | normal | -]
Let's look back. One hand can care for four numbers, if you give each of them its own gain. That's K times x. And K moves the eigenvalues.

[recap.2 | normal | -]
First you test if your push reaches everything. Then you find K. You can choose the places of the poles, or you write a bill, with prices for errors and for effort. The bill gives you good margins as a present.

[recap.3 | normal | -]
For a steady wind, you add a memory to the state. For the numbers that you cannot see, you run a copy in the computer. You can design the two of them separately, but you check them together.

[recap.4 | plain | -]
Now it's your turn. In the notebook, you'll write all of it. The test, the placement, the L Q R, the memory, and the observer. And at the end, you'll balance a stick on a cart, although you only see the cart.

[recap.5 | plain | -]
The broom could only fall to the left or to the right. A satellite can turn in every direction, and there, the angles play tricks on us. You know that from the first module. So in the next lecture, we take our gains to space, and we point a satellite with a quaternion. See you there.
