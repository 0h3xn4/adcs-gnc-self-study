# m04.L4 TLEs, SGP4 and ground tracks

## open | Two satellites meet

[open.1 | normal | Levit & Marshall 2010, §1, p. 2]
At the beginning of two thousand and nine, two satellites crashed into each other in space. One was called Iridium thirty three. The other one was Cosmos twenty two fifty one. It was the first time that anybody recorded such a crash between two whole satellites.

[open.2 | normal | -]
Now imagine that you're responsible for one satellite. You know very well where yours is. But there are thousands of others up there, and also old rockets and broken pieces. How do you find out if one of them comes too close?

[open.3 | normal | Levit & Marshall 2010, §1, p. 2]
You can't ask them. A broken piece doesn't answer. For most of these objects, there's only one source that's open to you. It's two lines of text for each of them.

[open.4 | normal | Levit & Marshall 2010, §2, p. 3]
The European Space Agency did exactly this for two of its satellites, E R S two and Envisat. They used these two lines for a first look at everything that came near.

[open.5 | question | -]
So today, we open such a pair of lines. What's written in them? How do you turn them into a place in space? And how far can you trust that place?

[open.6 | normal | -]
You need three things from before. The six orbital elements, and the angle of the Earth, theta. Both come from Module three. And from this module, the two forces that slowly change an orbit, the belt of the Earth and the air.

[open.7 | key | -]
By the end, you will be able to do three things. Read the two lines and check them. Turn them into a position, in the right frame and with an honest error. And say where the satellite passes over the ground, and how high it stands in your sky.

## card | 1 · A message from the age of punch cards

[card.1 | normal | sgp4 2.27 documentation, Usage]
Here they are. These two lines belong to the International Space Station, on one day in December twenty nineteen. It looks as if somebody fell asleep on the keyboard.

[card.2 | normal | Vallado §2.4.2, p. 105]
It's called a two line element set. People just say T L E. Element, because it contains orbital elements, the ones that you know. And two line, well, you can see that.

[card.3 | normal | Acciarini et al. 2024, §1, p. 2]
They come from the United States Space Force. It follows the objects in space with its sensors, and it puts these lines on a public website.

[card.4 | question | -]
But why does it look so terrible? There are no names, no units, and not even a decimal point where you need one.

[card.5 | normal | sgp4 2.27 documentation, Double-checking your TLE lines]
The answer is history. This format comes from the time of punch cards. A computer didn't read a file. It read a piece of cardboard with holes in it, and each letter had its own column on the card.

[card.6 | normal | Acciarini et al. 2024, §1, p. 2]
So each line has a fixed length, sixty nine characters. Every space on the card was worth something. So people left out everything that the reader could know without being told.

[card.7 | normal | sgp4/io.py, twoline2rv]
And this gives you the most important rule for reading a T L E. You don't look for spaces or commas. You count columns. The inclination is in the columns nine to sixteen of line two, and nowhere else.

[card.8 | normal | sgp4 2.27 documentation, Double-checking your TLE lines]
Here's how it goes wrong. You copy the lines from an email, and the email program turns two spaces into one. For your eyes, it's almost the same. But now everything behind it has moved by one column, and the program reads the wrong digits. Here, the node is suddenly at eleven degrees, and not at two hundred and eleven.

[card.9 | normal | Vallado §2.4.2, p. 107, Fig. 2-19]
Let's begin with the names. Both lines start with their own number, one and two. Then comes the number of the object in the catalogue. For the space station, it's twenty five thousand five hundred and forty four. It has to be the same in both lines.

[card.10 | normal | Vallado §2.4.2, p. 107, Fig. 2-19]
And in line one, there's a second name. Ninety eight, sixty seven, A. That means the year nineteen ninety eight, launch number sixty seven of that year, piece A.

[card.11 | normal | sgp4 2.27 documentation, Using OMM elements instead of TLE]
By the way, this number has only five places. And there are now so many objects that the numbers are running out. So a new format is on its way. But the content is the same, and what you learn today stays useful.

[card.12 | key | sgp4/io.py, twoline2rv]
So a T L E describes one object in two lines of sixty nine characters. The meaning of a digit comes from its column. So you count columns, and you never split the line at its spaces.

## orbit | 2 · The orbit in line two

[orbit.1 | normal | Vallado §2.4.2, p. 107, Fig. 2-19]
Now line two. This is the orbit. And if you think back to Module three, you already know every one of these numbers.

[orbit.2 | normal | Vallado §2.4.2, pp. 106–107, Fig. 2-19]
Number one is the angle of inclination. It's fifty one point six degrees. So the orbit is tilted against the equator by a bit more than half a right angle.

[orbit.3 | normal | Vallado §2.4.2, pp. 106–107, Fig. 2-19]
The second one is the right ascension of the node, two hundred and eleven degrees. That's the direction in which the station crosses the equator toward the north.

[orbit.4 | question | Vallado §2.4.2, p. 107, Fig. 2-19]
The third one is the eccentricity. And here we see zero, zero, zero, seven, four, one, seven. That's seven thousand four hundred and seventeen. Can an ellipse have such an eccentricity?

[orbit.5 | normal | Vallado §2.4.2, p. 107, Fig. 2-19]
No. For an ellipse, it's always below one. And everybody knows that. So on the card, they saved the zero and the point. You have to put them back in front. Then it's zero point zero zero zero seven. It's almost a circle.

[orbit.6 | normal | Vallado §2.4.2, pp. 106–107, Fig. 2-19]
Then comes the argument of perigee, the place of the lowest point in the orbit. And after that, the mean anomaly. That's the steady clock hand from Kepler's equation. It says how far the station has come.

[orbit.7 | question | -]
So we have five numbers for the shape, the direction and the place. One is missing. Which one?

[orbit.8 | normal | Vallado §2.4.2, p. 106, Eq. (2-97)]
It's the size. But you won't find a semi major axis here. In its place, there's the mean motion, fifteen point five. That's the number of turns in one day.

[orbit.9 | normal | -]
And that makes sense. Somebody who watches from the ground can't measure the size of an orbit with a ruler. But they can count turns for days, and that gives a very exact number. And with Kepler's third law, you get from one to the other. You do that yourself in the drill.

[orbit.10 | normal | -]
Let's check if the number can be right. A day has one thousand four hundred and forty minutes. Divide that by fifteen and a half, and you get about ninety three minutes for one turn. That's just what we know from a low orbit.

[orbit.11 | normal | -]
And how exact is all this? The last digit of an angle is one ten thousandth of a degree. At the distance of the station, that's about twelve metres. So the format itself is quite sharp. Please remember this number. We'll need it when we talk about the real error.

[orbit.12 | key | Vallado §2.4.2, pp. 106–107, Eq. (2-97), Fig. 2-19]
So line two is the orbit. Three angles for the direction, the eccentricity with a hidden point, the mean anomaly for the place, and the turns per day for the size.

## time | 3 · A time, a drag and a check

[time.1 | question | -]
Six numbers give you a place. But the station moves by more than seven kilometres in every second. So what else must you know, before these numbers mean anything?

[time.2 | normal | Vallado §2.4.2, p. 106]
You need the time. The moment for which the numbers are true is called the epoch, and it's in line one. It's written in U T C.

[time.3 | normal | sgp4/io.py, twoline2rv]
It says one nine, three four three, point six nine. The first two digits are the year. And two digits are never enough, so there's a rule. From fifty seven to ninety nine, it's nineteen hundred. From zero to fifty six, it's two thousand.

[time.4 | normal | -]
Why fifty seven? Because Sputnik flew in nineteen fifty seven. Before that, there was nothing to catalogue. So here, we have the year twenty nineteen.

[time.5 | normal | sgp4/io.py, twoline2rv]
The rest is the day of the year, with a fraction. Day three hundred and forty three is the ninth of December. And point six nine of a day is a bit more than sixteen and a half hours. So it's sixteen thirty eight, U T C.

[time.6 | normal | -]
And here's a trap. The count begins with one, not with zero. Day one point zero is the first of January at midnight. So if you want to know how much time has passed since New Year, you have to take one day away. If you forget it, the station is wrong by a whole day.

[time.7 | normal | Vallado §2.4.2, p. 106, Eq. (2-97)]
Then there's a number for the air. It's called B star. In the last lecture, we had B, the ballistic coefficient. A large B meant a heavy satellite with a small front. B star is the other way round. A large B star means a lot of drag.

[time.8 | normal | Vallado §2.4.2, p. 107, Fig. 2-19]
And it's written in the strangest way of all. Three eight seven nine two, minus four. That's not a subtraction. The hidden point stands in front again, and the minus four is a power of ten. So it's zero point three eight, times ten to the minus four, for each radius of the Earth.

[time.9 | question | Vallado §2.4.2, p. 106]
Now look at this. In some T L Es, the B star is negative. Does it mean that the air pushes the satellite forward?

[time.10 | normal | Vallado §2.4.2, p. 106; Acciarini et al. 2024, §1, p. 2]
No, of course not. B star isn't measured on the satellite. It's a free number in a calculation. It's turned until the orbit fits to the observations. So it also takes in other errors, for example the light of the Sun, or a small push from an engine. And then it can even become negative.

[time.11 | normal | sgp4/io.py, compute_checksum]
And at the end of both lines, there's one more digit. It says nothing about the satellite. It's a check. You add up all the digits before it, and each minus sign counts as one. Of this sum, you only keep the last digit. And that must be the one at the end of the line.

[time.12 | normal | -]
What does it protect you from? If one digit was read wrong, the sum doesn't fit any more, and you know that something happened. But if two digits have changed places, the sum stays the same. So a right sum is a good sign, but it's not a proof.

[time.13 | key | Vallado §2.4.2, pp. 106–107; sgp4/io.py, compute_checksum]
So line one gives you the epoch, as a year and a day that starts with one. It gives you B star, a number for the drag that can also hide other errors. And the last digit of each line is a check.

## mean | 4 · The numbers are not what they seem

[mean.1 | normal | -]
Now we've got six elements and a time. From Module three, you have a program that turns six elements into a position. So let's just put them in and look.

[mean.2 | normal | -]
You get a position. It looks good. The height looks right, and so does the speed. But when you compare it with the right answer, it's wrong by more than seven and a half kilometres. And this isn't after a week. It's at the very first moment.

[mean.3 | question | -]
How can that be? We've read every digit correctly. And the format is exact to about twelve metres.

[mean.4 | normal | -]
Think of the tide at the sea. Somebody asks you how high the water is. You can say how high it is right now, with this wave under your feet. Or you can say how high it is on average, without the waves. Both are true. But they're not the same number.

[mean.5 | normal | -]
With orbits, it's just like that. In lecture two, we saw that the belt of the Earth pulls on the satellite, and so the size of the orbit goes up and down, twice in each turn. Here's the swing for our station. It's twelve kilometres.

[mean.6 | normal | Vallado §9.7.2, pp. 692–693]
The value of this moment, with all the waves, is called osculating. The value without the waves is called mean. And the two differ by the short waves, and by some long ones.

[mean.7 | normal | Vallado §2.4.2, p. 106]
And in a T L E, all the values are mean values. Nobody writes it on the lines. You simply have to know it.

[mean.8 | normal | -]
So your program from Module three made an honest mistake. It took the calm sea level for the water of this moment. And that's where the error of more than seven kilometres comes from.

[mean.9 | question | -]
But why would anybody publish averages? Wouldn't it be better to publish the real position?

[mean.10 | normal | -]
Not for this purpose. A mean orbit is simple. It changes slowly and evenly, a bit of node, a bit of perigee. You can carry it forward by days with a short formula. The real values shake up and down all the time. To carry them forward, you need a big program with all the forces in it.

[mean.11 | normal | Vallado §9.7.4, p. 698]
But then somebody has to put the waves back on. And now comes the catch. There's not only one way to take an average. Each theory leaves out its own waves. So the mean values of one theory don't fit to another one.

[mean.12 | normal | Acciarini et al. 2024, §1, p. 2]
The T L Es are made with a theory called S G P four. So they belong to S G P four, like a key belongs to its lock. With any other program, you're already wrong at the start.

[mean.13 | key | Acciarini et al. 2024, §1, p. 2; Vallado §2.4.2, p. 106]
So the elements in a T L E are mean values, not the values of the moment. Never put them into your own propagator as a start. Give them to S G P four, and take the position that comes out.

## engine | 5 · What SGP4 does

[engine.1 | normal | Vallado §9.7.4, p. 696]
S G P four stands for simplified general perturbations, number four. It comes from the nineteen seventies. And we still use it every day. So what does it do?

[engine.2 | normal | -]
Compare it with lecture one. There, we made many small steps. For tomorrow's position, you need all the steps between now and tomorrow. That's precise, but it takes time.

[engine.3 | normal | Vallado §9.7.2, pp. 692–693; Acciarini et al. 2024, §1, p. 2]
S G P four doesn't make steps. It has a formula. You put in a time, and you get the position. First, it moves the mean elements forward. The node turns, the perigee turns, and the air makes the orbit a little smaller. Then it puts the waves back on. And then you have a position and a velocity.

[engine.4 | normal | -]
So you can ask for next Tuesday at noon, and nothing before that has to be computed. That's incredibly fast. On an ordinary computer, one million positions take less than a second.

[engine.5 | normal | Vallado §9.7.4, p. 698]
But there's a price. Simplified means simplified. It only knows the belt of the Earth and a few more bulges like it. The atmosphere stands still, and it always has the same density, no matter what the Sun is doing.

[engine.6 | normal | sgp4 2.27 documentation, introduction; Acciarini et al. 2024, §1, p. 2]
Far away from the Earth, the Moon and the Sun become important. So there's a second part for orbits that take two hundred and twenty five minutes or more. The program looks at the period, and it chooses the right part by itself.

[engine.7 | normal | sgp4 2.27 documentation, Gravity]
And one more thing belongs to the lock and the key. S G P four uses an old set of numbers for the Earth, from nineteen seventy two. There are better ones today. But the T L Es were most likely made with the old ones. So if you put in the new numbers, the result usually doesn't get better. It gets worse.

[engine.8 | question | -]
So how good is the result? Let's say that you download a T L E today. How far is the satellite really from the computed place, right now and in one week? Make a guess.

[engine.9 | normal | Vallado §9.7.2, p. 692]
Right at the epoch, the best that you can expect from such a theory is about one kilometre.

[engine.10 | normal | sgp4 2.27 documentation, introduction; Levit & Marshall 2010, §3, p. 5]
And then it grows, by one to three kilometres with each day. For some satellites that are measured with lasers, people found about one and a half kilometres per day. So after a week, you may be off by ten or twenty kilometres.

[engine.11 | normal | Vallado §2.4.2, p. 107, Fig. 2-19]
And now look at the two lines once more. Is there a field that tells you how big the error is? No, there isn't. A bad T L E looks exactly like a good one. So always look at the epoch first. An old T L E is a bad T L E.

[engine.12 | normal | Levit & Marshall 2010, §1, p. 2]
Do you remember our two satellites from the beginning? With an error of kilometres, you'd get warnings all the time, and nearly all of them would be false. So a T L E is good for a first look. But nobody should fly away from another satellite only because of two T L Es.

[engine.13 | normal | -]
For many other jobs, it's more than enough. If you want to know when the station rises above your house, one kilometre doesn't matter. In one second, it flies more than seven of them.

[engine.14 | key | Vallado §9.7.2, p. 692; sgp4 2.27 documentation, introduction]
So S G P four is a formula, and it's fast. It's good to about one kilometre at the epoch, and it loses one to three kilometres with each day. The T L E itself never tells you that.

## frame | 6 · Which frame is it in?

[frame.1 | normal | sgp4 2.27 documentation, Usage]
S G P four gives you three numbers for the position, in kilometres, and three for the velocity. And by now, you know what your first question has to be. In which frame?

[frame.2 | normal | Vallado §3.7.4, p. 231; sgp4 2.27 documentation, introduction]
It's a frame with a funny name. You can read it here, it's only four letters. It has its origin in the centre of the Earth, and it doesn't turn with the Earth. So it's a cousin of our still frame, E C I.

[frame.3 | normal | Vallado §3.7.4, p. 231]
The letters stand for true equator, mean equinox. You know the two words from Module three. The axis of the Earth goes around in a slow circle, and it also nods a little. If you take both, you say true. If you take only the slow circle, you say mean.

[frame.4 | normal | Vallado §3.7.4, p. 231]
So the z axis follows the real axis of the Earth, with the nodding. And the x axis lies near the vernal equinox, but in a simplified place. It's a mix that you won't find anywhere else.

[frame.5 | normal | Vallado §3.7.4, pp. 231–233]
Why would you mix them? Because it makes the next step easy. To get to the ground, you only turn about z by the angle theta, by our Greenwich mean sidereal time. That's all. No tables, and no long chains of matrices.

[frame.6 | normal | Vallado §3.7.4, p. 233, Eq. (3-90)]
So here's the equation. The position in the frame of the ground is R three of theta, times the position in T E M E. You've built both parts already.

[frame.7 | question | -]
Now a colleague says that this T E M E is almost the same as the frame of the year two thousand. So they take the numbers as they are, and they put them into a program for J two thousand. Is that all right?

[frame.8 | normal | Vallado §3.7.4, p. 232, Table 3-6]
Not at all. The book by Vallado has an example with a satellite in April two thousand and four. In the two frames, its position differs by almost ten kilometres. And this was only four years after two thousand.

[frame.9 | normal | Vallado §3.7.4, p. 232, Table 3-6]
And with each year, it gets more, because the equinox moves on. So this small sloppiness costs you more than all the errors of S G P four at the epoch. And the program doesn't complain. All the numbers look fine.

[frame.10 | normal | Vallado §3.7.4, p. 233]
What's the clean way? First turn to the ground, with theta. From there, a tested library can bring you to any other frame.

[frame.11 | key | Vallado §3.7.4, pp. 231–233, Eq. (3-90)]
So S G P four speaks T E M E, and nothing else. One turn by theta, about the z axis, takes you to the ground. And you never treat T E M E as J two thousand.

## track | 7 · The line on the map

[track.1 | normal | Vallado §2.7, p. 120]
Now we have the satellite in the frame of the ground. Imagine a weight on a very long string. It hangs from the satellite straight down, and it draws a line on the Earth. This line is the ground track.

[track.2 | normal | Vallado §2.7, pp. 120–121]
Let's first stop the Earth. Then it's simple. The orbit is a circle in one plane, and so the track is a circle around the ball. After one turn, it meets its own beginning.

[track.3 | normal | -]
On a flat map, this circle looks like a wave. It goes up to the north, comes down, crosses the equator, and goes to the south. The satellite doesn't fly in waves. It's only the map that has cut open the ball.

[track.4 | question | -]
Now a question. The space station has an inclination of about fifty two degrees. Hamburg lies at fifty three and a half degrees north. Can the station ever be exactly above Hamburg?

[track.5 | normal | Vallado §2.7, p. 123]
No, never. The highest latitude of the track is the inclination. So the wave turns back a bit south of Hamburg. But it comes close, to about two hundred kilometres. So from there, you can still see the station very well, high in the southern sky.

[track.6 | normal | -]
So by looking at any track on a map, you can read the inclination. It's simply the height of the wave.

[track.7 | question | -]
And now let the Earth turn again. After one turn, the station crosses the equator once more, on its way to the north. Is that at the same place, or further to the east, or further to the west?

[track.8 | normal | Vallado §2.7, pp. 121–122]
Further to the west. The orbit stays where it is, among the stars. The Earth turns below it, toward the east. So your house moves away to the east, and the track lands to the west of it.

[track.9 | normal | Vallado §2.7, p. 122]
How far? The station needs almost ninety three minutes. In one hour, the Earth turns by about fifteen degrees. So in ninety three minutes, it's twenty three point three degrees.

[track.10 | normal | -]
And now we ask S G P four, with our T L E. The first crossing is at one hundred and thirty three point four degrees west, and the next one at one hundred and fifty seven. The difference is twenty three point six degrees. That's almost right. But where does the rest come from, these zero point three degrees?

[track.11 | normal | Vallado §9.6.1, p. 659]
You know it from lecture two. The orbit doesn't stay exactly where it is. The belt turns the node of the station by five degrees per day, and also to the west. The station makes fifteen and a half turns per day. Five divided by fifteen and a half is zero point three. It fits perfectly.

[track.12 | normal | -]
On the equator, this step is about two thousand six hundred kilometres. So the station flies over the Pacific, and one turn later, it's again over the Pacific, but far to the west. After about fifteen turns, it has been around the whole Earth.

[track.13 | normal | Vallado §2.7, p. 121, footnote]
And if you fly higher, one turn takes longer, and the step gets bigger. Think of the television satellite. It needs as long as the Earth for one turn. And it flies above the equator. So its track is one single point.

[track.14 | normal | -]
One small trap, when you draw it yourself. At one hundred and eighty degrees, the longitude jumps from plus to minus. If you connect all the points, you get a straight line across the whole map. It's not an orbit. It's only the edge of the paper.

[track.15 | key | Vallado §2.7, pp. 121–123]
So the ground track is the line of the points below the satellite. Its height is the inclination. And with each turn, it steps to the west, by the turn of the Earth, plus a little bit for the moving node.

## up | 8 · How high in your sky?

[up.1 | normal | -]
The line on the map is nice. But let's say that you have an antenna on the ground, and you want to talk to the station. For that, you don't ask what's below it. You ask how high it stands in your sky.

[up.2 | normal | Vallado §4.4.3, pp. 262–263]
This is called the elevation. It's an angle. If the satellite is at the horizon, it's zero. If it's straight above you, it's ninety degrees. And below zero, the Earth is in the way.

[up.3 | normal | Vallado §4.4.3, p. 262, Eq. (4-6)]
We need two arrows. The first one goes from you to the satellite. That's the position of the satellite minus the position of your antenna. Both have to be in the frame of the ground, or the difference means nothing.

[up.4 | question | -]
And the second one points straight up, from where you stand. Which direction is that? Is it the line from the centre of the Earth through your feet?

[up.5 | normal | Vallado §3.2.2, pp. 134–136, Fig. 3-3]
Almost, but not quite. The Earth is a bit flat. Up is at a right angle to the ground, and this line misses the centre of the Earth. You know its angle from Module three. It's the geodetic latitude, the one on every map.

[up.6 | normal | Vallado §3.4.4, p. 170]
The two directions differ by up to a fifth of a degree. And if you mix up the two latitudes for the place of your antenna, it stands about twenty kilometres away from where you think.

[up.7 | normal | Vallado §4.4.3, pp. 262–263]
Now take the arrow to the satellite and make it one long. Then ask how much of it points up. You get that with the dot product. And this number is the sine of the elevation.

[up.8 | normal | -]
Let's test it, before we trust it. If the satellite is straight above, all of the arrow points up. So the sine is one, and the angle is ninety degrees. If it's at the horizon, nothing of it points up. So it's zero. Good.

[up.9 | key | Vallado §4.4.3, pp. 262–263]
So the elevation is the angle of the satellite above your horizon. You need the arrow to the satellite, and the direction straight up, which is the geodetic one.

## pass | 9 · Eleven minutes over your antenna

[pass.1 | normal | -]
Now we put it all together. Our antenna stands at forty eight degrees north and eleven degrees east. That's in the south of Germany, not far from Munich. And it's the ninth of December, twenty nineteen.

[pass.2 | normal | -]
At about sixteen thirty six, the station comes up over the horizon in the west. It's still far away, more than two thousand three hundred kilometres. At this moment, it's over the Atlantic Ocean, to the west of Ireland.

[pass.3 | question | -]
Now it comes closer. It always flies with almost the same speed. So does it also climb in your sky with the same speed all the time?

[pass.4 | normal | -]
No. In the first two and a half minutes, it only climbs to thirteen degrees. In the next three minutes, it goes up to fifty two. It's like a car on a country road. From far away, it hardly seems to move. And then it rushes past you.

[pass.5 | normal | -]
At the highest point, it's five hundred and twenty kilometres away. Then it goes down again, on the other side. And after less than eleven minutes, it's gone.

[pass.6 | normal | -]
So that's a whole pass. Less than eleven minutes, and this was one of the good ones. In this time, you have to say everything that you want to say.

[pass.7 | normal | Vallado §4.2.1, p. 247]
And you can't even use all of it. Near the horizon, the radio signal goes through a lot of air. The air slows it down a little, and that's hard to compute exactly. And there are trees and houses. So most antennas only start at some elevation, for example at fifteen degrees. This limit is called the elevation mask.

[pass.8 | question | -]
Let's put a mask of fifteen degrees into our picture. How much is left of our eleven minutes? Take a guess.

[pass.9 | normal | -]
About five minutes. It's less than half. During most of the pass, the satellite is low in the sky, and that's just the part that you've cut off.

[pass.10 | normal | -]
And how often does it come back? Here are twenty four hours for our antenna. There are seven passes. But they don't come evenly. After the first two, there's nothing for about fifteen hours. And then, there are five in a row, one after each turn.

[pass.11 | normal | -]
Why is that? Because the Earth carries your antenna around. For some hours, it's below the band where the orbit comes by. And then it turns away, and the station only flies over other places.

[pass.12 | normal | -]
All together, that's about seventy minutes in one day. With the mask, it's only twenty six. That's why space agencies have antennas in many countries. And that's why a satellite has to be able to look after itself.

[pass.13 | normal | -]
There's one chain from the two lines to these minutes. Read the columns. Let S G P four compute the position in T E M E. Turn it by theta. Subtract your antenna. And take the angle above the horizon. Each step is small, and each of them has its own trap.

[pass.14 | key | Vallado §4.2.1, p. 247; §4.4.3, pp. 262–263]
So a low satellite is above your horizon for only about ten minutes in one pass. An elevation mask cuts off the low part, and that costs you more than half of the time.

## recap | The whole story in two minutes

[recap.1 | normal | Vallado §2.4.2, pp. 106–107; sgp4/io.py, compute_checksum]
Let's go through it once more. For almost every object in space, there are two lines of text. You read them by their columns. You put the hidden points back, and you check the last digit.

[recap.2 | normal | Acciarini et al. 2024, §1, p. 2; Vallado §2.4.2, p. 106]
The numbers are mean values, so the small waves are left out. They only work together with S G P four, and with nothing else. If you put them into your own program, you start with an error of kilometres.

[recap.3 | normal | Vallado §9.7.2, p. 692; §3.7.4, p. 233, Eq. (3-90)]
S G P four is fast, and it's good to about a kilometre at the epoch. Then the error grows from day to day. The result is in T E M E. One turn by theta, and you're on the ground.

[recap.4 | normal | Vallado §2.7, pp. 121–123; §4.4.3, pp. 262–263]
There, you can draw the track, which steps to the west with each turn. And you can say how high the satellite stands in your sky, and for how many minutes.

[recap.5 | normal | -]
Now it's your turn. In the lesson, you write nine functions, from the checksum to the elevation. In derivation D eight, you find the elevation for a round Earth, with paper and pencil. And then you let your own program from lecture one fly against S G P four. Before you look at the plot, write down what you expect. Does the difference grow, or does it swing? And in which direction is it largest?

[recap.6 | normal | -]
This was the last lecture of Module four. You began with an orbit that never changes. Now you know why it turns, why it sinks, and how the whole world shares it in two lines.

[recap.7 | normal | Levit & Marshall 2010, §2, p. 3; Acciarini et al. 2024, §1, p. 2]
And one question is still open. Where do these numbers come from? Nobody can see an orbit. Radars and telescopes measure for about ten days, and every measurement is a little bit wrong. And still, out of all that, somebody finds one orbit that fits best. How do you do that? That's Module five. See you there.
