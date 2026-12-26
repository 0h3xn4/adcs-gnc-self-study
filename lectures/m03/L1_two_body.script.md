# m03.L1 The two-body problem

## open | Why doesn't the station fall?

[open.1 | normal | Vallado §9.10, p. 726, Table 9-4]
Look up on a clear evening, and with a bit of luck you see a bright point that moves quietly across the sky. That's the International Space Station. It flies about four hundred kilometres above your head.

[open.2 | question | -]
And here is a question that sounds like a question from a child. Why doesn't it fall down?

[open.3 | normal | -]
Many people say, because there's no gravity up there. After all, you've seen the pictures. The astronauts float, and so do their pens and their water. But we can compute how strong gravity is at that height. And the result is almost ninety percent of what you feel right now.

[open.4 | normal | -]
So gravity is there, and it's strong. The station has no engine that holds it up, and no wings. And still it stays up there, year after year. In this lecture, we find out why. And the answer is one single equation.

[open.5 | normal | Vallado §9.10, p. 726, Table 9-4 and p. 725, Fig. 9-28]
The same equation also explains a much stranger path. There's a satellite called Molniya. At its lowest point, it's only eighteen hundred kilometres high. A few hours later, it's more than thirty eight thousand kilometres high, over Russia. Then it comes all the way back down. And it does that twice a day.

[open.6 | normal | -]
In the first two modules, we only looked at how a satellite turns. We never asked where it is. From now on, we forget the turning for a while. The satellite becomes a small point, and we follow the path of this point around the Earth.

[open.7 | normal | -]
You need three things from before. The cross product of two vectors. The idea that a quantity can stay constant while everything moves, like the angular momentum in Module two. And the state, the list of numbers that a simulation carries along.

[open.8 | key | -]
By the end, you will be able to do three things. Write down the equation of motion of a satellite, and explain each part. Name the three quantities that stay constant in every orbit, and say what each one tells you. And compute the shape of an orbit, its size, and the time for one round.

## fall | 1 · Falling around the Earth

[fall.1 | normal | -]
Let's start with an experiment that you can only do in your head. You stand on a tower, four hundred kilometres high, as high as the station. We take away the air, so that nothing slows us down. And you throw a ball straight ahead, horizontally.

[fall.2 | normal | -]
If you just let it go, it falls straight down. If you throw it with two kilometres per second, it falls in a curve, and it hits the ground a good distance away. Throw it with five kilometres per second, and it goes much farther. But it still comes down.

[fall.3 | normal | -]
Now something new begins to matter. The Earth is a ball. While your ball flies, the ground bends away underneath it. The faster you throw, the more the ground has bent away before the ball arrives.

[fall.4 | question | -]
So can you throw so fast that the ground bends away exactly as fast as the ball falls?

[fall.5 | normal | -]
Let's compute it. At this height, gravity gives an acceleration of eight point seven metres per second squared. In the first second, a ball falls half of that. So it falls about four point three metres.

[fall.6 | normal | -]
Now we need the speed at which a circle around the Earth also drops by four point three metres in one second. That speed is about seven point seven kilometres per second. In one second, the ball flies seven point seven kilometres straight ahead. And over that distance, the circle has moved down by the same four point three metres.

[fall.7 | normal | -]
So after one second, the ball is still four hundred kilometres high. It has fallen, but it hasn't come any closer to the ground. And in the next second, the same thing happens again. And again. After about ninety three minutes, the ball comes back to your tower, from behind.

[fall.8 | key | -]
That's an orbit. The station does fall. It falls all the time. It's just so fast to the side that it always misses the Earth.

[fall.9 | normal | Vallado §1.3, pp. 21–23, Eqs. (1-12) and (1-14)]
And now you also know why the astronauts float. The astronaut falls, the pen falls, and the station around them falls. All of them have the same acceleration, because the mass of the falling thing plays no role. So nothing presses against the floor. They don't float because gravity is missing. They float because everything around them falls in the same way.

[fall.10 | normal | -]
What if you throw even faster? With nine kilometres per second, the ball climbs. It gets about fifteen thousand kilometres away from the centre of the Earth. It becomes slower and slower, turns around, and comes back to the tower. And with twelve kilometres per second, it never comes back.

[fall.11 | plain | -]
So the first speed decides everything. A slow throw comes down. The right throw gives a circle. A faster one gives a long, closed curve. And a very fast one leaves the Earth for good. Now we want to understand this with an equation.

## model | 2 · One equation for all orbits

[model.1 | normal | Vallado §1.3, p. 22, Fig. 1-12 and §1.3.1, p. 23]
First, we make the world simple. There are only two bodies, the Earth and the satellite. That's why this is called the two body problem. We treat both of them as points. The whole mass of the Earth sits in its centre. That's allowed if the Earth is a perfectly round ball, with its mass spread evenly around the centre.

[model.2 | normal | Vallado §1.3, p. 22, Fig. 1-12]
Then we draw one arrow. It starts at the centre of the Earth, and it ends at the satellite. We call this arrow r. It tells us where the satellite is. Its length is the distance to the centre of the Earth. Please remember, to the centre, and not to the ground.

[model.3 | normal | Vallado §1.3, pp. 21–23, Eqs. (1-12)–(1-14)]
Now Newton's law of gravity. Gravity pulls the satellite straight towards the centre. And it becomes weaker with the square of the distance. If you're twice as far away, the pull is only one quarter.

[model.4 | normal | Vallado §1.3, p. 23, Eq. (1-14)]
Written as an equation, it looks like this. The acceleration of the satellite is minus mu, divided by r cubed, times the vector r. Let's go through the parts.

[model.5 | normal | Vallado §1.3, p. 23, Eq. (1-14)]
The vector r points away from the Earth. The minus sign turns it around. So the acceleration points back to the centre. That's the direction.

[model.6 | question | -]
But wait. We said that gravity gets weaker with the square of the distance. So why does the equation say r cubed?

[model.7 | normal | Vallado §1.3, p. 23, Eqs. (1-13) and (1-14)]
Because the vector r has a length of its own. One of the three factors r only takes away this length, so that a pure direction is left, an arrow of length one. The other two are the square that we wanted. So the strength of the acceleration is mu over r squared.

[model.8 | normal | Vallado §1.3, p. 23, Eq. (1-13); §1.3.5, p. 31, Eq. (1-28) and Example 1-1]
What is mu? It's the strength of the Earth's gravity in one number. It's the gravitational constant, multiplied by the two masses together. But a satellite is so light compared to the Earth that we can forget it. So mu belongs to the Earth, and it's the same for every satellite. Its value is three hundred ninety eight thousand six hundred, if you compute with kilometres and seconds.

[model.9 | normal | -]
Let's try it. Take a satellite that is seven thousand kilometres away from the centre. We divide mu by seven thousand squared. That gives zero point zero zero eight one kilometres per second squared. In metres, that's eight point one. Close to the nine point eight at the ground, just as we expect.

[model.10 | normal | Vallado §8.4, p. 526]
And how does a computer solve this equation? You know it from Module two. We make a list of six numbers. Three for the position, and three for the velocity. This is the state. The position changes with the velocity. And the velocity changes with the acceleration from our equation. The Runge Kutta method does the rest, step by step.

[model.11 | normal | -]
That means that six numbers at the beginning fix the whole path, forever. Where are you, and how fast do you fly, in which direction? Everything else follows from the equation.

[model.12 | normal | Vallado §1.3.1, p. 23; §8.4, p. 525, Eq. (8-3)]
Of course, the real world is not that simple. The Earth is a little flat at the poles. There's still a bit of air up there. The Sun and the Moon pull as well. In Module four, we'll add these effects to the same equation, one after the other. But this equation is the base for all of them.

[model.13 | key | Vallado §1.3, p. 23, Eq. (1-14)]
So this is the equation of motion. The acceleration is minus mu over r cubed, times r. It always points at the centre of the Earth, and it gets weaker with the square of the distance.

## plane | 3 · The first constant, a flat path

[plane.1 | normal | -]
We could now give the equation to the computer, and look at pictures. But there's a better way. In Module two, you saw that a turning body has quantities that never change, and that they tell you a lot about the motion without any computation. An orbit has three of them. Let's find them, one after the other.

[plane.2 | normal | Vallado §1.3.2, p. 24, Eq. (1-15)]
The first one is an old friend, the angular momentum. For the orbit, we take the position r, and we cross it with the velocity v. The result is the vector h. It's the angular momentum for each kilogram of the satellite. That's why the mass doesn't appear.

[plane.3 | normal | Vallado §1.3.2, pp. 23–24]
What can change this vector? Only a torque. But gravity pulls straight towards the centre, exactly along the arrow r. A force that pulls along the arrow doesn't have a lever arm. So it can't produce a torque around the centre. And without a torque, h stays as it is.

[plane.4 | normal | Vallado §1.3.2, p. 24, Eq. (1-15)]
Now remember what a cross product does. The result stands at a right angle on both vectors. So r and v always lie in the plane that is perpendicular to h. And if h never changes, this plane never changes either.

[plane.5 | normal | Vallado §1.3.2, p. 24]
You can imagine it like a plate. The satellite runs around on this plate, and it never leaves it. The plate goes through the centre of the Earth, and it keeps its position in space, while the Earth turns underneath. We call it the orbital plane.

[plane.6 | normal | Vallado §1.3.2, p. 24, Eq. (1-17)]
But h has a length, too. And this length tells us something about the speed. At the lowest and at the highest point of an orbit, position and velocity are at a right angle. So there, h is simply the distance times the speed.

[plane.7 | question | -]
So where is the satellite faster, near the Earth or far away?

[plane.8 | normal | Vallado §1.3.2, p. 24, Eq. (1-17)]
Near the Earth. The product has to stay the same. If the distance is small, the speed must be large. Think of a figure skater. When they pull their arms in, they turn faster. The satellite does the same thing with its whole path.

[plane.9 | normal | -]
Let's take numbers, and let's keep this example for the rest of the lecture. The satellite is seven thousand kilometres from the centre. It flies with nine point four kilometres per second, exactly sideways. So h is seven thousand times nine point four. That's sixty five thousand eight hundred.

[plane.10 | normal | -]
As we'll see in a moment, this satellite climbs to about twenty four thousand two hundred kilometres. We divide h by this distance. The result is only two point seven kilometres per second. So up there, it's three and a half times farther away, and three and a half times slower.

[plane.11 | normal | Vallado §1.3.5, pp. 29–30]
You can also see this with areas. Draw the line from the Earth to the satellite, and look at the area that this line sweeps over. Near the Earth, the area is short and wide. Far away, it's long and thin. But in the same time, it's always the same area. Kepler found this rule for the planets, long before anybody could explain it.

[plane.12 | key | Vallado §1.3.2, p. 24, Eqs. (1-15) and (1-17)]
So the first constant is the vector h, r cross v. Its direction gives the plane of the orbit. And because its length stays the same, a satellite is fast when it's near, and slow when it's far away.

## ellipse | 4 · What an ellipse is

[ellipse.1 | normal | Vallado §1.2.1, p. 14, Fig. 1-4 and Eq. (1-1)]
We said that the ball from the tower flies along a long, closed curve. This curve is an ellipse. You can draw one at home. Put two pins into a board. Lay a loose piece of string between them, and fix its ends at the pins. Now pull the string tight with a pencil, and move the pencil around. What you get is an ellipse.

[ellipse.2 | normal | Vallado §1.2.1, pp. 13–14, Fig. 1-4]
Each of the two pins is called a focus. And now comes the first surprise. The Earth is not in the middle of the ellipse. It sits in one of the two focus points. In the other one, there's nothing at all.

[ellipse.3 | normal | Vallado §1.2.1, pp. 17–19, Fig. 1-9]
Because the Earth sits to one side, there's a closest point and a farthest point. The closest point is called periapsis. The farthest point is called apoapsis. If the centre is the Earth, people also say perigee and apogee. It means the same.

[ellipse.4 | normal | Vallado §1.2.1, p. 13]
Now we need two numbers to describe an ellipse. The first one is its size. We measure the longest line through the ellipse, from one end to the other, and we take half of it. This is called the semi major axis.

[ellipse.5 | normal | -]
In our example, the closest point is seven thousand kilometres from the centre of the Earth, and the farthest point is a little more than twenty four thousand two hundred. Together, that's the whole long axis. Half of it is about fifteen thousand six hundred kilometres. That's the semi major axis of our orbit.

[ellipse.6 | normal | Vallado §1.2.1, pp. 14–15, Eq. (1-2) and Fig. 1-5]
The second number is the shape. We ask how far the Earth is away from the middle of the ellipse, compared to the semi major axis. This ratio is called the eccentricity, and its symbol is e.

[ellipse.7 | normal | Vallado §1.2.1, pp. 14–16, Fig. 1-6]
If the eccentricity is zero, both focus points are in the middle, and you have a circle. If it's close to one, the Earth sits almost at the end of a very long and thin ellipse.

[ellipse.8 | normal | Vallado §9.10, p. 726, Table 9-4]
In our example, it's zero point five five. The Molniya satellite has almost zero point seven. And for the Space Station, it's only zero point zero zero one. So its orbit is a circle, as far as your eye can tell.

[ellipse.9 | normal | Vallado §1.2.1, p. 15, Eq. (1-4)]
Here is something that surprises most people. With an eccentricity of zero point five five, the ellipse is still quite round. The short side is eighty three percent of the long side. What you notice much more is that the Earth is far away from the middle. So the eccentricity is more about where the Earth sits than about how flat the curve looks.

[ellipse.10 | key | Vallado §1.2.1, pp. 13–17]
So keep two numbers in mind. The semi major axis is the size of the orbit. The eccentricity is its shape. And the Earth always sits in a focus, never in the middle, unless the orbit is a circle.

## evec | 5 · The second constant, an arrow to the lowest point

[evec.1 | question | Vallado §1.3.4, p. 27]
How do we know that the equation really gives an ellipse? And if you only have a position and a velocity, how do you find out where the lowest point is?

[evec.2 | normal | Vallado §2.4.1, p. 97; §1.3.4, p. 28, Eq. (1-23)]
There is a second constant that answers both questions. It's a vector again, and it's called the eccentricity vector. The recipe is this. Take v cross h, and divide it by mu. Then subtract the direction of r, the arrow with length one.

[evec.3 | normal | Vallado §2.4.1, pp. 97–98]
At first, this looks strange. Why should this combination be interesting? Because r, v and the direction of r all change along the orbit. But put together in this way, the changes cancel. The lesson asks you to show this yourself, on paper. Here, we'll just try it, at two places on our orbit.

[evec.4 | normal | -]
First at the lowest point. The position points to the right, and the velocity points up. So h comes out of the screen. If you cross v with h, the result points to the right. Its length is nine point four times sixty five thousand eight hundred, divided by mu. That's one point five five.

[evec.5 | normal | -]
Now we subtract the direction of r. It also points to the right, and its length is one. So what's left is zero point five five, to the right.

[evec.6 | normal | -]
And now at the highest point, on the other side. Here, the position points to the left, and the velocity points down. V cross h points to the left, and because the speed is so small, its length is only zero point four five.

[evec.7 | normal | -]
Again we subtract the direction of r. It points to the left now, with length one. Minus zero point four five, plus one. That's zero point five five, to the right. It's the same arrow.

[evec.8 | normal | Vallado §2.4.1, p. 98]
So this arrow never moves. It always points from the Earth to the lowest point. And you've probably recognised its length. Zero point five five is the eccentricity. One arrow gives you the direction of the orbit and its shape.

[evec.9 | normal | Vallado §1.2.1, pp. 18–19, Fig. 1-9]
With this arrow, we can say where the satellite is right now. We measure the angle from the arrow to the satellite, in the direction of the motion. This angle is called the true anomaly, and its symbol is the Greek letter nu. It's zero at the lowest point, and one hundred eighty degrees at the highest point.

[evec.10 | normal | Vallado §1.3.4, pp. 28–29, Eq. (1-24); §1.3.2, p. 25, Eq. (1-19)]
If you take the dot product of the arrow with the position, one line of algebra gives you the shape of the orbit. The distance r is p, divided by one plus e times the cosine of nu. And p is h squared, divided by mu.

[evec.11 | normal | Vallado §1.2.1, p. 17]
Let's read it with numbers. For our orbit, p is about ten thousand eight hundred sixty kilometres. At ninety degrees, the cosine is zero, and the distance is simply p. So p is the distance when you look sideways from the Earth.

[evec.12 | normal | -]
At zero degrees, the cosine is one. We divide p by one point five five, and we get seven thousand kilometres, our lowest point. At one hundred eighty degrees, the cosine is minus one. We divide by zero point four five, and we get about twenty four thousand. That's the highest point, the number that I promised you.

[evec.13 | normal | Vallado §1.2, pp. 12–14; Table 1-1, p. 20; §1.3.4, p. 29]
This formula is not only good for ellipses. If e is zero, r is always p, and you have a circle. If e is one, the bottom of the fraction can become zero. Then the distance grows without end. That's a parabola. And if e is larger than one, you have a hyperbola, also an open curve. All these curves together are called conic sections, because you get them when you cut through a cone.

[evec.14 | key | Vallado §2.4.1, p. 98; §1.3.4, p. 29, Eq. (1-24)]
So the second constant is an arrow. It points to the lowest point, and its length is the eccentricity. And from it follows the equation for the distance at every angle.

## energy | 6 · The third constant, the energy

[energy.1 | normal | -]
Think of a ball in a round bowl. You push it, it rolls up the wall, becomes slower, stops for a moment, and rolls back down. If there is no friction, it does this forever. High means slow, and low means fast. Our satellite does the same thing.

[energy.2 | normal | Vallado §1.3.3, p. 26, Eq. (1-20)]
The ball changes energy of motion into energy of height, and back again. The sum stays the same. For the satellite, the energy of motion is half the speed squared. And the energy of height is minus mu divided by r. The sum of both is the energy of the orbit, for each kilogram of the satellite. We write it with the Greek letter epsilon.

[energy.3 | question | -]
Why is the energy of height negative? Isn't that strange, a satellite with less than no energy?

[energy.4 | normal | Vallado §1.3.3, p. 26, Eq. (1-20)]
It depends on where we put the zero. Here, we say that a body very, very far away has no energy of height. And when it comes closer, it loses height, so its value drops below zero. It's a bit like a debt. The Earth holds you in a deep hole, and the negative number tells you how deep.

[energy.5 | normal | -]
Let's compute it for our orbit. The speed is nine point four. Half of nine point four squared is forty four point one eight. Mu divided by seven thousand is fifty six point nine four. So the energy is forty four point one eight minus fifty six point nine four. That's minus twelve point seven six.

[energy.6 | normal | -]
And at the highest point? The energy of motion is only three point six nine. The energy of height is minus sixteen point four five. The sum is minus twelve point seven six again. Both parts are completely different, but the sum is the same.

[energy.7 | normal | Vallado §1.3.3, p. 27, Eq. (1-21)]
Now comes something really useful. The energy belongs to the size of the orbit, and to nothing else. It's minus mu, divided by two times the semi major axis. A small orbit has a very negative energy. A large orbit has an energy that is closer to zero.

[energy.8 | normal | -]
Let's check it with our orbit. We turn the formula around. The semi major axis is minus mu, divided by twice the energy. That gives fifteen thousand six hundred kilometres. We had the same number before, when we measured the ellipse from one end to the other.

[energy.9 | normal | Vallado §1.3.3, pp. 25–27, Eqs. (1-20)–(1-22)]
So you have two formulas for the same energy. One has the speed in it, and the other one has the size. If you set them equal, you get a direct connection between the speed, the distance, and the size. It has a beautiful old name, the vis viva equation. You'll derive it in the lesson, so I won't show it here.

[energy.10 | normal | Vallado §1.3.6, p. 33, Eqs. (1-33) and (1-34)]
There are two special speeds that you should know. The first one gives a circle. It's the square root of mu over r. The second one is the escape speed. There, the energy is exactly zero, and the satellite just manages to leave. It's the square root of two mu over r. So it's faster by the square root of two, that's about forty one percent.

[energy.11 | normal | -]
In seven thousand kilometres distance, that means the following. With seven point five kilometres per second, you fly in a circle. With ten point seven, you leave the Earth forever. Our nine point four is in between. So we get an ellipse.

[energy.12 | normal | Vallado §1.2.1, p. 13 and p. 20, Table 1-1; §1.3.3, p. 27, Eq. (1-21); §1.3.6, p. 33]
So the sign of the energy tells you at once what kind of orbit you have. Negative means that the satellite is caught, in a circle or an ellipse. Zero is the border, the parabola. And positive means that it leaves on a hyperbola. In that case, the formula gives a negative semi major axis. That looks strange, but it's correct, and we'll use it like that.

[energy.13 | key | Vallado §1.3.3, pp. 26–27, Eqs. (1-20) and (1-21)]
So the third constant is the energy. Half the speed squared, minus mu over r. It decides if the satellite stays or leaves. And it alone gives you the size of the orbit.

## period | 7 · How long is one round?

[period.1 | normal | Vallado §1.3.5, p. 30, Eq. (1-26)]
Now we can answer a very practical question. How long does one round take? This time is called the period. It's two pi, times the square root of the semi major axis cubed, divided by mu. That's Kepler's third law.

[period.2 | normal | Vallado §1.3.5, p. 30]
Where does it come from? You've already seen the idea. The line to the satellite sweeps over the same area in every second. So if you know the area of the whole ellipse, and the area for one second, you only have to divide. That gives you the time for one round.

[period.3 | normal | Vallado §1.3.5, p. 30, Eq. (1-26)]
Look at what is not in this formula. There's no eccentricity. Only the semi major axis counts. Everything else is a constant.

[period.4 | question | -]
A question for you. You make an orbit twice as large. Does the period also become twice as long?

[period.5 | normal | -]
No, it becomes longer than that. Two cubed is eight, and the square root of eight is about two point eight. There are two reasons for this. The path is longer, and the satellite is also slower out there.

[period.6 | normal | Vallado §9.10, p. 726, Table 9-4]
Let's test the formula with the Space Station. Its semi major axis is the radius of the Earth, plus its altitude. That gives six thousand seven hundred and seventy seven kilometres. We put it in, and we get ninety two and a half minutes. In the table of real satellites, the station makes fifteen point five six rounds per day. That's also ninety two and a half minutes. So it fits.

[period.7 | normal | Vallado §1.3.5, pp. 30–31, Example 1-1]
You can also use it the other way around. Say you want a satellite that turns exactly as fast as the Earth. One turn of the Earth takes a little less than twenty four hours. You solve the formula for the semi major axis, and you get about forty two thousand kilometres. If the satellite also flies above the equator, it always stays over the same place. This is called a geostationary orbit.

[period.8 | normal | Vallado §9.10, p. 726, Table 9-4]
And Molniya? It needs just under twelve hours. But remember, near the highest point it's slow. We can compute how long it stays in the upper half of its ellipse. It's almost three quarters of the time. So it seems to hang high in the sky for hours, and then it rushes around the Earth at the bottom.

[period.9 | key | Vallado §1.3.5, p. 30, Eq. (1-26)]
So the period depends on the size of the orbit, and on nothing else. If you know the semi major axis, you know the time for one round.

## trust | 8 · Traps, and a free health check

[trust.1 | normal | -]
Before you start to compute, let's look at three mistakes that happen to almost everybody. The good news is that you can see all of them, if you stop for a moment and look at the result.

[trust.2 | normal | Vallado §1.2.1, p. 18]
The first one. Somebody tells you that a satellite flies at four hundred kilometres. You put four hundred into the formula for the period. The computer says eighty seconds for one round. Nothing in the program is wrong. But the formula wants the distance from the centre of the Earth, and you gave it the altitude. You have to add the radius of the Earth first, six thousand three hundred and seventy eight kilometres.

[trust.3 | normal | -]
The second one is the units. The number for mu that I gave you belongs to kilometres. In metres, it has nine more zeros. If you mix the two, the acceleration at seven thousand kilometres comes out as eight million, instead of eight. So write the unit next to every number. In the drills, you work with kilometres. In your code, everything is in metres.

[trust.4 | normal | -]
The third one is the missing length. People think of gravity as mu over r squared, and then they multiply that by the vector r. Now the force doesn't get weaker with the square of the distance anymore. The path on the screen still looks round and nice. But it isn't an orbit of the Earth. It's r cubed at the bottom, because the vector on top has a length.

[trust.5 | question | -]
The first two mistakes are easy to see. But what about small errors? How do you know that your simulated orbit is good enough?

[trust.6 | normal | Vallado §8.2, p. 520; §1.3.2, p. 24, Eq. (1-15); §1.3.3, p. 26, Eq. (1-20); §2.4.1, p. 98]
You already know the trick from Module two. Every numerical method makes small errors. In a picture of the orbit, you won't see them. But we have three quantities that must not change. The vector h, the eccentricity vector, and the energy. So you compute them at every step. If they move, that's the error of your computation, and it costs you only a few extra lines.

[trust.7 | question | -]
How small does the error have to be? Let's say your energy is wrong by one part in a million. Is that good?

[trust.8 | normal | Vallado §1.3.3, p. 27, Eq. (1-21); §1.3.5, p. 30, Eq. (1-26)]
It sounds very good. For the Space Station, the size of the orbit is then wrong by only seven metres. And the period is wrong by eight thousandths of a second. But the station makes more than fifteen rounds per day, and with each round, the error adds up. After one day, your station is in the wrong place by one kilometre.

[trust.9 | normal | -]
So an error of seven metres in the size becomes one kilometre along the path, in a single day. And it keeps growing. That's why people who work with orbits always tell you three things together with a result. The method, the tolerance, and how much the constants moved.

[trust.10 | normal | Vallado §9.6.1, p. 660]
And there's a second reason why these three quantities matter. In the real world, there are more forces than just the pull towards the centre. Then these constants do begin to change, slowly. The arrow to the lowest point, for example, turns, because the Earth is not perfectly round. In Module four, we'll use exactly that to see what the other forces do.

[trust.11 | key | -]
So the three constants do two jobs. They describe the orbit, and they watch over your simulation. Measure them every time.

## recap | The whole story in two minutes

[recap.1 | normal | -]
Let's walk through it once more. The station doesn't stay up because gravity is missing. It falls all the time, and it's so fast to the side that it always misses the Earth.

[recap.2 | normal | Vallado §1.3, p. 23, Eq. (1-14)]
One equation describes this. The acceleration is minus mu over r cubed, times r. It points to the centre, and it gets weaker with the square of the distance.

[recap.3 | normal | Vallado §1.3.2, p. 24; §2.4.1, p. 98; §1.3.3, pp. 26–27]
And in this motion, three things never change. The vector h gives you the plane of the orbit. The eccentricity vector points to the lowest point, and its length is the shape. And the energy gives you the size.

[recap.4 | normal | Vallado §1.3.5, p. 30, Eq. (1-26)]
From the size follows the period, with Kepler's third law. And if you simulate the orbit, the same three quantities show you how good your simulation is.

[recap.5 | normal | -]
Now it's your turn. In derivation D one, you combine the two formulas for the energy. In D two, you connect the shape of the orbit with its energy and its angular momentum. Then you write your first functions for orbits. And you let a satellite fly for a whole day, and watch its energy. Before you run that, make a sketch of the curve that you expect.

[recap.6 | normal | -]
One question is still open. If somebody calls you and wants to tell you an orbit, they won't read out six coordinates that change every second. They'll give you six other numbers, and five of them don't change at all. You know two of them already. In the next lecture, we'll find the others. See you there.
