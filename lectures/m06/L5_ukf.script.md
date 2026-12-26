# m06.L5 Unscented Kalman filter

## open | Opening

[open.1 | normal | -]
Imagine a big water slide. It's closed on all sides, so you can't look inside. It has a bend somewhere. Soon, a whole school class will go down. And your job is to put the mats in the water, exactly where the children will come out.

[open.2 | normal | -]
How could you do that? You could look at the first metre of the slide, at the top. It points a bit to the right. So you draw a straight line, and you put the mats at the end of the line. But the slide has a bend. So the mats are in the wrong place.

[open.3 | normal | -]
Or you do something much easier. You ask three children to go first. One from the left side, one from the middle, and one from the right side. You look where they come out. And you put the mats there. You still don't know what the slide looks like inside. And you don't care.

[open.4 | normal | -]
The first way is the extended Kalman filter. It looks at the slope at one point, and it follows the straight line. The second way is today's filter. It sends a few scouts, and it looks where they land.

[open.5 | normal | Vedvik & Karlgaard 2024, §1, p. 3]
It's called the unscented Kalman filter. That's a strange name, and it doesn't help you at all. So most people just say U K F. It's quite young. The first papers are from the late nineteen nineties.

[open.6 | plain | -]
In the first lecture of this module, we had a problem that we couldn't solve. The banana. The filter had a straight ellipse, and the real cloud was bent. I promised you another idea. Here it is.

[open.7 | key | -]
After this lecture, you can choose the scouts, and you know how much each of them counts. You know what they get exactly right, and what they don't. You can build a filter with them. And you know when it's worth the work.

## pizza | The pizza baker

[pizza.1 | normal | -]
Let's start in a pizza shop. The baker makes the pizzas by hand, so they're never the same. On average, they're thirty centimetres wide. But some are smaller, and some are larger. The sigma is about six centimetres. It's not a very good baker.

[pizza.2 | normal | -]
How much dough does a pizza need? That depends on its area. And the area grows with the square of the width. So let's say, the dough is the width times the width. For thirty centimetres, that's nine hundred. Nine hundred what? We don't care. Let's call them dough points.

[pizza.3 | question | -]
Now the baker makes one thousand pizzas. How much dough does the baker need for each pizza, on average? Nine hundred?

[pizza.4 | normal | -]
That's what almost everybody says. The average pizza is thirty wide, so the average dough is nine hundred. But let's check with two pizzas. One is twenty wide, and one is forty wide. Together, the average is thirty.

[pizza.5 | normal | -]
The small one needs four hundred. The large one needs sixteen hundred. The average of these two is one thousand. Not nine hundred. The large pizza needs much more extra dough than the small pizza saves.

[pizza.6 | plain | -]
So here's a sentence that's worth writing down. If the curve bends, then the average of the outputs isn't the output of the average.

[pizza.7 | normal | -]
I tried it with one hundred thousand pizzas on the computer. The true average is nine hundred and forty. So if you order dough for nine hundred, you're out of dough every single evening.

[pizza.8 | normal | M&C §12.3.7.2, p. 467, Table 12.3]
And now look at the extended Kalman filter. To predict a measurement, it takes the best guess, and it puts it into the curve. One guess in, one number out. Thirty in, nine hundred out. It makes exactly this mistake.

[pizza.9 | key | -]
A bent curve moves the average. The extended Kalman filter only sends the middle through the curve, so it misses that.

## scouts | Three scouts

[scouts.1 | normal | Markley et al. 2005, §VI, p. 17]
Now the new idea. It comes from two researchers, Julier and Uhlmann. They said, we have a curve and a bell. The old way is to replace the curve by something simple. But a curve can look like anything. A bell is much easier. So let's keep the curve as it is, and replace the bell.

[scouts.2 | normal | Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4) and (7)]
And we replace it by three points. One in the middle, at thirty. One to the right, and one to the left, with the same distance. Let's say at forty, and at twenty. These points are called sigma points. I'll call them scouts.

[scouts.3 | question | -]
But not every scout is equally important. Which one should count more, the one in the middle, or the ones outside?

[scouts.4 | normal | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7)]
In our case, the one in the middle. Most pizzas are close to thirty. So we give it a weight of sixty percent. The other two get twenty percent each. Together, that's one hundred percent.

[scouts.5 | normal | -]
Let's check if these three can stand for the whole crowd. The average is easy. Twenty and forty are on both sides, so the average is thirty. Good. And the variance? The middle one has no distance, so it adds nothing. The other two are ten away. Ten times ten is one hundred.

[scouts.6 | normal | -]
Twenty percent of one hundred is twenty. And we have two of them, so that's forty. And the root of forty is about six point three. That's exactly the sigma of our baker. So three pizzas have the same average, and the same spread, as one hundred thousand.

[scouts.7 | normal | -]
Now we send them through the real curve. Twenty gives four hundred. Thirty gives nine hundred. Forty gives sixteen hundred. No slopes, no derivatives. We just calculate three pizzas.

[scouts.8 | normal | -]
And then the weighted average. Sixty percent of nine hundred is five hundred and forty. Twenty percent of four hundred is eighty. Twenty percent of sixteen hundred is three hundred and twenty. Add them up. Nine hundred and forty.

[scouts.9 | normal | -]
Nine hundred and forty. The same as with one hundred thousand pizzas. And we only needed three. When I saw this for the first time, I thought that there must be a trick.

[scouts.10 | plain | -]
There's no trick. The three scouts carry the average and the spread. And for this curve, that's all you need to get the right average.

[scouts.11 | key | Markley et al. 2005, §VI, p. 17; Vedvik & Karlgaard 2024, §1, p. 3]
Don't replace the curve. Replace the bell by a few chosen points, send them through the real curve, and take the weighted average.

## more | Scouts in many dimensions

[more.1 | normal | -]
A pizza has one number. But our ship has at least two, east and north. So now we have an ellipse, and we need scouts for an ellipse. Where should they stand?

[more.2 | normal | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (4)]
One stands in the middle. And then we take one pair for each number. For two numbers, that's two pairs. So we have five scouts. In general, it's two n plus one. For the six numbers of our attitude filter, that's thirteen.

[more.3 | question | -]
And the ellipse can lie at an angle. So in which directions do we send the pairs?

[more.4 | normal | -]
You've solved this already, in module five. There, you wanted to make noise with a given covariance. You needed the square root of a matrix. A matrix L, so that L times L transposed gives you P. The Cholesky factor.

[more.5 | normal | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (4); Luo et al. 2010, §3.1, p. 6, Eq. (3)]
And here it is again. Each column of L is a small arrow. You go from the middle along the first column, and there's a scout. You go the same way backwards, and there's the next one. Then you do the same with the second column. That's all.

[more.6 | normal | Vedvik & Karlgaard 2024, §2.1, p. 5]
The columns don't point along the axes of the ellipse. That looks a bit strange, but it's fine. Any square root of the matrix works. In our course, we always take the lower Cholesky factor. Then your points and the points of the grader are in the same order.

[more.7 | normal | Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4) and (7)]
How far do they go? This is set by one number, lambda. We don't take the root of P, but the root of n plus lambda, times P. If lambda is larger, the scouts go further out.

[more.8 | normal | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7)]
And the weights fit to that. The middle gets lambda over n plus lambda. And every other scout gets one over two times n plus lambda. If the scouts are far away, they count less. If they're close, they count more.

[more.9 | normal | Luo et al. 2010, §3.1, p. 6, Eq. (5)]
And now comes the nice part. Whatever you choose, the scouts always have the right average, and the right covariance. They always stand for the same bell. That's how these weights were made.

[more.10 | key | Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4) and (7)]
For n numbers, we need two n plus one scouts. One in the middle, and a pair along each column of the matrix square root. They always carry the right average, and the right covariance.

## knobs | Three knobs

[knobs.1 | normal | Vedvik & Karlgaard 2024, §2.1, p. 5]
So who chooses lambda? You do, but not directly. There are three knobs with Greek names. Alpha, beta, and kappa. In the papers, they often fall from the sky. So let's see what they do.

[knobs.2 | normal | Vedvik & Karlgaard 2024, §2.1, p. 5]
Alpha is the important one. It sets how far the scouts go out. In a formula, lambda is alpha squared, times n plus kappa, minus n. So with a small alpha, the scouts stay close to the middle.

[knobs.3 | question | -]
Why would you want that? If they all stand together, they don't see much of the curve.

[knobs.4 | normal | -]
Sometimes, that's exactly what you want. Imagine that your ship is close to a coast. A scout that goes too far stands on the land. Its answer is nonsense. So you keep the scouts closer, where the answers mean something.

[knobs.5 | normal | -]
But it has a price. The scouts still have to stand for the full width of the bell. So if they're close together, they need huge weights. With an alpha of zero point three and two numbers, each of the outer scouts gets a weight of plus two point eight. And the middle one gets minus ten.

[knobs.6 | normal | Vedvik & Karlgaard 2024, §2.1, p. 6, Table 1]
Minus ten. A negative weight. That feels wrong, but the sum is still one, and the mathematics still works. In one popular recipe, alpha is zero point zero zero one. Then the weight in the middle is minus one million.

[knobs.7 | normal | Vedvik & Karlgaard 2024, §2.1, p. 6]
But be careful. With negative weights, a covariance can become negative too. And a negative variance doesn't exist. Then your square root fails, and the filter stops. It's a rounding problem, and it really happens.

[knobs.8 | normal | Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7); Luo et al. 2010, §3.1, p. 7]
Then there's beta. It changes only one single number. The weight of the middle scout, when we compute the covariance. For a bell, the papers suggest two. And why two? That's your derivation. It's a nice one.

[knobs.9 | normal | Vedvik & Karlgaard 2024, §2.1, p. 6, Table 1]
And kappa? In all three recipes of the report that we use, it's zero. So leave it at zero, until you have a good reason.

[knobs.10 | key | Vedvik & Karlgaard 2024, §2.1, pp. 5–6]
Alpha sets how far the scouts go. A small alpha gives a large negative weight in the middle. Beta is two for a bell, and kappa is usually zero.

## bend | Back to the banana

[bend.1 | normal | -]
Now we're ready for the banana. You remember the ship. It's one thousand metres away. The distance is good to ten metres, but the bearing is really bad. Fifteen degrees. And the real cloud was bent around the radar.

[bend.2 | normal | -]
We have two numbers, the distance and the bearing. So we have five scouts. One in the middle. Two with a bit more or less distance. And two with a bit more or less bearing. With our setting, these two are twenty six degrees to the left, and to the right.

[bend.3 | normal | -]
Now each scout gets the same question. If this were the echo, where would the ship be? We calculate it with the real formulas, with sine and cosine. And look, they land on the banana. Of course they do. They went through the real curve.

[bend.4 | normal | Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (9)]
And then we collect them. We need the average of the scouts, and their spread around this average. Both are simple weighted sums. You'll write them yourself in the lesson.

[bend.5 | question | -]
So where's the new middle? Still at one thousand metres?

[bend.6 | normal | -]
No. It's at nine hundred and sixty six metres. It moved towards the radar, because the two outer scouts are closer. As a test, I also took two hundred thousand random ships. Their middle is at nine hundred and sixty six, too.

[bend.7 | normal | -]
And the depth of the cloud, along the line of sight? The old filter said ten metres. The scouts say forty nine. And the two hundred thousand ships say forty eight. That's really good, for five points.

[bend.8 | normal | Chen et al. 2023, §III.B, p. 7]
You remember the ruler from the last module. For two numbers, it should say two. For the straight ellipse, it said more than thirty. For the new ellipse, it says two point zero. So the filter is honest again.

[bend.9 | normal | -]
But look closely. The new ellipse is still an ellipse. It isn't bent. There are places inside where no ship can be. The scouts didn't make the bell crooked. They only found the best straight bell for a crooked cloud.

[bend.10 | key | -]
The scouts land on the banana. Their average and their spread give an honest ellipse. But it's still an ellipse.

## exact | What's exact, and what isn't

[exact.1 | question | -]
So how good is this method? Is it always this good? Let's go through three cases.

[exact.2 | normal | Luo et al. 2010, §3.1, p. 6, Eq. (5)]
First, a straight line. There, the scouts are perfect. The average is exact, and the covariance is exact, with every setting of the knobs. That's no surprise, because the scouts have the right average and the right spread, and a straight line doesn't bend anything.

[exact.3 | normal | -]
And that's a wonderful test for your code. Take a matrix, and send the scouts through it. If the result isn't exactly M P M transposed, you have a mistake. You don't need any statistics for that.

[exact.4 | normal | Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9) and (10)]
Second, a square, like our pizza. There, the average is exact. The true average is the curve at the middle, plus one extra term, and this term only depends on the covariance. For the pizza, it's simply the variance. Nine hundred, plus forty.

[exact.5 | normal | -]
If you have several numbers, the square looks like this. x transposed M x. And the extra term is the trace of M times P. The scouts find it. And the extended Kalman filter doesn't.

[exact.6 | normal | -]
And the spread of a square? That's only exact for some settings of the knobs. I won't tell you which ones. But you know now where you can find out. It's the derivation of this lesson.

[exact.7 | normal | Ebeigbe et al. 2021, §II.A, p. 3, Eq. (10)]
And third, everything else. All the curves that you meet in navigation. There, the scouts are usually very good, but not exact. With the banana, we had forty nine metres and not forty eight. The wilder the curve, the larger the gap.

[exact.8 | key | Luo et al. 2010, §3.1, p. 6, Eq. (5); Ebeigbe et al. 2021, §II.A, p. 3, Eq. (10)]
For a straight line, everything is exact. For a square, the average is exact. For everything else, it's a good approximation.

## filter | Build the filter

[filter.1 | normal | -]
Let's put the scouts to work, in a filter. It has the same two steps as always. Predict, and correct. And I have good news. You already know almost everything.

[filter.2 | normal | -]
We start with the correction. We have a guess of the ship, and a covariance. A new echo comes in. The first question is always the same. What do we expect to measure?

[filter.3 | normal | Vedvik & Karlgaard 2024, §2.1, p. 6, Eqs. (8) and (9)]
So our guess gets five scouts around it. And we ask each of them, if you were the ship, what would the radar say? Each one gives us a distance and a bearing. The weighted average of these five answers is our expected echo.

[filter.4 | normal | Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (9)]
Then we need two spreads. First, how much do the five answers differ from each other? That's the uncertainty of our expected echo. We call it P z z.

[filter.5 | normal | Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (9)]
And second, how do the answers go together with the places? If a scout stands further out, does its answer also get larger? That's the cross covariance, P x z. And remember what we learned in the last lecture. This is the bridge from what we see, to what we want to know.

[filter.6 | normal | Markley et al. 2005, §VI, pp. 17–18]
And then it's the good old Kalman filter. S is P z z, plus the noise of the sensor. The gain is P x z, times the inverse of S. That's the bridge, divided by the noise. Exactly as you know it.

[filter.7 | normal | Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (10); Markley et al. 2005, §VI, p. 17, Eq. (88)]
The new guess is the old guess, plus the gain times the surprise. And the new covariance is the old one, minus K S K transposed. No Jacobian anywhere. Not a single derivative.

[filter.8 | normal | Luo et al. 2010, §3.2.1, p. 9, Eq. (11)]
And the prediction? You send the scouts through the motion, and you collect them again. Then you add Q. But for our ship, the motion is a straight line. So the normal Kalman filter is already exact there, and we don't need any scouts.

[filter.9 | normal | -]
Here's another great test. Give your new filter a sensor that's a straight line. Then it must give you exactly the same numbers as the normal Kalman filter. If it doesn't, don't go on. Find the mistake first.

[filter.10 | key | Markley et al. 2005, §I, p. 2]
The scouts tell us the expected measurement, its spread, and the bridge to the state. After that, it's the normal Kalman filter.

## lane | One echo, with numbers

[lane.1 | normal | -]
That was a lot of letters. So let's do one echo with numbers. A ship drives along a straight lane. Your radar stands three hundred metres next to the lane. It only measures the distance to the ship. And you want to know how far the ship is along the lane.

[lane.2 | normal | -]
Your guess is four hundred metres, with a sigma of one hundred and eleven. So you hardly know anything. We have only one number, so we need three scouts. One at four hundred. One at two hundred and twenty five. And one at five hundred and seventy five.

[lane.3 | normal | -]
Now ask them. What would the radar say? You can do this with Pythagoras. The first scout says five hundred metres. The near one says three hundred and seventy five. And the far one says six hundred and forty nine.

[lane.4 | question | -]
Look at these three answers. The near scout is one hundred and twenty five below the middle one. The far scout is one hundred and forty nine above it. What does this difference tell you?

[lane.5 | normal | -]
The curve bends. A straight line would give the same step on both sides. So the expected distance isn't five hundred, but a little more. With our weights, it's five hundred and five metres. The extended Kalman filter would say five hundred.

[lane.6 | normal | -]
And the bridge? The far scout has the long distance, and the near scout has the short one. So they go together, and P x z is positive. If the radar says more than expected, the ship is further down the lane.

[lane.7 | normal | -]
Now the real echo comes in. Five hundred and sixty metres, with a sigma of twenty. That's fifty five more than expected. The gain is one point two. So we move the guess by sixty seven metres, to four hundred and sixty seven.

[lane.8 | normal | -]
Is that right? Pythagoras backwards says that a distance of five hundred and sixty belongs to four hundred and seventy three. So we're only six metres off. And our new sigma is twenty six metres. Before, it was one hundred and eleven. All of that, with three small calculations.

[lane.9 | plain | -]
And notice how little the filter knows about your sensor. It only asks questions, and it looks at the answers. You could give it a formula, a table, or a whole computer program. It doesn't care.

[lane.10 | key | -]
Place the scouts, ask them, collect the answers, and correct. The filter only has to ask your sensor function. It never has to look inside.

## limits | Traps and limits

[limits.1 | normal | -]
Of course, some things can go wrong. The first one is an old friend. Let's say, one scout has a bearing of plus one hundred and seventy degrees. And another one has minus one hundred and seventy. They look almost in the same direction, just left and right of the line behind you.

[limits.2 | question | -]
What's the average of plus one hundred and seventy, and minus one hundred and seventy?

[limits.3 | normal | lesson]
Zero. Straight ahead. And the ship is behind you. So never average raw angles. Choose one direction as a reference, average the small differences to it, and wrap the result.

[limits.4 | normal | Markley et al. 2005, §I, p. 2; Markley et al. 2005, §VI, p. 18]
The second trap is the quaternion. You can't simply average quaternions. You know why. The average of two quaternions isn't a quaternion any more. If two attitudes are one hundred degrees apart, the average has a length of zero point nine one.

[limits.5 | normal | Markley et al. 2005, §VI, p. 18]
And you also know the way out. The address and the note. John Crassidis and Landis Markley, the authors of our book, built such a filter. The scouts stand on the note, in three small numbers. And the quaternion carries the big part. It's called U S Q U E.

[limits.6 | normal | Markley et al. 2005, §VI, p. 19]
Does it help? They tested it on a satellite that only had a gyro and a magnetometer. And they started with a terrible guess, up to one hundred and sixty degrees wrong. The extended Kalman filter needed almost eight hours to find the attitude. The new one needed less than thirty minutes.

[limits.7 | normal | Markley et al. 2005, §VI, p. 19]
But with a good start, there was no difference. Both filters gave the same answer, to one millionth of a radian. That makes sense. If your bell is small, every curve looks straight. Then the scouts and the tangent see the same thing.

[limits.8 | normal | Vedvik & Karlgaard 2024, §2.1, pp. 5–6]
And it costs a bit more. For each measurement, you need one matrix square root, and two n plus one calls of your sensor function. If that function is a big simulation, you'll feel it. But you never have to write a Jacobian, and that saves you a lot of mistakes.

[limits.9 | normal | Markley et al. 2005, §I, p. 2]
And one limit stays. Everything ends in one single bell. If the ship is either in the left harbour, or in the right one, then a single bell puts it in the middle, on the land. For such cases, there are other filters. They use thousands of random points. They're called particle filters.

[limits.10 | normal | Vedvik & Karlgaard 2024, §3.2, p. 21]
And this isn't only theory. NASA tested a parachute for a Mars mission, on a rocket that started from Wallops Island. Afterwards, they wanted to know exactly how the rocket had flown. So they used scouts, with the real data from the flight. The path was almost the same as with the old filter, but with a smaller uncertainty.

[limits.11 | key | Markley et al. 2005, §VI, p. 19; Markley et al. 2005, §I, p. 2]
The scouts help when the curve is strong, or when the start is bad. With a small bell, both filters are the same. And it's still only one bell.

## recap | What stays

[recap.1 | normal | -]
Let's go back to the water slide. You don't look inside, and you don't guess from the first metre. You send a few scouts, chosen well. One in the middle, and a pair for each direction. You look where they come out.

[recap.2 | normal | Vedvik & Karlgaard 2024, §2.1, pp. 5–6]
Each scout has a weight. Together, they have the right average, and the right spread. And after the curve, their average and their spread tell you what to expect. The rest is the Kalman filter that you know.

[recap.3 | normal | -]
In the lesson, you write three functions. One places the scouts. One sends them through a curve and collects them. And one is the update. Then you let both filters run against each other, the old one and the new one.

[recap.4 | plain | -]
And with that, module six is done. Look at what you have now. A filter for curved worlds. Models of real sensors, with all their little lies. The attitude from two arrows. The attitude filter that flies on real satellites. And a filter without a single derivative.

[recap.5 | question | -]
So now we know where we are, and where we're pointing. But have you noticed something? We haven't moved a single thing. We've only watched.

[recap.6 | normal | -]
In the next module, that changes. We take the wheel in our hands. You'll learn why some systems calm down on their own, and others fall over. And you'll learn how to push, just hard enough. See you in module seven. That's control.
