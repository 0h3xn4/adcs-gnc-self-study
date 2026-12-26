# m02.L3 Axisymmetric torque-free motion

## open | The spinning satellite

[open.1 | normal | M&C Ch. 1, pp. 6–7 and Fig. 1.3]
Two early spacecraft that flew to Jupiter were called Pioneer ten and Pioneer eleven. Each of them carried a special instrument. It could only look at one small spot at a time, and measure how strong the sunlight was that came back from there.

[open.2 | question | -]
So how do you take a picture of a whole planet with an instrument that sees only one spot?

[open.3 | normal | M&C Ch. 1, pp. 6–7]
You let the spacecraft do the work. The Pioneers were spinning all the time. With every turn, the instrument swept once around, spot after spot, and drew one line of the picture. Then its telescope moved by a tiny step, and the next turn gave the next line. The motion of the spacecraft was part of the camera.

[open.4 | normal | M&C Ch. 1, p. 6; §3.3.3.1, p. 84]
But the spin had a second purpose, and it was even more important. A spinning body holds its direction in space. It needs no wheels for that, and no propellant. This is called spin stabilization, and it's the simplest way to control the attitude of a spacecraft.

[open.5 | normal | -]
Two questions come up at once. If the spin isn't perfect, how does the spacecraft wobble? In the last lesson, we saw the general map. Today we take the special case that matters most in practice, a body that's round about its spin axis. For this case, we can write down the motion exactly.

[open.6 | normal | -]
And the second question is, what happens when somebody pushes a spinning body? The answer is really strange when you feel it for the first time, and that's the reason why spinning things are so steady.

[open.7 | normal | -]
From the last two lessons, you need three things. Angular momentum is the inertia matrix times the rate. Without a torque, the arrow H stands still in space. And Euler's equations tell you how omega changes in the body.

[open.8 | key | -]
By the end, you will be able to do four things. Describe the wobble of a round body, seen from the body and seen from space. Say which angle engineers mean by the nutation angle. Name the pieces of the exact solution that you'll use to test your simulator. And say how a spinning body reacts to a push, and what that costs.

## round | 1 · Coins and pencils

[round.1 | normal | M&C §3.3.3.1, p. 87]
Every body has three principal moments. In general, all of them are different, and then the motion is complicated. But many things in engineering are round about one axis. A rocket stage, a drum, a spinning top. For these, the two moments across the axis are equal.

[round.2 | normal | M&C §3.3.3.1, p. 87; §3.3.4.1, p. 90]
Such a body is called axisymmetric. We put b three along the axis of symmetry. The moment about it is the axial moment, and we write it as I a. The other two are equal, and we call them the transverse moment, I t. Transverse simply means across.

[round.3 | question | -]
Does the body have to be perfectly round for that? What about a satellite in the shape of a square box?

[round.4 | normal | -]
It doesn't have to be round. If a square box is evenly filled, the two moments across are equal as well. The equations of motion know nothing about corners. They only see the three moments. So for our purposes, a square tower and a round tower are the same thing.

[round.5 | normal | M&C §3.3.4.1, p. 94, Fig. 3.4]
There are two families. If the axial moment is the larger one, the body is flat, like a coin. The word for it is oblate. If the axial moment is the smaller one, the body is long, like a pencil. That's called prolate.

[round.6 | normal | M&C §3.3.3.2, p. 88]
You already know why this difference matters. When energy gets lost, only the spin about the axis with the largest moment survives. For the coin, that's the axis of symmetry. For the pencil, it isn't. That's why many spinning satellites look more like a drum than like a pencil.

[round.7 | normal | M&C §3.3.5.1, p. 100]
And there's another round body that you know. Every reaction wheel. So what we learn today is not only about old satellites. It's also about the small disks inside the modern ones.

[round.8 | key | M&C §3.3.4.1, pp. 90 and 94]
An axisymmetric body has two equal moments across its axis. A coin has the larger moment about its axis, and a pencil has the smaller one.

## body | 2 · The wobble, seen from the body

[body.1 | normal | -]
We begin on board. Imagine that you sit on the satellite, on the axis b three, and you have three gyros. They show you the three components of omega. The satellite spins about b three, but not perfectly. There's a small rate across the axis as well. What do the gyros show over time?

[body.2 | normal | M&C §3.3.4.1, p. 90, Eq. (3.94c)]
Let's start with the third gyro. In Euler's equations, the change of the third rate contains the difference between the first two moments. But these are equal, so the difference is zero. The spin rate about the axis doesn't change at all. It isn't nearly constant. It is exactly constant.

[body.3 | normal | M&C §3.3.3.1, p. 87; §3.3.4.1, pp. 90–91]
Now the other two. Think of the map from the last lesson, with the sphere and the ellipsoid. If two moments are equal, then the ellipsoid is round about b three. And if you cut a sphere with a body that's round about the same axis, you get circles. So the tip of H moves on a circle around b three. And omega does the same.

[body.4 | normal | M&C §3.3.4.1, pp. 90–91, Eqs. (3.97) and (3.100)]
We split omega into two parts. One part along the axis, which is constant. And one part across, which we call the transverse rate. The transverse part keeps its length, and it turns around the axis like the hand of a clock, with a constant speed.

[body.5 | normal | -]
So the first two gyros show two waves. When one is at its peak, the other one goes through zero. Both have the same height, and the same period. If you ever see such a pair of waves in the data of a satellite, together with a steady third rate, you know what you're looking at.

[body.6 | normal | M&C §3.3.4.1, p. 91; §3.3.3.1, p. 85 and footnote 7]
This wobble is called nutation. And the speed of the clock hand is the body nutation rate. We write it as lambda. It depends on the two moments and on the spin rate, and on nothing else. The size of the wobble doesn't matter. You'll find the formula yourself, in derivation D five. It takes only a few lines.

[body.7 | question | M&C §3.3.4.1, p. 91]
Here is something to think about first. What if all three moments are equal? A perfect ball is like that. What does the clock hand do then?

[body.8 | normal | M&C §3.3.4.1, p. 91]
It stands still. In a ball, every axis is a principal axis. H and omega are always parallel, whichever way it turns, so there's nothing that could wobble. When you have your formula for lambda, try it with equal moments. If the result isn't zero, look for the mistake.

[body.9 | normal | M&C §3.3.4.1, p. 91]
Now the direction. For a coin, the clock hand turns in the same sense as the spin. For a pencil, it turns in the opposite sense. In this course, lambda is positive when the hand turns to the right about plus b three. That means, the way your fingers curl when the thumb of your right hand points along b three.

[body.10 | normal | M&C §3.3.4.1, pp. 90–91]
And a warning about signs, once again. Our main book defines this rate with the opposite sign. Both are fine, as long as you know which one you're using. When you compare your result with somebody else's, compare the definitions first.

[body.11 | key | M&C §3.3.4.1, pp. 90–91]
Seen from the body, the spin rate is constant. The transverse rate keeps its size, and it runs around the axis with a constant speed.

## space | 3 · The wobble, seen from space

[space.1 | normal | -]
Now we leave the satellite, and watch it from outside. That is what the people on the ground care about. Where does the axis point, and where does the antenna point?

[space.2 | normal | M&C §3.3.1, p. 79, Eq. (3.58)]
We begin with the one thing that doesn't move, and that's H. There's no torque, so the arrow H stands still in space. We draw it straight up. It's the pole around which everything else will happen.

[space.3 | normal | M&C §3.3.4.1, p. 91, Eq. (3.101)]
There are three arrows now. H, omega, and the axis b three. And for a round body, these three always lie in one plane. You could lay a sheet of cardboard through all of them, at any moment. Why that has to be so is a question in the lesson. Write H and omega in components, and you'll see it.

[space.4 | normal | M&C §3.3.4.1, p. 92, Eq. (3.106)]
The angle between H and the axis b three has a name. It is the nutation angle, and we write it as theta. It tells you how far the axis is away from the place where it should be. And without a torque, this angle stays constant.

[space.5 | normal | M&C §3.3.4.1, pp. 92–93]
So the axis keeps a constant distance from H, but it doesn't stand still. The whole sheet of cardboard turns around H, with a constant rate. The axis b three goes with it, and it draws a cone in space. Like a spinning top that leans over a bit, and slowly goes around.

[space.6 | normal | M&C §3.3.4.1, pp. 92–93, Eq. (3.111)]
We call this rate the inertial precession rate. Our main book calls the same thing the inertial nutation rate, so please don't get confused. You'll find it in derivation D six. The idea is simple. You split omega into two arrows. One along H, and one along b three. They aren't at right angles, but that doesn't matter.

[space.7 | normal | M&C §3.3.4.1, pp. 92–93]
What do these two parts mean? The part along H carries the whole body around H. The part along b three turns the body about its own axis at the same time. Think of the Earth. It goes around the Sun, and it turns about itself. Two simple motions with constant rates, and together they look complicated.

[space.8 | normal | M&C §3.3.4.1, p. 92, Eq. (3.106)]
How do you compute the angle theta? You know the component of H along the axis. It's the axial moment times the spin rate. Divide it by the length of H, and you have the cosine of theta.

[space.9 | normal | -]
Let's take a coin, with a transverse moment of ten, and an axial moment of eighteen. It spins with zero point five, and the transverse rate is zero point six. Then H has nine along the axis, and six across. Its length is ten point eight. Nine divided by ten point eight is zero point eight three. So theta is thirty four degrees.

[space.10 | question | -]
And now, be careful. The gyros give you omega, and omega also makes an angle with the axis. Can you take that angle for the nutation angle?

[space.11 | normal | M&C §3.3.4.1, pp. 92–93, Eqs. (3.106) and (3.114)]
No. It's a different angle. Here's a pencil. Transverse moment ten, axial moment four. The spin is zero point five, and the transverse rate is zero point four. Omega is thirty nine degrees away from the axis. But the angular momentum has two along the axis and four across, and that makes sixty three degrees.

[space.12 | normal | -]
So if you take the wrong angle, you'd think that the satellite is off by thirty nine degrees, while in reality its axis draws a cone with sixty three. The nutation angle always belongs to H. For the coin, think about which of the two is larger. That's one of the questions at the end of the lesson.

[space.13 | normal | M&C §3.3.4.1, p. 92, Eq. (3.106)]
And one detail for your program. If the body spins the other way around, its spin rate is negative. Then the axis b three points away from H, and theta is larger than ninety degrees. Use a function that can return such an angle.

[space.14 | key | M&C §3.3.4.1, pp. 91–93]
Seen from space, H stands still. The axis of the body goes around it on a cone, with a constant angle and a constant rate.

## cones | 4 · Two cones that roll

[cones.1 | normal | -]
We've described the same motion twice. From the body, omega goes around the axis b three. From space, omega and b three go around H. There's a picture that joins both, and once you have seen it, you'll always be able to imagine this motion.

[cones.2 | normal | M&C §3.3.4.1, p. 93]
We begin with the view from the body. Omega goes around b three with a constant angle. So it draws a cone, and this cone is fixed to the body. We call it the body cone. You could make it out of paper, and glue it to the satellite.

[cones.3 | normal | M&C §3.3.4.1, p. 93]
Now the view from space. There, omega goes around H, again with a constant angle. So it draws a second cone. This one stands still in space, and we call it the space cone.

[cones.4 | question | -]
Omega lies on the first cone, and it lies on the second cone, at the same time. So how do the two cones sit next to each other?

[cones.5 | normal | M&C §3.3.4.1, p. 93]
They touch each other along one line, and that line is omega. And what do we know about the line of omega? It's the axis about which the body turns at this very moment. The points of the body on this line have no speed. So the paper cone doesn't slip there. It rolls.

[cones.6 | normal | M&C §3.3.4.1, p. 93]
That's the whole picture. The body cone rolls on the space cone, without slipping. Like an ice cream cone that you put on its side, and that rolls around another cone standing upright. And the satellite is glued to the rolling one.

[cones.7 | normal | M&C §3.3.4.1, p. 94 and Fig. 3.4]
For the pencil, the two cones sit side by side. The body cone rolls on the outside of the space cone. For the coin, the picture looks different, and I won't show it to you yet. In the notebook you can switch between the two shapes. Try to predict the picture before you look at it.

[cones.8 | question | -]
What happens to the two cones, if the satellite spins perfectly, exactly about its axis?

[cones.9 | normal | M&C §3.3.4.1, pp. 92–94, Eqs. (3.107) and (3.114); §3.3.3.1, p. 85]
Then omega, H and b three are all on the same line. Both cones close up, and only that line is left. Nothing rolls, and nothing wobbles. This is what the engineers want. And a damper that takes energy out of the wobble brings a satellite of the coin type closer and closer to this state.

[cones.10 | key | M&C §3.3.4.1, p. 93]
The body cone rolls without slipping on the space cone. They touch along omega, the axis about which the body turns at that moment.

## exact | 5 · An exact solution, and what it is good for

[exact.1 | normal | -]
In the last lesson, we built an equation for the simulator. The computer solves it in small steps, and every step has a small error. So how do you find out if your program is right? You need a case where you know the exact answer. And we have just found one.

[exact.2 | normal | M&C §3.3.4.1, pp. 91–92, Eqs. (3.108) and (3.110)]
The motion of a round body consists of two turns, and each of them has a constant rate. The first is about the angular momentum, and this axis is fixed in space. The second is about b three, and this axis is fixed in the body. If a rate is constant, then the angle is rate times time. There's nothing left to integrate.

[exact.3 | normal | M&C §3.3.4.1, pp. 91–92]
So you can write down the attitude for any time, in one line. It's a product of three matrices. One for the attitude at the beginning. One for the turn about H. And one for the turn about b three. If you'd like to know where the satellite points after one hour, you put in one hour. No steps, and no errors that add up.

[exact.4 | question | -]
A product of three matrices. By now, you should hear an alarm bell. What is the question that you have to ask?

[exact.5 | normal | -]
The order. We've seen it with the book in the first lesson of the course. If you turn things about different axes, the order decides about the result. I won't tell you the right order here, because finding it is the main task of this lesson.

[exact.6 | normal | -]
But I can tell you how to think about it. Ask for each turn, in which frame does its axis stand still? One axis belongs to the outside world, and the other one belongs to the body. And remember where the newest turn goes when you use body axes. Then test your idea. Take the derivative, and see if you get omega back.

[exact.7 | normal | -]
And then you have a very sharp tool. You let your simulator run with a round body, and you compare it with the exact solution. If the two come apart slowly, your steps are too long. If they come apart at once, there's a mistake in the equations, or in the order of the matrices.

[exact.8 | normal | -]
Of course your real satellite isn't perfectly round. That doesn't matter. You test the program with the round body, and then you change three numbers. The code is the same. In the next lesson, we'll do exactly that.

[exact.9 | key | M&C §3.3.4.1, pp. 91–92]
For a round body without torque, the attitude is a product of three rotations, with angles that grow evenly in time. That gives you an exact test for your simulator.

## push | 6 · What happens when you push

[push.1 | normal | -]
Until now, nobody has touched the satellite. Now we push. And for that, I'd like you to imagine the front wheel of a bicycle, taken out of the fork. You hold it by its axle, with one hand on the left and one on the right. Somebody gives it a good spin, so that it runs forward, as if it wanted to roll away from you.

[push.2 | question | -]
Now you try to tilt the wheel. You push your right hand up, and your left hand down. What will the wheel do?

[push.3 | normal | -]
If it isn't spinning, it does what you want. It tilts. But when it's spinning, something else happens. The left end of the axle comes towards you, and the right end moves away. The wheel turns to the left, as if you were steering a bicycle around a corner. You push up and down, and it moves forward and back.

[push.4 | normal | M&C §3.3.1, p. 79, Eq. (3.58)]
Let's see why. We draw the arrows. The wheel spins forward, so with the right-hand rule, H points to the left, along the axle. Now the torque. The right hand pushes up, the left hand pushes down. Curl the fingers of your right hand that way, and your thumb points towards you. So the torque arrow points towards you.

[push.5 | normal | M&C §3.3.1, p. 79, Eq. (3.58)]
And now the rule from the last lesson. The torque tells you how H changes. So in a short time, H gets a small piece added, and this piece points along the torque. Towards you. An arrow that points to the left, plus a small arrow that points towards you. The sum still points mostly to the left, but it has turned a little towards you. And the axle goes with it.

[push.6 | normal | -]
So H follows the torque arrow, and not the force. The torque arrow is always at a right angle to the force. And that is why the motion seems to come out at the wrong side. There is nothing mysterious in the wheel. It's the same law as for everything else that turns. We are just not used to a body that already has so much H.

[push.7 | normal | -]
Some numbers. The wheel has a moment of zero point one, and it turns with twenty radians per second. That's about three turns per second. So H is two. Your hands make a torque of two newton metres. In every second, H changes by two, sideways. So it turns by about one radian per second. You can feel that very clearly.

[push.8 | normal | M&C §3.3.3.1, p. 85, Eq. (3.82)]
From this, we get a simple rule for any spinning body. If the torque is at a right angle to H, then H turns, and its length stays the same. And the rate of this turn is the torque, divided by H. A large H turns slowly. A small H turns quickly.

[push.9 | question | -]
A thruster on a spinning rocket stage fires for two seconds. In which direction does the axis move? You have everything you need now. Draw the force, then the torque, and then H. You'll find this question at the end of the lesson, and you should answer it before you read on there.

[push.10 | key | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.3.1, p. 85, Eq. (3.82)]
H moves in the direction of the torque arrow, and not in the direction of the force. It turns with the rate torque divided by H.

## stiff | 7 · What the spin buys, and what it costs

[stiff.1 | normal | -]
Now we use this for a satellite. In orbit, there are always small torques, from the thin air, from sunlight, from gravity. Say zero point zero one newton metres. That's very small. It acts for one hundred seconds, across the axis.

[stiff.2 | normal | -]
First, a satellite that doesn't spin. Its moment is ten. The torque makes it turn faster and faster, and after one hundred seconds, that's five radians. That's almost three hundred degrees. It has nearly turned over completely, from a torque that you wouldn't even feel with your hand.

[stiff.3 | normal | M&C §3.3.3.1, p. 85, Eq. (3.82)]
Now the same satellite, but it spins, and its angular momentum is five. Torque times time is one. One divided by five is zero point two radians. So the arrow H has turned by eleven degrees. And with an angular momentum of fifty, it's one single degree.

[stiff.4 | normal | -]
Look at the difference in time, too. Without the spin, the angle grows with the square of the time. If you wait ten times longer, it gets a hundred times larger. With the spin, the angle only grows evenly. And when the torque stops, the turning stops as well. The other satellite would go on turning.

[stiff.5 | normal | M&C §3.3.3.1, pp. 84–85]
This is called gyroscopic stiffness. The spin doesn't make the satellite immune. It drifts, but slowly, and you know in advance where it goes. For a small satellite, or for a rocket stage that has to keep its direction for a while, that can be all the control you need.

[stiff.6 | normal | M&C §3.3.8, p. 116]
And you don't have to spin the whole satellite. It's enough if something inside spins. A single wheel that always keeps running gives you a constant H. That's called a momentum bias. In a satellite that looks at the Earth, a large enough momentum bias holds the axes for roll and yaw, while the satellite itself still turns slowly and keeps facing the ground.

[stiff.7 | question | -]
It sounds as if you get stability for free. What do you think is the price?

[stiff.8 | normal | M&C §3.3.3.1, p. 85, Eq. (3.82)]
The stiffness doesn't ask who is pushing. If you want to point the axis somewhere else, you are pushing against your own angular momentum. Take the satellite with fifty, and turn its axis by ninety degrees, with a torque of zero point one. It takes about thirteen minutes, and the thrusters have to push in the right direction all the time.

[stiff.9 | normal | M&C Ch. 1, p. 7]
And there's a second price. A spinning satellite can't keep a telescope on one star, or an antenna on one city, unless they look along the axis. So spin is a good choice, if you want to hold one direction for a long time, or if you want to scan the sky. It's a bad choice, if you need to look here now, and there in five minutes.

[stiff.10 | key | M&C §3.3.3.1, pp. 84–85, Eq. (3.82)]
A large angular momentum makes the axis stiff against small torques. But the same stiffness works against you when you want to move it.

## recap | Recap

[recap.1 | normal | M&C Ch. 1, pp. 6–7]
Think of Pioneer once more, on its long way to Jupiter. It spins quietly, and its H points to the same place, day after day. If the spin is perfect, the axis lies on H. If it isn't, the axis goes around H on a small cone.

[recap.2 | normal | M&C §3.3.4.1, pp. 90–93]
For a round body, this motion is regular. On board, the spin rate is constant, and the transverse part runs around like the hand of a clock. From outside, the axis draws a cone around H, and the angle to H is the nutation angle. And both views are joined by the picture of the two rolling cones.

[recap.3 | normal | M&C §3.3.3.1, p. 85, Eq. (3.82)]
If you push, H follows the torque, not the force. The larger your H, the more slowly it turns. That's the whole secret of the gyroscope.

[recap.4 | normal | -]
Now it's your turn. In derivation D five you find the speed of the clock hand, and in D six how fast the cone goes around. Then you write the exact solution. Take your time with the order of the matrices, because the rest of the module needs it.

[recap.5 | normal | -]
In the next lesson, we let the computer do the work. We'll ask how small the time steps must be, and how you can trust a result when there's no exact solution. And we'll meet the one torque that no satellite can escape, the torque that gravity makes. See you there.
