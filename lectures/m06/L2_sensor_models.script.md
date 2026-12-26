# m06.L2 Sensor models and Allan variance

## open | Ten hours in the dark

[open.1 | normal | Wheeler et al. 2022, §I, p. 1]
Imagine an airliner over the Pacific. It's night, and there are ten hours to go. And now the satellite navigation fails. No signal from outside. How does the crew know where they are?

[open.2 | normal | Wheeler et al. 2022, §I, pp. 1–2]
There's still a box on board, with gyros and accelerometers in it. A gyro feels how fast the plane turns. If you know the start, and you add up every little turn, you know which way you're pointing. And from that, you can work out where you are.

[open.3 | normal | -]
But every gyro is a little bit wrong. And if you add up something that's a little bit wrong, for ten hours, the mistake gets added up too.

[open.4 | normal | Wheeler et al. 2022, §I, p. 1]
On many routes over the ocean, the rule is ten nautical miles. After a ten hour flight, the plane has to be inside this distance, with ninety five percent certainty. That's one nautical mile per hour. So how good does the gyro have to be?

[open.5 | normal | -]
In the last lecture, we just said, sigma is five metres, and nobody asked why. Today we ask. Because your filter believes every number that you give it. If you tell it a fairy tale about the sensor, it'll be wrong, and it'll be proud of it.

[open.6 | question | -]
So where do these numbers come from? Can you measure them yourself?

[open.7 | key | -]
You can. And that's the plan for today. We look inside a gyro, and we write down its errors. We learn to read a datasheet. We measure the errors with a clever trick, the Allan variance. And then we meet three more sensors, that feel the ground, the magnetic field, and the stars.

## table | A gyro on the table

[table.1 | normal | -]
Let's start in the kitchen. Take a scale, one of those with a digital display. There's nothing on it, and it should say zero. But it says three grams.

[table.2 | normal | -]
That's an offset. It's there all the time, and it's the same for everything that you put on it. If you know it, you can subtract it. We call this a bias.

[table.3 | normal | -]
Now look closer. The last digit isn't quiet. It jumps up and down. Three, two, three, four, three. That's noise. You can't predict the next one, and you can't subtract it.

[table.4 | normal | -]
And if you come back after an hour, the scale says five grams. Nobody touched it. Maybe the kitchen got warmer. So the bias isn't fixed for ever. It wanders, very slowly.

[table.5 | normal | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32)]
A gyro does exactly the same. You put it on the table, and it doesn't turn. It should say zero. But it gives you a shaking line, a bit away from zero, and the middle of the line slowly wanders.

[table.6 | normal | M&C §4.7.1, p. 143, Eq. (4.31a)]
So we can write it down. The measured rate is the true rate, plus the bias, plus noise. The rate is called omega. The one with the little wave on top is the measured one. The bias is called beta. And the noise is called eta, with an index v.

[table.7 | normal | M&C §4.7.1, p. 143, Eq. (4.31b)]
And there's a second line, for the wandering. The change of beta is noise too. It's called eta, with an index u. So the bias gets a tiny random push, all the time. You know this from module five. That's a random walk.

[table.8 | question | M&C §4.7, p. 141]
By the way, one small trap. If you put a very good gyro on your table, it doesn't say zero, even without any error. Why not?

[table.9 | normal | M&C §4.7, p. 141; M&C §4.6, p. 139]
Because the table turns. The earth turns once per day, and that's about fifteen degrees per hour. A gyro feels every turn against the stars. A cheap one can't see it, because its noise is much larger. A good one sees it at once.

[table.10 | key | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32)]
So that's the whole gyro model, and it's the one that satellites use. The truth, plus a bias that wanders, plus noise that shakes. Two numbers describe it. How strong is the shaking? And how strong is the wandering?

## walk | Small errors add up

[walk.1 | normal | -]
What do these errors do to us? We don't want the rate. We want the angle. So we add up the rate, second by second.

[walk.2 | normal | -]
Let's first take only the noise. In each second, the gyro is a bit too high, or a bit too low. It's like a coin that you throw. Heads, one small step to the left. Tails, one small step to the right.

[walk.3 | normal | -]
You might think that it all cancels. And on average, it does. The average of all gyros stays at zero. But your own gyro doesn't. It walks away, and it doesn't come back on purpose. Nobody pulls it home.

[walk.4 | question | -]
Let's say that after one hundred seconds, the typical distance from zero is one. How large is it after four hundred seconds?

[walk.5 | normal | Wheeler et al. 2022, §III.A, p. 4, Eq. (7)]
It's two, and not four. The variance grows with the time. So sigma grows with the square root of the time. Four times as long, and twice as far. You can see it here, with two thousand simulated gyros.

[walk.6 | normal | Wheeler et al. 2022, §II, p. 4; M&C Example 6.2, p. 261]
That's why the strength of this noise has a strange name. It's called the angle random walk. And it has a strange unit too. Radians per square root of a second. If you multiply it with the square root of the time, you get an angle.

[walk.7 | normal | -]
Now the bias. A bias doesn't throw coins. It pushes in the same direction, again and again. So the angle error grows with the time itself. Four times as long, and four times as far. In the long run, the bias always wins.

[walk.8 | normal | M&C Example 6.2, p. 261]
And the bias itself wanders. The strength of this wandering is called the rate random walk, because now it's the rate that does the walking. Its symbol is sigma u. And the angle random walk is sigma v.

[walk.9 | normal | Wheeler et al. 2022, §I, p. 2]
Let's go back to our plane. On the ground below, one nautical mile is one sixtieth of a degree. So if a gyro drifts by only one hundredth of a degree per hour, that's a bit more than half a nautical mile, every hour. This is roughly where a gyro starts to be good enough for the ocean.

[walk.10 | normal | -]
One hundredth of a degree per hour. The hour hand of a clock moves three thousand times faster. That's how quiet such a gyro has to be.

[walk.11 | key | Wheeler et al. 2022, §III.A, p. 4, Eq. (7)]
So keep the two apart. The noise makes the angle walk, with the square root of time. The bias makes the angle run, with the time itself. For a short moment, you see the noise. For a long flight, you see the bias.

## paper | How to read a datasheet

[paper.1 | normal | M&C §4.7, p. 143]
Now you want to buy a gyro. There's a large choice. The tiny ones in your phone are made like computer chips. They're cheap and light, but they aren't very precise. And there are gyros with laser light, that run around in a ring. The good ones feel a thousandth of a degree per hour.

[paper.2 | normal | Wheeler et al. 2022, §II, pp. 2–4]
And you look into the datasheet, and you find something like this. Angle random walk, in degrees per square root of an hour. In another datasheet, it says degrees per hour, per square root of hertz. And your code wants radians per square root of a second.

[paper.3 | question | -]
Are these three different things?

[paper.4 | normal | -]
No. It's always the same number, sigma v, in three different coats. Hertz is one over a second, so the second one is only a different way to write it. You only have to change the units, and you have to do it carefully.

[paper.5 | normal | -]
There's one place where almost everybody stumbles. An hour has three thousand six hundred seconds. But here, the hour is under a root. And the root of three thousand six hundred is sixty. So you divide by sixty, and not by three thousand six hundred.

[paper.6 | normal | -]
A mistake here is a factor of sixty. Your filter won't crash. The filter will simply believe that the gyro is sixty times better than it is. And you know from module five what happens then. It stops listening to all the others.

[paper.7 | normal | -]
So here's a small habit. Before you use a number from a datasheet, ask what it does in one hour. If the paper says zero point seven degrees per square root of an hour, then after one hour, the angle has typically walked away by zero point seven degrees. Can that be true for this price? If yes, go on.

[paper.8 | key | M&C Example 6.2, p. 261]
A datasheet is a promise in somebody else's units. Bring sigma v and sigma u into your own units, once, at the beginning of your code. And write the unit next to the number.

## sample | From a river to a bucket

[sample.1 | normal | NFBP §1.1.1, p. 2, Eq. (1.5); M&C §4.7.1, p. 144, Eqs. (4.32)–(4.33)]
Now we want to simulate this gyro. And there's a step that looks harmless, but it isn't. Our noise eta is a thing of pure mathematics. It jumps at every moment, infinitely fast. And its variance is infinite.

[sample.2 | normal | NFBP §1.1.1, p. 2, Eq. (1.5)]
So sigma v isn't the size of the noise. It's a density. It's like with rain. You can't say how much water is in the rain at one single moment. You can only say how much falls into a bucket, if you wait for a while.

[sample.3 | normal | M&C §4.7.1, p. 144, Eq. (4.35)]
And that's what a real gyro does. It holds a bucket into the rain, for a short time delta t. Then it looks at the average, and it gives you one number. Then the next bucket. So each sample is an average over delta t.

[sample.4 | question | -]
So here are two questions for you. First, you average the noise eta v over one bucket. How large is sigma of this average?

[sample.5 | question | -]
And second. The bias gets all the little pushes of eta u during one bucket. They add up to one step. How large is sigma of this step?

[sample.6 | normal | M&C §4.7.1, pp. 144–147]
I won't give you the answer. But I'll tell you how it looks. One of the two gets larger, if you take a longer delta t. The other one gets smaller. Both go with the square root. And if you mix them up, it's a serious mistake.

[sample.7 | normal | -]
Because then your simulated gyro depends on how often you ask it. At one hundred samples per second, it looks fine. At one thousand, it's suddenly much better, or much worse, than the real one. And the real one never changed.

[sample.8 | normal | M&C §4.7.1, pp. 144–147]
So work it out on paper, before you write the simulator. You have all the tools from module five. And when you have your answer, read the pages in the book of Markley and Crassidis. They do it in full detail, and a little more exactly than we do.

[sample.9 | key | NFBP §1.1.1, p. 2, Eq. (1.5)]
Remember the bucket. The density belongs to the sensor. The size of one sample belongs to the sensor and to your clock. If you change the clock, you have to change the size.

## blocks | Cut it into blocks

[blocks.1 | normal | Wheeler et al. 2022, §II, p. 3]
So far, we trusted the datasheet. Now let's measure. You put the gyro on the table, you don't touch it, and you record. For some hours, or for a whole night.

[blocks.2 | normal | -]
In the morning, you have a long line of numbers. The noise is in there, and the wandering is in there, all mixed up. How do you get them apart?

[blocks.3 | question | -]
The first idea would be, just calculate sigma of the whole line. Why is that not enough?

[blocks.4 | normal | -]
Because you get one number for two things. You can't see who made it. And it gets worse. If the bias wanders, then a longer record gives you a larger sigma. The number never settles.

[blocks.5 | normal | Malkin 2016, p. 1; §2, p. 5, Eq. (6)]
There's a better idea, and it comes from people who had to judge clocks. Cut the line into blocks of the same length, for example ten seconds. Take the average of each block. And then, don't look at the averages. Look at how much they change, from one block to the next.

[blocks.6 | normal | Malkin 2016, §2, p. 5, Eq. (6)]
Let's do a tiny example. We have three blocks, and their averages are three, five, and four. From the first to the second, that's a change of two. From the second to the third, it's minus one.

[blocks.7 | normal | Malkin 2016, §2, p. 5, Eq. (6)]
Now square the changes. Four, and one. The average is two point five. And then we take the half. One point two five. That's the Allan variance, for this length of the block. And the root of it is the Allan deviation, about one point one.

[blocks.8 | normal | -]
Why the half? Because a difference has two shaky ends. Both averages are uncertain, so the difference carries the variance of both. With the half, we're back at one.

[blocks.9 | normal | Wheeler et al. 2022, §II, p. 3, Eq. (4); Malkin 2016, §2, p. 5, Eq. (6)]
In symbols, we call the length of a block tau. The average of a block is y bar. And sigma squared of tau is one half, times the average of the squared change. This is a function of tau. And that's the trick. We don't do it once. We do it for short blocks, and for long blocks, and for everything in between.

[blocks.10 | normal | Wheeler et al. 2022, §II, p. 3, Eq. (4)]
With long blocks, there's a small problem. In six hours, there are only six blocks of one hour. So you get five changes, and that's very little. But who says that a block has to start at the full hour? You can start at every second. Then you get more than fourteen thousand changes from the same recording. That's called overlapping.

[blocks.11 | normal | -]
These fourteen thousand aren't independent, of course. They share most of their data. But they squeeze more out of your night, and you get them for free.

[blocks.12 | key | Malkin 2016, §2, p. 5, Eq. (6); Wheeler et al. 2022, §II, p. 3, Eq. (4)]
So the Allan variance asks one simple question. If I average for the time tau, how much does my average change to the next one? And it asks this for every tau.

## curve | A curve with a valley

[curve.1 | normal | -]
Let's do it with our simulated gyro. It lay still for six hours. The noise is one degree per hour in each second. And the bias wanders between about minus two and plus two and a half.

[curve.2 | normal | -]
We take blocks of one second, two seconds, five, ten, and so on, up to one and a half hours. For each length, we get one point. And we draw them, with a special paper. Each step to the right means ten times longer. Each step up means ten times larger.

[curve.3 | question | -]
Before I show you the curve, what do you expect? Does it help to average longer?

[curve.4 | normal | Wheeler et al. 2022, §II, p. 4]
At first, yes. On the left side, the noise rules. If you average longer, the ups and downs cancel better. So the curve falls. It falls with a slope of minus one half. One hundred times longer, and ten times smaller.

[curve.5 | normal | Wheeler et al. 2022, §II, p. 4]
But then it stops falling, and it turns around. Now the blocks are so long that the bias has moved from one to the next. The longer you wait, the more it has moved. So the curve rises again. Here, the slope is plus one half.

[curve.6 | normal | -]
In between, there's a valley. For our gyro, the bottom is at about eighty seconds. That's the best time to average. Shorter, and you still have noise. Longer, and the bias has already walked away. At the bottom, the change is only zero point one five degrees per hour.

[curve.7 | normal | Wheeler et al. 2022, §II, p. 4]
And now you see why this curve is so useful. The two things that were mixed up are now in two different places. The noise is on the left, the wandering is on the right. You only have to look.

[curve.8 | normal | Wheeler et al. 2022, §II, p. 4]
And you can read off the numbers. For the noise, go to one second, on the falling line. The value there is N, and that's our sigma v. In our curve, it's one point zero. That's what we put in.

[curve.9 | normal | Wheeler et al. 2022, §II, p. 4]
For the wandering, there's a second number, and we call it K. That's our sigma u. You find it on the rising line. But not at one second. There's a special place for it, and you'll find it in your own derivation.

[curve.10 | normal | Malkin 2016, §2, p. 5, Eq. (7) and Fig. 4]
Many real curves also have a flat piece between the two slopes. This is called flicker noise. Our simple model doesn't have it. So if your measured valley is flat and wide, don't worry. It's the sensor that is richer than the model.

[curve.11 | normal | Wheeler et al. 2022, §II, p. 4; M&C §12.3.7.4, p. 469]
And then you give the two numbers to your filter. They go into Q. That's a good start, but it's only a start. In flight, there's also vibration, and warm and cold. So you test the filter with real data, and you adjust it. You remember, that's called tuning.

[curve.12 | key | Wheeler et al. 2022, §II, p. 4]
Falling means noise. Rising means a wandering bias. The valley is the best time to average. With one quiet night and this one curve, you know your gyro better than its datasheet does.

## floor | The sensor that feels the floor

[floor.1 | normal | -]
A gyro only tells you about changes. To know where down is, we need another sensor. Your phone has one. If you turn it, the picture turns too. That's the accelerometer.

[floor.2 | question | -]
The phone lies still on the table. Its speed is zero, and its acceleration is zero. What does the accelerometer say?

[floor.3 | normal | Solà 2017, §5.3.1, p. 55, Eq. (231)]
It says nine point eight one metres per second squared, straight up. That's strange, isn't it? Inside, there's a small mass on a spring. The table holds the phone up, and the spring has to hold the mass up. The sensor feels this push. It doesn't feel gravity itself. It feels the floor.

[floor.4 | normal | -]
And now let the phone fall. For a short moment, nothing holds it. The mass and the phone fall together, and the spring is relaxed. So the accelerometer says zero, although the phone gets faster and faster. An astronaut in orbit knows this feeling.

[floor.5 | normal | Solà 2017, §5.3.1, p. 55, Eq. (231)]
What the sensor really measures is called the specific force. It's the acceleration, minus gravity. And then this arrow is turned into the axes of the sensor, with the attitude matrix A. Check it with the table. The acceleration is zero, so only minus gravity is left. That's the push upwards.

[floor.6 | normal | -]
And here's the gift. If the drone stands still, or flies steadily, this arrow points up. And the sensor tells us where up is in its own axes. From that, we get the roll and the pitch.

[floor.7 | question | -]
And the yaw? If the drone stands still, and I turn it to the left, what changes in the accelerometer?

[floor.8 | normal | M&C §5.1, p. 184]
Nothing at all. Up stays up. You can turn around the arrow as much as you want, and the sensor doesn't notice. One direction gives you two of the three angles. The third one, the turn around this direction, stays unknown. We've seen this in module five. It's a blind spot.

[floor.9 | normal | De Silva & Mann 2016, §2.1, p. 3]
There's another weak point. If the drone brakes or climbs, then the push isn't straight up any more. Simple filters just treat this as extra noise. In our course, we do a small check. If the length of the arrow isn't close to nine point eight one, something else is pushing, and we trust it less.

[floor.10 | normal | -]
But the check isn't perfect. If the drone speeds up with three metres per second squared, the arrow leans by seventeen degrees. But it gets only a little longer, from nine point eight one to ten point two six. So be strict here.

[floor.11 | key | Solà 2017, §5.3.1, p. 55, Eq. (231); M&C §5.1, p. 184]
The accelerometer feels the floor, and not gravity. When you're calm, it gives you roll and pitch. It never gives you yaw.

## north | The compass and its own iron

[north.1 | normal | M&C §4.5, pp. 135–136]
So for the yaw angle, we need a second arrow, and it must not point straight up. The magnetic field of the earth is a good one. A magnetometer measures it, in its own three axes. If you know from a map how the field should look here, you can compare.

[north.2 | normal | M&C §4.5, p. 136]
But a magnetometer isn't polite. It measures every magnetic field that it can find. The field of the earth, the field of the motors, the field of a steel screw next to it. And it adds them all up.

[north.3 | normal | -]
The nasty part is this. The screw is bolted to the drone. So when the drone turns, the screw turns with it. In the axes of the sensor, its field is always the same arrow. So it's a bias again. In our course, we call it hard iron.

[north.4 | question | -]
How could you find it? You can't take out all the screws.

[north.5 | normal | -]
You turn the drone around, once in a full circle, and you draw what the sensor says. Without any iron, the points lie on a circle around zero. With the iron, the whole circle is pushed to the side. And the middle of the circle, that's your bias. Subtract it, and you're done.

[north.6 | normal | M&C §4.5, p. 136; De Silva & Mann 2016, §2.1, p. 3]
That works for iron that stays the same. But the field of a motor changes with the current. On a satellite, people sometimes put the magnetometer on a long arm, far away from everything. And inside a building, with all the steel in the walls, a compass is only a weak witness.

[north.7 | key | M&C §4.5, p. 136]
A magnetometer measures the earth and your own vehicle together. So calibrate first, and only then, trust it as a compass.

## stars | A camera for the stars

[stars.1 | normal | M&C §4.2.1, p. 125]
And now the best of them all. A star tracker is basically a digital camera. It takes a picture of the sky, it finds the stars in it, and it compares them with a catalogue. The stars don't move, so they're a perfect map. And the result is the full attitude, all three angles at once.

[stars.2 | normal | M&C §4.2.1, p. 125; M&C §6.2.1, p. 242]
It's precise to a few arcseconds. One arcsecond is a coin, seen from about four kilometres away. And many of them give you a finished quaternion, a few times per second.

[stars.3 | normal | M&C §4.2.1, p. 125]
But this isn't true for all directions. The camera looks along a line, and we call it the boresight. Across this line, it's excellent. Around this line, it's much worse.

[stars.4 | question | -]
Why should a camera be worse in one direction than in the others?

[stars.5 | normal | M&C §4.2.3, p. 128]
Take a photo of the stars, and tilt the camera a tiny bit. All the stars in the picture move together, by the same amount. That's easy to see. Now turn the camera around its line of sight. The star in the middle doesn't move at all. And the others move only a little, because they're close to the middle.

[stars.6 | normal | M&C §4.2.3, p. 128, Eqs. (4.6)–(4.8)]
It's like a door. If you push it far from the hinge, a small turn is a long way. If you push it close to the hinge, you hardly see it move. For a camera that sees ten by ten degrees, the turn around the boresight is about fourteen times less precise.

[stars.7 | normal | M&C §6.2.1, p. 242, Eq. (6.21); M&C §6.1.3, p. 239]
So how do we write this error? As a small turn. The measured quaternion is a small turn delta q, after the true one. And this small turn lives in the axes of the camera, because that's where the good and the bad directions are. Its three sigmas are two small ones, and a large one.

[stars.8 | normal | M&C §6.1.3, p. 239]
If you put the small turn on the other side of the product, it's a different sensor. Then the bad direction is fixed in the sky, and not in the camera. The numbers still look fine, so you won't notice it by accident. So always test that.

[stars.9 | key | M&C §4.2.3, p. 128]
A star tracker gives you everything at once, but not everything equally well. The weak direction is the turn around its own line of sight. And it turns with the camera.

## recap | What stays

[recap.1 | normal | M&C §4.7.1, pp. 143–144, Eqs. (4.31)–(4.32)]
Let's collect. A gyro tells you the truth, plus a bias, plus noise. The noise makes the angle walk. The bias makes it run, and it wanders on its own.

[recap.2 | normal | Wheeler et al. 2022, §II, pp. 3–4]
You can measure both with one quiet night. Cut the record into blocks, and look how much the average changes. The falling side is the noise, the rising side is the bias, and the valley is the best time to average.

[recap.3 | normal | M&C §5.1, p. 184; M&C §4.5, p. 136; M&C §4.2.3, p. 128]
The accelerometer feels the floor, but it's blind for yaw. The magnetometer feels the earth and your own screws. And the star tracker sees everything, but it's weak around its line of sight.

[recap.4 | normal | -]
In the lesson, you build all these sensors yourself, in code. And then you let your gyro lie on the table for an hour, and you draw its curve. In module four, you recorded the sensor of the drone at rest. Now you can find out what's in it.

[recap.5 | question | -]
And now we have a new problem. The accelerometer gives us one arrow. The magnetometer gives us another one. Every star is an arrow too. And they all have errors, so they don't quite fit together. Which attitude is the best one for all of them?

[recap.6 | normal | -]
A young mathematician asked exactly this, in nineteen sixty five, in a few lines in a journal. And it turned into one of the most beautiful problems of our field. Her name is Grace Wahba, and she's waiting for us in the next lecture.
