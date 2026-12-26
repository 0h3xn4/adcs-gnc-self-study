# m08.L1 Impulsive manoeuvres

## open | The wrong orbit

[open.1 | normal | -]
Imagine that you've bought a ride for your satellite. The rocket has done its job, and it has dropped you off. But it has dropped you too low. Your satellite should work three times farther out from the centre of the Earth.

[open.2 | normal | -]
There's no taxi up there. All you have is a small engine and a tank. And there's no petrol station either. When the tank is empty, the satellite stays where it is.

[open.3 | question | -]
So here's a simple question. You want to go up. In which direction do you fire the engine? Think of the Earth below you, and of the black sky above you.

[open.4 | normal | -]
Most people say, fire down, and push yourself up. That's what a rocket does at the launch. In orbit, it's a bad idea. You don't push up. You push forward.

[open.5 | normal | -]
And it gets stranger. We'll speed up two times. And at the end, we'll be slower than before. If that sounds impossible, good. In half an hour, it will sound normal.

[open.6 | key | -]
After this lecture, you can say what a push costs in fuel, and why the last kilometres per second are the most expensive ones. You can fly from one circle to another one with two pushes, and you know when three are better. You can turn an orbit, and you know where that's cheap. And you can plan a budget that holds.

## kick | A kick in no time

[kick.1 | normal | Vallado §6.1, p. 318]
In March nineteen sixty five, two astronauts did something that nobody had done before in a spacecraft with people on board. In Gemini three, they fired their thrusters, and changed their orbit. Before that, a crew had to take the orbit that the rocket gave them.

[kick.2 | normal | Vallado §6.1, p. 318]
We call that a manoeuvre. An engine burns for some time, and it pushes. In reality, that can take several minutes. The thrust isn't constant, the satellite moves on, and it gets lighter. If you want it exactly, you need a computer that goes through it step by step.

[kick.3 | normal | -]
But let's look at the sizes. Our satellite has a mass of one thousand kilograms, and an engine with four hundred newtons. To get one hundred metres per second faster, it burns for about four minutes. One round about the Earth takes ninety seven minutes.

[kick.4 | normal | Vallado §7.7, p. 499]
Four minutes out of ninety seven. That's a small part of the round. So we pretend that it takes no time at all. The engine gives one hard kick, and it's over. As long as the burn is a small part of the round, that's a reasonable picture.

[kick.5 | question | -]
Now, what can a kick change, if it takes no time? The satellite has a place, and it has a velocity. Which one of the two is different right after the kick?

[kick.6 | normal | Vallado §6.3, p. 321]
Only the velocity. To get to another place, you need time, and there wasn't any. So the satellite sits at the same point, but the arrow of its velocity is a new one. The change of this arrow is called delta v. It's the most important number of this module.

[kick.7 | normal | -]
And a new velocity at the same place, that's a new orbit. You know that from Module three. Place and velocity together decide the whole path.

[kick.8 | normal | -]
There's a small thing hidden here, and it will explain a lot. The new orbit goes through the point where you kicked. And an orbit is a closed path. So after one round, you come back to exactly this point.

[kick.9 | question | -]
You're on a small circle, and you want to go to a large circle around it. The two circles don't touch. Can you do that with a single kick?

[kick.10 | normal | -]
You cannot. After one kick, you come back to the small circle in every round. You need at least one more kick, somewhere out there, on the large circle. So two is the smallest number.

[kick.11 | key | -]
So a short burn is a kick. The place stays, the velocity jumps by delta v, and the new orbit always goes through the point of the kick.

## fuel | What a kick costs

[fuel.1 | normal | -]
What does a kick cost? Sit down on a sledge, on smooth ice, with a heap of stones. You want to move, but there's nothing you can push against. So you throw a stone backwards. And you slide forwards, a little.

[fuel.2 | normal | -]
An engine does the same with hot gas. It throws mass out at the back, and it gets a push at the front. Two things help you. You can throw more, or you can throw faster.

[fuel.3 | normal | Vallado Example 6-13, p. 388]
How fast an engine throws is its quality. It's called the exhaust velocity. Engineers often give another number for it, the specific impulse, in seconds. Multiply it by nine point eight, and you have the velocity. Three hundred seconds mean almost three kilometres per second.

[fuel.4 | normal | -]
Now throw one stone after the other, always with the same speed. The first stone gives you a tiny push, because the sledge is still heavy, with all the other stones on it. The last stone is as heavy as the first one, but now the sledge is nearly empty. So it gives you a much bigger push.

[fuel.5 | normal | Vallado §6.7.1, p. 373]
If you add up all these pushes, you get the rocket equation. Delta v is the exhaust velocity, times a logarithm. And in the logarithm, there's a ratio. The mass at the start, divided by the mass at the end.

[fuel.6 | question | -]
A logarithm grows slowly. That's bad news for us here. To see it, turn the question around. We want one kilometre per second, and then one more, and one more. How much heavier does the satellite have to be at the start?

[fuel.7 | normal | -]
With our engine, every kilometre per second multiplies the start mass by one point four. It doesn't add something. It multiplies. Like interest on a debt.

[fuel.8 | normal | -]
Let's say that one thousand kilograms have to arrive. For one kilometre per second, you need four hundred kilograms of fuel. For two, it's not eight hundred, as you might think. It's nine hundred and seventy. And for four, it's two thousand nine hundred.

[fuel.9 | normal | -]
Why is that? Because the fuel for the last kick has to be carried through all the kicks before. You need fuel to carry the fuel. And you need fuel to carry that fuel.

[fuel.10 | plain | -]
So fuel grows much faster than delta v. That's why people fight for every metre per second. And it's why we now look for the cheapest way.

## speed | How fast is an orbit?

[speed.1 | normal | -]
To find delta v, we need speeds. How fast is a satellite on a given orbit, at a given place? In Module three, we had two formulas for the same energy. If you put them together, you get one beautiful line.

[speed.2 | normal | Vallado §1.3.3, p. 27, Eq. (1-22)]
It has an old name, vis viva. The speed squared is mu, times a bracket. In the bracket, there's two over r, minus one over a. Mu is the pull of the Earth. And r is your distance right now. The size is a. It's half the length of the whole orbit.

[speed.3 | normal | -]
Read it like a sentence. How fast you are depends on two things only. On the place where you are, and on the size of the orbit. The shape isn't in it. The direction isn't in it.

[speed.4 | normal | Vallado §6.3, p. 320]
On a circle, it gets even simpler. There, the distance is always the same, and that means the size a is equal to r. So the speed on a circle is the square root of mu over r.

[speed.5 | normal | -]
Let's put in our numbers. The small circle has a radius of seven thousand kilometres. The speed is seven point five five kilometres per second. The large circle has twenty one thousand kilometres. There, it's four point three six.

[speed.6 | normal | -]
So far out, everything is slower. Think of water in a bath that runs into the drain. Close to the middle, it races around. At the edge, it takes its time.

[speed.7 | question | -]
Now the second rule. Two satellites meet at the same point. One of them is on a small orbit, the other one is on a large orbit. Which one is faster at this point? Look at the formula. The r is the same for both.

[speed.8 | normal | -]
The one on the large orbit. With a larger size a, we subtract less, and the speed is higher. It must be faster, because it has to get farther out before it turns around.

[speed.9 | plain | -]
Remember these two sentences. Far out, everything is slower. And at the same place, the larger orbit is the faster one. With them, you can predict every manoeuvre in this lecture.

## two | Two kicks

[two.1 | normal | -]
Let's go. We're on the small circle, and we kick forward, along the velocity. At the same place, we're faster now. So we're on a larger orbit.

[two.2 | normal | -]
But what does it look like? Here, at the point of the kick, nothing has moved. The change shows up on the other side of the Earth. There, the orbit gets higher.

[two.3 | normal | -]
And it doesn't take much. A kick of one hundred metres per second is a bit more than one per cent of our speed. But the other side rises by three hundred and eighty kilometres.

[two.4 | normal | Vallado §6.3.1, p. 322]
Now kick so hard that the other side just touches the large circle. That's half an ellipse, from the small circle to the large one. Walter Hohmann described this way in nineteen twenty five, long before the first satellite. Today, it's called the Hohmann transfer.

[two.5 | normal | Vallado §6.3.1, p. 323, Eq. (6-3)]
How large is this ellipse? It reaches from the small circle on one side, to the large circle on the other side. So its full length is r one plus r two. The size a is half of that. In our case, fourteen thousand kilometres.

[two.6 | normal | -]
Now we ask vis viva. At the lowest point, the speed on the ellipse is nine point two four kilometres per second. We had seven point five five. So the first kick is one point seven.

[two.7 | question | -]
We coast for half a round. The engine is off, and we climb, and we get slower and slower. When we arrive at the large circle, we have only three point zero eight left. What happens now, if we do nothing?

[two.8 | normal | -]
We fall back. We've touched the large circle, but we aren't on it. To stay there, we need four point three six. So we're too slow, and we have to kick again. Forward again. One point two eight.

[two.9 | normal | -]
And there's the riddle from the beginning. We've kicked forward two times. But we started with seven point five five, and now we have four point three six. We sped up twice, and we're slower.

[two.10 | normal | -]
Where did the speed go? It went into height. It's like a ball that you throw up. You give it speed, and gravity takes it away again on the way up. The kicks have paid for the climb, not for the speed.

[two.11 | normal | Vallado §6.3.1, p. 323, Eq. (6-3)]
How long does it take? Half a round on the ellipse. In our case, two point three hours. That's not a choice. It follows from the size of the ellipse.

[two.12 | normal | Vallado §6.3.1, p. 323, Fig. 6-4]
Both kicks together cost two point nine seven kilometres per second. And with two kicks, no way is cheaper. Between two circles in the same plane, Hohmann is the minimum.

[two.13 | key | -]
So the recipe is this. A kick forward, half an ellipse, and another kick forward. Each kick is the speed that you need, minus the speed that you have.

## three | When three are better

[three.1 | question | -]
Walter Hohmann's way is the cheapest one with two kicks. But nobody has said that you must take two. What about three? Can a detour be cheaper than the direct way?

[three.2 | normal | Vallado §6.3.1, pp. 323 to 324, Fig. 6-5]
It looks silly at first. You kick so hard that you fly far beyond your target. Out there, you kick for the second time, and lift the lowest point up to the target circle. Then you fall back in. And when you arrive, you're too fast. So the third kick goes backwards. That's the bi elliptic transfer.

[three.3 | normal | -]
Why should that be good? Because of our first sentence. Far out, everything is slow. When you're nearly standing still, a small kick changes a lot.

[three.4 | normal | -]
Take a target that's twenty times farther out than the start. The detour goes out to sixty times. There, the satellite crawls with less than two hundred metres per second. Half a kilometre per second is enough to lift the whole orbit.

[three.5 | normal | -]
Now we add up. Hohmann needs four point zero four kilometres per second. The detour needs three point nine three. So it's really cheaper, by one hundred metres per second.

[three.6 | question | -]
What's the price? Think about the clock. We fly much farther, and we fly slowly.

[three.7 | normal | -]
Hohmann takes a bit more than one day. The detour takes two weeks. So you save a little fuel, and you pay with time. For many missions, that's a bad deal.

[three.8 | normal | Vallado §6.3.2, p. 330]
When does it pay at all? It depends on one number, the large radius divided by the small one. Below eleven point nine four, Hohmann always wins. Above fifteen point five eight, three kicks can be better, if you go out far enough. In between, you have to calculate.

[three.9 | plain | -]
Most trips around the Earth are below this limit. Even from a low orbit to the television satellites, the ratio is only six or seven. So for them, two kicks are the best answer.

## turn | Turning the plane

[turn.1 | normal | -]
So far, everything was flat. But our satellite has a second problem. Its orbit is tilted. You remember the inclination, that's the angle between the orbit and the equator. How do we turn the whole plane?

[turn.2 | normal | -]
The velocity is an arrow, and it lies in the plane of the orbit. If you want to turn the plane, you have to turn this arrow. Its length can stay the same. Only its direction changes.

[turn.3 | normal | Vallado §6.4.2, p. 343]
Draw it. The old arrow and the new arrow start at the same point, with the angle of the turn between them. Delta v is the third side, from tip to tip. That's a triangle with two equal sides. So it's two times v, times the sine of half the angle.

[turn.4 | question | -]
Now guess. We're in a low orbit, with seven point seven kilometres per second. We only want to turn by one degree. What does that cost?

[turn.5 | normal | -]
One hundred and thirty four metres per second. For one single degree. And the speed hasn't changed at all. We're as fast as before, and as high as before.

[turn.6 | normal | Vallado §6.4.2, p. 343]
It gets really bad with sixty degrees. Then the triangle has three equal sides. So delta v is as large as the whole speed of the orbit. You'd have to pay once more for all the speed that the rocket has given you.

[turn.7 | normal | Vallado §6.4.2, p. 343]
But look at the formula again. The speed is in it. If you're slower, the same turn is cheaper. On our small circle, ten degrees cost one point three two kilometres per second. On the large circle, it's only zero point seven six.

[turn.8 | normal | -]
It's like a car. To turn around at full speed, you need enormous forces. So you brake first, and turn when you're slow. In orbit, you don't have to brake. You just go far out, and there you're slow for free.

[turn.9 | question | -]
There's one more condition. The place has to be right too. Remember, the new orbit goes through the point of the kick. If you want to change the inclination, and nothing else, where are the points that lie in both planes?

[turn.10 | normal | Vallado §6.4.2, p. 342, Fig. 6-10]
Two planes through the centre of the Earth cut each other along a line. If only the inclination changes, this line lies in the equator. So there are only two points, where the orbit crosses the equator. The nodes. Only there can you do it.

[turn.11 | key | -]
So turning is expensive. Do it where you're slow, and do it at a node.

## both | Two jobs, one kick

[both.1 | normal | -]
Now let's put it together. Our satellite climbs to the large circle, and it also has to turn by ten degrees. The best place for the turn is at the top, where it's slow. But it needs a kick there anyway, to stay up.

[both.2 | question | -]
You could do it one after the other. First one kick for the speed, one point two eight. And then one kick for the turn, zero point seven six. That's two point zero four together. Can you do better?

[both.3 | normal | -]
Think of a football field. You're at one corner, and you want to go to the opposite corner. You can walk along one side, and then along the other. Or you go straight across the grass.

[both.4 | normal | Vallado §6.3, p. 321, Eq. (6-2)]
A kick is an arrow, too. We have the arrow that we arrive with. We have the arrow that we want. Delta v is the straight line from one tip to the other. And the law of cosines gives you its length, from the two sides and the angle between them.

[both.5 | normal | Vallado §6.5, p. 350]
One kick, straight across, needs one point four three kilometres per second. Instead of two point zero four. The same orbit at the end, for nearly one third less.

[both.6 | normal | Vallado §6.5.1, p. 354, Table 6-3]
You can polish it a little more. If you put a small part of the turn into the first kick, a few degrees only, the sum gets even smaller. For typical trips, it's five to ten per cent of the turn. But it saves only a little. The large part belongs to the top.

[both.7 | plain | -]
So never pay for two kicks at the same place. Put them into one, and go straight across.

## arrow | Where to point the engine

[arrow.1 | normal | Vallado §6.3, p. 320]
Up to now, we've talked about sizes. One point seven, one point two eight. That's enough to buy the engine. But the flight software cannot do anything with a size. It has to know the direction as well.

[arrow.2 | normal | -]
In the simple case, that's easy. Hohmann's kicks go exactly along the velocity. So you take the velocity arrow, make it one long, and multiply it by the size of the kick.

[arrow.3 | question | -]
But now, something goes wrong on the way. We're in the middle of the climb, and we want to stop right here, on a circle. What's the size of the kick? The speed that we need, minus the speed that we have?

[arrow.4 | normal | -]
That's the trap. At this point, we have seven point seven seven kilometres per second, and the circle here needs six point six seven. The difference is only one point one. But we aren't flying along the circle. We're flying up, by twenty two degrees.

[arrow.5 | normal | Vallado §6.3, p. 321, Eq. (6-2)]
So we do it with arrows, in three steps. What do I want? What do I have? And then, I take what I want, minus what I have. The kick is the difference between the two arrows, not between the two lengths.

[arrow.6 | normal | -]
What do I want? A circle through this point. Its speed follows from the distance. Its direction lies in the plane of the orbit, it's at a right angle to the line to the Earth, and it goes the same way around. How you build this direction from the two arrows that you have, that's a task for you.

[arrow.7 | normal | -]
Then we subtract. The kick is two point nine five kilometres per second. That's more than two times what we thought. And it points down and back, because it also has to stop the climb.

[arrow.8 | plain | -]
So subtract arrows, not numbers. The numbers are only right when the two arrows point in the same direction.

## budget | A budget that holds

[budget.1 | normal | Vallado §11.2, p. 851]
At the end, somebody has to decide how large the tank is. And that's long before the launch. So the engineers write a list. Every manoeuvre is on it, for the whole life of the satellite. That's the delta v budget.

[budget.2 | normal | -]
For our trip, it has two lines. One point seven for the first kick, and one point two eight for the second. Now we want to know the fuel. And here's a mistake that looks completely harmless.

[budget.3 | question | -]
You take the first kick, and calculate the fuel for it, with the full mass at the start. Then you take the second kick, and calculate the fuel for it, again with the full mass at the start. And you add up the two. What's wrong with that?

[budget.4 | normal | -]
At the second kick, the satellite is no longer full. The fuel of the first kick is gone, and it's much lighter. So the second kick costs less than you think.

[budget.5 | normal | -]
Remember, every kick multiplies. The first one by one point seven eight. The second one by one point five four. Together, that's two point seven five. And you get the same number from the sum of the two kicks. So add up all the delta v first, and change it into fuel once, at the end.

[budget.6 | normal | -]
With two point seven five tonnes at the start, one tonne arrives. The rest is fuel. And this is a perfect flight, with perfect kicks.

[budget.7 | normal | -]
But real engines are never perfect. A kick is a bit too strong, or it points a little to the side, and you have to correct it later. So every line gets a margin. How large it must be, we'll find out in the last lecture of this module, with a thousand flights in the computer.

[budget.8 | key | -]
So add up delta v, not kilograms. Put a margin on every line. And change the sum into fuel only once.

## recap | What stays

[recap.1 | normal | -]
Let's look back. A short burn is a kick. The place stays, and the velocity arrow jumps. The rocket equation tells you what it costs, and every kilometre per second multiplies the mass.

[recap.2 | normal | -]
Two sentences predict everything. Far out, you're slow. And at the same place, the larger orbit is the faster one. So you go up with two kicks forward, and you arrive slower than you started.

[recap.3 | normal | -]
For very far targets, three kicks can be cheaper, but they take a long time. Turning the plane is expensive, so do it far out, at a node, and together with another kick.

[recap.4 | normal | -]
And when you calculate a kick, subtract arrows. What I want, minus what I have.

[recap.5 | plain | -]
Now it's your turn. In the notebook, you'll write the transfer with two and with three kicks, and you'll build the kicks as arrows. A simulation then flies them, and it checks if you really arrive. On paper, you'll find the first kick of Hohmann as a formula.

[recap.6 | plain | -]
But today, we could choose the time ourselves. In real life, somebody tells you, be at this point, in exactly forty minutes. Two points, and one fixed time. Which orbit is that? It's a famous question, and it's more than two hundred years old. That's the next lecture. See you there.
