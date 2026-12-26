# m01.L2 Euler angles and gimbal lock

## open | Euler angles and gimbal lock

[open.1 | normal | NASA TN D-8227, p. 5]
On the way to the Moon, the Apollo spacecraft needed to know which way it was pointing. Part of the answer was a small platform inside the spacecraft. It hung in three rings, one inside the other, so that the spacecraft could turn around it while the platform kept its direction in space.

[open.2 | normal | NASA TN D-8227, p. 5]
The designers knew that three rings have a weak spot. In certain positions the rings line up in an unlucky way, and the platform can no longer turn freely. This is called gimbal lock. A fourth ring would have avoided it. But three rings were simpler, lighter and cheaper. So they stayed with three, and planned to avoid the danger with operating procedures, and with a warning when it came close.

[open.3 | normal | -]
You might think this is a mechanical problem from the nineteen sixties, and that modern software has nothing to do with it. But the same thing is hidden in the mathematics. As soon as you describe an attitude with three angles, you have built those three rings out of numbers. And your software can run into the same lock.

[open.4 | normal | -]
In this lecture we first learn to use the three angles, because you will meet them everywhere. Then we go looking for the lock. We will see where it comes from, what it does to your numbers, and why no clever trick makes it go away.

[open.5 | normal | -]
You are in Module one, lesson two. Let me quickly remind you of what we built last time, because we need it straight away. We had a grey frame N, fixed among the stars, and a coloured frame B, attached to the spacecraft. The attitude matrix A B N takes the numbers of a vector in N, and returns its numbers in B.

[open.6 | normal | M&C §2.4, pp. 26–27; §2.9.6, p. 55]
We also built three simple rotations, R one, R two and R three. Each one turns the frame about a single axis. And we learned how to combine turns. You multiply the matrices, the first turn stands on the right, and each new turn goes on the left. That is everything you need for today.

[open.7 | normal | -]
We ended with a complaint. The matrix has nine numbers, but an attitude has only three degrees of freedom. Nobody wants to read nine numbers on a screen, or type them into a command. So let's see if three will do.

[open.8 | key | -]
By the end, you will be able to do four things. Build the attitude matrix from yaw, pitch and roll. Get the three angles back out of a matrix, without ending up in the wrong quadrant. Connect the speed of the angles to the rotation rate of the spacecraft. And explain gimbal lock, so that somebody else understands it.

## three | 1 · Three turns in a row

[three.1 | normal | -]
Think of a small paper plane in your hand. The nose is axis one. The right wing is axis two. And axis three points down, out of the belly. Check it with your right hand, and you will find that this is a proper right-handed frame.

[three.2 | normal | M&C §2.9.6, p. 55]
There are three natural ways to turn it. Turn it about axis three, and the nose swings left or right. That is yaw. Turn it about axis two, and the nose goes up or down. That is pitch. Turn it about axis one, and the wings tilt while the nose keeps its direction. That is roll. The words come from ships, then aircraft took them over, and later spacecraft.

[three.3 | normal | M&C §2.9.6, p. 55]
On a spacecraft that looks at the Earth, it works in the same way. The roll axis lies close to the direction of flight. The yaw axis lies close to the direction down to the Earth. And the pitch axis is the one that is left.

[three.4 | normal | M&C §2.9.6, p. 52, Eq. (2.152)]
Now comes the idea of Euler angles. You can reach any attitude with three of these turns, one after the other. But there is an important detail. Each turn is made about an axis of the plane as it is now, and not about the axis where it was at the start.

[three.5 | normal | M&C §2.9.6, p. 55]
Watch it once, slowly. We start lined up with the grey frame. First we yaw by forty degrees, about axis three. The nose has moved to the side, and the wings have moved with it. Now we pitch by thirty degrees. We use axis two where it is now, after the yaw. The nose goes up. And finally we roll by twenty degrees, about axis one in its newest position. This is called the three two one sequence, because it uses axis three, then two, then one.

[three.6 | question | -]
You already know how to write each of these turns as a matrix, and how to combine them. So which of the three matrices stands on the right?

[three.7 | normal | M&C §2.9.6, p. 55, Eq. (2.164)]
It is the yaw matrix, because yaw comes first. A B N equals R one of roll, times R two of pitch, times R three of yaw. If you read it from left to right, it looks backwards. But think of the vector standing at the right end. It meets yaw first, then pitch, and then roll.

[three.8 | normal | -]
Let's push some numbers through it. Take the arrow from the last lecture, zero point six, zero point eight, zero point nine. Yaw by forty degrees mixes the first two numbers and leaves the third one alone. We get zero point nine seven, zero point two three, and still zero point nine.

[three.9 | normal | -]
Pitch by thirty degrees mixes the first and the third number, and leaves the second one alone. That gives zero point three nine, zero point two three, one point two seven. And roll by twenty degrees mixes the last two. The result is zero point three nine, zero point six five, one point one one. That is our arrow, seen from the body. Each turn leaves exactly one number alone, the one that belongs to its own axis.

[three.10 | key | -]
Three two one means yaw first, then pitch, then roll, each about the axis where it is now. In the matrix product, the first turn stands on the right.

## names | 2 · Which three angles do you mean?

[names.1 | normal | -]
Imagine a colleague sends you a message. The attitude is ten, twenty, thirty degrees. Could you build the matrix from that? You couldn't, and it is worth looking at why, because it is such an easy mistake to make.

[names.2 | normal | -]
The first problem is the order. We saw with the book in lesson one that the order of two turns changes the result. With three turns it is the same. Here is the plane after yaw, pitch and roll. And here it is with exactly the same three angles, but with the roll first and the yaw last. The nose ends up in a different place.

[names.3 | normal | M&C §2.9.6, p. 54]
How many orders are there? You can choose any of three axes for the first turn. For the second turn you must take a different axis, because two turns in a row about the same axis are really just one turn. That leaves two choices. For the third turn there are again two choices. Three times two times two makes twelve. So there are twelve different sequences, and our main book lists all of them.

[names.4 | normal | M&C §2.9.6, pp. 54–55; Vallado §2.6, p. 119]
They come in two families. In six of them, all three axes are different, as in three two one. In the other six, the last axis is the same as the first, as in three one three. That one is often used for spinning spacecraft. You will also meet it again in Module three, where three angles describe how an orbit lies in space.

[names.5 | normal | M&C §2.9.6, p. 55]
The second problem is the names. In this course, phi is roll, theta is pitch and psi is yaw, and many authors do the same. But our main book, by Markley and Crassidis, names the angles by their position in the sequence. Their phi is always the first angle. In a three two one sequence that is yaw, so their phi is our psi. Neither of them is wrong. You just have to know which one you are reading.

[names.6 | plain | -]
So here is a habit that will save you a lot of time. Never send three angles alone. Send the sequence, the name of each angle, the unit, and which frame you start from and which one you end in. It is one extra line, and it takes away all the guessing.

[names.7 | key | -]
Three numbers are not yet an attitude. They only become one when you also know the sequence and the names.

## backwards | 3 · From the matrix back to the angles

[backwards.1 | normal | -]
Now the other direction. Your attitude filter gives you a matrix, and the operator wants to see the yaw, the pitch and the roll on the screen. So how do you get the angles out?

[backwards.2 | normal | M&C §2.9.6, p. 55, Eq. (2.164)]
The way to find out is to multiply the three matrices once by hand, with letters and not with numbers. Do that on paper, it is derivation D two in the lesson. You get nine expressions. Most of them are long, but the first row and the third column stay short. And those are the ones we use.

[backwards.3 | normal | M&C §2.9.6, p. 57, Eqs. (2.171)–(2.172)]
In one place, the pitch angle stands alone, inside a sine. So you get pitch from a single entry, with the inverse sine. In two other places, you find the sine and the cosine of yaw, both multiplied by the same factor. When you compare the two, that factor drops out, and yaw is left. For roll it works the same way, with two more entries.

[backwards.4 | normal | -]
How do you get an angle from its sine and its cosine? At school you may have learned to divide the first by the second, and take the inverse tangent. It works on paper. But look at what happens with real numbers.

[backwards.5 | normal | -]
Say the true yaw angle is one hundred and fifty degrees. Its sine is plus one half, and its cosine is minus zero point eight seven. Divide them, take the inverse tangent, and you get minus thirty degrees. That is exactly the opposite direction. The spacecraft looks backwards, and your screen says that it looks forwards.

[backwards.6 | normal | -]
What happened? When you divide, you lose information. Plus divided by minus gives minus. But minus divided by plus also gives minus. After the division, nobody can tell the two cases apart. They lie on opposite sides of the circle, and the inverse tangent simply picks one of them.

[backwards.7 | normal | M&C §2.9.6, p. 56]
The cure is not to divide at all. The function atan2 takes both numbers separately. You can think of them as the coordinates of a point. The cosine tells you how far to go to the right, and the sine tells you how far to go up. atan2 returns the angle of that point, all the way around the circle. For our example, it gives one hundred and fifty degrees.

[backwards.8 | question | -]
Now you try one. The sine is minus one half, and the cosine is minus zero point eight seven. In which quarter of the circle is the point, and what does atan2 return?

[backwards.9 | normal | -]
Both are negative, so you go left and down. That is the third quarter. atan2 returns minus one hundred and fifty degrees. The ordinary inverse tangent would have said plus thirty, and once again that is the opposite side.

[backwards.10 | normal | M&C §2.9.6, p. 57]
And what about pitch? There we only have the sine, so we can't use atan2 in the same way. But we don't have to. We simply agree that pitch stays between minus ninety and plus ninety degrees. In that range, every sine belongs to exactly one angle. We don't lose any attitudes by doing this, because yaw and roll can still go all the way around.

[backwards.11 | key | -]
Pitch comes from one entry, with the inverse sine. Yaw and roll come from two entries each, with atan2, because it keeps the quadrant.

## rates | 4 · How fast do the angles change?

[rates.1 | normal | M&C §4.7, p. 140; §3.2.6, p. 77]
So far the plane was standing still. But a spacecraft moves, and it carries gyros that measure how fast it turns. The gyros are almost always fixed to the body. So they give you three numbers, the rotation rate about b one, about b two and about b three. We call this vector omega.

[rates.2 | question | -]
It would be very convenient if those three numbers were simply the speeds of roll, pitch and yaw. Are they?

[rates.3 | normal | -]
Usually they are not. Think back to how the three turns were made. Only the last one, the roll, was made about an axis of the finished body frame. The pitch was made about axis two before the roll. And the yaw was made about axis three at the very beginning, before anything else had happened. So the three angles turn about three axes that belong to three different frames.

[rates.4 | normal | M&C §3.2.5, p. 74, Eq. (3.34)]
Fortunately, rotation rates add up like vectors. So the total rate is the sum of three arrows. There is one arrow along the roll axis, one along the pitch axis and one along the yaw axis, and each is as long as its angle is fast. If you want omega in body numbers, you have to express all three arrows in the body frame.

[rates.5 | normal | M&C §3.2.5, pp. 74–75, Eqs. (3.34) and (3.43)]
Go through them one at a time. The roll arrow already lies along b one, so nothing has to be done. The pitch arrow was there before the roll, so we have to send it through the roll matrix. The yaw arrow was there before the pitch and before the roll, so it goes through both. That is the whole formula, and you can read it as a story. Every arrow goes through the turns that came after it.

[rates.6 | normal | -]
Here is an example. The spacecraft sits at thirty degrees of pitch and twenty degrees of roll, and only the yaw angle is changing, by one degree per second. You might expect the gyros to show zero, zero, one. What they really show is minus zero point five, zero point three, and zero point eight one.

[rates.7 | normal | -]
Why is that? The turn is about n three, the original axis. But the body is tilted, so this axis runs through the spacecraft at an angle, and each of the three gyros sees a part of it. If you square the three numbers and add them up, you get one. So it is still one degree per second, just spread over three gyros.

[rates.8 | normal | M&C §3.2.5, p. 74, Eqs. (3.35) and (3.38)]
Now we need the other direction. The gyros give us omega, and we want to know how fast the three angles change, so that we can keep them up to date. We can write our formula as one matrix M, times the three angle speeds. To turn it around, we need the inverse of M. You will find that inverse yourself, in derivation D three.

[rates.9 | key | -]
The rate of the body is the sum of three arrows, one for each angle, each along its own axis. To get the speeds of the angles, you need the inverse of that map. And that inverse is where the trouble starts.

## lock | 5 · Gimbal lock

[lock.1 | normal | -]
Take the paper plane once more. Start with the nose level, and find the two axes we need. The yaw axis is the vertical line. It belongs to the first turn, so it stays vertical, whatever the plane does later. The roll axis runs along the nose. At the moment, the two are perpendicular.

[lock.2 | normal | -]
Now pitch the nose up. Thirty degrees, sixty degrees, eighty degrees. Watch the roll axis. It moves with the nose, and it comes closer and closer to the vertical line. At ninety degrees the nose points straight up.

[lock.3 | question | -]
In this position, turn the plane about its yaw axis. Then turn it about its roll axis. What is the difference between the two?

[lock.4 | normal | M&C §2.9.6, pp. 57–58, Eq. (2.173)]
There is none. Both of them turn the plane about the same vertical line. Two of your three angles now do the same job. If somebody shows you the final attitude, you can no longer say how much of it was yaw and how much was roll. Only one combination of the two can be found. That is gimbal lock.

[lock.5 | normal | -]
And something else is missing. Try to tip the plane over sideways, towards one of its wingtips. Pitch can't do it, because pitch moves the nose in the other direction. Yaw and roll can't do it either, because both of them only spin the plane about the vertical line. The plane itself could make that move easily. But no small change of your three angles describes it.

[lock.6 | normal | M&C §3.2.5, p. 74, Eqs. (3.36)–(3.37)]
You can see the same thing in the matrix M. Its determinant has the size of the cosine of the pitch angle. At zero pitch that is one, and everything is fine. At ninety degrees it is zero. Then M has no inverse, and the formula that should give you the speeds of the angles divides by zero.

[lock.7 | normal | -]
You may say that you will never be at exactly ninety degrees. True. But the trouble starts earlier, and there is a nice way to see it. Picture the Earth, and imagine that you walk east at a constant speed. At the equator, your longitude changes slowly. Close to the North Pole, the circle around the Earth is so small that you walk through all the longitudes in a few minutes. Your speed is the same as before, and yet your longitude is racing.

[lock.8 | normal | -]
Nothing is wrong with the ground at the pole. You can walk across it without noticing anything. The problem belongs to the longitude, the number that we chose to describe where we are. Gimbal lock is the same kind of problem. Pitch plays the role of latitude, and yaw plays the role of longitude.

[lock.9 | normal | M&C §3.2.5, p. 75]
Let's compute it. We give the spacecraft one small, constant rotation rate, keep the roll angle at twenty degrees, and look at the yaw angle for different values of pitch. At sixty degrees of pitch, yaw changes by one point two degrees per second. At eighty degrees it is three point five. At eighty nine degrees it is already about thirty five. The spacecraft itself turns just as slowly as before. Only the angle is racing.

[lock.10 | normal | -]
Imagine what that does to software. A controller that works with these angles sees a huge yaw rate, and tries to stop it. A program that adds up the angles in small time steps makes bigger and bigger errors. All of that happens while the real spacecraft turns gently, without any problem.

[lock.11 | question | -]
Here is a question you should be able to answer now. A spacecraft with body-fixed gyros pitches through ninety degrees. Does anything break?

[lock.12 | normal | M&C §3.2.5, p. 75; NASA TN D-8227, p. 5]
The spacecraft is fine. Only its description breaks down, the three numbers in the software. It is different for a platform in real rings, as on Apollo. There, the three angles are the positions of real moving parts. The formula asks a ring to turn infinitely fast, and no ring can do that. So for a gimbal platform, the lock is a physical fact.

[lock.13 | key | -]
At ninety degrees of pitch, yaw and roll turn about the same line. One direction is lost, and close to it the angle rates grow without limit. On a spacecraft without gimbals, this happens only in the description.

## escape | 6 · Can we avoid it?

[escape.1 | normal | -]
When people see this for the first time, they usually try to be clever. Can't we just use another sequence? There are twelve to choose from. Maybe one of them has no lock.

[escape.2 | normal | M&C §2.9.6, pp. 56–57]
Unfortunately, all of them have one. In every sequence, the middle turn can bring the first axis and the last axis onto the same line. With a different sequence, this happens at a different angle. So you can move the lock to a place where your mission never goes. Sometimes that is good enough. But it is still there.

[escape.3 | normal | M&C §2.9.2, p. 45]
Then maybe we need different numbers, not angles but something smarter. That doesn't help either. It has been proved that no set of three numbers can describe all attitudes without a bad point somewhere. It is a property of rotations, so you can't engineer your way around it. The same thing happens on the globe. With two numbers, latitude and longitude, there is always a pole.

[escape.4 | normal | M&C §7.6, p. 313]
So we have a choice. With three numbers, we have to live with a bad point. If we want no bad point, we need more than three. The nine numbers of the matrix would do, but there is something much better in between. It is called the quaternion. It uses four numbers, it has no bad point, and it is what our book recommends for estimating and controlling an attitude.

[escape.5 | normal | M&C §2.9.6, p. 55; p. 56]
Does that make Euler angles useless? Not at all. For a person, yaw, pitch and roll are much easier to understand than a quaternion. They are very common for spacecraft that look at the Earth. And when the angles are small, the formulas become very simple. So a good rule of thumb is this. Let the software work with quaternions, and show the angles to people.

[escape.6 | key | -]
Every set of three numbers has a bad point somewhere. Euler angles are good for people, and quaternions are good for computers.

## recap | Recap

[recap.1 | normal | -]
Let's look back at the whole path. We wanted fewer than nine numbers. With yaw, pitch and roll we found three that you can really picture. Three turns, one after the other, each about the axis where it is now.

[recap.2 | normal | M&C §2.9.6, pp. 55–57]
To build the matrix, you multiply the three simple rotations, with the first turn on the right. To go back, you take pitch from one entry with an inverse sine, and yaw and roll from two entries each with atan2. And you always write down which sequence you used.

[recap.3 | normal | M&C §2.9.6, pp. 57–58; §3.2.5, pp. 74–75]
Then we let the spacecraft turn, and found that the angle speeds are not the gyro readings. Each angle turns about its own axis. At ninety degrees of pitch, two of these axes fall onto one line, and the description breaks down. It is like the longitude at the North Pole.

[recap.4 | normal | -]
Now go and see it for yourself. Open the Euler explorer in the lesson, set the pitch to ninety degrees, and move yaw and roll. Find out which combination leaves the plane exactly where it is. Then do the two derivations on paper, and write the three functions.

[recap.5 | normal | -]
In the next lecture we meet the quaternion. It has a reputation for being mysterious, with four numbers that nobody can picture. But you already know the most important part. Every attitude is one turn about one axis. A quaternion is just a clever way to write down that axis and that angle. See you in lesson three.
