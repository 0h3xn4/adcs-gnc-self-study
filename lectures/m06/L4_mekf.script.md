# m06.L4 Multiplicative EKF for attitude

## open | Opening

[open.1 | normal | -]
Try this at home. Stand at one end of a long room, close your eyes, and walk straight to the other end. You know how long your steps are, and you feel every turn of your body. So for the first few steps, you're doing well. But then you slowly drift away. And you don't notice it.

[open.2 | normal | -]
Now do it again, but every ten steps, you open your eyes for a moment. You see the door, and you correct yourself. And then you close them again. Suddenly it's easy.

[open.3 | normal | -]
And after a few looks, something interesting happens. You notice that you're always too far to the left. Every time. So you think, aha, I have a pull to the left. And from now on, you walk a little bit more to the right, even with your eyes closed. You've learned something about yourself.

[open.4 | normal | -]
That's this lecture. The steps with closed eyes are the gyro. The short looks are the arrows to the sun and the stars. And the pull to the left is the bias of the gyro. We're going to build a filter that does all of this, for a satellite.

[open.5 | normal | M&C §6.1.3, p. 239; Markley et al. 2005, §III.C, p. 7; Markley et al. 2005, §XII, p. 27]
It has a long name. The multiplicative extended Kalman filter. Most people just say M E K F. The idea was first used in nineteen sixty nine, and it has flown on a great number of space missions. A big survey calls it the method of choice for the great majority of applications.

[open.6 | plain | -]
And you already have all the parts. The quaternion is from module one. The Kalman filter is from module five. The linearization, the gyro, and the arrows are from the last three lectures. Today, we put them together. There's only one new idea. But it's a really good one.

[open.7 | key | -]
After this lecture, you know why you can't simply add a correction to a quaternion. You know how the filter carries the attitude with the gyro, and corrects it with arrows. You understand how it finds the bias, although no sensor ever measures it. And you know how to test if it works.

## blind | Eyes closed, eyes open

[blind.1 | normal | -]
Let's put some numbers on our two helpers. First the gyro. In our example, it's a cheap one. Its bias is about zero point four degrees per second. Every hundred seconds, that's forty degrees. If you only listen to the gyro, you're lost after two minutes.

[blind.2 | normal | -]
But look at the short times. From one moment to the next, the gyro is wonderful. It's smooth, it's fast, and it feels every little move. It just has no idea where it started, and it slowly runs away.

[blind.3 | normal | -]
Now the arrows. We have two of them, and each one has an error of about half a degree. With Wahba's method, one photo gives us the attitude with an error of zero point nine degrees. That's not great. But it's just as good after an hour, or after a year. It never runs away.

[blind.4 | normal | -]
So one helper is good for a short time, and the other one is good for a long time. They have exactly opposite weaknesses. If you find a pair like this, you're a lucky engineer.

[blind.5 | question | -]
What do you expect if we put them together? Something in the middle? Better than the gyro, but worse than the arrows?

[blind.6 | normal | -]
No, it's better than both. In our simulation, with the same sensors, the filter has an error of zero point three degrees. That's three times better than a single photo. The gyro connects all the photos over time. So the filter can average many of them, although the satellite is turning all the while.

[blind.7 | normal | M&C §6.2.1.4, pp. 245–246]
You might ask, why don't we use the equations of motion for the time in between? You know them from module two. Torques, inertia, Euler's equations. You can do that. But then you need to know every little torque. And a good gyro simply measures what really happens. So most attitude filters let the gyro do this job.

[blind.8 | key | -]
The gyro is good for a short time, and it runs away. The arrows are rough, but they never run away. Together, they're better than each one alone.

## add | Why you can't just add

[add.1 | normal | M&C §6.1.2, p. 237]
Let's try the obvious thing first. We take the extended Kalman filter from the first lecture of this module. What do we want to know? The attitude, so that's a quaternion with four numbers. And the bias of the gyro, that's three numbers. So our state has seven numbers.

[add.2 | normal | M&C §6.1.2, p. 237, Eq. (6.1)]
And you remember the update. The new estimate is the old estimate, plus the gain times the surprise. Plus. And this small plus is our problem.

[add.3 | normal | -]
Let's do it with numbers. Our quaternion has the length one, as it should. Now the filter wants to add a small correction. A bit more here, a bit less there. We add the numbers, and we compute the length again. One point zero five. Five percent too long.

[add.4 | normal | -]
So this isn't a rotation anymore. It's just four numbers. If you turn a vector with it, the vector gets longer. Your satellite would grow a little bit with every star that it sees.

[add.5 | question | -]
You could say, no problem. After every step, I divide by the length, and it's one again. Is that good enough?

[add.6 | normal | M&C §6.1.2, p. 238]
It's not stupid. Many people have done it, and often it works. But it only covers the wound. The real problem is deeper, and it's in the covariance.

[add.7 | normal | -]
Think of a point on the surface of the earth. How many numbers do you need for it? Two. Latitude and longitude. But you can also use three, measured from the centre of the earth. X, y, and z. Now your point has a small error. In which directions can it move? North and south, east and west. But not up and down, because it has to stay on the ground.

[add.8 | normal | -]
So in three numbers, your cloud of errors isn't a ball. It's a pancake. It's wide, and there's almost no thickness. And the better you know your place, the thinner this pancake gets.

[add.9 | normal | M&C §6.1.2, p. 238, Eq. (6.8)]
It's the same with a quaternion. It lives on a ball in four dimensions. Three directions are free, and in the fourth one, it can't move. I tried it on the computer. With an attitude error of ten degrees, the pancake is nine times wider than it's thick. With one degree, it's more than ninety times wider. And it goes on like this.

[add.10 | normal | M&C §6.1.2, p. 238, Eq. (6.8) and footnote 2]
A Kalman filter doesn't like pancakes. It has to compute with this matrix, and to invert things. And the better your filter gets, the more dangerous its own numbers become. That's an ugly joke. You're punished for being good.

[add.11 | normal | M&C §6.1.3, p. 240]
And the reason is simple. We're using four numbers for something that only has three freedoms. An attitude error has three directions. Not four. So we need a way to write the error with three numbers.

[add.12 | key | M&C §6.1.2, pp. 237–238]
If you add a correction to a quaternion, its length breaks. And four numbers for three freedoms make a covariance that's as thin as a pancake.

## split | The address and the note

[split.1 | question | -]
But wait. In module one, we learned that three numbers are never enough. Every set of three angles has a place where it breaks. So four numbers are too many, and three numbers aren't enough. What now?

[split.2 | normal | -]
Think of a meeting with a friend. You send the address, with the street, and the house number. That's the big part. And then you write a small note. I'm standing ten metres to the left of the door. Nobody would write the ten metres into the address. And nobody would describe the way from the North Pole with, go to the left.

[split.3 | normal | M&C §6.1.3, p. 239, Eq. (6.11)]
And that's the trick of this filter. We cut the attitude into two parts. The big part is our estimate. It's a full quaternion, with four numbers and length one. It can describe every attitude, and it never breaks. That's the address.

[split.4 | normal | M&C §6.1.3, p. 239, Eq. (6.11)]
And the small part is the error. It's the small turn that's still missing between our estimate and the truth. That's the note. And because it's small, it's far away from all the places where three numbers break.

[split.5 | normal | M&C §6.1.3, p. 239, Eq. (6.11)]
How do we put the two parts together? Not with a plus. We turn. First the estimate, and then the small turn. In quaternions, that's a product. The true q is delta q, times q hat. And that's why the filter is called multiplicative. It multiplies, where the other one adds.

[split.6 | normal | M&C §6.2.1.1, p. 241, Eq. (6.16)]
And how do we write the small turn with three numbers? As three small angles. One around each axis of the body. We call them delta theta. For small angles, the first three numbers of delta q are just half of these angles, and the last number is one. You know this from module one.

[split.7 | normal | M&C §6.1.3, p. 239]
And notice the side. The small turn stands on the left of the estimate. So these are angles around the axes of the body. That's nice, because you can picture them. A little bit of roll, a little bit of pitch, a little bit of yaw.

[split.8 | normal | M&C §6.1.3, p. 239, Eq. (6.12); M&C §6.2.4, p. 257]
So what does our Kalman filter estimate? Not the attitude. It estimates the note. Three small angles, and three small errors of the bias. Six numbers. And its covariance has six rows and six columns. There's no pancake, because all six directions are free.

[split.9 | normal | M&C §6.1.3, p. 240]
And there's a gift on top. The numbers in this covariance mean something. The root of the first one is your uncertainty in roll, as an angle. You can print it, and you can show it to your boss.

[split.10 | plain | -]
Let me say it once more, because this is the heart of the lecture. The quaternion remembers where we are. The filter only thinks about how wrong we could be. And how wrong we could be is always something small.

[split.11 | key | M&C §6.1.3, p. 239, Eq. (6.11)]
The estimate is a full quaternion. The error is a small turn with three angles. We put them together with a product, not with a sum.

## carry | The gyro carries

[carry.1 | normal | M&C §6.2.1, p. 240]
The filter lives in a circle of three steps. Carry, correct, and clean up. In the book, they're called propagation, update, and reset. The first step is carry. Our eyes are closed, and we only have the gyro.

[carry.2 | normal | M&C §6.2.4, p. 257, Table 6.3]
The gyro says, you're turning with two point three degrees per second. But we don't believe it blindly. We think that it has a bias of zero point three. So we subtract it, and we get two point zero. That's our best guess of the true rate. In symbols, omega hat is omega measured, minus beta hat.

[carry.3 | normal | M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61)]
With this rate, we turn our quaternion forward, for one short step. You've written this function yourself, in module one. The exact step for a constant rate. And here it is again. The bias estimate stays as it is, because we have no reason to change it.

[carry.4 | question | -]
And the note? The three small angles, and the three small errors of the bias. How do they change, while our eyes are closed?

[carry.5 | normal | M&C §6.2.1.3, p. 245, Eq. (6.36)]
The estimate of the note stays zero. That sounds strange, but think about it. If we knew that we're wrong by two degrees, we'd have corrected it already. So our best guess of our own error is always zero. What grows is only how unsure we are.

[carry.6 | normal | M&C §6.2.1.3, p. 245, Eq. (6.35); M&C §6.2.4, p. 258, Eq. (6.82)]
And for this, we need to know how a real error would move. There are three effects. The first one is harmless. The body turns, and the axes turn with it. So an error that was in roll is now partly in pitch. It only wanders from one axis to the other.

[carry.7 | normal | M&C §6.2.1.3, p. 245, Eq. (6.35); M&C §6.2.4, p. 258, Eq. (6.82)]
The second effect is the important one. If our bias is wrong, the attitude runs away. Let's say, the true bias is zero point one degrees per second larger than we think. Then we subtract too little, and we turn our estimate too fast. After ten seconds, it's one whole degree ahead of the truth. So the error is minus one degree.

[carry.8 | normal | M&C §6.2.4, p. 258, Eq. (6.82)]
And the third effect is the noise of the gyro. It shakes the attitude a bit more with every step. And the bias itself wanders slowly. You know both of them from the lecture about sensors. Sigma v and sigma u.

[carry.9 | normal | M&C §6.2.1.3, p. 245, Eq. (6.35); M&C §6.2.4, p. 258, Eq. (6.82)]
In symbols, it's one short line. The change of delta theta is minus omega cross delta theta, minus the error of the bias, minus the noise. Three terms, and you know what each of them does.

[carry.10 | normal | M&C §12.3.7.1, p. 466, Eq. (12.131)]
And the covariance follows the recipe that you know. Phi, P, Phi transposed, plus Q. You find Phi from this short line. And for Q, you do the same trick as in module five, with the integral. For one axis, that's one of your derivations.

[carry.11 | key | M&C §6.2.4, p. 257, Table 6.3; M&C §6.2.1.3, p. 245, Eq. (6.36)]
The gyro minus the bias carries the quaternion. The note stays zero, but its covariance grows. And an error of the bias slowly becomes an error of the attitude.

## secret | The secret of the bias

[secret.1 | question | -]
Now I want to show you the most beautiful thing in this filter. We never measure the bias. There's no sensor for it. So how can the filter find it?

[secret.2 | normal | -]
Let's draw a map with two directions. To the right, the error of the attitude. Upwards, the error of the bias. At the beginning, we know nothing. So we draw a round cloud of points. Each point is a satellite that could be ours.

[secret.3 | normal | M&C §6.2.4, p. 258, Eqs. (6.82) and (6.83)]
Now we close our eyes and wait. What happens to the points? The ones on the top have a bias that's larger than we think. So their attitude error runs to the left, to the negative side. The ones at the bottom run to the right. And the round cloud becomes long, and it leans.

[secret.4 | normal | -]
Look at this leaning cloud. The two errors belong together now. If a satellite has a negative attitude error, then it's probably one of those with a large bias. The waiting has tied them together.

[secret.5 | normal | -]
And now we open our eyes. An arrow says, your attitude error is negative. It doesn't say a word about the bias. But in our cloud, all the points on the right side are out. And the points that stay are mostly on the top. So the bias must be larger than we thought.

[secret.6 | normal | -]
That's exactly what you did in the room. Nobody told you about your pull to the left. You only saw, again and again, that you ended up on the left side. And you knew that you had walked with closed eyes. So you drew the conclusion.

[secret.7 | normal | -]
In the matrix, this lean is one block. The covariance between the attitude and the bias. If you wait, it becomes negative. And the gain uses it. That's all. There's no special code for the bias. It comes for free, out of an honest covariance.

[secret.8 | normal | -]
And here's a good test for your own code. Start with a covariance that has only zeros in this block. Make one step with the gyro. If the block isn't negative now, you have a wrong sign somewhere.

[secret.9 | key | M&C §6.2.4, p. 258, Eqs. (6.82) and (6.83)]
While we wait, an error of the bias turns into an error of the attitude. So the two errors get tied together. And when we see one of them, we learn about the other one.

## look | An arrow corrects

[look.1 | normal | M&C §6.2.2, p. 249, Eq. (6.51)]
Now the second step. We open our eyes. The sun sensor gives us an arrow b. And before we look at it, we ask our own estimate. Where should the sun be? We take the arrow of the map, and we turn it with our estimated attitude. We call that b hat.

[look.2 | normal | -]
The two arrows are almost the same, but not quite. In our example, there's one degree between them. And this small gap is the surprise. Everything that we can learn from this look is in this gap.

[look.3 | normal | M&C §6.2.1.1, p. 241, Eq. (6.15); M&C §6.2.4, p. 257, Table 6.3]
But the gap is a small arrow, and we want three angles. So we need the slopes. If I turn the satellite a little bit around its first axis, how does the arrow move? And around the second one, and around the third one? So we get our matrix H, just like in the first lecture of this module.

[look.4 | normal | -]
For the bias, the slope is zero. If you change the bias, the sun doesn't move in this moment. So half of H is empty. And the other half is surprisingly simple. You'll find it yourself, in a derivation, with paper and pencil.

[look.5 | normal | M&C §6.2.1.2, p. 243, Eq. (6.24)]
And then it's the Kalman filter that you know. The gain times the gap. Out come six numbers. Three small angles, and three small corrections of the bias. And the old note was zero, so these six numbers are the whole new note.

[look.6 | question | -]
Now a small riddle. An arrow has three numbers, and each one has some noise. But the length of the arrow is always one. So how many things does it really tell us?

[look.7 | normal | M&C §6.2.2, p. 249; M&C §6.2.3, p. 254]
Two. You know this from the last lecture. An arrow can only be wrong sideways, not in its own direction. So if we're strict, the noise matrix R has a zero in one direction. And then we have to invert a matrix that can't be inverted. The filter crashes, because we're too correct.

[look.8 | normal | M&C §6.2.3, pp. 254–256, Eq. (6.81)]
Malcolm Shuster found a lovely way out. He showed that you can simply pretend. Say that the noise is the same in all three directions. It isn't true. But the filter that comes out is the same one as if you'd used only the two honest directions. So you may use the simple R, with a good conscience.

[look.9 | key | M&C §6.2.2, p. 249, Eq. (6.51); M&C §6.2.1.2, p. 243, Eq. (6.24)]
Predict where the arrow should be. Compare it with the real one. The gain turns the gap into three small angles, and three corrections of the bias.

## reset | Clean up the note

[reset.1 | normal | -]
Now we have something on our note. For example, half a degree in roll, and a bit in pitch. And the address is still the old one. We could leave it like that. But then the note gets longer and longer. And a note that says, walk three hundred kilometres to the left, isn't a note anymore.

[reset.2 | normal | M&C §6.2.1, p. 240; M&C §6.2.1.2, p. 242, Eq. (6.23)]
So we clean up. We put the note into the address, and we start with an empty note. That's called the reset. The new estimate is the small turn, times the old estimate. The new bias is the old bias, plus its correction. And then all six numbers of the note go back to zero.

[reset.3 | normal | M&C §6.2.1.2, p. 243, Eqs. (6.27)–(6.28)]
In the program, that's three lines. Take the three angles and divide them by two. Put a one behind them, and there's your small quaternion. Multiply it with the old one, and divide the result by its length. Here, dividing by the length is allowed, because it only cleans up a tiny rest.

[reset.4 | normal | M&C §6.2.1.2, p. 242, Eq. (6.23)]
And have you noticed? The reset doesn't add any new information. It only moves it, from one pocket to the other. The attitude before the reset, and the attitude after it, are the same.

[reset.5 | normal | M&C §6.1.3, p. 239]
But please watch the side. We said that the small turn stands on the left, because it lives in the axes of the body. So in the reset, it must also stand on the left. On the other side, it would be a turn around the axes of the sky. That's a different turn. This is the most popular mistake in this filter.

[reset.6 | question | -]
And what about the covariance? We changed the attitude. Do we have to change P too?

[reset.7 | normal | M&C §6.2.1.2, p. 243 and footnote 4]
In our course, no. The book argues like this. The correction is sometimes to the left, and sometimes to the right. On average, it's zero. So on average, nothing turns. But there's an honest footnote. Not everyone agrees. I like that. Even after fifty years, there are still open discussions.

[reset.8 | normal | M&C §6.2.1.2, p. 243, Eq. (6.24)]
And if you have two arrows at the same time? Then you take them one after the other. First the sun, with a reset. Then the magnetic field, with a reset. That's how we do it in the lesson. It's allowed, because their errors have nothing to do with each other.

[reset.9 | key | M&C §6.2.1.2, pp. 242–243, Eq. (6.23)]
The reset puts the note into the address, and then it empties the note. The small turn stands on the same side as in the definition.

## trial | Let it run

[trial.1 | normal | -]
So let's switch it on. It's a simulation, so we know the truth. A satellite is turning slowly. The gyro has a bias of about zero point four degrees per second, and the filter knows nothing about it. It starts with a bias of zero. And its attitude is wrong by seven degrees.

[trial.2 | normal | -]
Ten times per second, the gyro carries the estimate. And once per second, two arrows correct it. Look at the attitude error. After the first look, most of the seven degrees are gone. That's no surprise, because two arrows are enough for that.

[trial.3 | normal | -]
But now watch the bias. This is the part I love. Nobody measures it. And still, the three lines start to move, and they find their places. After sixteen seconds, all three are right, to a twentieth of a degree per second.

[trial.4 | normal | -]
And the longer it runs, the better it gets. After two hundred seconds, the bias is right to less than a hundredth of a degree per second. That's forty times better than the gyro was at the beginning. We've repaired a cheap gyro, with mathematics.

[trial.5 | normal | -]
But a pretty picture isn't a proof. You know this from module five. The filter also says how sure it is. So we draw its three sigma lines around the error. And the error stays inside, all the time. That's a good sign.

[trial.6 | normal | Chen et al. 2023, §III.A, pp. 6–7, Eqs. (7) and (11)]
And now the real test, the one from the end of module five. We compare the error with the covariance, all six numbers at once. If the filter is honest, the average is six, because we have six states.

[trial.7 | normal | Chen et al. 2023, §III.B, p. 7, Eqs. (12) and (14)]
One run isn't enough, so we take fifteen. Every time with new noise, and a new start. The average should stay between four point four and seven point nine, for ninety five percent of the time. And that's what we see, for almost the whole flight. Once it falls out at the bottom, and near the end, it leaves the band at the top, for ten seconds. Is something broken? I flew a hundred and fifty satellites, and the average was five point nine six. So no, that was just bad luck. This filter knows how good it is.

[trial.8 | normal | -]
And how much can it take? In the lesson, the start is much harder. Thirty degrees of error, in each axis. I tried forty of those starts, and the worst one was wrong by more than eighty degrees. After one minute, all forty were down to about one degree.

[trial.9 | normal | M&C §12.3.7.2, p. 467]
That's not guaranteed. We still have an extended Kalman filter, with a tangent, and with first order formulas. And eighty degrees isn't a small angle. So don't rely on it. You have a much better start, from the last lecture. Take two arrows, solve Wahba's problem, and give the result to the filter. With its covariance.

[trial.10 | key | Chen et al. 2023, §III.A, pp. 6–7, Eq. (11)]
Look at the error and its three sigma lines. Then do the real test, with many runs. The average N E E S must be close to six. And give the filter a good start.

## drone | From the satellite to your drone

[drone.1 | normal | lesson]
All of this works on your drone too. The gyro is the same. And the arrows? The first one comes from the accelerometer. You know from the lecture about sensors that it feels the floor, and points up. So we take the minus of it, and we get an arrow that points down. And on the map, down is easy. Zero, zero, one.

[drone.2 | normal | lesson]
The second arrow comes from the magnetometer. On the map, it's the direction of the magnetic field at your place. And you divide both arrows by their length, because we only want directions.

[drone.3 | question | -]
But when does the accelerometer lie to you?

[drone.4 | normal | lesson]
When the drone speeds up, or brakes, or flies a turn. Then the arrow isn't straight down anymore. And the filter would believe it, and tilt your horizon. So we use the small check from the sensor lecture. If the length of the measurement isn't nine point eight one, something else is pushing. Then we make sigma larger, or we skip this look.

[drone.5 | normal | lesson]
And the magnetometer gets the same check. If the field is much stronger, or much weaker than it should be, then there's probably a motor, or a car, or a steel beam. So skip it. The gyro can carry us through a few seconds. That's what it's good at.

[drone.6 | normal | -]
And that's the nice thing about this structure. You can add an arrow, or leave one out, at any time. The filter doesn't care. It just gets a bit more unsure, until the next good look.

[drone.7 | key | lesson]
On the drone, down comes from the accelerometer, and north comes from the magnetometer. Before you believe an arrow, check its length.

## recap | What stays

[recap.1 | normal | M&C §6.1.3, p. 239, Eqs. (6.11) and (6.12)]
Let's go back to the long room. You carry the address, a full quaternion. And you carry a small note, with three angles and three errors of the bias. The Kalman filter only works on the note.

[recap.2 | normal | M&C §6.2.1, p. 240]
Eyes closed, the gyro carries you, and you get a little less sure. Eyes open, an arrow corrects you. Then you put the note into the address, and you start with an empty note. Carry, correct, clean up.

[recap.3 | normal | M&C §6.2.4, p. 258, Eq. (6.82)]
And while you walk with closed eyes, your pull to the left becomes a drift to the left. So every look tells you something about the pull. That's how the filter finds the bias, without a sensor for it.

[recap.4 | normal | -]
In the lesson, you write three functions. The slopes, the carry step, and the correction. And then you let it run, on fifteen satellites, with a bad gyro. When the bias lines find their places for the first time, that's a very good moment. Enjoy it.

[recap.5 | question | -]
But one thing still bothers me. For all of this, we used slopes. We replaced every curve by a tangent. And you remember the banana. What if the curve is too strong for a tangent?

[recap.6 | normal | -]
There's a completely different way. No slopes, and no derivatives at all. You send a small team of scouts through the curve, and you look where they come out. It sounds too simple to be true. And that's the last lecture of this module.
