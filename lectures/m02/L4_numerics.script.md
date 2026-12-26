# m02.L4 Numerics and the gravity-gradient torque

## open | Can you trust the computer?

[open.1 | normal | Vallado §8.5.1, p. 536]
Here is a small story about two satellites called Landsat four and Landsat six. Somebody computed their path around the Earth, once with a time step of one minute, and once with a time step of three minutes. The physics was the same. Only the step was different.

[open.2 | normal | Vallado §8.5.1, p. 536]
With one minute, the result was wrong by about forty seven metres. With three minutes, it was wrong by more than nine hundred metres. A step that is three times longer made the error twenty times larger. And the program with the bad step didn't complain. It printed its numbers with just as many digits as the good one.

[open.3 | question | -]
So how do you know whether you can trust a number that comes out of your simulator? In real life, nobody gives you the correct answer to compare with.

[open.4 | normal | -]
That's the first half of today's lesson. We build the complete simulator, attitude and rate together. We choose the time step, and we learn three ways to find out if the result is good. None of them needs the correct answer.

[open.5 | normal | eoPortal, Transit (TRAAC, Transit-5A-3)]
The second half is about a real torque. In nineteen sixty three, a small navigation satellite, one of the Transit series, unfolded a long boom in orbit. And from then on, it kept one side towards the Earth, without any fuel. It only used gravity, and it was the first satellite that managed to do that. We'll see how it works, because the same torque acts on every satellite, whether you want it or not.

[open.6 | normal | -]
From before, you need the equation for the quaternion from Module one, and Euler's equations from lesson two of this module. And you know the Runge Kutta method, which looks four times at the slope before it takes one step.

[open.7 | key | -]
By the end, you will be able to do four things. Put attitude and rate into one simulation. Choose a time step, and prove that it's small enough. Use the angular momentum as a free health check. And compute the torque of gravity, and say in which position a satellite comes to rest.

## state | 1 · Seven numbers that belong together

[state.1 | normal | -]
In Module one, the turning rate came from outside. You had a list of rates, and you computed the attitude. In this module, we got an equation for the rate itself. So now we have two equations. One for the attitude, and one for the rate.

[state.2 | question | -]
Could we do this one after the other? First compute all the rates for the whole hour, and then the attitude?

[state.3 | normal | M&C §3.3.2, p. 84, Eqs. (3.79d) and (3.81); §3.3.6.1, p. 104, Eq. (3.155)]
In general, no. The rate changes the attitude. But the attitude can change the torque. Think of sunlight that falls on a solar panel. How hard it pushes depends on how the satellite is turned. And the torque changes the rate. So it's a circle, and you can't cut it open. You have to go through it together, step by step.

[state.4 | normal | M&C §3.3.2, p. 84]
So we put everything into one list of seven numbers. Four for the quaternion, and three for the rate. This list is called the state. If you know the state now, and you know the torque, then you know everything that will happen. You don't need to know anything about the past.

[state.5 | normal | M&C §3.3.2, p. 84, Eqs. (3.79d) and (3.81)]
The next thing is one function. It takes the state, and it gives back the rate of change of every one of the seven numbers. The first four come from the equation of Module one. One half, times omega, times q. The last three come from Euler's equations. The torque, minus omega cross H, and then we solve with the inertia.

[state.6 | normal | -]
Let's put in some numbers. The moments are ten, fifteen and twenty. The satellite starts lined up with the reference, and the rates are zero point four, zero point zero five, and minus zero point three. Then the first three numbers of the quaternion change with half of these rates. Zero point two, zero point zero two five, and minus zero point one five. The fourth one doesn't change at this moment.

[state.7 | normal | -]
And the rates? They change as well, although there's no torque. The largest change is about axis two, with minus zero point zero eight. That's the strange part of Euler's equations, which you know from lesson two. So all in all, seven numbers go in, and seven numbers come out. That's the heart of every attitude simulator.

[state.8 | key | M&C §3.3.2, p. 84]
Attitude and rate form one state with seven numbers. One function gives the change of all seven, and they must be integrated together.

## stages | 2 · Four looks per step

[stages.1 | normal | Vallado §8.5, p. 529, Eq. (8-6)]
Now we have to move the state forward in time. We use the Runge Kutta method of order four. It looks at the slope four times in every step. Once at the beginning, twice in the middle, and once at the end. Then it takes a weighted average, and makes the step.

[stages.2 | normal | Vallado §8.5, p. 529, Eq. (8-6)]
These four looks are called stages. And at every stage, the method makes a trial step first. It says, let me assume that I'm already in the middle. What would the state be there? And what would the slope be, at that time, and with that state?

[stages.3 | question | -]
Now your function calls another function, which gives the torque. The torque depends on time and on the state. Which time, and which state, do you hand over?

[stages.4 | normal | Vallado §8.5, p. 529, Eq. (8-6)]
The ones of the stage. If the method looks at the middle of the step, then the torque must also be the torque at the middle of the step. It sounds obvious. But it's a classic mistake to compute the torque once, at the beginning of the step, and to use it for all four stages.

[stages.5 | normal | M&C §3.3.6.1, p. 104, Eq. (3.155)]
Why is that bad? In orbit, a satellite moves about seven and a half kilometres in one second. So the direction to the Earth changes all the time, and with it the torque of gravity. If you freeze the torque, you compute something that doesn't exist. You throw away the advantage of the good method, and nobody warns you.

[stages.6 | normal | -]
And after the full step, there's one more thing to do. You divide the quaternion by its length, so that it stays a valid attitude. You know that from Module one. You do it once per step, after the average. The rates are not touched.

[stages.7 | key | Vallado §8.5, p. 529, Eq. (8-6)]
Every stage gets its own time and its own state, and the torque does too. After the step, the quaternion gets its length back.

## step | 3 · How long may a step be?

[step.1 | normal | -]
Short steps are accurate, but slow. Long steps are fast, but wrong. Somewhere in between is a good choice. So where do you begin?

[step.2 | normal | Vallado §8.5.1, p. 536]
The first rule is, look for the fastest motion. Imagine that you film a dancer, but you take only one picture every two seconds. You'll miss most of the dance. It's the same here. The step has to follow the part that changes most quickly.

[step.3 | normal | Vallado §8.5.1, p. 536]
In a spacecraft, that isn't always what you see first. The satellite may tumble slowly, once per minute. But on top of that, there may be a nutation that takes only a few seconds, or a controller that reacts even faster. The slow tumble looks harmless, but the fast part decides about the step.

[step.4 | normal | Vallado §8.5, p. 529]
The second rule is about how quickly the error shrinks. The method has order four. That means, if you cut the step in half, the error doesn't get two times smaller. It gets sixteen times smaller. Two times two times two times two. So a little more computing time buys you a lot of accuracy.

[step.5 | question | Vallado §8.5, p. 529]
Suppose your error is one hundred metres, and you can only accept one tenth of a metre. By what factor do you have to shorten the step?

[step.6 | normal | -]
The error has to become one thousand times smaller. With half the step, you get sixteen. With a quarter of the step, you get sixteen times sixteen, and that's two hundred and fifty six. With one eighth, it's four thousand and ninety six. So something between four and eight. The exact value is a small calculation, and you'll do it in the drill.

[step.7 | normal | -]
But please be careful. This rule only holds when the step is already small enough to follow the motion. If you film the dancer once per minute, then twice per minute isn't sixteen times better. It's still useless.

[step.8 | key | Vallado §8.5, p. 529; §8.5.1, p. 536]
Let the fastest motion set the step. And once the step is small enough, half the step gives about one sixteenth of the error.

## stable | 4 · When a step is too long

[stable.1 | normal | -]
What happens if you make the step much too long? You might think that the result just gets a bit worse and worse. But at some point, something very different happens. To see it, we take the simplest motion of all. A point that runs around on a circle, for ever, with a constant speed.

[stable.2 | normal | -]
One turn takes about six point three seconds. We give the Runge Kutta method a step of one second. That's about six steps for one turn, and that's really coarse. The points don't stay on the circle. Slowly, they spiral inwards. After sixty steps, the radius is down to zero point six nine.

[stable.3 | normal | -]
What does that mean for a satellite? The wobble gets smaller, although nothing is damping it. The energy goes down, all by itself. If you don't know this, you may be very happy about the good dampers of your satellite, and in truth it's only your integrator.

[stable.4 | normal | -]
How bad it is depends on the step. With steps of half a second, one hundred and twenty steps cover the same time. And now the radius is still zero point nine nine. So the effect is always there, but it soon becomes tiny.

[stable.5 | question | -]
Now we go the other way, and take three seconds. That's only about two steps for one turn. What do you expect? Does the point spiral inwards even faster?

[stable.6 | normal | Doehring et al. 2024, §2.2, p. 4, Eq. (2.7)]
No. It flies away. After three steps, the radius is more than three. After ten steps, it's sixty. This is called instability. In each step, the method multiplies the size by a certain factor. As long as this factor is not larger than one, nothing terrible can happen. If it's larger than one, every step makes it worse.

[stable.7 | normal | -]
You'll find this factor yourself in derivation D eight. It is a short polynomial, and it only depends on the step times the speed of the motion. With it, you can compute for any motion where the border is.

[stable.8 | normal | -]
If you know the forward Euler method from Module one, you may remember that it always spirals outwards, for every step. So the two methods lie in different directions. The simple one adds energy. Runge Kutta takes a little away, as long as the step is reasonable.

[stable.9 | key | Doehring et al. 2024, §2.2, p. 4, Eq. (2.7)]
With a reasonable step, Runge Kutta loses a little energy. With a step that is too long, the solution explodes. That isn't physics. It's the method.

## double | 5 · Measure the error without the answer

[double.1 | normal | -]
So far we have rules. But rules are no proof. Your boss asks you, how accurate is this number? And you'd like to give a number as an answer. You don't have the exact solution. What now?

[double.2 | normal | Fehlberg 1969, p. 16]
There's an old and very simple trick. You compute the same thing twice. Once with your step, and once with half of it. Then you compare the two results. This is called step doubling, or Richardson's method.

[double.3 | question | -]
You now have two results, and both of them are wrong. How can two wrong results tell you how wrong they are?

[double.4 | normal | -]
Because we know how the error behaves. The second result is much closer to the truth than the first one, and we even know how many times closer. We can't see the truth. But we can see the distance between the two results. That's the part of the error that has disappeared. And if you know which part has disappeared, you can work out which part is left.

[double.5 | normal | -]
In the lesson, you do this for a method of any order. It's a short calculation, and then you'll have a formula that gives you the error of the finer result. And if you know the error, and you know how it shrinks, then you can also compute the step you need for a given accuracy. That's better than trying one step after another.

[double.6 | normal | Vallado §8.5, pp. 530–531]
There are methods that do this all by themselves. They compute two results of different order in every step, compare them, and make the step longer or shorter. They are called embedded methods, and the best known one is Runge Kutta Fehlberg. Many programs use something like it.

[double.7 | normal | Vallado §8.5.1, p. 536]
In this course, we stay with a fixed step. It's easier to understand, it's fast, and an on-board computer likes to do the same amount of work every time. But it means that you have to do the check yourself.

[double.8 | key | Fehlberg 1969, p. 16]
Don't guess the step. Compute twice, with the full step and with half the step, and use the difference to estimate the error.

## health | 6 · A free health check

[health.1 | normal | M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.77)]
There's one more check, and it costs nothing at all. In lesson two, we met two quantities that stay constant, as long as there's no torque. The energy, and the angular momentum in the inertial frame. In reality, they don't change. In your simulation, they do, a little. And everything that changes there is an error.

[health.2 | normal | M&C §3.3.2, p. 83, Eq. (3.79b)]
So you let the simulator run without a torque. At every step, you compute H in the body, and take it to the inertial frame with the attitude. Then you look at how far it has moved away from the beginning. We call this the drift. You divide by the length of H, so that you get a number without a unit.

[health.3 | normal | -]
I've done this with the satellite from the first chapter, for two minutes. With a step of zero point four seconds, the drift is about five parts in a million. That sounds very good. But one number alone doesn't tell you much. So we cut the step in half.

[health.4 | question | Vallado §8.5, p. 529]
What do you expect for the drift, if everything is right?

[health.5 | normal | -]
About sixteen times less. And that's what comes out. From four point eight parts in a million, it falls to zero point three. We cut the step in half again, and it falls to zero point zero one nine. Both times, the factor is sixteen, almost exactly. Now you can believe that your program does what it should.

[health.6 | normal | -]
Now I put a mistake into the program. A tiny torque that shouldn't be there. Half a millionth of a newton metre. In a real program, that could be a wrong sign somewhere, or an inertia matrix in the wrong frame. We do the same three runs again.

[health.7 | normal | -]
Six point one. Four point four. Four point three. The first number looks quite harmless. It's almost the same as before. But then the drift stops falling. You make the steps shorter and shorter, and it doesn't help. That's the sign. The error doesn't come from the step. It comes from the model.

[health.8 | normal | -]
So the size of the drift isn't the interesting part. The interesting part is how it changes. Engineers draw it in a diagram, the step to the right and the drift upwards, both on a logarithmic scale. Then order four is a straight line with a slope of four. And a mistake in the model is a line that bends and becomes flat.

[health.9 | normal | -]
And remember lesson two. A wrong sign in the cross product keeps the energy constant, and the length of H too. So don't be content with the energy. Look at the whole arrow in the inertial frame. In the lesson, there's a question about what the arrow sees, and the energy doesn't.

[health.10 | key | M&C §3.3.1, p. 79, Eq. (3.58); Vallado §8.5, p. 529]
Without a torque, H has to stand still in the inertial frame. With half the step, its drift has to fall by about sixteen. If it doesn't fall, look for a mistake in the model.

## gravity | 7 · Gravity pulls unevenly

[gravity.1 | normal | -]
Now our simulator works, and we give it its first real torque. It comes from gravity. And maybe that surprises you. Satellites are in free fall. Gravity pulls on every part. So why should it turn anything?

[gravity.2 | normal | M&C §3.3.6.1, pp. 103–104, Eq. (3.153)]
Because it doesn't pull on every part with the same strength. Gravity gets weaker with distance. The side of the satellite that's closer to the Earth is pulled a little more strongly than the far side. The difference is tiny, but it's always there.

[gravity.3 | normal | -]
How small is it? Take a boom with a mass of five kilograms at its end, five metres below the center of the satellite, at an altitude of five hundred kilometres. The extra force on this mass is about sixty millionths of a newton. That is what six milligrams weigh on the ground. A few grains of sand.

[gravity.4 | normal | -]
Now picture two such masses, at both ends of a long rod. If the rod points straight down, the lower mass is pulled a bit more. But the pull is along the rod, so it doesn't turn anything. If the rod is horizontal, both masses are at the same distance from the Earth. Nothing turns either.

[gravity.5 | question | -]
And if the rod is tilted, halfway between the two?

[gravity.6 | normal | M&C §3.3.6.1, pp. 103–105]
Then the lower mass is pulled more strongly, and it wants to go down. The upper mass is pulled less, so compared with the center, it wants to go up. Together, they turn the rod until it stands upright. So gravity acts like a very weak hand that wants to put every long body on its end.

[gravity.7 | normal | M&C §3.3.6.1, p. 104, Eq. (3.155)]
For any body, you add this up over all the pieces of mass. And something nice happens. All the details of the shape disappear, and only the inertia matrix is left. The torque is three times mu, divided by the radius cubed. And that is multiplied by n cross the inertia times n.

[gravity.8 | normal | M&C §3.3.6.1, p. 104, Eq. (3.155); Vallado §1.3.5, p. 31]
Let's go through it slowly. Mu is a constant that says how strongly the Earth pulls. The radius is the distance from the center of the Earth, not the altitude. And n is an arrow of length one, that points down to the Earth. This direction is called nadir. And please note, n has to be written in the axes of the body. This is where the attitude comes in.

[gravity.9 | normal | -]
You've seen this pattern before. In Euler's equations, we had omega cross the inertia times omega. Here, it's n cross the inertia times n. So you can use what you know. The cross product disappears when the two arrows are parallel. And that happens when n lies along a principal axis.

[gravity.10 | key | M&C §3.3.6.1, pp. 103–104, Eq. (3.155)]
Gravity pulls more strongly on the near side than on the far side, and that makes a torque. It depends on the inertia matrix, on the direction to the Earth, and on the distance cubed.

## rest | 8 · Where the satellite comes to rest

[rest.1 | normal | -]
Now let's compute it for a real shape. The satellite has the moments one hundred and forty, one hundred and sixty, and forty. So axis three is the easy one, the long axis. It flies at five hundred kilometres, and its long axis is tilted by twenty degrees away from the direction to the Earth.

[rest.2 | normal | Vallado §1.3.5, p. 31]
First, the factor in front. For the altitude, we add the radius of the Earth, and that gives six thousand eight hundred and seventy eight kilometres. Then three mu divided by the radius cubed is three point seven millionths. The unit is one over second squared.

[rest.3 | normal | -]
Next, the arrow n in the body. It has minus zero point three four along axis one, and zero point nine four along axis three. We multiply by the inertia, we take the cross product, and we multiply by the factor. The result points along axis two, and only there. It's one hundred and eighteen millionths of a newton metre.

[rest.4 | normal | -]
And the sign tells us the direction. It turns the long axis back towards the Earth. So if the tilt gets larger, there's a torque that brings it back. That's the marble in the bowl again.

[rest.5 | normal | M&C §3.3.8, p. 115, Eqs. (3.183) and (3.184)]
And just like a marble, it doesn't simply stop at the lowest point. It swings through, to the other side, and back again. This slow swinging is called libration. For our satellite, one swing forth and back takes sixty nine minutes. That's a pendulum with a lot of patience.

[rest.6 | question | -]
The torque is also zero if another principal axis points to the Earth, for example axis one. Could the satellite rest in that position, too?

[rest.7 | normal | M&C §3.3.6.1, p. 105]
On paper, yes. But not in reality. That's the marble on top of the ball. The smallest tilt makes it leave this position. Gravity always wants the axis with the smallest moment to point to the Earth. That's the axis along which the body is long.

[rest.8 | normal | M&C §3.3.6.1, p. 105; Ch. 1, p. 8]
Engineers use this on purpose. The satellite unfolds a long boom, with a small mass at its end. That makes two of the moments much larger, and the third one stays small. And then gravity holds the satellite upright, for free. You have to choose the right moment for unfolding the boom. Otherwise the satellite may settle upside down.

[rest.9 | question | M&C §3.3.6.1, p. 104]
There's one motion that gravity can never control. Which one? Think about the direction of the torque, compared with the arrow n.

[rest.10 | normal | M&C §3.3.6.1, pp. 104–105]
The torque is a cross product with n, so it's always at a right angle to n. It has no part along the line to the Earth. So the satellite can turn about this line as it likes, and gravity doesn't care. For this motion, you need something else, like a small wheel, or magnetic coils.

[rest.11 | normal | -]
And if you don't want this torque at all? Then it's a disturbance, and it's there on every orbit, day and night. For our satellite, it can be about two ten thousandths of a newton metre. If your wheels have to work against that for hours, it adds up. You'll need this in the project, and again when we choose the size of wheels in a later module.

[rest.12 | key | M&C §3.3.6.1, pp. 104–105]
Gravity turns the axis with the smallest moment towards the Earth, and lets it swing around this direction. About the line to the Earth itself, gravity can't do anything.

## recap | Recap

[recap.1 | normal | Vallado §8.5.1, p. 536]
Let's return to the two Landsat satellites. The computer printed a wrong position, and it looked just as good as the correct one. You now know how to protect yourself against that.

[recap.2 | normal | M&C §3.3.2, p. 84; Vallado §8.5, p. 529]
Attitude and rate go into one state with seven numbers. Every stage of the method gets its own time, its own state and its own torque. The fastest motion sets the step.

[recap.3 | normal | Vallado §8.5, p. 529; M&C §3.3.1, p. 79, Eq. (3.58)]
And then you don't believe it, but you check it. You compute with half the step, and compare. You watch H in the inertial frame. Its drift should fall by about sixteen, each time you cut the step in half. If it stays, the mistake is in the model.

[recap.4 | normal | M&C §3.3.6.1, pp. 103–105]
And gravity pulls unevenly. It turns the axis with the smallest moment towards the Earth, and it makes the satellite swing like a very slow pendulum.

[recap.5 | normal | -]
Now it's your turn. In derivation D seven, you find the first component of the gravity torque. In D eight, you find the factor of the Runge Kutta method. Then you write the last functions of this module. And before you run the drift study in the notebook, write down the slope that you expect.

[recap.6 | normal | -]
With that, you have everything for the project of this module, a tumbling satellite that you simulate from start to end. After that comes the exam.

[recap.7 | normal | -]
In Module one, you learned to describe a motion. In Module two, you learned why it happens. But a satellite also has to be somewhere. In the next module, we leave the turning aside, and look at the path around the Earth. See you there.
