# m05.L1 Random vectors and least squares

## open | The planet that was lost

[open.1 | normal | Vallado §7.1, p. 425]
On the first night of eighteen hundred and one, an astronomer in Palermo saw a new point of light between the stars. He followed it for six weeks. Then the Sun came too close, and it was gone. It was a little planet, Ceres. And now nobody knew where to look for it.

[open.2 | normal | Vallado §7.1, p. 425; §10.1, p. 731]
A young man called Gauss took these few measurements. They covered only nine degrees of the orbit. He computed the orbit from them, and he said where Ceres would come back. In December, two astronomers looked there. And there it was.

[open.3 | normal | M&C §12.3.1, p. 451]
Think about how strange that is. Nobody has ever seen an orbit. You see a point of light, and you write down a direction. And each of these numbers is a little bit wrong, because no measurement is perfect.

[open.4 | question | -]
So here's the question for today, and for this whole module. You have many measurements, and all of them are wrong. How do you get one good answer out of them? And how good is it?

[open.5 | normal | M&C §12.3.1, p. 450]
It's the same question for each satellite that you will ever work with. Where is it, and where does it point? The program that answers this is called an estimator. It takes measurements and a model, and it gives you its best guess. And a good one also tells you how much you can trust the guess.

[open.6 | key | -]
By the end of this lecture, you will be able to do three things. Find the best answer from too many wrong measurements. Describe the error of that answer with a covariance matrix. And compute all this without losing your digits on the way.

## noise | 1 · What's wrong with a measurement?

[noise.1 | normal | M&C §12.3.1, p. 451]
Let's begin with one single measurement. There are three numbers that you have to keep apart. The true value. The value that you measured. And the value that you estimate in the end.

[noise.2 | normal | M&C §12.3.1, p. 451]
The measured value is the true value plus an error. We call this error v. You will never know the true value, so you will never know v. Not today, and not later.

[noise.3 | question | -]
But if you never know the error, what can you say about it?

[noise.4 | normal | Vallado §10.2.1, p. 740; p. 743]
You can say how it behaves when you measure again and again. The values are spread around some middle. The middle is called the mean. And how wide they spread, that's the standard deviation, sigma.

[noise.5 | normal | Vallado §10.2.1, p. 744, Fig. 10-3]
Very often, the spread has this shape, the bell curve, or Gaussian. Then about sixty eight out of a hundred values are within one sigma of the middle. So sigma is no limit. About every third value is outside.

[noise.6 | normal | Vallado §10.2.1, p. 743]
Often you will see sigma squared. That's the variance. It's the mean of the squared distance from the middle. It looks less friendly, but it's the one that you can compute with.

[noise.7 | normal | Vallado §10.2.1, p. 740; p. 741, Fig. 10-2]
There's a second kind of error, and it's more dangerous. Imagine a scale in the bathroom that always shows one kilogram too much. You can step on it a hundred times, and the mean is still wrong. This is called a bias.

[noise.8 | normal | Vallado §10.2.1, p. 740]
Today, we take the noise and leave the bias out. So we say that the mean of v is zero. Keep in mind that this is an assumption. What you learn today will not find a bias on its own.

[noise.9 | key | M&C §12.3.1, p. 451]
Last word before we start. When you have an estimate, you can compare it with the measurement. This difference is called the residual. It's not the error, because you compare with your guess, and not with the truth. But it's something you can compute. And it's all you've got.

## marble | 2 · A marble on a table

[marble.1 | normal | Vallado §10.2, p. 734; p. 735, Fig. 10-1]
Now forget space for ten minutes. This example is from the book by Vallado. A steel marble rolls over a table. Sensors along the edge write down where it is, eight times.

[marble.2 | normal | Vallado §10.2.1, Example 10-1, p. 739]
The places along x are one to eight. And these are the values of y. One, one, two, three, three, four, four, six. You want to know the path of the marble.

[marble.3 | normal | Vallado §10.2, p. 734]
Somebody says, that's easy. Let's take a curve which goes through all the points. With eight points, there is always one, a polynomial of order seven. It hits every measurement exactly. All residuals are zero.

[marble.4 | question | -]
That sounds perfect, doesn't it? So let's ask this curve where the marble will be at place nine, and at place ten. What do you expect?

[marble.5 | normal | -]
At nine, the curve says sixty nine. At ten, it says four hundred and twenty seven. So your marble has left the table, and probably also the building.

[marble.6 | normal | Vallado §10.2, p. 734; p. 750]
What went wrong? The curve believed every measurement, with all its errors. It learned the noise by heart. So a perfect fit doesn't mean that you know something about the marble.

[marble.7 | normal | Vallado §10.2, p. 734; p. 735]
The better way begins with physics. A marble that nobody touches rolls in a straight line. So the model is a line. Y is a plus b times x. The two numbers, a and b, are unknown, and we have eight measurements for them.

[marble.8 | normal | Vallado §10.2, p. 735]
Now, no line goes through all eight points. That's fine, we don't want that anymore. But which line is the best one? We need a number that says how bad a line is.

[marble.9 | normal | Vallado §10.2, p. 735, Eq. (10-1)]
Take any line. For each point, look at the residual, the distance between the point and the line, straight up or down. Then square each of them, and add them all up. This sum is called J.

[marble.10 | question | -]
Why do we square them? Why don't we just add up the residuals?

[marble.11 | normal | -]
Look at this flat line at the height of three. The points on the left are below it, the points on the right are above it. The residuals add up to zero, and the line is terrible. Plus and minus cancel each other. Squares never cancel.

[marble.12 | normal | -]
And squares do something else. A residual of two costs four. A residual of three costs nine. So one big miss hurts much more than a few small ones. We come back to this, because it has a dark side.

[marble.13 | normal | -]
Let's try it. The flat line at three has J equal to twenty. A line with slope one half through zero has seven. And if I lift this one by one, I get three. We're getting closer.

[marble.14 | normal | Vallado §10.2, p. 736]
You could go on like this all day. But draw J for all the lines that you can think of, and you see something nice. It's a bowl. It has one lowest point, and only one. And this point is the best line.

[marble.15 | key | M&C §12.3.2, p. 452; Vallado §10.2, p. 735]
This is the method of least squares. You choose the model first. And then you take the numbers that make the sum of the squared residuals as small as possible.

## solve | 3 · Down to the bottom of the bowl

[solve.1 | normal | Vallado §10.2, p. 736]
How do you find the lowest point in a round bowl? You know this from school. At the bottom, it's flat, in each direction. So the slope along a is zero, and the slope along b is zero. That gives you two equations.

[solve.2 | normal | Vallado §10.2, pp. 736–737]
And these two equations have a simple meaning. The first one says, the residuals add up to zero. The second one says, the residuals times x add up to zero too. So no shift and no tilt can make the line any better.

[solve.3 | normal | Vallado §10.2.1, Example 10-1, p. 739]
Let's put in our eight points. We need four sums. How many points are there? Eight. The sum of all x is thirty six. The sum of all x squared is two hundred and four. The sum of all y is twenty four. And the sum of x times y is one hundred and thirty six.

[solve.4 | normal | Vallado §10.2.1, Example 10-1, p. 739]
So here are the two equations. Eight times a, plus thirty six times b, is twenty four. And thirty six times a, plus two hundred and four times b, is one hundred and thirty six. Stop here for a moment, and solve them on paper.

[solve.5 | normal | Vallado §10.2.1, Example 10-1, p. 739]
Multiply the first one by four and a half. Then both begin with thirty six a, and you can subtract. What's left is forty two b equals twenty eight. So b is two thirds. And then the number a is zero.

[solve.6 | normal | Vallado §10.2.1, p. 743]
There's our line. It starts at zero and climbs by two thirds with each step. It doesn't hit most of the points. J is one point three three, less than half of our best try before. And at place ten, it says six point seven. That's where a marble could really be.

[solve.7 | normal | Vallado §10.2, pp. 737–738; M&C §12.3.2, p. 451, Eq. (12.78)]
Now let's write it in a way that works for every problem. All measurements go into one long list, called y. The unknown numbers go into a short column, x. For the marble, those are our two numbers, a and b.

[solve.8 | normal | M&C §12.3.2, pp. 451–452, Eq. (12.78)]
Between them, there's a matrix H. It answers one question. If I knew x, what would I measure? Each row belongs to one measurement. Here, the row is one, and then the place. So the line is simply H times x. And the noise v comes on top.

[solve.9 | normal | Vallado §10.2, p. 738]
And the two equations from before? They become this. H transpose times H, times the estimate, is H transpose times y. The estimate gets a little hat, so that you don't mistake it for the truth. These are called the normal equations, and they go back to Gauss.

[solve.10 | normal | Vallado §10.2, p. 738]
Look at the sizes. There are eight rows in H, or eight thousand. But H transpose times H is always just two by two, because there are two unknowns. For an orbit, it's six by six. You can measure for ten days, and the system that you solve stays small.

[solve.11 | question | Vallado §10.2, p. 738]
When does this fail? Imagine that all eight measurements are at the same place, at x equal to four. Can you still find the line?

[solve.12 | plain | Vallado §10.2, p. 738; M&C §12.3.2, p. 452]
No. You know very well how high the line is at four. But it can turn around this point as it likes. The measurements don't say anything about the slope, and the matrix can't be inverted. We say that the slope isn't observable. More data of the same kind doesn't help. You need different data.

## weight | 4 · Not every measurement is equal

[weight.1 | normal | Vallado §10.2.1, Example 10-2, p. 748]
Back to the table. Now something happens at the seventh point. The sensor says seven, and not four. Maybe a fly walked over it. All the other points are the same as before.

[weight.2 | question | -]
What will the line do? It has seven good points, and one bad one.

[weight.3 | normal | Vallado §10.2.1, Example 10-2, p. 749]
It goes up to meet the bad point. The slope grows from zero point six seven to zero point eight five. And this is the dark side of the square. One big residual is so expensive that all the others must pay for it.

[weight.4 | normal | Vallado §10.2.1, pp. 748–750]
You could throw the bad point away. People do that when a residual is much larger than sigma allows. But be careful. If you remove everything that you don't like, you will always be right, and you will learn nothing.

[weight.5 | normal | Vallado §10.2.2, p. 750]
There's a more honest way, if you know your sensors. Say that seven of them are good, with a sigma of one half. And number seven is a cheap one, with a sigma of two. You knew this before you measured.

[weight.6 | normal | Vallado §10.2.2, p. 750]
Then you divide each residual by its own sigma, before you square it. So you don't ask, how far is the point from the line? You ask, how many sigmas is it away? Three units are a catastrophe for a good sensor. For the cheap one, it's just a bad day.

[weight.7 | normal | Vallado §10.2.2, p. 751; M&C §12.3.2, p. 452, Eq. (12.80)]
After the square, each residual is multiplied by one over sigma squared. That's its weight. The cheap sensor has four times the sigma, so its weight is sixteen times smaller.

[weight.8 | normal | -]
Now the slope is zero point seven three. The bad point still says something. But it doesn't shout anymore.

[weight.9 | normal | Vallado §10.1, p. 732]
Gauss had this from the beginning. In his book, he takes the sum of the squared differences, multiplied by numbers that measure the degree of precision. And he wants this sum to be a minimum.

[weight.10 | normal | M&C §12.3.2, p. 452, Eqs. (12.79)–(12.81); Vallado §10.3, p. 752, Eq. (10-9)]
In matrix form, the noise of all sensors goes into one matrix, R. The variances stand on its diagonal. The best weight W is the inverse of R. And in the normal equations, you just put W in the middle, on both sides.

[weight.11 | key | M&C §12.3.1, p. 451]
So remember this. The measurements have a vote, and the weight says how loud it is. You have to know your sensors before you know your answer.

## cloud | 5 · Two errors that hold hands

[cloud.1 | normal | -]
We have a line. But the measurements had errors, so our a and b have errors too. How large are they? Let's do an experiment that you can only do in a computer.

[cloud.2 | normal | -]
We decide what the truth is. A is zero and b is two thirds. Then we make eight measurements with fresh noise, and fit a line. We get one pair of numbers, a and b. That's one point in this picture. And now again, with new noise.

[cloud.3 | question | -]
We do this four hundred times. Before you see it, make a guess. What shape will this cloud of points have? Round?

[cloud.4 | normal | Vallado §10.3, p. 752]
It's long, and it's tilted. If the line starts too high, its slope is almost always too small. Both errors go hand in hand.

[cloud.5 | normal | -]
And you can see why. The line has to pass close to the middle of the points. If it starts too high on the left, it must climb less, or it would miss them. It works like a seesaw.

[cloud.6 | normal | Vallado §10.2.1, p. 747; M&C §12.3.4, p. 456]
So two sigmas are not enough to describe this cloud. We need a third number that says how much the errors go together. And all three have a place in one matrix, the covariance matrix, P.

[cloud.7 | normal | -]
Let me show you this with something simpler. You estimate where a boat is on a map. There's an error to the east, and an error to the north. For each try, we draw one point.

[cloud.8 | normal | NFBP App. A, p. 105; M&C §12.3.2, p. 452]
Here's the definition. Take the error, as a column. Multiply it by itself, as a row. That gives a little matrix, two by two. And then you take the mean of it, over all the points.

[cloud.9 | normal | NFBP App. A, p. 105; Vallado §10.2.1, p. 747]
On the diagonal, you find the variances. If sigma is two metres to the east, and one metre to the north, then we have a four here, and a one there.

[cloud.10 | normal | NFBP §2.1.1, p. 11, Eq. (2.5); Vallado §10.2.1, p. 747]
And off the diagonal, there's the covariance. It's rho times both sigmas. And rho is the correlation. It goes from minus one to plus one. Here it's zero point six, so we get one point two, in both corners.

[cloud.11 | normal | -]
Let's play with rho. At zero, the cloud lies straight, and one error tells you nothing about the other. At zero point nine five, it's a thin cigar. If I tell you the error to the east, you almost know the one to the north. And with a minus, it leans to the other side.

[cloud.12 | normal | Vallado §10.2.1, p. 747]
And the marble? There, rho is about minus zero point nine. Real orbits have this too. Say that you estimate the size of an orbit, and also the drag of the satellite. The drag depends on the height, so these two errors are strongly linked.

[cloud.13 | normal | Vallado §10.2.1, p. 747; NFBP App. A, p. 105]
We draw P as an ellipse. It has its middle at the mean, and it shows you where the cloud is long and where it's thin. For a Gaussian cloud, the mean and P are all you need. They describe it completely.

[cloud.14 | normal | -]
One warning. In one dimension, sixty eight out of a hundred points are inside one sigma. For an ellipse, this number is different. How many points are inside? There's a page in the lesson where you can count them. Make your guess first.

[cloud.15 | key | NFBP App. A, p. 105]
A covariance matrix is the shape of a cloud. The diagonal tells you how wide it is. And the numbers beside it tell you how the errors go together.

## turn | 6 · The cloud moves with you

[turn.1 | normal | Vallado §10.2.1, p. 747]
Now you have a P for east and north. But your colleague wants the error along the way of the boat, and across it. That's a different pair of axes, turned by thirty degrees. Do you have to measure again?

[turn.2 | normal | -]
Of course not. The cloud stays where it is. You only look at it with other axes. You know this from Module one. Each error vector is multiplied by an attitude matrix. Let's call the matrix A.

[turn.3 | normal | Vallado §10.2.1, p. 746, Eq. (10-8); M&C Example 12.4, p. 460]
And what happens to P? Remember the definition. It was the mean of the error times the error, as a column and a row. If the column gets an A from the left, then the row gets an A transpose from the right. And because A is the same for all points, you can take it out of the mean.

[turn.4 | key | Vallado §10.2.1, p. 746, Eq. (10-8); M&C Example 12.4, p. 460]
So here's the rule. The new P is A, times P, times A transpose. Everything in this module is built on this one line.

[turn.5 | question | -]
Before we compute it, look at the picture. Along the way, is the cloud wider or narrower than two metres? And do the two errors still lean to the same side?

[turn.6 | normal | -]
Here are the numbers. The variance along the way is four point two nine. So sigma is two point one metres, a bit wider. Across, it's zero point eight four. And the corner is now negative, minus zero point seven. In these axes, the cloud leans the other way.

[turn.7 | normal | -]
Nothing happened to the boat, and nothing happened to the cloud. But the correlation has changed its sign. So a P without the name of its frame is just as useless as a vector without one.

[turn.8 | normal | Vallado §10.2.1, pp. 745–746; M&C §12.3.2, p. 452]
The rule isn't only for turning. The matrix A can be any matrix that doesn't change, also one that stretches, or one that makes two numbers out of six. And what if you add a constant to everything? Then the middle moves. But the shape stays, so P doesn't change at all.

[turn.9 | plain | M&C Example 12.4, p. 460]
And notice what we didn't need. We never said that the cloud must be Gaussian. The rule works for every cloud, as long as the map is linear.

## trust | 7 · How good is the answer?

[trust.1 | normal | M&C §12.3.2, p. 452, Eq. (12.81)]
Now we can answer the question from before. How good are our a and b, without playing the game four hundred times? Look at the estimate again. It's a fixed matrix, times the measurements y. So it's a linear map.

[trust.2 | normal | M&C §12.3.2, p. 452, Eq. (12.83)]
Now put in what y is, H times the true x, plus noise. The first part gives you back the true x, exactly. So the estimate is the truth, plus a fixed matrix times the noise.

[trust.3 | normal | M&C §12.3.2, p. 452]
The noise has a mean of zero. So on average, the estimate is right. We say that it's unbiased. A single answer is still wrong, of course. But it's not wrong on purpose.

[trust.4 | normal | M&C §12.3.4, p. 456, Eqs. (12.101)–(12.102)]
And its covariance? That's our rule again. The matrix, times R, times the matrix transposed. It looks long. But if your weights are the inverse of R, almost everything cancels.

[trust.5 | key | M&C §12.3.4, p. 456, Eq. (12.102)]
What's left is short. P is the inverse of H transpose, times R inverse, times H. That's the matrix from the normal equations. You had it already.

[trust.6 | question | M&C §12.3.4, p. 456]
Now look closely at this formula. There's H, and there's R. What's missing?

[trust.7 | normal | M&C §12.3.4, p. 456]
The measurements are missing. There's no y. So you know how good your answer will be before you measure anything. You can sit at your desk, years before launch, and compare two sensors, or two places for a radar.

[trust.8 | normal | M&C §12.3.4, p. 456]
This is a gift, and it's also a trap. If one sensor is broken, P doesn't notice. It believes what you wrote into R. It's a promise about a world in which your assumptions are true.

[trust.9 | normal | M&C §12.3.4, pp. 454–456, Eqs. (12.98)–(12.102)]
Could a smarter method do better? If the noise is Gaussian, the answer is no. There's a lower limit for every unbiased estimator, the limit of Cramer and Rao. And least squares sits exactly on it.

[trust.10 | normal | M&C §12.3.4, p. 456, Eq. (12.100)]
The matrix inside, before you take the inverse, has its own name. It's called the information matrix. A lot of information means a small P. And information has one wonderful property. You can add it.

[trust.11 | normal | -]
Back to the boat. This radar measures only the distance. It says nothing about the side. So one measurement gives you a strip, and not a point. The boat is somewhere in this strip. The sigma is half a metre.

[trust.12 | normal | -]
A second radar looks from another direction, with a sigma of one metre. That's a second strip. Where they cross, there's the boat. Out of two strips, you get an ellipse.

[trust.13 | question | -]
Now a third one comes along. It's bad, its sigma is two metres. You have two better ones already. Should you use it, or does it make things worse?

[trust.14 | normal | M&C §12.3.3, p. 453, Eq. (12.86)]
Use it. Information is added, and what you add is never negative. The ellipse gets smaller, here by nine percent. Each honest measurement helps, even a bad one. As long as you know how bad it is.

[trust.15 | normal | M&C Example 12.4, p. 461]
But the direction counts more than the number. Here are two good strips, both with a sigma of twenty centimetres, and they cross at a right angle. Now I turn one of them, until there are only ten degrees between them. The ellipse becomes eight times longer.

[trust.16 | plain | M&C Example 12.4, pp. 459–461]
You will meet this again with attitudes. If you look at two stars that are close together in the sky, you know well where you point, but badly how you're rolled around that direction. It's the same reason. The measurements all say almost the same thing.

## make | 8 · Clouds on demand

[make.1 | normal | NFBP App. A, p. 105, Eq. (A.3)]
Before you trust an estimator, you test it. You did this with the marble. You choose the truth, you add noise, and you look at what comes out. For this, you need noise with exactly the covariance that you want.

[make.2 | normal | NFBP App. A, pp. 105–106, Eq. (A.5)]
But the computer gives you only one kind. Single numbers, with a mean of zero and a sigma of one, and they don't know anything about each other. Two of them give you a round cloud. Its covariance is the unit matrix. Let's call these numbers z.

[make.3 | question | -]
How do you make a tilted cigar out of a round cloud?

[make.4 | normal | NFBP App. A, p. 105, Eq. (A.4); M&C §12.3.6, p. 462]
You need a matrix that stretches and shears the round cloud. So you're looking for something like the square root of P. For matrices, there's a famous one. It's called the Cholesky factor, L. It has zeros above its diagonal. And L times L transpose gives you P.

[make.5 | normal | -]
Now you have z, you have L, and you have the rule from chapter six. What do you do with z, so that the cloud gets the covariance P, and its middle at m? I won't tell you. Write it down now. A single line is enough. And then test it, with ten thousand points.

[make.6 | normal | NFBP App. A, p. 106, Eq. (A.7)]
There's one case where this breaks. Let rho go to exactly one. The cloud becomes a line. It has no width anymore. Such a P is called semi definite, and there, Cholesky stops with an error.

[make.7 | normal | NFBP App. A, p. 106, Eqs. (A.7)–(A.8); Vallado §10.2.1, p. 747]
Then you use the axes of the ellipse. They're the eigenvectors of P. And the eigenvalues tell you the variance along each of them. Here they're five and zero. A zero is no problem for this method. It just means that nothing happens in that direction.

[make.8 | plain | -]
By the way, this error message is useful. If Cholesky suddenly stops in the middle of a long run, then your P isn't a real covariance anymore. No cloud in the world has a negative width. In lecture two, you will see how a filter can get there.

## digits | 9 · The computer forgets

[digits.1 | normal | -]
The mathematics is done. Now we have to compute it, and here's a trap that you don't see coming. So let's go back to the marble, one last time.

[digits.2 | normal | -]
The points are the same. But now we don't call the places one to eight. We take them as seconds, on a clock that has been running for more than three years. It shows one hundred million and one, one hundred million and two, and so on.

[digits.3 | question | -]
The marble doesn't care about our clock. So the slope must still be two thirds. Shall we check?

[digits.4 | normal | -]
The program uses the normal equations, in ordinary double precision. And it says, zero point five eight. No error, no warning. Just a wrong number.

[digits.5 | normal | -]
What happened? We need the sum of all x squared. That's a number with seventeen digits. Our whole marble sits in the last three of them, the two hundred and four. But the computer keeps only about sixteen digits. So it stores two hundred and eight.

[digits.6 | normal | -]
Four is nothing, compared to such a large number. But then you subtract two giants from each other, and only a tiny rest is left. It should be three hundred and thirty six. The computer gets three hundred and eighty four. And if the clock shows two hundred million, it gets zero. Then there's no answer at all.

[digits.7 | normal | Ipsen 2025, §1.3, p. 4]
There's a number that warns you before. It's called the condition number of H. If it's close to one, then all is well. If it's huge, then some direction in your problem is almost invisible, and small errors grow large.

[digits.8 | normal | Ipsen 2025, §1, p. 1]
And here's the bad news. When you build H transpose times H, you square this number. So a problem that was only difficult becomes hopeless. In double precision, it's over once the condition number of H reaches about ten million.

[digits.9 | question | -]
So the trouble comes from multiplying H by itself. Can we solve the problem without ever doing that?

[digits.10 | normal | Ipsen 2025, §1, p. 1; §4, p. 11]
We can. Every H can be split into two matrices, Q and R one. The columns of Q are perpendicular to each other, and each has the length one. And R one is a triangle, with zeros below its diagonal. This is called the Q R decomposition.

[digits.11 | normal | Ipsen 2025, §1, p. 1]
A matrix like Q is harmless. It only turns things, and that can't make any error larger. All the difficulty is now in the little triangle, and it's there only once, and not squared.

[digits.12 | normal | -]
Let's give our marble to Q R, with the same clock. It says zero point six six seven. The same computer, the same sixteen digits, but the right answer.

[digits.13 | normal | -]
What do you do with Q and R one? That's your job in the lesson. Put them into the normal equations, and see how much disappears. And then find P from R one alone.

[digits.14 | normal | NFBP §7.1, p. 64]
There's a second thing that helps. Count your seconds from the first measurement, and not from the beginning of time. And choose units so that your numbers have about the same size. This is called scaling. It's a good habit, but it's no cure.

[digits.15 | normal | NFBP §7.1, pp. 63–64]
In nineteen seventy six, two engineers wrote a report about this for J P L. They had heard one sentence too often. We will use the better method when we see a problem. They said, that's like a smoker who promises to stop when the doctor finds something.

[digits.16 | normal | NFBP §7.1, p. 63]
And the people who flew to the Moon knew it too. The navigation filter of Apollo didn't work with P itself. It worked with a square root of it. More about this in the next lecture.

[digits.17 | key | Ipsen 2025, §1, p. 1; NFBP §7.1, p. 64]
So write the normal equations on paper, because they show you the idea. But in your program, use Q R.

## orbit | 10 · Back to the orbit

[orbit.1 | normal | -]
For the marble, the model was a line, and H was a table of simple numbers. An orbit isn't a line. So does all this still help? Let's take something in between.

[orbit.2 | normal | M&C §12.3.5, p. 456, Eq. (12.103)]
You're on the boat yourself now, and you measure the distance to three lighthouses. Seven point three, five point six, and five point one kilometres. Where are you?

[orbit.3 | normal | M&C §12.3.5, p. 456]
A distance has a square root in it. So it's not a matrix times x, and there are no simple normal equations. We say that the problem is nonlinear.

[orbit.4 | question | -]
What did you do in Module one and Module three, each time when something was curved, and you wanted a straight line?

[orbit.5 | normal | M&C §12.3.5, p. 457, Eqs. (12.105)–(12.107)]
You looked at it from close up. So take a guess, even a bad one, like here. Near this point, the big circles look like straight strips. And for small steps, you know how each distance changes when you move. These changes are your H.

[orbit.6 | normal | M&C §12.3.5, p. 457, Eqs. (12.109)–(12.111)]
Then you compute what you would measure at your guess, and compare it with what you did measure. These are the residuals. Now least squares tells you the best step. Not the best place, just the best step.

[orbit.7 | normal | M&C §12.3.5, p. 458, Fig. 12.8]
So you take this step, and you're not there yet, because the strips weren't really straight. So do it again from the new place. The first step was four kilometres. The second one is one kilometre. The third is thirty four metres. And the fourth one is less than half a metre. You're done.

[orbit.8 | normal | M&C §12.3.5, p. 459; Vallado §10.2, p. 734]
This has many names. The Gauss method, or differential correction. And it's how an orbit is made from measurements. The unknown x has six numbers. The model is your orbit propagator. And H says how each measurement would change if you changed one of the six a little.

[orbit.9 | plain | M&C §12.3.5, p. 459; Example 12.4, p. 461]
There's a price for this. You need a first guess, and it must be good enough. From a really bad guess, the steps can run away. A line doesn't have this problem. An orbit does.

## recap | What stays

[recap.1 | normal | M&C §12.3.1, p. 451; Vallado §10.2, p. 735]
Let's put it together. Measurements are true values plus noise. You choose a model that comes from physics. Then you look for the numbers that make the squared residuals small. That's least squares.

[recap.2 | normal | M&C §12.3.2, p. 452, Eq. (12.81)]
Each residual counts in units of its own sigma. So the weight is the inverse of R. And all of it fits into one line, the normal equations.

[recap.3 | normal | Vallado §10.2.1, p. 746, Eq. (10-8); M&C §12.3.4, p. 456, Eq. (12.102)]
A covariance is the shape of a cloud. It moves with A P A transpose. And for your estimate, it's the inverse of the information. You know it before you measure.

[recap.4 | normal | Ipsen 2025, §1, p. 1]
On paper, you use H transpose H. In the computer, you use Q R, because squares eat your digits.

[recap.5 | normal | -]
Now it's your turn. In the lesson, you write four functions, for the covariance of samples, for the linear map, for clouds on demand, and for weighted least squares. In derivation D one, you mix two errors that hold hands. And in D two, you combine two measurements of the same number. Before you compute that one, guess where the answer must lie.

[recap.6 | question | -]
And think about this until next time. Everything today happened at once. We had all the measurements on the table, and then we solved. But a satellite gets a new measurement every second, and in between, it moves. Do we start from the beginning each time?

[recap.7 | normal | M&C §12.3.3, p. 453; NFBP p. v]
We don't have to. The information adds up, so the old answer can carry everything we knew before. You keep the last estimate and its P, you let them move, and you correct them a little with each new number. That's the Kalman filter, and it has flown since the days of Gemini and Apollo. That's lecture two. See you there.
