# m05.L2 Recursive least squares and the Kalman filter

## open | The train that has to stop

[open.1 | normal | Vallado §10.6.1, Example 10-6, pp. 786–787]
You're driving a train, a very fast one. The platform is six hundred metres away, and you're braking. You do about forty five metres per second. That's a hundred and sixty kilometres per hour.

[open.2 | normal | Vallado §10.6.1, Example 10-6, pp. 786–788]
You have no speedometer. There's only a radar, and it tells you how far it is to the platform. You get one number every five seconds, and each number is wrong by about five metres.

[open.3 | question | -]
What you really want to know is your speed. Nobody measures it. And you can't wait until you've got all the measurements, because then the train is already through the station. So what do you do?

[open.4 | normal | Vallado §10.1, p. 732; M&C §12.3.7, pp. 462–463]
For this kind of question, there's a method that never waits. It keeps one good guess. It moves this guess forward with physics, and with each new number, it corrects it a little. It's called the Kalman filter.

[open.5 | normal | Vallado §10.1, p. 732]
Rudolf Kalman published it in nineteen sixty. Two years before, Peter Swerling had written down almost the same equations, to find orbits. He wrote to a journal and complained. But the name stayed. The book by Vallado says, it's really a variation on what Gauss and Legendre did.

[open.6 | normal | NFBP p. v; NFBP §7.1, p. 63]
And then it flew to the Moon. It was in the computers on board of Apollo, in the capsule and in the lander. Later, it flew on more than a hundred missions of the Space Shuttle. And in all these years, N A S A writes, no failure was ever blamed on this filter.

[open.7 | key | -]
By the end of this lecture, you will be able to do three things. Say in your own words what happens in the two steps, predict and update. Read the covariance, before and after each step. And see when a filter starts to believe nonsense.

## old | 1 · The old answer is a measurement too

[old.1 | normal | M&C §12.3.6, p. 462]
Let's begin with what we have from last time, least squares. All the measurements lie on the table, and then you solve. That's called a batch. It works very well, as long as you have time.

[old.2 | normal | M&C §12.3.6, p. 462]
Now think of a satellite with one measurement per second. After an hour, you have three thousand six hundred rows. After a day, more than eighty six thousand. And with each new second, you'd have to do it all again, for one more row.

[old.3 | question | -]
Your answer from one second ago was already good. Why throw it away? Is there a way to use it again?

[old.4 | normal | M&C §12.3.3, p. 453]
Here's the trick, and it's a very simple one. You treat the old estimate as if it were a measurement. It has a value, x hat. And it has an uncertainty, P. That's all that a measurement needs.

[old.5 | normal | -]
You know the picture with the boat. Here's the old estimate, an ellipse. And now a radar gives you a new strip. The strip and the ellipse overlap, and in the overlap, there's the new estimate. Smaller than both.

[old.6 | normal | M&C §12.3.3, p. 453, Eq. (12.86)]
In the last lecture, we said that information can be added. Information was the inverse of P. So the new information is the old information, plus what the new measurement brings. And that's H transpose, times R inverse, times H.

[old.7 | normal | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86)]
The estimate follows the same idea. Each side is weighted with its own information, and then you add them. So a sharp old estimate has a loud voice. A vague one has a quiet voice.

[old.8 | question | -]
Now be sceptical for a moment. We threw away all the old measurements, and we kept only x hat and P. Didn't we lose something?

[old.9 | normal | M&C §12.3.3, p. 453; §12.3.7.1, p. 464]
Nothing at all. For a linear problem, you get the same answer as with all the rows at once. Not almost the same. The same. All that the old rows had to say is in these two things.

[old.10 | normal | M&C §12.3.6, p. 462]
And see what this does to your memory. For a state of six numbers, you keep six numbers, and a matrix of six by six. After one minute, after one year, it's always the same size.

[old.11 | normal | M&C §12.3.3, p. 453, Eqs. (12.87)–(12.90)]
There's a second way to write it, and it saves work. Here you'd have to invert a matrix as large as the state. A little piece of algebra, the matrix inversion lemma, turns it around. Then you only invert a matrix as large as the measurement.

[old.12 | normal | M&C §12.3.6, p. 462]
If your radar gives you one number, that's a matrix of one by one. So you just divide by a number. For a small computer on board of a satellite, that's good news.

[old.13 | key | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86)]
So keep this in mind. The past fits into two things, x hat and P. And a new measurement is simply added on top. This is called recursive least squares.

## model | 2 · What moves, and what shakes

[model.1 | normal | M&C §12.3.7, p. 462]
But something is missing. So far, we had a boat that lies still. Trains and satellites don't. Between two measurements, the thing you're looking for has moved.

[model.2 | normal | -]
So first, we have to say what we want to know. For a boat on a straight river, that's two numbers. Where is it, and how fast is it? We put them into one column, and call it the state, x.

[model.3 | question | -]
Why do we take the speed with us? The radar only gives us the place.

[model.4 | normal | NFBP §1.1.2, p. 2]
Because without the speed, you can't say where the boat will be in one second. The state is everything that you need to know now, to say what comes next. It's not a list of what you can measure.

[model.5 | normal | M&C §12.3.7.1, p. 465, Eq. (12.128); NFBP §1.1.3, p. 3, Eq. (1.13)]
Now one second goes by. The new place is the old place, plus the speed times one second. And the new speed is the old speed. You can write this as a matrix. It takes the state now, and gives you the state one step later. We call it F.

[model.6 | normal | M&C §12.3.7.1, p. 465, Eq. (12.128); NFBP §1.1.1, p. 1]
Is that really true? There's wind, and there's a current. The boat never does exactly what F says. So we add a small random push in each step. This is w, the process noise. Its covariance is called Q.

[model.7 | normal | NFBP §1.1.1, p. 1; Vallado §10.1, p. 733]
Q is a very honest thing. It says, my model isn't perfect, and that's about how wrong it is in each step. For a satellite, it could be the air that's a bit thicker today than you thought.

[model.8 | normal | M&C §12.3.7.1, p. 464, Eq. (12.121)]
The measurement, you know already. It's H times the state, plus noise v. We call it z now. And the covariance of v is R. Our radar sees the place and not the speed. So H is just one, and zero.

[model.9 | normal | NFBP §1.1, pp. 2–3, Eqs. (1.8), (1.9), (1.16)]
And there are rules for the noise. Its mean is zero. It's white, and that means, the noise now doesn't remember the noise from before. And the wind knows nothing about the radar. So w and v are independent.

[model.10 | question | -]
So let's sort these four letters once more. F, Q, H and R. Which two describe the world, and which two describe your sensor?

[model.11 | normal | M&C Table 12.2, p. 467]
F and Q are the world. How it moves, and how much it shakes. H and R are the sensor. What it sees, and how well. If somebody shows you a filter, these are the first four things you should ask for.

[model.12 | normal | M&C §12.3.7.1, p. 464, Eq. (12.122)]
One small thing before we start. There will be two estimates for the same moment. One just before the new measurement, and it gets a little minus. And one just after it, and it gets a plus. This isn't mathematics, it's only a name tag. But if you mix them up, nothing works.

[model.13 | plain | M&C §12.3.7.1, pp. 464–466]
From now on, the whole filter is a rhythm with two beats. Predict, update. Predict, update. In the first beat, you think. In the second, you look.

## predict | 3 · First beat, you close your eyes

[predict.1 | normal | -]
Let's do it with real numbers. Right now, we believe that the boat is at zero, and that it does two metres per second. Our sigma is two metres for the place, and one metre per second for the speed.

[predict.2 | normal | -]
So P has a four and a one on its diagonal. And the zeros in the corners say, the two errors have nothing to do with each other. Let's draw this cloud. Place to the right, speed upwards.

[predict.3 | question | -]
Now we close our eyes for one second. Where's the boat? That's easy, it's at two metres. But what happens to the cloud? Try to see it before I show it to you.

[predict.4 | normal | M&C §12.3.7.1, p. 465, Eq. (12.129)]
Look at the points. A point at the top is a boat that's faster than we think. So in one second, it goes further. A point at the bottom is slower, and it stays behind. The top moves to the right, and the bottom moves to the left.

[predict.5 | normal | -]
And the cloud leans over. Before, the two errors were independent. Now they hold hands. If the boat is further than we think, then it's probably also faster than we think. Nobody has measured anything. Time alone did that.

[predict.6 | normal | M&C Example 12.4, p. 460; §12.3.7.1, p. 466, Eq. (12.131)]
You already know the mathematics. In the last lecture, it was one line. If you send a cloud through a matrix A, the new covariance is A, P, A transpose. And now our A is called F.

[predict.7 | normal | -]
Here's what comes out. The variance of the place grows from four to five. The one for the speed stays at one. And in the corners, there's a one now. That's the leaning.

[predict.8 | normal | M&C §12.3.7.1, p. 466, Eq. (12.131)]
And then the wind. It pushes each point a little, in some direction. So the cloud gets a bit wider everywhere. That's plus Q. Here, I take a quarter for the place, and a quarter for the speed. So we get five and a quarter, and one and a quarter.

[predict.9 | key | M&C §12.3.7.1, pp. 465–466, Eqs. (12.129), (12.131)]
That's the whole first beat, two lines. The estimate goes through F. And the covariance goes through F from both sides, and then you add Q.

[predict.10 | question | -]
What would happen if we never looked? If we predict again, and again, and again?

[predict.11 | normal | -]
The cloud gets longer and longer. After one second, sigma for the place is two point three metres. After ten, it's thirteen. After a minute, it's almost a hundred and fifty. Your estimate still gives you a number, and it looks just as nice as before. Only P tells you that it's worth nothing.

[predict.12 | plain | M&C §12.3.7.1, p. 466, Eq. (12.131)]
So prediction makes you less certain. That isn't a mistake. That's what time does, if you don't look.

## surprise | 4 · Second beat, you look

[surprise.1 | normal | -]
Now you open your eyes. The radar has a new number, and it says four metres. But you had expected something. What exactly?

[surprise.2 | normal | M&C §12.3.7.1, p. 464, Eq. (12.122)]
You thought that the boat is at two. So a perfect radar would have shown you two. In general, that's H, times the predicted state. It's your guess for the measurement, before you see it.

[surprise.3 | normal | NFBP §1.1.5, p. 5; M&C §12.3.7.1, p. 464, Eq. (12.122)]
And the difference between what you see and what you expected is the most important number in the whole filter. It's called the innovation, and we write it with the Greek letter nu. I like to call it the surprise. Here, it's two metres.

[surprise.4 | question | -]
Is two metres a lot? Should you be worried?

[surprise.5 | normal | -]
You can't say, not without a sigma. There are two reasons why a surprise is never zero. Your prediction was a bit wrong. And the radar is a bit wrong too. These two have nothing to do with each other, so their variances add up.

[surprise.6 | normal | Chen et al. 2018, §II.A, p. 2, Eqs. (9), (13); M&C §12.3.7.1, p. 464, Eq. (12.126)]
We call this sum S. First, take the covariance of the prediction, and look at it with the eyes of the sensor. That's H, P, H transpose. And then add R, the noise of the sensor.

[surprise.7 | normal | -]
In our case, the prediction brings five and a quarter. The radar has a sigma of one metre, so it brings one. Together, that's six and a quarter. And the square root is two and a half metres.

[surprise.8 | normal | -]
So the filter had expected a surprise of about two and a half metres. And it got two. All is well, that's an ordinary day.

[surprise.9 | normal | -]
If the radar had said, forty metres, that would be different. Fifteen sigmas. Then something is broken, the radar, or the model, or your own program. And you should know this before you put this number into your filter.

[surprise.10 | key | Chen et al. 2018, §II.A, p. 2, Eqs. (9), (13)]
So a good filter doesn't only know its estimate. It also knows how much it may be surprised. Keep an eye on S, we come back to it at the end.

## gain | 5 · How much do you believe?

[gain.1 | normal | -]
You thought two. The radar says four. Somebody has to decide now. So where's the boat?

[gain.2 | normal | -]
You could be stubborn, and stay at two. Then you don't need a radar. Or you could believe everything, and jump to four. Then you don't need a model. The truth is somewhere in between.

[gain.3 | normal | M&C §12.3.7.1, p. 464, Eq. (12.122)]
So we take the prediction, and add a part of the surprise. How large this part is, that's the job of the gain, K. This one line is the heart of the filter.

[gain.4 | question | -]
What should K depend on? Think about two people who tell you two different things. When do you listen to the first one, and when to the second?

[gain.5 | normal | M&C §12.3.3, pp. 453–454]
You listen to the one who knows better. If your prediction is vague, and the cloud is large, then the measurement gets the word. If your prediction is sharp, and the radar is noisy, then you hardly move.

[gain.6 | normal | M&C §12.3.3, pp. 453–454]
Let me show you. If P is much larger, say, a sigma of ten metres, then the new estimate is at three point nine eight. That's almost the radar. And if sigma is only ten centimetres, it's at two point zero two. The measurement is the same. The surprise is the same. Only the trust has changed.

[gain.7 | normal | -]
And with our numbers, we end up at three point seven metres. Our prediction was much less certain than the radar, so we go most of the way.

[gain.8 | question | -]
But now look at the speed. The radar hasn't said a word about it. So does the estimate of the speed change?

[gain.9 | normal | -]
It does. From two metres per second, it goes up to two point three. And you know why, because you have seen the cloud. It's leaning. The boat is further than we thought. So it was probably faster too.

[gain.10 | normal | -]
See it in the picture. The radar cuts a strip out of the cloud, straight up and down. But because the cloud leans, this piece of it sits higher. So the new middle is further to the right, and further up.

[gain.11 | normal | -]
This is the magic of the filter, if there's any. You measure one thing, and you learn about another. And it only works because the prediction has tied them together. That's why these corners of P are so precious.

[gain.12 | normal | -]
And how certain are we now? The sigma of the place falls from two point three metres to nine tenths of a metre. That's even a bit better than the radar alone. And the speed gets a little better too.

[gain.13 | normal | M&C §12.3.7, p. 463; §12.3.7.1, p. 464, Eq. (12.125)]
So what's the best K? First, you have to say what best means. We want small errors. So we add up the variances on the diagonal of P plus. This sum is called the trace. And we take the K that makes it as small as possible.

[gain.14 | normal | M&C §12.3.7.1, p. 464, Eqs. (12.125)–(12.126)]
Again, that's a bowl with one lowest point, just like for the marble. And at the bottom, it's flat. So you can find it with the same idea. That's your derivation D three. Do it with single numbers first. And before you begin, say what must come out if the sensor is perfect, and what if it's useless.

[gain.15 | key | M&C §12.3.7.1, p. 464, Eqs. (12.122), (12.125)]
The new estimate is the prediction, plus the gain times the surprise. And the gain is nothing mysterious. It's a fair balance between what you thought and what you see.

## train | 6 · Back to the train

[train.1 | normal | Vallado §10.6.1, Example 10-6, pp. 786–787]
Now you have all the pieces. So let's sit down in the train again. This example is in the book by Vallado, with all the numbers. If you like, check them later with your own program.

[train.2 | normal | Vallado §10.6.1, Example 10-6, pp. 786–787]
The state has three numbers here. The distance to the platform, the speed, and how hard we brake. At the start, we believe six hundred metres, plus or minus fifteen. Forty five metres per second towards the platform, plus or minus five. And one and a half for the brakes, plus or minus one.

[train.3 | normal | Vallado §10.6.1, Example 10-6, p. 788]
Five seconds go by, and we predict. We should be at three hundred and ninety four metres. But look at sigma. It has doubled, from fifteen to thirty two metres. We weren't sure about the speed, and in five seconds, this adds up.

[train.4 | normal | Vallado §10.6.1, Example 10-6, p. 788]
And there's the radar. Three hundred and eighty five. So we're nine metres closer than we thought.

[train.5 | question | -]
What does this tell you about the speed? Are we faster than we believed, or slower?

[train.6 | normal | Vallado §10.6.1, Example 10-6, pp. 788–789]
Faster. The prediction was thirty seven and a half. After the update, it's thirty nine. And the sigma of the place is down to four point nine metres. We trusted the radar almost completely, because our own guess was so poor.

[train.7 | normal | Vallado §10.6.1, Example 10-6, pp. 789–790, Table 10-3]
And so it goes on. Predict, and the uncertainty grows. Update, and it shrinks. If you draw sigma over time, it looks like the teeth of a saw. You'll see this picture in each filter of your life.

[train.8 | normal | Vallado §10.6.1, Table 10-3, p. 790]
Now watch the speed. In the beginning, we knew it to five metres per second. After four radar numbers, it's one point three. We never measured it. And for the brakes, sigma goes from one to zero point two.

[train.9 | normal | Vallado §10.6.1, Example 10-6, pp. 789–790, Table 10-3]
The surprises aren't small, by the way. The third one is minus forty seven metres. The filter had expected about twenty there. So that's more than two sigmas. It can happen. But if it happens again and again, you should ask questions.

[train.10 | normal | Vallado §10.6.1, Example 10-6, p. 789]
After twenty seconds, we're at the platform. And the filter says, we're still doing fifteen metres per second. That's more than fifty kilometres per hour. So no, the train didn't stop. It has a very good filter, and not so good brakes.

[train.11 | question | NFBP §1.1.3, pp. 3–4]
Now here's a puzzle. I give you all the values of P in this table, before the train has even left. No radar number is needed. How can I do that?

[train.12 | normal | NFBP §1.1.3, pp. 3–4]
Look at the equations for P. There's F and Q, H and R. But z isn't there. So P follows its own way, whatever the radar says. And the gain comes from P, so you can compute it before the flight too.

[train.13 | plain | NFBP §1.1.3, p. 3]
That's the same gift as in least squares, and the same trap. P doesn't see that something went wrong. It tells you how good the filter would be, if your four letters were true.

## break | 7 · When P goes bad

[break.1 | normal | M&C §12.3.7.1, p. 465, Eq. (12.127); NFBP §1.1.5, p. 6]
There's one step that I went over quickly. How do you get the new P, after the update? In most books, you find a very short formula for this. The unit matrix, minus K times H, and all that times P minus.

[break.2 | normal | NFBP §1.1.5, p. 6; M&C §12.3.7.1, pp. 464–465]
It's correct, but there's some small print. It's only true if K is the best gain, exactly the best one. On paper, that's no problem. In the real world, it is.

[break.3 | normal | NFBP §1.1.5, p. 6]
For example, you save time, and take K from a table. Or your problem is nonlinear, and your P is only an approximation. Then your K isn't quite the best. It still works, the estimate is still useful. But how good is it?

[break.4 | normal | -]
Let's try it with our boat, and a gain that somebody just made up. The short formula gives you this matrix. Look at the corners. What's wrong with it?

[break.5 | normal | -]
The two corners are different. One is positive, and the other one is negative. In a covariance, they have to be the same, because the error of place and speed is the same as the error of speed and place. So this isn't the shape of any cloud.

[break.6 | normal | M&C §12.3.7.1, p. 464, Eq. (12.124); NFBP §1.1.5, p. 6, Eq. (1.41)]
There's a longer formula, and it's true for any gain, good or bad. It's called the Joseph form. I'm not going to show it to you, because you will find it yourself. In derivation D four, you do it with single numbers.

[break.7 | normal | -]
But I can show you that it's right. We take four hundred boats, with the bad gain, and we look at their real errors. That's this cloud. And here's the ellipse of the Joseph form. It fits.

[break.8 | question | -]
So with the best gain, you could use the short one, couldn't you? On paper, both are the same.

[break.9 | normal | -]
On paper. But now we compute it, with numbers that have only about seven digits. Small computers like to do that, because it's fast. We don't know much, our sigma is a hundred metres. And then a very sharp sensor comes along, with one centimetre.

[break.10 | normal | -]
The new sigma should be one centimetre. The short formula gives us zero. Exactly zero. The filter now thinks that it's perfect. And one of the corners isn't zero, so the matrix has even become a bit negative in one direction.

[break.11 | normal | M&C §12.3.7.4, p. 468; NFBP §7.1, p. 63]
You know what happened. Two almost equal numbers were subtracted, and the digits were gone. It's the same enemy as in lecture one. And do you remember the Cholesky factor? This is the moment where it stops with an error.

[break.12 | normal | NFBP §1.1.5, p. 6; M&C §12.3.3, p. 453]
The Joseph form gives us one centimetre, as it should be. It costs a few more multiplications. But it adds up things that can't be negative. So it's much harder to break. Harder, but not impossible.

[break.13 | normal | NFBP §7.1, p. 63; M&C §12.3.7.4, p. 469]
And that brings us back to Apollo. They didn't store P, but a square root of it. If you multiply a square root by itself, nothing negative can come out. A man called James Potter had this idea, and his method flew on board. The filter of the Orion capsule still does something like this.

[break.14 | key | NFBP §1.1.5, p. 6; M&C §12.3.7.1, p. 464]
So remember this. The estimate can look fine while P is already nonsense. And with a bad P, the next gain is bad too. In your filter, you use the Joseph form.

## same | 8 · Is it really the same as least squares?

[same.1 | normal | -]
At the beginning, I claimed something. I said that you lose nothing, if you only keep x hat and P. That's a big claim. So let's test it, with an old friend.

[same.2 | normal | Vallado §10.2.1, Example 10-1, p. 739]
Here's the marble again. One, one, two, three, three, four, four, six. In lecture one, we had all eight points, and we got a line with a slope of two thirds.

[same.3 | normal | -]
Now we give the points to a Kalman filter, one after the other. The state is the height of the marble, and the slope. F says that each step adds the slope to the height. And nobody touches the marble. So there's no wind, and Q is zero.

[same.4 | normal | -]
In the beginning, the filter knows nothing, so we give it a huge P. After the first point, it knows the height, but no slope. After the second, it says, the marble doesn't move at all. That's what these two points tell you.

[same.5 | normal | -]
Then comes the third point, and the slope jumps up to one half. Zero point seven. Zero point six. With each point, the filter changes its mind, but a little less each time.

[same.6 | question | -]
And now the last one. What do you think? Will it be close to two thirds?

[same.7 | normal | M&C §12.3.7.1, p. 464; §12.3.3, p. 453]
It's two thirds. And the height is five point three three, exactly the end of our line. It isn't close to the answer of least squares. It is the answer of least squares. The filter found it, and it never saw more than one point at a time.

[same.8 | normal | Vallado §10.6, p. 778, Fig. 10-7]
There's one difference that you should see. Least squares gave us one line for the whole time, and it's looking back from the end. The filter gives us an answer for each moment, only with what it knew until then.

[same.9 | normal | M&C §12.3.7.3, p. 468]
If you want the best answer for the past, with all that you learned later, then you have to go back once more. This is called smoothing. We'll do it in lecture four.

[same.10 | plain | M&C §12.3.7.1, p. 464]
In the lesson, your own filter has to pass this test. It must agree with least squares in the first seven or eight digits. It's a wonderful test. If you have one index wrong, it will tell you.

## white | 9 · Listen to the surprises

[white.1 | normal | -]
One question is left. Your filter runs. It gives you nice numbers. How do you know that it's healthy? In flight, nobody tells you the truth.

[white.2 | normal | -]
You don't know the truth. But you do know the surprises. In each second, the filter says what it expects, and then it hears the answer. So let's draw all these surprises over time. And around them, plus and minus two times the square root of S.

[white.3 | normal | Åström and Murray §8.4, p. 8-18; Chen et al. 2018, §II.A, p. 2, Eqs. (13)–(15)]
In a healthy filter, about ninety five out of a hundred are inside this band. And they jump around like rain on a roof. There's no pattern. One surprise says nothing about the next one. We say that the innovations are white.

[white.4 | question | -]
Why must it be like that? Imagine that you see five positive surprises in a row, and then five negative ones, and then five positive ones again. What would you do?

[white.5 | normal | Åström and Murray §8.4, p. 8-18]
You'd say, wait a minute. I can guess the next one. But if you can guess it, then the filter could have done that too, and it didn't. It left something on the table. A good filter takes all that can be known out of the past, and only the really new part is left. That's why it's called innovation.

[white.6 | normal | -]
Here's a sick filter. The boat goes up and down in long waves, and the model knows nothing about them. The estimate still looks quite good. But look at the surprises. You can see the waves in them.

[white.7 | normal | -]
So you don't need the truth to see that something is wrong. You need the surprises, and you need patience. In lecture four, we make a real test out of this, with numbers and limits.

[white.8 | normal | NFBP §3.1, p. 29]
And there's one more thing that goes wrong all the time, and it has nothing to do with mathematics. It's the time. Which measurement belongs to which moment? In a real satellite, a number may come late. If you take it for the wrong second, your boat is in the wrong place.

[white.9 | normal | -]
So in our course, there's a rule. The number zero is the start, and there's no measurement yet. And then, for each step, you first predict, and then you update with the measurement of this step. It's written in the lesson. Read it before you write the first line of code.

[white.10 | plain | Åström and Murray §8.4, p. 8-18]
A filter talks to you all the time. Its surprises should sound like noise. If you hear a melody, look for the mistake.

## recap | What stays

[recap.1 | normal | M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86)]
Let's put it together. The past fits into two things, x hat and P. An old estimate is just one more measurement. So you never have to start again from the beginning.

[recap.2 | normal | M&C §12.3.7.1, pp. 465–466, Eqs. (12.129), (12.131)]
First beat, predict. The estimate goes through F. P goes through F from both sides, plus Q. The cloud leans over and grows, and you know less than before.

[recap.3 | normal | M&C §12.3.7.1, p. 464, Eq. (12.122)]
Second beat, update. You compare what you see with what you expected. A part of this surprise goes into the estimate, and the gain says how much. The cloud shrinks. And because it was leaning, you also learn what you never measured.

[recap.4 | normal | NFBP §1.1.5, p. 6; M&C §12.3.7.1, p. 464]
P has to stay a real covariance. So you use the Joseph form. And you listen to the surprises, because they are the only witness on board.

[recap.5 | normal | -]
Now it's your turn. In the lesson, you write the filter in four functions. In derivation D three, you find the best gain. In D four, you find the true variance for any gain. And there's a picture where you can run your own filter, with wind and without. Play with it, and look closely at what happens.

[recap.6 | question | -]
And think about this until next time. Today, F and Q fell from the sky. I just said, a quarter for the place, and a quarter for the speed. But where do they come from? And what if you measure ten times per second, and not once? Is it then the same Q?

[recap.7 | normal | -]
It isn't. Physics doesn't come in steps. It's written in differential equations. And the wind doesn't push once per second. It pushes all the time. How you turn this into a clean F and a clean Q, that's lecture three. See you there.
