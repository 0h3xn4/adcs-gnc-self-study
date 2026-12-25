# m02.L2 Euler's equations and spin stability

## open | Why does the wing nut flip?

[open.1 | normal | Mardešić et al. 2020, p. 1]
In nineteen eighty five, the cosmonaut Vladimir Dzhanibekov did a small experiment in space, with a wing nut. That is a nut with two small wings, so that you can turn it by hand. He let it spin quickly about its middle, and because there is no weight up there, it just floated freely.

[open.2 | normal | Mardešić et al. 2020, p. 1]
For many turns, nothing special happened. It kept spinning. And then, suddenly, it turned over by half a turn, and spun on with its other side in front. Nothing had touched it.

[open.3 | normal | Mardešić et al. 2020, pp. 1 and 9]
You can see the same thing with a book. Put a rubber band around it, so that it stays closed. Hold it in front of you, with the title towards you, and throw it up, so that it makes one full turn, with the top edge going over backwards. Then catch it. You'd expect to see the title again. But very often, you'll be looking at the back.

[open.4 | question | -]
So what is going on here? Is there a hidden force? Or have we forgotten something about the way things turn?

[open.5 | normal | -]
There is no hidden force. It follows from one single equation, and that's the equation we are going to build today. The same equation runs in every attitude simulator, and in the design of every controller. And it also explains what happened to Explorer one, the satellite from the last lesson that ended in a flat spin.

[open.6 | normal | -]
Two things from last time will be important. First, angular momentum is the inertia matrix times the turning rate. And second, in general, these two arrows do not point in the same direction. Only on the three principal axes do they line up. If you keep that second sentence in mind, most of today will feel natural.

[open.7 | key | -]
By the end, you will be able to do four things. Write down Euler's equations, and say where each part comes from. Add reaction wheels to them. Use two quantities that stay constant to check a simulation. And say about which axis a spacecraft can spin safely, and why.

## torque | 1 · What a torque does

[torque.1 | normal | M&C Ch. 3, p. 67]
Let's begin with what you know from school. You push a cart with a constant force. Its momentum grows, a little more every second. A force is the rate of change of momentum. If there's no force, the momentum stays as it is.

[torque.2 | normal | M&C §3.3.1, pp. 78–79, Eqs. (3.53) and (3.58)]
For rotation, the rule looks just the same. The torque is the rate of change of the angular momentum. We write the torque as the Greek letter tau. If there's no torque from outside, the angular momentum H stays as it is. And that means the whole arrow. Its length stays the same, and its direction stays the same.

[torque.3 | normal | -]
Numbers make this easier to grasp. A small thruster makes a torque of zero point one newton metres, and it fires for ten seconds. Then the angular momentum has changed by one. The unit is newton metre second. It doesn't matter how the spacecraft is built, or how it's turning at the moment. The change is always one.

[torque.4 | normal | M&C §3.3.1, p. 78, Eq. (3.53)]
And please notice the words from outside. Inside a spacecraft, there may be motors, pumps, or an astronaut who moves around. They push on the structure, and the structure pushes back. These pairs cancel out. So nothing that happens inside can change the total angular momentum.

[torque.5 | normal | M&C §3.3.1, p. 79]
We always count the angular momentum about the center of mass. That has a great advantage. The rule holds even while the center of mass itself is being accelerated, for example by the Earth's gravity along the orbit. So we can treat the turning on its own, and leave the orbit to somebody else.

[torque.6 | normal | M&C §3.3.1, p. 79]
But there is one condition, and it is the reason why this lesson isn't finished yet. The rule only holds for somebody who doesn't turn. You have to look at the arrow H from a frame that is fixed among the stars. And we don't really want to work there.

[torque.7 | question | -]
Why not? What would be so bad about doing the whole calculation in the frame that's fixed among the stars?

[torque.8 | normal | M&C §3.3.2, p. 80]
Think of the inertia matrix. It says where the mass is. If the body turns, and the axes don't, then the mass is somewhere else every moment, and all the numbers in the matrix change all the time. In the body frame, everything sits still. You compute the matrix once, before launch, and that's it.

[torque.9 | key | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 80]
So we are torn between two frames. The rule for the torque is simple in the inertial frame. The inertia is simple in the body frame.

## observers | 2 · Two people watch one arrow

[observers.1 | normal | -]
To get out of this, we need a translation. How does an arrow change for somebody who's turning, if we know how it changes for somebody who's standing still? Let's go to a playground. There is a carousel, and next to it there's a tree.

[observers.2 | normal | M&C §3.1.3, p. 70, Eq. (3.14)]
You stand on the grass, and I sit on the carousel, and we both look at the tree. For you, the tree doesn't move. For me, it goes around me, in circles. And it goes around in the opposite direction, because I'm the one who's turning. We both describe the same tree, and we are both right.

[observers.3 | normal | -]
Now turn it around. In my hand, there is a stick, and I keep it pointing at the front of my wooden horse. For me, the stick doesn't move at all. But you, on the grass, see it sweep around with the carousel.

[observers.4 | question | -]
Suppose I hold the stick still, and it's one metre long. The carousel turns with half a radian per second. How fast does the tip of the stick move for you, if we both measure from my hand?

[observers.5 | normal | -]
Half a metre per second. Rate times length, just as with the weights in the last lesson. And it moves at a right angle to the stick. In the language of arrows, that is a cross product. Omega cross the stick. It gives an arrow that is perpendicular to both, and its length is the speed of the tip.

[observers.6 | normal | M&C §3.1.3, p. 70, Eq. (3.14)]
And if I also move the stick, then you see both. My own movement, plus the sweep of the carousel. That is the whole rule. What the person at rest sees is what the turning person sees, plus omega cross the arrow. It has a name, the transport theorem.

[observers.7 | normal | -]
Let's test it on the tree, because there we know the answer. For you on the grass, the change is zero. So what I see, plus omega cross the arrow, has to be zero. So I must see minus omega cross the arrow. And that's an arrow which turns backwards, with the same rate. It fits.

[observers.8 | normal | M&C §3.1.3, p. 70]
One small remark. The theorem doesn't care which kind of arrow it is. It works for a stick, for a velocity, for the direction to a star, and also for the angular momentum. And that's the one we need now.

[observers.9 | key | M&C §3.1.3, p. 70, Eq. (3.14)]
The change that you see from outside is the change that is seen inside the turning frame, plus omega cross the arrow.

## euler | 3 · Euler's equations

[euler.1 | normal | M&C §3.3.2, p. 84, Eq. (3.80)]
Now we put the two halves together. From outside, the change of H is the torque. And with the transport theorem, the change from outside is the change inside, plus omega cross H. So the torque is the change of H in the body, plus omega cross H.

[euler.2 | normal | M&C §3.3.2, p. 81, Eq. (3.66); p. 84, Eq. (3.81)]
In the body, H is the inertia times omega, and the inertia is constant. So H can only change there if omega changes. The change of H in the body is the inertia times omega dot. The dot means the rate of change, so omega dot is the angular acceleration.

[euler.3 | normal | M&C §3.3.2, p. 84, Eqs. (3.80) and (3.81)]
Now bring the cross product to the other side, and there it is. Inertia times omega dot equals minus omega cross the inertia times omega, plus the torque. These are Euler's equations. They're one line of arrows, or three lines of numbers, one for each axis.

[euler.4 | normal | -]
Look at the two parts on the right. The torque is the easy one. It's what the thrusters do, or the wind of the thin atmosphere. The other part is the strange one. It's there even if there's no torque at all. So omega can change, although nobody pushes.

[euler.5 | question | -]
How can that be? If nobody pushes, shouldn't everything stay as it is?

[euler.6 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, pp. 83–84]
Something does stay as it is, but it's not omega. It is H, seen from outside. H stands still in space, like an arrow that points to a star. And the body turns underneath it. So for somebody on the body, H wanders around. But if H changes in the body, and the inertia doesn't, then omega has no choice. It has to change too.

[euler.7 | normal | -]
Let's compute one case. The principal moments are one, two and three. The body turns with zero point three about axis one, and with zero point four about axis three. About axis two, there's nothing yet. And there's no torque.

[euler.8 | normal | -]
Let's start with H. We multiply each rate by its moment. Zero point three times one is zero point three, and zero point four times three is one point two. So H is zero point three, zero, one point two. You see that it leans much more towards axis three than omega does.

[euler.9 | normal | -]
Next, omega cross H. Both arrows lie in the plane of axes one and three, so their cross product must stand on this plane. It points along axis two, and nowhere else. The number is minus zero point two four. With the minus sign from the equation, it becomes plus zero point two four.

[euler.10 | normal | -]
Last step. Divide by the moment of axis two, and that is two. So omega dot is zero, zero point one two, zero. Within one second, the body picks up about seven degrees per second about axis two. A moment ago there was no rate about this axis, and no torque acts on it.

[euler.11 | question | M&C §3.3.3.1, p. 85]
Is there a motion where this strange part disappears? When does a body without torque keep a constant rate?

[euler.12 | normal | M&C §3.3.2, p. 83; §3.3.3.1, p. 85]
When omega and H are parallel, because then their cross product is zero. And from the last lesson, you know when that is. When the body turns about one of its principal axes. So these three axes are the only ones about which a free body can spin steadily.

[euler.13 | key | M&C §3.3.2, p. 84, Eqs. (3.80) and (3.81)]
Inertia times omega dot equals the torque, minus omega cross H. Even without a torque, the rate changes, unless the body spins about a principal axis.

## code | 4 · Two traps in the simulator

[code.1 | normal | -]
Soon, you'll write this equation as a function. It is only a few lines long, but there are two errors that people make again and again. Both of them are nasty, because the program runs without complaining.

[code.2 | normal | M&C §3.3.2, p. 84]
The first one is about the inertia on the left side. In our example, we divided by the moments, one after the other. That was allowed, because we were in the principal axes. But your spacecraft usually comes with a full matrix. You could turn everything into principal axes first. You don't need to. A computer has no trouble with the full matrix.

[code.3 | normal | M&C §3.3.2, p. 84, Eq. (3.81)]
What you can't do is divide by the diagonal, and forget the rest. The three axes are coupled now. You have three equations for three unknowns, and you must solve them together. In Python, there's a function for that.

[code.4 | normal | -]
How big is the damage? We take the same body and the same rates, and put a small zero point six beside the diagonal. If you solve it properly, the acceleration about axis three is minus zero point zero five. If you only divide, you get minus zero point zero two. That is less than half of the correct value.

[code.5 | normal | -]
The second trap is the sign. If you mix up the order in the cross product, you get omega cross H with a plus instead of a minus. It looks like a small thing. And now you test your program. You let the body tumble without any torque, for twenty seconds.

[code.6 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.77)]
What should stay constant? The length of the vector H. And also the energy of the rotation, because nobody does any work on the body. So you print both. With the correct sign, the length is one point three, from the beginning to the end. And the energy doesn't change either. Now you print the same two numbers for the version with the wrong sign.

[code.7 | question | -]
What do you think? Which one of the two will give the mistake away?

[code.8 | normal | -]
Neither. Both stay perfectly constant. The motion is completely wrong, and the two most popular checks tell you that everything is fine. Why that is so is one of the questions at the end of the lesson, and it's worth the time.

[code.9 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.79b)]
So what helps? Remember what the law really says. Not only the length of H stays the same, but also its direction, seen from outside. So you take H from the body into the inertial frame, with the attitude matrix from Module one, and you look at all three components.

[code.10 | normal | -]
With the correct sign, they stay at zero point three, zero point four, one point two. With the wrong sign, after twenty seconds, they have become one point zero six, minus zero point five one, zero point five five. Now it's obvious. And your grader will use exactly this check.

[code.11 | key | -]
Solve for omega dot with the full matrix. And test your simulator with the whole arrow H in the inertial frame, not only with its length and the energy.

## wheels | 5 · Reaction wheels

[wheels.1 | normal | -]
Most satellites don't use thrusters to turn, because every push costs propellant. They have reaction wheels. A reaction wheel is a heavy disk with an electric motor, bolted to the structure. To see how it works, we use the rule from the beginning. Nothing inside can change the total H.

[wheels.2 | normal | M&C §3.3.1, p. 78, Eq. (3.53); §3.3.7, p. 111]
The spacecraft is at rest, and the wheel stands still. So the total is zero. Now the motor starts, and the wheel turns to the left. It has angular momentum now. But the total must still be zero. So the rest of the spacecraft has to turn to the right.

[wheels.3 | normal | M&C Problem 3.8, p. 120]
We write the angular momentum of the wheels as a small h. It's what the wheels have because they spin relative to the spacecraft. The total is then the inertia times omega, plus small h. And here the inertia is the one for the complete spacecraft, with the wheels on board, but not spinning.

[wheels.4 | normal | -]
Let's say that the moment about axis three is three, and we bring the wheel up to zero point six. The body has to make up for it with minus zero point six. Divided by three, that is minus zero point two radians per second, or about eleven degrees per second. If you want to stop the turn, you just stop the wheel.

[wheels.5 | normal | M&C Problem 3.8, p. 120]
How does that look in Euler's equations? We don't need a new idea. We take the same steps as before, only with the new total. Wherever H appeared, we now write inertia times omega plus small h. That gives us two new parts.

[wheels.6 | normal | M&C Problem 3.8, p. 120]
The first is minus h dot. That's the change of the wheel momentum. It is the handle that the controller pulls. Speed the wheel up in one direction, and the body feels a push in the other direction.

[wheels.7 | normal | M&C Problem 3.8, p. 120]
The second is minus omega cross small h. This one is easy to forget. It doesn't need a change of the wheel speed at all. It's there as soon as the wheel has momentum, and the body turns.

[wheels.8 | question | -]
Imagine a wheel that spins with a constant speed about axis three. Now the spacecraft turns slowly about axis one. What does the spacecraft feel?

[wheels.9 | normal | -]
Take a rate of zero point one about axis one, and the wheel with zero point six. The cross product stands on both of them, so it lies along axis two. The result is plus zero point zero six newton metres about axis two. You wanted to turn about axis one, and you get pushed about axis two. A controller that doesn't know this will make a pointing error in every turn.

[wheels.10 | normal | M&C Problem 3.8, p. 120; §3.3.5.1, pp. 100–102, Eqs. (3.139) to (3.147)]
A word of warning, if you open our main book. In the main text, it splits the momentum in a slightly different way. A part that we count for the body is counted for the wheel there. Both ways describe the same motion. But if you take the inertia from one and the wheel momentum from the other, your result is wrong.

[wheels.11 | normal | M&C §3.3.7, pp. 111–112, Eq. (3.173)]
And now something nice from the Hubble Space Telescope. Its computer adds up the momentum of the body, from the gyros, and the momentum of the wheels, from their speed sensors. When the telescope turns, both change quickly. But their sum can only change slowly, because only small torques act from outside.

[wheels.12 | normal | M&C §3.3.7, p. 112]
So if the sum suddenly seems to jump, it isn't the telescope that has changed. One of the sensors must be lying. This check of a law of physics sent Hubble into a safe mode three times, around the turn of the year two thousand and three.

[wheels.13 | key | M&C Problem 3.8, p. 120]
Wheels can't change the total momentum. They exchange it with the body. They act when their speed changes, and also at constant speed, as soon as the body turns.

## sphere | 6 · A map of all motions

[sphere.1 | normal | -]
Let's go back to a free body, without wheels and without a torque. We'd like to know how it moves. You could solve the equations with a computer. But there's a beautiful picture that shows you all possible motions at once, and it only needs the two things that stay constant.

[sphere.2 | normal | M&C §3.3.3.1, p. 85]
We sit on the body, in its principal axes, and we watch the arrow H. We know that it wanders. But its length never changes. So where can the tip of the arrow be? Always at the same distance from the center. That's a sphere. H can move wherever it likes, as long as it stays on this sphere.

[sphere.3 | normal | M&C §3.3.2, p. 83, Eq. (3.75); §3.3.3.1, p. 86, Eq. (3.85)]
The second thing that stays constant is the energy. For a rotation, the energy is one half times the moment times the rate squared. We can write it with H instead of omega, because H is moment times rate. Then you get H squared, divided by the moment, one such part for each axis, and one half in front.

[sphere.4 | normal | M&C §3.3.3.1, p. 86, Eq. (3.85)]
What shape is that? If the three moments were equal, it'd be a sphere again. But they are different, so it's stretched. It's longest along the axis with the largest moment, and shortest along the axis with the smallest. It looks a bit like a squashed egg, and it's called an ellipsoid.

[sphere.5 | normal | M&C §3.3.3.1, p. 87]
The tip of H has to be on the sphere, because of the length. And it has to be on the ellipsoid, because of the energy. So it can only be where the two surfaces cross each other. And that is a curve. H runs along this curve, again and again.

[sphere.6 | normal | M&C §3.3.3.1, pp. 86–87 and Fig. 3.2]
For a different energy, you get another ellipsoid and another curve. If we draw many of them, the sphere looks like a map with contour lines. Every line is one possible motion. Now look at the pattern. Around the minor axis, the lines form closed loops. Around the major axis, they do the same.

[sphere.7 | normal | M&C §3.3.3.1, p. 87]
But around the intermediate axis, there are no loops. The lines come in, bend, and go away again. On a hiking map, the first two would be a peak and a valley. And the third one is a mountain pass.

[sphere.8 | normal | M&C §3.3.3.1, p. 87, Eq. (3.89)]
Two special lines run right through this pass. They separate the loops around one axis from the loops around the other. So they're called separatrices. Remember them, because crossing one of these lines is what turned Explorer one over.

[sphere.9 | normal | M&C §3.3.3.3, p. 89]
You'll often hear the word polhode in this context. The curve that we've drawn is the path of the angular momentum. If you draw the path of omega instead, on its own ellipsoid, that's the polhode. Both show the same motion, and you can compute one from the other.

[sphere.10 | normal | M&C §3.3.3.1, p. 87, Eq. (3.86)]
And here's a practical trick. Take H squared, and divide it by twice the energy. The result has the unit of a moment of inertia, and it always lies between the smallest and the largest moment. This one number tells you which kind of loop your spacecraft is on. What you have to compare it with is a question in the lesson. The map will help you.

[sphere.11 | key | M&C §3.3.3.1, pp. 85–87]
Seen from the body, H moves where a sphere and an ellipsoid meet. The curves are loops around the major axis or around the minor axis, and never around the intermediate one.

## stable | 7 · Which spin is stable?

[stable.1 | normal | -]
Now we can explain the wing nut and the book. A spin about a principal axis can go on for ever, at least on paper. That was the case where the strange part of the equation is zero. But in real life, no throw is perfect. There's always a small error. So the question is what happens to a small error.

[stable.2 | normal | M&C §3.3.3.1, pp. 85–86]
Think of a marble. In a bowl, you push it a little, and it rolls back and forth around the bottom. On top of a ball, you push it a little, and it's gone. Both places are points of rest. But only one of them is stable.

[stable.3 | normal | M&C §3.3.3.1, pp. 86–87]
On our map, that's easy to see. Suppose you spin the body almost exactly about the minor axis. Then H starts on a small loop around this axis, and it stays on this loop. The error doesn't grow. It just goes round and round. It's the same with the major axis.

[stable.4 | normal | M&C §3.3.3.1, p. 87]
Now start close to the intermediate axis, close to the pass. There are no small loops here. The line leads you away, all around the sphere to the opposite side, close to the other end of the axis. And from there, it comes back again.

[stable.5 | question | -]
H stands still in space, and now it has moved to the opposite end of the axis, seen from the body. So what has the body done?

[stable.6 | normal | Mardešić et al. 2020, p. 1]
It has turned over. H is still where it was, and the body is now upside down under it. That's the flip of the wing nut. The spin in space has kept its direction all the time. Only the body has changed sides.

[stable.7 | normal | -]
I've computed this for three flat boxes with the moments one, two and three. Each one spins with one radian per second, and each one gets an error of one percent. After half a minute, two of them still stand upright. The third one, which spins about the intermediate axis, has turned over after eleven seconds.

[stable.8 | question | -]
What if I'm more careful, and I make the error ten times smaller? Will it stay upright then?

[stable.9 | normal | M&C §3.3.3.1, p. 86]
It turns over a little later, about four seconds. That's all. Close to the axis, the error grows like money with compound interest. It takes the same time for every factor of ten. So a smaller error buys you a little time, but it doesn't save you.

[stable.10 | normal | M&C §3.3.4.2, pp. 95–96, Eq. (3.126)]
And afterwards, it turns back again, and then over again. In the computed motion, the box flips at eleven seconds, at thirty, and at fifty. Between the flips, it looks completely calm. That's why it surprises people so much.

[stable.11 | normal | Mardešić et al. 2020, p. 9]
Now look at your book. The easiest axis runs along the long side. The hardest one goes straight through the cover, from front to back. And the one in the middle runs along the short side. When you threw the book with the top going over backwards, you turned it about exactly this axis.

[stable.12 | normal | M&C §3.3.3.1, p. 86]
You can also see it in the equations, without a picture. Assume that the two other rates are tiny, and drop everything where two tiny numbers are multiplied. What's left is very simple. The acceleration of the error is a constant times the error. If this constant pulls back, the error swings, like a marble in a bowl. If it pushes away, the error grows. The sign of this constant is derivation D three.

[stable.13 | key | M&C §3.3.3.1, pp. 85–87]
A rigid body can spin safely about its major axis and about its minor axis. The intermediate axis is unstable, however careful you are.

## energy | 8 · Why Explorer turned over

[energy.1 | normal | M&C §3.3.3.2, p. 88]
There is one thing that doesn't fit yet. Explorer one was spinning about its long axis. That's the minor axis, and we've just said that the minor axis is safe. So why did it end up in a flat spin?

[energy.2 | normal | M&C §3.3.5, p. 99; §3.3.5.2, p. 102; §3.3.3.2, p. 88]
For a rigid body, that is safe. But no real spacecraft is perfectly rigid. Antennas bend, and fuel sloshes in the tanks. Whenever something bends back and forth, a bit of energy turns into heat. So the energy of the rotation goes down, very slowly.

[energy.3 | question | -]
And the angular momentum? Does that go down as well?

[energy.4 | normal | M&C §3.3.1, p. 78, Eq. (3.53)]
No, because the bending happens inside. Nothing pushes from outside, so H stays exactly what it was. On our map, that means we stay on the same sphere. But the energy is falling, so we slowly move from one contour line to the next.

[energy.5 | normal | M&C §3.3.3.1, pp. 86–87, Eqs. (3.85) and (3.86)]
Where does that lead? The energy of a clean spin is H squared, divided by twice the moment. H is fixed. So a small moment means a lot of energy, and a large moment means little energy. For our body with one, two and three, and with H equal to one, that's zero point five zero about the minor axis, zero point two five about the intermediate one, and zero point one seven about the major axis.

[energy.6 | normal | M&C §3.3.3.2, p. 88]
So the minor axis is a peak, and the major axis is the bottom of the valley. If you lose energy, you go downhill. And a spin about the minor axis can only go down. The small loop gets larger and larger. The satellite wobbles more and more.

[energy.7 | normal | M&C §3.3.3.2, p. 88]
At some point, it reaches the separatrix and crosses it. Now it's on a loop around the major axis. And from here on, losing energy helps. The loops get smaller, until the body spins quietly about its major axis. For a pencil, that's end over end. A flat spin.

[energy.8 | normal | M&C §3.3.3.2, p. 88]
That is what happened to Explorer one. The loss of energy is put down to its four wire antennas. They were flexible, they moved, and that was enough.

[energy.9 | normal | -]
How fast does it turn at the end? H is the same, and the moment is larger, so the rate is smaller. If the moment is three times as large, the body turns three times more slowly, so only one third of its energy is left. The rest has become heat.

[energy.10 | question | M&C §3.3.3.2, p. 88]
If you had to design a satellite that is stabilised by its spin, which shape would you give it?

[energy.11 | normal | M&C §3.3.3.2, p. 88]
More like a disk, and less like a pencil. A disk that spins about its symmetry axis spins about the major axis. It is already at the bottom of the valley. Then losing energy isn't a danger any more. It's a help. Engineers even put special dampers on board, which use up the energy of a wobble on purpose.

[energy.12 | normal | M&C §3.3.3.2, p. 88]
There's one more detail. When a body comes down from the pass, it can fall to either end of the major axis. Seen from the ground, it may end up pointing in one direction, or in the opposite one. Which of the two it will be depends on the exact moment when it crosses. If only one of them is useful, you have to control the damping carefully.

[energy.13 | key | M&C §3.3.3.2, p. 88]
A real spacecraft loses energy, but it keeps its angular momentum. So in the long run, only the spin about the major axis is stable.

## recap | Recap

[recap.1 | normal | -]
Let's look back at the wing nut once more. No hidden force was needed. The angular momentum stood still in space the whole time, and the nut turned over underneath it, because it was spinning about its intermediate axis.

[recap.2 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.1.3, p. 70, Eq. (3.14); §3.3.2, p. 84, Eq. (3.81)]
Here's the way we came. A torque changes the angular momentum, seen from outside. For somebody on the turning body, we have to add omega cross the arrow. Together, that gives Euler's equations. Inertia times omega dot is the torque, minus omega cross H.

[recap.3 | normal | M&C Problem 3.8, p. 120]
With wheels on board, H has two parts, and the wheels act through their change and through the cross product. And in the simulator, you solve with the full matrix, and you check the whole arrow H in the inertial frame.

[recap.4 | normal | M&C §3.3.3.1, pp. 85–87; §3.3.3.2, p. 88]
A free body moves on a map, where the sphere of constant momentum meets the ellipsoid of constant energy. Peak and valley are stable, and the pass is not. And if energy is lost, every path leads down to the major axis.

[recap.5 | normal | -]
Now it's your turn. The two derivations are the constant that decides about stability, and the first line of Euler's equations with wheels. Then you write the functions, and in the notebook you can let the box flip yourself. Change the size of the error, and before you start it, write down when you expect the flip.

[recap.6 | normal | -]
In the next lesson, we take a body with two equal moments, like a spinning top or a round satellite. Then the motion gets much simpler, and we can write it down exactly. And you'll see why a spinning satellite, when you push it, moves in a direction that nobody expects. See you there.
