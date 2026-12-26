# m03.L4 Frames and time

## open | Is it above me now?

[open.1 | normal | -]
You stand in a field at night, and you look up. A bright dot is moving across the sky. It's a satellite. You take your phone, and an app says that it will come back tomorrow, at ten past nine, in the southwest. How can the app know that?

[open.2 | normal | -]
From the last lecture, you know the first half of the answer. You can carry position and velocity forward, by one hour or by one day. So you know where the satellite will be.

[open.3 | question | -]
But where, exactly? You know its place in a frame that stands still among the stars. Does that already tell you if it's above your field?

[open.4 | normal | -]
No. Your field isn't standing still. It sits on the Earth, and the Earth turns. On the equator, the ground moves by four hundred and sixty five metres in every second. So you also need to know how far the Earth has turned.

[open.5 | normal | Vallado §3.5, p. 174]
And the satellite itself moves by almost eight kilometres in every second. So if your clock is wrong by only one second, you look at the wrong place. In spaceflight, everything moves so far and so fast that time becomes just as important as place.

[open.6 | normal | -]
So this lecture is about two things that belong together. Time, and the frames that turn with it. We start with a date on a calendar. And at the end, we have a latitude, a longitude and a height above the ground.

[open.7 | normal | -]
You need three things from before. The matrix for turning about the z axis, from Module one. The rule for the velocity in a turning frame, from Module two. And the frame that stands still, with its x axis toward the vernal equinox, from lecture two of this module.

[open.8 | key | -]
By the end, you will be able to do three things. Turn a date into the angle of the Earth. Go from the stars to the ground, and say what this simple way leaves out. And describe a place relative to the Earth, or relative to a satellite.

## clocks | 1 · Which clock turns the Earth?

[clocks.1 | question | -]
Let's begin with something that sounds too simple. What time is it? You look at your watch and you have an answer. But what is your watch really counting?

[clocks.2 | normal | Vallado §3.5, p. 175 and p. 177]
There are two very different ways to count time. The old way is to look at the Earth. One turn is one day. Divide it into hours, minutes and seconds, and you have a clock.

[clocks.3 | normal | Vallado §3.5, p. 177; §3.5.3, p. 190]
The new way is to look at atoms. An atom of cesium can send out waves of a very exact frequency. You count the waves, and after about nine billion of them, one second is over. This is atomic time. It's the most precise clock that we have.

[clocks.4 | normal | Vallado §3.5, p. 177]
And when people compared the two in the nineteen thirties, they found something strange. The Earth isn't a good clock. It doesn't turn evenly. It changes a little with the seasons, and sometimes it changes without any pattern.

[clocks.5 | normal | Vallado §3.5.1, pp. 179–180]
So now we have two clocks that slowly drift apart. The time that we read from the turning Earth is called U T one. U T stands for universal time. If you want to know which way the Earth is facing, this is your clock.

[clocks.6 | normal | Vallado §3.5.1, p. 180]
But nobody wants two times in daily life. So there's a compromise, and it's called U T C. This is the time behind all normal clocks. It counts the even seconds of the atoms. And when it gets too far away from the Earth, an extra second is put in, a leap second.

[clocks.7 | normal | Vallado §3.5.1, p. 180; §3.5.4, p. 191, Table 3-4]
In this way, U T C never differs from U T one by more than nine tenths of a second. In the picture, you see the real difference over twenty years. It drifts down, and with each leap second, it jumps up again.

[clocks.8 | question | -]
In this course, we take U T C, and we act as if it were U T one. How big is the mistake on the ground?

[clocks.9 | normal | Vallado §3.2, p. 132]
Let's compute it. In the worst case, we're wrong by nine tenths of a second. The ground at the equator moves with four hundred and sixty five metres per second. That gives about four hundred and twenty metres. To find a satellite with your eyes, that's nothing. To point a camera at one single house, it's far too much.

[clocks.10 | normal | Vallado §3.5.4, p. 190, Eq. (3-49)]
You'll meet two more names. T A I is the pure time of the atoms, without any leap seconds. And T T, terrestrial time, is the time that's used to compute the motion of bodies in the sky, as seen from the Earth. It's always thirty two point one eight four seconds ahead of T A I. It's the same clock with another starting point.

[clocks.11 | normal | Vallado §3.5.1, p. 181; §3.5.4, pp. 190–191, Table 3-4]
And here's a trap from practice. The G P S satellites have a time of their own, and it has no leap seconds. In the year two thousand and nine, it was already fifteen seconds ahead of U T C. A satellite in a low orbit flies more than one hundred kilometres in fifteen seconds. So if somebody gives you a time, always ask which one.

[clocks.12 | key | Vallado §3.5.1, pp. 179–180]
So the angle of the Earth needs U T one, the time of the turning Earth. U T C stays within nine tenths of a second of it, and that's good enough for this course.

## julian | 2 · One number for a date

[julian.1 | question | -]
Now a small puzzle. How many days are there between the first of January of the year two thousand, and the twentieth of March in twenty twenty six? Try to do it in your head.

[julian.2 | normal | Vallado §3.5.1, p. 182]
It's a pain, isn't it? The months have different lengths, and some years have an extra day. A calendar is made for people. For a computer, it's full of steps. What we'd like to have is a plain count of days, one after the other, without any gaps.

[julian.3 | normal | Vallado §3.5.1, p. 182]
Astronomers have had this for a very long time. It's called the Julian date. It counts the days, and it began on the first of January in the year four thousand seven hundred and thirteen before Christ. That's so far back that you'll never need a negative number.

[julian.4 | normal | Vallado §3.5.1, p. 182]
And there's one strange thing about it. A Julian day doesn't start at midnight. It starts at noon. Who would do such a thing? Astronomers. They work at night. And they didn't want the date to change in the middle of their observations.

[julian.5 | question | -]
So here's a question for you. The Julian date ends with point five. What time of the day is it?

[julian.6 | normal | Vallado §3.5.1, p. 183]
It's midnight. The count started at noon, and half a day later, it's midnight. Please remember this, because it's the first check of every Julian date. A calendar day starts with point five.

[julian.7 | normal | Vallado §3.5.1, p. 183, Algorithm 14]
How do we get this number from a calendar date? There's a formula in your lesson, in one line, and it looks strange. But we can understand what it does. The first part takes three hundred and sixty seven days for each year. That's too many.

[julian.8 | normal | Vallado §3.5.1, p. 183, Algorithm 14]
The second part takes something away again, seven quarters of a day for each year. Three hundred and sixty seven minus one and three quarters is three hundred and sixty five and a quarter. That's the length of a year with its leap days.

[julian.9 | normal | Vallado §3.5.1, pp. 182–183, Algorithm 14]
The third part does the same for the months, with about thirty and a half days for each. Then come the day, a big fixed number, and the time of the day as a fraction. And in between, the formula cuts off everything after the point. These cuts create the steps of the calendar.

[julian.10 | normal | -]
Let's do our example. The twentieth of March, twenty twenty six, at half past two in the afternoon. You add up the parts, and you get about two million four hundred and sixty one thousand days.

[julian.11 | normal | Vallado §3.5.1, p. 184]
And here's the most common mistake of all. Half past two in the afternoon is fourteen point five hours, not two point five. If you write a two, everything is wrong by half a day, and the Earth is facing the other way.

[julian.12 | normal | Vallado §3.5.1, pp. 183–184, Eq. (3-42)]
Such a big number isn't handy. So we count from a point that's closer to us. It's noon on the first of January two thousand, and it has a name, J two thousand. We subtract it, and we divide by thirty six thousand five hundred and twenty five. That's the number of days in one hundred years.

[julian.13 | normal | -]
For our example, the difference is nine thousand five hundred and seventy five days. That was the answer to the puzzle, by the way, with a little bit of the last day. And in hundreds of years, it's zero point two six. We call this number big T.

[julian.14 | key | Vallado §3.5.1, pp. 182–184]
So the Julian date is a plain count of days that starts at noon. And big T is the time since the year two thousand, in units of one hundred years.

## star | 3 · A day is not one turn

[star.1 | question | -]
Next puzzle. How long does the Earth need for one full turn? Everybody knows that. Or do they?

[star.2 | normal | Vallado §3.5, p. 176; §3.5.1, p. 180]
Most people say twenty four hours. But the right answer is twenty three hours, fifty six minutes and four seconds. Where have the missing four minutes gone?

[star.3 | normal | Vallado §3.5, p. 176, Fig. 3-21]
Look at the Earth from above, from far over the North Pole. On the left is the Sun. And on the Earth stands a person, and the Sun is exactly above them. It's noon.

[star.4 | normal | Vallado §3.5, p. 176, Fig. 3-21]
Now the Earth makes one full turn. The person points in the same direction as before. But in the meantime, the Earth has moved a little on its way around the Sun. And so the Sun isn't above the person yet.

[star.5 | normal | Vallado §3.5, p. 176]
The Earth has to turn a bit more, until the Sun is above the person again. How much more? In one year, the Earth goes once around the Sun, three hundred and sixty degrees in about three hundred and sixty five days. That's almost one degree per day.

[star.6 | normal | Vallado §3.5, p. 176]
And for one degree, the Earth needs four minutes. And there you have the missing four minutes. From noon to noon, it's twenty four hours. That's a solar day. And one full turn, measured against the stars, is a sidereal day. Sidereal only means that it has to do with the stars.

[star.7 | normal | -]
You can see this with your own eyes. Remember where a bright star stands above a roof, at ten in the evening. The next day, it stands there four minutes earlier. After one month, it's two hours earlier. That's why the sky in winter looks different from the sky in summer.

[star.8 | question | -]
How many times does the Earth turn in one year, then? Three hundred and sixty five times?

[star.9 | normal | Vallado §3.5.1, p. 180]
It's one more. Every day, the Earth turns a little bit further than one full turn. Over a year, these little bits add up to one extra turn. So there are about three hundred and sixty six turns, but only three hundred and sixty five days.

[star.10 | key | Vallado §3.5, p. 176]
So in one solar day, the Earth turns by almost three hundred and sixty one degrees. One turn against the stars takes four minutes less than a day. And our still frame is tied to the stars.

## angle | 4 · The angle of the Earth

[angle.1 | normal | Vallado §3.5.2, p. 185, Fig. 3-23; M&C §2.6.3, p. 32]
Now we can say which way the Earth is facing. We need two lines, both in the plane of the equator. One points to the vernal equinox, and it stands still. The other one goes through Greenwich, and it turns with the Earth.

[angle.2 | normal | Vallado §3.5.2, pp. 184–185; M&C §2.6.3, p. 32]
The angle between them is what we're looking for. It's measured from the equinox toward the east, so it grows when the Earth turns. We call it theta. And its full name is Greenwich mean sidereal time, or G M S T.

[angle.3 | question | -]
Why is an angle called a time?

[angle.4 | normal | Vallado §3.5, p. 175, Eq. (3-37)]
Because the Earth is a clock, and this angle is its hand. A full circle is twenty four hours, so one hour is fifteen degrees. You can write the same angle in degrees, or in hours, minutes and seconds.

[angle.5 | normal | M&C §2.6.3, p. 34]
So the formula gives you seconds, but it means an angle. A full circle has eighty six thousand four hundred seconds. Divide that by three hundred and sixty degrees, and you get two hundred and forty seconds for one degree.

[angle.6 | normal | Vallado §3.5.2, p. 188, Eq. (3-47)]
Now look at the formula itself. It has a number, a very big number times T, and two small terms. The first number is where the hand stood at the start, at J two thousand. In degrees, that's about two hundred and eighty.

[angle.7 | normal | Vallado §3.5.2, p. 188, Eq. (3-47)]
The big number in front of T is the speed of the hand, per hundred years. It has two parts. The first part is eight hundred and seventy six thousand six hundred hours. That's exactly one turn for each day in one hundred years.

[angle.8 | normal | Vallado §3.5.2, p. 188, Eq. (3-47)]
And the second part? If you divide it by the seconds in a day, you get one hundred. One hundred turns in one hundred years. It's our extra turn, one for each year. So you've already understood the most important part of this formula.

[angle.9 | normal | -]
The last two terms are tiny. For our date, they're less than one hundredth of a second. They belong to a slow motion of the vernal equinox itself, and we'll come to that soon.

[angle.10 | normal | -]
Let's put in our example. T is zero point two six. We get about eight hundred and thirty million seconds. That's nine thousand six hundred and two full turns, and a rest. The full turns don't matter, so we throw them away. What's left is thirty five point six degrees.

[angle.11 | question | -]
Can this be right? Is there a way to check it without a computer?

[angle.12 | normal | Vallado §3.2.1, pp. 146–147, Fig. 3-7]
There is, and it's beautiful. Our date is the twentieth of March, the first day of spring. On this day, the Sun stands almost exactly in the direction of the vernal equinox. And at noon, Greenwich points toward the Sun. So at noon on this day, theta must be about zero.

[angle.13 | normal | Vallado §3.5.1, pp. 177–178]
Our time is two and a half hours after noon. At fifteen degrees per hour, that makes thirty seven and a half degrees. We've got thirty five point six. The small rest is there because the Sun isn't an even clock either. It can be a quarter of an hour early or late. So the result makes sense. Please do such a check every time, before you trust a program.

[angle.14 | key | Vallado §3.5.2, p. 188, Eq. (3-47); M&C §2.6.3, p. 34]
So theta is the angle from the vernal equinox to Greenwich. It comes from U T one, with one formula. Throw away the full turns, and divide the seconds by two hundred and forty.

## ground | 5 · From the stars to the ground

[ground.1 | normal | Vallado §3.3.2, pp. 151–153; M&C §2.6.3, p. 32]
Now we have two frames with the same centre, the centre of the Earth. The first one is E C I, and it stands still. The second one is glued to the Earth. It's called E C E F. That stands for Earth centred, Earth fixed.

[ground.2 | normal | M&C §2.6.3, p. 32]
In E C E F, the x axis goes through Greenwich, to be exact, through the point on the equator directly south of it. The z axis is the same as before, through the North Pole. And y is ninety degrees further to the east.

[ground.3 | normal | -]
In this frame, your field has three numbers, and they never change. It turns with you. And a satellite is above your field if it stands in the same direction as your field. So we need the position of the satellite in E C E F.

[ground.4 | normal | M&C §2.6.3, p. 32, Eq. (2.67)]
And this step is an old friend from Module one. The arrow stays where it is. Only the frame turns, about z, by theta. So the position in E C E F is R three of theta, times the position in E C I.

[ground.5 | normal | -]
Let's take a simple satellite. It's seven thousand kilometres from the centre, exactly on the x axis, in the direction of the vernal equinox. In E C I, its numbers are seven thousand, zero, zero. And theta is thirty five point six degrees.

[ground.6 | question | -]
What do you expect? Is this satellite to the east of Greenwich, or to the west?

[ground.7 | normal | -]
Look at the picture. Greenwich has already turned past the satellite, by thirty five point six degrees, toward the east. So seen from Greenwich, the satellite must be in the west.

[ground.8 | normal | M&C §2.6.3, p. 32, Eq. (2.67)]
And now the numbers. x is seven thousand times the cosine, about five thousand seven hundred kilometres. y is minus seven thousand times the sine, about minus four thousand one hundred. The minus says west. And that's thirty five point six degrees west, over the Atlantic Ocean, not far from Brazil.

[ground.9 | normal | -]
This is a good moment for the most famous mistake with this matrix, the sign of the angle. If you turn the wrong way, the satellite is at thirty five degrees east, over Africa. The numbers look perfectly fine, but the place is wrong by thousands of kilometres. So always test the direction with a picture that you can draw.

[ground.10 | key | M&C §2.6.3, p. 32, Eq. (2.67)]
So E C I stands still, and E C E F turns with the Earth. One turn about z, by theta, takes a position from the stars to the ground. And the way back is the transpose.

## speed | 6 · The velocity from the ground

[speed.1 | question | -]
Now the velocity. The obvious idea is to turn it with the same matrix. Is that enough?

[speed.2 | normal | -]
Let's test it with a special satellite. It's a television satellite, forty two thousand kilometres from the centre, above the equator. One round takes exactly as long as one turn of the Earth. So your dish on the roof points at it, and never has to move.

[speed.3 | normal | -]
In the still frame, it's moving, with three kilometres per second. But seen from the ground, it hangs in the sky and doesn't move at all. Its velocity is zero.

[speed.4 | normal | -]
And now you turn the velocity with the matrix. A matrix like this only turns an arrow. It never changes its length. So after the turn, you still have three kilometres per second. For a satellite that stands still. So something is missing.

[speed.5 | normal | Vallado §3.4.2, p. 167, Eq. (3-25)]
You know the missing piece from Module two, from the carousel. What the person at rest sees is what the turning person sees, plus omega cross the arrow. Here, the carousel is the Earth, and the arrow is the position of the satellite.

[speed.6 | normal | Vallado §3.2, p. 132; §3.4.2, p. 167, Eq. (3-25)]
Omega points along the axis, to the north, and it has the length of one turn per sidereal day. For our television satellite, omega times the distance is exactly three point zero seven kilometres per second. So the still observer sees three, and the turning one sees zero. It fits.

[speed.7 | normal | -]
There's one more trap. Every arrow in this equation must be written in the same frame. If the velocity is in E C I and the position is in E C E F, the computer will still give you three numbers. But they mean nothing.

[speed.8 | key | Vallado §3.4.2, p. 167, Eq. (3-25)]
So a position only has to be turned. A velocity has to be turned, and it also needs omega cross r, because the frame itself is moving.

## honest | 7 · What we've left out

[honest.1 | question | -]
We've used one turn about one axis. Is the real Earth that simple?

[honest.2 | normal | Vallado §3.7, p. 206, Fig. 3-25]
Not quite. Think of a spinning top on a table. While it spins, its axis goes around in a slow circle. The axis of the Earth does the same. The Moon and the Sun pull on the thicker part around the equator, and the axis goes around once in about twenty six thousand years.

[honest.3 | normal | Vallado §3.7, p. 206]
This is called precession. And because the axis moves, the equator moves too, and with it the vernal equinox. The change is fifty arc seconds per year. An arc second is a tiny angle. One degree has three thousand six hundred of them.

[honest.4 | normal | Vallado §3.7, pp. 206–207]
On top of the slow circle, there's a small nodding, with a main period of eighteen point six years. It comes from the Moon, and it's called nutation. It moves the equinox by up to seventeen arc seconds.

[honest.5 | normal | Vallado §3.7, pp. 207–209, Table 3-5]
And there's a third effect. The solid Earth also slides a little over its own axis. So the pole wanders around in a rough spiral, by up to nine metres. That's called polar motion. It's measured, and you look it up in a table.

[honest.6 | normal | Vallado §3.7, p. 204, Eq. (3-57); p. 208, Fig. 3-26]
So the full way from the stars to the ground has four steps. Precession, nutation, the turn of the Earth, and polar motion. We keep only the turn, and even that in a simpler form, with a mean angle.

[honest.7 | question | -]
How much does this cost us? Let's say that somebody gives you a position in the frame of the year two thousand, and you use our simple way in the year twenty twenty five.

[honest.8 | normal | Vallado §3.7, p. 206]
Fifty arc seconds, times twenty five years, is about a third of a degree. At seven thousand kilometres from the centre, that's forty two kilometres. That's a lot more than the other two effects together.

[honest.9 | normal | Vallado §3.7, p. 205]
For learning, and for a curve on a map, that's fine. For a radar that tracks a real satellite, it isn't. Then you take a tested library with the full chain.

[honest.10 | key | Vallado §3.7, p. 204, Eq. (3-57), and p. 206]
So our simple way leaves out precession, nutation and polar motion. The biggest of them is precession, with about a third of a degree after twenty five years.

## shape | 8 · The Earth is not a ball

[shape.1 | question | -]
We're in the frame of the ground. Now we want to say it as on a map, with a latitude, a longitude and a height. The longitude is easy. It's the angle around the axis, from Greenwich. But what is the latitude?

[shape.2 | normal | Vallado §3.2.2, pp. 134–135, Fig. 3-2; M&C §2.6.3, p. 34]
On a ball, it would be easy too. But the Earth is a bit flat. At the poles, it's about twenty one kilometres closer to the centre than at the equator. That's one part in three hundred. If the Earth were a ball of thirty centimetres, you would have to take away half a millimetre at each pole.

[shape.3 | normal | Vallado §3.2.2, p. 134; M&C §2.6.3, p. 34]
So we use an ellipse that turns around the short axis. That gives a slightly flat ball, an ellipsoid. The one that everybody uses is called W G S eighty four. G P S uses it too.

[shape.4 | normal | Vallado §3.2.2, p. 134, Fig. 3-3]
And now you have to choose. In the picture, the Earth is much flatter than in reality, so that you can see it. Take a place on the ground. You can draw a line from the centre of the Earth to this place. The angle of this line above the equator is the geocentric latitude.

[shape.5 | normal | Vallado §3.2.2, p. 134, Fig. 3-3]
Or you can stand at this place, and ask what is straight up. This line stands at a right angle to the ground. If you follow it down, it misses the centre of the Earth. Its angle above the equator is the geodetic latitude.

[shape.6 | question | -]
Which one is on your map, and in your phone?

[shape.7 | normal | Vallado §3.2.2, p. 134]
It's the geodetic one, the one with the right angle to the ground. And that makes sense. For a person who stands there, up is what counts, not the direction to a point deep inside the Earth.

[shape.8 | normal | M&C §2.6.3, p. 35; Vallado §3.4.4, p. 170]
The difference is small. At the equator and at the poles, it's zero. In the middle, around forty five degrees, it's largest, with about a fifth of a degree. But on the ground, that makes about twenty kilometres. You would look for your antenna in the wrong town.

[shape.9 | normal | M&C §2.6.3, p. 35, Eq. (2.73)]
How do we get from latitude, longitude and height to x, y and z? We walk along the line that points straight up. It starts at the axis of the Earth, and it goes out to the ground. The length of this piece is called N. At the equator, N is just the radius of the Earth. Toward the poles, it gets a bit longer. And then we go on along the same line, up to the satellite. That's the height, h.

[shape.10 | normal | M&C §2.6.3, p. 35, Eqs. (2.74a) and (2.74b)]
So the whole line has the length N plus h. Its shadow on the plane of the equator is N plus h, times the cosine of the latitude. And with the longitude, this shadow splits into x and y, as on any ball.

[shape.11 | normal | -]
And z? Be careful there. The line doesn't start in the centre of the Earth. So the z that you know from a ball isn't right. How to find the right one, that's derivation D eight, and it's yours. A drawing of the ellipse is all that you need.

[shape.12 | normal | Vallado §3.4.4, pp. 170–172, Algorithm 12; M&C §2.6.3, p. 35, Eq. (2.77)]
The way back is harder. You know x, y and z, and you want the latitude. But N depends on the latitude, and you don't know that yet. You've seen this before. It's like Kepler's equation. You guess, you improve, and you repeat. A few rounds are enough. There are also closed formulas, but they're long.

[shape.13 | normal | Vallado §3.4.4, pp. 171–172, Algorithm 12]
And look out for the poles. There, x and y are zero, and the cosine of the latitude is zero too. A program that divides by it falls over, exactly at the place that you didn't test. So test it there.

[shape.14 | key | Vallado §3.2.2, p. 134; M&C §2.6.3, p. 34]
So the latitude on a map is geodetic. It's the angle of the line that stands at a right angle to the ground, not the angle of the line from the centre.

## local | 9 · Axes that fly along

[local.1 | normal | -]
Now we leave the ground, and we sit down in a spacecraft. You're flying to a space station. Mission control calls, and they give you the position of the station, in E C I, with three big numbers. Would that help you?

[local.2 | normal | Vallado §3.3.3, pp. 155–156]
Not much. What you want to hear is this. The station is two kilometres ahead of you, and five hundred metres above. Ahead, above, to the side. For that, we need a frame that flies along with you.

[local.3 | normal | Vallado §3.3.3, p. 156]
We build it from what we have, the position and the velocity. The first axis is the easiest. It goes from the centre of the Earth through the satellite, and straight on. So it points up. It's called R, for radial.

[local.4 | normal | Vallado §3.3.3, p. 156]
The second one stands at a right angle to the orbit. You know this direction. It's the angular momentum, h, from lecture one. This axis is called C, for cross track.

[local.5 | normal | Vallado §3.3.3, pp. 156–157, Fig. 3-15]
And the third one completes the set. It's C cross R. It lies in the plane of the orbit, and it points forward, more or less in the direction of flight. It's called I, for in track. So we have R, I, C, and that's also the name of the frame.

[local.6 | question | -]
I said more or less. Why isn't I exactly the direction of the velocity?

[local.7 | normal | Vallado §3.3.3, p. 156]
The I arrow always stands at a right angle to R. The velocity doesn't have to. On a long orbit, the satellite also climbs or falls, and then the velocity leans up or down. Only on a circle, and at the lowest and the highest point, the two are the same.

[local.8 | normal | Vallado §3.3.3, pp. 156–157, Fig. 3-15]
And here the names become dangerous. The book by Vallado calls this same frame R S W. And it uses the word in track for something else, for the direction of the velocity itself. So the same word means two different axes, in two different books.

[local.9 | normal | M&C §2.6.4, p. 36, Eq. (2.78)]
There's also a frame for satellites that look down at the Earth. It's called L V L H. That stands for local vertical, local horizontal. Its z axis points down, to the centre of the Earth. y points against the angular momentum. And x completes the set, so it points forward.

[local.10 | normal | Vallado §3.3.3, pp. 156–157]
It's like in an aircraft. x is forward, y is to the right, and z is down. But other teams use the same four letters for other axes. Vallado even gives them as another name for R S W, with the first axis up. So never write only L V L H. Write where each axis points.

[local.11 | normal | M&C §2.6.4, p. 36, Eq. (2.79)]
And the matrix is the easiest part, because you've known it since the first lecture of the course. Take the three axes, written in E C I. Put them into the rows. This matrix takes any arrow from E C I into the new frame.

[local.12 | normal | Vallado §3.3.3, p. 156; M&C §2.6.4, p. 36]
These frames are everywhere. The error of an orbit is given in R, I and C. Two spacecraft that come together use them. And a satellite with a camera takes L V L H as the direction that it wants to hold.

[local.13 | key | Vallado §3.3.3, pp. 156–157; M&C §2.6.4, p. 36]
So R I C and L V L H fly along with the satellite. You build them from position and velocity, with two cross products. And you always say where the axes point.

## recap | The whole story in two minutes

[recap.1 | normal | Vallado §3.5.1, pp. 180–184]
Let's go back to the field at night, and to the app. It starts with the time on your phone. That's U T C, very close to the time of the turning Earth. From the calendar date, it makes a Julian date, a plain count of days that starts at noon.

[recap.2 | normal | Vallado §3.5.2, pp. 185–188]
From this number, it gets theta, the angle from the vernal equinox to Greenwich. In one day, the Earth turns once, and almost one degree more.

[recap.3 | normal | M&C §2.6.3, p. 32, Eq. (2.67)]
Then it carries the satellite forward in time, as in the last lecture. Now it has a position among the stars. One turn by theta, about the z axis, and the position is in the frame of the ground. For the velocity, it also needs omega cross r.

[recap.4 | normal | M&C §2.6.3, pp. 34–35]
And from x, y and z, it gets the longitude, the geodetic latitude and the height. And then it knows if the satellite is above your field.

[recap.5 | normal | -]
Now it's your turn. In the lesson, you write all these functions yourself, and you derive the missing z. Test every step with a case that you know. Noon on the first day of spring. The television satellite. And the poles. After that, you've got everything for the project of this module, your own propagator for two bodies.

[recap.6 | normal | -]
But there's one thing that we've taken for granted since lecture one. We've said that the Earth pulls like a single point. Now you know that it's thicker at the equator. That small belt pulls too. It slowly turns the whole orbit, by several degrees per day. And with some skill, you can even make use of it. That's Module four. See you there.
