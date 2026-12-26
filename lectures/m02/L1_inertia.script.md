# m02.L1 Inertia

## open | Inertia

[open.1 | normal | M&C §3.3.3.2, p. 88 and Fig. 3.3]
There is a famous photograph of three men who hold a rocket-shaped satellite above their heads. It is long and thin, almost like a pencil. The satellite is a model of Explorer one, the first satellite that the United States successfully launched into orbit.

[open.2 | normal | M&C §3.3.3.2, p. 88]
The plan was simple. Explorer one should spin about its long axis, like a pencil that you roll between your fingers. A spinning body keeps its direction, so the satellite should have been steady. But that is not what happened. It went into what engineers call a flat spin. It was turning end over end, about an axis across the pencil.

[open.3 | question | -]
Nobody had pushed it. No thruster had fired. So how can a satellite change its own axis of rotation?

[open.4 | normal | M&C §3.3.3.2, p. 88]
The full answer has two parts. One part is energy. Explorer one had four flexible wire antennas, and their motion slowly used up some of the energy of the spin. We'll come to that in the next lesson. The other part is the shape of the body, or more exactly, the way its mass is spread out. A pencil has one axis about which it is very easy to turn, and others about which it is hard. That is today's topic, and it is called inertia.

[open.5 | normal | M&C Ch. 3, p. 67]
This is the first lesson of Module two, so let me say where we are. In Module one, somebody gave us the turning rate, and we computed the attitude. We never asked where the rate came from. That part is called kinematics. Now we ask what makes a spacecraft turn faster, or slower, or about a different axis. That is dynamics, and this is where torques come in.

[open.6 | normal | -]
We go step by step. Today, we find out how hard it is to turn a body. In lesson two, we add the torque, and we get the equation of motion. In lesson three, we look at spinning satellites. And in lesson four, we put everything on a computer, together with the torque that gravity makes.

[open.7 | normal | -]
From Module one, you need the attitude matrix, which takes the components of an arrow from one frame to another. And you need the angular velocity omega. That's the arrow along the axis of the turn, and its length is the turning rate. Everything else we build here.

[open.8 | key | -]
By the end, you will be able to do four things. Say what each number in an inertia matrix means. Build the inertia of a spacecraft from its parts. Find the natural axes of a body. And look at a matrix that somebody sends you, and tell whether it can be true.

## chair | 1 · Mass, and where it sits

[chair.1 | normal | -]
Let's start with something you can try at home. Sit on an office chair that turns easily. Take a heavy book in each hand, stretch out your arms, and let somebody start you with a gentle push. Now pull the books in to your chest. You will spin faster, and you can feel it at once.

[chair.2 | normal | -]
What has changed? Your mass is the same. The books are the same. Only the place of the books has changed. So for a rotation, it is not enough to know how much mass there is. You also have to know where it is.

[chair.3 | normal | M&C Ch. 3, p. 67]
For motion along a line, life is easy. There is the momentum, which is mass times velocity. It tells you how much motion is in a body, and how hard it is to stop. And the mass is one number. It doesn't matter in which direction you push.

[chair.4 | normal | M&C Ch. 3, p. 67; §3.3.1, p. 77, Eq. (3.51)]
Rotation has a momentum too. It's called the angular momentum, and we write it as capital H. To find it for a small piece of mass, you take its ordinary momentum, and you multiply by its distance from the axis. A piece far out counts more, just like a push at the end of a long wrench turns a bolt more easily.

[chair.5 | normal | M&C §3.3.2, p. 80, Eqs. (3.62) and (3.63)]
Now follow the distance. A piece that sits farther from the axis has to go around a larger circle in the same time, so it is faster. Its speed is the turning rate times the distance. And for the angular momentum, we multiply by the distance once more. So the distance comes in twice. We get mass, times distance squared, times the turning rate.

[chair.6 | normal | M&C §3.3.2, p. 81, Eq. (3.69a)]
The part in front of the turning rate has a name. Mass times distance squared is the moment of inertia. For a whole body, you add it up over all the pieces. The unit is kilogram times metre squared.

[chair.7 | normal | -]
Let's put in numbers. Take two weights of two kilograms, one in each hand. With your arms out, each of them is zero point eight metres from the axis. Zero point eight squared is zero point six four. Times four kilograms makes two point five six.

[chair.8 | question | -]
Now you pull the weights in, to zero point two metres. That is a quarter of the distance. What happens to their moment of inertia?

[chair.9 | normal | -]
It doesn't drop to a quarter. It drops to one sixteenth, because the distance is squared. Zero point two squared is zero point zero four, times four kilograms, and that makes only zero point one six. So the weights hardly count any more, and only your own body is left.

[chair.10 | normal | -]
For a spacecraft, that means something very practical. A light solar panel at the end of a long boom can matter more than a heavy battery in the middle. We will see exactly that in a few minutes, with numbers.

[chair.11 | key | -]
The moment of inertia is mass times distance squared from the axis, added up over the body. How much mass there is matters, but where it sits matters more.

## matrix | 2 · Why one number is not enough

[matrix.1 | normal | -]
On the chair there was only one axis, because the chair allows no other. A spacecraft floats freely, and it can turn about any axis. So we need to know the inertia about every axis. And there is a second problem, which is a real surprise when you see it for the first time.

[matrix.2 | normal | -]
To see it, we take the simplest body that shows it. Two small weights, two kilograms each, joined by a rod without any mass. A dumbbell. The body axes are b one to the right, b two up, and b three towards you. And the rod is not lined up with them. One weight sits one metre to the right and half a metre up. The other one sits on the opposite side.

[matrix.3 | normal | -]
Now we turn the dumbbell about b one, the axis to the right, at one radian per second. Look at the upper weight. It's half a metre away from the axis, so it moves at half a metre per second. Right now it is coming towards you, and the lower weight is going away from you.

[matrix.4 | normal | M&C §3.3.1, p. 77, Eq. (3.51)]
Where does the angular momentum point? For every weight, it has to be at a right angle to the motion, and also at a right angle to the line from the center to the weight. That line is the rod. So the angular momentum is perpendicular to the rod. And the rod is tilted.

[matrix.5 | normal | M&C Ch. 3, p. 67; §3.3.2, p. 83]
Now compare the two arrows. We turn about b one, so omega points to the right. But the angular momentum points to the right and down. There is an angle of sixty three degrees between them. The body turns about one axis, and its momentum points along another.

[matrix.6 | normal | -]
Take a moment for that, because it is the reason for everything strange in this module. For motion along a line, momentum and velocity always have the same direction. For rotation, in general, they do not.

[matrix.7 | normal | M&C §3.3.2, p. 81, Eq. (3.66)]
So we need something that takes the arrow omega and gives back the arrow H, with a different length and a different direction. In Module one you already met a thing that can do this. It is a matrix, three by three. We write it as capital I, and the equation is H equals I times omega.

[matrix.8 | normal | -]
How do you read such a matrix? Column by column. The first column is the angular momentum that you get when you turn about b one, at one radian per second. For our dumbbell, that is one, minus two, zero. One to the right, and two down. That's the arrow that you have just seen.

[matrix.9 | normal | -]
The second column belongs to a turn about b two. Now the weights are one metre from the axis, and we get minus two, four, zero. The third column belongs to b three, the axis that comes out of the screen. It is zero, zero, five. Only for this axis do H and omega point the same way.

[matrix.10 | normal | M&C §3.3.2, p. 81, Eqs. (3.69a) to (3.69d)]
On the diagonal, you find the moments of inertia that we know from the chair. One for the first axis, four for the second, five for the third. Each one is mass times the squared distance from that axis. And the other numbers tell you how much the momentum leans away. If they're all zero, nothing leans.

[matrix.11 | question | -]
Imagine that we turn the rod until it lies exactly along b one. What happens to the numbers beside the diagonal, and what happens to the first moment?

[matrix.12 | normal | M&C §3.3.2, p. 81, Eq. (3.69); p. 82]
The numbers beside the diagonal become zero, because now the weights lie on an axis, and nothing leans any more. And the first moment becomes zero as well. Both weights sit on the axis, so their distance is zero. For a real body, that can't happen, because every real body has some thickness.

[matrix.13 | key | M&C §3.3.2, p. 81, Eq. (3.66)]
Angular momentum is the inertia matrix times the turning rate. And in general, the two arrows do not point in the same direction.

## def | 3 · The definition, and three questions to ask

[def.1 | normal | M&C §3.3.2, p. 80, Eq. (3.64)]
Now we can write the definition down, and you'll recognise every piece. Cut the body into small pieces. For each one, take the arrow from the center of mass to the piece. The center of mass is the balance point of the body. From this arrow, we build a small matrix, multiply it by the mass of the piece, and add everything up.

[def.2 | normal | M&C §3.3.2, pp. 80–81, Eqs. (3.64) and (3.69)]
The small matrix has two parts. The first part is the length of the arrow squared, on all three places of the diagonal. The second part is subtracted. It takes away the piece along each axis, because distance along the axis doesn't count. Only the distance from the axis counts. So what is left on the diagonal is exactly what we had on the chair.

[def.3 | normal | M&C §3.3.2, p. 81, Eq. (3.69d)]
And beside the diagonal, only the second part is left, with its minus sign. For row one, column two, that is minus the mass, times the first coordinate, times the second one. In our dumbbell, that was minus two, times one, times one half, for each weight. Two weights, so minus two.

[def.4 | normal | -]
The matrix is symmetric. If you mirror it at the diagonal, nothing changes. So of the nine numbers, only six are different. Three moments on the diagonal, and three numbers beside it.

[def.5 | normal | -]
Later, you will rarely compute these sums yourself. Somebody will send you a file, from a drawing program, with six numbers. And then there are three questions that you should ask every single time. Each one has a trap behind it.

[def.6 | normal | M&C §3.3.2, pp. 80–81, Eqs. (3.64) and (3.67)]
Question one. About which point? A drawing program may use the corner of the satellite, or the ring that connects it to the rocket. For the motion in orbit, we want the center of mass. The numbers can be very different, and in a minute you will see how to get from one point to another.

[def.7 | normal | M&C §3.3.2, p. 80]
Question two. In which frame? The six numbers belong to three axes. If the mechanical team calls the long axis x, and you call it z, then the same numbers mean a different body.

[def.8 | normal | M&C §3.3.2, p. 82 and footnote 6]
Question three. Which sign? The numbers beside the diagonal are related to what people call the products of inertia. But some authors mean the matrix elements themselves, and others mean their negatives. Both conventions are in use, and our main book gives a clear warning about it.

[def.9 | question | -]
You may think that a wrong sign would be easy to notice. So let me ask you. If all three numbers beside the diagonal have the wrong sign, which moments would look strange?

[def.10 | normal | -]
None. The diagonal is the same, and nothing looks suspicious. But the body leans to the wrong side. For the spacecraft that we'll build in the next chapters, its natural axis would be wrong by twenty six degrees, and even the three main numbers that we compute at the end would still be correct. That is why you ask, and don't guess.

[def.11 | normal | -]
And have a quick look at the units, too. Many drawing programs work in millimetres. A millimetre is a thousandth of a metre, and it is squared here, so the numbers come out a million times too large.

[def.12 | key | M&C §3.3.2, pp. 80–82]
An inertia matrix without its point, its frame and its sign convention is only six numbers. Ask for all three, and write them down.

## shift | 4 · Moving to another point

[shift.1 | normal | -]
Now we want to build a real spacecraft from parts. For each part, somebody has measured or computed the inertia about its own center of mass. But in the spacecraft, the part doesn't turn about its own center. It gets carried around, at some distance. So we have to know what the distance does.

[shift.2 | normal | -]
Think of a carousel with a horse on it. When the carousel turns once, the horse goes around in a large circle. But it also turns about itself. It looks to the north, then to the west, to the south, to the east, and to the north again. After one round, the horse has turned once about its own center.

[shift.3 | normal | M&C §3.3.1, p. 79, Eq. (3.56); §3.3.2, p. 81, Eq. (3.67)]
So there are two contributions, and they add up. The first is the horse turning about its own center. That's the inertia we already know. The second is the center going around in the circle, as if the whole mass of the horse sat in one point. And for one point, we know the rule from the chair. Mass times distance squared.

[shift.4 | normal | M&C §3.3.2, p. 81, Eq. (3.67)]
That is the parallel axis theorem. The inertia about any other point is the inertia about the center of mass, plus the inertia of one single point with the full mass, sitting at the center. It is called parallel, because the axes keep their directions. Only the point moves.

[shift.5 | normal | M&C §3.3.2, p. 81, Eq. (3.67)]
As a matrix, the second part looks just like the definition. Length squared on the diagonal, minus the product of the arrow with itself. That is no accident, because it is the definition, for one single piece. The proof is short, and the lesson asks you to do it yourself. It only needs the fact that the center of mass is the balance point.

[shift.6 | normal | -]
Let's take a solar panel. It has a mass of twenty kilograms, and its own moment about axis one is one point six. Now we mount it on a boom. Its center is two point four metres along axis two, and zero point six metres along axis three, away from the center of the satellite body.

[shift.7 | normal | -]
How far is it from axis one? We need the two coordinates across the axis. Two point four squared is five point seven six. Zero point six squared is zero point three six. Together, that's six point one two. Times twenty kilograms, that makes one hundred and twenty two point four.

[shift.8 | normal | -]
We add the panel's own one point six, and we get one hundred and twenty four. Look at how these two compare. The panel's own inertia is almost nothing. Nearly everything comes from the distance.

[shift.9 | normal | M&C §3.3.2, p. 81, Eq. (3.67)]
One more thing. The part that we add on the diagonal is mass times a squared distance, so it can never be negative. That means that a shift away from the center of mass never makes a moment smaller. For any direction of the axis, the center of mass is the place where turning is easiest.

[shift.10 | question | -]
Here is a trap. Suppose you know the inertia about the ring at the bottom of the satellite, and you want it about the top. The distance is three metres. Can you simply add mass times three squared?

[shift.11 | normal | M&C §3.3.2, p. 81, Eq. (3.67)]
No. The rule starts at the center of mass, and only there. So you go in two steps. From the ring to the center of mass, and there you subtract. Then from the center of mass to the top, and there you add. If you go directly, the result is wrong.

[shift.12 | key | M&C §3.3.2, p. 81, Eq. (3.67)]
To move the inertia away from the center of mass, add the inertia of one point with the full mass. Every shift starts or ends at the center of mass.

## build | 5 · A spacecraft from its parts

[build.1 | normal | M&C §3.3.2, p. 81, Eq. (3.68)]
Now we have everything to put a spacecraft together. This is how it's done in practice, with hundreds of parts. Electronics boxes, reaction wheels, star trackers, tanks. We take only two, and the method is the same.

[build.2 | normal | -]
Part one is the body of the satellite, which engineers call the bus. It has a mass of one hundred kilograms, and its moments are forty, thirty and thirty five. Part two is our solar panel with twenty kilograms. Its moments are one point six, zero point two and one point eight. All axes are parallel.

[build.3 | question | -]
Now it's tempting to use the number from the last chapter. Forty for the bus, plus one hundred and twenty four for the panel. Why would that be wrong?

[build.4 | normal | M&C §3.3.1, p. 78, Eq. (3.54)]
Because with the panel attached, the center of mass has moved. A free body doesn't turn about the center of the bus. It turns about the common center of mass. So this is the first step. Find the new balance point.

[build.5 | normal | M&C §3.3.1, p. 78, Eq. (3.54)]
You multiply every position by its mass, add everything, and divide by the total mass. The bus sits at zero, so it adds nothing. The panel has twenty of the one hundred and twenty kilograms, and that is one sixth. So the common center is one sixth of the way to the panel. That's zero point four metres along axis two, and zero point one along axis three.

[build.6 | normal | -]
Step two. For each part, find the arrow from the common center to the center of the part. For the panel, it's two metres along axis two, and half a metre along axis three. And don't forget the bus. It isn't at the center any more. It sits at minus zero point four, and minus zero point one.

[build.7 | normal | -]
Step three. Shift each part, and add. We do it for axis one. The panel first. Two squared plus one half squared is four point two five, times twenty kilograms is eighty five. Then the bus. Zero point four squared plus zero point one squared is zero point one seven, times one hundred kilograms is seventeen.

[build.8 | normal | -]
Now collect the four numbers. Forty from the bus itself, and seventeen from its shift. One point six from the panel itself, and eighty five from its shift. Together, that's one hundred and forty three point six.

[build.9 | normal | -]
Look at the shares. The panel has only one sixth of the mass, but it makes sixty percent of this moment. That's the distance squared at work, just as on the chair.

[build.10 | normal | -]
The other places work the same way. On the diagonal, we get one hundred and forty three point six, then thirty six point two, and one hundred and thirty two point eight. And there is something new. In row two, column three, there is now minus twenty four. Both parts had only zeros there. The minus twenty four comes from the shift alone, because the panel sits to the side and up at the same time.

[build.11 | normal | -]
Is it right? I checked it in a second way. A computer replaced both parts by many small points of mass, and added them up with the definition, without any shift. It gives the same matrix. The grader in this lesson works in the same way, so your function can't hide a mistake.

[build.12 | question | -]
Last question for this chapter. Suppose the panel is not parallel to the bus, but mounted at an angle. Its data sheet gives the moments in its own axes. Can you add it as before?

[build.13 | normal | M&C §3.3.2, p. 81, Eq. (3.68)]
Not yet. You can only add numbers that belong to the same axes. So first, you have to express the panel's inertia in the axes of the bus. And that is the next step.

[build.14 | key | M&C §3.3.1, p. 78, Eq. (3.54); §3.3.2, p. 81, Eq. (3.68)]
First bring all parts into the same axes. Then find the common center of mass. Then shift every part to it, and add.

## frame | 6 · The same body in other axes

[frame.1 | normal | -]
In Module one, you took an arrow from one frame to another. You multiplied its three components by the attitude matrix, and that was all. Now we have a matrix, and not an arrow. So what is the rule?

[frame.2 | normal | -]
We don't have to guess. We know what the inertia does. It takes omega, and gives back H. And both of these are arrows. So we can ask the old frame to do the work for us.

[frame.3 | normal | M&C §3.3.2, p. 81, Eq. (3.66)]
Think of a machine that only understands the frame N, and you have an omega in the frame B. What do you do? You translate the question. You take omega from B to N, and that is the transposed attitude matrix. Then the machine does its work, and it answers with H, in N. And then you translate the answer back to B, with the attitude matrix.

[frame.4 | normal | M&C §3.3.2, p. 81, Eq. (3.66); p. 80, footnote 5]
Three steps, and three matrices, and you read them from right to left. First A B N transposed, then the inertia in N, then A B N. Together, they are the inertia in the frame B. So the attitude matrix stands on both sides, because there is a translation on the way in, and another one on the way out.

[frame.5 | normal | -]
Let's try it. In the frame N, our body has the moments ten, twenty and thirty, and zeros beside them. Now we look at it from a frame that is turned by thirty degrees about axis one.

[frame.6 | normal | -]
Axis one is the same in both frames, so the ten stays. The other two get mixed. Twenty becomes twenty two point five, and thirty becomes twenty seven point five. And beside the diagonal, we now find four point three three. The body itself has not changed at all. Only our axes have.

[frame.7 | question | -]
How can you check a result like this, without doing the calculation again?

[frame.8 | normal | M&C §2.1, pp. 19–20, Eqs. (2.10) and (2.11c)]
Add up the diagonal. Ten and twenty and thirty makes sixty. Ten, and twenty two point five, and twenty seven point five makes sixty again. The name of this sum is the trace, and it is the same in every frame. If your two sums differ, you've made a mistake.

[frame.9 | normal | -]
A very common mistake is to write the attitude matrix only on one side. Then the result is not symmetric any more. In our example, one of the two numbers would be fifteen, and its mirror image would be minus ten. So whenever you see an inertia matrix that isn't symmetric, look for a missing translation.

[frame.10 | key | M&C §3.3.2, p. 81, Eq. (3.66)]
To see the same body in new axes, put the attitude matrix on the left, and its transpose on the right. The sum of the diagonal has to stay the same.

## axes | 7 · The natural axes of a body

[axes.1 | normal | -]
In the last example, we started with a clean matrix, with zeros beside the diagonal, and by turning the frame, we made it messy. So here's a thought. If you're given a messy one, can you turn the frame until it's clean?

[axes.2 | normal | -]
Let's look for the answer with our spacecraft. We put omega into the plane of axis two and axis three, always with one radian per second, and we watch where H goes. We start along axis two. H is not parallel. It points thirty four degrees to the other side.

[axes.3 | normal | -]
Now we slowly turn omega towards axis three. H turns as well, but much faster. When omega is at forty five degrees, H is already at eighty four. It started behind omega, and now it's ahead. So somewhere in between, it must have passed it.

[axes.4 | normal | -]
And there it is. At thirteen point two degrees, both arrows lie exactly on one line. If the spacecraft turns about this axis, its angular momentum points along the same axis. Nothing leans.

[axes.5 | normal | M&C §3.3.2, p. 82, Eq. (3.70)]
Such a direction is called a principal axis. And the factor between the two arrows is just one number, as it was on the chair. It is called the principal moment of inertia. Here it is thirty point six. That's a small number, and you can see why. This axis runs almost along the boom, so the mass lies close to it.

[axes.6 | normal | M&C §3.3.2, p. 82, Eq. (3.70)]
We can keep turning, and at one hundred and three point two degrees, it happens again. That's exactly ninety degrees further. The moment there is one hundred and thirty eight point four. And the third principal axis is axis one, with one hundred and forty three point six.

[axes.7 | normal | M&C §3.3.2, p. 82, Eqs. (3.70) and (3.71)]
This is not luck. Every inertia matrix has three such axes, and they are always at right angles to each other. That's true for a satellite, for a chair, and for a potato. So every body has its own natural frame. In this frame, the matrix is clean. It has the three principal moments on the diagonal, and zeros everywhere else.

[axes.8 | normal | M&C §3.3.2, p. 82, Eq. (3.70)]
In mathematics, these directions are called eigenvectors, and the factors are called eigenvalues. An eigenvector of a matrix is a direction that the matrix does not turn. It only makes the arrow longer or shorter. So when you ask a computer for the eigenvectors of the inertia, you're asking for the natural axes. For one two by two block, you will find the larger moment yourself, in derivation D two.

[axes.9 | normal | M&C §3.3.3.1, pp. 84–85]
Why do we care so much? A spacecraft that spins about a principal axis can go on like that, without any torque. If the axis is a little off, the spacecraft starts to wobble. That is why spinning satellites are balanced before launch with small weights, very much like the wheel of a car.

[axes.10 | normal | -]
From now on, we'll sort the three moments. The smallest one is number one, and its axis is called the minor axis. The largest one is number three, and its axis is called the major axis. The one between them is the intermediate axis. In the next lesson you'll see that these three behave very differently. For the long pencil from the beginning, the long axis was the minor one.

[axes.11 | key | M&C §3.3.2, pp. 82–83]
Every body has three principal axes, at right angles to each other. Only when a body turns about one of them do momentum and rate point along the same line.

## traps | 8 · What the computer gives you

[traps.1 | normal | -]
In the lesson, you will find these axes with one line of Python. That one line has a few surprises, and I'd like you to know them before they cost you an evening.

[traps.2 | normal | M&C §3.3.2, p. 82, Eq. (3.71)]
Surprise number one. The function returns the axes as the columns of a matrix. But the attitude matrix, as we use it, has the new axes in its rows. You know this from lesson one of the first module. So before you use the result, you have to think about which one you've got.

[traps.3 | normal | M&C §2.8, p. 40; §2.4, p. 28]
Surprise number two. If a direction is a principal axis, then the opposite direction is one as well. The mathematics doesn't care. So the computer picks one, and you don't know which. And with three free choices, you can end up with a left-handed frame. For our spacecraft, that is exactly what happens.

[traps.4 | normal | M&C §2.4, p. 28]
You can test it with the determinant. For a proper rotation, it is plus one. For a left-handed frame, it is minus one, and then no real turn of the spacecraft can take you there. It's as if you looked at the satellite in a mirror. How do you repair it, so that all three are still principal axes? That one I leave to you, because it is an exercise in the lesson.

[traps.5 | normal | M&C §3.3.2, p. 82; §3.3.3.1, p. 87]
Surprise number three comes with round bodies. Take a cylinder. Its long axis is a principal axis, as is every axis of symmetry. But what about the other two? You can turn a cylinder about its long axis, and it looks the same. So any two directions across it will do, as long as they're at right angles. There's no wrong answer, and there's no single right one.

[traps.6 | question | -]
What if a body is almost round, so that two of the moments are almost equal? Say, one of them is one hundred, and the other one is one hundred and one. And the mechanical team tells you that one number beside the diagonal was wrong by one half. Does that matter?

[traps.7 | normal | -]
For the moments, hardly. They change by about a fifth of a unit. But the axes turn by more than twenty two degrees. For our spacecraft with its panel, where the two moments are far apart, the same small error turns the axes by only about a quarter of a degree.

[traps.8 | normal | -]
So if two moments are close together, don't trust the axes too much, even if the computer prints them with ten digits. A small error in the mass data can turn them a long way.

[traps.9 | key | M&C §2.4, p. 28; §2.8, p. 40]
Check three things when a computer gives you principal axes. Rows or columns, right-handed or left-handed, and whether two of the moments are nearly equal.

## valid | 9 · Can this matrix be true?

[valid.1 | normal | -]
We finish with a tool for your daily work. Somebody sends you the three principal moments of a small satellite. Two, three, and six. All of them are positive, and they look quite normal. But I can tell you that this satellite can't exist, whatever it's made of.

[valid.2 | question | -]
How can anybody know that, without ever having seen the satellite?

[valid.3 | normal | M&C §3.3.2, p. 82, Eqs. (3.72a) to (3.72c)]
Remember what a moment is. It's mass times the squared distance from the axis, and that squared distance is made of two coordinates. For axis one, we use the coordinates two and three. For axis two, we use three and one. And for axis three, one and two.

[valid.4 | normal | M&C §3.3.2, p. 82, Eqs. (3.72a) to (3.72c)]
Now add the first two moments. You get coordinate one, coordinate two, and twice coordinate three, all of them squared. The first two together are exactly the third moment. So the sum of moment one and moment two is moment three, plus something extra. And that extra is mass times a square, so it can't be negative.

[valid.5 | normal | M&C §3.3.2, p. 82, Eq. (3.73)]
So the third moment can never be larger than the other two together. The same is true for each of them. This is called the triangle inequality, because the sides of a triangle follow the same rule. No side can be longer than the other two together.

[valid.6 | normal | -]
Two plus three is five, and six is larger than five. So the numbers are wrong. Maybe it was a typing error, or somebody mixed up the units. You don't know what happened, but you know that you have to ask.

[valid.7 | normal | -]
Let's test our own spacecraft. The largest moment is one hundred and forty three point six. The other two together make one hundred and sixty nine. So the rule holds, and there's some room.

[valid.8 | normal | M&C §3.3.2, p. 82, Eq. (3.73)]
And when are the two sides exactly equal? When the extra part is zero. Then no mass sits above or below the plane of the other two axes. That means the body is a flat plate, like a sheet of metal, or almost like a single solar panel.

[valid.9 | normal | -]
One detail in the wording is important. I said principal moments. The lesson asks you why the test uses these three, and not just the diagonal of any matrix that you're given. Think about what we did with the frames, and you'll find the answer.

[valid.10 | key | M&C §3.3.2, p. 82, Eq. (3.73)]
Each principal moment is at most the sum of the other two. If a matrix breaks this rule, no real body can have it.

## recap | Recap

[recap.1 | normal | M&C §3.3.3.2, p. 88]
Let's go back to Explorer one, the pencil that didn't want to roll. You now know what was special about it. All its mass lies close to the long axis, so the moment about that axis is the smallest of the three. It was launched to spin about its minor axis.

[recap.2 | normal | M&C §3.3.2, pp. 80–81, Eqs. (3.64) and (3.66)]
Here is the way we came. Turning is hard when the mass is far from the axis, because the distance counts twice. For a free body, one number is not enough, so we use a matrix. It takes the turning rate and gives back the angular momentum, and the two don't have to be parallel.

[recap.3 | normal | M&C §3.3.2, p. 81, Eqs. (3.66) to (3.68)]
You can build that matrix from parts. Same axes first, then the common center of mass, then shift and add. In new axes, the attitude matrix goes on both sides, and the sum of the diagonal stays the same.

[recap.4 | normal | M&C §3.3.2, p. 82, Eqs. (3.70) to (3.73)]
And every body has its three natural axes. There, the matrix is clean, and the three moments tell you most of the story. They also have to obey the rule of the triangle.

[recap.5 | normal | -]
Now it's your turn. Do the two derivations on paper first. Then write the functions of lesson one, and let the grader check them against a cloud of small masses. In the notebook, there's a satellite with a panel on a boom. Move the panel, and watch the axes. Look closely at the moment when two of the principal moments become equal.

[recap.6 | normal | -]
In the next lesson, we apply a torque, and we get the most famous equation of this field. It will also show you what happens when you throw a book into the air and spin it about its middle axis. Try it before you watch, but please use a book that you don't like too much. See you there.
