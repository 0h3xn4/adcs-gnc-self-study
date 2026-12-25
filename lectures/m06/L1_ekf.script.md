# m06.L1 Extended Kalman filter

## open | A ship in the fog

[open.1 | normal | -]
It's a foggy morning in a harbour. You can't see the water, and you can't see the ships. But on the pier, there's a radar. It turns, and it sends out short pulses. And when a pulse hits a ship, an echo comes back.

[open.2 | normal | -]
From this echo, the radar learns two things. How far away the ship is, from the time that the echo needs. And in which direction it is, from where the antenna was looking. A distance and an angle. That's all.

[open.3 | normal | -]
But that's not what you want on your map. On the map, you want to know, so many metres east, so many metres north, and how fast. So the radar speaks one language, and your map speaks another one.

[open.4 | normal | M&C §12.3.7, p. 463; M&C §12.3.7.2, pp. 466–467]
In module five, you built a filter that mixes a prediction with a measurement. It was a beautiful machine, but it had a condition. Every step had to be a matrix. F for the motion, H for the sensor. Straight lines only.

[open.5 | question | -]
Now try to write a distance as a matrix times the position. Can you do it?

[open.6 | normal | -]
You can't. A distance has squares in it, and a square root. An angle is even worse. And it's not only radar. Gravity gets weaker with the square of the distance. A turning satellite has a sine and a cosine in it. Almost nothing in navigation is straight.

[open.7 | normal | NFBP, Editor's Preface, p. v; M&C §12.3.7.2, p. 467]
The way out was found in the nineteen sixties, at the time of Apollo. It's called the extended Kalman filter, or E K F. It isn't perfect. But it navigated the Space Shuttle on more than one hundred flights, and it's still the workhorse today.

[open.8 | key | -]
So here's the plan. First, we see what goes wrong with curves. Then we learn the trick, and we build the filter for our ship. And then we look for its weak spots, because an E K F can fool you, and you should know how.

## bend | What a curve does to a bell

[bend.1 | normal | -]
Let's start with something from the driving school. There's a rule of thumb for how far a car rolls when you brake. Take your speed, divide it by ten, and multiply the result with itself. That's the braking distance in metres.

[bend.2 | normal | ADAC, Bremsweg berechnen]
With fifty kilometres per hour, that's five times five, so twenty five metres. With one hundred, it's ten times ten, so one hundred metres. Twice as fast, but four times as far. That's a curve, and not a line.

[bend.3 | normal | -]
Now suppose that your speedometer is a good one. It says fifty, and sigma is two. So your real speed is a small bell around fifty. How sure are you about the braking distance?

[bend.4 | normal | -]
Send ten thousand possible speeds through the rule, and look at what comes out. It's a bell again, around twenty five metres. In this small piece, the curve is almost straight. So nothing bad happens.

[bend.5 | normal | -]
Now take a very bad speedometer. It also says fifty, but sigma is fifteen. So maybe you drive thirty five, and maybe sixty five. Send them through the same rule.

[bend.6 | question | -]
What do you see? Is this still a bell?

[bend.7 | normal | M&C §12.3.7.2, p. 467]
No. It's lopsided. On the left, it's cut short, because the braking distance can't be negative. On the right, there's a long tail. The curve has squeezed one side, and stretched the other.

[bend.8 | normal | -]
And look at the average. It isn't twenty five metres any more. It's more than twenty seven. The fast cars push it up more than the slow cars pull it down. So the average of the curve isn't the curve of the average.

[bend.9 | normal | M&C §12.3.7.2, pp. 466–467]
That's the whole problem. A Kalman filter only stores a middle and a width. That's enough for a bell. If a bell goes through a straight line, it stays a bell, always. If it goes through a curve, it doesn't. And then a middle and a width don't tell the whole story.

[bend.10 | key | -]
But we've also seen the good news. If the bell is narrow, the curve doesn't matter much. Remember this, because the whole lecture hangs on it. What counts isn't how curved the world is. It's how curved it is inside your uncertainty.

## tangent | Pretend that it's straight

[tangent.1 | normal | -]
You already use this trick every day. The earth is a ball. But when you walk through your town with a flat map, nobody falls off. A small piece of a big ball is almost flat.

[tangent.2 | normal | -]
It's the same with a curve. Zoom in on our braking curve, at fifty kilometres per hour. Closer. And closer. The curve gets straighter and straighter. And in the end, it looks like a line.

[tangent.3 | normal | -]
This line has a name. It's the tangent. It touches the curve in one point, and it has the same steepness there. And at fifty, the steepness is exactly one. One kilometre per hour more costs you one metre more.

[tangent.4 | question | -]
So here's a small test. You drive fifty two. What does the line say, and what does the curve say?

[tangent.5 | normal | -]
The line says twenty five plus two, so twenty seven metres. The curve says twenty seven point zero four. That's a difference of four centimetres. For a car, that's nothing.

[tangent.6 | normal | -]
Now drive eighty. The line says twenty five plus thirty, so fifty five metres. But the curve says sixty four. Now we're wrong by nine metres. That's two cars. The line is a good friend nearby, and a bad friend far away.

[tangent.7 | normal | M&C §12.3.7.2, p. 467]
And this is the extended Kalman filter, in one picture. Stand on the curve, at the place of your best guess. Put a straight line there. And do your statistics with this line, as if the world was straight.

[tangent.8 | normal | M&C §12.3.7.2, p. 467]
There's an assumption in it, and we should say it out loud. The truth has to be close to your guess. Close enough that you can't see the curve between them. The filter believes this in every single step. It never checks it.

[tangent.9 | normal | M&C §12.3.7.2, p. 467]
And there's one more detail. When the guess moves, the line moves too. In every step, you put a new line at the newest guess. That's why the filter has to calculate its slopes while it flies. You can't do it at home, the day before.

[tangent.10 | key | M&C §12.3.7.2, p. 467]
So, the world is curved, but near your best guess you treat it as straight. And as soon as you have a better guess, you do it again.

## roads | Two roads through the filter

[roads.1 | normal | -]
Let's give the things names. The motion is a function, and we call it f. You put in where the ship is now, and you get out where it is a moment later. The sensor is a function too, and we call it h. You put in where the ship is, and you get out what the radar should show.

[roads.2 | normal | M&C §12.3.7.2, p. 467, Table 12.3]
And each of them has a slope. The slope of f is called capital F. The slope of h is called capital H. In module five, F and H were the world itself. Now they're only the straight lines that touch it.

[roads.3 | question | -]
So we have the curve and the line, for both. Now comes the most important question of this lecture. When do you use the curve, and when do you use the line?

[roads.4 | normal | -]
Think of it like this. You have a number, your best guess. You can send one number through any curve you like. That's easy, and it's exact. So why should you use the line for that?

[roads.5 | normal | -]
But you also have a width, your uncertainty. And a width doesn't fit through a curve. We've seen that with the cars. So the width has to take the line.

[roads.6 | normal | M&C §12.3.7.2, p. 467, Table 12.3]
So there are two roads through the filter. The guess takes the curve. The uncertainty takes the line. If you keep these two roads apart, you can write down the whole filter yourself.

[roads.7 | normal | M&C §12.3.7.2, p. 467, Table 12.3; M&C §12.3.7.1, p. 466, Eq. (12.131)]
Let's do it. First, the prediction. The new guess is f of the old guess. That's the curve. The new P is F times P times F transpose, plus Q. That's the line. And you know this second one, it's the same as in module five.

[roads.8 | normal | M&C §12.3.7.2, p. 467, Table 12.3]
Then comes the radar. What did we expect? h of our guess. That's the curve again. The measurement minus this expectation is the surprise, the innovation, and we call it nu.

[roads.9 | normal | M&C §12.3.7.1, p. 464, Eq. (12.126); M&C §12.3.7.2, p. 467, Table 12.3]
And the rest is old. S is H times P times H transpose, plus R. The gain is P times H transpose, times S inverse. And the new guess is the old guess, plus the gain times the surprise. Only here, H is a slope.

[roads.10 | question | M&C §12.3.7.2, p. 467]
Now a question to test it. What happens if f and h are straight lines from the start?

[roads.11 | normal | M&C §12.3.7.1, p. 465, Table 12.1; M&C §12.3.7.2, p. 467]
Then the tangent of a straight line is the line itself. The curve and the slope say the same thing. And you get back the filter of module five, down to the last digit. So it's not a new filter. It's the old one, on a tangent.

[roads.12 | key | M&C §12.3.7.2, p. 467, Table 12.3]
One sentence to take home. The guess rides on the curve, and the uncertainty rides on the tangent.

## radar | Our ship, in numbers

[radar.1 | normal | -]
Now back to the harbour. What do we want to know about the ship? Four numbers. How far east, how far north, the speed to the east, and the speed to the north. That's our state, and we call it x.

[radar.2 | normal | -]
At the start, the ship is six hundred metres to the west of the radar, and three hundred metres to the north. It sails to the east with ten metres per second, and slowly drifts to the south, with two.

[radar.3 | normal | -]
What does the radar see? For the distance, there's a right triangle. Six hundred on one side, three hundred on the other. Pythagoras gives you the long side. Six hundred and seventy metres, and a bit.

[radar.4 | normal | -]
For the direction, we need a starting line. We take the one to the east, and we count against the clock. So north is ninety degrees, and west is one hundred and eighty. Our ship is at one hundred and fifty three degrees.

[radar.5 | normal | NumPy arctan2]
In your code, there's a function for that, the arc tangent with two inputs. You give it both sides of the triangle, and not only their ratio. The ratio alone can't tell the north west from the south east. With both signs, the function knows the right corner.

[radar.6 | normal | -]
So this is our function h. Four numbers go in, and two numbers come out. Distance and bearing. Bearing is just the sailor's word for direction.

[radar.7 | normal | -]
Of course, the radar isn't perfect. Let's say sigma is five metres for the distance, and half a degree for the bearing. At a distance of about seven hundred metres, half a degree is six metres to the side. So both are similar here. And far away, the bearing gets worse and worse.

[radar.8 | normal | -]
And the motion? A ship mostly goes straight ahead, with constant speed. So the next position is the old one, plus the speed times the time step. That's a straight line already. So for our ship, f isn't curved at all, and F is exact.

[radar.9 | normal | M&C §6.2.4, p. 258, Eq. (6.84)]
But a real ship isn't on rails. The wind pushes, and the captain turns the wheel a little. You know this from module five. It's the wind that shakes the speed, and the shaken speed shakes the position. So Q has something to say about both. You'll work out this Q yourself.

[radar.10 | key | -]
So in our example, the motion is straight and the sensor is curved. For a satellite, it's often the motion that's curved. The recipe doesn't care. You write down f and h, and then you need their slopes.

## slopes | The matrix of slopes

[slopes.1 | normal | -]
With the car, there was one number in and one number out. So there was one slope. Now we have four numbers in and two numbers out. How many slopes is that?

[slopes.2 | normal | M&C §12.3.7.2, p. 467, Table 12.3]
Each output has a slope for each input. Two times four makes eight. We write them into a table, with one row for each measurement, and one column for each number of the state. This table is H. Mathematicians call it a Jacobian.

[slopes.3 | normal | -]
Every place in the table answers one small question. If I push this input a little bit, and I hold all the others, how much does that output move? For example, if the ship goes one metre to the east, how many metres does the distance change?

[slopes.4 | normal | -]
And you can almost see the answers without any formula. Look at the ship from the radar. If you push it straight away from you, the distance grows, and the direction stays. If you push it to the side, the direction changes, and the distance stays, at least at first.

[slopes.5 | normal | -]
So the two rows of H are two arrows on the map. One points along the line of sight, and the other one across it. Which one is which, and how long they are, that's your first derivation in the lesson.

[slopes.6 | question | -]
And when you've derived it, how do you know that it's right?

[slopes.7 | normal | -]
A wrong sign in a Jacobian is one of the most common mistakes in this whole business. And it's a nasty one. The program doesn't crash. The filter still runs. It just gets a bit worse, or it slowly drifts away. And you'd look for the problem everywhere else.

[slopes.8 | normal | Vallado §10.4.1, pp. 763–764, Eq. (10-17)]
So let the computer check you. Push the input a little bit up, and write down the output. Push it a little bit down, and write it down again. Take the difference, and divide it by the whole step. That's a slope, and you didn't need any calculus for it. It's called a central difference.

[slopes.9 | normal | Vallado §10.4.1, p. 764, Eq. (10-17)]
Why up and down, and not only up? Because the curve bends. If you only go up, the bend spoils your slope. If you go both ways, the two errors cancel almost completely. It costs you twice the work, but it's much more accurate.

[slopes.10 | normal | -]
And how big should the step be? Let's try it for our ship. With a step of one hundred metres, the slope is wrong in the third digit. That's the curve. With one metre, it's right to six digits. With one centimetre, it's right to ten.

[slopes.11 | question | -]
So let's make the step tiny. Smaller must be better, or not?

[slopes.12 | normal | -]
No. After about a millimetre, it gets worse again. The two outputs are now almost the same number, and the computer only stores about sixteen digits. You subtract them, and only the rounding dust is left. So there's a sweet spot in the middle.

[slopes.13 | key | Vallado §10.4.1, p. 764, Eq. (10-17)]
So make it a habit. Derive every Jacobian by hand, and then test it with central differences, with several step sizes. If they agree, you can trust it. If they don't, you've just saved yourself a week.

## clock | Two minutes to midnight

[clock.1 | normal | -]
Now comes a trap that has caught almost everyone who works with angles. Let me ask you something simple first. It's two minutes to midnight, and your friend comes one minute after midnight. How late is your friend?

[clock.2 | normal | -]
Three minutes, of course. You don't even think about it. But now ask a stupid computer. It takes zero hours and one minute, and subtracts twenty three hours and fifty eight. And it tells you that your friend came almost one day too early.

[clock.3 | normal | NumPy arctan2]
The bearing has a midnight too. Our function gives angles from minus one hundred and eighty to plus one hundred and eighty degrees. And the jump is behind the radar, in the west.

[clock.4 | normal | -]
So let's take a second ship. It's six hundred metres to the west, and it sails to the south. Just before it crosses the line, the bearing is almost plus one hundred and eighty. A second later, it's almost minus one hundred and eighty. The ship moved five metres. The number jumped a full circle.

[clock.5 | normal | -]
And now think about what the filter does. It predicted one side of the jump. And with a little bad luck, the radar reports the other side. So the surprise is almost a full turn. And the filter believes it. It takes the gain, and it multiplies.

[clock.6 | normal | -]
Look at the map. The error was three metres. In one single step, the estimate flies almost one kilometre away. And it doesn't stop there, because the speed got a kick too. A few seconds later, it's almost two kilometres off.

[clock.7 | question | -]
And the ship? What did it do in this time?

[clock.8 | normal | -]
Nothing special. It just sailed on. And the radar was right too. The only mistake was a subtraction.

[clock.9 | normal | -]
The cure is short. After you subtract two angles, ask if the result is more than half a turn. If it is, you went the long way around. So add or subtract a full turn, until it's the short way. That's called wrapping. It's what you did with the clock, without thinking.

[clock.10 | normal | -]
With this one line, the same filter follows the same ship, across the same border, and nothing happens. The error stays at a few metres.

[clock.11 | key | -]
So whenever your filter subtracts two angles, wrap the difference. And test it, many times, with a target that really crosses the border. In more than a third of our tries, it went well by pure luck. In real life, you don't want to depend on that.

## voyage | Let it run

[voyage.1 | normal | -]
Now we have all the parts. So let's run it. The first ship sails past the radar for two minutes, and the radar measures once per second.

[voyage.2 | normal | -]
We start with a rough guess. Sigma is fifty metres for the position, in each direction, and five metres per second for the speed. That's a big circle on the map.

[voyage.3 | normal | -]
Then the first echo comes in, and the circle shrinks to a small ellipse. After ten seconds, sigma is about three metres. That's better than the radar itself, because the filter collects many echoes, and it knows that ships don't jump.

[voyage.4 | normal | -]
And the radar never measured a speed. But the filter finds it anyway, from the way the positions change. After ten seconds, it knows the speed to about sixty centimetres per second.

[voyage.5 | question | -]
It looks good. But looking good isn't a proof. How do we test if the filter is honest?

[voyage.6 | normal | Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (7)–(14)]
You know that from the last lecture. We fly the same mission one hundred times, with new noise each time. In every second, we measure the error with the ruler of the filter itself, and we take the average. That's the NEES. We have four states now, so an honest filter should come out at four.

[voyage.7 | normal | Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (11)–(14)]
And here's the result. The average over the whole voyage is four point zero. Most of the time, the curve stays inside the band. So even with a curved sensor, this filter keeps its promise.

[voyage.8 | normal | -]
But don't stop at the average. Look at the very left. In the first three seconds, the curve is above the band. At the first echo, it's five point six, and not four. That's no accident. Right at the start, our filter is too sure of itself.

[voyage.9 | normal | -]
In the notebook, you'll make this plot with your own filter, with the errors, and the bounds around them. The bounds change their shape on the way. Look at that carefully, and think about why. I won't tell you.

[voyage.10 | key | M&C §12.3.7.2, p. 467]
So the E K F works, and it works well, as long as the guess is good. The trouble was at the start, when the guess was poor. Let's go there, and look closer.

## banana | The banana

[banana.1 | normal | -]
Let's forget the motion for a moment. There's only one echo. The ship is one thousand metres away, straight to the east. The distance is good to ten metres. And the bearing has a sigma of one degree.

[banana.2 | normal | -]
Where could the ship be? Let's draw three hundred ships that all fit to this echo. Some a bit to the left, some a bit to the right. It's a thin cloud, across the line of sight.

[banana.3 | normal | -]
And what does the filter store? A straight ellipse. It lies on the cloud, and it fits. If we measure the cloud with the ruler of the ellipse, we get two point zero. And for two numbers, two is exactly right.

[banana.4 | question | -]
Now we make the bearing worse. Fifteen degrees, and not one. That's a cheap antenna. What will the cloud look like?

[banana.5 | normal | -]
It bends. All these ships are still about one thousand metres away from the radar. So they have to lie on a circle around it. The cloud looks like a banana.

[banana.6 | normal | -]
And the ellipse of the filter? It's still straight. A bell on a tangent can't bend. So it sticks out on both sides, into places where there's no ship at all. And at the ends of the banana, there are ships far outside of it.

[banana.7 | normal | Wang & Bao 2020, §III.A, p. 2, Eqs. (7)–(8)]
There are two things wrong here. First, the middle. The ends of the banana bend back towards the radar. So the average ship is closer to you than the filter thinks. This is called a bias, and it's always in the same direction. More echoes of this kind don't take it away.

[banana.8 | normal | Chen et al. 2023, §III.B, p. 7]
Second, the width. Along the line of sight, the filter says ten metres. But the banana reaches much deeper than that. So the filter is much too sure in this direction. The ruler doesn't say two any more. It says more than thirty.

[banana.9 | normal | -]
And notice that nobody made a mistake. The sensor is fine. The Jacobian is right. The code is right. The straight line itself is the problem. The bell was too wide for it, like our bad speedometer.

[banana.10 | key | M&C §12.3.7.4, p. 469]
So before you trust an E K F, ask how curved the world is inside your uncertainty. If the ellipse fits the cloud, go ahead. If you see a banana, you need another idea. We'll build one in lecture five.

## sure | A good sensor makes it worse

[sure.1 | normal | -]
Now you might think, fine, then I'll buy a better radar. Let's try that. We take a really good one. The distance is now good to one metre.

[sure.2 | normal | -]
The ship is one thousand metres away. And our first guess is poor. Sigma is one hundred metres in each direction. Then the first echo arrives.

[sure.3 | normal | -]
The filter takes the echo, and it's delighted. Along the line of sight, it now claims a sigma of one point three metres. But we do this four thousand times, and we look at the real error. It's more than eight metres.

[sure.4 | question | -]
How can that be? The measurement was good to one metre. Where do eight metres come from?

[sure.5 | normal | -]
Look at the map. A distance of one thousand metres is a circle around the radar. But the filter draws a straight line, and it draws it at its poor guess. If the guess is one hundred metres off to the side, the circle and the line are five metres apart. And the filter doesn't know about these five metres.

[sure.6 | normal | NFBP §4.1, pp. 33–34]
With the old radar, this error was hidden in the noise. With the good radar, it's bigger than the noise. The people who prepared the Space Shuttle found the same thing in the early seventies. A large uncertainty, and a very precise sensor, and the filter becomes too sure. Then it starts to ignore new measurements, even when they shout at it.

[sure.7 | normal | NFBP §4.3.3, p. 39, Eq. (4.36)]
Their answer was wonderfully simple. Don't trust the echo so much, as long as your guess is poor. When sigma was above one thousand metres, they added twenty percent of the prediction part to S. A larger S means a smaller gain. This is called underweighting.

[sure.8 | normal | -]
Let's do the same with our ship. Now the filter claims seventeen metres after the first echo, and the real error is eighteen. That's a worse number than before. But it's a true one. And with the next echoes, it gets better quickly, and it stays honest.

[sure.9 | normal | M&C §12.3.7.1, pp. 464–465, Eqs. (12.124) and (12.127); M&C §12.3.7.4, p. 468]
A good sensor can also hurt you in a second way, and this one is about digits. The short formula for the new P subtracts two numbers that are almost the same. With rounding errors, a variance can come out negative. So we write it in a longer way, called the Joseph form. It only adds things that can't be negative.

[sure.10 | normal | M&C Ch. 1, p. 2]
And there's one last thing that you should know. The linear filter comes with a guarantee. If the model is right, it will converge. The extended filter has no such guarantee. That's why the people who control the attitude of satellites didn't want to use it at first. They were afraid that it would run away.

[sure.11 | normal | NFBP, Editor's Preface, p. v]
And still, it flew. In Gemini and Apollo, on the Shuttle, on many robotic missions. And N A S A writes that no failure was ever traced back to an E K F. Not because the filter can't fail, but because people knew where it's weak, and they tested exactly that.

[sure.12 | key | -]
So a poor guess and a sharp sensor are a dangerous pair. Start with a decent guess, be careful in the first steps, and test your filter one hundred times before you believe it once.

## recap | What stays

[recap.1 | normal | M&C §12.3.7.2, p. 467]
Let's collect what we have. The world is curved, and a bell doesn't survive a curve. But a small bell hardly notices it. So near the best guess, we pretend that the world is straight.

[recap.2 | normal | M&C §12.3.7.2, p. 467, Table 12.3]
The guess takes the curve, with f and h. The uncertainty takes the tangent, with F and H. And the rest is the filter that you already know.

[recap.3 | normal | Vallado §10.4.1, p. 764, Eq. (10-17)]
The slopes live in the Jacobian. You derive it by hand, and you test it with small steps, up and down. And whenever you subtract two angles, you wrap the result.

[recap.4 | normal | M&C §12.3.7.4, p. 469]
And you know the weak spot. When the uncertainty is wide, the cloud becomes a banana, and the filter gets too sure. When the sensor is very sharp, it gets even worse. So you count, over many runs, and you see if the promise is true.

[recap.5 | normal | -]
In the lesson, you build this filter for the ship. The measurement, its Jacobian, the motion model, the prediction, and the update. It's not much code. And then you let your own ship sail past.

[recap.6 | question | -]
But one thing we took for granted. We just said that the radar has a sigma of five metres. Who tells you that? And what does a real sensor do, when it gets warm, or old, or when it slowly drifts?

[recap.7 | normal | -]
A gyro in a satellite does all of this. And if you don't model it, the best filter in the world won't help you. So in the next lecture, we look inside the sensors, and we learn to read their datasheets. See you there.
