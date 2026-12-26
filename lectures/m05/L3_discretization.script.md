# m05.L3 From continuous to discrete models

## open | Three times worse, and nobody touched the wind

[open.1 | normal | -]
You've written a filter for your boat, and it works. In your tests, it runs once per second. Now it moves to the real computer, and there it runs ten times per second. Same boat, same river, same wind. You change one number in the program, the time step.

[open.2 | normal | -]
Then you let both versions run for ten seconds, with their eyes closed. No measurement, only prediction. The first one says, I know where the boat is, to about nine metres. The second one says, to about twenty nine metres.

[open.3 | question | -]
That's more than three times worse. But the boat has done exactly the same thing. So which of the two is right? And tell me, who told the second one that there's so much wind?

[open.4 | normal | NFBP §2.2.3, p. 17]
You did. In each step, you added the same Q. And now there are ten times as many steps. A report by N A S A warns about exactly this. If you choose Q without looking at the physics, then all your careful tuning is lost, as soon as somebody changes the time step.

[open.5 | normal | -]
The nasty thing is that nothing breaks. There's no error message. The filter runs, it gives you numbers, and they look good. It's only wrong about how good they are.

[open.6 | normal | -]
So today, we go back to where F and Q really come from. That's the physics. And physics doesn't know your time step.

[open.7 | key | -]
By the end of this lecture, you will be able to do three things. Turn a differential equation into a clean step of any length. Say what the strength of a white noise really means. And explain where Q comes from, so that it fits to every time step.

## film | 1 · The world and the film

[film.1 | normal | -]
Think of a film in the cinema. You see twenty four pictures per second. A man walks across the street, and it looks smooth. But between two pictures, there's nothing on the screen. The man was still walking, though. The street didn't stop.

[film.2 | normal | M&C §12.1.3, p. 434]
A computer sees the world like this film. It gets numbers at fixed moments, it calculates, and it sends numbers out. Between two moments, it sees nothing. The time from one picture to the next is the time step. We write it as delta t.

[film.3 | normal | -]
The world itself has no pictures. A satellite doesn't jump from one second to the next. At each moment, it only knows how it's changing right now. And that's what a differential equation says. Not where you will be, only how you change.

[film.4 | normal | -]
Let's take the simplest thing that moves, a cart on a rail. We describe it with a place, p, and a speed, v. How does the place change? With the speed. How does the speed change? If nobody pushes, not at all.

[film.5 | normal | NFBP §5.1.2, p. 42, Eqs. (5.4)–(5.5)]
We put p and v into one column, the state x. Then the rule fits into one matrix, and we call it A. The first row says, the change of p is v. The second row says, the change of v is zero. So x dot is A times x.

[film.6 | normal | M&C §12.1.3, p. 435, Eq. (12.44)]
Now somebody pushes. It could be a motor, or a thruster. This is the command that you know about, because you gave it. We call it u. And a matrix called B tells you where it goes in. For our cart, it changes the speed, and not the place.

[film.7 | normal | NFBP §5.2.2, p. 44, Eqs. (5.17)–(5.18)]
And then there's what you don't know. The wind. We call it w. And a matrix G says where the wind goes in. That's also the speed. A gust can't move the cart from here to there in no time. It can only push.

[film.8 | question | -]
So here's the whole story in one line. x dot is A x, plus B u, plus G w. But your filter from last time doesn't want this line. It wants to know, where's the cart one step later? So how do we get from here to there?

[film.9 | plain | -]
We need three things, one for each part. What the cart does by itself during one step. What your command does during one step. And what the wind does during one step. Let's take them one after the other.

## grow | 2 · One step, all by itself

[grow.1 | normal | -]
Forget the cart for a moment, and think about money. You put one euro into a very generous bank. It pays a hundred percent per year. So the rate is one per year. How much do you have after one year?

[grow.2 | normal | -]
The simple answer is two euros. One that you had, and one that you got. But this means that your money sat there for a whole year, and only then it noticed that it had grown.

[grow.3 | normal | -]
A better bank pays twice a year, half of it each time. After six months, you have one fifty. And now this one fifty grows by half. At the end of the year, that's two twenty five. The rate is the same. But the new money has started to work too.

[grow.4 | question | -]
So let's do it every month. Or every day, or every second. Will you get rich?

[grow.5 | normal | -]
Not really. With every month, it's two sixty one. With every day, two seventy one. And if you never stop, you end up at two point seven one eight. It gets closer and closer to this number, and it never gets past it. This number is called e.

[grow.6 | normal | -]
So that's all that an e function is. Something that changes at a rate that depends on how much is there. And you let it change all the time, not in steps. For any rate a, and any time, the money is multiplied by e to the a, times delta t.

[grow.7 | normal | M&C §12.1.3, p. 435, Eqs. (12.46), (12.47a)]
And now comes the beautiful part. Our cart says the same thing. The change of x is something times x. Only that this something is a matrix now, A. And the answer has the same form. The state after one step is e to the A delta t, times the state before.

[grow.8 | question | -]
Now you may ask, how do you take e to the power of a matrix? Two to the power of three, that's two times two times two. But to the power of a matrix?

[grow.9 | normal | M&C §12.1.3, p. 436, Eq. (12.50)]
You use the recipe with the small steps, and write it as a sum. The unit matrix. Plus A delta t. Plus one half of A delta t, squared. Plus one sixth, to the power of three. And so on. The terms get smaller and smaller, and at some point you can stop.

[grow.10 | normal | -]
Each term has a meaning. The first one says, you are where you are. The second one says, you move with the speed that you have now. The third one says, but this speed is changing too, while you're moving. And so it goes on.

[grow.11 | normal | NFBP §5.1.2, p. 42, Eq. (5.9)]
Let's do it with the cart. A times delta t puts one delta t into the upper right corner. And what's A times A? Zero. All zeros. So the sum is over after two terms, and this isn't an approximation. It's the exact answer.

[grow.12 | normal | -]
And look at it. One, delta t, zero, one. If delta t is one second, that's the F from last time. The new place is the old place, plus the speed times one second. So F didn't fall from the sky. It's e to the A delta t.

[grow.13 | key | M&C §12.1.3, p. 435, Eq. (12.47a)]
This matrix has a name, the state transition matrix. It's written with the Greek letter phi. It says what the system does by itself, in one step of any length. And in our filter, F is phi.

## spiral | 3 · The shortcut that leaves the orbit

[spiral.1 | normal | M&C §6.2.2, p. 251, Eq. (6.59a)]
For the cart, the sum stopped after two terms. So many people think, two terms are always enough. The unit matrix, plus A delta t. It's short, you can write it in one line, and in many cases it's good enough. But let me show you where it goes wrong.

[spiral.2 | normal | -]
Take a mass on a spring. It swings back and forth, forever. If you draw the place to the right, and the speed upwards, you get a circle. Round and round, and always the same size. No energy comes in, and none goes out.

[spiral.3 | normal | -]
Now we go around in twenty one steps, and we use the short formula. What does it do? It looks at the speed right now, and goes straight on in this direction for the whole step.

[spiral.4 | question | -]
You're standing on a circle, and you go straight on. Where do you end up?

[spiral.5 | normal | -]
Outside. Only a little, about four percent. But from there, you go straight on again. And again, you're a bit further out. After one turn, you should be back where you started. And you're almost two and a half times too far away.

[spiral.6 | normal | -]
So the spring got more and more energy, and it came from nowhere. It came from your formula. With the exact matrix, all twenty one points sit on the circle. Same step, same computer. Only a better phi.

[spiral.7 | normal | NFBP §2.2.2, p. 16, Table 1]
And this isn't a toy problem. An engineer called Lear tried it for a satellite around the Earth. He sent a covariance around once, and he allowed an error of one percent. With two terms, the step can't be longer than an eighth of a second.

[spiral.8 | normal | NFBP §2.2.2, p. 16, Table 1]
With one more term, a step of one second is fine. And if you also use what happens to A on the way, you can go up to sixteen seconds. That's more than a hundred times longer. And it costs just a few more multiplications.

[spiral.9 | plain | NFBP §2.2.2, p. 16]
So the two terms aren't wrong. They're good for a very short step, and you should know how short. In our course, you don't have to think about it. There's a function for the matrix exponential, and you call it.

## hold | 4 · What your command does

[hold.1 | normal | M&C §12.1.3, pp. 434–435, Fig. 12.2]
Now the second part, the command. Your computer sends out a number, let's say, push with two. And then it's busy with the next step. So what does the motor do until the next number comes? It keeps the last one.

[hold.2 | normal | M&C §12.1.3, p. 435]
You know this from your oven. You turn the knob once, and it stays there, until you turn it again. If you draw it over time, you see a staircase. This is called a zero order hold. Zero order means, between two numbers, it's just flat.

[hold.3 | normal | -]
For us, that's great news. We don't know the wind during the step. But the command, we know completely. It's constant. So we should be able to say exactly what it does.

[hold.4 | normal | -]
Let's take our cart. It's at zero, and it rolls with one metre per second. Now we push for one second, and the push makes it faster by two metres per second, in each second. By itself, without the push, it would be at one metre.

[hold.5 | question | -]
At the end of the second, how much faster is it? That's easy, two metres per second. But how much further did it get, because of the push? Two metres? One metre? Something else?

[hold.6 | normal | -]
Let's cut the second into ten thin slices. In each slice, the push makes the cart faster by zero point two. So we have ten little kicks, one after the other.

[hold.7 | normal | -]
The first kick comes early. The cart then rolls with this extra speed for almost the whole second. It has a lot of time left. So this kick brings nineteen centimetres. The last kick comes just before the end. It has almost no time left, and it brings only one centimetre.

[hold.8 | normal | -]
And now you add them up. Nineteen, seventeen, fifteen, and so on, down to one. Together, that's exactly one metre. So the push has moved the cart by one metre, and made it faster by two.

[hold.9 | normal | M&C §12.1.3, p. 435, Eqs. (12.44)–(12.47b)]
This is the idea that you need today, and you will need it twice. What a kick does at the end of the step depends on the time that's left. And what carries it to the end is phi. Not for the whole step, but for the time that's left.

[hold.10 | normal | M&C §12.1.3, p. 435, Eq. (12.47b)]
If you make the slices thinner and thinner, the sum becomes an integral. It's e to the A s, over all the times s that can be left, from zero to delta t. And at the end, times B. This matrix is called gamma.

[hold.11 | normal | M&C §12.1.3, pp. 435–436, Eqs. (12.46), (12.49a)]
So the next state is phi times the old state, plus gamma times the command. For our cart, one metre by itself, and one metre from the push. It's at two metres now, and it does three metres per second.

[hold.12 | question | M&C §12.1.3, p. 435, Eqs. (12.44)–(12.46)]
Is this an approximation? We made slices, after all.

[hold.13 | normal | M&C §12.1.3, p. 435, Eqs. (12.44)–(12.46)]
No, it's exact. The slices were only there so that you can see it. As long as the motor really holds the number, the formula lands exactly where the real cart lands. For a tenth of a second, and for ten seconds.

[hold.14 | key | M&C §12.1.3, pp. 435–436, Eqs. (12.47b), (12.49a)]
So phi says what the system does by itself, and gamma says what a held command adds to it. And a kick counts by the time that remains.

## trick | 5 · A trap, and a very nice trick

[trick.1 | normal | -]
Now, how do you compute gamma? You could solve the integral by hand. And if you do that with letters, you may find a short formula. A inverse, times phi minus the unit matrix, times B. It's in many programs, and it looks clean.

[trick.2 | question | -]
Try it with our cart. What goes wrong? Look at the matrix A. Its second row is zero.

[trick.3 | normal | -]
A has no inverse. Its determinant is zero, so the formula divides by zero. And that isn't bad luck. Each time that something just adds up, a place from a speed, or an angle from a rate, you get such a zero. So in our work, that's nearly always.

[trick.4 | normal | -]
Gamma itself has no problem at all. We've just added it up with our ten slices. So only this formula is bad, and we need another way.

[trick.5 | normal | M&C §12.1.3, p. 435]
Here's the trick. During the step, u is constant. So the change of u is zero. And that's a differential equation too, the most boring one in the world.

[trick.6 | normal | -]
So take u, and put it into the state. Now you have a longer column. First x, and below it, u. And this longer state follows a rule with one bigger matrix, and there's no command from outside any more. It does everything by itself.

[trick.7 | normal | -]
And what does a system do by itself in one step? You know that already. It's e to the matrix, times delta t. So you call the matrix exponential once, for the bigger matrix. And phi and gamma are both in there, side by side.

[trick.8 | normal | -]
What this bigger matrix looks like, that's for you to find. Write the two equations below each other, x dot and u dot. Then read the matrix from them. Take the cart, and you can check it with our numbers.

[trick.9 | plain | -]
Remember this trick. If something bothers you from outside, and you know its equation, then put it into the state. You'll do the same later with the drift of a gyro.

## rain | 6 · How strong is the wind?

[rain.1 | normal | -]
Now we come to the third part, the wind, and this one is harder. With the command, we knew the number. With the wind, we only know that it pushes, sometimes left, sometimes right, and all the time.

[rain.2 | question | -]
So how do you even say how strong it is? You could say, sigma is half a metre per second. But for what? Per second? Per tenth of a second? For each gust?

[rain.3 | normal | -]
Let's try it. The wind gives our cart one random kick per second. After ten seconds, there were ten kicks. Some went left, some went right. They don't add up like money. But their variances do, because one kick knows nothing about the others.

[rain.4 | normal | -]
So we have ten times the variance of one kick. And now we look more closely, and we see that there are really ten small kicks per second. So after ten seconds, there are a hundred.

[rain.5 | question | -]
It's the same wind, so the cart must be just as uncertain at the end. How large may each of the small kicks be?

[rain.6 | normal | -]
Its variance has to be ten times smaller. Then a hundred small ones give the same as ten large ones. And you can go on. A hundred kicks per second, a thousand. Each time, the kicks get smaller, and one thing stays the same. The variance per second.

[rain.7 | normal | NFBP §1.1.1, p. 2, Eq. (1.5); §2.2.3.1, p. 18]
That's the number that belongs to the wind, and not to your time step. It's written as Q c, with a c for continuous. In books, it's called the power spectral density. For our cart, it says how much variance the speed collects per second.

[rain.8 | normal | -]
Think of rain. If somebody asks you, how much rain is there, you can't answer with litres. You can say, so many litres per hour. How much water you find in your bucket depends on how long it stood outside.

[rain.9 | normal | -]
Q c is the rain. Q in your filter is the water in the bucket. And the time step says how long the bucket stood outside. So if you make the step ten times shorter, and you still pour in a full bucket each time, you've made a flood. That's what happened to our boat at the beginning.

[rain.10 | normal | NFBP §2.2.3.1, p. 18]
You can see it in the units. A variance of the speed is in metres per second, squared. And Q c is this, per second. So together, that's metres squared, per second to the third. If somebody gives you a noise without this per second, then ask.

[rain.11 | normal | NFBP §1.1.1, p. 2, Eq. (1.5); §5.2.1, p. 43]
There's one more word, white. White noise means, this moment knows nothing about the moment before, no matter how close they are. In the formula, you see a strange sign for that, the delta function. It's zero whenever the two times are different.

[rain.12 | normal | NFBP §5.2.1, p. 43; §5.2.4, p. 45]
Nothing in nature is really like that. A real gust lasts for a moment. But if it's much shorter than your time step, then white noise is a good picture of it. And it makes the mathematics very easy.

[rain.13 | question | M&C §4.7.1, pp. 144–146, Eqs. (4.35), (4.50)]
And now turn it around. You don't collect the noise, you take its average. A gyro does that. In each step, it gives you the average rate, and there's white noise on it. Does a longer step make this number noisier, or quieter?

[rain.14 | normal | M&C §4.7.1, pp. 144–146, Eqs. (4.35), (4.48), (4.50)]
Quieter. In a long step, there are many small errors, left and right, and they cancel. In a short step, there are only a few. The variance of the average is the density, divided by delta t. So here, delta t is below the line.

[rain.15 | key | NFBP §1.1.1, p. 2, Eq. (1.5); M&C §4.7.1, p. 146, Eq. (4.50)]
So Q c is not a covariance. It's a density, the variance per second. What you collect grows with the step. What you average gets quieter with the step. If you mix these two up, your filter is wrong by a lot.

## cloud | 7 · What the wind leaves behind

[cloud.1 | normal | -]
Now we know how strong the wind is. So what does it leave behind after one step? We need the same thought as before, with the ten slices.

[cloud.2 | normal | -]
In each slice, there's a small kick, only this time, it's random. An early kick changes the speed, and then the cart rolls with this wrong speed for the rest of the step. So it also ends up in a wrong place. A late kick changes the speed, and the place has no time to notice.

[cloud.3 | normal | NFBP §1.1.5, p. 6, Eq. (1.42); §2.2.3, p. 17, Eq. (2.44)]
And again, it's phi that carries each kick to the end, for the time that's left. But now we want a covariance. So phi comes in from both sides, just like F in the last lecture. And the variances of all the slices add up.

[cloud.4 | normal | NFBP §1.1.5, p. 6, Eq. (1.42); §2.2.3, p. 17, Eq. (2.44)]
Here's the formula. Start in the middle, G Q c G transpose. That's the wind, and where it goes in. Left and right of it, e to the A s, that's the way to the end. And the integral adds up all the slices. This is the Q of your filter. We call it Q d, with a d for discrete.

[cloud.5 | normal | -]
Let's look at it, before you compute it. Here are two thousand carts. They all start at the same place, at rest. And each one has its own wind, for one second.

[cloud.6 | question | -]
What shape will this cloud have? A round one? A flat one? Take your time.

[cloud.7 | normal | -]
It's long, and it leans. If a cart was pushed to the right early, then it's fast now, and it's also far to the right. Place and speed belong together again. The wind only touches the speed, but in the end, you see it in both.

[cloud.8 | normal | M&C §6.2.2, p. 251, Eq. (6.59b)]
And here's the popular shortcut. You take the wind in the middle, and just multiply it by delta t. No phi, no integral. The book by Markley and Crassidis has it too, for small steps.

[cloud.9 | normal | -]
For our cart, the shortcut gives this. A line, straight up and down. It says, the speed is uncertain, but the place is known perfectly. It forgets that the cart moves during the step.

[cloud.10 | normal | -]
And last time, I took a quarter for the place, and a quarter for the speed. That's an ellipse that doesn't lean at all. Now you see that this was only a guess. No wind in the world makes such a cloud on this cart.

[cloud.11 | question | -]
How can you check if a Q is good? There's a test that needs no truth and no measurement. Think about it. What must be true, if I go for one second, and you go ten times for a tenth of a second?

[cloud.12 | normal | -]
We have to end up with the same cloud. Predict once with a long step, or ten times with short ones, the wind was the same. Here's one long step. And here are ten short ones, each with its own Q d. They lie exactly on top of each other.

[cloud.13 | normal | -]
And now the same test with the fixed Q, the one with the two quarters. One step gives this ellipse. Ten steps give that one, and it's huge. So this Q is not physics. It only knows the number of steps.

[cloud.14 | key | NFBP §1.1.5, p. 6, Eq. (1.42)]
So Q d is what the wind leaves behind, collected during the step, and carried to its end by phi. And you should always get the same answer, no matter how you cut the time.

## loan | 8 · One exponential for everything

[loan.1 | normal | M&C §6.2.2, p. 251; p. 285, ref. 40]
You could compute this integral with many slices. But a flight computer has better things to do. And in nineteen seventy eight, Van Loan published a trick that is so short that you can't forget it.

[loan.2 | normal | M&C §6.2.2, p. 251, Eq. (6.56)]
It's the same idea as with the command. Build a bigger matrix, and take the exponential once. Upper left, minus A. Upper right, the wind, G Q c G transpose. Lower right, A transpose. And lower left, zeros. And all that, times delta t.

[loan.3 | normal | M&C §6.2.2, p. 251, Eq. (6.57)]
Then you take e to the power of this matrix, and you get four blocks. The lower left one is still zero. And in the others, there's everything that you need. One of them is phi transpose. And one of them is phi inverse, times Q d.

[loan.4 | normal | -]
Which one is which? I won't tell you, because you can find it out in ten minutes. Take the cart, and do it by hand. Most of the matrix is zero, so the sum stops after a few terms. And then you compare it with your own integral.

[loan.5 | normal | -]
That integral is your derivation D five. It asks for the variance of the place, after one step. You have the formula, and you have the picture with the kicks. Before you start, guess how it grows with the time step. Like delta t? Or faster?

[loan.6 | question | M&C §6.2.2, p. 251]
When you have it, the trick works for each linear system, small or large. But there's one condition. Look at the matrix once more. What did we assume?

[loan.7 | normal | M&C §6.2.2, p. 251]
That A, and G, and Q c don't change during the step. For our cart on the rail, that's always true. For a satellite that turns, A is changing all the time. But if the step is short, it's almost constant, and then the method is a good approximation.

[loan.8 | normal | -]
And one habit from practice. At the end, take the result, add its own transpose, and divide by two. A computer rounds, and then the two corners differ in the last digit. After this, they're equal, as they should be.

[loan.9 | plain | M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58)]
So you put in the physics and the time step, and you get out phi and Q d. A single call. And if somebody changes the step, you change one number, and everything else follows.

## three | 9 · Three programs, one wind

[three.1 | normal | NFBP §2.2.3, p. 17; §2.2.3.1, pp. 17–18]
Our cart is more useful than it looks. Say you want to follow something, a ship, an aircraft, or a satellite. You know that it goes almost straight, and almost with the same speed. And all that you don't know, you call wind. This is the constant velocity model.

[three.2 | normal | NFBP §2.2.3, p. 17; §2.2.3.1, pp. 17–18]
For orbits, people use the same idea. All the small forces that you didn't model become a white acceleration. It's called state noise compensation. It has proven useful on the ground, and also on board.

[three.3 | normal | NFBP §2.2.3, p. 17, Eq. (2.46)]
But be careful, there's a cousin that looks almost the same. In that model, the wind picks one random push, and then keeps it for the whole step. In the next step, it picks a new one. So the wind knows when your computer starts a new step.

[three.4 | question | -]
Real wind doesn't do that. What do you think happens with this model, if you go from one step per second to ten?

[three.5 | normal | -]
Let's put all three next to each other. Same boat, ten seconds, no measurements. With one step per second, they all say about nine metres. You'd never notice a difference.

[three.6 | normal | NFBP §2.2.3, p. 17]
And now with ten steps per second. The fixed Q says twenty nine metres. The held push says less than three. The kicks are shorter now, and they cancel each other much faster. And the true Q d still says nine.

[three.7 | normal | NFBP §2.2.3, p. 17]
So one filter is far too scared, and the other one is far too sure. And you know from last time what's worse. A filter that's too sure stops listening. If you use the held push, you have to tune it again, each time that the step changes.

[three.8 | plain | -]
In our course, we use the continuous wind. Then there's only one number to choose, the density. And you choose it once, for the world, and not for the computer.

## leash | 10 · Errors that walk

[leash.1 | normal | M&C §4.7.1, p. 144, Eq. (4.31)]
Until now, the wind was something outside. But the same mathematics lives inside of your sensors. Take a gyro. It should tell you how fast you turn. But it adds two errors of its own.

[leash.2 | normal | M&C §4.7.1, pp. 144–146, Eqs. (4.32a), (4.50)]
The first one is the white noise that you know already. The number shakes around the truth. That isn't so bad, because if you average, it gets smaller.

[leash.3 | normal | M&C §4.7.1, pp. 144–145, Eqs. (4.32b), (4.39)]
The second one is the bias. Even if the gyro stands still, it shows a small rate. And this small rate isn't constant. It wanders. Today it's a bit more, tomorrow it's a bit less.

[leash.4 | normal | NFBP §5.2.1, p. 43, Eqs. (5.12)–(5.15); M&C §4.7.1, p. 145, Eqs. (4.39)–(4.40)]
The simplest model for this is a random walk. Imagine a man who leaves a bar, late at night. Each step goes in a random direction, and he never remembers where he came from. So b dot is white noise. And the variance grows by the same amount in each second.

[leash.5 | question | -]
Where will he be tomorrow morning? What's your best guess?

[leash.6 | normal | NFBP §5.2.1, pp. 43–44]
At the bar. On average, he doesn't go anywhere. But your sigma gets larger and larger, and there's no limit. After a very long time, the model says, he could be on another continent.

[leash.7 | normal | NFBP §5.2.1, p. 44]
For a gyro bias, that's a bit silly. As long as measurements keep coming in, it doesn't hurt, because they pull the estimate back. But if there's a long gap, this number keeps growing. It can even get too large for the computer.

[leash.8 | normal | NFBP §5.2.4, p. 45, Eq. (5.25)]
So we give the man a dog's leash. Now he still walks around at random. But the further he gets away, the harder the leash pulls him back. This is called a Gauss Markov process. In the equation, there's a new part, minus x, divided by tau.

[leash.9 | normal | NFBP §5.2.4, p. 45]
Tau is a time. It says how long the process remembers. Look at it now, and look again a short moment later, and it's almost the same. But after a few times tau, the old value tells you nothing any more.

[leash.10 | normal | NFBP §5.2.4, p. 45]
See the two next to each other. Both have the same noise, and both start at zero. On the left, the band opens more and more. On the right, it opens too, but then it stops. The noise pushes out, the leash pulls in, and at some width, they're equal.

[leash.11 | normal | NFBP §5.2.4, p. 45]
That's why N A S A recommends this one for a bias, in a filter that runs all the time. Its variance stays finite. In derivation D six, you find the exact step for it. And be careful there, it must also be right, if the step is longer than tau.

[leash.12 | question | -]
And now look at these two models. What do they have in common with our cart?

[leash.13 | normal | NFBP §5.2, pp. 43–45, Eqs. (5.12), (5.18), (5.25); M&C §6.2.2, p. 251]
They're all of the same kind. x dot is A x, plus G w. So the big matrix works for each of them, and you don't need a new formula. For the random walk, A is simply zero.

[leash.14 | key | NFBP §5.2.1, p. 43; §5.2.4, p. 45]
So here are your three building blocks. White noise, it shakes. The random walk, it wanders off. And Gauss Markov, it wanders on a leash. In module six, you build a whole gyro from them.

## recap | What stays

[recap.1 | normal | M&C §12.1.3, p. 435, Eq. (12.47a)]
Let's go through it once more. The world changes all the time, and your computer sees pictures. Between two pictures, the system follows its own rule. That gives you phi, e to the A delta t. And this is the F of your filter.

[recap.2 | normal | M&C §12.1.3, pp. 435–436, Eqs. (12.47b), (12.49a)]
Your command is held during the step. Each small piece of it is carried to the end by phi, for the time that's left. That gives you gamma. And you get it without an inverse, if you put the command into the state.

[recap.3 | normal | NFBP §1.1.1, p. 2, Eq. (1.5); §1.1.5, p. 6, Eq. (1.42)]
The wind has a density, the variance per second. Think of the rain and the bucket. What it leaves behind after one step is Q d. It leans, because an early kick has more time than a late one.

[recap.4 | normal | M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58)]
And one matrix exponential gives you all of this. Then change the step, and check. Ten short steps and one long step must give the same cloud. If they don't, something's wrong.

[recap.5 | normal | -]
Now it's your turn. In the lesson, you write four functions, for the held command, for the trick of Van Loan, for the constant velocity model, and for Gauss Markov. Do the derivations D five and D six on paper first. They're the best test for your code.

[recap.6 | question | -]
And one question stays open. Now you know how the density of the wind becomes a clean Q. But who tells you the density? There's no label on the wind. You choose a number. And how do you find out that it was the wrong one?

[recap.7 | normal | -]
Your filter can tell you. Do you remember the surprises, and that they should sound like noise? Next time, we make a real test out of them. With limits, and with a clear answer, yes or no. See you in lecture four.
