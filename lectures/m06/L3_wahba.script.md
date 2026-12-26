# m06.L3 Static attitude determination

## open | Opening

[open.1 | normal | -]
You're hiking, and you come over a hill. You have a map in your hands, but you don't know which way you're looking. So what do you do? You look around. There's a church over there, and a lake over there. You find both of them on the map. And then you turn the map, until everything fits.

[open.2 | normal | -]
A satellite faces the same problem. The rocket lets it go, and it's dark, and it's tumbling. Its gyro can tell it how fast it turns. But a gyro only knows changes. It has no idea where the satellite is pointing at the start.

[open.3 | normal | M&C Ch. 5, p. 184]
So the satellite does what you did. It looks around. There's the sun. There's the magnetic field of the earth. There are the stars. And on board, it has a map of all of them. Then it turns the map until everything fits.

[open.4 | normal | -]
With two landmarks, that sounds easy. But every sensor lies a little bit. The church says one thing, and the lake says something slightly different. So the map never fits perfectly. What do you do then?

[open.5 | normal | M&C Ch. 5, p. 183; M&C Ch. 1, p. 2]
This lecture has two answers. The first one is from nineteen sixty four, and it's so simple that you could do it with a pencil. The second one came a year later, and it's the best answer that you can get.

[open.6 | key | -]
After this lecture, you can find an attitude from two arrows. You can find the best attitude from many arrows. You know why an eigenvector gives you the answer. And you can say how good your answer is, before you even measure.

## pairs | Two lists of arrows

[pairs.1 | normal | M&C §5.1, p. 184]
Let's say exactly what we have. The satellite measures a direction, for example the direction to the sun. That's an arrow with three numbers, in the axes of the body. We only care about the direction, so we give every arrow the length one. Its name is b.

[pairs.2 | normal | M&C §5.1, p. 184]
And for the same arrow, we have a second list of numbers. An almanac tells us where the sun is today, in the axes of the reference frame. We call this one r. So it's one real arrow in the sky, but it's written down twice. Once by the satellite, and once by the map.

[pairs.3 | normal | M&C §5.1, p. 185, Eq. (5.1)]
And what connects the two? The attitude. You know it from module one. The attitude matrix A takes the numbers in the reference frame, and it gives you the numbers in the body frame. So b is A times r.

[pairs.4 | plain | -]
But now we read this sentence backwards. In module one, we knew A, and we computed b. Now we know b, and we know r. And we're looking for A.

[pairs.5 | question | -]
Is one arrow enough? You see the sun, and you know where the sun is. Do you know your attitude then?

[pairs.6 | normal | M&C §5.1, p. 184]
No. Think of a chicken on a spit. The spit points to the sun. You can turn the chicken around the spit as much as you like, and the spit still points to the sun. The sun sensor sees no difference. So one turn stays completely open.

[pairs.7 | normal | M&C §5.1, p. 184]
You can also count. An attitude needs three numbers. An arrow has three numbers too, but its length is always one, so only two of them are free. Two is less than three. One arrow isn't enough.

[pairs.8 | normal | M&C §5.1, p. 184]
With two arrows, you have two plus two, and that's four. Now you have one number too many. And that's why the map never fits perfectly. The angle between the church and the lake is fixed on the map. If you measure a slightly different angle, no turn in the world can repair that.

[pairs.9 | normal | M&C §5.1, p. 184]
And there's one bad case. If the second arrow points in the same direction as the first one, or exactly the opposite way, then it tells you nothing new. It's the same spit. So the two arrows must point in different directions.

[pairs.10 | normal | M&C Ch. 5, p. 183]
By the way, this game has a name. It's called static attitude determination. Static, because we only take one picture of the moment. There's no memory, and no model of the motion. And we usually don't need a first guess. Remember the extended Kalman filter? It was in big trouble without a good first guess. Here it can get one.

[pairs.11 | key | M&C §5.1, p. 184]
So we have pairs of arrows. One from the sensor, and one from the map. One pair leaves a turn open. Two pairs that point in different directions give you the full attitude.

## triad | Build a corner

[triad.1 | normal | M&C Ch. 1, p. 2; M&C §5.1, p. 184]
Now the first answer. It's from Harold Black, in nineteen sixty four. Today it's called Triad. And a triad is just a group of three. Black's idea is wonderful, because he turns a hard question into an easy one.

[triad.2 | normal | -]
The hard question is this. How do I turn two crooked arrows, so that they fit on two other crooked arrows? But if somebody gives you a wooden corner, with three edges at right angles, then it's easy. You just put one corner into the other one. So Black says, let's build corners.

[triad.3 | normal | M&C §5.1, p. 185, Eq. (5.5)]
How do you build a corner from two arrows? The first edge is easy. You take the first arrow, as it is.

[triad.4 | normal | M&C §5.1, p. 185, Eq. (5.5)]
For the second edge, you need something that stands at right angles to both arrows. You know a tool that does this. It's the cross product. The first arrow cross the second arrow. The result is usually shorter than one, so you divide it by its own length.

[triad.5 | normal | M&C §5.1, p. 185, Eq. (5.5)]
And the third edge must be at a right angle to the first two. So you do it again. The first edge cross the second edge. And there's your corner.

[triad.6 | normal | -]
Let's do it once with numbers. The first arrow is one, zero, zero. The second one is zero point six, zero point eight, zero. The cross product gives zero, zero, zero point eight. That's too short, so we divide by zero point eight. The second edge is zero, zero, one.

[triad.7 | normal | -]
Now the first edge cross the second edge. That gives zero, minus one, zero. Check it. All three have the length one, and they stand at right angles. It took us half a minute, without a computer.

[triad.8 | normal | M&C §5.1, p. 185, Eqs. (5.4)–(5.5)]
And now you build this corner twice. Once from the two arrows of the sensors, in the numbers of the body. And once from the two arrows of the map, in the reference numbers. It's the same recipe, with different numbers.

[triad.9 | normal | M&C §5.1, p. 185, Eq. (5.4)]
So you have two corners. And the attitude is the turn that puts one corner into the other one. The first edge goes to the first edge, the second to the second, and the third to the third. There's exactly one turn that can do this.

[triad.10 | plain | -]
How you get the matrix A from the two corners, I won't tell you. That's your first exercise in the lesson. But I promise you, it's one short line. And you know everything you need from module one.

[triad.11 | key | M&C §5.1, p. 185, Eqs. (5.4)–(5.5)]
That's Triad. Build a right corner from the two measured arrows. Build the same corner from the two arrows of the map. The attitude puts one into the other.

## first | Who goes first?

[first.1 | normal | -]
Triad looks fair, but it isn't. Look at the recipe again. The first arrow goes into the corner as it is. The second arrow is only used to find out which way is sideways. So the two arrows don't have the same rights.

[first.2 | normal | M&C §5.1, p. 185]
Let's watch what happens when the second arrow is wrong. Let's push it to the side. The corner turns, but it turns only around the first arrow. The first edge doesn't move at all. So Triad fits the first arrow perfectly, and the second one only more or less.

[first.3 | normal | M&C §5.1, p. 185]
And if the first arrow is wrong? Then the whole corner is wrong, and Triad doesn't even notice. It believes the first arrow like a holy book.

[first.4 | question | -]
So here's a question for you. You have a good sun sensor, with an error of zero point one degrees. And you have a cheap magnetometer, with an error of one degree. Which one goes first?

[first.5 | normal | M&C §5.1, p. 185]
It's the sun sensor. The better arrow goes first. The magnetometer then only has to answer one small question. How far am I turned around the line to the sun?

[first.6 | normal | -]
Is it really that important? I tried it on the computer, with twenty thousand snapshots. The two arrows are seventy degrees apart. With the sun first, the typical error is one point one degrees. With the magnetic field first, it's one point five degrees.

[first.7 | normal | -]
And think about what this means. It's the same satellite, the same sensors, and the same measurements. You didn't buy anything. You only wrote two names in a different order, and your mistake got smaller by more than a quarter.

[first.8 | normal | M&C §5.1, p. 184]
But also look at the good answer. One point one degrees. The sun sensor has only a tenth of a degree. So most of this error comes from the magnetometer. The turn around the line to the sun is only as good as your second arrow.

[first.9 | normal | M&C §5.1, p. 184; M&C §5.2, p. 186]
So when is Triad good enough? When you have exactly two arrows, and one of them is much better than the other one. It has flown on many satellites, because it's fast, and it's hard to break.

[first.10 | normal | M&C §5.2, p. 186]
But now take a star tracker. It sees ten stars in one photo, and all of them are equally good. Triad takes two of them, and it throws away the other eight. That hurts. We can do better.

[first.11 | key | M&C §5.1, p. 185]
Triad trusts its first arrow completely. So the best sensor goes first. And it can only use two arrows, no matter how many you have.

## best | The best fit

[best.1 | normal | -]
Let's go back to your hill. This time you have three landmarks. A church, a lake, and a tower. And you want to know in which direction you're looking. For each landmark, you can work it out.

[best.2 | normal | -]
The church says, you're looking thirty degrees to the east of north. The lake says thirty four. The tower says twenty nine. They don't agree, but they're close. Who's right? Probably nobody. So we look for the direction that makes all three as happy as possible.

[best.3 | normal | -]
We need a number for how unhappy they are. Let's try a guess. Forty degrees. Then the church is ten degrees off, the lake is six degrees off, and the tower is eleven degrees off. You know what comes now, from Gauss and his least squares. We square the gaps, and we add them up. One hundred, plus thirty six, plus one hundred and twenty one. That's two hundred and fifty seven.

[best.4 | normal | -]
Now another guess. Thirty one degrees. The gaps are one, three, and two. The squares are one, nine, and four. That's fourteen. Much better. And you can try as long as you want, you won't find a better one.

[best.5 | normal | M&C §5.2, p. 186]
And that's the whole idea. For every possible turn, you can compute how badly it fits. This number is called the loss. And the best attitude is the turn with the smallest loss.

[best.6 | normal | M&C §5.2, p. 186, Eq. (5.7)]
In nineteen sixty five, Grace Wahba wrote this down for the full attitude, in three dimensions. Take an arrow of the map, and turn it with A. Compare it with the measured arrow. Take the length of the gap, and square it. Then add up all the arrows. We're looking for the rotation A that makes this sum as small as possible. Today, everybody calls it Wahba's problem.

[best.7 | question | -]
But not all landmarks are equally good. The church is close and clear. The lake is far away, in the haze, and its error is three times larger. How much should the lake count?

[best.8 | normal | M&C §5.5.2, pp. 206–207, Eq. (5.112)]
Nine times less. You know this from the first lecture on estimation. The weight is one over sigma squared. Three times the error means a ninth of the weight. In Wahba's formula, every gap gets such a weight, and we call it w.

[best.9 | normal | -]
For our hill, that changes the answer. The lake said thirty four, and now it has less to say. The best direction moves from thirty one to twenty nine point seven degrees. The lake can still pull a little bit. But the church and the tower decide.

[best.10 | normal | M&C §5.2, p. 186]
And it doesn't matter how many arrows you have. Two, ten, or a thousand. Everyone gets a weight, and everyone gets a voice.

[best.11 | normal | -]
Is it worth it? Let's take a small camera with ten stars, and every star has an error of five arcseconds. If we only take two of the stars and use Triad, the typical error is more than fifty arcseconds. With all ten stars, and Wahba, it's sixteen. That's three times better, with the same photo.

[best.12 | key | M&C §5.2, p. 186, Eq. (5.7)]
Wahba's problem says, find the rotation that makes the sum of all squared gaps as small as possible. And a good sensor counts more than a bad one.

## wish | One box for all arrows

[wish.1 | normal | -]
So how do we find this rotation? On the hill, you can simply try all the directions. There are only three hundred and sixty degrees. But in three dimensions, there are three angles. If you try every degree of every angle, that's tens of millions of tries. For one photo. We need something smarter.

[wish.2 | normal | M&C §5.2, p. 186, Eq. (5.8)]
The first trick is small, but it's very nice. Both arrows have the length one. So when is the gap between them small? When they point in the same direction. And you know a number that measures this. That's called the dot product.

[wish.3 | normal | M&C §5.2, p. 186, Eq. (5.8)]
If the two arrows lie on top of each other, the dot product is one, and the gap is zero. At a right angle, the dot product is zero. So instead of a small gap, we can ask for a large dot product. It's the same question. But now it's much easier, because the square is gone.

[wish.4 | normal | M&C §5.2, p. 186, Eqs. (5.9) and (5.11)]
And now comes the second trick. Every pair of arrows makes a small table. You multiply every number of b with every number of r. That's three times three, so nine numbers. You multiply the table with the weight. And then you add up all the tables. The result is called B. The attitude profile matrix.

[wish.5 | normal | -]
What does this table mean? Let's take an easy pair. The satellite sees the sun exactly on its first axis. And on the map, the sun is exactly on the second axis. Then the table has a single one in it. In the first row, and in the second column. All the other numbers are zero.

[wish.6 | normal | -]
And that's a wish. It says, dear attitude matrix, please have a large number at this place. Because then the first axis of the body will point where the second axis of the map is. So every arrow writes its wish on the same piece of paper. And B is the wish list.

[wish.7 | normal | M&C §5.2, pp. 186–187, Eqs. (5.12)–(5.13)]
So could we just take B as our attitude? Almost. If the measurements are perfect, and you have three arrows at right angles with the same weight, then B really is the attitude. But with errors, B is a bit crooked. It isn't a clean rotation anymore. So Wahba's problem asks, which clean rotation is closest to the wish list?

[wish.8 | normal | -]
And did you notice what happened? We can have ten arrows, or a thousand. In the end, there are always just nine numbers. Every star in every photo, all in one small box.

[wish.9 | normal | M&C §5.2, p. 186, Eqs. (5.9) and (5.11)]
In symbols, we have to make the trace of A times B transposed as large as possible. The trace is the sum along the diagonal. In words, compare your attitude with the wish list, number by number, and add up how well they agree. This number is called the gain.

[wish.10 | key | M&C §5.2, p. 186, Eqs. (5.9) and (5.11)]
So a small loss is the same thing as a large gain. And all the arrows, with all their weights, fit into one box with nine numbers. That's the matrix B.

## peak | The top of the hill

[peak.1 | normal | -]
Now we have to find the rotation with the largest gain. But A is a difficult guest. It has nine numbers, and they have to follow strict rules. All the columns have the length one, and they stand at right angles to each other. How do you search, when almost every step breaks a rule?

[peak.2 | question | -]
You've met this problem in module one. Do you remember what we used, to get rid of all these rules?

[peak.3 | normal | M&C §5.3.1, p. 187]
The quaternion. It has only four numbers, and only one rule. Its length is one. And that was the idea of Paul Davenport. He said, let's write A with a quaternion, and look for the best quaternion.

[peak.4 | normal | M&C §2.9.3, p. 46; M&C §5.3.1, p. 187, Eqs. (5.16)–(5.17)]
And here we're lucky. In every entry of A, you find only products of two quaternion numbers. For example q one times q two. So the gain has the same form. It's q transposed, times some matrix K, times q. And K has four rows and four columns.

[peak.5 | normal | M&C §5.3.1, pp. 187–188, Eqs. (5.17)–(5.18)]
What's inside K? Only numbers from B. A big block in the corner, the trace of B in the other corner, and a small vector called z. For z, you have to be careful with the signs, because they depend on the convention. You'll find them yourself, in the lesson.

[peak.6 | normal | -]
So now the question is this. For which q of length one is q transposed K q the largest? Let's look at a small brother of this problem. A matrix with only two rows. Two and one in the first row, and one and two in the second row.

[peak.7 | normal | -]
And our q is an arrow in the plane, with the length one. So its tip runs around a circle. Let's start in the direction one, zero. We compute q transposed K q, and we get two. Now we turn the arrow slowly. The number grows. And at forty five degrees, it reaches three. After that, it goes down again.

[peak.8 | normal | -]
Now look at this special direction. If I multiply the matrix with this arrow, something nice happens. The new arrow points in exactly the same direction. It's only three times as long. And you know what we call that.

[peak.9 | normal | -]
An eigenvector. And the factor three is its eigenvalue. And three is also the value on the top of our hill. That's not an accident. On the top of the hill, a small step to the side doesn't change the height. And this happens exactly in the direction of an eigenvector.

[peak.10 | normal | M&C §5.3.1, p. 188, Eqs. (5.19)–(5.23)]
With four rows, you can't draw the picture anymore, but it works in the same way. K has four eigenvectors. You take the one with the largest eigenvalue. And that's it. It's the best quaternion, for all your arrows, and all your weights.

[peak.11 | normal | M&C §5.3.1, pp. 187–189]
Take a moment for this. We had a search over all possible attitudes. And now there's no search left. There's no first guess, there are no small steps, and you can't get stuck on the wrong hill. One matrix, one eigenvector, done. This is called Davenport's q method.

[peak.12 | normal | M&C §5.3.1, p. 189]
And what if the two largest eigenvalues are the same? Then there are two directions that are equally good, and everything between them too. So there's no single answer. Do you remember the spit? If all your arrows point along one line, that's exactly what happens. The mathematics tells you honestly that it can't know.

[peak.13 | key | M&C §5.3.1, p. 188, Eq. (5.23)]
The best quaternion is the eigenvector of K with the largest eigenvalue. No first guess, and no search.

## quest | A race against the computer

[quest.1 | normal | M&C Ch. 1, p. 2; M&C §5.3.2, p. 189]
In nineteen seventy eight, Davenport's method worked for a big telescope in space, that looked for X rays. But one year later came a satellite called Magsat. It was going to make a map of the magnetic field of the earth. And it needed its attitude much more often.

[quest.2 | normal | M&C Ch. 1, p. 2; M&C §5.3.2, p. 189]
Too often for the computers of that time. Finding the eigenvectors of a matrix with four rows was hard work, even for the big machines on the ground. So Malcolm Shuster looked for a shortcut.

[quest.3 | normal | M&C §5.3.2, pp. 190–191]
His idea was this. We don't need all four eigenvectors. We need only one of them, and only the largest eigenvalue. And we already know roughly how large it must be. So he starts there, and he takes one or two small steps with Newton's method. You know that method from module three, from the equation of Kepler.

[quest.4 | normal | M&C Ch. 1, p. 2; M&C §5.3.2, p. 189]
This method is called Quest, and it's still the one that's used the most for Wahba's problem. It gives the same answer as Davenport, just with less work.

[quest.5 | question | -]
And what should you use today? Your laptop is a bit faster than a computer from nineteen seventy nine.

[quest.6 | normal | M&C §5.3.1, p. 189]
If you have a good eigenvalue solver, and in Python you do, then take Davenport's method. The book says that it's still the best choice. It's hard to break, and it's a few lines of code.

[quest.7 | normal | -]
But how do you know that your lines are right? Especially these signs in the vector z. Here's a trick that you can use for the rest of your life. You have two ways to compute the same number. The trace of A times B transposed, and q transposed K q. So take a random q, compute both, and compare. Do it a hundred times.

[quest.8 | normal | -]
If they agree every time, your K is right. If you have a sign wrong, they won't agree, and you see it at once. You don't need the solution for this, and you don't need a teacher.

[quest.9 | key | M&C §5.3.1, p. 189]
Quest was a clever shortcut for slow computers. Today, Davenport's method is simple and safe. And you check your own K with random quaternions.

## good | How good is the answer?

[good.1 | normal | -]
You have the best attitude for your arrows. But the best isn't always good. So how large is the error? And can you know it before you fly?

[good.2 | normal | M&C §5.5.2, pp. 206–207, Eq. (5.114)]
Let's ask what a single arrow knows. Take a pencil, and point it at the wall. If you tilt it to the left, you see it. If you tilt it up, you see it. But if you roll the pencil between your fingers, the tip stays where it is. So an arrow knows two things about a turn, and it's blind for the third.

[good.3 | normal | M&C §5.5.2, pp. 206–207, Eq. (5.114)]
In numbers, this is one over sigma squared, for the two directions that it can see. And zero, for the direction that it can't see. Remember the information from the last module? It's the same thing. A small sigma means much information.

[good.4 | normal | M&C §5.5.2, pp. 206–207, Eqs. (5.113)–(5.114)]
And information is easy, because you can add it. Every arrow brings its own little matrix. You add them all up, and you turn the sum around. You take the inverse. And that's the covariance of your attitude error.

[good.5 | normal | M&C §5.5.2, p. 207, Eq. (5.114)]
Look at what you need for this formula. The directions of the arrows, and their sigmas. You don't need a single measurement. So you can do it at your desk, years before the launch.

[good.6 | question | -]
Now a question. You have two star cameras, and both are equally good. You can mount them side by side, so that they look almost in the same direction. Or you can mount them at a right angle. Which one is better?

[good.7 | normal | -]
Try it with a broom. Hold it with both hands, but keep your hands close together. The other end of the broom wobbles around. Now move your hands far apart. And suddenly the broom is calm.

[good.8 | normal | M&C §5.5.3, pp. 207–208, Eq. (5.120)]
It's the same with arrows. If they're at a right angle, then each arrow sees what the other one can't see. If they're close together, both of them are almost blind for the same turn. The turn around their common direction.

[good.9 | normal | -]
Let's compute it for two arrows with the same error. At a right angle, this worst error is as large as the error of one arrow. At twenty degrees, it's four times larger. And at five degrees, it's sixteen times larger. Nobody changed the sensors. Only the angle.

[good.10 | normal | M&C §5.5.3, pp. 207–208, Eq. (5.120)]
And now you also understand the star tracker from the last lecture. All its stars are in one small photo, so all its arrows are close together. That's why it's so weak around its line of sight.

[good.11 | normal | -]
So if you have two star cameras on your satellite, let them look in very different directions. What the one can't see, the other one can.

[good.12 | key | M&C §5.5.2, p. 207, Eq. (5.114); M&C §5.5.3, pp. 207–208, Eq. (5.120)]
An arrow is blind for a turn around itself. Add up the information of all arrows, take the inverse, and you have the covariance. And arrows that are far apart are worth more than arrows that are close together.

## trap | Two answers that are both right

[trap.1 | normal | -]
In the lesson, you compare your code with a library. There's a function in Python that solves Wahba's problem too. And that's a good idea. But many people do this, and then they lose an evening. So let me show you the trap.

[trap.2 | normal | -]
You compare your quaternion with the quaternion of the library. And it's different. The first three numbers have the wrong sign. So you search in your K, and in your B, and you find nothing. Because there's nothing to find.

[trap.3 | normal | SciPy documentation, Rotation.align_vectors; lesson]
Your quaternion says how to change the axes. You know this from module one. The library thinks of a quaternion that turns the arrow, while the axes stand still. That's the same turn, but in the opposite direction. So one quaternion is the conjugate of the other one. Both are right.

[trap.4 | normal | -]
And there's a second one. A quaternion, and the same quaternion with a minus in front of all four numbers, are the same attitude. The eigenvalue solver doesn't know which one you like. So sometimes you get the one, and sometimes the other one.

[trap.5 | normal | SciPy documentation, Rotation.align_vectors; lesson]
So don't compare quaternions. Compare the matrices. If you give the library the body arrows first, and then the arrows of the map, its matrix is exactly your A. If the matrices agree, you're done, and you can go to bed.

[trap.6 | normal | M&C Ch. 5, p. 183]
And one last thing, which no formula will tell you. The map must be right too. The magnetic field over Brazil isn't the field over Norway. And ten minutes later, your satellite is thousands of kilometres away. If you use an old map, Wahba gives you the best fit to the wrong map.

[trap.7 | key | -]
Compare matrices, not quaternions. And make sure that the sensor and the map talk about the same place, and the same moment.

## recap | What stays

[recap.1 | normal | M&C §5.1, p. 184]
Let's go back to the hill with your map. One landmark isn't enough, because you can still turn around it. Two landmarks that aren't in the same direction give you everything.

[recap.2 | normal | M&C §5.1, p. 185]
Triad builds two corners, and puts one into the other. It's quick and simple. But it believes the first arrow, so give it the best one.

[recap.3 | normal | M&C §5.2, p. 186, Eqs. (5.7) and (5.11); M&C §5.3.1, p. 188, Eq. (5.23)]
Wahba asks for the best fit to all arrows, with a weight for each. All of them go into one box, called B. From B, you make K. And the eigenvector with the largest eigenvalue is your attitude.

[recap.4 | normal | M&C §5.5.2, p. 207, Eq. (5.114)]
And how good it is, you can see from the geometry. Think of the broom. Hands far apart.

[recap.5 | question | -]
But something is missing. This satellite takes a photo, finds its attitude, and forgets everything. Then it takes the next photo, and starts from zero again. And in between, it's blind. But it also has a gyro, that sees every little move. Why don't we use both?

[recap.6 | normal | -]
A great number of satellites do exactly that. The gyro carries the attitude from one moment to the next. The arrows correct it, again and again. And on the way, the filter even finds the bias of the gyro. It has a complicated name, and it's the heart of this whole course. We build it in the next lecture.
