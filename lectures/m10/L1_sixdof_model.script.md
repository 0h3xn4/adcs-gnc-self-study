# m10.L1 The 6-DOF quadrotor model

## open | A rocket that turned over

[open.1 | normal | RIA Novosti, 18 July 2013; FlightGlobal, July 2013]
In July two thousand thirteen, a Proton rocket takes off with three satellites on board. A few seconds later, it starts to lean. It tips over, and it rolls. It doesn't get far. It falls down close to the launch pad, and it explodes.

[open.2 | normal | RIA Novosti, 18 July 2013]
The investigators found something very small. The rocket had six sensors that measure how fast it yaws. Three of them were mounted upside down. They even had marks, because somebody had forced them into their place.

[open.3 | question | -]
Think about it for a moment. The sensors weren't broken. They measured the right number, every time. So why is an upside down sensor so dangerous?

[open.4 | normal | -]
Because it says left when it means right. Only the sign is wrong. A normal controller sees a turn, and pushes against it. With a wrong sign, it pushes in the same direction as the turn. So the more it helps, the worse it gets.

[open.5 | normal | -]
A plus and a minus. That's the kind of mistake that this lecture is about. We're going to build a complete model of a flying machine, and the hard part isn't the mathematics. The hard part is to know what each number means, and in which direction it counts.

[open.6 | normal | -]
You already have the pieces. In Module two, you had things that turn. In Module seven, you had controllers. In Module nine, you had a lander that was only a point. Now all the pieces have to live in one vehicle, at the same time.

[open.7 | normal | -]
Our vehicle is a quadrotor, so a small drone with four propellers. It's cheap, it's simple, and it cannot hide anything. If your signs are wrong, it's on the ground in one second.

[open.8 | normal | -]
This lecture builds the model. In the next one, we put a controller around it, and let it fly. Then we write the controller again, for a small chip. And at the end, we prove that the whole thing works.

[open.9 | key | -]
By the end of this lecture, you'll know the thirteen numbers that describe a flying drone. You'll know how four propellers become one push and three turning forces. And you'll know five ways to check a simulator that nobody has ever compared with a real flight.

## axes | Six arrows

[axes.1 | normal | -]
Before we write any equation, we draw arrows. We need two sets of three. One set belongs to the world, and it stays where it is. The other set belongs to the drone, and it moves with it.

[axes.2 | normal | -]
First, the world. The first arrow points north. The second one points east. And the third one points down, into the ground. North, east, down. That's the usual choice in aviation.

[axes.3 | question | -]
Down? That feels strange. Everybody else draws the third arrow up. Why would you do that to yourself?

[axes.4 | normal | -]
There are two good reasons. Gravity pulls down, so with this choice it's positive. And look at a compass from above. From north to east, you turn clockwise, and a heading grows in the same way. With the third arrow down, that's a positive turn.

[axes.5 | normal | Leake et al. 2024, p. 14, Fig. 9]
But there's a price. The height gets a minus sign. A drone that hovers one metre above the ground has a z of minus one. And that isn't only our habit. The simulator of the Mars helicopter does the same, and its authors remind you of it, right next to the plot.

[axes.6 | question | -]
So here's a quick one. Your drone hovers at one metre, and now it climbs by two more metres. What does z do?

[axes.7 | normal | -]
It goes from minus one to minus three. The drone goes up, and the number goes down. Say it once out loud, because you'll look at such plots for the whole module.

[axes.8 | normal | M&C §2.9.6, p. 55]
Now the drone. Its first arrow points forward. The second one points to the right, and the third one points down, through the belly. They meet in the centre of mass. A turn around the first arrow is a roll. Around the second one, it's a pitch. And around the third one, it's a yaw.

[axes.9 | normal | -]
How do you know which way is plus? Take your right hand, and point the thumb along the arrow. Your fingers show the positive turn. So a positive roll means right side down. A positive pitch means nose up. And a positive yaw means that the nose goes to the right.

[axes.10 | normal | Faessler et al. 2018, §II and Eq. (2), p. 2]
And now the trap. You find a good paper about quadrotors, from Zurich. You copy one line of it into your program. But in this paper, the third arrow of the world points up. So its gravity has a minus sign, and yours has a plus sign. Each of the two is right. Only the mixture is wrong.

[axes.11 | normal | M&C §2.9.6, p. 55]
Our book has the best advice for that. Whoever reads a source has to understand its conventions first. So for each function that you write, note down the arrows. Which world, which body, and which turn is positive.

[axes.12 | key | -]
North, east, down for the world. Forward, right, down for the drone. And up is minus z.

## state | Thirteen numbers

[state.1 | question | -]
Now imagine that you take a photo of a flying drone. You want to give it to a computer, and the computer shall tell you where the drone is one second later. What does it have to know?

[state.2 | normal | -]
Where the drone is. That's three numbers. But a photo isn't enough. A drone that stands in the air and a drone that shoots through the picture look the same. So we also need the speed. That's three more.

[state.3 | normal | -]
Then, which way the drone points. In Module one, we learned to say that with a quaternion. That's four numbers. And how fast it's turning, around each of its three arrows. That's three again.

[state.4 | normal | -]
Three, and three, and four, and three. That's thirteen. We call them the state. If you know the state now, and you know what the propellers do, you know everything that comes next.

[state.5 | normal | M&C §3.2, p. 71]
Let's be careful with the names. The place p and the speed v are counted along the arrows of the world. The quaternion takes you from the world to the body. And the turning rate, omega, is the rate of the body with respect to the world, but counted along the arrows of the body. That's also what a gyro on the drone would measure.

[state.6 | question | -]
You often read that such a model has six degrees of freedom. But we have thirteen numbers. How does that fit together?

[state.7 | normal | -]
Six is the number of ways in which the drone can move. Three to shift it, and three to turn it. For each of these, you need a position and a speed. That would be twelve. And the quaternion has one number more than it needs, because its length always has to be one.

[state.8 | plain | -]
So a state is like a complete note for a colleague who takes over. Where are we, how fast are we, which way do we look, and how are we turning. If one of these is missing, the colleague has to guess.

## push | Newton stands on the ground

[push.1 | normal | -]
Now we let things move. We begin with the easy half, so with the place and the speed. The place changes because of the speed. And the speed changes because of forces. That's Newton's law, and you know it from school.

[push.2 | normal | -]
How many forces do we have? In our model, only two. Gravity pulls the drone down. That's the weight. And the four propellers push. We add up their four pushes, and we call the sum the thrust, capital T.

[push.3 | normal | -]
And here comes the most important property of a drone. The propellers are screwed to the frame. So the thrust always points out of the roof of the drone. Not up. Out of the roof. If the drone leans, the thrust leans with it.

[push.4 | normal | -]
In the arrows of the body, that's wonderful. The third arrow points down through the belly, so the thrust is always zero, zero, minus T. Whatever the drone does, this line never changes.

[push.5 | question | -]
But Newton's law wants to be written in another set of arrows. Which one? And why?

[push.6 | normal | M&C §3.3.1, p. 79]
In the world. Newton's law holds in a frame that doesn't turn. If you sit in a car that goes around a corner, you feel pushed to the door, and nobody pushes you. That's what happens to Newton's law when your arrows turn. You get forces that nobody makes. The arrows of the drone turn all the time, so we stay on the ground.

[push.7 | normal | M&C §3.1.3, Eq. (3.15), p. 70]
Wait, you may say. The ground turns, too, once a day. That's true, and it does give small extra terms. For a drone with ten metres per second, that's about one and a half thousandths of a metre per second squared. Gravity is almost seven thousand times stronger. So we treat the ground as if it stood still, and we write that down as a choice.

[push.8 | normal | -]
Now we have the thrust in the arrows of the body, and we need it in the arrows of the world. That's exactly what the attitude matrix is for. It turns components from one set of arrows into the other. But only in one direction. For the way back, you need its transpose.

[push.9 | question | -]
So which one do you need here? The matrix, or its transpose?

[push.10 | normal | -]
This answer, I'll leave to you, and I mean it. It's a mistake that you can make in two seconds. The nasty part is that the wrong choice looks fine, as long as the drone is level. So your test has to lean. The grader knows that, too.

[push.11 | key | -]
Newton stands on the ground. Gravity is constant there. The thrust comes from the body, and you have to turn it into the world before you add the two.

## turn | Euler rides along

[turn.1 | normal | -]
Now the second half, the turning. You had all of it in Module two, so we only bring it back. For turning, the role of the mass is played by the inertia, J. It says how hard it is to turn a thing, and that depends on the direction.

[turn.2 | normal | M&C §3.3.2, pp. 80–81]
And here's the reason why we change the seat. Seen from the drone, the battery is always at the same place, and so are the motors. So in the arrows of the body, J is constant. Seen from the ground, the battery flies around, and you'd have to calculate J again and again. So Newton stands on the ground, but Euler rides along.

[turn.3 | normal | M&C §3.3.2, Eqs. (3.79d)–(3.81), p. 84]
But the arrows of the body turn. And we've just heard what happens then. You get an extra term. Here, it's omega cross J omega. The turning force tau has to do two jobs. It changes the rate, and it pays for this extra term.

[turn.4 | normal | -]
You know what this term can do. In Module two, a turning thing began to tumble, and nobody had touched it. That was this term, all alone. A slow drone hardly feels it. But a fast flip does, so it stays in.

[turn.5 | normal | M&C §3.2.1, Eq. (3.18), p. 71]
One piece is missing. The rate has to change the quaternion. That's the line from Module one. The change of q is one half, times omega, times q. We write omega as a quaternion with a zero at the end.

[turn.6 | normal | -]
And that's it. Four lines. The speed changes the place. The forces change the speed. The turning forces change the rate. And the rate changes the attitude. All the thirteen numbers have their rule now.

[turn.7 | question | -]
Two of these lines are about moving, and two are about turning. Do they know about each other? Or do we really have two separate problems?

[turn.8 | plain | -]
They're connected at one single point. The attitude decides where the thrust points. So the turning half steers the moving half. The other way round, nothing comes back. In our model, a drone turns in the same way, no matter how fast it flies.

## slide | It cannot go sideways

[slide.1 | normal | -]
Let's look at this one point, because it explains almost everything about drones. A car has wheels, and a boat has a rudder. What does a drone have, if it wants to go to the right?

[slide.2 | normal | Grip et al. 2018, §II.A, p. 4]
Nothing. There's no propeller that pushes sideways. So it has to lean first. The thrust leans with it, and a small part of the thrust points to the side now. The helicopter on Mars did it in the same way. Its engineers say that the sideways motion is controlled indirectly, through roll and pitch.

[slide.3 | question | -]
Now a small experiment, before we build any controller. The drone hangs in the air. The propellers carry exactly its weight. And then we lean it to the right by one single degree, and we let go. What do you think happens in the next three seconds?

[slide.4 | normal | -]
Let's calculate it. After one second, it has moved by not even nine centimetres. You'd hardly see it. After three seconds, it's seventy seven centimetres. After five seconds, more than two metres. And it's getting faster and faster.

[slide.5 | normal | -]
And the height? After three seconds, it has lost seven millimetres. So that's the sneaky thing. It looks as if it was hovering perfectly, and at the same time it slides into the wall.

[slide.6 | question | -]
A ball in a bowl rolls back to the middle. Does anything pull our drone back?

[slide.7 | normal | -]
No. Nothing in our four lines cares about one degree. No force and no turning force brings it back to level. A marble on a table does the same. If you push it, it just goes. That's why the next lecture is about controllers.

[slide.8 | normal | Faessler et al. 2018, Eqs. (2) and (4), p. 2]
Before we go on, let's be honest about what we left out. The air doesn't slow our drone down. Our motors change their thrust at once. And the spinning propellers don't act like small gyroscopes. The paper from Zurich, for example, has the drag of the rotors in it, and the gyroscopes, too.

[slide.9 | normal | -]
Is our model wrong, then? It's simple, and it's wrong in places that we know. That's the difference. You write the list down, and later you check what it costs. That's what happens in lecture four, and with your own drone.

[slide.10 | key | -]
A drone can only push through its roof. So it leans first, and it moves second. And without a controller, nothing brings it back.

## rotors | Four propellers and a spare hand

[rotors.1 | normal | -]
Up to now, we've said thrust and turning force, as if we could just order them. But a drone only has four motors. So how do four propellers make all of that?

[rotors.2 | normal | PX4 airframe 4001_quad_x]
Look at the drone from above. It has the shape of an X, so the nose points between two arms. We number the propellers in the same way as P X four, a well known open autopilot. One is front right. Two is rear left. Three is front left, and four is rear right.

[rotors.3 | normal | PX4 airframe 4001_quad_x]
That order looks funny. But it has a pattern. One and two sit across from each other, and they spin in the same direction. In our course, that's counter-clockwise, seen from above. Three and four are the other pair, and they spin clockwise.

[rotors.4 | question | -]
Why don't they all spin in the same direction? That would be cheaper. You'd need only one kind of propeller.

[rotors.5 | normal | -]
Imagine that you sit on an office chair, and you hold a heavy fan over your head. You push its blades to the left. Then the chair turns to the right. The motor has the same problem. It pushes the propeller against the air, and the air pushes back. So the motor turns the body in the other direction.

[rotors.6 | normal | -]
If all four spun in the same direction, the drone would start to turn, and it would never stop. With two of each kind, the pairs cancel. It's like two people on two chairs who push against each other.

[rotors.7 | question | -]
And here comes a nice idea. This turning force is a problem, but we can also use it. How could you turn the nose of a drone, without any tail rotor?

[rotors.8 | normal | -]
You make one pair a bit stronger, and the other pair a bit weaker. The sum stays the same, so the drone stays at its height. But the pairs don't cancel any more, and the drone turns. That's the whole secret of the yaw.

[rotors.9 | normal | -]
Now the signs. Propeller one spins counter-clockwise, seen from above. So the body wants to go clockwise, and the nose goes to the right. Our third arrow points down, so that's a positive yaw. Propellers one and two have a plus here, and three and four have a minus.

[rotors.10 | normal | -]
But a propeller has a second way to turn the body, and it's much stronger. It sits at the end of an arm. If it pushes, that corner goes up. A push, times the length of a lever. That's the turning force from Module two, r cross f.

[rotors.11 | question | -]
Let's test our signs with that. Only propeller one is running, front right. Which way does the drone tip? Think of the corner first, and of the signs second.

[rotors.12 | normal | -]
The front right corner goes up. So the drone rolls to the left. A roll to the right was positive, so this roll is negative. And the nose goes up, so the pitch is positive. If your program says anything else here, stop, and look for the sign. This test costs you one minute.

[rotors.13 | plain | -]
So each propeller does three things at once. It lifts, it tips, and it twists. You never get only one of them.

## mixer | Four in, four out

[mixer.1 | normal | -]
Three things at once, for four propellers. That sounds like a mess. But there's a tidy way to write it. Because everything is proportional. If a propeller pushes twice as hard, it also tips twice as hard, and it twists twice as hard.

[mixer.2 | normal | -]
So we can put it into a table. Four numbers go in, the thrusts of the four propellers. And four numbers come out. The total thrust, and the three turning forces, for roll, for pitch and for yaw. In between sits a matrix with four rows and four columns. It's called the mixer, B.

[mixer.3 | question | -]
Sixteen numbers, and each of them with a sign. How do you fill in such a table, without getting lost?

[mixer.4 | normal | -]
One column at a time. Because a column has a meaning. The first column says what propeller one does, if it runs all alone, with one newton. We've just done exactly that in our heads. Lift, tip left, nose up, and twist to the right.

[mixer.5 | normal | -]
Then you do the same for propeller two, and so on. Each time, it's one cross product, and one twist. You don't have to understand the whole table at once. You only have to understand one propeller, four times. The formulas are yours. One row is your derivation, D one.

[mixer.6 | question | -]
Then you check the table as a whole. What has to come out, if all four propellers push equally strong?

[mixer.7 | normal | -]
Only thrust. The left side and the right side cancel. The front and the back cancel. And the two pairs of spins cancel. So you put in one, one, one, one, and you want to see four, zero, zero, zero. If there's a number in the wrong place, you know at once in which row.

[mixer.8 | normal | -]
And now the other direction. A controller doesn't think in propellers. It says, I want this thrust, and this roll, and no yaw. Then somebody has to say what each propeller has to do. That's the table backwards, so the inverse of B.

[mixer.9 | normal | -]
For our drone, this works, because four numbers go in and four come out, and no propeller is superfluous. It has a name, allocation. In the next lecture, it's the last step before the motors.

[mixer.10 | question | -]
But the table backwards doesn't know everything. It could tell a propeller to push with minus two newtons. Can it do that?

[mixer.11 | normal | -]
No. A propeller can only push, never pull. And at the top, it has a limit, too. The mathematics doesn't know that. So you have to remember it, and it's going to come back in the next lecture.

[mixer.12 | key | -]
The mixer turns four thrusts into one push and three turning forces. You build it column by column, and you use it backwards to fly.

## step | From one moment to the next

[step.1 | normal | -]
So now we have the rules. They tell us how the thirteen numbers change at this moment. But we want to know where the drone is in one second. So we have to go forward in time, in small steps.

[step.2 | question | -]
The simplest way is this. You look at the speed now, and you walk with it for one step. Then you look again. What's wrong with that?

[step.3 | normal | -]
You walk with old information. It's like driving with your eyes closed, and opening them once per second. In a curve, you always end up a bit too far outside. Smaller steps help, but slowly. Half the step, half the error.

[step.4 | normal | Vallado §8.5, Eq. (8-6), p. 529]
You know the better way from Module two. Runge Kutta. You look four times within one step. At the start, twice in the middle, and at the end. Then you mix the four answers. The two in the middle count double.

[step.5 | normal | -]
During the step, we hold the four thrusts constant. A real controller works like that, too. It gives a command, and then nothing changes until the next one. We had this in the last lecture, it's called a zero order hold.

[step.6 | normal | -]
And after each step, there's one small repair. The length of the quaternion has to be one. The steps don't know that, so it drifts away a tiny bit. So we divide it by its length, and it's clean again.

[step.7 | normal | -]
In this module, one step is four milliseconds. So that's two hundred and fifty steps for each second of flight. The grader checks that this is fine enough. And it's also a hint for you. Your function runs four times per step, so it shouldn't be slow.

[step.8 | plain | -]
So a simulator is quite a simple machine. You give it a state and four thrusts. It thinks for a moment, and it gives you the state four milliseconds later. And then you give it that one.

## trust | Can you believe it?

[trust.1 | question | -]
And now it runs. It draws nice curves. And here comes the question that a good engineer asks at this point. How do you know that the curves are right?

[trust.2 | normal | Grip et al. 2018, §I.A, p. 2]
You'd like to compare them with a real flight. But maybe there isn't one yet. Before the helicopter flew on Mars, nothing with propellers had ever flown there. And you cannot rebuild Mars completely on the Earth. The engineers had to trust their simulation, at least in part.

[trust.3 | normal | -]
But you're not helpless. There are special cases where you know the answer without any computer. The trick is to put these cases in, and to see if the known answer comes out. We take five of them.

[trust.4 | normal | -]
The first one is, do nothing. The drone is level, and each propeller carries one quarter of the weight. A drone with eight hundred grams needs about two newtons from each. Then nothing may change. Not one of the thirteen numbers. And it has to work for each heading, not only for north.

[trust.5 | normal | -]
The second one is, let it fall. You switch off all the propellers. Then the drone has to fall like a stone, with exactly g. After two seconds, it's almost twenty metres lower. And now lean it, or turn it upside down. It has to fall in the same way. Gravity doesn't care how you hold a stone.

[trust.6 | question | -]
For the third one, you need a quantity that never changes. You had two of them in Module two. Do you remember what stays constant, when nothing turns a body from outside?

[trust.7 | normal | M&C §3.3.1–3.3.2, pp. 79–84]
The angular momentum, seen from the world, and the energy of the turning. So you give all the propellers the same thrust, and then nothing turns the drone from outside. You throw it into a wild tumble, and you watch. The three rates swing up and down. But these two lines have to stay flat.

[trust.8 | normal | -]
That's a very strong test. In our example, the rates change by several radians per second, and the two lines stay flat to more than eight digits. A wrong sign in Euler's equation cannot hide there.

[trust.9 | normal | -]
With the propellers off, there's one more. The whole energy stays constant. The energy of the motion, the energy of the turning, and the energy of the height. Look at the last term. There's a minus in front of m g z.

[trust.10 | question | -]
Is that a mistake? Why is there a minus?

[trust.11 | normal | -]
It's right. Our z counts down. If the drone climbs, z gets smaller, and minus z gets larger. So the energy grows when it climbs, as it has to. The third arrow is back.

[trust.12 | normal | Vallado §8.5, p. 529]
The fourth test asks about the steps. Runge Kutta makes an error, but we know how this error shrinks. If you make the step half as long, the error gets sixteen times smaller. Two times two times two times two.

[trust.13 | normal | -]
So you calculate the same tumble three times. With sixteen, with eight and with four milliseconds. Each time, the error gets sixteen times smaller. With the simple method, it only gets two times smaller. If you see something like two here, and you wanted sixteen, there's a mistake in one of the four looks.

[trust.14 | normal | Leake et al. 2024, p. 11]
And the fifth one is a second opinion. You write the model again, in another way. For example with a matrix, where you had a quaternion, and with another method for the steps. Two programs that make the same mistake are rare. The people with the Mars helicopter did that, too. They compared their simulator with a second program for helicopters.

[trust.15 | question | -]
So your simulator passes all of the five tests. Is it right now?

[trust.16 | normal | Gundy-Burlet 2013, §III, p. 3]
It solves your equations correctly. That's called verification. But maybe your equations aren't the ones of the real drone. Nobody has asked the air yet. How well the model fits reality, that's called validation. And for this, you need the real vehicle.

[trust.17 | key | -]
Verification asks, do I solve my equations correctly? Validation asks, are these the equations of the real world? For the first one, you need known answers. For the second one, you need a flight.

## recap | What stays

[recap.1 | normal | -]
Let's put it together. We began with six arrows. North, east, down, and forward, right, down. The rocket at the beginning had three small sensors with the wrong direction, and that was enough.

[recap.2 | normal | -]
Then thirteen numbers. The place, the speed, the attitude and the rate. Newton stands on the ground, and Euler rides along. And the attitude is the bridge, because the thrust always goes through the roof.

[recap.3 | normal | -]
Four propellers make one push and three turning forces. Each of them lifts, tips and twists. The mixer writes that down, one column for each propeller.

[recap.4 | normal | -]
And you don't believe your own simulator, until it has passed. It hovers, it falls, it keeps what has to stay constant, its error shrinks by sixteen, and a second program agrees.

[recap.5 | normal | -]
Now it's your turn. In the lesson, you write five functions, and the check tries all of this on them. And there are two derivations. In D one, you write one row of the mixer. In D two, you find out how strongly a drone speeds up when it leans.

[recap.6 | normal | -]
At the end, we have a drone that does exactly what physics wants. That's the problem. It leans by one degree, and it slides into the wall. In the next lecture, we give it eyes, a sense of balance, and a pilot. And none of the three may ever look at the true numbers.
