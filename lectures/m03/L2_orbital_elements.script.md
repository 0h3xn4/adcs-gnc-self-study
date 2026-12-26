# m03.L2 Classical orbital elements

## open | Where exactly is it?

[open.1 | normal | -]
Imagine that a friend works in a control centre. You call them, and you ask where their satellite is right now. They look at the screen, and they read out six numbers. Three for the position, and three for the velocity. You write everything down. And when you're done, all six numbers are already wrong.

[open.2 | normal | -]
Of course they are. A satellite in a low orbit flies more than seven kilometres every second. In the time that you need to write down one line, it's somewhere else, and it flies in another direction.

[open.3 | normal | Vallado §2.4.2, pp. 105–107]
But there's another way. In Vallado's book, there's a data set from the American military for a real satellite. It has two lines, and most of it is about the orbit. Anybody can download such data, and use it later. So it has to say something about the orbit that doesn't change all the time.

[open.4 | question | -]
What could you say about an orbit that stays true, although the satellite never stops moving?

[open.5 | normal | Vallado §1.3, pp. 23–30]
You already know a part of the answer. In the last lecture, we found three things that never change. The vector h, which gives the plane. The eccentricity vector, which points to the lowest point. And the energy, which gives the size.

[open.6 | normal | -]
In this lecture, we turn these constants into five simple numbers that describe the orbit, and a sixth one that says where the satellite is. They're called the classical orbital elements. Everybody who works with orbits uses them, and you'll see them again in every module from now on.

[open.7 | normal | -]
You need three things from before. The two vectors h and e from the last lecture. The dot product, which gives you the angle between two vectors. And from Module one, the elementary rotations, one turn about one axis.

[open.8 | key | -]
By the end, you will be able to do three things. Explain each of the six elements with a picture. Compute them from position and velocity, and go back again. And say what to do with a circle, or with an orbit above the equator, where some of these numbers don't exist.

## six | 1 · Two ways to describe the same orbit

[six.1 | normal | Vallado §2.4, p. 95]
Let's compare the two ways. The first one is the state. Three coordinates for the position, and three for the velocity. Together, six numbers. If you know them, you know everything, because the equation of motion does the rest.

[six.2 | normal | -]
A computer loves this. But try to read it. Here is a satellite with the position minus six thousand seven hundred, one thousand three hundred, and seven thousand eight hundred kilometres. Is its orbit round, or long and thin? Does it fly over the poles, or does it stay close to the equator? You can't see it. The information is in there, but it's hidden.

[six.3 | normal | Vallado §2.5, p. 112]
That's a real problem. Measurements usually give you position and velocity. But a person who has to make a decision wants to know what kind of orbit it is.

[six.4 | normal | -]
Now think about how you would describe an orbit with your hands. You'd show how big it is. You'd show if it's round or long. You'd hold one hand flat and tilt it, to show how the plane lies in space. And then you'd point with a finger, and say, right now it's here.

[six.5 | normal | Vallado §2.4.1, pp. 95–100, Fig. 2-16]
That's exactly what the six elements do. Two numbers for the size and the shape. Three angles for how the orbit lies in space. And one angle for the place of the satellite.

[six.6 | normal | Vallado §2.3.1, p. 80]
And now comes the best part. As long as only the round Earth pulls, five of these six numbers never change. Only the last one moves. So your friend could give you five numbers, and they would still be right tomorrow.

[six.7 | question | -]
Six numbers here, and six numbers there. Is that an accident?

[six.8 | normal | Vallado §2.4, p. 95]
No. It's the same information, so it needs the same number of numbers. You can always go from one to the other, and back. We'll do both today.

[six.9 | key | Vallado §2.4, p. 95; §2.3.1, p. 80]
So the state is made for the computer, and the elements are made for people. Both have six numbers. But in the elements, five stand still, and only one moves.

## frame | 2 · Where do we start to measure?

[frame.1 | normal | Vallado §1.2.1, pp. 13–14]
Two of the six are old friends. The semi major axis is the size. The eccentricity is the shape. For those two, it doesn't matter how the orbit lies in space.

[frame.2 | normal | -]
But for the angles, we need something to measure from. If I say, turn by thirty degrees, you have to ask, thirty degrees from where? So we need a plane and a direction that everybody agrees on.

[frame.3 | normal | Vallado §3.3.2, p. 151]
For the plane, we take the equator. It cuts the Earth in the middle, and we imagine that it goes on and on into space. At a right angle to it stands the axis of the Earth. We call this the z axis. It goes through the North Pole.

[frame.4 | normal | -]
Now we need a direction in the plane of the equator. We could take the line to Greenwich, as on a map. But Greenwich turns with the Earth, once per day. The orbit doesn't. We need a direction that stands still.

[frame.5 | normal | Vallado §3.2.1, pp. 146–147, Fig. 3-7; §3.3.2, p. 151]
People have chosen this one for a very long time. Once a year, around the twenty first of March, the Sun crosses the equator on its way to the north. It's the first day of spring. The direction from the Earth to the Sun at that moment is called the vernal equinox. And that's our x axis.

[frame.6 | normal | Vallado §3.3.2, p. 151]
The y axis also lies in the equator, ninety degrees further to the east. Now we have a complete frame. Its origin is in the centre of the Earth, but it doesn't turn with the Earth. In this course, it's called E C I. That stands for Earth centred inertial.

[frame.7 | normal | -]
Strictly speaking, the axis of the Earth and the vernal equinox move a little, very slowly. We leave that for lesson four. For now, this frame stands still.

[frame.8 | key | Vallado §3.3.2, p. 151]
So we measure from the equator, and from the vernal equinox. The z axis goes through the North Pole, the x axis points to the vernal equinox, and the frame doesn't turn with the Earth.

## plane | 3 · Two angles for the plane

[plane.1 | normal | -]
Take a flat plate, and put it through the centre of a globe, right along the equator. This is our start position. Now we want to bring this plate into any position that we like. And for that, we need only two angles.

[plane.2 | normal | Vallado §2.4.1, p. 99]
The first angle is the tilt. We lift the plate on one side. The angle between the plate and the equator is called the inclination. Its symbol is i.

[plane.3 | normal | Vallado §2.4.1, p. 99]
With an inclination of zero, the satellite always flies above the equator. With ninety degrees, it goes over both poles. And the Space Station has about fifty two degrees. So it never gets farther north than about fifty two degrees of latitude.

[plane.4 | question | Vallado §2.4.1, p. 99]
Can the inclination also be larger than ninety degrees? What would that mean?

[plane.5 | normal | Vallado §2.4.1, p. 99]
Yes, it can. The inclination is the angle between the z axis and the vector h. And h knows in which direction the satellite runs around. If the inclination is larger than ninety degrees, h points to the south, and the satellite flies against the rotation of the Earth. This is called retrograde. The largest possible value is one hundred eighty degrees. Then the satellite is above the equator again, but it flies backwards.

[plane.6 | normal | Vallado §2.4.1, p. 99]
Now the second angle. A tilted plate cuts the equator in a line. The satellite crosses the equator at two points on this line. Once on its way to the north, and once on its way to the south. The point where it goes north has a name. It's the ascending node.

[plane.7 | normal | Vallado §2.4.1, p. 99]
We measure the angle from the x axis to the ascending node, along the equator, to the east. It has a very long name, the right ascension of the ascending node. People say R A A N, or simply the node. Its symbol is a capital omega.

[plane.8 | normal | -]
You can see what this angle does. The tilt of the plate stays the same. But the plate turns around the axis of the Earth, like a coin that wobbles on a table, just before it lies flat.

[plane.9 | normal | Vallado §2.4.1, p. 99, Eq. (2-83)]
How do we find the node with vectors? The node lies in the equator, so it's perpendicular to z. And it lies in the plane of the orbit, so it's perpendicular to h. And a vector that is perpendicular to two others, that's a cross product. So the node vector is z cross h.

[plane.10 | normal | Vallado §2.4.1, p. 99, Eqs. (2-82) and (2-84)]
The angles then follow from dot products. The cosine of the inclination is the z component of h, divided by the length of h. And the cosine of omega is the x component of the node vector, divided by its length.

[plane.11 | key | Vallado §2.4.1, p. 99]
So two angles fix the plane. The inclination tilts it against the equator. And omega turns it around the axis of the Earth, and tells you where the satellite crosses the equator to the north.

## inside | 4 · Two angles inside the plane

[inside.1 | normal | -]
Now the plate is in its place. On this plate, we draw the ellipse, with the Earth in one focus. We know its size and its shape. But we can still turn the ellipse on the plate, like a record on a record player. So we need one more angle.

[inside.2 | normal | Vallado §2.4.1, p. 100]
We start at the ascending node, and we go along with the satellite, until we reach the lowest point. This angle is called the argument of periapsis. Its symbol is a small omega.

[inside.3 | normal | Vallado §2.4.1, p. 100, Eq. (2-85)]
And we already have the two vectors for it. The node vector points to the node. The eccentricity vector points to the lowest point. So the cosine of small omega is the dot product of these two, divided by both lengths.

[inside.4 | question | -]
What does it mean if small omega is ninety degrees? Where on the Earth is the satellite when it's at its lowest point?

[inside.5 | normal | -]
It has just crossed the equator to the north, and then it has gone a quarter of the way around. So it's at the northernmost place of its orbit. With small omega, you decide above which part of the Earth the satellite is low and fast, and above which part it's high and slow.

[inside.6 | normal | Vallado §2.4.1, p. 100, Eq. (2-86)]
And the last one, you know from the last lecture. The true anomaly, nu. It's the angle from the lowest point to the satellite. Its cosine is the dot product of the eccentricity vector and the position, divided by both lengths.

[inside.7 | normal | Vallado §2.4.1, pp. 95–100, Fig. 2-16]
Let's put it all together, step by step. The semi major axis gives the size. The eccentricity gives the shape. The inclination tilts the plane. Capital omega turns the plane around the axis of the Earth. Small omega turns the ellipse inside the plane. And nu puts the satellite in its place.

[inside.8 | normal | Vallado §2.3.1, p. 80; §9.2, p. 615]
And now let the satellite fly. Look at the numbers for position and velocity. All six are running. And now look at the elements. Five of them stand still, and only nu is counting. In the real world, the other forces move the five as well, but very slowly. That's why they're so useful for all the work in Module four.

[inside.9 | key | Vallado §2.4.1, pp. 95–100; §2.3.1, p. 80]
So we have six elements. Two for size and shape, two for the plane, one for the direction of the ellipse inside the plane, and one for the satellite. Only the last one changes.

## back | 5 · From the state to the elements

[back.1 | normal | -]
Now we do it with real numbers. We take the satellite that we couldn't read before. Its position is minus six thousand seven hundred and thirty two, one thousand two hundred and ninety five, and seven thousand seven hundred and seventy three kilometres. And the velocity stands here next to it.

[back.2 | normal | Vallado §2.5, pp. 112–113]
The first step is always the same. We compute three helper vectors. The vector h, which is r cross v. The node vector n, which is z cross h. And the eccentricity vector e, with the recipe from the last lecture.

[back.3 | normal | -]
Everything else hangs on these three. H knows the plane. N knows the node. And e knows the lowest point and the shape. You don't need any new information.

[back.4 | normal | Vallado §2.5, p. 114, Algorithm 9]
Second step, the size and the shape. From speed and distance, we get the energy. It's minus sixteen point six. And the semi major axis is minus mu, divided by twice the energy. That's twelve thousand kilometres. The eccentricity is the length of the vector e. That's zero point two five. So now we know that this orbit is a slightly long ellipse.

[back.5 | normal | Vallado §2.5, p. 114, Algorithm 9]
Third step, the inclination. The z component of h is thirty three thousand five hundred. The length of h is sixty seven thousand. That's exactly one half. The angle with the cosine one half is sixty degrees. So this satellite flies far to the north and to the south.

[back.6 | normal | Vallado §2.5, p. 114, Algorithm 9]
Fourth step, the node. The x component of n, divided by its length, is zero point eight six six. That gives thirty degrees.

[back.7 | normal | Vallado §2.5, p. 114, Algorithm 9]
Fifth step, small omega and nu. The angle between n and e is fifty degrees. And the angle between e and the position is seventy degrees.

[back.8 | normal | -]
And that's it. Compare the two. Before, we had six numbers that nobody could read. Now we have an ellipse of twelve thousand kilometres, a little bit long, tilted by sixty degrees, and the satellite has already passed its lowest point. It's the same information, but now you can see the orbit.

[back.9 | key | Vallado §2.5, pp. 112–114]
So the recipe has two parts. First the three helper vectors, h, n and e. Then the energy, one length, and four angles. Each angle is a dot product between two vectors that you already have.

## trap | 6 · The trap in the arc cosine

[trap.1 | normal | -]
In our example, everything worked the first time. But I have to admit something. I chose the numbers so that it works. With another satellite, the same recipe can give you a wrong place, and the program doesn't tell you.

[trap.2 | question | -]
Here's a small experiment. The cosine of an angle is zero point three four. What is the angle?

[trap.3 | normal | -]
Your calculator says seventy degrees. But two hundred and ninety degrees has exactly the same cosine. The calculator only gives you one of the two answers, and it doesn't warn you.

[trap.4 | normal | -]
Now look at the orbit. At seventy degrees, the satellite is here. At two hundred and ninety degrees, it's on the other side. The distance from the Earth is the same, and the angle to the lowest point looks the same. The two places are mirror images of each other. But they're more than nineteen thousand kilometres apart.

[trap.5 | normal | Vallado §2.4.1, pp. 99–100]
The reason is that the arc cosine only knows angles from zero to one hundred eighty degrees. For the inclination, that's enough, because the inclination never gets larger. But the node, small omega and nu go all the way around, up to three hundred sixty degrees. For these three, the arc cosine only sees one half of the circle.

[trap.6 | normal | Vallado §2.4.1, pp. 99–100; §2.5, p. 114]
So after each of these three angles, you need one more check. One simple question that is answered with plus or minus. It tells you in which half of the circle you are. If you're in the other half, the right angle is three hundred sixty degrees minus the result. This is called a quadrant check.

[trap.7 | normal | -]
Which question it is, that's your exercise, and it's a really nice one. For each of the three angles, look for something that has one sign in the first half of the circle, and the other sign in the second half. You have all the vectors on your sheet of paper.

[trap.8 | normal | -]
There's a second trap, and it's much harder to see. It's about the inclination, of all things. Take a satellite that flies almost exactly above the equator. The inclination is only one millionth of a radian. Now compute its cosine.

[trap.9 | normal | -]
The cosine is almost exactly one. The difference comes only in the thirteenth digit after the point. But the computer has room for about sixteen digits. So only three or four digits are left that know anything about your angle. If you go back with the arc cosine, the angle is wrong in the fifth digit. The formula is right, but the numbers are lost.

[trap.10 | normal | Vallado §2.4.1, p. 101]
And that's not an exotic case. Many satellites are very close to the equator, for example all geostationary ones. In the lesson, there's a small piece of code that shows you this loss. And then you look for a better formula, one that doesn't lose the digits.

[trap.11 | key | Vallado §2.4.1, pp. 99–100]
So the arc cosine gives you only half of the circle. For the inclination, that's enough. The other three angles need a quadrant check. And near zero, the cosine loses digits.

## there | 7 · From the elements to the state

[there.1 | normal | Vallado §2.6, p. 116]
Now we go the other way. You have the six elements, and you want the position and the velocity, for example to start a simulation. You could try to do it in one step. But it's much easier with a small trick.

[there.2 | question | -]
In which frame would this problem be as simple as possible?

[there.3 | normal | Vallado §3.3.3, p. 155]
In a frame that lies in the orbit itself. The first axis, p, points to the lowest point. The third axis, w, stands on the plane, along the vector h. And the second axis, q, completes it, ninety degrees further in the direction of the motion. This is called the perifocal frame, and people often simply say P Q W.

[there.4 | normal | Vallado §2.6, p. 116, Eq. (2-104)]
In this frame, the orbit is flat, and it always looks the same. The distance r comes from the equation for the ellipse. The first component is r times the cosine of nu. The second one is r times the sine of nu. And the third one is always zero, because the satellite never leaves its plane.

[there.5 | normal | Vallado §2.6, p. 117, Eq. (2-106)]
The velocity is just as short. In front is the square root of mu over p. Then comes minus the sine of nu, then e plus the cosine of nu, and again zero.

[there.6 | normal | Vallado §2.6, p. 117, Eq. (2-106)]
Let's test it at one place. At the lowest point, nu is zero. The sine is zero, so there's no speed along p, towards the Earth or away from it. And the cosine is one, so all of the speed points along q. The satellite flies exactly sideways. And that's what we expect at the lowest point.

[there.7 | normal | -]
Now we only have to turn this result into the E C I frame. And this is where Module one comes back. We go from one frame to the other with three simple turns, and each one has one of our three angles.

[there.8 | normal | Vallado §2.6, pp. 118–119; §3.4.1, p. 162, Eq. (3-15)]
We begin in the E C I frame. First, we turn about z, by capital omega. Now the first axis points to the node. Then we turn about this new first axis, by the inclination. Now the frame lies in the plane of the orbit. And then we turn about the third axis, by small omega. Now the first axis points to the lowest point, and we've arrived.

[there.9 | normal | Vallado §2.6, pp. 118–119]
About the third axis, about the first axis, about the third axis. That's a three one three sequence, like the Euler angles in Module one. How you write these three matrices next to each other, in the right order, you'll work out in the lesson. You know what to watch out for.

[there.10 | normal | -]
This matrix goes from E C I into the plane. But we want to go the other way, from the plane into E C I. That costs nothing. The inverse of a rotation matrix is its transpose.

[there.11 | normal | Vallado §2.6, p. 118]
And there's a wonderful test. Take any position and velocity. Compute the elements, and then go back again. You must get the same six numbers that you started with. If one of your quadrant checks is wrong, you see it at once.

[there.12 | key | Vallado §2.6, pp. 116–119]
So the way back has two steps. First, position and velocity in the perifocal frame, where they are simple. Then three turns, with capital omega, the inclination, and small omega.

## none | 8 · When an angle doesn't exist

[none.1 | normal | Vallado §2.4.1, p. 101]
One question is left, and it has crashed many programs. We measure two of our angles from the lowest point. But what if there is no lowest point?

[none.2 | normal | Vallado §2.4.1, p. 100 and p. 102, Eqs. (2-89) and (2-90)]
That's the case for a circle. Every point has the same distance. The eccentricity vector has the length zero, and it points nowhere. So small omega doesn't exist, and nu doesn't exist. But the satellite is still somewhere. So we measure from the node directly to the satellite. This angle is called the argument of latitude, and its symbol is u. It's small omega plus nu, in one piece.

[none.3 | normal | Vallado §2.4.1, p. 99 and p. 101, Eq. (2-87)]
Second case, an orbit exactly above the equator. The plate lies flat, and it doesn't cut the equator in a line anymore. So there's no node. Capital omega doesn't exist, and small omega, which starts at the node, doesn't exist either. Here, we measure from the x axis directly to the lowest point. That's the true longitude of periapsis.

[none.4 | normal | Vallado §2.4.1, p. 103, Eq. (2-92)]
And the third case is both at once. A circle above the equator. No node, and no lowest point. Then there's only one angle left, from the x axis to the satellite. That's the true longitude.

[none.5 | normal | Vallado §2.6, pp. 117–118, Eqs. (2-105) and (2-107)]
In the program, we do this in a very simple way. An angle that doesn't exist is set to zero. And the combined angle goes into the free place. Then the way back works with the same formulas, and nobody has to write an extra case for it.

[none.6 | question | Vallado §2.4.1, p. 101]
You could say, a perfect circle doesn't exist in reality. So why should we care?

[none.7 | normal | Vallado §2.4.1, p. 98, footnote]
Because the trouble begins before you arrive at zero. Take an orbit of seven thousand kilometres that is almost a circle, with an eccentricity of one millionth. The highest and the lowest point differ by only fourteen metres. Small omega is thirty degrees, and nu is one hundred and ten degrees.

[none.8 | normal | -]
Now we give the satellite a tiny push. One centimetre per second. That's more than a hundred times slower than you walk. And small omega jumps from thirty degrees to one hundred and eighteen degrees. Did the orbit change? Not really. But the lowest point has moved by almost a quarter of a circle.

[none.9 | normal | Vallado §2.4.1, p. 102, Eq. (2-90)]
At the same time, nu jumped back by the same amount, from one hundred and ten to twenty two degrees. And their sum, the argument of latitude, is still one hundred and forty degrees, as before. So each of the two angles alone is worth nothing here. But the sum is solid.

[none.10 | normal | Vallado §2.4.1, p. 98, footnote; §2.4.3, p. 108]
So near a circle, don't trust the single angles. Trust the sum. And if you need numbers that behave well everywhere, there are other sets of elements. One of them is called the equinoctial elements. Or you simply stay with position and velocity, which never have this problem.

[none.11 | key | Vallado §2.4.1, pp. 98–103]
So without a lowest point, or without a node, some angles don't exist. You set them to zero, and you use the combined angle. And near a circle, only the sum of the angles is reliable.

## recap | The whole story in two minutes

[recap.1 | normal | -]
Let's walk through it once more. Position and velocity are six numbers that all change, and that nobody can read. The orbital elements are six numbers with a meaning, and only one of them changes.

[recap.2 | normal | Vallado §2.4.1, pp. 95–100]
The semi major axis and the eccentricity are the size and the shape. The inclination and capital omega put the plane into space. Small omega turns the ellipse inside the plane. And nu says where the satellite is.

[recap.3 | normal | Vallado §2.5, pp. 112–114]
To get them, you compute three vectors. The vector h, the vector n, and the vector e. Then all the angles are dot products. But the arc cosine only knows half of the circle, so three of the angles need a quadrant check.

[recap.4 | normal | Vallado §2.6, pp. 116–119]
To go back, you write position and velocity in the frame of the orbit, where they're simple. Then you turn three times. And for circles, and for orbits above the equator, you use the combined angles.

[recap.5 | normal | -]
Now it's your turn. In derivation D three, you find out how fast the distance changes. In D four, you find the angle between the velocity and the horizon. And in the workspace, you write both directions, from the state to the elements and back. This one is worth the time. You'll use it in almost every project of this course.

[recap.6 | normal | -]
One thing is still missing. Five numbers stand still, and nu moves. But how does it move? If you know where the satellite is now, where will it be in one hour? It sounds like a small question. But Kepler himself didn't find a formula for it, and nobody has found a simple one since. In the next lecture, we'll see what people do instead. See you there.
