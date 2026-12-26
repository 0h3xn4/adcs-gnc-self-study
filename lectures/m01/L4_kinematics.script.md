# m01.L4 Attitude kinematics and integration

## open | Attitude kinematics and integration

[open.1 | normal | -]
Imagine that your spacecraft is taking a long picture of a distant galaxy. In the middle of it, the star tracker goes blind, because something bright has moved into its view. For the next minute, it gives you no attitude at all. But the picture is still running, and the telescope has to stay on its target.

[open.2 | normal | M&C §4.7, p. 140]
What do you still have? You have the last good attitude, and you have the gyros. Gyros don't tell you where you are pointing. They tell you how fast you are turning. So the question is this. If you know where you started, and how fast you turned at every moment, can you work out where you are now?

[open.3 | normal | -]
You know this problem from a car in a long tunnel. The navigation system loses the satellites, but it knows where you entered, and it knows your speed. So it keeps moving the little arrow along the road. That works well for a while, and then the errors add up. For attitude it is the same, only that turns are more complicated than kilometres.

[open.4 | normal | M&C §6.2.2, p. 251]
An attitude filter does this all the time, whether the star tracker is blind or not. In between two measurements, it moves the attitude forward with the gyros. So what you learn today is not an emergency plan. It is one half of the filter that you will build in Module six.

[open.5 | normal | -]
Let me pick up what we need. In lesson one we built the attitude matrix, and found out that every attitude is one turn about one axis. In lesson three we packed that turn into a quaternion, with the sine and the cosine of half the angle. And we combined two turns with the quaternion product, the first one on the right and the new one on the left. Today that last rule does most of the work.

[open.6 | key | -]
By the end, you will be able to do four things. Explain what the three numbers of a gyro mean. Write down the equation that tells you how a quaternion changes with time. Move an attitude forward exactly when the rate is constant, and very accurately when it is not. And recognise two traps that let the attitude drift away without any warning.

## rate | 1 · What a gyro really tells you

[rate.1 | normal | -]
Let's begin with the word rate. If a spacecraft turns by one degree every second about its vertical axis, its rate is one degree per second. That is easy. But a spacecraft can turn about any axis, so we need to say two things. How fast is it turning, and about which axis?

[rate.2 | normal | M&C §3.1.1, pp. 68–69, Eq. (3.4)]
We put both into one arrow, and we call it omega. The arrow points along the axis of the turn, in the direction that your right thumb shows when your fingers curl with the motion. And its length is the speed of the turn. A long arrow means a fast turn. No arrow means no turn at all.

[rate.3 | normal | M&C §3.1.1, pp. 68–69; §3.2, p. 71]
Like every arrow, omega gets its numbers from the axes we choose. The gyros are bolted to the spacecraft, so they measure along b one, b two and b three. In this course, omega is always the rate of the body, seen from the reference frame, and its numbers are always body numbers. Please keep that in mind. It will decide whether we multiply from the left or from the right.

[rate.4 | normal | -]
Here is the example that we will use today. The gyros show zero point three, zero, and zero point four. The unit is radians per second, because all the formulas need radians. How fast is the spacecraft turning? The length of the arrow is the square root of zero point zero nine plus zero point one six. That is zero point five. So it turns by half a radian per second, which is about twenty nine degrees.

[rate.5 | normal | -]
And about which axis? Divide the arrow by its length, and you get zero point six, zero, zero point eight. So the axis lies between b one and b three, a little closer to b three. This is quite a fast turn. Most spacecraft turn far more slowly, but in a picture you can see it better.

[rate.6 | normal | M&C §4.7, p. 140]
There are two kinds of gyros. The first kind gives you the rate itself. The second kind adds up the turn and gives you a small angle for every time step. For our mathematics this makes little difference, because a rate times a short time is a small angle.

[rate.7 | normal | M&C Ch. 3, p. 67]
One more word, because you will meet it often. The question how a known rate changes the attitude is called kinematics. It does not ask why the spacecraft is turning. As soon as torques and masses come in, we call it dynamics, and that is Module two. Today we simply believe the gyros.

[rate.8 | key | -]
The rate is an arrow. Its direction is the axis of the turn, and its length is the speed. The gyros give you its three numbers along the body axes.

## small | 2 · One very small turn

[small.1 | normal | -]
How can we get from a rate to a new attitude? A whole minute of motion looks hopeless at first, because the rate may change all the time. So we use an old trick. We cut the time into very short pieces, and look at just one of them.

[small.2 | normal | M&C §3.1.1, p. 68, Eq. (3.2)]
Take a tenth of a second. In that time, the rate has no chance to change much, so we treat it as constant. The spacecraft then makes one tiny turn. The axis is the axis of omega, and the angle is the speed times the time. For our example, that is zero point five times zero point one, so zero point zero five radians, or about three degrees.

[small.3 | question | -]
We had an attitude before this tiny turn, and we want the attitude after it. Both are matrices, and so is the tiny turn. On which side of the old attitude does the tiny turn belong?

[small.4 | normal | M&C §3.1.1, p. 68, Eqs. (3.1)–(3.2)]
It belongs on the left, because it is the newest turn. That is the rule from lesson one. And it fits the gyros too. A matrix on the left works on numbers that are already body numbers, and our rate is given in body numbers. So the new attitude is the tiny turn, times the old attitude.

[small.5 | normal | M&C §2.10, p. 59, Eq. (2.180); §3.1.1, p. 68, Eq. (3.2)]
What does the matrix of a tiny turn look like? Remember the formula with the axis and the angle. It had a cosine, a sine and one minus a cosine. For a very small angle, the cosine is almost one, and the sine is almost the angle itself. So the matrix is nearly the identity. Only a small piece is taken away, the cross product matrix of omega, times the short time.

[small.6 | normal | M&C §3.1.1, p. 68, Eqs. (3.1)–(3.3)]
Now ask how much the attitude has changed. Take the new matrix, minus the old one, and divide by the time. The identity drops out, and what remains is a wonderfully short equation. The rate of change of A is minus the cross product matrix of omega, times A.

[small.7 | plain | -]
And why the minus sign? You know it from the train. When the train starts to move to the right, the station seems to move to the left. When the spacecraft turns one way, all the stars drift the other way in its camera. The matrix describes what the spacecraft sees, so it gets the minus.

[small.8 | key | M&C §3.1.1, p. 69]
In a very short time, every motion is one tiny turn. It is the newest turn, so it goes on the left. That single idea gives us the equation of motion for the attitude.

## quat | 3 · The quaternion equation

[quat.1 | normal | -]
The matrix equation is correct, but it has to update nine numbers, and you have to watch six conditions. In lesson three we saw that four numbers do the same job. So let's repeat the same steps with a quaternion. You will see that nothing new happens.

[quat.2 | normal | M&C §2.10, p. 59, Eq. (2.184); §3.2.1, p. 71, Eq. (3.17)]
First, we need the quaternion of the tiny turn. The vector part is the axis times the sine of half the angle. For a tiny angle, the sine is the angle itself. So the vector part is just one half, times omega, times the short time. The scalar part is the cosine of half the angle, and for a tiny angle that is one.

[quat.3 | normal | -]
Let's check how good this is, with our numbers. Half of omega times a tenth of a second is zero point zero one five, zero, and zero point zero two. The exact quaternion has the same first three numbers, down to the fifth digit. And the last number is zero point nine nine nine seven, instead of one. So for a turn of three degrees, the short form is already very good.

[quat.4 | normal | M&C §3.2.1, p. 71, Eq. (3.17)]
Now combine it with the old attitude, with the tiny turn on the left. The tiny quaternion has two parts, the one at the end, and the small vector part. The part with the one doesn't change anything, so it returns the old quaternion. The small part adds a little bit to it.

[quat.5 | normal | M&C §3.2.1, p. 71, Eq. (3.18)]
Take away the old quaternion, divide by the time, and there it is. The rate of change of q is one half, times omega, times q. Omega is written here as a quaternion, with its three numbers in the vector part and a zero at the end. And the cross in the circle is the product of our book, the one from lesson three.

[quat.6 | normal | -]
The one half comes from the half angle, and nothing else. If the spacecraft turns with one degree per second, the angle inside the quaternion grows with half a degree per second. You saw that on the circle, where the point moved half as fast as the spacecraft.

[quat.7 | normal | M&C §3.2.1, p. 71, Eq. (3.18); §3.2.5, p. 75]
Now compare this with lesson two. There, the speeds of yaw and roll had the cosine of the pitch angle below the line, and near ninety degrees they ran away to infinity. Here nothing is below a line. There is no sine and no cosine. There are only products of the rate with the four numbers. Whatever the attitude is, this equation behaves well.

[quat.8 | normal | M&C §3.2.1, p. 71, Eq. (3.20)]
You can also sort the same equation in another way. The numbers of q go into a table with four rows and three columns, and you multiply that table by omega. The lesson asks you to write down this table yourself. And in derivation D six, you find the rate of the last number, q four. Do it on paper. It is only a few lines, and it shows you nicely what happens to the scalar part.

[quat.9 | key | -]
A quaternion changes with one half, times omega, times q. The equation is short, it needs no sine and no cosine, and it works for every attitude.

## circle | 4 · A picture of the motion

[circle.1 | normal | -]
Let's look at what this equation does. We take the simplest motion, a steady turn about the vertical axis, with half a radian per second. On the right you see our circle again. The scalar part goes to the right, and the vector part goes upwards.

[circle.2 | normal | M&C §2.9.3, p. 45, Eq. (2.124); §3.2.1, p. 71, Eq. (3.18)]
The point runs along the circle. The small green arrow at the point is the rate of change that our equation gives us. It is like the direction of a car on a round track. It always points along the track, never towards the middle and never away from it.

[circle.3 | question | -]
What does that mean for the length of the quaternion? Remember, the length is the distance of the point from the middle.

[circle.4 | normal | M&C §3.2.1, p. 71, Eq. (3.19)]
The length can't change. The arrow is perpendicular to the line from the middle to the point. So the motion is always sideways, and the distance stays exactly one. In mathematics, the dot product of q with its own rate of change is zero. That holds for every motion, also when omega jumps around wildly.

[circle.5 | normal | -]
This is good to know for two reasons. It tells you that the equation is healthy. If you start with a proper attitude, you will always have a proper attitude. And it gives you a free test for your software. If your numbers leave the circle, then the mathematics is not to blame. It is the way you compute it.

[circle.6 | key | -]
The true motion keeps the length of the quaternion at exactly one. If the length changes in your computer, you are looking at an error of the calculation.

## exact | 5 · When the rate is constant

[exact.1 | normal | -]
Now we want to go forward in time. There is one case where we can do it without any error at all. That is when the rate stays constant during the step, in size and in direction.

[exact.2 | normal | M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61)]
Then the motion is one single turn about one fixed axis, and we already know how to describe that. The axis is omega, divided by its length. The angle is the length of omega, times the time. Take half of that angle, put the sine and the cosine in the right places, and you have the quaternion of the step. Then multiply, with the step on the left.

[exact.3 | normal | -]
With our numbers, a tenth of a second gives an angle of zero point zero five radians. The quaternion of the step is zero point zero one five, zero, zero point zero two, and zero point nine nine nine seven. You multiply it with the old attitude, and that is the new one.

[exact.4 | normal | -]
We never said that the step has to be small. If the rate really is constant, you can take the whole minute in one single step. Sixty seconds, with half a radian per second, makes thirty radians. That is almost five full turns. One product of two quaternions, and you are there, without any error except rounding.

[exact.5 | normal | Solà 2017, §4.6.2, p. 52]
There is another advantage. The quaternion of the step has the length one, because it is a real turn. The old attitude has the length one too. And the product of two such quaternions again has the length one. So this method stays on the circle all by itself.

[exact.6 | question | -]
There is one case where this recipe breaks in your computer, and that's the most harmless motion you can think of. Can you find it?

[exact.7 | normal | M&C §2.7, p. 39, Eq. (2.90)]
It is no motion at all. If omega is zero, its length is zero, and to find the axis you divide zero by zero. The result is not a number. It spreads into the attitude, and from there into everything else. The right answer would have been so simple. No turn, so the step is the identity quaternion. Your function has to notice this case, and the grader will ask for it.

[exact.8 | normal | M&C §6.2.2, p. 251, Eq. (6.60)]
Real gyros give you a new rate many times per second, and between two readings you often treat it as constant. Then this exact step is all you need. The filter in our main book does it in just this way. In the lesson you will write this function yourself, and it needs only about ten lines.

[exact.9 | key | -]
With a constant rate, the step is one turn about a fixed axis. Build its quaternion, multiply it from the left, and take care of the case where nothing turns.

## vary | 6 · When the rate changes

[vary.1 | normal | -]
But what if the rate changes during the step? In a simulation, you often want longer steps to save time, and torques change the rate while you are inside the step. Then our recipe is only an approximation. We need a method that can follow a changing rate.

[vary.2 | normal | Vallado §8.5, p. 528, Eq. (8-5)]
Let's think about a car once more. You want to know how far you will get in one hour, but you may only look at the speedometer. The simplest way is to look once, at the start, and to assume that you keep that speed for the whole hour. This is called the Euler method. If you were just leaving a car park when you looked, the answer will be terrible.

[vary.3 | normal | -]
Here is the same thing with numbers. Take a quantity that always grows as fast as it is large. It starts at one. So at the start it grows with a speed of one. If you keep that speed for one second, you end up at two. But the true answer is two point seven two, because the quantity gets larger, and so it grows faster and faster.

[vary.4 | normal | Vallado §8.5, pp. 528–529, Eq. (8-6)]
A better way is to look at the speedometer several times. A famous method of this kind was presented around nineteen hundred, by Carl Runge and Wilhelm Kutta. It looks four times in each step. Once at the start, twice in the middle, and once at the end.

[vary.5 | normal | Vallado §8.5, p. 529, Eq. (8-6)]
Of course we don't know the middle yet, because we haven't been there. So we use what we have. With the first speed, we take a trial step to the middle, and look at the speed there. With this second speed, we go back to the start, take a new trial step to the middle, and look again. With the third speed, we go all the way to the end, and look one last time. Then we take an average of the four speeds, in which the two from the middle count double.

[vary.6 | normal | -]
For our example, the four speeds are one, one point five, one point seven five, and two point seven five. The average, with the middle ones counted twice, is one point seven one. We started at one, so we end at two point seven one. The true answer was two point seven two. With four looks at the speedometer, almost the whole error is gone.

[vary.7 | normal | Vallado §8.5, p. 529]
The method is called Runge Kutta of fourth order. The order tells you how quickly the error goes down when you make the steps smaller. Fourth order means that with half the step, the error becomes about sixteen times smaller. You pay twice the work and you get sixteen times the accuracy. That is an excellent bargain.

[vary.8 | normal | -]
For our attitude, we do exactly the same. The quantity is the quaternion, and its speed is our equation, one half times omega times q. In each of the four looks, you have to use the rate at that moment, at the start, in the middle and at the end. A common mistake is to use the rate from the start four times. The program runs, and nobody complains, but most of the accuracy is lost.

[vary.9 | normal | -]
In the lesson notebook, you will measure this yourself. You cut the step in half a few times, and you draw the error against the step, on axes that both count in powers of ten. Before you run it, write down which slope you expect for each method. It is a small thing, but it is how professionals find out whether an integrator is really correct.

[vary.10 | key | -]
When the rate changes inside a step, look at it more than once. Runge Kutta looks four times, and with half the step, its error becomes about sixteen times smaller.

## norm | 7 · Staying on the circle

[norm.1 | normal | -]
We said that the true motion never leaves the circle. Our exact step stays on it as well. But Runge Kutta doesn't know anything about circles. It just adds four pieces together. So let's look at the length of the quaternion after many steps.

[norm.2 | normal | -]
Here is a spacecraft whose rate changes all the time. We integrate for one minute, with steps of half a second. At the end, the length is no longer one. It is one point zero zero zero seven. That does not look dramatic. But it grows with time, and a real mission lasts longer than a minute.

[norm.3 | normal | -]
What does a wrong length do? Remember that every entry of the matrix is a product of two quaternion numbers. So if the quaternion is too long by a tiny part, the matrix stretches every vector by twice that part. It is not a pure turn any more. The first test from lesson one, the matrix times its transpose, would fail.

[norm.4 | normal | Solà 2017, §4.6.2, p. 52; M&C §6.2.2, Table 6.1, p. 250]
The repair takes one line. Compute the length, and divide the four numbers by it. This is called normalizing. In this course, we do it after every step. It costs almost nothing, and then you never have to think about it again. The filter in our main book does it too, right after a new measurement has been used.

[norm.5 | question | -]
Now be careful. Suppose the length is perfect, exactly one after every step. Does that mean that your attitude is correct?

[norm.6 | normal | -]
It doesn't. Dividing by the length brings the point back onto the circle, but not to the right place on the circle. An attitude can have a perfect length, and still be ten degrees off. So a wrong length is a warning, but a good length is not a proof. To know how accurate you are, you have to compare with something better, for example with the same calculation in much smaller steps.

[norm.7 | normal | -]
There is a nice question at the end of the lesson. When you use the simple Euler method on a quaternion, the length always grows, and it never shrinks. You have already seen everything that you need for the answer. Draw the circle, draw the arrow, and take one step.

[norm.8 | key | -]
After every step, divide the quaternion by its length. That keeps it a valid attitude. But it does not tell you whether it is the right one.

## coning | 8 · The motion that fools the gyros

[coning.1 | normal | -]
We finish with something that surprises even experienced engineers. Try this with me. Let your right arm hang down, with the thumb pointing forward. Keep your wrist stiff. Now lift the arm sideways, up to the shoulder. Then swing it to the front, until it points straight ahead. And then lower it again.

[coning.2 | normal | -]
The arm is back where it started, but look at your thumb. It pointed forward before, and now it points towards your body. Your hand has turned by ninety degrees about the arm. And yet at no moment did you twist your arm. A gyro that measures only the twist would have shown zero the whole time.

[coning.3 | normal | M&C §2.1, p. 18; §2.7, p. 38]
That is no magic. It is the same thing that we saw with the book. The order of turns matters, and in general they do not cancel, even if each one is undone later. When the axis of the motion keeps changing, small turns about two axes can leave behind a turn about the third.

[coning.4 | normal | Blaha & Gilmore 1973, §4.3.5.c, p. 4-20]
On a spacecraft or a rocket, vibration can do this. Imagine that the body swings a little about b one, and also about b two, but a quarter of a period later. Then the third axis doesn't swing back and forth. It draws a small cone in space. That is why engineers call it coning.

[coning.5 | normal | -]
Let's compute it. The rate arrow has a length of half a radian per second, and it turns around in the plane of b one and b two. The rate about b three is zero, all the time. Over a full cycle, the averages of the other two are zero as well. So you might expect that nothing is left. But after four cycles, the body has turned by forty four degrees, and mostly about the third axis.

[coning.6 | normal | -]
Now think about what a careless program does. It takes the average rate over a long step. The average is zero, so it says that the spacecraft hasn't turned. The gyros worked perfectly, and the attitude is still wrong by forty four degrees. And the length of the quaternion is exactly one, so there is no warning.

[coning.7 | normal | Blaha & Gilmore 1973, §3.2.3, p. 3-11; §5.2.2.a, pp. 5-15 and 5-21]
In the nineteen seventies, the Draper Laboratory studied this in a program for NASA. They mounted body-fixed gyros inside a set of rings, and let the rings swing about two axes at the same time. In their main tests, a computer updated a quaternion a hundred times per second, and the program contained a correction for coning. What remained of the error became larger when the shaking was faster, and when the steps were longer.

[coning.8 | question | -]
Suppose you can't change the gyros, and you can't stop the vibration. What can you do in your software?

[coning.9 | normal | -]
You can take shorter steps, so that the rate arrow has hardly moved within one step. Then every small turn has the right axis, and the order is correct. Or you can keep the long steps, and add a correction that knows how the axis has moved, as the people at the Draper Laboratory did. The last test of the grader is a coning motion, so your integrator will have to prove itself there.

[coning.10 | key | -]
If the axis of a motion keeps changing, turns do not simply add up. An average rate of zero does not mean that the spacecraft has not turned.

## recap | Recap

[recap.1 | normal | -]
Let's go back to the telescope with the blind star tracker. You had the last good attitude, and the gyros told you how fast you were turning. Now you know how to get from one to the other.

[recap.2 | normal | M&C §3.1.1, p. 68; §3.2.1, p. 71]
The rate is an arrow, along the axis of the turn. In a short time, it makes one tiny turn, and this newest turn goes on the left. From that we got the equation for the quaternion. One half, times omega, times q. It keeps the length at one, and it never locks.

[recap.3 | normal | M&C §6.2.2, p. 251; Vallado §8.5, p. 529]
When the rate is constant, one single turn gives you the exact answer. When it changes, Runge Kutta looks four times per step. After each step, you divide by the length. And when the axis itself moves around quickly, you take short steps, because averages can lie.

[recap.4 | normal | -]
Now it's your turn. Do derivation D six on paper, and then write the four functions. In the notebook, you compare three methods on a coning motion. Write down your prediction first, and then look at the curves.

[recap.5 | normal | -]
With this lesson, Module one is complete. You can describe an attitude with a matrix, with angles and with a quaternion, and you can move it through time. The exam of this module will ask you about all four lessons.

[recap.6 | normal | -]
But one question is still open. Today we simply believed the gyros. Why does a spacecraft turn the way it does? Why can a body that nobody touches begin to wobble, all by itself? For that, we need its mass, and the way the mass is spread out. That is Module two. See you there.
