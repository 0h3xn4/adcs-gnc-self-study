# m08.L5 Relative motion and Monte Carlo

## open | The chase that failed

[open.1 | normal | NASA SP-4203, p. 246]
In June nineteen sixty five, two astronauts fly around the Earth in the spacecraft Gemini Four. Behind them flies the empty upper stage of their own rocket. It's only about a hundred metres away. They want to fly next to it, for practice.

[open.2 | normal | NASA SP-4203, p. 246]
So the commander turns the spacecraft, aims at the rocket stage, and thrusts towards it. What would you expect? But the rocket stage seems to move away, and down. He tries again. No success. He repeats it several times, and in the end, it's some kilometres away.

[open.3 | normal | NASA SP-4203, p. 248]
They gave up, with nearly half of their propellant gone. Later, an engineer said that nobody there had really understood the orbital mechanics behind it. But they learned from it. And a few years later, Apollo needed exactly this, on the way home from the Moon.

[open.4 | question | -]
What went wrong? Everybody knows how to catch something. You point at it, and you go there. Why does this simple rule fail in an orbit?

[open.5 | key | -]
By the end of this lecture, you'll know how to describe the way of one satellite, seen from another one. You'll know which forces you feel there, and why the chase failed. You'll know how to aim with two burns. You'll know what small errors of the engine do. And you'll know how to test that with thousands of simulated flights.

## ride | Riding along

[ride.1 | normal | Vallado §6.8, pp. 388–389]
We have two satellites now, so we need two names. The one that we want to visit is the chief. The one that comes to visit is the deputy. The chief just flies on its circle, and the deputy does all the work.

[ride.2 | normal | -]
You could describe both of them from the centre of the Earth. The chief is six thousand seven hundred and seventy eight kilometres away from it, and the deputy is six thousand seven hundred and seventy nine kilometres away. But what the pilot wants to know is the small difference. One kilometre, and in which direction.

[ride.3 | normal | Vallado §6.8, Fig. 6-25, p. 389]
So we sit down on the chief, and we ride along. We need three directions. The first one points away from the Earth, that's radial. The third one is perpendicular to the plane of the orbit, that's cross track. And the second one completes the set. On a circle, it points exactly in the direction of flight. It's called in track.

[ride.4 | plain | -]
Radial, in track, cross track. In short, R, I, C. We measure x in the radial direction, y in track, and z cross track. In my pictures, up is away from the Earth, and right is the direction of flight.

[ride.5 | normal | NASA TM-78668, p. 12; Vallado §6.8, footnote, p. 389]
Now be careful. Other people use other axes. For the Space Shuttle, one axis pointed down to the Earth, and not up. And the two people who gave today's equations their name used other axes, too. So always write down your axes. One wrong sign, and a safe approach becomes a collision.

[ride.6 | question | -]
Now a small riddle. Two satellites fly on the same circle, one kilometre behind each other, with the same speed. You sit in the first one and look at the second one. Does it move?

[ride.7 | normal | -]
No. It just stands there, one kilometre away, all the time. But now subtract the two velocities, as you would do it from the centre of the Earth. They have the same length, but not the same direction, because the circle bends. The difference is one point one three metres per second.

[ride.8 | normal | Vallado §3.4.2, Eq. (3-25), p. 167; §1.3.2, Eq. (1-18), p. 24]
So one number says that it moves, and the other one says that it stands still. Both are right. The reason is that we're sitting on something that turns. You know the carousel from Module two. The wooden horse in front of you stands still for you. But for somebody on the grass, it moves.

[ride.9 | normal | Vallado §3.4.2, Eq. (3-25), p. 167]
And you know the repair, too. The velocity that you see in the turning frame is the velocity seen from outside, minus omega cross rho. Here, omega is how fast the frame turns, and rho is the arrow from the chief to the deputy.

[ride.10 | normal | -]
In our riddle, omega cross rho is also one point one three metres per second, and it cancels exactly. If you forget it, you get about one metre per second of nonsense for each kilometre. That sounds small. But a good approach is flown with much less than that. It's the most common mistake here.

[ride.11 | key | -]
We ride along with the chief. Up is radial, right is in track. And because this frame turns, we have to subtract omega cross rho from every velocity.

## push | Who pushes you there?

[push.1 | normal | -]
Now we sit on the chief, and we let the deputy go. Nobody fires an engine. How does it move? In this turning frame, it looks as if somebody pushes it. And this somebody has three hands.

[push.2 | normal | Vallado §6.8, Eq. (6-61), p. 393]
The first hand works up and down. If you're higher than the chief, gravity is a bit weaker, and the swing of the turn is a bit stronger. So you get pushed up, even further away. If you're lower, you get pulled down. In the equation, that's three n squared times x.

[push.3 | normal | -]
The letter n is how fast the chief goes around, in radians per second. For an orbit four hundred kilometres high, one round takes ninety three minutes. And the push is tiny. One kilometre above the chief, it's about four millimetres per second squared.

[push.4 | normal | Vallado §6.8, Eq. (6-61), p. 393]
The second hand only pushes you when you move. It's the same on a carousel. If you walk there, something pushes you to the side. That's called the Coriolis term. In our frame, it works like this. If you fly forward, it pushes you up. And if you fly up, it pushes you backwards. It always pushes across your way, never along it.

[push.5 | normal | Vallado §6.8.1]
The third hand works sideways, out of the plane of the orbit. It pulls you back to the plane, always, like a spring. So sideways, you just swing left and right. This swing has nothing to do with the rest, and we leave it alone.

[push.6 | normal | Vallado §6.8, Eq. (6-61), p. 393]
Together, these are the equations of Clohessy and Wiltshire. Sometimes, they also have the name of Hill. Three short lines. You can read them now. Here's the push up and down. Here are the two sideways pushes, with two n. And here's the spring.

[push.7 | question | -]
Now you can solve the riddle of Gemini. You're three kilometres behind the chief, on the same circle. You fire forward, towards it, one metre per second. What will the three hands do with you? Take your time, and think.

[push.8 | normal | -]
First, you really come closer. But you fly forward, so you get pushed up. Now you're moving up, so you get pushed backwards. After ten and a half minutes, you've gained four hundred and twenty metres. And that was all. From then on, you fall behind.

[push.9 | normal | -]
After one full round, you're back at the old height. But now you're nearly twenty kilometres behind the chief, and not three. You've aimed at it, you've burned your fuel, and you've lost almost seventeen kilometres.

[push.10 | normal | Vallado §6.8.2, p. 401; NASA SP-4203, p. 248]
You can also see it from outside. With more speed, your orbit gets bigger. A bigger orbit needs more time for one round. So the chief is back at the starting point before you are. In an orbit, the one who steps on the gas comes too late.

[push.11 | question | -]
So how do you catch somebody in front of you?

[push.12 | normal | NASA SP-4203, p. 248]
You brake. You brake, and you drop into a lower and shorter orbit, and there you're faster around. In our example, eighteen centimetres per second against the direction of flight are enough. You dive a bit below, and after one round, you come up exactly at the chief.

[push.13 | normal | NASA TM-78668, p. 41; Vallado §6.8.2]
Remember the general rule. A satellite on a lower circle moves ahead, because it needs less time for one round. A satellite on a higher circle falls behind. That's a tool. If you want to catch up, wait a little below. If you want to let somebody pass, wait above.

[push.14 | key | -]
Forward makes you rise, and rising makes you fall behind. So don't aim at the target. Aim with the equations.

## dance | Three ways to be close

[dance.1 | normal | Vallado §6.8.1]
The equations are linear, and they don't change with time. So there's a solution on paper, made of sine, cosine, and time. It's again a matrix Phi that carries the start to any later time. You know it from the last lecture. You'll derive one row of it yourself, that's derivation D seven.

[dance.2 | normal | Vallado §6.8.1]
What does such a motion look like? Most of the time, it's a loop that wanders. There's a part that goes round and comes back. And there's one part that grows with time, always in the direction of flight or against it. That's the drift.

[dance.3 | normal | -]
Here's an example. We let the deputy go, two hundred and fifty metres above the chief, and at rest. It doesn't stay there. It makes an arc, falls behind, makes the next arc, and falls behind further. After a few rounds, you've lost it.

[dance.4 | question | -]
But sometimes you want to stay close for a long time, without any fuel. Perhaps you want to look at a satellite and take pictures of it. Is there a motion that doesn't wander away?

[dance.5 | normal | Vallado §6.8.2]
Yes. There's one condition for the speed at the start, and if you fulfil it, the drift is gone. Which one it is, that's your derivation, D eight. In words, both satellites must need the same time for one round.

[dance.6 | normal | Vallado §6.8.2, Eq. (6-64), p. 400]
Then your way is a closed loop, an ellipse around the chief. And it's always twice as long as it's high. In this example, one kilometre to the front and to the back, but only five hundred metres up and down. It takes exactly one round of the orbit.

[dance.7 | normal | -]
Isn't that beautiful? You circle around the other satellite, and nobody fires an engine. But nothing pulls you towards it. The two satellites don't feel each other at all. Each one just flies its own orbit around the Earth.

[dance.8 | normal | -]
There's a second way to stay, and it's even simpler. You know it already from our riddle. On the same circle, in front of the chief or behind it, and at rest. There, none of the three hands touches you. So that's a good place to wait, and to check everything before you go on.

[dance.9 | question | -]
And what about below the chief? The Space Shuttle once had to catch a satellite and bring it home. A NASA study looked at a way from below. Why would you want to come from there?

[dance.10 | normal | NASA TM-78668, pp. 1, 3–4]
Because of the brakes. If you come from behind, you have to brake at the end. Your engines then blow directly at the satellite, and it can start to turn. But from below, nature brakes for you. The first hand pulls you down, away from the target.

[dance.11 | normal | NASA TM-78668, pp. 5 and 41]
If you climb slowly from below, you get slower by yourself. And if your engine fails, you fall away from the target, and not onto it. But you cannot rest there. To hang below the chief, you have to push all the time.

[dance.12 | plain | Vallado §6.8.2, p. 411]
All of that is only true as long as our simple equations are true. The two satellites have to be close, a few kilometres apart. The chief has to fly on a circle. And there's no air and no other force. If that doesn't fit, you need better equations, or you just simulate the real motion.

[dance.13 | key | -]
Usually, the deputy drifts away. With the right speed at the start, it flies a closed loop, twice as long as high. On the same circle, it stands still. And from below, nature helps you to brake.

## aim | Two burns to the target

[aim.1 | normal | -]
Now we want to go somewhere. We're three kilometres behind the chief, at rest. And we want to be two hundred metres behind it, in thirty two minutes. That's about a third of an orbit. What do we have to do?

[aim.2 | normal | Vallado §6.8.2, pp. 408–410]
The plan is the same as with Lambert. One burn at the start, then we fly without engine, and a second burn at the end that stops us. We only have to find the right velocity at the start.

[aim.3 | normal | -]
We take the big matrix Phi, and cut it into four blocks. The upper line tells us where we'll be. It has one part that comes from the place at the start, and one part that comes from the velocity at the start. We know where we start, and we know where we want to be. So only the velocity is missing.

[aim.4 | normal | -]
And that's one small system with three equations. Solve it, and you have the velocity that you need. Take away the velocity that you already have, and that's the first burn. At the end, you look at your arrival velocity, and the second burn cancels it.

[aim.5 | question | -]
Before I show you the result, take a guess. The target is in front of you. In which direction do you have to burn?

[aim.6 | normal | -]
Down. Nearly straight down, towards the Earth. One point three seven metres per second down, and only a third of a metre per second forward. You dive more than seven hundred metres below, there you get ahead, and then you rise to the target from below.

[aim.7 | normal | -]
Each burn is one point four one metres per second. Together, that's two point eight two. And if you have more time? With two thirds of an orbit, the sum is less than one metre per second in this example. Patience saves fuel.

[aim.8 | question | -]
So let's take exactly one full round. That's even more time. Your program stops, and says that the matrix cannot be inverted. What happened?

[aim.9 | normal | -]
Think of a push straight up. After one full round, it brings you back to exactly the same point. The same is true for a push to the side. So after one round, these two pushes have no effect at all on where you are. If you need to be higher then, no push can do it.

[aim.10 | normal | -]
So there are some flight times where the problem has no answer, or where the burns get huge. The full round is one of them. The lesson asks you to look at the determinant, and to find these times. Stay away from them.

[aim.11 | key | -]
Aiming means solving three equations for the velocity at the start. The second burn stops you. More time often saves fuel, but some flight times are forbidden.

## miss | The engine is never perfect

[miss.1 | normal | Vallado §8.6.5, p. 591]
On paper, we arrive exactly at two hundred metres. But a real engine never gives you exactly what you've asked for. Sometimes it pushes a bit too long, sometimes a bit too short. And it's never mounted perfectly straight.

[miss.2 | normal | -]
In this course, we take a simple model. The first error is the strength of the burn. It has a sigma of two percent. The second one is the direction. It's tilted by half a degree, in any direction. The two have nothing to do with each other.

[miss.3 | question | -]
Two percent of one point four metres per second, that's about three centimetres per second. The second hand of a big clock on the wall moves like that. Do we have to care about such a small thing?

[miss.4 | normal | -]
Let's try it. We take the same flight, but this time we roll the dice for the engine. A bit too strong, a bit tilted. We fly for thirty two minutes, and we write down where we arrive. Then we do it again, with new dice. And again. Two thousand times.

[miss.5 | normal | NASA/TP-2010-216447, §1, p. 1]
That's called a Monte Carlo simulation, after the casino in Monaco. You don't calculate the chance with a formula. You play the game very often, and you count.

[miss.6 | normal | -]
And here are the two thousand arrivals. They're a long, thin cloud. Up and down, the sigma is thirty six metres. But in the direction of flight, it's seventy metres. So three centimetres per second at the start have become seventy metres at the end.

[miss.7 | question | -]
We've aimed at a point two hundred metres behind the chief. Does that make you nervous?

[miss.8 | normal | -]
It should. Three sigma are two hundred and ten metres. So in rare cases, the error is as long as our whole safety distance. In my two thousand flights, it happened six times. In about one flight out of three hundred, the deputy comes as far as the chief, or even further.

[miss.9 | normal | NASA TM-78668, p. 10]
That's why nobody flies such a way with one burn alone. You measure on the way, and you correct. In the NASA study about the Space Shuttle, there were usually two small corrections, twelve and twenty four minutes after the start of the last approach.

[miss.10 | normal | Vallado §10.6, Eq. (10-29), p. 781; §10.8.4, p. 825]
Now, there's a second way to get this cloud, without any dice. The equations are linear. So an error of the velocity at the start goes through the matrix, and comes out as an error of the place at the end. You can send the whole covariance through it at once.

[miss.11 | normal | -]
This gives an ellipse. Its sigma in the direction of flight is seventy one metres, and the dice gave us seventy. Two different ways, one answer. That's how you want it.

[miss.12 | question | -]
If the short way gives the same result in one line, why do we need two thousand flights at all?

[miss.13 | normal | -]
Because the short way is only right in a world of straight lines. The simulation can take everything. The real gravity, an engine that fails, a computer that switches to another mode. So use both. The ellipse tests your simulation, and the simulation tests if straight lines were good enough.

[miss.14 | normal | NASA/TP-2010-216447, §2, p. 9; NASA TM-78668, p. 9]
But the dice only know what you've told them. If you forget an effect, it isn't in the cloud. For example, in our game, the pilot always knows exactly where they are. In real life, no trajectory is free of errors, because every burn is calculated from a place that you only know roughly.

[miss.15 | key | -]
Small errors of the engine grow on the way. Monte Carlo shows you the cloud, and the covariance gives you the ellipse. If both fit, you can start to believe it.

## runs | How often do you have to play?

[runs.1 | normal | NASA/TP-2010-216447, §1, pp. 1–2]
There's one question left. We've played two thousand times. Is that enough? Let's look at a game that you can play at home. There are thirty people in a room. How big is the chance that two of them have their birthday on the same day?

[runs.2 | question | -]
Don't calculate. Just say a number. Ten percent? Thirty percent? What do you feel?

[runs.3 | normal | NASA/TP-2010-216447, §1, p. 2]
It's seventy one percent. Most people guess much less. And you can find it with dice. Take thirty random birthdays, look for a double one, and write down yes or no. Then do it again.

[runs.4 | normal | -]
I've done that with ten thousand rooms, and I got seventy point four percent. That's close. But with only one hundred rooms, I got seventy, then sixty six, then seventy two. And one time, it was fifty eight. So the result of the dice has an error, too.

[runs.5 | normal | NASA/TP-2010-216447, §1, p. 2]
How does this error get smaller? With one over the square root of the number of games. To make it half as large, you have to play four times as often. To get one more digit, you have to play a hundred times as often. That's expensive.

[runs.6 | normal | -]
Here's our approach again. I've estimated the seventy metres from one hundred flights, and I've done that forty times. The answers scatter by four point four metres. With four hundred flights, by two point two. And with sixteen hundred, by one point one. Just like the rule says.

[runs.7 | question | -]
Now to the dangerous one. You simulate a hundred and fifty approaches, and every single one is fine. Not one collision. Your boss is happy, and says, it never fails. Do you agree?

[runs.8 | normal | NASA/TP-2010-216447, App. A.4.1, Eq. (26), p. 54]
Let's test this. Suppose that the approach really fails in two percent of all cases. That would be terrible. How big is the chance that you don't see any failure in a hundred and fifty flights? Each flight goes well with ninety eight percent. A hundred and fifty times in a row, that's still five percent.

[runs.9 | normal | NASA/TP-2010-216447, App. A.4.1, p. 54]
So even such a bad approach can look perfect, if you're a little lucky. Zero failures never means that it cannot fail. It only gives you a limit. The chance of a failure is probably not larger than this. And the more often you play, the lower is this limit. The lesson shows you the rule, and in the drill, you use it.

[runs.10 | normal | NASA/TP-2010-216447, §4.5, p. 29]
One last piece of advice. The dice in a computer aren't real dice. They start from a number, the seed. With the same seed, you get exactly the same numbers again. So write it down. If flight number eight hundred goes wrong, you want to fly exactly this one again, and look what happened.

[runs.11 | key | -]
The error of a Monte Carlo gets smaller with the square root of the number of runs. Zero failures only give you a limit. And always write down the seed.

## recap | What stays

[recap.1 | normal | -]
What stays? We ride along with the chief, and we say clearly where our axes point. The frame turns, so we have to subtract omega cross rho.

[recap.2 | normal | -]
In this frame, forward makes you rise, and rising makes you fall behind. So you catch up from below. That's what the crew of Gemini Four had to learn.

[recap.3 | key | -]
Without the right speed, the deputy drifts away. With it, you get a loop, twice as long as high. Two burns bring you to any place, if you avoid the forbidden flight times.

[recap.4 | normal | -]
And because no engine is perfect, you play the flight a few thousand times, you compare the cloud with the ellipse, and you say how sure you are.

[recap.5 | normal | -]
In the notebook, you'll build all of that. The turning frame, the matrix, the two burns, the dice, and the number of runs. On paper, there are D seven and D eight.

[recap.6 | normal | -]
That was Module eight. You can change an orbit, you can find the way from here to there in a given time, you can find an orbit from measurements, and now you can visit somebody. In the project, you'll put all of this together.

[recap.7 | normal | -]
But we've always started in space. How does a rocket get up there, through the air, with as little fuel as possible? And how does it land again, on a small spot, standing on its own fire? That's Module nine. See you there.
