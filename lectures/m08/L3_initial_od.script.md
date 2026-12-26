# m08.L3 Initial orbit determination

## open | A dot that got lost

[open.1 | normal | Vallado §7.1, p. 425]
On the first of January, eighteen hundred and one, an astronomer in Palermo found a new dot in the sky. It moved between the stars, a little bit every night. He followed it for six weeks. Then it came too close to the Sun, and it was gone.

[open.2 | normal | Vallado §7.1, p. 425]
The dot was Ceres, a small planet that flies around the Sun. In these six weeks, it had flown only about nine degrees of its orbit. That's a very short piece of a full circle. And now everybody had the same question. Where do we have to look, when the Sun has moved on?

[open.3 | normal | Vallado §7.1, p. 425]
The mathematician Gauss worked on it, and he named a place. In December, two astronomers looked there. And very near to this place, they found Ceres again.

[open.4 | normal | -]
Today, the dot may be a satellite. But the question is still the same. You've seen it a few times, for a short moment. How do you get the whole orbit out of that?

[open.5 | question | -]
And think about what a telescope really tells you. It says, the dot is there, in this direction. It doesn't say how far away it is. Can that be enough?

[open.6 | key | -]
By the end of this lecture, you'll know why every orbit calculation needs a first orbit. You'll know two ways to get a velocity from three places. You'll know what a telescope can measure, and what it cannot. You'll know how Gauss found the missing distances. And you'll know which method to take when.

## start | Why we need a first orbit

[start.1 | normal | -]
In the next lecture, we'll take hundreds of measurements, and we'll calculate the orbit that fits all of them best. That's a strong method. But it has a weak point. It cannot start from nothing. It takes an orbit that you give it, and makes this orbit better, step by step.

[start.2 | normal | -]
Think of a walk in thick fog. You want to get down to the deepest valley. You cannot see it. You only see the ground at your feet. So you always go downhill, one step after the other.

[start.3 | question | -]
That works fine, if you've started at the right place. But what happens if you've started on the wrong side of a hill?

[start.4 | normal | Vallado §10.3, p. 756]
You walk down into the wrong valley. And your feet tell you that everything's fine, because it doesn't go down any more. With orbits, it's the same. If the first orbit is too far from the truth, the calculation can run away. Or it stops at a wrong answer, and that's worse, because it looks finished.

[start.5 | normal | Vallado §10.4, p. 766]
So we need a first orbit that's good enough. The name for this job is initial orbit determination. Initial just means at the beginning. The first orbit doesn't have to be perfect. It only has to put us into the right valley.

[start.6 | normal | Vallado §7.3, p. 433]
What do we have to find? An orbit is six numbers. For example, three numbers for the place, and three for the velocity. If you have these six, you can put them into the flying machine from the last lecture, and it tells you every other place on the orbit.

[start.7 | plain | -]
Remember this. We're looking for six numbers. A radar measures a direction and a distance, so it gives us a place, and that's three numbers at once. A telescope only gives us a direction. We begin with the radar, because that's the easier case. And in this whole lecture, only the Earth pulls, as one single point.

## three | Three places

[three.1 | normal | Vallado §7.5, p. 454]
The radar has seen the satellite three times. So we have three places. We draw them as arrows from the centre of the Earth, r one, r two, and r three. What's missing is the velocity. We look for the one in the middle, v two.

[three.2 | normal | -]
Here's an example. The three places are fifteen minutes apart. That's about forty six degrees of the orbit from one to the next. The satellite is between eight thousand one hundred and eight thousand four hundred kilometres away from the centre of the Earth.

[three.3 | question | -]
Now imagine that somebody forgot to write down the times. We only have the three places, and we know which one came first. Can we still find out how fast the satellite was?

[three.4 | normal | -]
We can. A speed without a clock, that sounds crazy. But look at what we know already. The orbit is an ellipse, and the centre of the Earth is in its focus. How big is it, how long is it, and in which direction does it point? That's three unknown things. And we have three places. So only one ellipse goes through all of them.

[three.5 | normal | -]
And once you have the ellipse, gravity tells you the speed at every place on it. That's the vis viva equation from the first lecture of this module. So the clock is hidden in the gravity. The only thing that we need in addition is the order, so that we know which way round the satellite flies.

[three.6 | normal | Vallado §7.5.1, pp. 455 and 460]
This method has the name of Gibbs, a pioneer of working with vectors. It builds three helper arrows out of the three places. N, D, and S. There's nothing in them but cross products and lengths. And there's no time in them at all.

[three.7 | normal | Vallado §7.5.1, p. 460]
With these three, the velocity is one single line. You don't have to remember it, it's in the lesson. In our example, it gives seven point three five kilometres per second. That's exactly the velocity of the orbit that I made the example with.

[three.8 | question | -]
Now a small test. By mistake, you give the places to the formula in the wrong order. First the last one, then the middle one, then the first one. What comes out?

[three.9 | normal | Vallado §7.5.1, p. 454]
You get the right speed, but exactly backwards. The formula believes the order that you give it. So it thinks that the satellite flies the other way round. It doesn't warn you, and the number looks fine. So always sort your places by time.

[three.10 | normal | Vallado §7.5.1, pp. 455 and 460]
There's one more thing. An orbit lies in a flat plane. So the three places have to lie in one plane as well. But a real radar makes small errors, and real places can be two or three degrees out of the plane. So test how flat they are. And decide how much you accept before you see the result, not after.

[three.11 | key | -]
Three places on one orbit, far apart, and in the right order, give you the velocity. No clock is needed.

## close | When the places are close

[close.1 | normal | Vallado §7.5.2, p. 461]
Now to real life. A radar station doesn't see a satellite for half of its orbit. It comes up over the horizon, it flies past, and a few minutes later, it's gone. In this time, the radar measures hundreds of places. And they're all very close together.

[close.2 | normal | Vallado §7.5.1, p. 459]
The method of Gibbs doesn't like that. As long as there's about one degree between the places, it still works tolerably. If they're closer, it gets bad very quickly. Why's that? It's one of the questions at the end of the lesson, so I leave it to you.

[close.3 | question | -]
But now, we do have a clock. Three places, close together, and the time of each one. How would you find the speed, in the simplest way? Think of a car on a road.

[close.4 | normal | -]
You take the way, and divide it by the time. Let's do that. On the same orbit, we take three places that are one minute apart. That's three degrees. From the first one to the last one, that's two minutes. The way divided by the time gives seven thousand two hundred and thirty one metres per second.

[close.5 | normal | -]
The truth is seven thousand two hundred and thirty four. We're three metres per second too slow. Where do they come from? The satellite flew a curve. But we've measured the straight line between the two ends. And the straight line is a bit shorter.

[close.6 | normal | Vallado §7.5.2, p. 465]
Can we repair that? Yes, because we know who bends the curve. It's gravity, and we know exactly how strong gravity is at each of the three places. So we put it into the formula. That's the method of Herrick and Gibbs.

[close.7 | normal | Vallado §7.5.2, p. 466]
It looks long, but it has a simple plan. It takes the three places, and each one gets a weight. Every weight has two parts. The first part only has times in it. That's the way divided by the time. The second part has the letter mu in it. That's gravity, and it repairs the bend.

[close.8 | normal | -]
And look at what it does. Without gravity, the error was three metres per second. With gravity, it's less than two millimetres per second. We've used the same three places. We've just added what we know about nature.

[close.9 | question | -]
That's wonderful. So why don't we always take this one, and forget about the method of Gibbs?

[close.10 | normal | Vallado §7.5.2, p. 462]
Because it only knows a short piece of the curve. With three degrees between the places, the result may be good enough. With seventy degrees, it's simply wrong. And there's a price at the other end, too. The closer the places are, the more the small errors of the radar spoil the result.

[close.11 | key | Vallado §7.5.2, p. 467]
So the rule is, close together, take Herrick and Gibbs. Far apart, take Gibbs. The change is somewhere between one and five degrees. Where it is exactly depends on the errors of your radar. In the notebook, you'll measure it yourself.

## look | Only a direction

[look.1 | normal | Vallado §7.3, p. 433]
Now the hard case, the telescope. It takes a picture of the sky. In it, there are stars, and there's a short bright line, the satellite. We know where the stars are. So we compare, and we can say exactly in which direction the satellite was. But a picture doesn't tell us how far away it was.

[look.2 | normal | Vallado §7.3, p. 434]
How do you write down a direction in the sky? You do it like a place on the Earth. There, you have two angles, longitude and latitude. In the sky, there are two angles as well. They only have other names, right ascension and declination.

[look.3 | normal | -]
Right ascension goes around, along the equator of the sky. That's the angle alpha. Declination goes up from the equator, towards the north pole. That's the angle delta. Two angles, one direction.

[look.4 | normal | Vallado §7.3, p. 434, Eq. (7-4)]
To calculate with it, we turn the two angles into an arrow. This arrow has the length one, because we only know where it points. We call it L hat. The hat says, length one.

[look.5 | normal | -]
Now picture this arrow as a long, straight wire that goes out from the telescope. The satellite is a bead on the wire. You can push the bead out, or pull it in. For the telescope, it always looks the same. How far out it is, that's what we don't know. We call this distance rho.

[look.6 | normal | Vallado §7.3, p. 434, Eq. (7-5)]
The telescope doesn't stand in the centre of the Earth. It stands on the ground. So we need two steps. First from the centre of the Earth to the telescope. That's the arrow capital R. And from there along the wire, by the distance rho. Together, that's the place of the satellite.

[look.7 | normal | Vallado §7.3.2, p. 442]
And the telescope isn't standing still. It turns with the Earth. In our next example, it moves ninety one kilometres in four minutes. So every look has its own capital R. What goes wrong if you forget that? That's another question at the end of the lesson.

[look.8 | question | -]
Now let's count. We need six numbers for an orbit. One look gives us two angles. So how many looks do we need at least?

[look.9 | normal | Vallado §7.3.1, p. 435]
Three. Three times two makes six. Three looks at three different times. And that's also what Gauss used for the orbit of Ceres.

[look.10 | plain | -]
So here's the picture that you should keep. Three wires in space, and one bead on each. We know the wires exactly. We don't know where the beads are. The three unknown numbers are the distances, rho one, rho two, and rho three.

## plane | The trick with the plane

[plane.1 | question | -]
You can push the three beads wherever you like. But only one position is the right one, because the three beads have to belong to one orbit. What do we know about every orbit, no matter how big or how long it is?

[plane.2 | normal | Vallado §7.3.2, p. 439]
It lies in a plane, and the centre of the Earth lies in the same plane. So the three arrows to our three places are flat, like three pencils on a table.

[plane.3 | normal | Vallado §7.3.2, p. 439, Eq. (7-14)]
And on a table, you can reach the middle arrow with the help of the two outer ones. You walk a bit along r one, and then a bit in the direction of r three, and you're at the tip of r two. How much of each one, that's two numbers. We call them c one and c three.

[plane.4 | normal | -]
In our radar example, both numbers are about zero point seven. So seventy per cent of the first arrow, plus seventy per cent of the last arrow, gives the middle one.

[plane.5 | normal | -]
Now we put the wires in. Every place is capital R, plus rho times L hat. So this one line now holds our three unknown distances, and nothing else that's unknown. If somebody told us c one and c three, we'd be almost done.

[plane.6 | question | -]
But there are three unknowns in one line, all mixed up. How do you get rid of two of them with one single step?

[plane.7 | normal | -]
You need an arrow that's perpendicular to the second wire, and also to the third one. The cross product gives you exactly that. Now multiply the whole line by this arrow, with the dot product. Everything that's perpendicular to it becomes zero. Rho two is gone, rho three is gone. Only rho one is left.

[plane.8 | normal | -]
Then you do the same with the other two pairs of wires, and you get the other two distances. That's the heart of the whole method. In the lesson, you do it yourself, with pencil and paper. Take your time for it.

[plane.9 | normal | Vallado §7.3.2, p. 439]
And where do c one and c three come from? From old friends. Do you remember f and g from the last lecture? They tell you how to get from the place and the velocity in the middle to any other place. With f and g, both numbers are quickly calculated.

[plane.10 | normal | Vallado §7.3.2, p. 440]
But now we've got a problem. For f and g, we need the place and the velocity in the middle. That's just what we're looking for. To get the answer, we need the answer. We're running in a circle.

[plane.11 | key | -]
Because every orbit is flat, the three distances are tied together by two numbers, c one and c three. But to calculate these two numbers, you must already know a bit about the orbit.

## first | The first rough answer

[first.1 | normal | Vallado §7.3.2, p. 440]
How do you get out of a circle? You start with something rough. For a short time, f and g can be written as a short sum. And this short sum doesn't need the whole orbit. It only needs one number, how far the satellite is from the centre of the Earth. The sum for f is your derivation, D four.

[first.2 | normal | Vallado §7.3.2, p. 441]
If you put these short sums into the last chapter, something nice happens. For the middle look, you get this line. Rho two is A, plus mu times B, divided by the cube of r two. A and B are just numbers. You can calculate them from your three looks.

[first.3 | normal | Vallado §7.3, p. 435, Eq. (7-6)]
So we have one line with two unknowns, rho two and r two. We need a second line. And that's simple geometry. Look at the wire. If the bead moves out, it also gets farther away from the centre of the Earth. If you know the one distance, you can calculate the other one.

[first.4 | normal | -]
So let's draw both. To the right, how far the satellite is from the centre of the Earth. Up, how far it is from the telescope. The first line, from the plane, goes down. The second one, from the wire, goes up.

[first.5 | question | -]
What does it mean, where the two curves cross?

[first.6 | normal | -]
There, both are true. It fits the plane, and it fits the wire. In our example, a telescope looks at a satellite three times, two minutes apart. The curves cross at seven thousand one hundred and seventy one kilometres. The truth is seven thousand one hundred and seventy five.

[first.7 | normal | Vallado §7.3.2, p. 441, Eq. (7-16)]
A computer doesn't draw curves. It puts the one line into the other one. Then you get one equation for r two alone, and it's a strange one. It's a polynomial of degree eight, but only the powers eight, six, and three are in it, and a plain number.

[first.8 | normal | Vallado §7.3.2, p. 441]
And here's a trap. Such an equation can have more than one positive solution. Then the curves cross more than once, and only one of the crossings is your satellite. To pick the right one can be difficult. What would you do? Think about it, it's in the questions of the lesson.

[first.9 | plain | -]
Now we've got r two. So we've got c one and c three, then all three distances, then the three places, and even the velocity. In our example, the middle place is wrong by four point three kilometres. And that from three pictures, without one single measured distance.

## again | Again, and again

[again.1 | normal | Vallado §7.3.2, p. 441]
Where do the four kilometres come from? From the short sums. They were only rough. But now, we're in a much better position than before. We have a place and a velocity. They aren't perfect, but we have them. So we can calculate f and g without the short sums, with the flying machine from the last lecture.

[again.2 | normal | Vallado §7.3.2, p. 442]
Better f and g give a better c one and c three. These give better distances. These give a better place, and a better velocity. And with them, we go around once more. We stop when the distances don't change any more.

[again.3 | question | -]
Look at the middle distance in our example. First, it's eight hundred and seventy four point four kilometres. Then eight hundred and eighty point two. Then eight hundred and seventy eight point one, and then eight hundred and seventy eight point nine. What do you notice?

[again.4 | normal | -]
It swings. Once it's too small, then it's too large, then it's too small again. But each time, it's only about one third as far away from the truth. After nineteen rounds, the distances stand still. And then our place is right to less than one millimetre.

[again.5 | normal | -]
But be careful with that number. In my example, the telescope has no errors at all. A real one has. Going around again and again only removes the error of the short sums. It cannot remove the errors in your pictures.

[again.6 | normal | -]
And there's another trap. Nobody guarantees that the numbers calm down. It can happen that they jump between two values, for ever. Then a program without a limit never comes back. So count the rounds, and stop with an error message if there are too many. Print the distances while you test. And if they don't settle, find out how to calm them down. That's a part of your notebook.

[again.7 | normal | Vallado §7.3.2, p. 439]
When does the method work well? When there's less than about sixty degrees of the orbit between the looks. And with ten degrees or less, it works remarkably well. In our example, it's seven degrees.

[again.8 | key | Vallado §7.3.2, p. 442]
The method of Gauss seldom gives you an exact orbit. It gives you a good start for the next method. And that's all we wanted. We're standing in the right valley.

## which | Which one do you take?

[which.1 | normal | -]
Let's put it all together. The first question is always, what did you measure? Was it places, or only directions? With directions, you take the method of Gauss. With places, there's a second question. How far are they apart?

[which.2 | question | -]
Now it's your turn. A radar has measured three places within ten seconds. A second radar network has seen a satellite three times, and there are forty degrees between the places. And a telescope has taken three pictures, two minutes apart. Which method do you take for each one?

[which.3 | normal | -]
Ten seconds is less than one degree. So that's Herrick and Gibbs, and you need the times. Forty degrees is far apart. So that's Gibbs, and you don't even need a clock. And the telescope only has directions, so that's Gauss.

[which.4 | plain | -]
All three give you the same thing at the end. A place and a velocity, at the time of the middle measurement. Six numbers, and with them, a first orbit.

## recap | What stays

[recap.1 | normal | -]
What stays? A good orbit calculation needs a first orbit, or it can end in the wrong valley. To get this first orbit from a few measurements, that's initial orbit determination.

[recap.2 | normal | -]
From three places, you get a velocity. If they're far apart, take Gibbs, and gravity is your clock. If they're close, take Herrick and Gibbs. That's the way divided by the time, and gravity repairs the bend.

[recap.3 | key | -]
A telescope gives you three wires, but no distances. The orbit is flat, and that ties the three beads together. You start with a rough answer, and then you go around again and again, until the distances stand still.

[recap.4 | normal | -]
In the notebook, you'll write all of this yourself. The arrow from the two angles, the method of Gibbs, the method of Herrick and Gibbs, and the one of Gauss. On paper, there's the short sum for f, and the trick with the perpendicular arrows.

[recap.5 | normal | -]
And then you have a first orbit. It's a few kilometres wrong, perhaps more. But your radar doesn't stop. It sends you hundreds of measurements, and every one is a little bit wrong as well. How do you get one very good orbit out of hundreds of bad numbers? That's the next lecture. See you there.
