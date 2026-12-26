# m04.L2 Secular J2 effects and Sun-synchronous orbits

## open | Always at half past ten

[open.1 | normal | -]
Somebody shows you a pile of satellite pictures of your home town. One from January, one from March, one from July. And then you notice something strange. They were all taken at the same time of the day, at half past ten in the morning.

[open.2 | normal | Vallado §11.4.1, p. 862]
That's no accident. If you want to see what has changed on the ground, you want similar light, with the shadows on the same side in each picture. So the satellite passes over your town at the same local time, month after month, and year after year.

[open.3 | question | -]
But wait. The orbit is a plane that stands still among the stars. The Earth goes around the Sun. After three months, the Sun shines from a completely different side. So how can the satellite still come in the morning?

[open.4 | normal | -]
It can't, if the plane stands still. The plane has to turn, once around in a year, exactly as fast as the Sun moves across the sky. And no satellite has enough fuel to do that with an engine.

[open.5 | normal | Vallado §11.4.1, p. 863]
But we know somebody who turns orbits for free. It's the belt of the Earth from the last lecture. You only have to choose the right orbit, and the belt does the rest.

[open.6 | normal | -]
From before, you need the elements of an orbit, from Module three. The inclination says how much the plane is tilted. The node says where it crosses the equator, going north. And the argument of perigee says where the lowest point is.

[open.7 | normal | -]
And from the last lecture, you need the belt. It pulls the satellite towards the equator. The energy with the belt stays constant, and so does the z part of h.

[open.8 | key | -]
By the end, you will be able to do three things. Say which elements drift, and which ones only wobble. Choose an orbit that follows the Sun. And measure a slow drift in a wobbling curve.

## kiss | 1 · An orbit that changes all the time

[kiss.1 | question | -]
We start with a problem from the last lecture. The size of the orbit went up and down, twice in each turn. So what's the size of this orbit? Which number do you write into your report?

[kiss.2 | normal | Vallado §9.2, p. 616]
Let's be careful with the words. At one moment, the satellite has a position and a velocity. From these six numbers, you can always compute an ellipse. You've done that in Module three.

[kiss.3 | normal | Vallado §9.2, p. 616]
It's the ellipse that the satellite would follow, if the belt vanished at this moment. It touches the real path, with the same position and the same velocity. A moment later, another ellipse fits.

[kiss.4 | normal | Vallado §9.2, p. 616]
This ellipse has a lovely name. It's called the osculating orbit. The word comes from Latin, and it means to kiss. The ellipse kisses the real path in one point.

[kiss.5 | normal | -]
Here's what that looks like. This is an orbit like that of the space station, four hundred kilometres high. Over three turns, the osculating size goes up and down by twelve kilometres.

[kiss.6 | normal | -]
The inclination wobbles too, but only by four hundredths of a degree. And now look at the node. It wobbles a bit as well. But it also does something else. It runs away. After three turns, it's almost one degree lower.

[kiss.7 | question | -]
Which of these changes is dangerous? The one with twelve kilometres, or the one with a fraction of a degree?

[kiss.8 | normal | Vallado §9.2, p. 615]
It's the small one. The size always comes back, so its error stays the same forever. But the crossing point, the node, never comes back. In one month, it moves by one hundred and fifty degrees. If you forget that, your satellite is on the wrong side of the Earth.

[kiss.9 | key | Vallado §9.2, p. 616]
So the osculating elements belong to the ellipse that fits right now. They're exact, but they wobble. What matters for the future is the part that doesn't come back.

## kinds | 2 · Wobble and drift

[kinds.1 | normal | -]
Think of your own weight. During the day, it goes up and down by a kilogram, with every meal. Over the year, it changes a bit more slowly. And maybe, over many years, there's a trend that doesn't come back.

[kinds.2 | normal | Vallado §9.2, pp. 614–615, Fig. 9-1]
An orbit is the same. There are three kinds of change. The first one is fast. It repeats within one turn of the satellite, or even faster. This is called short periodic.

[kinds.3 | normal | Vallado §9.2, p. 615]
The second one is slow. It also comes back, but it takes much longer than one turn. Often a few weeks, or a month, or more. This is called long periodic.

[kinds.4 | normal | Vallado §9.2, pp. 614–615]
And the third one doesn't come back. It grows and grows, like a straight line. This is called secular. The word has nothing to do with religion here. It means a change over a very long time.

[kinds.5 | question | -]
If you plan a mission for the next five years, which one do you want to see? And what do you do with the other two?

[kinds.6 | normal | Vallado §9.2, p. 616]
You want to see the drift, without the wobble. So you take an average over whole turns, and the fast changes disappear. What's left are the mean elements. They move smoothly.

[kinds.7 | normal | Vallado §9.2, p. 616; §9.9, p. 708]
But here's a trap that has caught many people. There isn't only one kind of average. One theory takes it like this, and another one like that, and their mean elements differ. So if somebody gives you mean elements, you have to use the theory that they belong to.

[kinds.8 | normal | Vallado §9.9, p. 708]
And never mix the two worlds. If you take the osculating size at one moment, and you act as if it were the mean size, you can be wrong by several kilometres. We know what that does to the satellite's place, day after day.

[kinds.9 | question | Vallado §9.2, p. 615]
Quick check. The inclination changes a little in each turn, and then it comes back. The node moves west, by the same amount on each day. Which one is secular?

[kinds.10 | normal | Vallado §9.2, p. 615]
The node. It's a straight line that never comes back. The inclination is short periodic.

[kinds.11 | key | Vallado §9.2, pp. 614–616]
So there's fast wobble, slow wobble, and drift. The osculating elements show all three. The mean elements show you the smooth part.

## node | 3 · Why the plane turns

[node.1 | question | -]
So why does the node run away? The belt pulls the satellite down to the equator. Then the plane should simply tip over, until it lies in the equator. Why doesn't it do that?

[node.2 | normal | Vallado §9.6.1, pp. 658–659, Fig. 9-3]
Let's follow the satellite. It crosses the equator and flies north. On the northern half, the belt pulls it to the south, back to the equator. So its path is bent a little bit more than without the belt.

[node.3 | normal | Vallado §9.6.1, pp. 658–659, Fig. 9-3]
That's why it comes back to the equator a little too early. It doesn't quite reach the point where it would have crossed. And on the southern half, the same thing happens again. The belt pulls it north, and again it arrives too early.

[node.4 | normal | Vallado §9.6.1, p. 659]
So with each crossing, the point on the equator slides back, against the direction of flight. The space station flies to the east. So its crossing points slide to the west.

[node.5 | normal | -]
How much is it? About one third of a degree in one turn. On the equator, that's thirty six kilometres. And on the next turn, it's another thirty six kilometres. It never adds up to zero.

[node.6 | normal | Vallado §9.6.1, p. 659]
You can also see it with the vector h. The belt pulls down on one side of the orbit, and up on the other side. That's a torque, and it wants to tip the plane over. But h is an angular momentum. And you know from Module two what a torque does to something that spins.

[node.7 | normal | Vallado §9.6.1, p. 659]
It moves sideways. The orbit behaves like a spinning top. Gravity wants to pull the top down, but the top doesn't fall. It walks around in a circle. In the same way, the plane of the orbit keeps its tilt, and turns around the axis of the Earth.

[node.8 | question | -]
Now the other direction. Take a satellite that flies against the rotation of the Earth, to the west. Which way does its node slide?

[node.9 | normal | Vallado §9.6.1, p. 659]
The rule is still the same. The crossing point slides back, against the direction of flight. This satellite flies to the west, so its node slides to the east.

[node.10 | normal | Vallado §9.6.1, p. 656 and p. 660]
And exactly in the middle, there's the orbit over the poles. It goes neither to the east nor to the west. The belt still pulls, but always inside the plane. So the plane of a polar orbit stands still.

[node.11 | key | Vallado §9.6.1, pp. 658–660]
So the belt doesn't tip the plane over. It turns it around the axis of the Earth. To the west, if the satellite flies east. To the east, if it flies west. And not at all, if it flies over the poles.

## speed | 4 · How fast it turns

[speed.1 | question | -]
Now we want a number. In the last lecture, we would have started a computation with small steps. It works, but it only gives an answer for one single orbit. Can we get a formula that works for all orbits at once?

[speed.2 | normal | Vallado §9.6.1, pp. 647–649]
Yes, and the idea is an average again. The potential of the belt changes along the orbit. We take the average over one whole turn. Then the fast wobble is gone, before we even start.

[speed.3 | normal | Vallado §9.6.1, p. 649, Eq. (9-36)]
Here's the result. It looks a bit wild, but only ask which elements are in it. There's the size a. There's the shape e. And there's the inclination i. That's all. The node isn't in it. The place of the perigee isn't in it. And the time isn't in it.

[speed.4 | normal | Vallado §9.3.1, p. 626, Eq. (9-12); §9.6.1, p. 656]
What's missing is just as important as what's there. There are equations by Lagrange that turn this average into the rates of the elements. The rate of the size needs a slope with respect to time along the orbit. But there's no time in it. So the slope is zero.

[speed.5 | normal | Vallado §9.6.1, p. 656]
With the shape and the inclination, it's the same story. So on average, the size, the shape and the tilt don't change at all. That's good news. The belt can't bring your satellite down.

[speed.6 | normal | Vallado §9.6.1, p. 649]
For the node, it's different. Its equation needs the slope with respect to the inclination. And the inclination is in there. So there's a drift, and this is its equation. The last step is yours. It's derivation D three, and it's only one line.

[speed.7 | normal | Vallado §9.6.1, p. 660, Fig. 9-4]
But let me show you what comes out. To the right, you see the inclination. Upwards, you see how fast the node turns, in degrees per day. This curve is for a circle at four hundred kilometres.

[speed.8 | question | -]
Read the curve with me. Where does the node turn fastest? And where is it zero?

[speed.9 | normal | Vallado §9.6.1, p. 660, Fig. 9-4]
It's fastest when the orbit is almost flat, close to the equator. There, it's about eight degrees per day, to the west. Then it gets slower, and at ninety degrees it's zero. Behind that, the sign changes, and the node goes east.

[speed.10 | normal | -]
The space station has an inclination of fifty one point six degrees. There, the curve says five degrees per day, to the west. So its orbit turns around once in about seventy days.

[speed.11 | normal | Vallado §9.6.1, p. 660, Fig. 9-4]
And what does the height do? Higher up, the belt is weaker. So all curves have the same form, but they become flatter. At one thousand two hundred kilometres, the fastest rate is only about five and a half degrees per day.

[speed.12 | key | Vallado §9.6.1, p. 649 and p. 656]
So on average, the belt leaves size, shape and tilt alone. It turns the node, and how fast depends on the height and on the inclination. That's something you can design with.

## sun | 5 · What the Sun needs

[sun.1 | normal | -]
Back to the pictures of your town. We want to pass over it at the same local time each day. So first, we have to understand what local time means for an orbit.

[sun.2 | normal | -]
Look at the Earth from above the North Pole. The Sun is far away on the right. Where the Earth faces the Sun, it's noon. On the opposite side, it's midnight. In between, it's six in the morning on one side, and six in the evening on the other.

[sun.3 | normal | -]
So local time is nothing but an angle to the Sun. Now draw the orbit in. We see it from the edge, almost like a line. At one end, it crosses the equator going north. That's the ascending node, and it stands at some local time.

[sun.4 | normal | Vallado §11.4.1, p. 864, Fig. 11-11]
In this picture, the node stands sixty degrees before noon, and that's eight o'clock in the morning. People give the orbit its name after this time. They say it's an eight o'clock orbit.

[sun.5 | question | -]
What happens to this time during the year, if the plane of the orbit stands still?

[sun.6 | normal | -]
The Earth moves around the Sun, so from the Earth, the Sun seems to wander to the east. After three months, it has moved by ninety degrees. The angle between the node and the Sun has changed by a quarter of a turn. Your morning pass is now in the middle of the night.

[sun.7 | normal | Vallado §11.4.1, p. 863]
So the plane has to follow the Sun. How fast is that? Three hundred and sixty degrees in one year, and a year has three hundred and sixty five point two four days. So it's zero point nine eight five six degrees per day. A little less than one degree.

[sun.8 | normal | Vallado §11.4.1, pp. 862–863]
If the node turns with exactly this rate, its angle to the Sun stays the same, and the local time stays the same. This is called a Sun synchronous orbit.

[sun.9 | normal | Vallado §11.4.1, p. 862; p. 864]
It has two big advantages. The light on the ground is always similar, and that's good for cameras. And the light on the satellite is similar too. On a six o'clock orbit, the plane faces the Sun. Then the solar panels can get light almost all the time.

[sun.10 | key | Vallado §11.4.1, pp. 862–863]
So a Sun synchronous orbit turns its node to the east, by a little less than one degree per day. Then it crosses the equator at the same local time, all year long.

## design | 6 · Choosing the orbit

[design.1 | question | -]
Now you have everything you need. The node must go to the east. Which inclination do you need for that? More than ninety degrees, or less?

[design.2 | normal | Vallado §11.4.1, p. 863; §9.6.1, p. 660, Fig. 9-4]
More than ninety. The node slides against the direction of flight. So if it has to go east, the satellite must fly west. It flies against the rotation of the Earth. We call that retrograde.

[design.3 | normal | -]
Take the curve again, for four hundred kilometres. We need zero point nine eight five six degrees per day to the east. So draw a line at this height, and look where it cuts the curve. It's at about ninety seven degrees.

[design.4 | normal | -]
So the orbit goes almost over the poles, only seven degrees past them. That's another lucky gift. Such an orbit sees nearly the whole Earth, because the ground turns below it.

[design.5 | question | -]
And if you want to fly higher? The belt is weaker there. Do you need more inclination, or less?

[design.6 | normal | -]
More. The belt has less power, so you have to give it a better angle. You go farther away from ninety degrees, until the rate is right again. At three hundred kilometres, it's almost ninety seven degrees. At one thousand two hundred kilometres, it's about one hundred.

[design.7 | normal | Vallado §11.4.1, pp. 864–865, Example 11-2]
Here's a real one. In nineteen ninety five, Canada launched a satellite called RADARSAT, to watch how the ice at the pole moves. In the book, it's a circle at eight hundred kilometres. What inclination does it need? The answer is ninety eight point six degrees.

[design.8 | normal | Vallado §11.4.1, p. 863]
Look at what has happened here. You don't choose the inclination freely any more. You choose the height, because of your camera. Then the Sun and the belt together give you the inclination. One number fixes the other one.

[design.9 | normal | Vallado §11.4.1, p. 864]
And one more choice is free, the local time. It has nothing to do with the inclination. You pick it with the moment of your launch, because that decides where the plane stands.

[design.10 | normal | -]
You solve for the inclination yourself, in derivation D four. Then test your formula with this example. If you get ninety eight point six degrees at eight hundred kilometres, you're fine. If you get eighty one point four, you've lost a sign.

[design.11 | key | Vallado §11.4.1, p. 863; §9.6.1, Fig. 9-4]
So a Sun synchronous orbit is always retrograde, a little past the poles. Between three hundred and one thousand two hundred kilometres, the inclination goes from about ninety seven to one hundred degrees.

## hold | 7 · Keeping the appointment

[hold.1 | question | -]
So you've launched your satellite with the perfect inclination. Is that the end of the story? Does it stay on time for ten years?

[hold.2 | normal | Vallado §11.4.1, pp. 865–866, Eq. (11-17)]
Sadly, no. The rate depends very strongly on the inclination. Let's say that you're wrong by only one tenth of a degree, at eight hundred kilometres. That sounds harmless. But after one year, your plane is off by about four degrees.

[hold.3 | normal | Vallado §11.4.1, p. 866]
And the inclination doesn't stay where it is. The Sun pulls on the satellite too, and always from the same side, because the orbit follows it. A tiny pull that never changes its direction. You know by now how that ends. The inclination slowly walks away.

[hold.4 | normal | -]
There's a second reason. In low orbits, there's still some air, and the orbit sinks. A lower orbit turns faster. So the node begins to run ahead of the Sun. We'll look at the air in the next lecture.

[hold.5 | question | -]
What can you do? The first idea is to fire the engine, and to push the node back to where it belongs. Why is this a bad idea?

[hold.6 | normal | Vallado §11.4.1, p. 866]
Because the inclination is still wrong. So the node runs away again at once. You'd have to repair both, and that costs twice.

[hold.7 | normal | Vallado §11.4.1, pp. 866–867]
The better idea is patience. You correct only the inclination, and a bit too much. So it's now wrong in the other direction. And then the belt brings the node back for you, for free. The engine makes a small push, and the belt does the long walk.

[hold.8 | normal | Vallado §11.4.1, pp. 867–868, Fig. 11-13]
In this picture, you see the node over the months. There's a window that's allowed. The node drifts to one side, slows down, turns around, and drifts back. When it reaches the edge, there's the next burn. And the game starts again.

[hold.9 | key | Vallado §11.4.1, pp. 865–867]
So the node is very sensitive to the inclination. A small correction now and then keeps the orbit on time. And the belt does most of the work.

## perigee | 8 · The lowest point walks too

[perigee.1 | normal | Vallado §9.6.1, p. 647]
Up to now, we've only talked about the plane. But the belt has a second effect. It also turns the ellipse inside its own plane. The lowest point walks along the orbit, and the highest point walks with it.

[perigee.2 | normal | Vallado §9.6.1, pp. 651–652, Eq. (9-39)]
This time, you can see the formula. In front, there's a number that says how strong the belt is, at this height. And then comes a bracket with the inclination. Five times the cosine squared, minus one. All the interesting things happen in this bracket.

[perigee.3 | normal | -]
Close to the equator, the cosine is almost one. The bracket is four, and the perigee walks forward, in the direction of flight. At four hundred kilometres, that's about sixteen degrees per day. Over the poles, the cosine is zero. The bracket is minus one, and the perigee walks backward, by about four degrees per day.

[perigee.4 | question | -]
Forward at one end, and backward at the other end. What has to happen somewhere in between?

[perigee.5 | normal | Vallado §9.6.1, p. 660]
There must be a place where it stands still. The bracket is zero, if the cosine squared is one fifth. That's at sixty three point four degrees. And there's a second one on the other side, at one hundred and sixteen point six. This is called the critical inclination.

[perigee.6 | question | -]
Isn't that just a curious number? Who needs an ellipse that doesn't turn?

[perigee.7 | normal | Vallado §9.9.2, pp. 714–715]
Do you remember Molniya, from Module three? It's the long ellipse that hangs over the north for hours, so that people in the far north can use it for communication. That only works if the highest point stays in the north.

[perigee.8 | normal | -]
If the engineers had taken an inclination of fifty degrees, the perigee would walk by thirteen hundredths of a degree per day. That's almost nothing, isn't it? But after two years, that's almost one hundred degrees. The highest point would hang over the equator, and it would be useless for the north.

[perigee.9 | normal | Vallado §9.9.2, pp. 714–715; §9.6.1, p. 660]
So they've put it close to sixty three point four degrees. There, the belt still turns the node, but it leaves the perigee alone. The highest point stays over the north, and nobody needs fuel for it.

[perigee.10 | normal | Vallado §9.6.1, pp. 651–652]
There's also a third angle that drifts, the mean anomaly. It says how far the satellite is along its orbit. So with the belt, a turn takes a slightly different time than Kepler's formula says. The formula for it is in your lesson.

[perigee.11 | key | Vallado §9.6.1, p. 647 and p. 660]
So the belt gives a drift to three angles. The node, the perigee, and the place along the orbit. At sixty three point four degrees, the perigee stands still.

## frozen | 9 · A frozen orbit

[frozen.1 | question | -]
Here's another wish from the people with the cameras. They want to have the same height over the same place, each time. The orbit is almost a circle, but not quite. What happens to its lowest point?

[frozen.2 | normal | -]
It walks, as we've just seen. So one month, the satellite is lowest over the north. And later, it's lowest over the south. The height over your town changes all the time, by several kilometres, even if the orbit is almost round.

[frozen.3 | normal | -]
You could use the critical inclination. But a Sun synchronous orbit needs about ninety eight degrees. You can't have both. So is there another way to stop the perigee?

[frozen.4 | normal | Vallado §8.6.1, p. 548, Fig. 8-4; §11.4.4, p. 886]
There is, and the help comes from J three. You remember that it's four hundred times smaller than J two. But it has a special property. It isn't the same in the north and in the south. The belt can't tell north from south, but J three can.

[frozen.5 | normal | Vallado §11.4.4, p. 886]
For most orbits, J three is too weak to matter much. But if the ellipse is very close to a circle, the perigee can be moved very easily. Then the small J three can hold against the big J two. And there's one shape where the two are in balance.

[frozen.6 | normal | Vallado §11.4.4, pp. 886–887]
In this balance, the perigee stands still, over the northernmost point of the orbit. And the eccentricity is about zero point zero zero one. It's called a frozen orbit. The word doesn't mean that it's cold. It means that its shape doesn't move any more.

[frozen.7 | normal | Vallado §11.4.4, pp. 886–887]
We can draw this on a map. To the right, there's e times the cosine of the argument of perigee. Upwards, there's e times the sine. Each point is an orbit with its shape and its direction. If you start near the frozen point, the orbit goes around it in a small circle. If you start on it, it stays.

[frozen.8 | normal | Vallado §11.4.4, p. 886]
But watch out, these are mean elements. If you give them directly to your program with the small steps, it starts a bit beside the point. You first have to add the fast wobble. That's exactly the trap from the beginning.

[frozen.9 | key | Vallado §11.4.4, pp. 886–887]
So in a frozen orbit, J two and J three hold each other in balance. The eccentricity is about zero point zero zero one, and the perigee stays over the north. Then the height over each place stays almost the same.

## measure | 10 · Finding the drift in the data

[measure.1 | normal | -]
You have a formula for the drift now. And you have your program with the small steps, from the last lecture. They come from completely different ideas. So let's make them test each other.

[measure.2 | normal | -]
You fly for some days, and from each position and velocity, you compute the node. Then you get a curve like this. It falls, and it wobbles a little bit, twice in each turn.

[measure.3 | question | -]
And suddenly, there's a huge jump, from zero up to three hundred and sixty. Did the orbit jump?

[measure.4 | normal | -]
No, it's only the angle. After zero comes three hundred and sixty, just like on a clock after twelve comes one. But if you put a straight line through this curve, you get complete nonsense. So first, you have to take the jumps out.

[measure.5 | normal | -]
The rule is simple. If two neighbouring points differ by more than half a turn, there was a jump. Then you add or subtract a whole turn, for all points after it. In Python, there's a function for that. It's called unwrap.

[measure.6 | normal | Vallado §9.2, p. 614; §9.6.1, p. 660]
Now you put a straight line through the points. Its slope is the drift. The wobble goes above the line and below the line, and over many turns, it cancels out.

[measure.7 | question | -]
What would happen if you only looked at half a turn?

[measure.8 | normal | -]
Then you'd measure the wobble, and not the drift. The slope would depend on where you start. So take many turns, and take whole turns. It's like your weight again. Don't measure the trend of a year between breakfast and lunch.

[measure.9 | normal | -]
For our orbit, I get five point zero three degrees per day from the fit, and five point zero zero from the formula. They agree to within one percent. Why isn't it exactly the same? That's one of the questions in your lesson.

[measure.10 | key | -]
So make the angle continuous, fit a straight line over many turns, and compare the slope with the formula. If two completely different ways give the same number, you can trust it.

## recap | The whole story in two minutes

[recap.1 | normal | Vallado §9.2, pp. 614–616]
Let's go back to the pictures at half past ten. At each moment, there's an ellipse that kisses the real path. Its elements wobble with each turn. The mean orbital elements leave out the wobble, and they show the drift.

[recap.2 | normal | Vallado §9.6.1, pp. 656–660]
The belt turns the plane like a spinning top. To the west for normal orbits, and to the east for retrograde ones. The size, the shape and the tilt stay the same on average.

[recap.3 | normal | Vallado §11.4.1, pp. 862–863]
If you choose the inclination a little past the poles, the node turns by a bit less than one degree per day. It follows the Sun, and the local time stays the same. That's how your town gets its picture at half past ten, every time.

[recap.4 | normal | Vallado §9.6.1, p. 660; §11.4.4, p. 886]
The perigee walks as well. At sixty three point four degrees, it stands still. Molniya uses that. And in a frozen orbit, J three keeps it in place.

[recap.5 | normal | -]
Now it's your turn. In derivation D three, you find the rate of the node. In D four, you find the inclination for the Sun. And in D five, you compare the two drifts. Then you fly for five days with your own program, and you measure the drift.

[recap.6 | normal | -]
Everything that we've seen so far keeps the size of the orbit. The belt can turn it, but it can't pull it down. In the next lecture, we meet the force that can. It's only a tiny bit of air. But in the end, it wins against every low satellite. See you there.
