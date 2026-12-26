# m07.L4 Attitude control

## open | Point it there

[open.1 | normal | -]
Your satellite carries a telescope, and there's a star that it should look at. But at the moment, the telescope looks almost the other way. The star is one hundred and fifty degrees behind its back.

[open.2 | normal | -]
So the satellite has to turn. Out there, nobody can take it and turn it by hand. It has a few small wheels, or a few small jets, and they can only give it a little twist.

[open.3 | normal | -]
In the last lecture we kept a broom upright. That was one angle, and the angle was always small. Now we have a body that can turn around any axis, and the turn can be huge.

[open.4 | question | -]
So here's what we need to find out. The satellite knows where it is, and it knows where it should be. How do we make a twist out of that, a twist that always brings it home?

[open.5 | normal | M&C §7.2, p. 289; §7.3, p. 294]
The book calls this job regulation. Bring the body to one fixed attitude, and bring it to rest. That's what the Hubble telescope does, each time it looks at a new star field and then holds still.

[open.6 | key | -]
By the end of this lecture, you'll have one short rule that does this job. You'll know why it always arrives. You'll know why a satellite sometimes turns the long way round, and how to stop that. And you'll know what happens when the wheels are too weak for the order they get.

## error | One arrow says it all

[error.1 | normal | -]
Before you can correct an error, you have to write it down. For the broom, the error was one number, the angle. For a satellite, one number isn't enough.

[error.2 | normal | -]
But you know something from the first module. However wrong the attitude is, one single turn around one single axis puts it right. So the error is one axis, and one angle. That's all.

[error.3 | normal | M&C §7.2, p. 289, Eq. (7.2)]
And we have a tool that carries both. It's called the error quaternion. Take the attitude that you have, and multiply it by the inverse of the attitude that you want. We call the result delta q.

[error.4 | normal | M&C §2.9.3, p. 45, Eq. (2.124)]
Let's look inside. The first three numbers of delta q are an arrow. It points along the axis of the missing turn. And its length is the sine of half the angle.

[error.5 | normal | -]
Let's try ten degrees. Half of that is five degrees, and the sine is about zero point zero nine. A short arrow for a small error.

[error.6 | normal | M&C §2.9.3, p. 45, Eq. (2.124)]
When the error angle grows, the arrow grows with it. At ninety degrees, its length is about zero point seven. And at one hundred and eighty degrees it's exactly one, and that's as long as it can get.

[error.7 | normal | M&C §2.9.3, p. 45, Eq. (2.124)]
The fourth number, q four, is the cosine of half the angle. At the target it's one. Then it falls, and at one hundred and eighty degrees it's zero. Keep this number in mind. It becomes important later.

[error.8 | plain | -]
Think of a compass needle for errors. It shows you the axis on which you're wrong, and its length shows you how wrong you are. And it's written in the axes of the satellite, which is handy, because that's where the wheels are bolted on.

[error.9 | key | -]
The error is one arrow, the first three numbers of delta q. It points along the axis of the error, and it gets longer, up to half a turn.

## spring | A door that closes itself

[spring.1 | normal | -]
Now we need a rule that makes a twist out of this arrow. Let's borrow it from a door.

[spring.2 | normal | -]
You know those heavy doors that close by themselves. There's a spring in the box above the door. The further you open the door, the harder the spring pulls it back.

[spring.3 | question | -]
Imagine that there's nothing but this spring. You open the door wide, and let go. What happens?

[spring.4 | normal | -]
It slams. The spring pulls it all the way, and the door arrives with full speed. That's why there's oil in the box too. The oil resists every movement, and the faster the door moves, the more it resists. So the door comes in slowly, and clicks shut.

[spring.5 | normal | -]
A satellite needs both of them, and even more than the door does. In space there's no door frame that stops it, and no air that slows it down. With a spring alone, it would swing through the target, and come back, and swing forever.

[spring.6 | normal | M&C §7.2, p. 290, Eq. (7.7)]
So here's the rule. The torque is minus k p times the error arrow, minus k d times the angular velocity. That's the whole controller. You know this pair from lecture two. Now it works in three dimensions.

[spring.7 | normal | M&C §7.2, p. 290, Eq. (7.7)]
The first part is the spring. It pulls against the error arrow, so it turns the satellite back around exactly that axis. The second part is the oil. It pushes against the rotation, whatever the direction is.

[spring.8 | normal | -]
And there's something nice about it. Look for the mass of the satellite in this rule, or for its moments of inertia. They aren't there. You can write the rule down without knowing them.

[spring.9 | plain | -]
Of course, the wheels don't contain a real spring. The computer reads the attitude and the rate, works out what a spring and a damper would do, and orders that torque. It's a door closer made of software.

[spring.10 | key | -]
The rule has a spring and a damper. The spring pulls against the error arrow. The damper pushes against the angular velocity.

## half | The hidden half

[half.1 | normal | -]
Now you have two gains to choose. How strong is the spring, and how thick is the oil? For that, let's look at small errors. That's where the satellite spends most of its life.

[half.2 | normal | M&C §6.2.1.1, p. 241, Eq. (6.16)]
For a small angle, the sine is almost the angle itself, in radians. So the length of the arrow is simply the angle divided by two. Not the angle. Half of the angle.

[half.3 | normal | -]
We can check that with our ten degrees. In radians, that's zero point one seven five. Half of it is zero point zero nine, and that was the length of our arrow.

[half.4 | normal | M&C §12.2.1.1]
Now take one axis alone. There's something heavy that turns, there's a spring, and there's a damper. You've met this in lecture one. It's the good old second order system.

[half.5 | normal | -]
So you can choose how fast it should be, and how well it should be damped, and turn that into the two gains. But here's a trap, and people fall into it all the time.

[half.6 | question | -]
Suppose you take the formulas from the textbook for a normal spring, and you use them without thinking. What have you forgotten?

[half.7 | normal | -]
You've forgotten the half. The damper sees the whole rate. But the spring only sees half of the angle. So it pulls only half as hard as you believe, and your satellite doesn't behave as you planned.

[half.8 | normal | -]
What does that mean for the two gains? That's your derivation, number six of this module. Take a sheet of paper, write down the equation for one axis, and keep an eye on the half.

[half.9 | key | -]
For small errors, the arrow is half of the angle. So the spring sees half of the error, and the damper sees the whole rate. Put the half into your design from the start.

## energy | Why it always arrives

[energy.1 | normal | -]
For small errors, we know what will happen. But our star is one hundred and fifty degrees away. The sine is bent, the three axes mix, and no second order system will help us there.

[energy.2 | question | -]
So how can we be sure? Could the satellite get stuck somewhere on its way, or swing around forever?

[energy.3 | normal | -]
Think of a marble in a bowl. You let it go at the edge, and it rolls down, and up on the other side, and back again. You cannot say where it'll be in seven seconds. But you know where it'll be in the end. It lies at the bottom.

[energy.4 | normal | -]
How do you know that? Because of the energy. The marble has some energy from its height, and some from its speed. Friction takes energy away, and nothing gives it back. So it can only go down.

[energy.5 | normal | M&C §7.2, p. 290, Eq. (7.9)]
We can do the same for our satellite. Its height is the energy in the spring, so it's how far the attitude is from the target. Its speed is the energy of the rotation. Add the two together. This sum is only zero when the satellite is at the target and doesn't move.

[energy.6 | normal | M&C §7.2, p. 290, Eq. (7.11)]
Now, what does each part of the rule do to this sum? The spring only moves energy from one side to the other. The damper always takes some away. So the sum can never grow.

[energy.7 | normal | M&C §7.2, pp. 290–291]
And could it stop halfway? For that, the satellite would have to stand still, away from the target. But then the spring pulls on it, and it starts to move again. So it cannot rest there. It has to go on, until it's home.

[energy.8 | normal | -]
Here's our satellite with its one hundred and fifty degrees. In this simulation, the wheels can do whatever we ask. The error goes down, and after twenty seconds it's about one degree. And look at the energy below. There isn't one single step up.

[energy.9 | normal | M&C §7.2, Example 7.1, p. 292]
And here's an example from the book, with a much bigger spacecraft. It starts one hundred and sixty two degrees away, and it's already turning a little. The rule brings it home, and after about three minutes the error is below one degree.

[energy.10 | plain | -]
This way of thinking is named after Aleksandr Lyapunov. Don't try to follow the path. Find an energy that can only go down, and look where it ends.

[energy.11 | key | -]
You don't need the path to know the end. The damper always takes energy away, and the spring never lets the satellite rest in the wrong place. So it arrives.

## swing | The long way round

[swing.1 | normal | -]
So everything's fine, and we could stop here. But one day your satellite is only ten degrees away from its target. And it turns away from it, and goes all the way around, by three hundred and fifty degrees.

[swing.2 | normal | -]
You've seen this in the first module. It's called unwinding. Now you have the rule in front of you, and you can see where it comes from.

[swing.3 | normal | -]
Think of a swing on a playground. A child sits on it, and you turn the child around, almost one full turn. The ropes are twisted now. The child looks nearly at you again. Only ten degrees are missing.

[swing.4 | question | -]
Now you let go. Does the child turn the last ten degrees, to look at you?

[swing.5 | normal | -]
No. It turns all the way back, because the ropes don't care where the child looks. They only know that they're twisted. So they unwind.

[swing.6 | normal | M&C §2.9.3, p. 47]
A satellite has no ropes. But its quaternion behaves as if there were some. Remember that q and minus q are the same attitude. After one full turn, the satellite is back, but the quaternion has changed its sign.

[swing.7 | normal | M&C §7.6, p. 313]
So on this circle, there are two points that are the same attitude. On the right, q four is plus one. On the left, it's minus one. Our rule pulls towards the right one. The left one is a resting place too, but only like a pencil on its tip. The smallest push, and the satellite leaves.

[swing.8 | normal | -]
Let's do it with one axis. We start at three hundred degrees. That's only sixty degrees away from a full turn. But the rule takes us back, through all of the three hundred degrees.

[swing.9 | normal | M&C §7.2, p. 291]
And our proof with the energy? It's still right. The satellite arrives. The proof only says that it gets there. It never promised that it takes the short way.

[swing.10 | key | -]
When q four is negative, the simple rule turns the long way round. It acts as if the satellite hung on twisted ropes.

## short | The short way, and its price

[short.1 | normal | -]
The cure is easy. Look at q four before you pull. If it's negative, you're closer to the other point. So pull in the other direction.

[short.2 | normal | M&C §7.2, p. 291, Eq. (7.12)]
In the rule, that's one more factor. The torque is minus k p, times the sign of q four, times the error arrow, and then the damper as before. The damper doesn't need a sign.

[short.3 | normal | -]
Start again at three hundred degrees. Now the satellite goes on, sixty degrees, and it's done. And if the sensor sends you minus q instead of q, nothing changes. The arrow changes its sign, q four changes its sign, and the two cancel.

[short.4 | question | -]
That looks perfect. But there's one place where this rule has a problem. Can you find it?

[short.5 | normal | -]
Imagine that you want to walk to the other side of a lake. You stand exactly opposite. Left or right, both ways are the same. So you go left. After two steps, you think that right looks shorter, and you turn around. Two steps later, you turn around again.

[short.6 | normal | M&C §7.6, pp. 313–314]
That's what can happen at one hundred and eighty degrees. There, q four is zero. And your measurement always has a little noise. So q four is a bit positive, and then a bit negative, and with every change the torque jumps to the other side. This is called chattering.

[short.7 | normal | -]
Here we turn a satellite slowly past the half turn, and we measure q four ten times per second. The noise is small. But in these twenty seconds, the sign flips more than ninety times. No wheel likes that.

[short.8 | normal | M&C §7.6, p. 314]
It can be even worse. Someone has shown that very small noise, if it comes at just the wrong moments, can hold the satellite there for as long as it lasts. It stands at the lake, and never walks.

[short.9 | question | -]
Maybe we just haven't found the right formula yet. Could there be a smoother rule, without this jump?

[short.10 | normal | -]
Let's try to build one. Take one axis, and draw all the angles as a circle. At every place, we draw which way the rule pushes. Right of the target, it has to push to the left. Left of the target, it has to push to the right.

[short.11 | normal | -]
Now walk from one side to the other, around the back. Somewhere, the push has to change its direction. Either it jumps, and there you have your chattering. Or it changes smoothly, and then it has to go through zero. And at that place, the satellite gets no push at all.

[short.12 | normal | Su & Zhang (arXiv:2206.15077) §I, p. 2]
So it isn't a bad formula. It's the shape of the circle. And it's the same for turns in all directions. No smooth rule that only looks at the attitude can bring the satellite home from everywhere.

[short.13 | key | -]
The sign of q four gives you the short way. But at half a turn it has to jump, and there, a little noise can make it flip again and again.

## memory | Make up your mind

[memory.1 | normal | -]
So what would you tell that person at the lake? Probably this. It doesn't matter which way you take. But take one, and stay with it.

[memory.2 | normal | -]
That's something new. Until now, our rule only looked at the present moment. A person who stays with a decision needs a memory.

[memory.3 | normal | -]
You have a device at home that works like this. The thermostat. If the heating switched exactly at twenty degrees, it would click on and off all day. So it waits. On at nineteen, off at twenty one. In between, it simply keeps doing what it did before.

[memory.4 | normal | M&C §7.6, p. 315, Eq. (7.66)]
We do the same. We take one number, h, and it's either plus one or minus one. It's our decision. And in the rule, we use h instead of the sign of q four.

[memory.5 | normal | M&C §7.6, p. 315, Eq. (7.66)]
When does h change? Not at zero. It changes only when q four is clearly on the other side, further than a small band. As long as we're inside the band, we stay with the decision that we've made. This is called hysteresis.

[memory.6 | normal | -]
Let's take the same noise as before. The sign alone flipped more than ninety times. With a band of zero point zero five, h doesn't flip once.

[memory.7 | normal | M&C §7.6, Example 7.7, pp. 315–316]
Here's the experiment from the book, and we've calculated it again. The satellite starts exactly at half a turn, with a terrible sensor. With the sign, it cannot decide for the first seconds. With the memory, it goes right away, and arrives earlier.

[memory.8 | question | -]
Then why not make the band very wide? What would we lose?

[memory.9 | normal | M&C §7.6, p. 315]
The wider the band, the longer you stay with a decision that isn't the best one any more. Then you take a way that's a bit too long. And if the band covers everything, h never changes. Then we're back with the twisted ropes.

[memory.10 | normal | -]
With our band of zero point zero five, the price is small. In the worst case, the satellite turns by one hundred and eighty six degrees, and not by one hundred and seventy four.

[memory.11 | key | -]
Give the rule a memory. Make a decision, and change it only when the other way is clearly shorter. The band has to be wider than the noise.

## gyro | The push nobody ordered

[gyro.1 | normal | -]
There's something that we've quietly walked past. You know it from Module two. When a body turns, and it isn't the same around all axes, it starts to push itself around.

[gyro.2 | normal | M&C §7.2, p. 289, Eq. (7.1)]
It's in Euler's equation. The angular momentum changes with the torque that we give, and with one more term, omega cross J omega. That's the gyroscopic term. Nobody ordered it, but it's there.

[gyro.3 | question | -]
We didn't say a word about it in our proof. So is the proof wrong?

[gyro.4 | normal | M&C §7.2, p. 290, Eqs. (7.10)–(7.11)]
No. This term is always at a right angle to the angular velocity. So it can bend the motion, but it cannot put energy in, and it cannot take any out. It does no work. Our sum doesn't notice it.

[gyro.5 | plain | -]
It's like the string that holds a ball on a circle. The string pulls all the time. But the ball doesn't get faster.

[gyro.6 | normal | -]
So the satellite arrives anyway. But on the way, this term can push it off the straight turn. And it grows with the square of the rate. Turn twice as fast, and it's four times as big.

[gyro.7 | normal | -]
For our small satellite, at one degree per second, you can forget it. At ten degrees per second, it's a hundred times bigger. Then it's as big as the strongest push of a small wheel.

[gyro.8 | normal | M&C Problems 7.1–7.2, pp. 337–338]
What can we do? We know this term. So we can calculate it, and order the opposite. We simply add it to our torque, and the two cancel. In the exercises of the book, you'll find the rule in this form.

[gyro.9 | normal | -]
Here you can see the difference, with a satellite that's long and thin. We look at how far it leaves the straight turn. Without this extra term, it's almost seven degrees. With it, you cannot see anything.

[gyro.10 | normal | M&C §7.3, p. 294]
But nothing is free. Now the moments of inertia are in our rule. Before, we didn't need to know them. If your numbers are a bit wrong, a bit of the term stays.

[gyro.11 | key | -]
The gyroscopic term does no work, so the satellite arrives with or without it. But in fast turns it bends the path. You can cancel it, as well as you know the inertia.

## limits | When the wheels say no

[limits.1 | normal | -]
Now back to our star. One hundred and fifty degrees is a long arrow, so the spring pulls hard. In our simulation, it asked for almost two newton metres at the start. And the wheels of a small satellite can give, let's say, zero point zero five.

[limits.2 | normal | M&C §7.1, p. 287]
That's about forty times too much. The order goes out, and the wheels say no. They give what they can, and that's it. The book names these limits as one of the reasons why large turns are difficult.

[limits.3 | normal | -]
First, let's see how you cut the order. Say one axis asks for three, the other asks for one, and nobody can give more than one and a quarter. If you simply cut what's too much, you only cut the first one. And now the torque points in a different direction.

[limits.4 | normal | -]
The other way is to shrink the whole arrow, until it fits. It gets shorter, but it still points where you wanted. In the notebook, you'll write this second one.

[limits.5 | question | -]
But the direction isn't everything. We take the same satellite, and the same two gains that worked so well before. Only the torque is limited now. What do you expect? Will it just take longer?

[limits.6 | normal | -]
Look at this. After a bit more than half a minute, the satellite is there, and it flies right past the target. It goes almost sixty degrees too far, and has to come back. All in all, it needs nearly two minutes.

[limits.7 | normal | -]
What went wrong? Think of a bicycle with weak brakes. You can ride as fast as before. But you have to start braking much earlier. Our gains didn't know that the brakes are weak. So they braked too late.

[limits.8 | normal | M&C §7.2, pp. 290–291]
And our proof doesn't help us here. It was made for the rule as we wrote it, with the full torque. A satellite with weak wheels follows a different rule.

[limits.9 | normal | M&C §7.1, pp. 287–288]
You can choose softer gains. You can plan the turn before you start, so that it never asks for too much. Or you can set a speed limit for the rotation. We'll build that in the next lecture. But whatever you do, try it out in a simulation, with the real limits.

[limits.10 | normal | -]
And please simulate it as the flight computer does it. It isn't awake all the time. It measures, gives one order, and holds this order until the next time. You know from lecture two that waiting costs phase. So put the waiting into your simulation too.

[limits.11 | key | -]
Real wheels have limits. Shrink the whole torque, so that its direction stays. And test large turns in a simulation with the real limits, because the proof doesn't cover them.

## recap | What stays

[recap.1 | normal | -]
Let's look back. The error is one arrow, the first three numbers of delta q. A spring pulls against this arrow, and a damper pushes against the rotation. That's the whole rule.

[recap.2 | normal | -]
For small errors, remember the half. For large errors, remember the marble in the bowl. The energy only goes down, so the satellite arrives.

[recap.3 | normal | -]
Then there were the twisted ropes. The sign of q four gives you the short way, and a memory keeps you from changing your mind all the time.

[recap.4 | normal | -]
And at the end, reality came in. A term that pushes without being asked, and wheels that cannot give what you want. That's why you simulate, with the real numbers.

[recap.5 | plain | -]
In the notebook, you'll write the rule yourself, with the memory, with the limit, and with the simulation around it. And first, on paper, the two gains for one axis.

[recap.6 | plain | -]
So now we can point. But many machines have to do more than that. A drone should fly to a place, and for that it has to tilt, and for that it has to turn. In the next lecture, we put loops inside loops, and we find out how four propellers share the work. See you there.
