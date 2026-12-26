# m04.L3 Atmospheric drag and orbit lifetime

## open | The falling station

[open.1 | normal | Vallado §10.10.2, p. 833]
In July nineteen seventy nine, a whole space station fell out of the sky. Its name was Skylab. People knew that it would come down. But nobody could tell them where.

[open.2 | normal | Vallado §9.6.2, p. 678]
Even for its last few orbits, the prediction didn't work. In the end, parts of it came down in a remote part of Australia. That was luck, and not a plan.

[open.3 | question | -]
How can that be? We can say where the planets will stand in a hundred years. Why can't we say where a space station comes down in a few hours?

[open.4 | normal | -]
In the last lecture, we met the belt of the Earth. It turns the orbit, but it never pulls it down. Today, we meet the force that does. It's the air. And compared with the belt, the air is a really bad partner for predictions.

[open.5 | normal | -]
Hold on, air? In space? Yes. At four hundred kilometres, there's still a tiny bit of it. The atmosphere doesn't end at a border. It only gets thinner and thinner.

[open.6 | normal | -]
From before, you need two things. First, the energy of an orbit. It only depends on the size a, and it's negative. Second, the idea from lecture one. You add small accelerations, and you let the computer make many small steps.

[open.7 | key | -]
By the end, you will be able to do three things. Compute the pull of the air. Say what it does to an orbit, and why a satellite gets faster when something brakes it. And estimate how long a satellite stays up, with an honest range.

## wind | 1 · Wind in space

[wind.1 | normal | Vallado §9.6.2, p. 675]
Think of riding a bicycle on a day without any wind. The air stands still. But you still feel it in your face, because you move through it. The faster you ride, the harder it pushes.

[wind.2 | normal | Vallado §8.6.2, p. 551]
For a satellite, it's the same. It flies into the particles of the air, and they hold it back. We call this drag.

[wind.3 | normal | -]
So how much air is that? Take a satellite with a front of one square metre, at four hundred kilometres. In a whole day, it hits only about two and a half grams of air. That's as much as two litres of the air around you.

[wind.4 | normal | -]
It sounds like nothing. But the satellite hits these two grams with more than seven and a half kilometres per second. And it does it every day, without a break.

[wind.5 | normal | Vallado §8.6.2, p. 551, Eq. (8-28)]
Here's the formula for the acceleration by drag. It looks a bit crowded, so let's take it apart. We go through it piece by piece.

[wind.6 | normal | Vallado §8.6.2, pp. 551–552, Eq. (8-28)]
Start with the minus sign, and with the vector v at the end. Together, they say in which direction the drag points. It always points against the motion. The little letters r e l mean that it's the velocity relative to the air. More about that later.

[wind.7 | normal | Vallado §8.6.2, p. 551, Eq. (8-28)]
Then there's the speed. It's in there twice. Once as the length of v, and once more in the vector itself. So drag grows with the square of the speed.

[wind.8 | question | -]
Why the square? You ride your bicycle twice as fast. What happens to the air in your face?

[wind.9 | normal | -]
Two things happen. You hit twice as many particles each second. And each particle hits you twice as fast. Two times two is four. So with twice the speed, the drag is four times as large.

[wind.10 | normal | Vallado §8.6.2, p. 552]
Next, there's rho. That's the density of the air, how many kilograms there are in one cubic metre. The book calls it perhaps the most difficult number to find. Remember that. It's the villain of this lecture.

[wind.11 | normal | Vallado §8.6.2, pp. 551–552]
And then there's B, the ballistic coefficient. It's the mass, divided by the area and by the drag coefficient. The area is the one that faces the flow. The drag coefficient describes the shape, and for satellites, people often take two point two.

[wind.12 | normal | Vallado §8.6.2, p. 552]
What does B tell you? Throw a stone, and then throw a sheet of paper. The stone has a lot of mass and a small area, so its B is large, and the air hardly slows it down. The sheet has a small B, and it stops almost at once.

[wind.13 | normal | Vallado §8.6.2, p. 552]
Now a trap. Many people turn the fraction around. They put the area on top and the mass below, and use the same name for it. Then a large number suddenly means a lot of drag. So whenever you get a ballistic coefficient from somebody, look at the units first.

[wind.14 | key | Vallado §8.6.2, pp. 551–552]
So drag points against the motion through the air. It grows with the density, and with the square of the speed. And with our B, a large number means little drag.

## turning | 2 · The air turns too

[turning.1 | question | -]
We still have those three little letters, r e l. Relative to the air. But isn't the air just standing still up there?

[turning.2 | normal | Vallado §8.6.2, p. 552]
No. The Earth turns, and it takes its air with it. If the air stood still, you would have a terrible storm outside your window all the time. So up there, too, the air moves to the east, roughly like the ground below it.

[turning.3 | normal | Vallado §8.6.2, p. 552]
You already know how to write that. In Module one, you met the velocity of a point on a turning body. It's omega cross r. So we take the velocity of the satellite, and subtract the velocity of the air. What's left is the wind that the satellite feels.

[turning.4 | normal | -]
How fast is this air? Over the equator, at three hundred kilometres, it's about half a kilometre per second. The satellite flies with almost eight. So it's about six percent.

[turning.5 | question | -]
Now a satellite flies to the east, like the space station. Does the turning air make its drag larger or smaller?

[turning.6 | normal | Vallado §9.6.2, p. 675]
Smaller. The satellite flies in the same direction as the air, so it has the wind in its back. Over the equator, the speed against the air is six percent lower. And because of the square, the drag is about twelve percent lower.

[turning.7 | normal | -]
If you fly to the west, it's the other way around. You have the wind in your face, and the drag is about thirteen percent higher. And over the poles, the air comes from the side. There, it hardly matters.

[turning.8 | normal | Vallado §8.6.2, p. 552]
In reality, it's a bit more complicated. The air higher up doesn't quite keep up with the Earth, and there are real winds on top. We leave that out here. But it's good to know what you leave out.

[turning.9 | normal | -]
In your code, this is a typical place for a mistake. If you forget the turning air, nothing crashes. The orbit still looks fine. But for many orbits, your drag is wrong by several percent.

[turning.10 | key | Vallado §8.6.2, p. 552; §9.6.2, p. 675]
So always take the velocity relative to the turning air. If you fly with the Earth, there's less drag. If you fly against it, there's more.

## thin | 3 · How thin is the air?

[thin.1 | normal | -]
Now to the villain, the density. Think of a high mountain. On the top, it's harder to breathe, because the air is thinner. If you climb on and on, it never stops. But how fast does it fall?

[thin.2 | normal | -]
Why is there less air up there? The air at the ground carries all the air above it. So it's pressed together. Higher up, there's less air on top, so there's less pressure, and the air is thinner.

[thin.3 | normal | Vallado §8.6.2, p. 565, Eq. (8-33)]
That gives a very simple rule. With each step up, the density doesn't fall by the same amount. It falls by the same factor. That's an exponential function.

[thin.4 | plain | -]
Imagine a staircase. On each step, you keep a bit more than one third of the air from the step before. One third of one third, of one third. After ten steps, almost nothing is left. But it's never quite zero.

[thin.5 | normal | Vallado §8.6.2, pp. 565–566, Eq. (8-33)]
Here's the formula for it. Rho zero is the density at a height where you know it. Then comes the exponential function, with the height above this point, divided by H. This H is the height of one step on our staircase. It's called the scale height.

[thin.6 | normal | Vallado §8.6.2, p. 565, Eq. (8-33)]
If you climb by one scale height, the density falls by the factor e. That's about two point seven. That's all you have to remember about it.

[thin.7 | question | -]
Is the staircase the same everywhere? Do you think that a step is as high at one hundred kilometres as at one thousand?

[thin.8 | normal | Vallado §8.6.2, p. 567, Table 8-4]
Not at all. At one hundred kilometres, a step is only about six kilometres high. At one thousand kilometres, it's two hundred and sixty eight. So near the bottom, the density falls like a rock. Higher up, it falls slowly.

[thin.9 | normal | Vallado §8.6.2, pp. 566–567, Table 8-4]
That's why we can't take one single formula for all heights. We cut the atmosphere into bands. Each band has its own starting height, its own density, and its own scale height. The table in your lesson comes from the book, and it has nineteen of them.

[thin.10 | normal | Vallado §8.6.2, p. 567, Table 8-4]
Here you see the whole table as a curve. To the right, there's the height. Upwards, there's the density, but watch the scale. Each line means one hundred times more. On such a scale, an exponential function is a straight line. And you see that the slope changes from band to band.

[thin.11 | normal | -]
Let's put in some numbers. At the ground, a cubic metre of air has a bit more than one kilogram. At four hundred kilometres, it's more than three hundred billion times thinner.

[thin.12 | normal | -]
And between one thousand kilometres and one hundred and fifty, the density grows by a factor of almost seven hundred thousand. So a satellite that sinks doesn't just meet a bit more air. It flies into a wall.

[thin.13 | normal | Vallado §8.6.2, pp. 565–567, Table 8-4]
How good is this model? The book says it's a very simple approach, with moderate results. It's good enough to learn with, and for a first design. But the real air has a life of its own.

[thin.14 | key | Vallado §8.6.2, p. 565, Eq. (8-33)]
So the density falls by the same factor with each scale height. Near the ground, the steps are small, and higher up, they are large. That's why drag matters most for low orbits.

## weather | 4 · The air breathes

[weather.1 | question | -]
Our table gives one density for each height. Always the same, day and night, this year and next year. Do you believe that?

[weather.2 | normal | Vallado §8.6.2, p. 553]
You shouldn't. The Sun heats the air up there. And what does warm air do? It expands. The whole upper atmosphere swells up. So at a fixed height, there's suddenly more air than before.

[weather.3 | normal | Vallado §8.6.2, p. 554]
It starts with day and night. On the day side, the air forms a bulge. It isn't highest at noon, but a bit later, between two and half past two in the afternoon. That's just like the hottest time of a summer day. And at about four in the morning, there's the least air.

[weather.4 | normal | -]
So on each turn, a satellite flies once through the bulge, and once through the thin air on the other side. Its drag goes up and down all the time.

[weather.5 | normal | Vallado §8.6.2, p. 553 and p. 555]
Then there's the big rhythm. The Sun has a cycle of about eleven years. When there are many spots on the Sun, it sends out much more of the light that heats the upper air. In these years, satellites sink much faster.

[weather.6 | normal | Vallado §8.6.2, pp. 553–556]
And sometimes, the Sun throws out clouds of charged particles. They shake the magnetic field of the Earth, and they heat the air, too. We call that a magnetic storm. It's very hard to say when the next one comes.

[weather.7 | normal | Vallado §8.6.2, pp. 565–566, Fig. 8-16]
Of course, there are better models than our table. They take the height, the place and the time, and then numbers for the Sun and for the magnetic field. But then they need a forecast for the Sun. And that's as difficult as a weather forecast, only for years.

[weather.8 | normal | Vallado §8.6.2, p. 553]
So now you see why the air is such a bad partner. The belt of the Earth is the same tomorrow as today. The air depends on the mood of the Sun.

[weather.9 | key | Vallado §8.6.2, pp. 553–555]
So the density changes with the height, with the time of the day and with the Sun. When the Sun is active, the air swells up, and the drag grows.

## energy | 5 · Where the energy goes

[energy.1 | normal | -]
We know the force now. So what does it do to the orbit? We could simply start the computer. But first, let's ask the energy. That often tells you the end of the story before you've computed anything.

[energy.2 | normal | Vallado §9.6.2, p. 676, Eq. (9-51)]
When a force pushes you forward, you win energy. When it pushes against your motion, you lose energy. How much you lose per second is the dot product of the velocity and the force. Here, we take the acceleration, so it's the energy per kilogram.

[energy.3 | normal | Vallado §9.6.2, p. 676, Eq. (9-51)]
The drag points against the motion. So this product is always negative. At each moment, in each place, the energy only goes down. With the belt, it went up and down, and it came back. This energy never comes back. It becomes heat.

[energy.4 | normal | -]
By the way, that's a great test for your code. You compute the energy of the orbit before and after. And you add up the dot product along the way. If the two don't match, there's a mistake in your force.

[energy.5 | normal | Vallado §9.6.2, p. 676]
And what does less energy mean for the orbit? You know this formula since Module three. The energy is minus mu over two a. If the energy falls, it gets more negative. So the orbit has to become smaller.

[energy.6 | normal | Vallado §9.6.2, p. 675]
So the orbit shrinks. Not in one big drop, but in a long spiral, a tiny bit lower with each turn. And because each turn is lower, there's more air. So the next step down is a bit larger.

[energy.7 | normal | -]
How fast does it sink? You have all the pieces now. The energy per second, the size, the speed on a circle. Put them together yourself. That's derivation D six in your lesson.

[energy.8 | key | Vallado §9.6.2, p. 676]
So drag only takes energy away, and it never gives any back. That's why the orbit shrinks. And the lower it gets, the faster it shrinks.

## paradox | 6 · Braked, and yet faster

[paradox.1 | question | -]
Now comes my favourite question in this lecture. The air brakes the satellite. It pushes against it, all the time. After one year, is the satellite slower or faster than before?

[paradox.2 | normal | -]
Everything in you says slower. Your bicycle gets slower. A car gets slower. But look at the formula for a circle. The speed is the square root of mu over a. And the orbit gets smaller. So the speed gets larger.

[paradox.3 | normal | -]
Let's look at it in the computer. I've made the drag much too strong, so that something happens in a few turns. The satellite starts at four hundred kilometres. It spirals down to two hundred and fifty. Watch the speed. It starts at seven point six seven, and it ends at seven point seven five kilometres per second.

[paradox.4 | normal | Vallado §9.6.2, pp. 676–677, Table 9-3]
So the brake makes it faster. This is so strange that it has a name. It's called the drag paradox. A paradox is something that sounds wrong, but is true.

[paradox.5 | normal | Vallado §9.6.2, p. 676, Eq. (9-52)]
Where does the speed come from? From the height. While the satellite sinks, it falls a little towards the Earth. And falling makes you faster. The question is only who wins, the brake or the fall.

[paradox.6 | plain | -]
Think of it with money. The air asks you for one euro. You don't have it in cash, so you sell some of your height. For that, you get two euros. One euro goes to the air. And the other one, you keep. It becomes speed.

[paradox.7 | normal | Vallado §9.6.2, p. 676, Eq. (9-52)]
And that's really the exact ratio, for a circle. When drag takes one part of energy, the energy of height falls by two parts. One part is lost to the air. And the energy of motion grows by one part.

[paradox.8 | question | -]
Wait a moment. If I'm on a bicycle and I stop, I don't get faster. What's the difference?

[paradox.9 | normal | Vallado §9.6.2, p. 677]
The bicycle stands on a road. It can't fall. The satellite is falling all the time. When the air makes it a tiny bit slower, its speed isn't enough any more for this height. So it falls inwards, and it wins speed, until it fits again. Only then, it's lower. And lower orbits are faster.

[paradox.10 | normal | -]
How much is it? If you lose one kilometre of height at four hundred kilometres, you win about half a metre per second. That's not much. But the satellite also has a shorter way around. So it comes earlier with each turn, and that adds up.

[paradox.11 | normal | -]
People really use this. If you see that a satellite comes a little too early each day, you know that it's sinking. You can measure the air up there, only by looking at your watch.

[paradox.12 | key | Vallado §9.6.2, pp. 676–677, Table 9-3]
So drag brakes the satellite, and the satellite gets faster. It sells height, pays the air with one half, and keeps the other half as speed.

## round | 7 · The long ellipse gets round

[round.1 | normal | -]
Up to now, we've only looked at circles. But what happens to a long ellipse? One that dives deep at one end, and goes far out at the other end?

[round.2 | question | -]
Where does the air pull on it? Everywhere, or only in one place?

[round.3 | normal | Vallado §9.6.2, p. 676]
Almost only at the lowest point. There, the air is densest, and the satellite is fastest. At the highest point, there's hardly any air at all. So on each turn, it gets one short push of the brake, at perigee.

[round.4 | question | -]
And now remember Module three. You brake at perigee. Which side of the orbit comes down?

[round.5 | normal | Vallado §9.6.2, pp. 676–677, Fig. 9-10]
The other side. Perigee stays almost where it is, because the satellite always comes back to the point where the push was. But on the opposite side, it doesn't get as high any more. So the highest point comes down, turn after turn.

[round.6 | normal | -]
Here's an example. An orbit with its lowest point at two hundred and twenty kilometres, and its highest at two thousand. After four months, the highest point has come down by about one hundred and eighty kilometres. And the lowest one? By less than two.

[round.7 | normal | Vallado §9.6.2, p. 676]
So a long ellipse slowly becomes a circle. And when it's a circle, there's air all around. Then the whole orbit goes down, and it's soon over.

[round.8 | key | Vallado §9.6.2, pp. 676–677]
So drag works at the lowest point, but it pulls down the highest point. First the orbit gets round. Then it falls.

## life | 8 · How long does it stay up?

[life.1 | normal | -]
Now the question that every customer asks. How long will my satellite stay up there? We could compute every single turn, with small steps, for years. That's thousands of turns.

[life.2 | normal | -]
There's a smarter way. In one turn, the orbit loses only very little height. So at each moment, it's still almost a circle. We forget the single turns. We only look at the height, and at how fast it sinks.

[life.3 | normal | -]
Then it's like a car trip. You know your speed at each kilometre of the road. So for each short piece, you divide the length by the speed, and you get a time. Then you add up all the times.

[life.4 | normal | -]
Written down, that's this integral. You add up small steps of a, each one divided by the rate at which a falls. You start at your height, and you stop where the satellite burns up.

[life.5 | normal | -]
Let's do it. We start at four hundred kilometres, with a B of one hundred. That's something like two hundred and twenty kilograms for each square metre. The result is three hundred and nine days. That's about ten months.

[life.6 | normal | -]
But look at the form of this curve. That's the important part. For months, almost nothing happens. After half of its life, the satellite has only lost thirty five kilometres. And then it falls faster and faster, like a stone.

[life.7 | question | -]
How long do you think the last one hundred and fifty kilometres take? From two hundred and fifty down to one hundred?

[life.8 | normal | -]
Eleven days. Out of three hundred and nine. The satellite spends most of its life close to its first height. And then comes a very short end.

[life.9 | normal | -]
That's why it doesn't matter much where you stop the integral. If you stop at one hundred and fifty kilometres instead of one hundred, your result changes by a few hours. The top is what counts.

[life.10 | plain | -]
And that gives you an estimate for your pocket. Take one scale height at the start. Then divide it by the speed of sinking at the start. In our example, that's three hundred and fifty days. Not exact, but close.

[life.11 | normal | -]
Why does it work? One scale height lower, the air is almost three times as dense, so everything goes almost three times as fast. What comes after that is short. You'll show it exactly in derivation D seven.

[life.12 | normal | -]
And what does the height do? This is the lifetime against the first height, for the same satellite. At three hundred kilometres, it's about forty days. At five hundred, it's five years. At six hundred, twenty six years. And at seven hundred, more than a hundred years.

[life.13 | normal | -]
So one hundred kilometres more or less decides between years and decades. That's the exponential function again. A small step in height is a huge step in time.

[life.14 | key | -]
So you get the lifetime when you add up the time for each piece of height. Most of it is spent near the start. A good estimate is one scale height, divided by the first speed of sinking.

## range | 9 · An honest answer

[range.1 | question | -]
So the customer gets a number. Three hundred and nine days. Would you sign that?

[range.2 | normal | Vallado §10.10.2, p. 833]
Better not. The book says that the lifetime depends heavily on the model of the air, and on the forecast for the Sun. We've used a fixed table. The Sun hasn't read our table.

[range.3 | normal | -]
Let's say that the real density is twice as high as in our table. Then the satellite sinks twice as fast, and it lives half as long. If the density is only half, it lives twice as long.

[range.4 | normal | -]
So the honest answer for our satellite is between five months and one point seven years. That's a wide range. But it's true, and the single number is not.

[range.5 | normal | Vallado §9.6.2, pp. 678–679]
And it's not only the air. The drag coefficient isn't known exactly. And the area depends on how the satellite stands in the wind. When it starts to tumble, the area changes all the time.

[range.6 | normal | Vallado §9.6.2, p. 679]
In practice, people turn the problem around. They watch how fast the satellite really sinks. Then they fit the drag, so that it matches. That's better than any table, at least for the next few days.

[range.7 | normal | Vallado §8.6.2, p. 552; §9.6.2, p. 678]
Now back to Skylab. It was big, it was tumbling, and nobody knew the density exactly. In the last hours, a small error in the time is a huge error in the place. Because in one minute, you fly more than four hundred kilometres.

[range.8 | normal | Shukla & Sawant 2024, abstract, p. 1]
Today, lifetime is also a question of rules. Dead satellites are dangerous for all the others. So the space agencies recommend that a satellite is gone twenty five years after its mission. And in the United States, there's a newer rule for low orbits. It says five years.

[range.9 | question | -]
Look at the curve again. With our satellite, how high can you fly, if the air alone has to clean up in five years?

[range.10 | normal | -]
Only up to about five hundred kilometres. If you fly higher, you have to do something. You keep some fuel to come down. Or you make the satellite easier to brake.

[range.11 | normal | Shukla & Sawant 2024, abstract, p. 1]
How does that work? You unfold a big sail at the end of the mission. The mass of the satellite stays the same, but the area grows. So B gets smaller, and the air has more to push against. It's called a drag sail. The enemy becomes a helper.

[range.12 | key | Vallado §10.10.2, p. 833]
So a lifetime is never one number. It depends on the Sun, on the air and on how the satellite stands in the wind. Always give a range, and say where it comes from.

## recap | The whole story in two minutes

[recap.1 | normal | Vallado §8.6.2, pp. 551–552]
Let's go once around. Even high above the Earth, there's a bit of air. It pushes against the motion, with the square of the speed. And it's the speed relative to the air, which turns with the Earth.

[recap.2 | normal | Vallado §8.6.2, pp. 553–565]
The density falls by the same factor with each scale height. But it also breathes with the day, and with the Sun. That's the part that nobody can predict well.

[recap.3 | normal | Vallado §9.6.2, pp. 676–677]
Drag takes energy, so the orbit shrinks. And the satellite gets faster, because it sells more height than it has to pay. A long ellipse first gets round, and then it falls.

[recap.4 | normal | Vallado §10.10.2, p. 833]
Most of the lifetime is spent near the first height. And an honest lifetime is a range. That's why nobody could say where Skylab would come down.

[recap.5 | normal | -]
Now it's your turn. In derivation D six, you find the speed of sinking. In D seven, you find the lifetime. Then you build the air into your program. Before you compare it with your formula, write down which one you think is faster.

[recap.6 | normal | -]
And one question is still open. All this helps you with your own satellite. But what about the thousands of others up there? Somebody publishes their orbits every day, in two short lines of text. In the next lecture, you learn to read them. See you there.
