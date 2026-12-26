# m10.L2 Closed-loop software-in-the-loop

## open | Fifty four seconds

[open.1 | normal | NASA, H. Grip, 27 May 2021]
It's May two thousand twenty one. The small helicopter Ingenuity is on its sixth flight on Mars. It's ten metres above the ground, and it takes pictures. For fifty four seconds, everything is fine. Then it begins to swing, back and forth, like a drunken bird.

[open.2 | normal | NASA, H. Grip, 27 May 2021]
It leans by more than twenty degrees. The motors work hard, first in one direction, then in the other. Nobody can help. The Earth is far away, and the signal needs minutes. The helicopter has to survive this alone.

[open.3 | question | -]
What do you think was broken? A motor? A blade? The wind?

[open.4 | normal | NASA, H. Grip, 27 May 2021]
Nothing was broken. One single picture from the camera got lost. One picture, out of many. But all the pictures after that carried the wrong time. So the computer thought, this picture is from now. And in reality, it was a bit older.

[open.5 | normal | -]
So the helicopter looked at an old picture, and it corrected an error that wasn't there any more. That made a new error. And it corrected that one, too late again. The motors were fine. The computer was fine. Only its idea of the world was wrong.

[open.6 | normal | NASA, H. Grip, 27 May 2021]
It landed safely, about five metres from its place. We'll come back to why it survived. But keep this picture in your head. A controller never sees the world. It only sees what its sensors tell it.

[open.7 | normal | -]
In the last lecture, we built a drone that obeys physics, and nothing else. It leaned by one degree, and it slid away. Today, we give it a pilot. A chain of controllers, two bad sensors, and a program that makes something good out of them.

[open.8 | key | -]
By the end of this lecture, you'll be able to build a simulation in which flight software flies a drone, and you'll know which mistake makes it worthless. You'll know why a drone needs four controllers in a row. You'll know why an accelerometer cannot feel which way is down. And at the end, we'll give our own drone the illness from Mars.

## wall | Two worlds and a wall

[wall.1 | normal | -]
Let's begin with a word that you'll hear a lot. Software in the loop. The idea is simple. You take the flight software, so the program that will fly the drone later. And you connect it with the simulator from the last lecture, instead of a real drone.

[wall.2 | normal | -]
The software says how strongly each propeller should push. The simulator calculates what the drone does. Then it invents what the sensors would measure now. And the software gets these numbers, and says the next push. It goes round and round, and that's the loop.

[wall.3 | normal | NASA Tech Briefs NPO-30689, 2004]
Engineers at NASA do that, too, for a good reason. The real computer of a spacecraft stands on an expensive test bench, and everybody has to wait for their turn. A normal computer stands on each desk. The timing isn't the same, but you can hunt for mistakes there all day long.

[wall.4 | question | -]
Now imagine that you program both sides yourself. The drone, and its pilot. They're in the same file. What's the great temptation?

[wall.5 | normal | -]
To cheat, without noticing. The simulator knows everything. The true position, the true attitude, the true mass. It's one variable away. If the pilot takes it, the flight looks wonderful. And it proves nothing, because a real drone will never whisper the truth into the ear of its pilot.

[wall.6 | normal | -]
So we build a wall. On the left side is the true world, with the true drone. On the right side is the flight software. Through the wall goes only one thing, the measurements. They come late, they have noise, and they're a bit wrong.

[wall.7 | normal | -]
And there's a second wall, and it's easy to miss. The software knows a mass, from the data sheet. The true drone has its own mass. Maybe the battery is a bit heavier today. So you need two sets of numbers. What the drone is, and what the software believes.

[wall.8 | plain | -]
It's like an exam. The simulator is the examiner, who has the solutions on the desk. The software is the student. You may ask the student anything. But if the solutions are on the wrong side of the table, the grade is worth nothing.

## chain | Four bosses in a row

[chain.1 | question | -]
So now the pilot. You want the drone to fly one metre to the north. But you only have four propellers, and none of them pushes to the north. Where do you start?

[chain.2 | normal | -]
You start at the end, with the wish, and you ask yourself backwards. To go north, I need an acceleration to the north. For that, the thrust has to lean, so the drone has to lean. To lean, it has to turn. And to turn, it needs a turning force. And that, the propellers can do.

[chain.3 | normal | FBS §15.4, p. 15-18]
Each step of this chain gets its own controller. The first one looks at the position, and it asks for an acceleration. The next one turns this into an attitude. The third one looks at the attitude, and it asks for a rate. The last one looks at the rate, and it asks for a turning force. That's called a cascade.

[chain.4 | normal | -]
It works like a company. The boss says, I want to be there. The next one says, then we have to lean. The next one says, then turn faster. And the last one just works. Nobody jumps over a level, and each one only talks to the next one.

[chain.5 | question | -]
Why don't you use one large controller, that goes directly from the position to the propellers? What do you win with all these levels?

[chain.6 | normal | FBS §15.4, p. 15-19]
You win small problems. A gust of wind turns the drone a bit. The inner controller sees that in the gyro at once, and it's repaired before the position has noticed anything. The boss never hears of it. And each controller on its own is simple. You had them in Module seven.

[chain.7 | normal | FBS Example 12.9, pp. 12-27, 12-28]
But there's one condition. The inner levels have to be much faster. If the boss changes the plan each second, and the worker needs a minute, you get chaos. The book has a flying machine as an example. There, the inner loop is ten times faster than the outer one.

[chain.8 | normal | FBS Example 12.9, p. 12-27]
Then something nice happens. The boss may think that the wish is fulfilled at once. I say, lean by five degrees, and it leans. That isn't quite true, but it's true enough. So you can design the outer controller, as if the inner one was perfect.

[chain.9 | question | -]
You have four controllers with a dozen numbers to choose. Which one do you tune first?

[chain.10 | normal | FBS §15.4, p. 15-19]
The innermost one. First the rate, until the drone follows it quickly and calmly. Then the attitude. And only then the position. If you begin outside, you tune against something that keeps changing. So, from the inside to the outside.

[chain.11 | key | -]
Four levels. Position, attitude, rate, and the propellers. The inner ones are fast, the outer ones are slow. And you tune from the inside to the outside.

## hold | Stay where you are

[hold.1 | normal | -]
Let's go through the levels, from the outside. The first one gets the wanted place and the measured place. The difference is the error. In Module seven, you had the three parts that make something good out of it. P, I, and D.

[hold.2 | normal | -]
The P part is a spring. The further away you are, the harder it pulls you back. The D part is a brake. It pushes against the speed, so that you don't shoot over the target. And we do that three times. For north, for east, and for down.

[hold.3 | question | -]
A spring and a brake. That sounds complete. What do you need the I part for?

[hold.4 | normal | -]
Think of the second wall. The software believes that the drone has eight hundred grams. But today, it's ten percent heavier. So the thrust for hovering is ten percent too small. The drone sinks, until the spring pulls hard enough to make up for it. And there it stays.

[hold.5 | normal | -]
In our simulation, it hangs twenty five centimetres too low, and it stays there forever. The spring is happy, because it's in balance. But nobody else is. How large this error is in general, that's your derivation D three.

[hold.6 | normal | FBS §11.1, p. 11-4]
The I part doesn't accept that. It adds up the error, second after second. As long as there's a rest, it pushes a bit more. So it finds the missing thrust by itself, although nobody told it the true mass. After twenty seconds, six centimetres are left, and after forty seconds, only one.

[hold.7 | normal | -]
One more thing belongs to this level. Limits. If the target is a kilometre away, the spring wants to pull like crazy. Then the drone would lay itself on its side. So we cut the wish. Sideways, so that the drone doesn't lean too much. And in height, so that the thrust never disappears.

[hold.8 | plain | -]
So the first level is a spring, a brake, and a patient accountant. And a rule that says, don't ask for impossible things.

## point | One arrow says it all

[point.1 | normal | -]
The second level gets a wish. This acceleration, please. And it has to answer two questions. How strong should all the propellers push together? And which way should the drone lean?

[point.2 | normal | M&C §3.3.1, p. 79]
Newton answers both of them at once. The force that we need is the mass, times the wanted acceleration. But gravity also pulls. So the propellers have to hold against it, too. We subtract gravity, and what's left is the work of the propellers. One arrow.

[point.3 | normal | -]
And this arrow says it all. Its length is the thrust. And its direction is the direction of the roof, because the thrust always goes out of the roof. So you put the drone under the arrow, like a hand under a tray. Done.

[point.4 | question | -]
Is it really done? The roof points in the right direction. Is there still something that you can choose freely?

[point.5 | normal | -]
Yes. You can turn the drone around the arrow, like a carousel. The thrust doesn't notice. So the heading is free, and somebody has to choose it. For example the pilot, who wants the camera to look to the north.

[point.6 | normal | M&C §2.4, p. 27]
So now we build three arrows. The third arrow of the body is known, it points against the thrust. The first one should look towards our heading, as well as it can. And the second one stands on both of them. These three arrows, written as rows, are the attitude matrix. That's from Module one.

[point.7 | normal | -]
There's a small trap in there. The simplest way to build these arrows gives you a heading that's nearly right. As long as the drone is level, you don't see any difference. When it leans, the nose looks a bit past the target. Your check looks for that. Find the way that's exact.

[point.8 | normal | M&C §7.2, Eq. (7.2), p. 289]
Now the third level. It knows the wanted attitude and the estimated one. How do you subtract two attitudes? You don't. You ask which rotation takes you from one to the other. That's the error quaternion from Module one, delta q. Its first three numbers say around which axis, and how much.

[point.9 | question | -]
Then you turn with a rate that's proportional to that. But there's a trick question. The error is three hundred and forty degrees to the left. What do you do?

[point.10 | normal | M&C §7.2, Eq. (7.12), p. 291]
You turn twenty degrees to the right, of course. But the quaternion doesn't tell you that by itself. The two signs of a quaternion mean the same attitude, and one of them describes the long way round. So you look at the fourth number. If it's negative, you flip the sign. One line of code, and the drone never takes the long way.

[point.11 | normal | -]
And the last level gets the wanted rate, and compares it with the gyro. It's a PID again, one for each axis, and it runs the fastest. In the next lecture, we'll look at each line of it, because then we write it for a real chip.

[point.12 | normal | -]
It gives us three turning forces. Together with the thrust, that's four numbers. And from the last lecture, you know the table backwards. Four numbers in, four propellers out. That's the allocation.

[point.13 | normal | PX4 parameters CA_METHOD, MC_YAW_WEIGHT]
But a propeller cannot push with less than zero, and not with more than full power. So we cut that off. And then, what comes out isn't what you ordered. If you cut one propeller, all four numbers change. Real autopilots have clever rules for that. They sacrifice the yaw first, for example. We keep it simple, and we stay far away from the limits.

[point.14 | key | -]
One arrow gives the thrust and the lean. Only the heading is free. And the attitude controller always takes the short way.

## feel | What does a drone feel?

[feel.1 | normal | -]
Up to now, we've written, the measured attitude. As if there was a sensor for that. But there isn't. The drone has a gyro, that measures how fast it turns. And it has an accelerometer. Let's look at that one, because almost everybody gets it wrong at first.

[feel.2 | question | -]
A drone lies on the table. It doesn't move at all. What does its accelerometer show? Zero?

[feel.3 | normal | -]
No. It shows nine point eight one, upwards. Imagine a small ball that hangs between springs in a box. That's how you can think of it. On the table, the ball hangs down, and it stretches the upper spring. The sensor cannot see that gravity does this. It just feels that something pushes it up. It's the table.

[feel.4 | question | -]
And now you drop the drone. It falls, faster and faster. What does the sensor show now?

[feel.5 | normal | -]
Zero. The box and the ball fall together, so no spring is stretched. Of all moments, the one with the largest acceleration shows nothing. That's the feeling in your stomach on a roller coaster.

[feel.6 | normal | Martin & Sarras 2016, §II, p. 2]
So this sensor has the wrong name. It doesn't measure the acceleration. It measures all the forces except gravity, for each kilogram. That's called the specific force. The acceleration, minus g.

[feel.7 | normal | Martin & Sarras 2016, §I, p. 1]
Many people use this sensor as a plumb line. On the table, that works. Lean the table, and the reading leans with it. You can calculate the angle from it. So why not do the same in the air? It's written in many programs like that. But it's a rather poor idea.

[feel.8 | question | -]
Think about it with our rule. All the forces, except gravity. A drone hangs in the air, and it leans to the right. Which forces are left, if you take gravity away?

[feel.9 | normal | Martin & Sarras 2016, §II, p. 2]
Only the thrust. And the thrust always goes out of the roof. Level, or leaning, or on the side, it's always out of the roof. So the sensor sits in the drone, and it always feels the same thing. A push from below. It always says, we're level.

[feel.10 | normal | -]
You know this from a plane. It flies a wide curve, and it leans. But the coffee in your cup stays calm, and if you close your eyes, you don't notice anything. Your sense of balance is an accelerometer, too, and it's fooled in the same way.

[feel.11 | normal | Martin & Sarras 2016, §§I–II, pp. 1–2]
Is that the whole truth? Not quite. A real drone also feels the wind in its propellers. This force is small, but it's there, and there are people who use it cleverly. Our model doesn't have it. So for us, the accelerometer is blind for the lean.

[feel.12 | normal | -]
Let's test how bad it is. We let our pilot use only the accelerometer to find out which way is down. At first, it looks fine. Then the drone begins to rock, a bit more each time, and the sensor says, all is well. After six seconds, it's on the ground.

[feel.13 | key | -]
An accelerometer feels everything except gravity. In the air, that's only the thrust. So it always says, level, even when that's wrong.

## blend | Two bad witnesses

[blend.1 | question | -]
So let's throw it away. We still have the gyro. It says how fast we're turning. We know where we started. So we only have to add it all up. What's the catch?

[blend.2 | normal | -]
You know it from Module six. A gyro has a bias. It says a tiny rate, although nothing is turning. In our drone, that's about half a degree per second, on two axes. Add that up, and after ten seconds, your idea of down is wrong by seven degrees. After half a minute, it's more than twenty.

[blend.3 | normal | -]
We've tested that, too. And here comes a surprise. For half a minute, you hardly notice anything. The drone nearly stands still, because the patient accountant on the outside makes up for the wrong attitude. But you remember the limit. The first level may only ask for so much lean. When that's used up, the drone flies away. After one minute, it's four hundred metres away.

[blend.4 | normal | -]
So we have two witnesses, and both are bad. The gyro is right for a short time, and then it drifts away. The accelerometer is nonsense at each single moment. But it has one good property. If the drone stays in the same area for a long time, it has to be level on average. So over a long time, it's not so wrong.

[blend.5 | question | -]
One is good for a short time. The other is good for a long time. How would you combine them?

[blend.6 | normal | M&C §6.2.2, Eqs. (6.60)–(6.61), p. 251]
You believe the gyro, and you let the accelerometer correct it, very gently. Each step has two parts. First, you turn your estimate by what the gyro says. That's the exact step from Module one. It follows each movement at once.

[blend.7 | normal | -]
Then you ask the accelerometer. Where do you think is down? And you compare that with your own idea of down. If they don't agree, you turn your estimate a tiny bit towards the sensor. Only by a small share, and we call this share k. In our drone, that's zero point zero zero four of the difference in each step.

[blend.8 | normal | -]
And there's a doorkeeper. If the drone flies a hard manoeuvre, the reading is much larger or smaller than g. Then you know that it cannot be a plumb line now. So you don't let it in, and you only take the gyro.

[blend.9 | normal | FBS §15.4, pp. 15-23, 15-24]
That's called a complementary filter. The name has a nice reason. The slow and honest signal goes through a filter that only lets slow things through. The fast and drifting signal goes through one that only lets fast things through. And if you add the two filters, you get exactly one. They complement each other.

[blend.10 | normal | -]
How large should k be? If it's large, you believe the accelerometer more, with all its nonsense. If it's small, you believe the gyro more, with its bias. So there's no perfect number, only a good compromise. What the bias costs you, you'll calculate in derivation D four.

[blend.11 | normal | -]
Does it work? We let the same drone fly for one minute, with the same bad sensors. The idea of down is wrong by about one degree at most. Two bad witnesses, and one good answer.

[blend.12 | question | -]
But one thing stays wrong, and this filter cannot see it. Which direction can you turn, without changing where down is?

[blend.13 | normal | M&C §5.1, p. 184]
The yaw. If you turn around the vertical line, down stays down. So the accelerometer never complains, and the heading drifts away with the gyro. In our minute, it's twenty degrees. One direction is never enough for a whole attitude, you had that in Module five. For a short hover, that's all right. For a longer flight, you need a compass or a camera.

[blend.14 | plain | -]
The gyro tells the story, and the accelerometer reminds it from time to time where down is.

## rules | When is it good enough?

[rules.1 | normal | -]
Now everything is together. The drone, the sensors, the filter, and the four levels. We press start, and it hovers. It looks good. So are we finished?

[rules.2 | question | -]
What does it mean, it looks good? How would you explain that to somebody who has to sign for it?

[rules.3 | normal | -]
You need a sentence with a number in it. Before the test, not after it. That's called a requirement. Ours says, from the third second on, the drone stays within ten centimetres of its place, in each direction, with all the noise. Now anybody can check that. Yes, or no.

[rules.4 | normal | -]
We have two more. If we ask for a step of one metre, the drone has to be there after three seconds, up to fifteen centimetres. And it may shoot over by twenty five centimetres at most. And in hover, the estimated attitude has to be right within two degrees.

[rules.5 | normal | -]
Here's our own drone, with our own numbers. In hover, it stays within about three centimetres. The step is done after one point one seconds, and it shoots over by four centimetres. And the attitude is wrong by one degree at most. Three times yes.

[rules.6 | normal | -]
Two habits make such a test worth something. First, the noise comes from a random number generator with a fixed start number. So the same test gives the same flight, each time. If something goes wrong, you can go back and look. And second, the order in the loop is always the same. Measure, think, push, move.

[rules.7 | question | -]
Now you owe me something. We wanted to know what happened on Mars. How would you give our drone the same illness?

[rules.8 | normal | -]
We make the position old. The drone flies for four seconds, and everything is normal. Then the pilot gets each position a bit too late, and nobody tells the pilot. We begin with zero point one five seconds. And nothing happens. The drone hovers on, as if nothing was wrong.

[rules.9 | normal | -]
Now we take three tenths of a second. At first, you see nothing. Then there's a small swing. It gets larger with each round. After about seven seconds, the drone leans by more than twenty degrees, first to one side, then to the other. That's exactly the picture from Mars.

[rules.10 | normal | -]
You know the reason from Module seven. A delay turns the phase, and it eats up the phase margin. As long as there's some margin left, the drone stays calm. When it's used up, the correction comes at the wrong moment. Then it doesn't brake the swing, it feeds it.

[rules.11 | normal | NASA, H. Grip, 27 May 2021]
And that's also the reason why Ingenuity survived. Its engineers had given it a lot of margin, exactly for errors in the timing. And for the landing, it doesn't use the camera at all. So on the last metres, the old pictures were gone. It became calm, and it stood.

[rules.12 | key | -]
A simulation without a requirement is only a nice film. Write down the number first. Then break your drone on purpose, and find out how much it can take.

## recap | What stays

[recap.1 | normal | -]
Let's look back. There are two worlds, with a wall between them. The simulator knows the truth. The flight software knows only its sensors, and the numbers from the data sheet. If something true goes through the wall, the test is worth nothing.

[recap.2 | normal | -]
The pilot is a chain of four levels. Position, attitude, rate, propellers. Inside fast, outside slow, and you tune from the inside to the outside. One arrow gives the thrust and the lean.

[recap.3 | normal | -]
The accelerometer feels everything except gravity, so in the air, it feels only the thrust. The gyro drifts. The complementary filter believes the gyro for a short time, and the accelerometer for a long time. Only the heading stays without help.

[recap.4 | normal | -]
And good enough is a number that you write down before the test. With some margin, because on Mars, one lost picture was enough.

[recap.5 | normal | -]
Now it's your turn. In the lesson, you write all of these levels, and the filter, and the loop around them. That's a lot. So test each function alone, before you connect them. And there are the derivations D three and D four.

[recap.6 | normal | -]
Our pilot lives in Python, on a large computer. It has as much time and as many digits as it wants. The real pilot lives on a chip that's smaller than a fingernail. It has one millisecond for each step, and only about seven digits. In the next lecture, we move there. And we'll see how a clock that counts in tenths of seconds can cost lives.
