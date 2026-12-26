# m09.L2 Landing with polynomials

## open | Two kilometres above the Moon

[open.1 | normal | NASA TN D-6846, pp. 9–10]
In the last lecture, two people took off from the Moon. Now we go back a day. The same two people are still in the air, on their way down. They're about two kilometres high. The landing place is still more than eight kilometres away. And every second, they sink by forty four metres.

[open.2 | normal | NASA TN D-6846, pp. 4, 6]
A small computer flies the ship. It knows where it is and how fast it is. And it has to answer one question, again and again. How strong should the engine push right now, and in which direction?

[open.3 | question | -]
Why is that so hard? You've done something like it a thousand times. You ride your bike to a red light, and you want to stop exactly at the line. What do you have to get right?

[open.4 | normal | -]
Two things at once. The place, and the speed. If you brake too early, you stand still before the line. If you brake too late, you're at the line, but you're still moving. On the Moon, the second mistake ends the trip.

[open.5 | normal | -]
And a lander has it harder than a bike. It moves in all directions, gravity pulls all the time, and there's no road that holds it. If you just switch the engine off to think about it, you fall.

[open.6 | normal | -]
For the ascent, we didn't care where exactly we arrived over the ground. Now we care about everything. The place, the speed, and the time. The nice thing is that for this problem, there's an answer that fits in one line.

[open.7 | normal | -]
You need only two things from before. How things fall, so half of the acceleration, times the time squared. And from Module eight, delta v, the measure for the fuel. Everything else, we build together.

[open.8 | key | -]
By the end of this lecture, you'll be able to say how much you'd miss the target without the engine. You'll know the push that corrects this miss with the least effort, and why it keeps working when something goes wrong. You'll know what Apollo changed. And you'll know how to choose the time for the landing.

## model | The last few kilometres

[model.1 | normal | Malyuta Survey §3.1, p. 30]
Let's build our world first. We only look at the last few kilometres. The landing place is the origin, so zero, zero. One axis goes to the side, and one goes up. In three dimensions, there's a third axis, but it works exactly like the first one.

[model.2 | normal | Malyuta Survey §3.1, Eq. (59b), p. 31]
So close to the ground, the Moon looks flat, and gravity has the same strength everywhere. We write it as a vector, g. To the side, it's zero. Upwards, it's minus one point six two metres per second squared. Minus, because it pulls down.

[model.3 | normal | -]
The second player is the engine. It gives the lander an acceleration, and we call it a. That's the thrust, divided by the mass. We can choose how strong it is, and where it points.

[model.4 | question | -]
Now a small trap. Somebody gives you a number, and calls it the acceleration of the lander. Do they mean the engine alone, or the engine and gravity together?

[model.5 | normal | Malyuta Survey §3.1, Eq. (59b), p. 31]
You always have to ask. With the letter a, we only mean the push of the engine. The real change of the speed is the sum. The push, plus gravity. If the lander hangs still above the ground, this sum is zero, but the push isn't.

[model.6 | normal | -]
You may miss the mass here. Doesn't a lander get lighter while it burns fuel? Yes. But we first ask which acceleration we want. Then we multiply it by the mass that we have at this moment, and that's the thrust. The mass comes in at the very end.

[model.7 | normal | -]
Now the clock. We decide that the landing takes a fixed time. The time that's left until the landing has its own name. Time to go. It starts with the full time, and it counts down to zero, like the clock before a rocket launch.

[model.8 | normal | -]
And here's our example. Our small lander is two kilometres to the side of the target, and one and a half kilometres high. It flies towards the target with sixty metres per second, and it sinks with forty. And we give it sixty seconds.

[model.9 | plain | -]
So the task is this. In sixty seconds, be at zero, zero. And be there with a speed of zero. We know where we are, and we know how fast we are. We're looking for the push, for each of these sixty seconds.

## miss | What if you do nothing?

[miss.1 | question | -]
Where do you start with such a problem? With a surprising question. What happens if we do nothing at all? If we switch the engine off now, where will we be in sixty seconds?

[miss.2 | normal | -]
That's easy to calculate, because without the engine, the lander is just a stone that somebody has thrown. It keeps its speed, and it falls. To the side, sixty metres per second for sixty seconds, that's three thousand six hundred metres. But the target is only two thousand metres away. So we fly sixteen hundred metres too far.

[miss.3 | normal | -]
And the height? We sink with forty metres per second, that takes away two thousand four hundred metres. And gravity makes us faster. That's half of one point six two, times sixty, times sixty. Another two thousand nine hundred metres.

[miss.4 | normal | -]
We only had fifteen hundred. So in the calculation, we end more than three thousand eight hundred metres under the ground. In reality, of course, we'd hit the Moon much earlier, after about twenty five seconds. But the calculation doesn't care about the ground. It only shows how much is missing.

[miss.5 | normal | Malyuta Survey §3.1, Eq. (61a), pp. 31–32]
This arrow, from the point where we'd end, to the point where we want to be, has a name. It's called the zero effort miss. Zero effort, because we didn't do anything. The short name is ZEM.

[miss.6 | normal | Malyuta Survey §3.1, Eq. (61a), p. 31]
Here it is as a formula. The target, minus everything that happens on its own. That's the place where we are, plus the speed times the time to go, plus half of gravity times the time to go squared. For us, that's plus sixteen hundred to the side, and plus three thousand eight hundred sixteen up.

[miss.7 | normal | Malyuta Survey §3.1, Eq. (61b), p. 32]
And we do the same for the speed. Without the engine, how much would be missing at the end? That's the zero effort velocity, ZEV. It's the speed that we want, minus the speed that we have, minus gravity times the time to go. For us, plus sixty to the side, and plus one hundred thirty seven up.

[miss.8 | question | -]
Have a look at these two formulas. We're looking for the push of the engine, and it has to fight gravity. Do we have to add something for gravity later on?

[miss.9 | normal | -]
No, and that's the beauty of it. Gravity is already inside. We've asked where we'd fall, and falling is gravity. So whatever ZEM and ZEV tell us, it's the pure push of the engine. If you add gravity once more, you count it twice.

[miss.10 | normal | -]
You know this kind of thinking from throwing a ball for a dog. You don't look where the dog is. You look where it will be. ZEM and ZEV look ahead in the same way. They don't ask where the lander is wrong now. They ask where it will be wrong.

[miss.11 | key | -]
Two arrows hold everything that the engine still has to do. ZEM is the miss in the place, ZEV is the miss in the speed, if nobody does anything. And gravity is already inside both.

## push | The gentlest way

[push.1 | question | -]
Now we know what has to be corrected. But how? You could push hard at the beginning, and then again at the end. Or a bit all the time. How many ways are there that bring you to the target in sixty seconds?

[push.2 | normal | -]
Infinitely many. That's the same as with the bike. There are many ways to brake, and all of them end at the line. So we need a rule that says which one is the best. We've got to give each way a price.

[push.3 | normal | Malyuta Survey §3.1, Eq. (59a), p. 31]
Our price is this. We take the push at each moment, we square it, and we add it up over the whole flight. That's called the control effort, or the energy. The smaller, the better.

[push.4 | question | -]
Why the square? Let's take only one direction, up, and only three moments. In the first plan, the engine pushes with one, then with five, then with three. In the second plan, with two, with three, and with four. Which one do you like better?

[push.5 | normal | -]
Both have a sum of nine. So both change the speed by the same amount. But look at the squares. One, twenty five, and nine, that's thirty five. The other one gives four, nine, and sixteen. That's only twenty nine. The square doesn't like peaks. It wants a calm engine.

[push.6 | normal | -]
And do both plans end at the same place? For that, we need one more idea. An early push is worth more than a late one, because the speed that it gives has more time to work. You know that from the ascent.

[push.7 | normal | -]
So let's count. After the last moment, we stop. The first one still has two steps to work. The second one has one step. The third one has none. First plan. Two times one, plus five. That's seven. Second plan. Two times two, plus three. Also seven. The same speed and the same place, but calmer.

[push.8 | normal | -]
How did we get from the first plan to the second one? We took two away from the middle, and we gave one to each neighbour. Such a swap never changes the place, and it never changes the speed. It's free. So we may do it wherever we like, and as often as we like.

[push.9 | question | -]
So when are we done? What does a plan look like, when no swap can make it better any more?

[push.10 | normal | -]
Two, three, four. The middle one is exactly the average of its neighbours. If it's higher, you take something away. If it's lower, you add something. And if that's true for every three moments in the flight, there's only one shape left. A straight line.

[push.11 | normal | Malyuta Survey §3.1, p. 32]
That's the great result of this chapter. The push with the least effort changes like a straight line in time. For each direction, there's one line. It can start high and end low, or the other way round. But it never bends.

[push.12 | normal | -]
And now the name of this lecture. If the acceleration is a straight line, the speed is a parabola, and the place has the time to the power of three. That's a polynomial with four numbers. And we have four conditions. The place and the speed now, and the place and the speed at the end. Four for four. So there's exactly one solution.

[push.13 | normal | -]
Here's our example. One line for the push to the side, one line for the push up, and the way that comes out of it. The lander comes down along this way, it gets slower and slower, and it arrives at zero, zero, with a speed of zero.

[push.14 | key | -]
The gentlest way to the target has a push that changes like a straight line. For each direction, two conditions now and two conditions at the end fix it completely.

## law | One line for the computer

[law.1 | normal | -]
The computer doesn't need the whole line. It only needs the push for right now. So let's ask which push that is, for a given miss.

[law.2 | question | -]
Let's think about the time first. You miss the target by one hundred metres. Once, you have ten seconds to correct it. And once, you only have five. How much harder do you have to push in the second case?

[law.3 | normal | -]
Twice as hard? No, four times. The way that you gain with a push grows with the time squared. You know that from falling. With half the time, you only get a quarter of the way. So for the miss in the place, we divide by the time to go squared.

[law.4 | normal | -]
And for the miss in the speed, it's simpler. Speed grows with the time itself. Half the time, twice the push. So here, we only divide by the time to go.

[law.5 | normal | Malyuta Survey §3.1, p. 31]
Now we put it together. The push is a number, k one, times ZEM, divided by the time to go squared. Plus another number, k two, times ZEV, divided by the time to go. That's the whole law. One line, for each direction.

[law.6 | normal | -]
You can check it with the units. Metres, divided by seconds squared, that's an acceleration. Metres per second, divided by seconds, that's an acceleration, too. So k one and k two have no units. They're plain numbers, and they're the same for every lander and every moon.

[law.7 | question | -]
And which numbers are they? That's yours. It's derivation D three, on paper. You take the straight line, and you let it repair ZEM and ZEV. But I'll give you a test that your answer has to pass. The lander stands still, exactly on the target, and gravity is switched off. What should the law say?

[law.8 | normal | -]
Nothing. The push has to be zero. And it is, because ZEM is zero, and ZEV is zero. It works the other way round, too. If the push is zero although you're not going to arrive, something is wrong.

[law.9 | normal | Malyuta Survey §3.1, p. 31]
This law is called E guidance. It was published in nineteen sixty four, in the middle of the preparations for the Moon. And it's still a good first choice, because you can calculate it in no time, and you understand every piece of it.

[law.10 | question | -]
But be careful with one word. We've found the least effort. Is that the same as the least fuel?

[law.11 | normal | Everett & Iyer 2020, p. 3]
No. Think of the two plans from before. One, five, three, and two, three, four. The sum is nine both times, so they need the same delta v. For the fuel, they're equal. Only the square sees a difference. So this law isn't the best one for the fuel. But it's quite close, and that's why people like it.

[law.12 | key | -]
The push for right now is ZEM divided by the time to go squared, plus ZEV divided by the time to go, each with its own fixed number. It gives the least effort, not the least fuel.

## fly | On the way down

[fly.1 | normal | -]
We can use this law in two ways. The first way. We calculate the whole straight line once, at the start, and then we just play it back. That's the plan. The second way. We calculate the push again at each moment, with the place and the speed that we have then.

[fly.2 | question | -]
Suppose that nothing goes wrong. The lander is exactly on the plan. Now we calculate again, in the middle of the flight. Do we get the same push as in the plan, or a different one?

[fly.3 | normal | -]
Think of a trip by train. You've found the best way from Berlin to Rome, and it goes through Munich. Now you're in Munich, and you ask again. The best way from here is simply the rest of your old way. If there was a better one, you'd have taken it from the start.

[fly.4 | normal | -]
It's the same for the lander. The rest of the best way is the best way for the rest. So on the plan, both give the same push. You can see it here. The points are calculated again and again during the flight, and they lie exactly on the line. In the notebook, you'll check it with your own code.

[fly.5 | question | -]
So why should we calculate again, if nothing changes? Because in reality, something always changes. Let's test it. After twenty seconds, something gives our lander five metres per second to the side. It's now a bit too slow. We just play back the plan. What happens?

[fly.6 | normal | -]
The plan doesn't know about it. The lander carries this error along, for the forty seconds that are left. Five times forty, that's two hundred metres. So it comes down two hundred metres before the target, and it still slides over the ground with five metres per second. It would tip over.

[fly.7 | normal | Malyuta Survey §3.1, p. 31]
Now the same thing with the law. It calculates again, and it sees a new ZEM and a new ZEV. It doesn't ask where the error comes from. It just makes a new best way, from here to the target. And it lands exactly at zero, zero. That's called explicit guidance. The target is in the calculation, every single time.

[fly.8 | normal | -]
But this strength has a price. Look at the time to go, down there in the fraction. Take the same small miss once with sixty seconds to go, and once with six. The time is ten times shorter. So the push for it is one hundred times larger.

[fly.9 | normal | -]
You know that from parking a car. If you see early that you're too far to the left, a small turn is enough. If you see it in the last metre, you turn the wheel like crazy. And if the sensor is wrong by a few metres, the engine jumps for nothing.

[fly.10 | question | NASA TN D-6846, p. 6]
And what happens at zero? We divide by zero, and the push gets infinite. So what do you do with a law that goes crazy exactly at the moment of the landing?

[fly.11 | normal | Kraft et al. 1970, pp. 2–3]
You stop using it in time. Apollo did that when ten seconds were left. Then a simpler rule took over. It didn't care about the place any more. It only held the speed. Straight down, with three feet per second. That's about ninety centimetres, like a slow walk.

[fly.12 | key | -]
On the plan, the law gives the same push as the plan. Off the plan, it finds a new way. But close to the ground, small errors make large pushes. So you hand over before the time runs out.

## apollo | A window for the crew

[apollo.1 | normal | -]
Let's look at the end of our example once more. We arrive at the right place, with the right speed. But how does the lander stand?

[apollo.2 | normal | -]
The engine sits at the bottom, and it pushes along the body. So the lander always points in the direction of the push. In our example, the last push isn't straight up. It leans by twenty six degrees. That isn't how you want to touch the ground.

[apollo.3 | question | -]
Couldn't we just ask for an upright landing? Think of the straight line, and of the four conditions. Is there something left that we can still choose?

[apollo.4 | normal | Everett & Iyer 2020, p. 3]
No. The place and the speed have used up everything. The last push is whatever comes out. The engineers of Apollo didn't like that, and not only because of the ground.

[apollo.5 | normal | NASA TN D-6846, p. 10]
They had a crew, and the crew had a window. In the last few kilometres, the two should see the place where they were going to land. But the window looks forward. If the lander lies on its back to brake, you see only the sky. So the ship has to stand up in time.

[apollo.6 | normal | Malyuta Survey §3.1, p. 32]
So they added one more wish. Not only the place and the speed at the end, but also the acceleration at the end. And with the acceleration, you choose the direction of the engine, and so the attitude of the ship.

[apollo.7 | question | -]
Now we have five conditions. A straight line has room for four. What kind of curve do you need for the push?

[apollo.8 | normal | NASA TN D-6846, p. 6]
One that can bend once. A parabola. That's why it's called quadratic guidance. The place then has the time to the power of four, and that's five numbers for five conditions. The law still fits in one line. It's derivation D four, and it's yours again.

[apollo.9 | normal | Everett & Iyer 2020, p. 3]
Here's our example with this law. At the end, the push should point straight up, a little stronger than gravity. Now the lander arrives upright. And it costs almost nothing. One hundred fifty three metres per second, instead of one hundred fifty.

[apollo.10 | normal | Kraft et al. 1970, pp. 2–3]
Apollo used the same law twice, with different targets. In the first phase, the ship brakes, and it only has to save fuel. When this phase has sixty seconds left, the computer switches to the targets of the second phase. That's the approach, and now the crew can see. The third phase is the last piece, straight down.

[apollo.11 | normal | NASA TN D-6846, pp. 24–25]
And that brings us back to our two people. The computer flew them down, but the ground ahead was rough. So at a height of about one hundred and twenty metres, the commander took over, and flew on by hand to a better spot. When they landed, there was fuel for less than a minute.

[apollo.12 | plain | -]
A guidance law brings you to the target. Whether it's a good target, that's a different question. If you also choose the last acceleration, you choose how the ship stands, and what the crew can see.

## time | How long should it take?

[time.1 | normal | -]
One number is still open. We've simply said sixty seconds. But nobody gave us that. Who decides how long the landing takes?

[time.2 | question | -]
Let's just try. The fuel is expensive, so maybe we should hurry. What happens if we take only thirty seconds?

[time.3 | normal | -]
Then the engine has to push with thirteen metres per second squared. That's eight times as strong as gravity on the Moon. Our engine can only do five. You've seen why. Half the time means a much stronger push.

[time.4 | question | -]
So we take our time. Two minutes, or three. Nice and slow, with a weak engine. Is that a good idea?

[time.5 | normal | -]
Take a heavy shopping bag, and hold it with your arm stretched out. You don't move at all. But after a minute, it hurts. A lander that hangs in the air is like that. It gets nowhere, but the engine has to carry it all the time.

[time.6 | normal | Vallado Eq. (6-42), p. 373]
We measure that with delta v. You take the strength of the push at each moment, and you add it up over the time. And if you just hang there, the strength is exactly g. So each second costs you one point six metres per second. For nothing.

[time.7 | normal | -]
Now let's calculate the whole landing for different times. Thirty seconds, that's one hundred sixty six metres per second. Our sixty seconds, that's one hundred fifty. And ninety seconds, one hundred ninety seven. So it's expensive on both sides, and there's a valley in between.

[time.8 | normal | -]
The bottom of the valley is at about forty three seconds. There, the landing costs one hundred thirty. But we're not done. For forty three seconds, the engine would have to push with almost six. And we only have five.

[time.9 | question | -]
So what do you take now?

[time.10 | normal | -]
You go to the right, until the engine can do it. That's at about forty seven seconds. It costs one hundred thirty three. Only three more than the best one. And seventeen less than our sixty seconds. We were a bit too lazy.

[time.11 | normal | -]
Two tips for your own search. First, the limit has to hold for the whole flight, not only at the start. And second, when you add up the push, take its strength first, and then add. If you add up the directions, a push to the left and a push to the right cancel each other. In the tank, they don't.

[time.12 | normal | Everett & Iyer 2020, p. 4]
Others do it differently. You can solve one equation for the time at the start, and from then on you only count down. Or you try many landings in the computer before the flight, and you load the best time on board.

[time.13 | key | -]
Too short, and the engine is too weak. Too long, and you pay for hanging in the air. So calculate the cost for many times, throw out the ones that the engine cannot do, and take the cheapest.

## recap | What stays

[recap.1 | normal | -]
What stays? First ask what happens if you do nothing. ZEM and ZEV tell you how much you'd miss, in the place and in the speed. And gravity is already inside.

[recap.2 | normal | -]
The push with the least effort is a straight line in time. If it isn't straight, you can take something from the middle and give it to the neighbours, and it gets better.

[recap.3 | key | -]
And the push for now is one line. ZEM over the time to go squared, ZEV over the time to go. Calculate it again and again, and errors on the way disappear.

[recap.4 | normal | -]
Apollo also chose the last acceleration, so that the ship stood upright and the crew could see. And the time, you search. Not too short, and not too long.

[recap.5 | normal | -]
In the notebook, you'll land your own ship, and you'll disturb it with an engine that isn't quite right. Watch the last seconds there. On paper, there are D three and D four.

[recap.6 | normal | -]
But did you notice something? We had to check the limit of the engine by hand, after the calculation. The law itself knows nothing about it. It doesn't know that an engine cannot push as weakly as you like. It doesn't know that there's a mountain. And it doesn't save fuel. Can we put all of that into the calculation, and still be sure to find the best way? That's the next lecture. See you there.
