# m05.L4 Tuning, consistency and smoothing

## open | The filter that stopped listening

[open.1 | normal | NFBP §4.1, pp. 33–34]
In the early nineteen seventies, engineers prepared the navigation for the Space Shuttle. Their filter had very good sensors. And with these good sensors, it behaved in a strange way.

[open.2 | normal | NFBP §4.1, pp. 33–34]
At the beginning, the error was large. Then came the first few measurements, and they were very precise. So the filter became sure of itself, very quickly. Its sigma got small. But the real error was still large.

[open.3 | normal | NFBP §4.1, p. 34]
And then new measurements came in. They said clearly, you're wrong. And what did the filter do? It began to ignore them. It was so sure that it didn't listen any more.

[open.4 | question | -]
You know people like that. But how do you notice it, when it's a filter? It doesn't look angry. It gives you a number and a sigma, and both look fine.

[open.5 | normal | -]
In the last lecture, we built a clean Q from the wind. But the strength of the wind was a number that somebody has chosen. Maybe it's right. Maybe it's ten times too small. The filter runs in both cases.

[open.6 | normal | -]
So today we ask only one question. Is this filter honest? If it says, I'm wrong by about two metres, is it then really wrong by about two metres?

[open.7 | key | -]
By the end of this lecture, you will be able to do three things. Test if a filter is honest, in a simulation and in flight. Say what's wrong, if it isn't. And go back over your data, to find the best answer for the past.

## honest | 1 · What does honest mean?

[honest.1 | normal | -]
Let's begin with the weather. A man on television says, tomorrow it rains, with seventy percent. And the next day, the sun is shining. Did he lie?

[honest.2 | normal | -]
You can't say that. He also said, thirty percent that it stays dry. With one day, you'll never catch him. But write it down for a year. Take all the days when he said seventy percent, and count. If it rained on seven out of ten of them, then he's honest.

[honest.3 | normal | Chen et al. 2018, §II.A–B, p. 2, Eqs. (11)–(12)]
It's the same with a filter. The estimate is its forecast, and P says how sure it is. One error tells you nothing. But over many errors, two things must be true. On average, the error is zero. And the errors are really spread as wide as P says.

[honest.4 | normal | Chen et al. 2018, §II.A–B, p. 2]
Such a filter is called consistent. It knows how wrong it can be. It doesn't mean that the filter is good. A bad sensor gives you large errors, and that's all right, as long as the filter tells you so.

[honest.5 | question | -]
So which one do you want on your spacecraft? A filter that's wrong by five metres, and says five. Or one that's wrong by three metres, and says ten centimetres?

[honest.6 | normal | -]
The first one. You can plan with five metres. You keep a larger distance, and that's it. With the second one, you fly much too close, because you believe the ten centimetres.

[honest.7 | plain | Chen et al. 2018, §II.A–B, p. 2]
Honest means, the real errors are as large as the filter says. And you can't see that from one number. You have to count.

## ruler | 2 · A ruler for errors

[ruler.1 | normal | -]
To count, we need a measure for one error. Is it large, or is it small? Let's say, the error is three metres. Is that a lot?

[ruler.2 | normal | -]
It depends on what the filter has promised. If it said, sigma is six metres, then three is nothing special. If it said, one metre, then three is a lot. So we don't count in metres. We count in sigmas.

[ruler.3 | normal | -]
So divide the error by sigma. And because plus and minus don't matter here, we square it. Three metres with a sigma of six, that gives one quarter. Three metres with a sigma of one, that gives nine.

[ruler.4 | question | -]
But our state has more than one number. There's a place and a speed. And P is an ellipse, and it leans. How do you count in sigmas now?

[ruler.5 | normal | -]
Look at these two errors. They have the same length. But one lies along the ellipse, and the other one lies across it. The first one is normal. The second one is strange, because the filter was very sure in this direction.

[ruler.6 | normal | Chen et al. 2023, §III.A, p. 6, Eqs. (9)–(10)]
Here's the trick. We stretch and turn the picture, until the ellipse becomes a circle with a radius of one. This is called whitening. What does the job is a square root of P, turned upside down. And after that, all directions are equal.

[ruler.7 | normal | Chen et al. 2023, §III.A, p. 6, Eqs. (7)–(10)]
In this new picture, you just take a ruler. You measure from the middle to the point, and you square it. And if you write this with the old numbers, you get the error, times P inverse, times the error again.

[ruler.8 | normal | Chen et al. 2023, §III.A, p. 6, Eq. (7)]
It has a long name, the normalized estimation error squared. People write N E E S for it, and they say nees. It's just one number per moment. It says, how large is this error, if I believe what the filter says?

[ruler.9 | question | -]
What should come out, if the filter is honest? Think of one state first. The error is divided by its own sigma. How large is that, squared, on average?

[ruler.10 | normal | Chen et al. 2023, §III.A, p. 6, Eqs. (10)–(11)]
One. That's what sigma means. The mean of the squared error is sigma squared. And now you have a place and a speed. After the stretching, they're two independent numbers, and each one brings a one. So on average, you get two.

[ruler.11 | key | Chen et al. 2023, §III.A, p. 6, Eqs. (7), (11)]
So here's your ruler. The error, times P inverse, times the error. And for an honest filter, the mean is the number of states. No metres any more, no seconds. The same rule for a boat and for a Moon lander.

## hundred | 3 · A hundred flights

[hundred.1 | normal | -]
Now let's use it. Here's one flight with an honest filter. The state has two numbers, so we expect two. And we get two, then zero point seven, then one point four. And near the end, there's even a seven.

[hundred.2 | question | -]
Is a seven bad? Would you stop the mission?

[hundred.3 | normal | Chen et al. 2023, §III.A, p. 6, Eqs. (10)–(11)]
Let's see what's normal. Here are five thousand errors of an honest filter. Most of them are small, below two. But there's a long tail. This shape has a name, chi square, and the number of states is its number of degrees of freedom.

[hundred.4 | normal | -]
For two states, five percent of the values lie above six. So in fifty steps, two or three of them are that large. A seven is no reason to worry. One flight tells you almost nothing, just like one day of weather.

[hundred.5 | normal | Chen et al. 2023, §III.B, p. 7, Eq. (12); Chen et al. 2018, §II.B, p. 2]
So we fly a hundred times. That's called a Monte Carlo test. Same mission, but each time with new noise and a new error at the start. And then, at each moment, we take the average over all hundred flights.

[hundred.6 | normal | -]
Look at what the average does. The peaks are gone. It stays close to two, but not exactly. It still wobbles a bit, because a hundred isn't infinite.

[hundred.7 | question | -]
How much may it wobble? When would you say, no, that's not chance any more?

[hundred.8 | normal | Chen et al. 2018, §II.B, p. 3; Chen et al. 2023, §III.B, p. 7, Eq. (14)]
We need a band. You know how a single value is spread. So you can compute how the average of a hundred is spread. For two states, ninety five percent of the averages lie between one point six three and two point four one.

[hundred.9 | normal | -]
You compute this band yourself in the lesson, with one function. The only thing that you have to think about is, how many squares are added up in total? Then you divide by the number of flights.

[hundred.10 | normal | Chen et al. 2018, §II.B, p. 3; Chen et al. 2023, §III.B, p. 7, Eq. (14)]
And here's our honest filter with its band. It's inside nearly all the time. In fifty one steps, it's outside twice. That's fine. Five percent may be outside. That's what the band means.

[hundred.11 | normal | Chen et al. 2023, §III.B, p. 7]
If you make more flights, the band gets tighter, and you see smaller mistakes. So with ten flights, you only find a filter that's terribly wrong. With a thousand, you find one that's a bit wrong.

[hundred.12 | plain | Chen et al. 2023, §III.B, pp. 6–7]
One flight is weather. A hundred flights are climate. Average over the flights, draw the band, and see if you stay inside.

## sure | 4 · Too sure, or too scared

[sure.1 | normal | -]
Now we do something mean. We take the same boat, and the same wind. But we tell the filter that the wind is four times weaker than it really is. All the rest is right.

[sure.2 | question | -]
What will happen? Does the average go up, or down?

[sure.3 | normal | Chen et al. 2023, §III.B, p. 7; Chen et al. 2018, §II.B, p. 3]
It goes up, to about four and a half. Far above the band. The filter thinks, there's hardly any wind, so I know well where I am. P is too small. And if you divide by something that's too small, you get too much.

[sure.4 | normal | Chen et al. 2023, §III.B, p. 7; NFBP §2.3.2, p. 27]
This filter is overconfident. Some people say optimistic, and N A S A has a nice word for it, filter smugness. It happens when the filter doesn't know about something that disturbs it.

[sure.5 | normal | Chen et al. 2023, §III.B, p. 7; Chen et al. 2018, §II.B, p. 3]
And now the other way. We tell it that the wind is four times stronger. The average falls to one point three, and that's below the band. The errors are smaller than the filter believes. It's too scared.

[sure.6 | normal | -]
Is that a problem? It's safer than the other one. But it isn't free. This filter doesn't trust its own model, so it runs after each noisy measurement. The estimate shakes more than it has to. And you keep more distance than you need.

[sure.7 | question | -]
If you had to choose, which side is more dangerous?

[sure.8 | normal | -]
The one above the band. It says, all is well, and it isn't. And there's more to it. An overconfident filter can get worse and worse, all by itself. We'll see that in a moment.

[sure.9 | normal | Chen et al. 2018, §II.B, p. 2]
So this is how you tune. You don't turn a knob until the curve looks nice. You run the hundred flights, and you look at where the average is. Above the band, the filter has to become more careful. Below, it may trust itself more. And then you try again.

[sure.10 | key | Chen et al. 2023, §III.B, p. 7]
Above the band, too sure. Below the band, too scared. Inside, it's honest.

## flight | 5 · In flight, nobody knows the truth

[flight.1 | normal | Chen et al. 2023, §III.A, p. 6]
There's a catch. For the error, you need the truth. In a simulation, you have it, because you made it up. But in orbit? If you knew the truth, you wouldn't need a filter.

[flight.2 | question | -]
So what can you still see in flight? What do you have on board that tells you something about your errors?

[flight.3 | normal | NFBP §9.1, p. 93, Eqs. (9.1)–(9.2); Chen et al. 2023, §III.A, p. 6, Eq. (8)]
The surprises. You remember them from lecture two. The measurement, minus what you had expected. And the filter also tells you how large they may be, with the matrix S. So we take the same ruler again. The surprise, times S inverse, times the surprise.

[flight.4 | normal | Chen et al. 2023, §III.A, p. 6, Eqs. (8), (11)]
This is the normalized innovation squared, N I S, or nis. And for an honest filter, its mean is the number of measurements. For our radar, that's one number at a time. So the mean should be one.

[flight.5 | normal | Chen et al. 2018, §II.B, p. 2, footnote 1]
But we can't fly a hundred times. We have this one flight. So we average over time instead. In a long flight, there are thousands of surprises, and each one is a small test.

[flight.6 | normal | -]
Let's look at our three filters. The honest one gets almost exactly one. The one that's too sure, one point four. And the one that's too scared, zero point eight. The differences are smaller than before, but you can see them.

[flight.7 | question | -]
Why are they smaller? The filter is just as wrong as before.

[flight.8 | normal | -]
Because S has two parts. The uncertainty of the filter, and the noise of the radar. And the radar noise was right all the time. It covers up a part of the mistake. So this test is a bit weaker, but you can do it in flight, and that's worth a lot.

[flight.9 | normal | Chen et al. 2018, §II.A, p. 2, Eqs. (13)–(15)]
And there's a second test. You know that the surprises should sound like rain, and not like a melody. So compare each surprise with the one before. In an honest filter, they have nothing to do with each other.

[flight.10 | normal | -]
You multiply the neighbours, and take the average. For the honest filter, that's almost zero. If the filter thinks that the wind is ten times weaker, it's about one half. So if one surprise is positive, the next one is probably positive too. The filter is running behind, and it doesn't catch up.

[flight.11 | normal | NFBP §9.1, p. 93, Eq. (9.2)]
The same ruler has another job on board. Sometimes a sensor gives you complete nonsense. If the squared surprise is far too large, the filter throws this measurement away. This is called editing.

[flight.12 | question | -]
Now put these two things together. The filter is much too sure of itself. And it throws away all that surprises it too much. What happens?

[flight.13 | normal | -]
It throws away the good measurements. Exactly the ones that could help. And then it only predicts, with its eyes closed, and it's still sure. So before you switch on such a guard, make sure that the filter is honest.

[flight.14 | key | Chen et al. 2023, §III.A, p. 6; Chen et al. 2018, §II.A–B, p. 2]
With the truth, you test the errors. Without the truth, you test the surprises. They must have the right size, and they mustn't have a memory.

## lost | 6 · How a filter gets lost

[lost.1 | normal | -]
Let's go back to the Shuttle, and watch a filter get lost. Here's our boat again, and the filter thinks that there's almost no wind. A thousand times less than there really is.

[lost.2 | normal | -]
In the beginning, all is well. The errors are small. And with each measurement, P gets smaller. That's what it's made for. More data, more certainty.

[lost.3 | normal | M&C §12.3.3, p. 454]
But P isn't only a report. It also makes the gain. If P gets small, the gain gets small. And then the filter listens a bit less to the next measurement. It trusts its old estimate more and more.

[lost.4 | normal | -]
And now the wind slowly pushes the boat away. The radar says so, again and again. The surprises grow. And the filter says, that must be noise.

[lost.5 | normal | -]
Look at the picture. The grey band is what the filter promises, plus and minus seventy centimetres. And the red line is the real error. It goes up to more than eleven metres.

[lost.6 | question | -]
Would it help to wait? Would more measurements bring the filter back?

[lost.7 | normal | M&C §12.3.1, p. 450; M&C §12.3.3, p. 454]
No. Each new measurement makes P a bit smaller, so it's getting even more deaf. The more it sees, the less it listens. This is called divergence.

[lost.8 | normal | M&C §12.3.7, p. 463]
And now you see what Q is good for. It isn't only there to describe the wind. It keeps the filter awake. In each step, it adds a bit of doubt. So old measurements slowly lose their weight, and new ones always count. The book calls this a fading memory.

[lost.9 | normal | -]
Take the simplest filter of all, for one number that hardly moves. Here's how much each old measurement still counts today. With a good Q, the last ones count most, and the old ones fade away. With almost no Q, all of them count the same. Even the one from an hour ago, when the boat was somewhere else.

[lost.10 | normal | NFBP §4.1, pp. 33–34]
And the Shuttle? There, the reason was a bit different. The measurements weren't linear, and the filter treated them as if they were. The cure was to take the first good measurements a bit less seriously. That slows P down. It's called underweighting, and it flew on the Shuttle, and later on Orion.

[lost.11 | plain | NFBP §2.3.2, p. 27; M&C §12.3.3, p. 454]
A small P is a promise. If it's wrong, the filter stops listening, and then it gets lost. And the worst thing is that it never tells you.

## blind | 7 · What you can never see

[blind.1 | normal | -]
There's another way to go wrong, and no Q in the world can help you there. Sometimes, your sensors just can't see what you want to know.

[blind.2 | normal | -]
Take a pencil, and point it straight at your eye. Now somebody rolls it between two fingers. The tip stays where it is. If you only see where the pencil points, you'll never notice that it's rolling. No matter how good your eyes are.

[blind.3 | normal | M&C §5.6.1, p. 213, Eq. (5.140)]
A satellite with one sun sensor has exactly this problem. It measures one direction, the direction to the Sun. You turn the satellite about this direction, and the measurement doesn't change at all. So one of the three angles is invisible.

[blind.4 | normal | M&C §5.6.1, p. 213, Eq. (5.140)]
Do you remember the information matrix? For one direction, two of its three numbers are good. And the third one is zero. Zero information about the turn around the Sun line. And if you measure it a thousand times, a thousand times zero is still zero.

[blind.5 | question | -]
What does this do to P? Two directions get better with each measurement. And the third one?

[blind.6 | normal | NFBP §5.1.1, pp. 41–42; NFBP §5.2.1, pp. 43–44]
It stays as it was in the beginning. That's the best case. And if there's some Q in this direction, it even grows, further and further. The ellipse becomes a cigar. A good filter shows you honestly that it's blind there. So look at each direction of P, and not only at one number.

[blind.7 | normal | -]
In this case, you could see it with a pencil. But what if your state has fifteen numbers? Then you need a test.

[blind.8 | normal | Åström and Murray §8.1, p. 8-3; NFBP §1.1.3, p. 4, Eq. (1.25)]
Here's the idea. You don't look only once. You look now, and you see H times the state. One step later, the state has gone through F. So you see H times F times the state. Then H, F, F. And so on. Each look can show you something new, because the system has moved.

[blind.9 | normal | NFBP §1.1.3, p. 4, Eq. (1.25)]
Write all these rows below each other, as many as you have states. This is the observability matrix. And then you ask, how many of its rows are really different? That's its rank.

[blind.10 | normal | Åström and Murray §8.1, p. 8-3, Theorem 8.1; NFBP §1.1.3, p. 4, Eq. (1.25)]
If the rank is equal to the number of states, then you can find each of them, if you wait long enough. The system is called observable. If the rank is smaller, then there's at least one direction that never shows up. Not now, and not later.

[blind.11 | question | -]
And if you have such a direction, what do you do? More measurements? A better sensor of the same kind?

[blind.12 | normal | M&C §5.6.1, p. 213, Eq. (5.141)]
Neither of them. You need a different look. For our satellite, take a second direction, for example the magnetic field, or a star. If it doesn't point along the first one, all three angles are visible.

[blind.13 | plain | NFBP §1.1.3, p. 4, Eq. (1.25); Åström and Murray §8.1, p. 8-3]
So check the rank before you write the filter. In a direction that you can't see, there's nothing to tune.

## settle | 8 · When the filter settles down

[settle.1 | normal | M&C §12.3.7.1, p. 466]
Now something pleasant. Let a healthy filter run for a while, with the same F, the same H, the same noise. Then look at P. At first, it changes quickly. And after a while, it doesn't change any more.

[settle.2 | normal | -]
More exactly, the saw teeth all look the same. In each step, the wind makes you a bit less certain. And then the measurement makes you a bit more certain.

[settle.3 | question | -]
And why does it stop at this height? Why doesn't P go to zero, after thousands of measurements?

[settle.4 | normal | -]
Because there's a balance. If P is large, a measurement helps a lot, and P falls. If P is small, a measurement hardly helps, but the wind still adds the same as always. So P rises. In between, there's one height where the two are equal.

[settle.5 | normal | M&C §12.3.7.1, p. 466; NFBP §1.1.3, p. 4]
This is called the steady state. And if P doesn't change, the gain doesn't change either. So for a simple system, you can compute the gain once on the ground, and use it forever. For a small computer, that's a gift.

[settle.6 | normal | -]
In derivation D seven, you find this height yourself, for a random walk with one measurement. You have all that you need. Write down what the wind adds, and what the measurement takes away. And then say that they're equal.

[settle.7 | plain | NFBP §1.1.3, p. 4]
But keep in mind when it's true. The system must stay the same, and the filter must be able to see what matters. If the system itself changes all the time, then the gain has to change with it.

## back | 9 · Going back

[back.1 | normal | -]
One promise is still open. In lecture two, I said that you can go back once more, if you want the best answer for the past. Let's do it.

[back.2 | normal | -]
You're driving, and your navigation follows you with satellites. Then you go into a long tunnel, and there's no signal any more. Where are you now? The filter can only guess, from the speed that you had at the entrance. And with each second, it's less certain.

[back.3 | normal | -]
In our simulation, sigma grows to almost seven metres. Then you come out at the other end, the signal is back, and the estimate jumps to the right place.

[back.4 | question | -]
Now it's evening, and you want to know where you were in the middle of the tunnel. Would you still take the answer of the filter?

[back.5 | normal | -]
Of course not. Now you know more. You know where you went in, and also where you came out, and how fast you were there. So you can say much better what happened in between. It's like in a detective story. On the last page, you suddenly understand what happened on page fifty.

[back.6 | normal | M&C §12.3.7.3, p. 468; NFBP Ch. 10, p. 95]
This is called smoothing. The filter uses all measurements up to now. The smoother uses all measurements, also the ones that came later. The most common one was found by Rauch, Tung and Striebel, in nineteen sixty five.

[back.7 | normal | M&C §12.3.7.3, p. 468, Eq. (12.138)]
And it's surprisingly simple. First, you run your normal filter from the beginning to the end, and you store all that it says. Then you stand at the last step. There, the filter has already seen everything. So its answer is the final one.

[back.8 | normal | M&C §12.3.7.3, p. 468, Eq. (12.139)]
And from there, you walk back, step by step. In each step, you ask, what did the filter predict for tomorrow? And what do we know today about tomorrow? The difference is a surprise, but this time it comes from the future. And a part of it goes into the old estimate.

[back.9 | normal | M&C §12.3.7.3, p. 468, Eq. (12.139)]
You know this kind of line. The old estimate, plus a gain, times a difference. This gain is called C. It's made of P, and F, and the predicted P. It says how strongly today and tomorrow are tied together.

[back.10 | normal | -]
Look at the tunnel now. The band of the filter opens like a trumpet. And the band of the smoother is a thin lens. In the middle, sigma is one point two metres, and not seven.

[back.11 | question | -]
And what happens at the very last point? Is the smoother better than the filter there?

[back.12 | normal | M&C §12.3.7.3, p. 468, Eq. (12.138)]
No, there they're the same. At the last point, there's no future that could help. But before that, the smoother is never worse than the filter.

[back.13 | normal | M&C §12.3.7.3, p. 468; NFBP Ch. 10, p. 95; M&C §6.2.2, p. 246]
So why don't we do it all the time? Because in flight, you can't wait for the future. A control loop needs the answer now. The smoother works on the ground, after the flight. There, it tells you the best path that you flew. And you can use it to calibrate a gyro, or to check your filter.

[back.14 | normal | NFBP Ch. 10, p. 95]
A word of caution. The version that we use is short and easy to read. But it can get into trouble with rounding errors. N A S A recommends a different form for serious work, with two filters, one forward and one backward. The idea is the same.

[back.15 | key | M&C §12.3.7.3, p. 468]
The filter knows the past. The smoother knows the whole story. So use the filter to fly, and the smoother to understand the flight.

## recap | What stays

[recap.1 | normal | Chen et al. 2018, §II.A–B, p. 2, Eqs. (11)–(15)]
Let's put it together. A filter gives you an answer, and a promise. Honest means that the promise is true. And you find that out by counting, over many flights, or over a long time.

[recap.2 | normal | Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (7)–(14)]
You measure an error with the ruler of the filter itself. With the truth, you take the error and P. In flight, you take the surprise and S. Above the band, the filter is too sure. Below, it's too scared.

[recap.3 | normal | M&C §12.3.3, p. 454; M&C §12.3.7, p. 463]
Too sure is the dangerous side. P gets small, the gain gets small, and the filter stops listening. Q keeps it awake.

[recap.4 | normal | NFBP §1.1.3, p. 4, Eq. (1.25); M&C §12.3.7.3, p. 468]
And before all that, ask if your sensors can see what you want to know. The rank tells you. And when the flight is over, go back once, and read the story with the end in mind.

[recap.5 | normal | -]
In the lesson, you write four small functions. The ruler, the band, the observability matrix, and the smoother. Then you can run a hundred flights with your own filter. If the average stays inside the band, that's a good feeling. You've built something that knows how wrong it can be.

[recap.6 | normal | -]
And with that, module five is complete. You can fit a line, you can run a filter, you can turn physics into steps, and you can test all of it. In the project, you'll need every one of these things.

[recap.7 | question | -]
But we've cheated a bit. In all four lectures, the world was linear. F was a matrix, and H was a matrix. Now think of a radar that measures a distance and an angle. Or of a satellite that turns. There's no such matrix. What then?

[recap.8 | normal | -]
Then we bend the truth a little, and pretend that the world is straight, just around our best guess. It works surprisingly well, and it has its traps. That's module six, and the extended Kalman filter. See you there.
