# m09.L3 The cheapest landing

## open | A rocket that changes its mind

[open.1 | normal | Malyuta Tutorial, Fig. 18, p. 44]
A small rocket is in the air, over a test field. It could just come down where it is. But it has to land somewhere else, seven hundred and fifty metres to the side. So it needs a new way. And it needs it now, while it's flying, and while it's burning fuel.

[open.2 | normal | Malyuta Survey §3.1, p. 34]
That really happened. The rocket was called Xombie, and it flew seven times in three years. The method that you'll learn today is the heart of its computer program. It finds the cheapest way to the ground, and it needs one tenth of a second for it.

[open.3 | question | -]
But we already have a landing law, from the last lecture. ZEM and ZEV, one line, done. So why do we need something new?

[open.4 | normal | Malyuta Survey §3.1, pp. 32–33]
Because the old law is polite, but it's blind. It doesn't know that an engine has limits. It doesn't know that there may be a hill next to the landing place. And it saves effort, but it doesn't save fuel. We had to check all of that afterwards, and hope.

[open.5 | normal | -]
Today, we do it the other way round. We write down everything that we want, and everything that's forbidden. Then we give the whole list to the computer, and it finds the best landing. Not a good one. The best one.

[open.6 | normal | -]
Three things from before will help you. From Module eight, the rocket loses mass while it burns. From the last lecture, the push is thrust divided by mass, and gravity is separate. And from school, the logarithm. I'll remind you when we need it.

[open.7 | key | -]
By the end of this lecture, you'll know why a landing problem can be hard for a computer, and what makes it easy. You'll know the trick that turns the hard one into an easy one, without losing anything. You'll know how a flight becomes a list of numbers. And you'll know what the cheapest landing looks like, and why it looks so strange.

## engine | A stove that goes out

[engine.1 | normal | -]
Let's start with a gas stove. You can turn the flame up, but only to a maximum. And you can turn it down. But what happens if you turn it down too far?

[engine.2 | normal | Malyuta Tutorial, p. 8]
It goes out. A rocket engine is like that. If it burns too weakly, the flame inside gets unstable. So there's not only a largest thrust. There's also a smallest one. And in our problem, the engine stays on until the landing.

[engine.3 | normal | Malyuta Tutorial, Eq. (108), p. 47]
Our example today is a Mars lander. With a full tank, it has nineteen hundred and five kilos, and four hundred of them are fuel. Its engine can push with thirteen thousand newtons at most. And it cannot go below five thousand.

[engine.4 | question | -]
Now compare that with its weight. On Mars, gravity is three point seven one metres per second squared. So our lander weighs about seven thousand newtons. Can it hang in the air? And what does it do at the smallest thrust?

[engine.5 | normal | -]
It can hang in the air, because seven lies between five and thirteen. But at the smallest thrust, it falls. Slower than a stone, but it falls. That's going to be important later on. So keep the two numbers in mind. Five is a slow fall, and thirteen is a hard brake.

[engine.6 | normal | Malyuta Tutorial, Eqs. (95d) and (96), p. 45]
And what does it cost? The engine burns fuel in proportion to its thrust. At the smallest thrust, that's two and a quarter kilos each second. At the largest one, it's six. So even if you do almost nothing, the tank gets empty.

[engine.7 | normal | Malyuta Tutorial, p. 10, Eq. (S9)]
Then there's the ground. Imagine a big ice cream cone that stands on its tip, exactly on the landing place. The lander has to stay inside this cone, all the way down. So it always stays high enough, and it doesn't touch a hill next to the target. That's called the glide slope.

[engine.8 | normal | -]
In our example, the side of the cone goes up with thirty degrees. If you're far away, you have to be high. And you may only be low when you're almost there.

[engine.9 | normal | Malyuta Survey §3.1, Eqs. (63a)–(63f), pp. 32–33]
Now we have the whole list. We know the start, and we want to be at the target with a speed of zero. The engine pushes, gravity pulls, and the mass gets smaller. The thrust stays between its two limits. The way stays inside the cone. And of all the landings that do this, we want the one with the least fuel.

[engine.10 | key | -]
A real landing problem has a list of rules. The thrust has a top and a bottom, the way has to stay inside the cone, and the tank is limited. And the price is the fuel.

## valley | Why holes are bad

[valley.1 | normal | -]
Why cannot the computer just try everything? Because there's too much to try. For each second of the flight, you can choose a strength and a direction. So let's see how a computer searches.

[valley.2 | normal | -]
Imagine that you stand in the mountains, in thick fog. You want to find the lowest point. You cannot see it, but you can feel with your feet where it goes down. So you take a step down, and another one, until it doesn't go down any more.

[valley.3 | question | -]
Are you at the lowest point now?

[valley.4 | normal | Malyuta Tutorial, p. 6]
Only if there's just one valley. If there are two, you may sit in the wrong one, and you'd never know. But if the whole landscape is a single bowl, it doesn't matter where you start. You always arrive at the bottom, and the bottom is the best there is. Such a landscape is called convex.

[valley.5 | normal | Malyuta Tutorial, p. 5, Eq. (2)]
And it's not only the landscape. The area in which you're allowed to walk must be convex, too. There's a simple test for that. Take any two points that are allowed. Draw a straight line between them. If the whole line is allowed, for each pair of points, the area is convex. So a round plate is convex. A star isn't.

[valley.6 | question | -]
Now look at our engine. We draw the thrust as an arrow, and we only look at two directions. The arrow cannot be longer than thirteen, and it cannot be shorter than five. What does the allowed area look like? And does it pass the test?

[valley.7 | normal | Malyuta Tutorial, p. 8, Fig. S1]
It's a ring. And a ring doesn't pass. Take a thrust to the left, and a thrust to the right. Both are allowed. But the middle between them is almost zero, and that's in the hole. The engine cannot do that.

[valley.8 | normal | -]
The hole is the whole problem. If you walk from the left side to the right side, you have to go around it, on one side or on the other. So there are two ways, and suddenly there's more than one valley.

[valley.9 | normal | Malyuta Tutorial, pp. 3, 5–6]
And for a rocket, that's dangerous. A search with many valleys can take very long, or it can end in a bad place. For a convex problem, you know before the flight how much work the computer has at most. And you know that the answer is the best one. That's exactly what you want, if you've got fuel for one minute.

[valley.10 | plain | -]
So the goal for today is clear. We want a landscape with one valley, and an allowed area without holes. The cone of the glide slope is already fine. But the engine makes a hole, and we have to get rid of it.

## trick | How to fill a hole

[trick.1 | question | -]
What do you do with a hole? The simplest idea is to fill it. We just say that a weak thrust is allowed, too. Why is that a bad idea?

[trick.2 | normal | -]
Because the computer would use it. It'd plan a landing with a weak flame, and the real engine would go out. So the answer would be cheap, and wrong. We need something smarter.

[trick.3 | normal | Malyuta Survey §2.3, p. 20, Eq. (38)]
Here's the trick. We introduce a new number, capital gamma. Think of it as the throttle, so the thrust that you pay for. Gamma has to stay between five and thirteen. And the real thrust may be as large as gamma, or smaller.

[trick.4 | normal | Malyuta Tutorial, Eq. (97), p. 45]
And now the important part. The fuel that you burn depends on gamma, and not on the thrust. So if you set gamma to five, you burn for five. If the engine then only pushes with two, that's allowed in our calculation. But you've paid for five. The rest is wasted.

[trick.5 | normal | Malyuta Tutorial, p. 8, Fig. S1]
Let's draw it. The thrust goes to the left and to the right, and gamma goes up. The rule that the thrust may not be larger than gamma gives us a cone, like the one for ice cream. And with the two limits, we cut off the tip and the top. What's left is a solid piece, like a bucket full of sand.

[trick.6 | question | -]
Check it with our test. The thrust to the left, and the thrust to the right. Is the middle allowed now?

[trick.7 | normal | -]
Yes. In the middle, the thrust is almost zero, but gamma is still the same. You're inside the bucket. The hole is gone, and the set is convex. It's got one dimension more, and that made space.

[trick.8 | question | -]
But wait. We've allowed a thing that the real engine cannot do. In the middle of the bucket, it burns a lot and pushes only a little. So how can we be sure that the computer doesn't use that?

[trick.9 | normal | -]
Remember the ascent. There, a push had a price. At each moment, there's one direction in which a push helps you the most. Now suppose that you've already paid for gamma. Would you push only a little?

[trick.10 | normal | -]
Never. You'd take all of it, in the best direction. Everything else would be like buying a full tank, and pouring half of it on the street. So whoever wants to save fuel sits on the outer wall of the bucket, all by himself. And on the wall, the thrust is exactly as large as gamma.

[trick.11 | normal | Malyuta Survey §2.3, pp. 20–21]
That's the great discovery. Two researchers proved it in two thousand seven. You solve the easy problem, with the filled hole. And the answer is automatically one that the real engine can do. Nothing is lost. That's why it's called lossless convexification.

[trick.12 | normal | Malyuta Tutorial, pp. 46–47]
A proof has conditions, and you should know them. For example, there must really be a best direction. And the way may touch the cone of the glide slope for a moment, but it may not slide along it for a long time. For a normal landing, that's fine. But you check it. You look at the result, and you compare the thrust with gamma.

[trick.13 | key | -]
Fill the hole with a new number, and pay for that number. Then the cheapest answer has no waste, and it's an answer for the real engine.

## mass | The division that disturbs

[mass.1 | normal | Malyuta Tutorial, Eq. (97c), p. 45]
One problem is left. The push is the thrust divided by the mass. And the mass isn't a fixed number. It gets smaller, and how fast it gets smaller depends on the thrust. So one unknown is divided by another unknown. For our computer, that's crooked. It only likes straight rules.

[mass.2 | question | -]
What can we do? In the last lecture, we had the same question, and we found an elegant way around it. Do you remember?

[mass.3 | normal | Malyuta Tutorial, Eq. (98), p. 45]
We didn't ask for the thrust at all. We asked for the acceleration. So we do that again. We divide the thrust by the mass right away, and we call it u. And we do the same with gamma. Gamma divided by the mass is called sigma.

[mass.4 | normal | -]
Look what happens to the motion. The acceleration is u plus gravity. Nothing is divided any more. That's a straight rule. And the rule of the bucket stays the same, because we've divided both sides by the same mass. The length of u may not be larger than sigma.

[mass.5 | normal | -]
And the mass itself? Here we need the logarithm. The rocket burns a certain share of itself each second. And whenever something changes by shares, the logarithm makes it simple. A share becomes a step. So we don't calculate with the mass, but with its logarithm. We call it z.

[mass.6 | normal | Malyuta Tutorial, Eqs. (98)–(99), p. 45]
And z has a wonderfully simple rule. It falls, with a speed that's proportional to sigma. That's all. The mass has disappeared from the equations.

[mass.7 | question | -]
Now the price. We want the least fuel. That's the same as the most mass at the end. How do you say that with our new letters?

[mass.8 | normal | Malyuta Tutorial, p. 45]
The largest mass means the largest z. And z starts at a fixed value, and sigma pulls it down. So you want as little sigma as possible, added up over the whole flight. That's our new price. It's straight, too.

[mass.9 | normal | Malyuta Tutorial, Eq. (100), p. 45]
There's no free lunch, though. The limits of the engine are still limits for the thrust. If we divide them by the mass, they start to move. The lighter the lander gets, the more acceleration the same engine makes. In our letters, that's an e function of z, and that's a bent line.

[mass.10 | normal | Malyuta Tutorial, pp. 45–46]
The way out is an old friend, the Taylor polynomial. We replace the bent line by a simple curve that lies very close to it. The clever part is the choice of the side. We take the safe one. Then the computer's limits are a tiny bit tighter than the real ones, and never wider.

[mass.11 | normal | -]
Which polynomials do you take? And around which mass do you build them? That's D five and D six on paper. I'll only give you a hint about the idea. You need a guess for the mass that you can calculate before you know the flight.

[mass.12 | key | -]
Don't calculate with thrust and mass. Calculate with accelerations, and with the logarithm of the mass. Then the motion, the fuel, and the price are all straight.

## steps | A flight as a list

[steps.1 | question | -]
We still have a flight that goes on without a break. In fifty seconds, there are infinitely many moments. How do you put that into a computer?

[steps.2 | normal | -]
You cut it into pieces. We take forty pieces of the same length, and in each piece, the engine holds its push. So the push looks like a staircase. That's called a zero order hold, and you know it from the lectures about control.

[steps.3 | normal | -]
For each step, you now need three numbers. The push to the side, the push up, and sigma. Forty steps, that's one hundred and twenty numbers. That's our flight. From an infinite question, we've made a list.

[steps.4 | question | -]
But isn't that inaccurate? If you calculate in large steps, you usually make errors.

[steps.5 | normal | Malyuta Tutorial, p. 30]
Not here. If the push is constant, the acceleration is constant. And then you know the way exactly, from school. So a step isn't an approximation. At the end of each step, the calculated place is the real place. How you write that with two matrices, you'll find out yourself in the lesson.

[steps.6 | normal | Malyuta Tutorial, p. 52]
But there's one trap. We only check the rules at the end of each step. Between two of these points, nobody looks. So the way can cut a corner, and leave the cone for a moment. It's like a fence with only a few posts. More posts help.

[steps.7 | normal | Malyuta Tutorial, p. 45]
And what kind of problem do we have now? The rules for the motion are straight. And two of the rules are cones. The glide slope is one, and the bucket is the other one. The length of an arrow has to be smaller than a number. That's why it's called a second order cone program.

[steps.8 | normal | -]
You don't have to write the solver yourself. There are good ones, and they're free. You hand over the list, the rules, and the price. And you get back an answer. Or you get a word that's just as valuable. Infeasible. It means that no such landing exists.

[steps.9 | plain | -]
Cut the flight into steps, hold the push in each step, and check the rules at the ends. Then a landing is a list of numbers with straight rules and cones. And for that, there are very good programs.

## answer | What comes out

[answer.1 | normal | -]
Now let's do it. Our lander is two kilometres to the side of the target, and one and a half kilometres high. It moves away from the target with forty metres per second, and it sinks with thirty. So it even flies in the wrong direction.

[answer.2 | question | -]
Before I show you the answer, make a guess. The computer wants to save fuel. When does it push hard, when does it push weakly, and when does it take the middle?

[answer.3 | normal | Malyuta Survey §3.1, p. 33]
Here it is. It pushes with everything for fifteen seconds. Then it goes down to the smallest thrust, and stays there for more than twenty seconds. And then it pushes with everything again, until it stands on the ground. Maximum, minimum, maximum. It never wants the middle.

[answer.4 | question | -]
That's strange, isn't it? Nobody drives a car like that. Why does it never take the middle?

[answer.5 | normal | -]
Think of the price again. At each moment, you ask one question. Is a bit more push worth its fuel, right now? If the answer is yes, then it's yes for each newton, so you take them all. If it's no, you take as few as you can. It's like a light switch. Only at the moment when the answer changes, it's in between.

[answer.6 | normal | -]
And now look at the way. At the start, the lander turns around. It stops the wrong movement, and it takes speed towards the target. Then it lets itself fall, with the engine as weak as possible, and that's cheap. And then it brakes, late and hard, and it stands. A long and careful descent would cost more.

[answer.7 | normal | -]
Do you see the cone? The way touches it twice. Once after about thirteen seconds, when the lander is still far away. There, it even cuts the wall between two of our posts, by ninety centimetres. And at the end, it comes down along the wall, for the last seven seconds. That's not a short moment any more. So here, the proof alone doesn't help us, and we have to look.

[answer.8 | normal | -]
So let's look. We compare the thrust with gamma, for all forty steps. The largest difference is less than one hundredth of a newton. So nothing was wasted. The computer had the permission to cheat, and it didn't use it.

[answer.9 | question | -]
What would our old law do here, the one with ZEM and ZEV? We give it the same start and the same time.

[answer.10 | normal | -]
It wants fourteen thousand newtons at the start. But the engine ends at thirteen thousand. So already in the first second, the old law asks for something that doesn't exist. How large the difference in fuel is, that's what you'll find out in the project of this module.

[answer.11 | key | Malyuta Survey §3.1, p. 33]
The cheapest landing has three parts. Full thrust, smallest thrust, full thrust. Turn, fall, and brake late.

## time | One number is still missing

[time.1 | normal | -]
The solver needs to know how long the flight takes. We have to give it this number, and it finds the best landing for it. So how do we find the best time?

[time.2 | normal | -]
We try. We solve the whole problem for forty four seconds, for forty six, for forty eight, and so on. Each point on this picture is a complete landing.

[time.3 | question | -]
The first two points are missing. At forty four and at forty six seconds, the solver says infeasible. What does it want to tell us?

[time.4 | normal | -]
That there's no such landing. Not a bad one, not an expensive one. None at all that follows all of our rules. Why exactly, that's a question for you. It's at the end of the lesson. The border is a little below forty eight seconds.

[time.5 | normal | -]
Then the fuel goes down. At forty eight seconds, it's two hundred seventy seven kilos. At fifty six, it's two hundred forty three. And after that, it goes up again. That's the valley that you know from the last lecture.

[time.6 | normal | -]
Look at the right side. For long flights, the fuel goes up by about two and a quarter kilos each second. Do you know this number? It's what the engine burns at its smallest thrust. You cannot switch it off. So each second that you hesitate costs you about that much.

[time.7 | normal | Malyuta Tutorial, p. 47]
Now we want the bottom of the valley, and we want it with few attempts. Because each attempt is a complete landing. There's a nice method for this. It works because there's only one valley, and that has been shown for this problem.

[time.8 | normal | -]
You take two points inside, and you compare them. If the left one is cheaper, the bottom cannot be at the far right. So you cut that part off. Then you do it again with the rest. If you place the points cleverly, you can use one of them again. So each round only costs one new landing.

[time.9 | normal | -]
The clever place is the golden section, so the method is called golden section search. We start with four seconds, from fifty four to fifty eight. After nine landings, we know it to a fifth of a second. Fifty five and a half seconds, and two hundred forty three kilos.

[time.10 | normal | Malyuta Survey §3.1, p. 34; Malyuta Tutorial, p. 44]
And is that fast enough for a real rocket? You've heard it at the beginning. One tenth of a second for a landing, on an old processor. And the big rockets that come back from space and land on their legs use convex optimization, too.

[time.11 | plain | -]
Try the time from outside, and let the solver do the rest. Too short, and there's no landing. Too long, and the engine burns for nothing. And with the golden section, you need only a few attempts.

## recap | What stays

[recap.1 | normal | -]
What stays? A search is safe if there's only one valley, and if the allowed area has no holes. That's what convex means.

[recap.2 | normal | -]
An engine has a hole, because it cannot burn weakly. You fill the hole with a new number, and you pay for this number. And because nobody wants to pay for nothing, the answer is right for the real engine.

[recap.3 | key | -]
Divide by the mass, take the logarithm, and cut the flight into steps. Then the cheapest landing is a problem that a small computer can solve while you're falling.

[recap.4 | normal | -]
And the answer is full thrust, then weak, then full again. Turn, fall, and brake late. The time, you search from outside.

[recap.5 | normal | -]
In the lesson, you'll build this solver yourself. Start with ten steps, then it's fast, and you find your mistakes. On paper, there are D five and D six. And in the project, your two landing laws fly against each other.

[recap.6 | normal | -]
That was Module nine. Now you can navigate, you can control, and you can plan a path. Until now, those were separate pieces, and we tested each one alone. In Module ten, we put them all into one vehicle that really flies. With sensors that lie, and with a computer that has little time. Do the pieces still work, when they all depend on each other? See you there.
