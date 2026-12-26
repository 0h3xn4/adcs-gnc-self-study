# m09.L1 Ascent guidance

## open | Seven minutes from the Moon

[open.1 | normal | -]
It's July nineteen sixty nine. Two people are sitting on the Moon, in a small cabin with one engine. Their only ride home flies high above them, in an orbit around the Moon. There's no second engine, and no second try. They have to get up there.

[open.2 | normal | NASA TN D-6846, p. 25]
And they did it. The engine burned for seven minutes and a quarter. At the end, they were about eighteen kilometres high, and they flew to the side with almost one point seven kilometres per second. That's what an orbit needs. A bit of height, and a lot of speed to the side.

[open.3 | question | -]
Now imagine that you have to program this flight. The engine has no throttle, it's just on. The only thing that you can choose is the direction, for every single second. Where do you point the rocket?

[open.4 | normal | -]
That's a new kind of question. Until now, we've asked where we are. That was navigation. And we've asked how to hold a direction. That was control. Now we ask which way we should take. That's guidance, and it's the topic of this module.

[open.5 | normal | -]
You need three things from before. From Module eight, the exhaust velocity, and that a rocket gets lighter while it burns. From Module three, Newton's method. And from school, the sine, the cosine, and the tangent of an angle. I'll remind you when we get there.

[open.6 | key | -]
By the end of this lecture, you'll know how a rocket lets gravity do the steering, and when it should. You'll know the best direction for every second, and why it follows such a simple law. You'll know how to find the numbers for your own target. And you'll know where our simple picture is wrong, and how real rockets live with that.

## world | A very simple Moon

[world.1 | plain | -]
Let's make the world as simple as possible. The ground is flat. Gravity pulls straight down, everywhere with the same strength. There's no air. And the rocket is just a point.

[world.2 | question | -]
But the Moon is a ball. Are we allowed to do that?

[world.3 | normal | -]
For a first answer, yes. Our flight will be about three hundred kilometres long. Once around the Moon, that's almost eleven thousand. So the ground really looks nearly flat. But there's a catch, and it shows up at the end of the flight. Keep that in mind. We'll come back to it.

[world.4 | normal | -]
Four numbers tell us where we are and how we move. How far along the ground, that's x, or in the language of rockets, the downrange. How high, that's h. How fast to the side, and how fast up.

[world.5 | normal | Han et al. 2024, §II.A, p. 4]
Then we need two angles, and you shouldn't mix them up. The first one says where the rocket points. That's the pitch, theta. The second one says where it flies. That's the flight path angle, gamma. We measure both from the horizontal line. Zero is flat, and ninety degrees is straight up.

[world.6 | normal | -]
How can they be different? Think of a boat that crosses a river. The nose points straight to the other side, but the water carries the boat along. It points in one direction, and it moves in another one. For our rocket, gravity is the river.

[world.7 | normal | -]
Our example is a small rocket, about as strong as the one of Apollo. It pushes with fifteen thousand six hundred newtons, and it has a mass of four thousand nine hundred kilos. Every second, it burns five kilos of fuel.

[world.8 | normal | Mahajan & Condon 2025, Eqs. (2)–(3), p. 3]
The push is always the same, but the rocket gets lighter. At the start, the engine accelerates it with three point two metres per second squared. After four hundred seconds, it's five and a half. The same engine, but it feels much stronger.

[world.9 | normal | -]
And gravity? On the Moon, it's one point six metres per second squared. So at the start, the engine is only twice as strong as gravity. If you go straight up, gravity eats half of your push. That's going to be important.

[world.10 | key | -]
So that's our world. Flat ground, constant gravity, no air, and an engine at full thrust. The only thing that we can choose is the angle theta.

## turn | Let gravity steer

[turn.1 | normal | -]
Before we leave the Moon, let's look at a rocket on the Earth for a moment. There, we have air. And a rocket is a long, thin tube, as light as possible.

[turn.2 | question | -]
You surely know this. You sit in a car, and you hold your flat hand out of the window. It cuts through the air. Now you tilt it a little. What do you feel?

[turn.3 | normal | Hanson et al. 1995, pp. 309 and 313]
The wind grabs your hand, and pushes hard. The same happens to a rocket that flies through the air at an angle. This angle between the nose and the wind is called the angle of attack. Multiply it by the pressure of the wind, and you know how hard the air tries to bend the rocket. So a simple ascent keeps this angle at zero, as long as the air is thick.

[turn.4 | question | -]
But that's a strange rule. The nose always has to point exactly where the rocket flies. So the engine only pushes forward, and never to the side. How can such a rocket ever turn from straight up to flat?

[turn.5 | normal | Han et al. 2024, §II.A, p. 4]
Throw a ball. Nobody steers it, and still its way bends down. Gravity does that. And it does the same with a rocket. The engine makes it faster, and gravity bends the way. That's called a gravity turn. Nobody steers, and it costs nothing extra.

[turn.6 | normal | Han et al. 2024, Eq. (1a), p. 4]
Let's write it down. Two lines are enough. The first one is for the speed, V. The thrust makes it larger, and gravity takes a part away. If you fly straight up, gravity takes its full share. If you fly flat, it takes nothing. That's the sine of gamma.

[turn.7 | normal | Han et al. 2024, Eq. (1b), p. 4]
The second line is for the angle gamma. The engine cannot bend the way, because it only pushes forward. So there's only the part of gravity across the way, with the cosine. And then comes the important thing. We divide by the speed.

[turn.8 | question | -]
What does it mean, to divide by the speed? When does the way bend quickly, and when slowly?

[turn.9 | normal | -]
At low speed, it bends quickly. Take eighty five degrees, on the Moon. At thirty metres per second, the way turns by about a quarter of a degree in every second. At one thousand metres per second, it's more than thirty times slower. A fast rocket is stubborn.

[turn.10 | question | -]
And what if you fly exactly straight up, with ninety degrees?

[turn.11 | normal | Hanson et al. 1995, p. 314]
Then the cosine is zero, and nothing bends at all. The rocket would climb straight up for ever. So shortly after the start, somebody has to tilt it a little bit. That's the pitch kick. From then on, gravity does the rest.

[turn.12 | normal | -]
But look how much depends on this little kick. Here are three flights with our rocket, on the Moon. They all begin with thirty metres per second. The first one at eighty four degrees, the second one at eighty six, and the third one at eighty eight. You could hardly see the difference with your eyes.

[turn.13 | normal | -]
Seven minutes later, the first one is nearly flat, with twelve degrees. The second one flies at twenty nine. And the third one still climbs with fifty five degrees. Four degrees at the start have become more than forty at the end. It's like a pencil that stands on its tip. The first moment decides how it falls.

[turn.14 | normal | Chapman 1958, Eq. (6), p. 11]
On a round planet, there's one more thing. The ground bends away below you, so your horizontal line turns while you fly. That adds one more piece to the second line. You'll find it yourself, that's derivation D one. And there's a nice check. On a circle around the planet, the way stays level for ever. So with exactly the right speed, your formula has to give zero.

[turn.15 | key | -]
In a gravity turn, the engine pushes along the way, and gravity bends it. It bends quickly at low speed, so the small kick at the start decides everything.

## best | What is the best way?

[best.1 | question | -]
Back to the Moon. Here, there's no wind that wants to break us. We're free to point the engine wherever we like. So what's the best direction?

[best.2 | normal | Mahajan & Condon 2025, Eq. (4), pp. 4–5]
Best means, with the least fuel. And our engine burns five kilos in every second, no matter where it points. So the least fuel is the same as the shortest time.

[best.3 | question | -]
Here's a simple plan. First, go straight up to twenty kilometres. Then turn, and push to the side, until you're fast enough. What's wrong with that?

[best.4 | normal | -]
I've tried it with our rocket. The target is twenty kilometres high, with one thousand seven hundred metres per second to the side. First, we burn straight up for a hundred and six seconds, and coast to the top. Then we fly level. But there, the engine also has to hold us up, so it always points a bit above the horizon. Together, we burn for four hundred and eighty eight seconds.

[best.5 | normal | NASA TN D-6846, p. 14]
And the best way? Four hundred and thirty nine. That saves almost fifty seconds, and that's a quarter of a ton of fuel. For comparison, the plan for Apollo eleven had about two tons and two hundred kilos for the whole way up.

[best.6 | question | -]
Why is it so expensive to go straight up first?

[best.7 | normal | -]
Imagine an escalator that goes down, and you want to walk up. If you walk as fast as the escalator, you work and work, and you stay where you are. That's a rocket that hovers. The longer you need, the more you pay. So don't spend your time on fighting gravity. Build up the speed to the side early, and push up only as much as you really need.

[best.8 | normal | -]
But how much is that, in every single second? There are endlessly many ways to steer, and you cannot try them all. For such questions, there's a famous tool, Pontryagin's principle. And the idea behind it is easy to understand. You work with prices.

[best.9 | normal | Mahajan & Condon 2025, Eqs. (5)–(6), p. 4]
Ask yourself, right now, what's one more metre per second to the side worth? What's one more metre per second upwards worth? And one more metre of height? Each of our four numbers gets such a price. It says how much a small change now would help you at the end. The book name for these prices is costates.

[best.10 | normal | Mahajan & Condon 2025, p. 5]
If you know the prices, the rest is easy. And three facts are enough to find them. The first fact. The ground is flat, and gravity is the same everywhere. So the way you move doesn't depend on where you are. And then the prices for the distance and for the height don't change during the flight.

[best.11 | normal | Mahajan & Condon 2025, p. 6; NASA TN D-6846, p. 13]
The second fact. Nobody asks how far along the ground we arrive. So the distance has no value at all, its price is zero. The engineers of Apollo used that, too. The engine didn't need a throttle, because the distance wasn't one of the targets.

[best.12 | normal | Mahajan & Condon 2025, Eq. (6), p. 4]
The third fact. The best thrust points where you get the most for your money. It looks at only two prices, the one for speed to the side, and the one for speed upwards. Is up worth more? Then point up more.

[best.13 | question | -]
So when is a push upwards worth more? At the start of the flight, or at the end?

[best.14 | normal | -]
At the start. An early push upwards has a lot of time to become height. A push in the last second gives you nearly none. So the best rocket begins steep, and gets flatter and flatter. Exactly how, that's derivation D two. These three facts are all that you need for it.

[best.15 | key | -]
Without air, the best way is the fastest one. It doesn't fight gravity longer than it has to. At the start, it's steep, and then it gets flat.

## law | A light on the wall

[law.1 | normal | Mahajan & Condon 2025, p. 6; Hanson et al. 1995, p. 319]
And here's the result. Don't look at the angle itself, look at its tangent. The tangent of theta starts with some value, and then it falls in a straight line. The value at the start, minus c times the time. That's the linear tangent law. And over a flat ground without air, it's the best that you can do.

[law.2 | normal | -]
What does that look like? Stand one metre in front of a wall, with a torch in your hand. Point the light at the wall. The tangent of your angle is how high the light is on the wall. And now the law says, let the light slide down, with constant speed. That's all. In our simple world, nothing gets you up there with less fuel.

[law.3 | normal | -]
For our target, the light starts at eighty two centimetres. That's an angle of thirty nine degrees. In every hundred seconds, it slides down by sixteen centimetres. At the end, it's at only twelve centimetres, and that's less than seven degrees. Nearly flat.

[law.4 | question | -]
The light slides evenly. Does the angle fall evenly, too?

[law.5 | normal | -]
No, and that's a trap. In the first hundred seconds, the angle falls by six degrees. In the fourth hundred, it's more than eight and a half. So the tangent is a straight line, and the angle is a curve. If you program a straight line for the angle, you fly something else.

[law.6 | normal | -]
Now look at what is not in this law. There's no thrust in it, and no mass. So it's true for a strong engine and for a weak one, and even for a thrust that changes on the way, as long as you know how. The form stays the same. Only the two numbers change.

[law.7 | normal | Mahajan & Condon 2025, Eq. (21), p. 6]
And if the distance along the ground does matter? Then it has a price, too. The rule gets a second straight line, below the first one, so it's one line divided by another line. That's the bilinear tangent law. It's the same idea with one more number.

[law.8 | normal | Mahajan & Condon 2025, pp. 1–2]
This isn't only theory. The guidance of the Saturn five was called IGM, and the one of the Space Shuttle was called PEG. Both were based on this law, and on the flat ground, too. And the newest big rockets of NASA still use a relative of it.

[law.9 | normal | Hanson et al. 1995, pp. 308 and 310; Mahajan & Condon 2025, p. 1]
On the Earth, a rocket needs both of our ideas, one after the other. In the thick air, it follows a stored table, for example with zero angle of attack. When it leaves the thick air, the smart guidance takes over. For the Shuttle, that was about forty three kilometres high.

[law.10 | key | -]
In vacuum, over a flat ground, the tangent of the best pitch angle falls in a straight line. Two numbers describe the whole steering.

## aim | Three knobs, three wishes

[aim.1 | normal | -]
Now we know the form. But which numbers are the right ones for our target? How steep do we start? How fast does the light slide down? And when do we switch off the engine? So we have three knobs.

[aim.2 | normal | Mahajan & Condon 2025, p. 6]
And we have three wishes. The right height, the right speed to the side, and at the end, we don't want to climb or to fall any more. Three knobs, and three wishes. That fits.

[aim.3 | question | -]
Why do we need the third wish? We're at the right height, and we're fast enough. Isn't that good?

[aim.4 | normal | -]
Not if you're still climbing. Then you're at the right height for one moment only. You fly on, higher and higher, and later you come down on the other side. It would be an orbit, but not the one that you wanted.

[aim.5 | normal | -]
So how do we find the three numbers? You could look for a formula. But it's easier to just try. We fly the whole ascent in the computer, and we look where we arrive. It's like throwing a ball into a basket. The first throw misses. You see by how much, and you correct.

[aim.6 | normal | -]
Here's my first throw. Forty five degrees at the start, and the light slides very slowly. For the time, I take the speed that we want, divided by the acceleration at the start. That's five hundred and thirty four seconds. And the result is terrible. A hundred and four kilometres too high, three hundred and forty metres per second too fast, and it still climbs with more than five hundred.

[aim.7 | question | -]
So how do you turn the knobs now? Every knob changes all three results.

[aim.8 | normal | -]
You ask the rocket. You turn the first knob a tiny bit, you fly again, and you see how the three results change. Then the second knob, and the third one. That gives you nine slopes, three by three. It's the Jacobian that you know from the filters.

[aim.9 | normal | -]
And now it's Newton's method from Module three, only with three numbers. Which turn of the knobs would remove all three misses at once? That's a small system of equations. You turn the knobs, you fly again, and you look again. After a few rounds, the miss is practically zero.

[aim.10 | normal | -]
There are three traps, and you'll meet them in the notebook. The first one. A hundred thousand metres, and five hundred metres per second. If you just put these numbers together, the metres shout, and the speed whispers. So divide each miss by a typical size first.

[aim.11 | normal | -]
And now the second one. Newton can jump too far, and then he wants a flight with a negative time. So check every step. If it makes things worse, take only half of it, and if you need to, half of that again.

[aim.12 | normal | -]
And the third one. Your tiny turn of the knob changes the result only a tiny bit. If your simulation is sloppy, its own errors are larger than this change, and your slopes are nonsense. So simulate much more exactly than you want to aim.

[aim.13 | normal | NASA TN D-6846, p. 14]
And here's our flight. Thirty nine degrees at the start, seven at the end. We arrive exactly at twenty kilometres, after seven minutes and nineteen seconds. The plan of Apollo eleven had nearly the same target, and it said seven minutes and eighteen. Our flat little Moon isn't so bad.

[aim.14 | key | -]
Three knobs, three wishes. Fly the ascent in the computer, look at the miss, and let Newton correct it.

## round | But the Moon is round

[round.1 | normal | -]
Do you remember the catch from the beginning? The Moon isn't flat. Throw a stone to the side, and it falls down. Throw it faster, and it falls further away. And if it's really fast, the ground bends away below it, just as quickly as it falls. Then it never comes down. That's an orbit.

[round.2 | normal | Chapman 1958, Eq. (6), p. 11]
So the faster you fly to the side, the less you feel gravity. A part of it is simply used up for the bend. This part is the speed squared, divided by the distance to the centre. It's called the centrifugal term, and our flat Moon doesn't have it.

[round.3 | question | -]
How large is it at the end of our flight, compared with gravity? What's your guess? One tenth? Or maybe half?

[round.4 | normal | Vallado, Table D-3, p. 1041]
It's all of it. At one thousand seven hundred metres per second, the term is one point six six. Gravity is one point six two. At the end of the flight, nothing pulls us towards the ground any more. But our flat Moon still pulls with full force.

[round.5 | normal | -]
In the beginning, you don't notice that. At four hundred metres per second, the term is less than a tenth. At eight hundred, it's not even four tenths. It grows with the square of the speed, so it only wakes up at the end.

[round.6 | normal | -]
So what happens if we fly our perfect program over a round Moon? I've tried it. We don't arrive at twenty kilometres, but at thirty nine. And we're still climbing, with almost two hundred metres per second. The rocket has pushed against a gravity that wasn't there any more.

[round.7 | question | -]
So was all of this for nothing?

[round.8 | normal | Mahajan & Condon 2025, p. 2]
Not at all. The form of the law is still good, only the numbers are wrong. And the cure is simple. Don't calculate the numbers only once. Calculate them again and again during the flight, always from the place where you really are. The Space Shuttle did that about every two seconds.

[round.9 | normal | -]
You know that from the navigation in your car. If you take a wrong turn, it doesn't insist on the old route. It looks where you are, and makes a new one. The closer you get to the target, the shorter is the way that's left, and the smaller are the errors of the flat ground.

[round.10 | normal | Hanson et al. 1995, p. 308]
That's called closed loop guidance. The stored table for the thick air is the opposite, that's open loop. It's calculated before the flight, and it doesn't look whether a gust of wind has pushed the rocket aside.

[round.11 | normal | -]
And it doesn't only help against the round Moon. If our rocket starts just one degree too steep and nobody corrects it, it arrives seven kilometres too high. With a new calculation every few seconds, such an error never gets the time to grow.

[round.12 | normal | NASA TN D-6846, pp. 13–14]
One last look at Apollo. For the fuel, it would have been best to take off almost along the ground. But the astronauts first went straight up, for ten seconds. Why? Because there are hills on the Moon. A formula doesn't know them, and you do.

[round.13 | key | -]
Near the speed of an orbit, the ground bends away, and the flat picture gets wrong. So real rockets calculate the same simple law again and again, until the engine stops.

## recap | What stays

[recap.1 | normal | -]
What stays? In thick air, you keep the nose in the wind. The engine pushes along the way, and gravity bends it. And a small kick at the start decides the whole turn.

[recap.2 | normal | -]
In vacuum, you're free. The best way is the fastest one. An early push upwards is worth a lot, a late one isn't. So you start steep, and you get flat.

[recap.3 | key | -]
And the best law is a light that slides down a wall with constant speed. The tangent of the angle is a straight line in time.

[recap.4 | normal | -]
You find its numbers by flying in the computer, looking at the miss, and correcting it with Newton. And because the ground isn't flat, you do that again and again on the way.

[recap.5 | normal | -]
In the notebook, you'll fly the gravity turn, and you'll hit your own target above the Moon. Try a straight line for the angle there, too, and see what it costs. On paper, there are D one and D two.

[recap.6 | normal | -]
Now we're up there. But somebody has to land first. And landing is harder. Now you do care where you arrive, exactly. You want to arrive with no speed at all. And there's only as much time as you have height. How do you calculate such a way, in the blink of an eye? That's the next lecture. See you there.
